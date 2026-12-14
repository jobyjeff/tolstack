"""``scripts/build_topology_projection.py``: the rail layout and the study folds.

Two things are pinned here and they are pinned for different reasons.

**The layout**, because it is the deliverable the screenshots cannot check. A
rail diagram either reads or it does not, and a reader looking at one cannot see
that a rail was drawn straight through a branch it does not belong to -- it just
looks like a line. The properties below are the ones a wrong serialisation
violates: every element gets exactly one row, a column never holds two rails at
once, a branch's rail starts at its fork, a loop closes upwards, and the chain
layout's rows are ``StudyResult.chain``'s own order.

**The folds**, because ``apps/viewer/topology.html`` renders them verbatim and
computes nothing. That rule -- every number on the page came out of
``summarize() -> fold()`` -- is only true if this projection's numbers are
that function's numbers, so every study's every field is compared against a
live call, value for value. (The page printed the claim on its own footer
until 2026-11-19; a page no longer describes itself, and this test is where
the claim is kept.)

Handoff: ``dag_viewer_poc`` (2026-09-01), from the locked brief
``dispatch/docs/strategy/HANDOFF_20260831_tolstack_dag_strategy.md``.
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path
from typing import Sequence

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_topology_projection as B  # noqa: E402
from tolerance_stack.stack import (  # noqa: E402
    SCHEMA_HARDWARE,
    SourceExport,
    SourceRef,
)
from tolerance_stack.topology import (  # noqa: E402
    Dimension,
    Edge,
    Node,
    Part,
    Study,
    Topology,
    load_study,
    load_topology,
    summarize,
)

TOPOLOGIES_DIR = REPO_ROOT / "docs" / "topologies"


@pytest.fixture(scope="module")
def projection() -> dict:
    """The whole projection, built from the committed documents.

    Built here rather than read from ``data/projections/viewer/``: that
    directory is gitignored, exists only in the main checkout and is shared by
    every worktree, so a test that read it would be testing whichever tree last
    ran the script.
    """
    return B.build(TOPOLOGIES_DIR, provenance=_FAKE_PROVENANCE)


#: A stamp, so `build()` does not shell out to git once per test session. Its
#: contents are irrelevant to everything asserted below.
_FAKE_PROVENANCE = {
    "schema": "joby.tolerance_stack/projection_provenance/v0",
    "built_at": "2026-09-01T00:00:00+00:00",
    "built_by": B.BUILT_BY,
    "branch": "test", "head_sha": "0" * 40, "dirty": False,
}


#: The four fastener-stack topologies and their fourteen studies as they were
#: the day before they folded into the product model (2026-10-27,
#: `the_fastener_stacks_join_the_model`), frozen. The format and layout tests
#: below were measured on those four stand-alone documents (a ring, a ten-wide
#: fan, a bodiless graph) and keep their subject here; the model's own
#: behaviour over the same stacks is pinned in the tests that read the
#: committed documents.
BEFORE_THE_FOLD_DIR = REPO_ROOT / "tests" / "fixtures" / "topologies_before_the_fold"


@pytest.fixture(scope="module")
def before_projection() -> dict:
    return B.build(BEFORE_THE_FOLD_DIR, provenance=_FAKE_PROVENANCE)


@pytest.fixture(scope="module")
def topologies() -> dict:
    out = {path.stem.replace("topology_", ""): load_topology(path)
           for path in sorted(TOPOLOGIES_DIR.glob("topology_*.json"))}
    out.update({path.stem.replace("topology_", ""): load_topology(path)
                for path in sorted(BEFORE_THE_FOLD_DIR.glob("topology_*.json"))})
    return out


#: ``topology_pitch_system.json`` as it was when it was folded into
#: ``vpa_pitch_linkage`` (2026-10-26): the graph the column-order measurements
#: below were taken on, frozen so the numbers keep a subject. Not a committed
#: topology -- the projection never sees it.
PITCH_SYSTEM_BEFORE_THE_FOLD = (REPO_ROOT / "tests" / "fixtures"
                                / "topology_pitch_system_before_the_fold.json")


def pitch_system_half(row: dict) -> list:
    """A projected ``vpa_pitch_linkage`` row's edges that came from pitch_system."""
    ids = set(row["topology"]["provenance"]["pitch_system_ids"]["edges"])
    return [e for e in row["edges"] if e["id"] in ids]


def projected(projection: dict, topology_id: str) -> dict:
    matches = [t for t in projection["topologies"] if t["id"] == topology_id]
    assert len(matches) == 1, f"expected exactly one {topology_id!r} topology"
    return matches[0]


# --------------------------------------------------------------------------- #
# 1. the projection covers the documents                                       #
# --------------------------------------------------------------------------- #

def test_every_committed_topology_and_study_is_projected(projection):
    """Anti-vacuity, first: every property below is quantified over this set."""
    files = sorted(p.name for p in TOPOLOGIES_DIR.glob("topology_*.json"))
    assert files, "no topology documents found -- every test here would be empty"
    assert len(projection["topologies"]) == len(files)

    studies = sorted(p.name for p in TOPOLOGIES_DIR.glob("study_*.json"))
    projected_studies = sorted(
        Path(s["source_file"]).name
        for t in projection["topologies"] for s in t["studies"]
    ) + sorted(Path(o["source_file"]).name for o in projection["orphan_studies"])
    assert sorted(projected_studies) == studies, (
        "a study document reached neither a topology's `studies` nor "
        "`orphan_studies` -- the builder dropped it"
    )
    assert projection["orphan_studies"] == [], (
        "a committed study names a topology no document declares"
    )


def test_the_two_mvp_cases_are_both_there(projection):
    """The brief's L1 and L2, by id. Both must render, and the degenerate
    single-chain L1 is as much of the deliverable as the branching L2."""
    ids = {t["id"] for t in projection["topologies"]}
    assert {"vpa_pitch_linkage"} <= ids


def test_the_authored_document_rides_through_verbatim(projection):
    """The derived blocks sit BESIDE the document, never on top of it -- the same
    discipline ``results.json`` applies to a stack file."""
    for row in projection["topologies"]:
        authored = json.loads(
            (REPO_ROOT / row["source_file"]).read_text(encoding="utf-8"))
        assert row["topology"] == authored, (
            f"{row['source_file']}: the embedded copy is not the file"
        )


# --------------------------------------------------------------------------- #
# 2. the rail layout                                                           #
# --------------------------------------------------------------------------- #

def test_every_node_and_every_edge_gets_exactly_one_row(projection, topologies):
    """The grid is an index of the document, not a view of part of it.

    A serialisation that drops an element loses a dimension out of the page
    silently; one that emits it twice puts two rows at two different y's for one
    id, and a click on either would highlight both.
    """
    for row in projection["topologies"]:
        topology = topologies[row["id"]]
        rows = row["layout"]["rows"]
        assert [r["row"] for r in rows] == list(range(len(rows))), (
            f"{row['id']}: row indices must be 0..n-1 in order"
        )
        nodes = [r["id"] for r in rows if r["kind"] == "node"]
        edges = [r["id"] for r in rows if r["kind"] == "edge"]
        assert sorted(nodes) == sorted(n.id for n in topology.nodes)
        assert sorted(edges) == sorted(e.id for e in topology.edges)


def test_a_column_never_holds_two_rails_at_the_same_row(projection):
    """The invariant the up-front allocation exists for.

    A column IS reusable once a branch ends, so the check is that two rails in
    one column never overlap, not that a column holds one rail.

    Corrected in ``review/dag_viewer_poc``: this docstring, the README and the
    lesson all said reuse "keeps the pitch system nine rails wide instead of
    twelve", and it does not -- reuse never fires on either committed topology
    (nine allocations over nine columns, and disabling it leaves nine). The
    invariant is still the right one; the sentence was a claim about data that
    nothing measured. ``test_reuse_is_what_this_invariant_guards`` below builds a
    graph that does reuse, so the property is not vacuous.
    """
    for row in projection["topologies"]:
        rails = row["layout"]["rails"]
        by_column = {}
        for rail in rails:
            by_column.setdefault(rail["column"], []).append(rail)
        for column, spans in by_column.items():
            spans = sorted(spans, key=lambda s: s["start"])
            for earlier, later in zip(spans, spans[1:]):
                assert earlier["end"] < later["start"], (
                    f"{row['id']}: column {column} draws two rails over the same "
                    f"rows ({earlier} and {later}) -- they would be one line"
                )


def test_reuse_is_what_this_invariant_guards():
    """A graph that DOES reuse a column, because the committed two do not.

    Added in ``review/dag_viewer_poc``, with the corrected sentence above: the
    disjointness property is quantified over topologies where every column holds
    exactly one rail, so today it cannot tell a correct serialiser from one that
    never reuses at all. This is the smallest graph that frees a column and then
    takes it again -- a root with three edges, whose third branch forks after the
    second branch has ended and released its column -- and it is here so the
    invariant has one case with something to say.

    Built in memory rather than committed: it is a property of the serialiser,
    not a mechanism, and ``docs/topologies/`` is for real mechanisms.
    """
    from tolerance_stack.topology import Edge, Node, Part

    def node(node_id):
        return Node(id=node_id, name=node_id, parts=["p"], kind="datum_feature")

    def edge(edge_id, a, b):
        return Edge(id=edge_id, name=edge_id, from_node=a, to_node=b, part="p")

    layout = B.serialize_topology(Topology(
        id="reuse", title="reuse", units="mm",
        parts=[Part(id="p", name="p")],
        nodes=[node(f"n{i}") for i in range(6)],
        edges=[edge("e1", "n0", "n1"), edge("e2", "n0", "n2"),
               edge("e3", "n0", "n3"), edge("e4", "n3", "n4"),
               edge("e5", "n3", "n5")],
    ))
    rails = layout.as_dict()["rails"]
    assert len(rails) > layout.columns, (
        "this graph is supposed to reuse a column -- it allocated "
        f"{len(rails)} rail(s) over {layout.columns} column(s), so it does not "
        "and the invariant below is being asserted over nothing again")
    reused = [c for c in range(layout.columns)
              if len([r for r in rails if r["column"] == c]) > 1]
    assert reused, "no column holds two rails"
    for column in reused:
        spans = sorted((r["start"], r["end"])
                       for r in rails if r["column"] == column)
        for earlier, later in zip(spans, spans[1:]):
            assert earlier[1] < later[0], (
                f"column {column} draws {earlier} and {later} over the same rows")


def test_every_rail_covers_the_rows_that_sit_on_it(projection):
    """A row's own column must be alive at that row, or the mark floats free."""
    for row in projection["topologies"]:
        layout = row["layout"]
        for entry in layout["rows"]:
            covering = [
                rail for rail in layout["rails"]
                if rail["column"] == entry["column"]
                and rail["start"] <= entry["row"] <= rail["end"]
            ]
            assert len(covering) == 1, (
                f"{row['id']}: row {entry['row']} ({entry['id']}) sits in column "
                f"{entry['column']} with {len(covering)} rail(s) covering it"
            )


def test_a_branch_link_starts_at_the_fork_and_opens_a_rail_there(projection):
    """A fan-out has to leave from the dot it forks at.

    Both halves matter: the curve is drawn at the fork's row, and the rail it
    fans into starts at that same row, so the branch is visible as a rail running
    down from the fork even while the other branch's subtree is on screen.
    """
    for row in projection["topologies"]:
        layout = row["layout"]
        rails = {(r["column"], r["start"]) for r in layout["rails"]}
        branches = [l for l in layout["links"] if l["kind"] == "branch"]
        for link in branches:
            fork = layout["rows"][link["row"]]
            assert fork["kind"] == "node", (
                f"{row['id']}: a branch fans out of an interface, not an edge"
            )
            assert fork["column"] == link["from_column"]
            assert (link["to_column"], link["row"]) in rails, (
                f"{row['id']}: the rail branch link {link} fans into does not "
                f"start at the fork's row"
            )


def test_a_closing_edge_lands_on_a_row_already_emitted(projection):
    """A loop closes UPWARDS, onto an interface the walk has already drawn.

    If a closing edge ever pointed downwards the curve would be drawn to a dot
    that is not there yet, and the depth-first walk would have a cycle in it.
    """
    for row in projection["topologies"]:
        layout = row["layout"]
        for entry in layout["rows"]:
            if entry.get("closes_row") is None:
                continue
            assert entry["closes_row"] < entry["row"]
            target = layout["rows"][entry["closes_row"]]
            assert target["kind"] == "node"
            assert target["column"] == entry["closes_column"]


def test_the_number_of_closing_edges_is_the_graphs_cycle_count(projection, topologies):
    """|E| - |V| + components -- the cyclomatic number, read off the layout.

    This is the property that says the walk is a **spanning** one: every edge
    that is not in the spanning forest closes exactly one independent loop. It is
    also the one number that would move if the walk ever revisited a node, which
    a per-row check cannot see.
    """
    for row in projection["topologies"]:
        topology = topologies[row["id"]]
        layout = row["layout"]
        closing = [r for r in layout["rows"] if r.get("closes_row") is not None]

        # The LAYOUT's own component count, compared against the GRAPH's --
        # which is what the old `assert components == 1` was reaching for and
        # what briefly went missing when this became `>= 1` (found in review,
        # 2026-09-30; the justification given then described a disconnected
        # document that two earlier commits had already connected).
        #
        # Every rail is one `allocate()` call, and an allocation happens at a
        # branch fan-out or at the root of a walk -- so rails minus branch
        # links IS the number of roots the serialiser started, and a spanning
        # forest starts exactly one per component. That catches a root dropped
        # or doubled, which `== 1` could not, and it survives a topology that
        # is legitimately in more than one piece.
        roots = len(layout["rails"]) - sum(
            1 for link in layout["links"] if link["kind"] == "branch")
        assert roots == topology.components(), (
            f"{row['id']}: the walk started {roots} rail root(s) for a graph in "
            f"{topology.components()} piece(s)"
        )
        # ...and the cyclomatic number read off the layout. `edges - nodes +
        # components`, which `Topology.cycle_rank` owns so the two tests that
        # need it cannot disagree about it.
        expected = topology.cycle_rank()
        assert len(closing) == expected, (
            f"{row['id']}: {len(closing)} closing edge(s), but the graph has "
            f"{expected} independent loop(s)"
        )


def test_the_l1_topology_is_a_ring_and_draws_as_two_rails(before_projection):
    """The brief's degenerate case, and it is a ring rather than a chain.

    Every interface in the grip stack has exactly two edges: the five clamped
    members in series, the bolt's grip running parallel to them, and the derived
    ``shank_out`` gap closing the loop. So the honest picture is two rails that
    rejoin, not one -- and the *study* over it is the single-rail case (see
    ``test_a_study_chain_serialises_to_one_rail``).
    """
    row = projected(before_projection, "vpa_output_to_pitch_plate")
    assert row["layout"]["columns"] == 2
    assert row["branch_nodes"] == []
    closing = [r for r in row["layout"]["rows"] if r.get("closes_row") is not None]
    assert [r["id"] for r in closing] == ["fastener_grip"]


def test_the_pitch_system_marks_its_four_branch_points(projection, topologies):
    """``Topology.branch_nodes()`` is the fork marker, and it reaches the rows.

    Read off the graph on both sides -- the list is not restated here, because a
    test that spelled the four ids would be a third copy of a thing the module
    already derives.
    """
    row = projected(projection, "vpa_pitch_linkage")
    expected = topologies["vpa_pitch_linkage"].branch_nodes()
    assert expected, "the pitch system must have forks or this asserts nothing"
    assert row["branch_nodes"] == expected
    marked = {r["id"] for r in row["layout"]["rows"] if r.get("branch")}
    assert marked == set(expected)


def test_every_fork_mark_is_one_of_the_topologys_own_branch_nodes(
        projection, before_projection, topologies):
    """The generalisation of the test above, over every topology in the tree.

    The page states "this is a fork" twice from two projection fields -- the
    grid row's marker reads ``layout.rows[].branch``, the preview pane's BRANCH
    POINT chip reads ``nodes[].branch`` -- and the second is
    ``Topology.branch_nodes()`` while the first was its own inline ``> 2`` until
    ``review/dag_viewer_poc`` routed it through the same call. Asserted here for
    both, and for the L1 topology, whose correct answer is the empty set: a
    degree-2 ring gets a ``branch`` LINK at its root, because the walk fans out
    there, and that is not the same claim as a branch NODE.
    """
    live = {t["id"] for t in projection["topologies"]}
    for topology_id, topology in topologies.items():
        row = projected(projection if topology.id in live else before_projection,
                        topology.id)
        expected = set(topology.branch_nodes())
        assert set(row["branch_nodes"]) == expected, topology_id
        marked = {r["id"] for r in row["layout"]["rows"]
                  if r["kind"] == "node" and r["branch"]}
        assert marked == expected, (
            f"{topology_id}: the layout marks {sorted(marked)} as forks and "
            f"Topology.branch_nodes() says {sorted(expected)}")
        chips = {n["id"] for n in row["nodes"] if n["branch"]}
        assert chips == expected, topology_id


def test_a_study_chain_serialises_to_one_rail_in_the_sums_own_order(projection):
    """The chain layout is ``StudyResult.chain``, interleaved with its interfaces.

    This is the alignment claim the grid's "#" column depends on: row 2i+1 is
    contribution i, and the interfaces either side of it are the nodes that
    contribution entered and left.
    """
    seen = 0
    for row in projection["topologies"]:
        for study in row["studies"]:
            if study["status"] != "ok":
                continue
            seen += 1
            chain = study["result"]["chain"]
            rows = study["layout"]["rows"]
            assert study["layout"]["columns"] == 1, (
                f"{study['id']}: a chain is linear, so it is one rail"
            )
            assert len(rows) == 2 * len(chain) + 1
            assert rows[0]["id"] == study["from"]
            assert rows[-1]["id"] == study["to"]
            for i, contribution in enumerate(chain):
                assert rows[2 * i + 1] == {
                    "row": 2 * i + 1, "kind": "edge", "id": contribution["edge"],
                    "column": 0, "entered_at": contribution["from"],
                    "left_at": contribution["to"],
                    "closes_row": None, "closes_column": None,
                }
                assert rows[2 * i]["id"] == contribution["from"]
                assert rows[2 * i + 2]["id"] == contribution["to"]
    assert seen >= 5, f"expected the five committed studies to fold, got {seen}"


def _as_allocated(topology, monkeypatch) -> dict:
    """The same walk with :func:`B.order_columns` taken out of the loop.

    The pass is a second pass over the walk's own output, so "what the walk
    allocated" is still a real, reachable layout and the only honest way to ask
    whether the pass helped is to compute both. Patched rather than exposed as a
    flag: the serialiser has one public behaviour, and an argument nothing in
    the repo would ever pass is a worse thing to carry than three lines here.
    """
    monkeypatch.setattr(B, "order_columns", lambda layout: layout)
    try:
        return B.serialize_topology(topology).as_dict()
    finally:
        monkeypatch.undo()


def test_the_column_order_never_makes_a_topology_cross_itself_more(
        topologies, monkeypatch):
    """The pass's one unconditional promise, over every committed topology.

    ``order_columns`` searches when it can and falls back to Jeff's rule when it
    cannot, and both are seeded with the heuristic order, so a layout it makes
    WORSE than the walk's own allocation is a bug in the search rather than a
    trade-off.

    **What the pass promises is the three-term TOTAL**, equally weighted --
    ``order_columns``' own docstring says so. A per-term bound is not something a
    search over a combined objective can offer, and this test asserted one
    (``branch + close`` never worse) until ``vpa_pitch_linkage`` arrived and
    demonstrated the difference: `branch+close` 36 -> 39 while `leader` went
    80 -> 0, which is the search buying 80 crossings for 3 and exactly the trade
    the objective exists to make.

    So the bound is on the total, and the per-term movement is checked for the
    thing that WOULD be a bug: a term made worse without the total improving at
    all. That is strictly more than the old assertion caught, because a wash
    across two terms used to pass it.
    """
    seen = 0
    for topology_id, topology in sorted(topologies.items()):
        after = B.layout_crossings(B.serialize_topology(topology))
        before = B.layout_crossings(_as_allocated(topology, monkeypatch))
        seen += 1
        assert sum(after.values()) <= sum(before.values()), (
            f"{topology_id}: ordering the columns made the picture worse -- "
            f"{before} as allocated, {after} after the pass")
        regressed = sorted(term for term in after if after[term] > before[term])
        if regressed:
            assert sum(after.values()) < sum(before.values()), (
                f"{topology_id}: {regressed} got worse and the total did not "
                f"improve to pay for it -- {before} as allocated, {after} after "
                f"the pass")
    assert seen >= 5, f"expected the five committed topologies, got {seen}"


def test_the_pitch_systems_short_legs_now_sit_nearest_the_trunk(
        topologies, monkeypatch):
    """Jeff's own request, on the diagram he was looking at (2026-09-30).

    *"When possible, rearrange the dag to minimize self-crossings (makes it hard
    to trace the lines). In the attached screenshot, moving the shorter legs to
    be closer to the trunk would help a lot."*

    Both halves are here. The SHAPE: every non-trunk column's leg ends lower
    than the one inside it, so the two branches opened at row 0 that used to sit
    against the spine are now the outermost pair. The COUNT: what that shape is
    worth, pinned so a future allocation change has to restate it.
    """
    topology = load_topology(PITCH_SYSTEM_BEFORE_THE_FOLD)
    layout = B.serialize_topology(topology).as_dict()
    assert layout["column_order"] == "exact", (
        "pitch_system has nine non-trunk columns, inside "
        f"EXACT_ORDER_MAX_COLUMNS={B.EXACT_ORDER_MAX_COLUMNS}, so its order is "
        "a proven minimum rather than the heuristic")

    ends = {}
    for rail in layout["rails"]:
        ends[rail["column"]] = max(ends.get(rail["column"], -1), rail["end"])
    legs = [ends[c] for c in range(1, layout["columns"])]
    assert legs == sorted(legs), (
        "the non-trunk columns should read shortest leg first, outwards from "
        f"the trunk; their last rows are {legs}")

    before = B.layout_crossings(_as_allocated(topology, monkeypatch))
    after = B.layout_crossings(layout)
    assert before == {"branch": 20, "close": 12, "leader": 52}, (
        "the as-allocated baseline the 2026-09-30 handoff measured has moved; "
        f"it is now {before}, and the number below was chosen against it")
    assert after == {"branch": 0, "close": 17, "leader": 0}, (
        "17 is pitch_system's measured minimum over all 9! orders of its "
        "non-trunk columns, the three terms equally weighted, down from "
        f"{sum(before.values())}; the search now returns {after}. It is reached "
        "by the shortest-leg-first order itself, which is why this is also the "
        "layout Jeff asked for in words. Note the trade the minimum makes: "
        "branch 20->0 and leader 52->0 at the price of close 12->17. A "
        "links-only objective would instead reach branch+close 7 and pay 34 "
        "leader crossings for it -- 41 all told, which is why the objective is "
        "all three terms.")


def test_the_rotor_fasteners_close_links_are_not_a_column_order_problem(
        topologies, monkeypatch):
    """The topology the pass cannot help, pinned as the fact it is.

    ``rotor_fastener_length`` is a ten-wide fan: every rail starts at row 0 and
    each is one row longer than the last, so it is ALREADY shortest-leg-first,
    and every one of its 36 crossings is a close link drawn back up across the
    rails between. The search proves it -- nine non-trunk columns is inside the
    exact cap, and the minimum over all 9! orders is the 36 it already has. The
    lever that is left is how a close link is DRAWN, which is a different
    change: ``docs/issues/ISSUE_20260930_rotor_fastener_lengths_thirty_six_close_link_crossings_need_a_drawing_change.md``.
    """
    topology = topologies["rotor_fastener_length"]
    layout = B.serialize_topology(topology).as_dict()
    before = B.layout_crossings(_as_allocated(topology, monkeypatch))
    after = B.layout_crossings(layout)
    assert layout["column_order"] == "exact", (
        "the claim below is that NO order does better, which only an exact "
        "search can say")
    assert before == after == {"branch": 0, "close": 36, "leader": 0}, (
        f"as allocated {before}, after the pass {after}: this topology's 36 "
        "close-link crossings are the minimum over every column order")


def test_no_other_column_order_beats_the_one_the_search_chose(topologies):
    """The search optimises the number the counter counts, and not a model of it.

    ``order_columns`` does not call :func:`B.layout_crossings` per candidate --
    it could not afford to -- it re-expresses the objective as facts about
    column IDS (``_crossing_incidences``) and accumulates the cost as it places
    them. Two implementations of one rule is this repo's most-repeated defect
    shape, and the failure mode here is quiet: a model that counted *almost*
    the same thing would still return an order, and the pinned total above
    would simply be the minimum of the wrong function.

    So this asks the counter directly. A deterministic sample of orderings is
    applied to the real ``pitch_system`` and counted with the public function;
    none of them may beat what the search returned. It samples rather than
    enumerating because enumerating 9! through the un-optimised counter is the
    56 seconds that made the incidence model necessary in the first place.
    """
    import itertools
    import random

    topology = load_topology(PITCH_SYSTEM_BEFORE_THE_FOLD)
    chosen = B.serialize_topology(topology).as_dict()
    best = sum(B.layout_crossings(chosen).values())

    def renumbered(layout: dict, permutation: dict) -> dict:
        moved = dict(layout)
        moved["rows"] = [dict(r, column=permutation[r["column"]],
                              closes_column=(None if r.get("closes_column") is None
                                             else permutation[r["closes_column"]]))
                         for r in layout["rows"]]
        moved["rails"] = [dict(r, column=permutation[r["column"]])
                          for r in layout["rails"]]
        moved["links"] = [dict(l, from_column=permutation[l["from_column"]],
                               to_column=permutation[l["to_column"]])
                          for l in layout["links"]]
        return moved

    others = list(range(1, chosen["columns"]))
    rng = random.Random(20260930)
    candidates = [tuple(others)]
    candidates += [tuple(c) for c in itertools.islice(
        itertools.permutations(others), 60)]
    for _ in range(240):
        shuffled = others[:]
        rng.shuffle(shuffled)
        candidates.append(tuple(shuffled))

    for candidate in set(candidates):
        permutation = {B.TRUNK_COLUMN: B.TRUNK_COLUMN}
        for index, column in enumerate(candidate, start=1):
            permutation[column] = index
        total = sum(B.layout_crossings(renumbered(chosen, permutation)).values())
        assert total >= best, (
            f"the search returned {best} but renumbering its own output by "
            f"{candidate} reaches {total} -- so order_columns is minimising "
            "something other than layout_crossings (see _crossing_incidences)")


def test_every_layout_says_how_its_columns_were_ordered(projection):
    """``column_order`` is on every layout, and is one of the two words.

    It is the difference between "this is a minimum" and "this is a good
    guess", and a layout that did not say which would let a wide diagram claim
    the first while doing the second.
    """
    seen = 0
    for row in projection["topologies"]:
        for layout in [row["layout"]] + [s["layout"] for s in row["studies"]]:
            seen += 1
            assert layout["column_order"] in B.COLUMN_ORDERS, (
                f"{row['id']}: column_order {layout['column_order']!r} is not "
                f"one of {B.COLUMN_ORDERS}")
    assert seen >= 10, f"expected every topology and study layout, got {seen}"


def test_a_topology_wider_than_the_cap_falls_back_to_the_rule_and_says_so():
    """Past the exact cap the layout is the heuristic, and declares itself.

    Built as a star wider than :data:`B.EXACT_ORDER_MAX_COLUMNS` rather than by
    lowering the cap, so this exercises the branch the real constant selects.
    Without it the ``shortest_first`` word is unreachable from the committed
    corpus -- every one of the five is inside the cap -- and the fallback is
    asserted over nothing.
    """
    from tolerance_stack.topology import Edge, Node, Part

    legs = B.EXACT_ORDER_MAX_COLUMNS + 2
    nodes = [Node(id="hub", name="hub", parts=["p"], kind="datum_feature")]
    edges = []
    for i in range(legs):
        nodes.append(Node(id=f"n{i}", name=f"n{i}", parts=["p"],
                          kind="datum_feature"))
        edges.append(Edge(id=f"e{i}", name=f"e{i}", from_node="hub",
                          to_node=f"n{i}", part="p"))
    layout = B.serialize_topology(Topology(
        id="wide", title="wide", units="mm", parts=[Part(id="p", name="p")],
        nodes=nodes, edges=edges,
    )).as_dict()
    assert layout["columns"] - 1 > B.EXACT_ORDER_MAX_COLUMNS
    assert layout["column_order"] == "shortest_first"
    ends = {}
    for rail in layout["rails"]:
        ends[rail["column"]] = max(ends.get(rail["column"], -1), rail["end"])
    legs_out = [ends[c] for c in range(1, layout["columns"])]
    assert legs_out == sorted(legs_out), (
        f"the fallback is shortest leg first; got {legs_out}")


def test_the_crossing_counter_counts_three_lines_and_spares_a_fan_out():
    """:func:`B.layout_crossings` on a layout written out by hand.

    The committed corpus exercises it, but only as a total -- this is the one
    place the three terms are separable and the one exclusion is visible. The
    fan-out rule earns the case: three rails opened at ONE fork are a junction,
    and counting the siblings a fan-out curve passes over would make a diagram
    look worse the more honestly it drew a branch point.
    """
    layout = {
        "columns": 4,
        "rows": [
            {"row": 0, "kind": "node", "id": "root", "column": 0},
            # A node out at column 3, with columns 0, 1 and 2 alive beside it.
            {"row": 5, "kind": "node", "id": "far", "column": 3},
        ],
        "rails": [
            {"column": 0, "start": 0, "end": 9},
            {"column": 1, "start": 0, "end": 9},
            {"column": 2, "start": 0, "end": 9},
            {"column": 3, "start": 0, "end": 9},
        ],
        "links": [
            # The fan-out that opened 1, 2 and 3 at row 0: rails 1 and 2 stand
            # between 0 and 3, and both are this fork's own.
            {"kind": "branch", "row": 0, "from_column": 0,
             "to_row": 0, "to_column": 3},
            # A close curve from column 3 back to column 0 at row 7, across the
            # two rails that are alive there and are nobody's sibling here.
            {"kind": "close", "row": 7, "from_column": 3,
             "to_row": 2, "to_column": 0},
        ],
    }
    assert B.layout_crossings(layout) == {
        "branch": 0,        # both rails in the way were opened at this fork
        "close": 2,         # columns 1 and 2, alive over rows 2..7
        "leader": 3,        # `far` is at column 3; 0, 1 and 2 all span row 5
    }
    # A rail that opens BELOW the fork is not a sibling of it, and a fan-out
    # drawn below one that is gets no exemption either: the exclusion is keyed
    # on the fork's own row, not on "a rail somewhere nearby".
    later = dict(layout, rails=[
        dict(rail, start=1) if rail["column"] in (1, 2) else rail
        for rail in layout["rails"]
    ])
    assert B.layout_crossings(later)["branch"] == 0, (
        "a rail that starts below the fork's row is not drawn across at it")
    lower = dict(layout, links=[
        dict(layout["links"][0], row=3, to_row=3), layout["links"][1],
    ])
    assert B.layout_crossings(lower)["branch"] == 2, (
        "a fan-out at row 3 does cross the two rails opened at row 0")



# --------------------------------------------------------------------------- #
# 3. the numbers                                                               #
# --------------------------------------------------------------------------- #

def test_every_projected_total_is_summarizes_own_number(projection, topologies):
    """Value for value, against a live call. This is the claim the whole "the
    viewer computes nothing" rule rests
    on: if the projection's numbers are not ``fold()``'s numbers, the rule is
    being kept in the browser and broken in the builder."""
    checked = 0
    for row in projection["topologies"]:
        topology = topologies[row["id"]]
        for projected_study in row["studies"]:
            if projected_study["status"] != "ok":
                continue
            study = load_study(REPO_ROOT / projected_study["source_file"])
            result = summarize(topology, study)
            expected = B.rounded(result.interval.as_dict())
            for field, value in expected.items():
                assert projected_study["result"][field] == value, (
                    f"{study.id}: {field} projected as "
                    f"{projected_study['result'][field]}, summarize() says {value}"
                )
            assert projected_study["result"]["units"] == result.units
            checked += 1
    assert checked >= 5, "expected the five committed studies"


def test_every_contribution_is_the_traversals_own(projection, topologies):
    """The per-row numbers too, not only the totals -- the grid prints a signed,
    scaled contribution per edge and a reviewer adds them up by eye."""
    for row in projection["topologies"]:
        topology = topologies[row["id"]]
        for projected_study in row["studies"]:
            if projected_study["status"] != "ok":
                continue
            study = load_study(REPO_ROOT / projected_study["source_file"])
            expected = [B.project_contribution(c)
                        for c in summarize(topology, study).chain]
            assert projected_study["result"]["chain"] == expected


def test_a_transcribed_value_is_never_rounded(projection):
    """``value_nominal``/``value_min``/``value_max`` are the document's own
    numbers and ride through as written; only the derived ones are rounded."""
    for row in projection["topologies"]:
        edges = {e["id"]: e for e in row["edges"]}
        for study in row["studies"]:
            for contribution in (study["result"] or {}).get("chain", []):
                dimension = edges[contribution["edge"]]["dimension"]
                assert contribution["value_nominal"] == dimension["nominal"]
                assert contribution["value_min"] == dimension["min"]
                assert contribution["value_max"] == dimension["max"]


def test_the_pitch_system_worksheet_resolves_through_the_declared_field(projection):
    """Deliverable 3. `provenance.worksheet` names `WORKSHEET_end_stop_graft.md`,
    which shares no stem with `pitch_system` -- so only the declared-field rule
    finds it, not the `topology_X.json` -> `WORKSHEET_X.md` by-name fallback.
    """
    row = projected(projection, "vpa_pitch_linkage")
    assert row["worksheet_source"] == "declared"
    assert row["worksheet_file"] == (
        "docs/tolerance_stacks/WORKSHEET_end_stop_graft.md")
    assert (REPO_ROOT / row["worksheet_file"]).exists()


def test_a_topology_with_no_declared_or_by_name_worksheet_projects_none(before_projection):
    row = projected(before_projection, "vpa_output_to_pitch_plate")
    assert row["worksheet_file"] is None
    assert row["worksheet_source"] is None


#: The four grip stacks folded into the product model, and the authored sheet
#: each has (``None``: tan link take 2 has none, by the by-name rule).
FOLDED_STACK_SHEETS = {
    "pitch_link_to_pitch_plate":
        "docs/tolerance_stacks/WORKSHEET_pitch_link_to_pitch_plate.md",
    "rotor_fastener_length":
        "docs/tolerance_stacks/WORKSHEET_rotor_fastener_length.md",
    "tan_link_to_pitch_plate_take2": None,
    "vpa_output_to_pitch_plate":
        "docs/tolerance_stacks/WORKSHEET_vpa_output_to_pitch_plate.md",
}


def test_each_study_carries_the_folded_stack_its_chain_re_expresses(projection):
    """Handoff ``a_study_shows_the_worksheet_and_joint_of_the_stack_it_folds``:
    a worksheet's subject is the selected study. Every study whose chain is a
    folded grip stack carries that stack's joint block (exactly the one
    ``provenance.grip_stack_joints`` kept) and its authored sheet; all three
    sheets and all four joint blocks resolve, and every study naming no stack
    resolves none.
    """
    row = projected(projection, "vpa_pitch_linkage")
    kept = row["topology"]["provenance"][B.GRIP_STACK_JOINTS_KEY]
    sheets, joints, none = {}, {}, []
    for study in row["studies"]:
        stack = study["stack"]
        if stack is None:
            none.append(study["id"])
            continue
        assert stack["re_expresses"] == kept[stack["id"]]["re_expresses"]
        assert stack["joint"] == kept[stack["id"]]["joint"], study["id"]
        assert stack["joint"]["assembly_drawing"]
        joints[stack["id"]] = True
        sheets.setdefault(stack["id"], set()).add(stack["worksheet_file"])
        # The study's own edges name that stack -- no neighbour's sheet.
        edges = {e["id"]: e for e in row["edges"]}
        assert {(edges[e]["crop_key"] or {}).get("stack")
                for e in study["selection"]} - {None} == {stack["id"]}
    assert sorted(joints) == sorted(FOLDED_STACK_SHEETS)
    assert sheets == {k: {v} for k, v in FOLDED_STACK_SHEETS.items()}
    for sheet in filter(None, FOLDED_STACK_SHEETS.values()):
        assert (REPO_ROOT / sheet).exists()
    # The mechanism's own chains are inline-valued: no stack behind them.
    assert none and all(not s.startswith(("pitch_link_", "rotor_fastener_",
                                          "tan_link_", "vpa_output_"))
                        for s in none)


def test_a_study_naming_no_stack_or_two_or_an_unkept_one_resolves_none(
        projection, before_projection):
    """``study_stack`` never guesses: a topology that kept no joint blocks (the
    four stand-alone documents before the fold) resolves none, and a selection
    across two stacks resolves none rather than the first."""
    for topology in before_projection["topologies"]:
        assert all(s["stack"] is None for s in topology["studies"]), topology["id"]
    path = TOPOLOGIES_DIR / "topology_vpa_pitch_linkage.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    topology = load_topology(path)
    two = load_study(TOPOLOGIES_DIR / "study_pitch_link_shank_out.json")
    vpa = load_study(TOPOLOGIES_DIR / "study_vpa_output_shank_out.json")
    mixed = Study(**{**two.__dict__,
                     "selection": tuple(two.selection) + tuple(vpa.selection)})
    assert B.study_stack(topology, raw, two)["id"] == "pitch_link_to_pitch_plate"
    assert B.study_stack(topology, raw, mixed) is None


def test_the_l1_topologys_joint_rides_into_the_projection(before_projection, projection):
    """Deliverable 2, through the projection: the joint block a reviewer reads
    beside the rail diagram is the same one `Topology.joint` carries."""
    row = projected(before_projection, "vpa_output_to_pitch_plate")
    assert row["joint"]["assembly_drawing"] == "217755"
    assert row["joint"]["scope"] == "grip length only"

    pitch_system_row = projected(projection, "vpa_pitch_linkage")
    assert pitch_system_row["joint"] == {}


def test_a_studys_configuration_rides_into_the_projection(before_projection, projection):
    """Deliverable 5, gap 3, through the projection."""
    row = projected(projection, "vpa_pitch_linkage")
    branch = next(s for s in row["studies"]
                  if s["id"] == "pitch_system_gas_spring_branch")
    assert branch["configuration"]["load_case"].startswith("collective")

    l1_row = projected(before_projection, "vpa_output_to_pitch_plate")
    l1_study = next(s for s in l1_row["studies"]
                     if s["id"] == "vpa_output_shank_out")
    assert l1_study["configuration"] == {}


def test_the_l1_study_totals_the_stacks_published_check(before_projection):
    """The proof, once more through the projection.

    ``tests/test_topology.py`` already pins the study against the stack's own
    ``worst_case_shank_out`` check. This asserts the number survives the trip
    into the file the page reads, which is the half that test cannot see.
    """
    from tolerance_stack.stack import load_stack

    stack = load_stack(
        REPO_ROOT / "docs" / "tolerance_stacks"
        / "stack_vpa_output_to_pitch_plate.json")
    published = stack.check("worst_case_shank_out").interval.as_dict()
    row = projected(before_projection, "vpa_output_to_pitch_plate")
    study = [s for s in row["studies"] if s["id"] == "vpa_output_shank_out"][0]
    for field, value in B.rounded(published).items():
        assert study["result"][field] == value, (
            f"{field}: the topology projection says {study['result'][field]}, "
            f"the stack's own check publishes {value}"
        )


def test_the_l1_studys_projected_check_matches_check_study_field_for_field(
        before_projection, topologies):
    """Handoff ``topology_projection_emits_study_checks``: ``project_study()``
    now calls ``check_study()`` for every entry in ``study.checks`` and merges
    the result in -- previously the row had no ``checks`` key at all. This pins
    that merge against a live ``check_study()`` call, field for field, the same
    way ``test_every_projected_total_is_summarizes_own_number`` pins a study's
    total against a live ``summarize()`` call.
    """
    from tolerance_stack.topology import check_study

    topology = topologies["vpa_output_to_pitch_plate"]
    study = load_study(BEFORE_THE_FOLD_DIR / "study_vpa_output_shank_out.json")
    # `rounded_check` is the builder's OWN display rule, imported rather than
    # re-spelled (it rounds the interval and `margin` alike, since
    # viewer_study_verdicts_and_gaps): re-writing the rounding here is how "field
    # for field" would quietly stop being field for field the next time the
    # projection rounds something new.
    expected_row = B.rounded_check(check_study(topology, study, "worst_case_shank_out"))

    row = projected(before_projection, "vpa_output_to_pitch_plate")
    projected_study = next(s for s in row["studies"]
                            if s["id"] == "vpa_output_shank_out")
    checks = projected_study["checks"]
    assert len(checks) == 1
    check = checks[0]

    for field, value in expected_row.items():
        assert check[field] == value, (
            f"{field}: projected {check[field]!r}, check_study() says {value!r}"
        )
    # The two fields `CheckResult.as_dict()` cannot carry, because they come
    # from the study's own chain rather than the check's interval:
    assert check["workbook_cells"] == "G75/H75"
    assert check["generated"] is False
    assert sum(check["input_confidence"].values()) == 6, (
        "one count per chain contribution -- the L1 chain has six")
    from build_viewer_projection import PROJECTION_CONFIDENCES
    assert check["worst_confidence"] in PROJECTION_CONFIDENCES


# --------------------------------------------------------------------------- #
# 4. the states the page has to render                                         #
# --------------------------------------------------------------------------- #

def test_a_study_that_refuses_to_sum_is_carried_as_a_result(topologies):
    """``BranchAmbiguity`` is the archetype's most useful output, not a crash.

    The message is the exception's own -- written for a human author, naming the
    node and both candidate edges -- so the projection carries it whole. An
    author lassoing interactively hits this constantly; a builder that raised
    here would take the page down instead of answering the question.
    """
    topology = topologies["vpa_pitch_linkage"]
    ambiguous = Study(
        id="deliberately_ambiguous", title="two paths at once",
        topology="vpa_pitch_linkage", from_node="hub_lower_bearing_flange",
        to_node="blade_root_oml",
        selection=["hub_lower_to_top_bearing_flange", "hub_top_flange_to_top_deck",
                   "hub_top_deck_to_vpa_mount", "hub_top_deck_to_brake_mount"],
    )
    row = B.project_study(topology, ambiguous, Path("study_x.json"), {})
    assert row["status"] == "error"
    assert row["status"] in B.STUDY_STATUSES
    assert row["error"]["type"] == "BranchAmbiguity"
    assert "hub_top_deck" in row["error"]["message"]
    assert row["result"] is None and row["layout"] is None


def test_a_derived_gap_is_a_state_of_its_own(before_projection):
    """A derived gap is a value source of its own, and it is not "a dimension
    nobody filled in" (that one is `open`).

    A derived gap is the quantity a study computes. The projection words it as
    its own state so the page can too -- rendering it like a missing value would
    invert what it means.
    """
    row = projected(before_projection, "vpa_output_to_pitch_plate")
    by_id = {e["id"]: e for e in row["edges"]}
    assert by_id["shank_out"]["value_source"] == "derived"
    assert by_id["shank_out"]["dimension"] is None
    assert by_id["shank_out"]["confidence"] is None
    assert by_id["shank_out"]["crop_key"] is None
    assert {e["value_source"] for e in row["edges"]} <= set(B.VALUE_SOURCES)


def test_a_stack_ref_edge_carries_the_crop_key_the_index_is_keyed_by(before_projection):
    """The preview pane reuses the stack viewer's crop plumbing untouched, and
    this is the whole of what makes that possible: ``crops.json``'s ``by_stack``
    is keyed by the stack's own ``id``, and the key is derived from the file
    rather than from its filename."""
    row = projected(before_projection, "vpa_output_to_pitch_plate")
    keyed = [e for e in row["edges"] if e["crop_key"]]
    assert len(keyed) == 6, "every L1 edge but the derived gap re-expresses a stack"
    for edge in keyed:
        assert edge["value_source"] == "stack_ref"
        assert edge["crop_key"]["stack"] == "vpa_output_to_pitch_plate"
        assert edge["crop_key"]["element"] == edge["dimension_ref"]["element"]
        assert edge["crop_key"]["element"] == edge["dimension"]["id"]


def test_an_inline_dimension_with_a_croppable_citation_carries_a_topology_scoped_crop_key(
    projection,
):
    """The pitch system is authored topology-first, so no ``dimension_ref``
    (since 2026-10-26 the pitch-system half of ``vpa_pitch_linkage``, which
    ``pitch_system_half`` reads off the document's own provenance)
    edge covers it -- but seven of its inline edges carry a real drawing
    citation (six from handoff ``inline_edge_crops``, 2026-09-08;
    ``tan_link_mount_height`` added by ``policy_free_brief_residues``,
    2026-09-22, carrying worksheet §11b's disposition into the document), and
    those seven get a crop key too, in a space of their own:
    ``{topology, edge}``, never ``by_stack``'s ``{stack, element}`` -- see
    :func:`build_topology_projection.crop_key`'s own docstring for why the two
    spaces must stay apart (a topology's id can equal a stack's).

    A crop key follows the CITATION, not the confidence: two of these seven
    (``end_stop_clearance``, ``gas_spring_mount_position``) are still
    ``untraced`` because the worksheet scored them ``candidate``, and they are
    croppable anyway -- a named drawing with an established export is exactly
    what ``_croppable`` asks for.

    Its one ``gap`` edge is *toleranced* rather than derived (the end-stop
    clearance is an ordinary term, not an answer, and it is one of the seven with
    a real citation) -- which is why every edge here is ``inline`` -- the
    derived state lives in L1 and is asserted there.
    """
    row = projected(projection, "vpa_pitch_linkage")
    half = pitch_system_half(row)
    assert {e["value_source"] for e in half} == {"inline"}
    keyed = {e["id"]: e["crop_key"] for e in half if e["crop_key"]}
    assert set(keyed) == {
        "hub_blade_root_seat_position", "end_stop_clearance", "piston_length",
        "pitch_plate_flange_to_link_hole", "gas_spring_body_height",
        "gas_spring_mount_position", "tan_link_mount_overall_height",
    }
    for edge_id, key in keyed.items():
        assert key == {"topology": "vpa_pitch_linkage", "edge": edge_id}
    gaps = [e for e in half if e["kind"] == "gap"]
    assert [e["id"] for e in gaps] == ["end_stop_clearance"]
    assert gaps[0]["dimension"] is not None


def test_crop_key_across_the_three_value_sources_a_fixture_topology():
    """The handoff's own fixture: one inline drawing-cited edge, one inline
    workbook edge, one ``dimension_ref`` edge -- exactly one NEW crop key (the
    drawing-cited one), the ref edge's key unchanged in shape, the workbook
    edge still ``None``.
    """
    drawing = SourceRef(kind="drawing", document="x", export=SourceExport(
        status="established", pdf="x.pdf", sha256="a" * 64))
    workbook = SourceRef(kind="workbook", document="sheet.xlsx", cell="B1")
    parts = [Part(id="p", name="p")]
    nodes = [Node(id="n1", name="n1", parts=("p",), kind="datum_feature"),
             Node(id="n2", name="n2", parts=("p",), kind="datum_feature"),
             Node(id="n3", name="n3", parts=("p",), kind="datum_feature")]
    drawing_edge = Edge(
        id="e_drawing", name="e_drawing", from_node="n1", to_node="n2", part="p",
        dimension=Dimension(id="e_drawing", name="e_drawing", nominal=0.0,
                            min=-0.1, max=0.1, source_ref=drawing),
    )
    workbook_edge = Edge(
        id="e_workbook", name="e_workbook", from_node="n2", to_node="n3", part="p",
        dimension=Dimension(id="e_workbook", name="e_workbook", nominal=0.0,
                            min=-0.1, max=0.1, source_ref=workbook),
    )
    ref_edge = Edge(
        id="e_ref", name="e_ref", from_node="n1", to_node="n3", part="p",
        dimension_ref={
            "stack": "docs/tolerance_stacks/stack_vpa_output_to_pitch_plate.json",
            "element": "spherical_bearing",
        },
    )
    topology = Topology(id="fixture", title="fixture", units="mm", parts=parts,
                        nodes=nodes, edges=[drawing_edge, workbook_edge, ref_edge])

    assert B.crop_key(topology, drawing_edge) == {"topology": "fixture", "edge": "e_drawing"}
    assert B.crop_key(topology, workbook_edge) is None
    assert B.crop_key(topology, ref_edge) == {
        "stack": "vpa_output_to_pitch_plate", "element": "spherical_bearing"}


def test_a_rate_edge_carries_its_rate_and_its_rates_crop_key():
    """v2's shank-straightness spans have no dimension, only a ``per_length``
    rate: their projection carries that rate and the ``{topology, edge}`` key
    ``build_viewer_crops.py`` filed the rate citation's crop under, so the
    edge's Preview can show the table cell instead of "no value on record"."""
    path = REPO_ROOT / "docs" / "topologies" / "topology_vpa_end_stop_v2.json"
    topology = load_topology(path)
    raw = json.loads(path.read_text(encoding="utf-8"))
    rates = B.rate_statements(raw)
    spans = {e["id"] for e in raw["edges"] if e.get("per_length")}
    assert len(spans) == 9 and set(rates) == spans
    for edge in topology.edges:
        row = B.project_edge(topology, edge, rates=rates)
        if edge.id in spans:
            assert row["rate"]["characteristic"] == "straightness"
            assert row["rate"]["citation"]["kind"] == "spec"
            assert row["crop_key"] == {"topology": topology.id, "edge": edge.id}
        else:
            assert row["rate"] is None


def test_a_rate_with_no_croppable_citation_has_no_crop_key():
    topology = Topology(id="fixture", title="fixture", units="mm",
                        parts=[Part(id="p", name="p")],
                        nodes=[Node(id="n1", name="n1", parts=("p",), kind="datum_feature"),
                               Node(id="n2", name="n2", parts=("p",), kind="datum_feature")],
                        edges=[Edge(id="e", name="e", from_node="n1", to_node="n2", part="p")])
    edge = topology.edges[0]
    assert B.crop_key(topology, edge, {"kind": "spec", "document": "x.pdf"}) == {
        "topology": "fixture", "edge": "e"}
    assert B.crop_key(topology, edge, {"kind": "workbook", "document": "x.xlsx"}) is None
    assert B.crop_key(topology, edge, None) is None


@pytest.mark.parametrize("source_ref, expected", [
    (None, False),
    (SourceRef(kind="workbook", document="x", cell="B1"), False),
    (SourceRef(kind="assumed"), False),
    (SourceRef(kind="drawing", document="x"), False),  # named, but no export
    (SourceRef(kind="drawing", document="x", export=SourceExport(
        status="established", pdf="x.pdf", sha256="a" * 64)), True),
    (SourceRef(kind="drawing", document="x", export=SourceExport(
        status="unestablished", why="no candidate export")), True),
    (SourceRef(kind="spec", document="MS9363.pdf"), True),
])
def test_croppable_is_exactly_rule_1_or_rule_2(source_ref, expected):
    """The same two rules ``build_viewer_crops.resolve_pdf`` implements as
    ``source_ref_export`` and ``spec_pile`` -- never rule 3, which an edge's
    inline dimension has no ``joint`` block to supply. An ``unestablished``
    export still counts: it *names* itself, and lands in ``crops.json`` as
    unresolvable with its own ``why`` rather than getting no key at all."""
    assert B._croppable(source_ref) is expected


def test_a_workbook_or_assumed_inline_dimension_still_has_no_crop_key(projection):
    """Legitimately uncroppable, and that is the documents' state, not a stale
    index: ``scripts/build_viewer_crops.py`` reports these as unresolvable with
    a reason (never silently, never as an error) but mints no crop_key for them
    at all -- there is no document to even attempt a crop from.

    18 until 2026-09-22, when ``tan_link_mount_height`` traded its workbook
    cell for the drawing worksheet §11b read (handoff
    ``policy_free_brief_residues``). The count is paired with the keyed set in
    the test above: one edge leaving this side lands on that one, and a drop
    here with no matching gain there is a citation lost rather than upgraded."""
    row = projected(projection, "vpa_pitch_linkage")
    uncroppable = [e for e in pitch_system_half(row) if e["crop_key"] is None]
    assert len(uncroppable) == 17
    assert {e["dimension"]["source_ref"]["kind"] for e in uncroppable} == {
        "workbook", "assumed"}


def test_every_confidence_the_projection_writes_is_a_word_the_viewer_knows(projection):
    """``no_source_ref`` is minted by ``build_viewer_projection`` for an element
    with no citation, and this builder mints it for a dimension with none -- the
    same word for the same fact, so the same chip renders it."""
    from build_viewer_projection import PROJECTION_CONFIDENCES

    seen = {e["confidence"] for row in projection["topologies"]
            for e in row["edges"]}
    assert seen - {None} <= set(PROJECTION_CONFIDENCES), (
        f"the projection writes {sorted(seen - set(PROJECTION_CONFIDENCES))}, "
        f"which apps/viewer has no chip for"
    )


def test_the_projection_publishes_its_own_vocabularies(projection):
    """The four tuples ride in the file's top level too.

    Not for the viewer -- since 2026-09-23 it reads every one of these out of
    ``apps/viewer/vocab.gen.js``, generated from these same tuples and compared
    by ``tests/test_js_vocabulary_is_generated.py`` -- but so that anything else
    reading ``topologies.json`` can see what an enumerated field's domain was
    **when the file was built**, rather than having to find the script that
    wrote it. That is a fact about the artifact, which the generated module
    (a fact about the tree) cannot answer.
    """
    assert projection["row_kinds"] == list(B.ROW_KINDS)
    assert projection["link_kinds"] == list(B.LINK_KINDS)
    assert projection["value_sources"] == list(B.VALUE_SOURCES)
    assert projection["study_statuses"] == list(B.STUDY_STATUSES)


# ---------------------------------------------------------------------------
# Mesh availability: the fact the viewer gates its 3D affordances on
# ---------------------------------------------------------------------------
#
# Handoff ``annotate_affordances_flyout_and_mesh_gating`` (2026-09-14). The
# viewer offered "open this part in 3D" on every part; two meshes were installed
# against 29 topology parts, so nearly every one of those links dead-ended in the
# annotator's empty state. The page cannot work out which is which -- under the
# served data mount ``docs/`` is absent (so the alias table is unreachable) and
# ``data/meshes/`` is in no projection it reads -- so the builder stamps it.


def _mesh_tree(root: Path, part_ids: Sequence[str]) -> Path:
    """An installed-meshes tree: one ``<sha>/provenance.json`` per part id."""
    root.mkdir(parents=True, exist_ok=True)
    for i, part_id in enumerate(part_ids):
        sha = f"{i:064x}"
        (root / sha).mkdir()
        (root / sha / B.MESH_PROVENANCE_NAME).write_text(json.dumps({
            "schema": "joby.tolerance_stack/mesh_provenance/v0",
            "source_step_sha256": sha,
            "part_id": part_id,
            "label": f"fixture mesh for {part_id}",
        }), encoding="utf-8")
    return root


MESHES = [{"sha256": "a" * 64, "part_id": "machined_213668"},
          {"sha256": "b" * 64, "part_id": "blade_oml"}]
ALIASES = [{"topology_part": "gas_spring_mount_213668_002",
            "mesh_part_id": "machined_213668"}]


@pytest.mark.parametrize("identifier, expected", [
    ("a" * 64, "machined_213668"),               # direct sha256, first pass
    ("blade_oml", "blade_oml"),                  # direct part_id, second pass
    ("gas_spring_mount_213668_002", "machined_213668"),   # the alias table
    ("hub", None),                               # mapped by nothing
    ("machined", None),                          # NEVER a prefix/substring
    ("machined_213668_002", None),
    (None, None),
])
def test_resolve_mesh_is_the_annotators_own_resolution_order(identifier, expected):
    """``apps/annotate/commands.js``'s ``resolveMeshIdentifier``, mirrored.

    Direct sha256, then direct ``part_id``, then the declared alias table, then
    nothing -- and **never** fuzzy. A part whose identity is not evidenced has no
    mesh; the fix is an evidenced entry in
    ``docs/topologies/part_mesh_aliases.json``, not a prefix match, because a
    wrong 3D model is a wrong claim about which physical feature a row means.
    """
    mesh = B.resolve_mesh(MESHES, identifier, ALIASES)
    assert (mesh["part_id"] if mesh else None) == expected


def test_an_alias_pointing_at_a_mesh_nobody_installed_is_not_a_mesh():
    """The table is a declaration, not an installation: an entry whose
    ``mesh_part_id`` matches nothing installed leaves the part meshless."""
    assert B.resolve_mesh([MESHES[1]], "gas_spring_mount_213668_002", ALIASES) is None


def test_every_projected_part_carries_the_block_and_absent_is_stated(projection):
    """**Always present, never omitted.** An absent key would have to mean
    something, and there is no honest something for it to mean: the viewer would
    have to choose between offering a dead link and hiding a live one."""
    parts = [p for row in projection["topologies"] for p in row["parts"]]
    assert parts, "no parts projected -- the fixture drifted"
    for part in parts:
        assert set(part["mesh"]) == set(B.MESH_FACT_FIELDS), part["id"]
        # The module-scoped `projection` is built with no meshes dir at all,
        # which is the "nothing is installed" state and says so per part.
        assert part["mesh"] == {"installed": False, "part_id": None}


def test_installing_a_mesh_flips_exactly_that_parts_fact(tmp_path):
    """The deliverable's own acceptance, as a test: a mesh appears under
    ``data/meshes/`` and the affordance the viewer gates on that fact turns on
    for **one** part -- no code change, no viewer change, one rebuild.

    Both resolution paths, over the REAL topology documents and the REAL alias
    table: ``hub`` is a direct ``part_id`` match, ``gas_spring_mount_213668_002``
    resolves only through the shipped alias entry and records the MESH's id
    (``machined_213668``), which is the bridge existing at all.
    """
    def meshed(meshes_dir):
        projection = B.build(TOPOLOGIES_DIR, _FAKE_PROVENANCE, meshes_dir)
        return {p["id"]: p["mesh"] for row in projection["topologies"]
                for p in row["parts"] if p["mesh"]["installed"]}

    assert meshed(_mesh_tree(tmp_path / "none", [])) == {}
    assert meshed(_mesh_tree(tmp_path / "direct", ["hub"])) == {
        "hub": {"installed": True, "part_id": "hub"}}
    assert meshed(_mesh_tree(tmp_path / "aliased", ["machined_213668"])) == {
        "gas_spring_mount_213668_002": {"installed": True,
                                        "part_id": "machined_213668"}}


def test_a_mesh_directory_with_no_readable_sidecar_is_skipped_not_guessed_at(
        tmp_path):
    """A mesh whose ``provenance.json`` is missing, unparseable or nameless
    cannot be claimed as any part -- and is never resolved by directory name
    alone, which would make the sha the identity of a part it never named."""
    root = _mesh_tree(tmp_path / "meshes", ["machined_213668"])
    (root / ("c" * 64)).mkdir()                                  # no sidecar
    broken = root / ("d" * 64)
    broken.mkdir()
    (broken / B.MESH_PROVENANCE_NAME).write_text("{not json", encoding="utf-8")
    nameless = root / ("e" * 64)
    nameless.mkdir()
    (nameless / B.MESH_PROVENANCE_NAME).write_text('{"part_id": ""}',
                                                   encoding="utf-8")
    assert B.installed_meshes(root) == [
        {"sha256": "0" * 64, "part_id": "machined_213668"}]
    assert B.installed_meshes(tmp_path / "does-not-exist") == []
    assert B.installed_meshes(None) == []


def test_the_shipped_alias_table_is_what_the_builder_reads():
    """No second copy of the table, and no second reader of it: the builder
    loads ``docs/topologies/part_mesh_aliases.json`` from the topologies dir it
    was handed, so a fixture tree carries its own the same way it carries its
    own topologies."""
    aliases = B.load_mesh_aliases(TOPOLOGIES_DIR)
    shipped = json.loads(
        (TOPOLOGIES_DIR / B.MESH_ALIASES_NAME).read_text(encoding="utf-8"))
    assert aliases == shipped["aliases"]
    assert B.load_mesh_aliases(REPO_ROOT / "docs") == []


def test_a_hardware_register_with_the_wrong_schema_is_refused_not_read_as_empty(
        tmp_path):
    """Absence is tolerated; a present-but-unreadable register is not.

    ``load_hardware`` shipped 2026-09-15 with no schema check, while its sibling
    ``build_viewer_projection.build()`` had raised against ``SCHEMA_HARDWARE``
    for the same file since the classic view existed. The divergence was not
    cosmetic: the two builders read ``docs/tolerance_stacks/hardware_entries.json``
    and a register that had been renamed or re-schema'd made the classic view
    refuse to build and the DAG page's "What's missing" panel report **no
    hardware questions at all** -- and on that panel an empty gap list is a
    positive claim that nothing is missing, over the ``hardware_entry`` rows
    that are the largest single kind in it.

    The absent-file tolerance stays, and is asserted here beside the refusal so
    the two cannot be confused for one rule: a fixture tree with no register
    honestly has no hardware-entry gaps, and that is a true thing to project.
    What has no argument behind it is inferring the same emptiness from a file
    nobody can read.
    """
    shipped = REPO_ROOT / "docs" / "tolerance_stacks" / B.HARDWARE_NAME
    raw = json.loads(shipped.read_text(encoding="utf-8"))

    # The real register loads, and its entries are the ones on disk -- so the
    # refusal below is discriminating on the schema and not on everything.
    assert raw["schema"] == SCHEMA_HARDWARE
    assert B.load_hardware(shipped) == {"entries": raw["entries"]}

    # Absent: still empty, still silent.
    assert B.load_hardware(tmp_path / "does-not-exist.json") == {"entries": []}

    # Present, parseable, full of entries -- and refused, because nothing here
    # can vouch that those entries mean what this builder thinks they mean.
    for wrong in ("joby.tolerance_stack/hardware_entry/v1",
                  "joby.tolerance_stack/stack_definition/v0", "", None):
        bad = tmp_path / f"register_{abs(hash(wrong))}.json"
        payload = dict(raw)
        if wrong is None:
            payload.pop("schema")
        else:
            payload["schema"] = wrong
        bad.write_text(json.dumps(payload), encoding="utf-8")
        with pytest.raises(ValueError, match="expected schema"):
            B.load_hardware(bad)


def test_both_projection_builders_gate_the_register_on_the_same_constant():
    """One definition, two readers -- which is what the 2026-09-15 divergence
    cost. ``SCHEMA_HARDWARE`` is imported by both builders from
    ``tolerance_stack.stack``; neither spells the string, so a version bump
    moves both or neither."""
    import build_viewer_projection as V

    assert B.SCHEMA_HARDWARE is SCHEMA_HARDWARE
    assert V.SCHEMA_HARDWARE is SCHEMA_HARDWARE
    for module in (B, V):
        source = Path(module.__file__).read_text(encoding="utf-8")
        assert SCHEMA_HARDWARE not in source, (
            f"{Path(module.__file__).name} spells the hardware schema inline -- "
            f"import SCHEMA_HARDWARE instead, or the two gates can drift")


# --------------------------------------------------------------------------- #
# bodies as containers, joints as glyphs (2026-10-26,                         #
# the_dag_draws_bodies_as_containers_and_joints_as_symbols)                    #
# --------------------------------------------------------------------------- #

TOPOLOGY_JS = REPO_ROOT / "apps" / "viewer" / "topology.js"


def test_every_body_of_the_product_model_is_one_block_of_the_walk(projection):
    """Body-major walking: a body's rows are contiguous, so its container is
    one field, and no two containers share a row."""
    row = projected(projection, "vpa_pitch_linkage")
    layout = row["layout"]
    assert layout["bodies"] == B.body_spans(layout["rows"])
    per: dict = {}
    for span in layout["bodies"]:
        per[span["body"]] = per.get(span["body"], 0) + 1
    # A body is one block per connected component it has parts in: the four
    # fastener stacks (2026-10-27) are four components of their own, so the
    # plate has its mechanism block and three grip-stack blocks, and the hub, the
    # pitch link, the tangential link and the VPA piston one more each. Since
    # 2026-11-03 the piston body (a plate part) is reached from the head stack
    # (its shoulder seats the lower head), which the walk reaches from the
    # mounts, so it is one more plate block.
    extra_blocks = {"pitch_plate": 4, "base": 1, "pitch_link": 1,
                    "tan_link": 1, "vpa_piston": 1}
    assert per == {b["id"]: 1 + extra_blocks.get(b["id"], 0)
                   for b in row["bodies"]}, per
    spans = layout["bodies"]
    assert all(b["start"] > a["end"] for a, b in zip(spans, spans[1:]))
    # Every row inside a span is that body's; a joint row is in none.
    for span in spans:
        for r in layout["rows"][span["start"]:span["end"] + 1]:
            assert r["body"] == span["body"]


def test_every_projected_body_says_which_body_it_rides_with(projection):
    """``rides_with`` is a key on every body row (``None`` for most), and the
    three piston parts the 3D model poses with another body name it."""
    bodies = projected(projection, "vpa_pitch_linkage")["bodies"]
    assert all("rides_with" in b for b in bodies)
    assert {b["id"]: b["rides_with"] for b in bodies if b["rides_with"]} == {
        "piston_head_lower_214699_002": "pitch_plate",
        "piston_head_upper_214698_002": "pitch_plate",
        "piston_cover_214958_002": "base"}


def test_a_topology_with_no_bodies_walks_exactly_as_before(topologies):
    """With no ``bodies[]`` nothing is deferred: every row's ``body`` is
    ``None``, no container is emitted, and the four bodiless topologies keep the
    crossing counts they had before body-major walking."""
    before = {  # measured 2026-10-26 on the tree before the change
        "pitch_link_to_pitch_plate": {"branch": 0, "close": 1, "leader": 0},
        "rotor_fastener_length": {"branch": 0, "close": 36, "leader": 0},
        "tan_link_to_pitch_plate_take2": {"branch": 0, "close": 0, "leader": 0},
        "vpa_output_to_pitch_plate": {"branch": 0, "close": 0, "leader": 0},
    }
    for topology_id, counts in before.items():
        layout = B.serialize_topology(topologies[topology_id])
        assert layout.bodies == []
        assert all(r["body"] is None for r in layout.rows)
        assert B.layout_crossings(layout) == counts, topology_id


def test_the_product_models_crossings_and_width_are_pinned():
    """The merged model's layout: 122 crossings on 18 columns before the
    2026-10-26 body-major walk, 109 (16/43/50) on 11 after it, and since the
    four fastener stacks joined (2026-10-27) 16/81/62: the stacks add rail
    rows, not width. The 2026-11-03 slide re-author (the joint moved off the
    hub onto the mount's bushings and the piston body) and the piston body
    joining the feather stop's chain (2026-11-03, handoff
    each_stop_is_its_own_stack: a branch off the head stack inside the
    plate's body) gave the numbers below. The README's ``layout_crossings`` claim declares the
    same three and the claims registry re-derives them."""
    topology = load_topology(TOPOLOGIES_DIR / "topology_vpa_pitch_linkage.json")
    layout = B.serialize_topology(topology)
    counts = B.layout_crossings(layout)
    assert counts == {"branch": 16, "close": 70, "leader": 50}
    assert layout.columns == 14
    assert layout.column_order == "shortest_first"


def test_model_v2_reads_in_its_authored_body_and_part_order(topologies):
    """``walk_order: "authored"`` (2026-11-08): Jeff read v2's page top to
    bottom as base (hub, tan-link mount, gas-spring mount, cover), tangential
    link, pitch plate (plate, piston, lower head, upper head), pitch link,
    blade -- and the document is that order, so the walk's bodies come in
    ``bodies[]`` order, one block each, and each body's parts first appear in
    its ``parts`` order (a part with no row of its own, a pressed bearing,
    has nothing to order). The hub's first row after its own is the tan-link
    mount's: since 2026-11-10 (the mount-on-mount seat) the hub's edges are
    authored joint first and blade bore last, so the walk enters the tan-link
    mount through its pilot and climbs the stack from there."""
    topology = topologies["vpa_end_stop_v2"]
    layout = B.serialize_topology(topology).as_dict()
    assert [s["body"] for s in layout["bodies"]] == [b.id for b in topology.bodies]
    for body in topology.bodies:
        seen = []
        for row in layout["rows"]:
            if row["body"] != body.id:
                continue
            on = (topology.node(row["id"]).parts if row["kind"] == "node"
                  else [topology.edge(row["id"]).part])
            seen += [p for p in on if p in body.parts and p not in seen]
        assert seen == [p for p in body.parts if p in seen], body.id
        assert seen, body.id
    rows = layout["rows"]
    assert [r["id"] for r in rows[:3]] == ["hub_spindle_bore_axis",
                                           "hub_boss_in_tan_link_mount_pilot",
                                           "tan_link_mount_pilot_bore"]
    assert topology.node(rows[2]["id"]).parts == ("tan_link_mount_215175_002",)


def test_the_authored_walk_is_not_the_product_models(topologies):
    """Why ``authored`` is declared rather than the default: on v1 it widens
    the walk and raises its crossings, against the pin above."""
    topology = topologies["vpa_pitch_linkage"]
    default = B.serialize_topology(topology)
    authored = B.serialize_topology(dataclasses.replace(topology, walk_order="authored"))
    assert authored.columns > default.columns
    assert sum(B.layout_crossings(authored).values()) > sum(B.layout_crossings(default).values())


def test_a_deferred_joint_never_draws_its_rail_over_another_on_one_column(topologies):
    """``allocate_clear``: a deferred edge forks from a row emitted earlier, so
    its rail must take a column no rail has used below that row."""
    layout = B.serialize_topology(topologies["vpa_pitch_linkage"]).as_dict()
    by_column: dict = {}
    for rail in layout["rails"]:
        for other in by_column.get(rail["column"], []):
            assert rail["end"] < other["start"] or other["end"] < rail["start"], (
                rail, other)
        by_column.setdefault(rail["column"], []).append(rail)


def test_the_viewer_names_exactly_the_interface_words():
    """One everyday word per INTERFACE_KINDS word in ``topology.js``'s
    ``VA.INTERFACE_KIND_WORDS`` -- the table is keyed through the generated
    vocabulary, and this reads the file's own keys so a word Python does not
    have is red here too. (The rails' joint glyphs, the file this pinned until
    2026-11-17, retired with the rails; the map's symbols are map.js's.)"""
    import re

    from tolerance_stack.topology import INTERFACE_KINDS

    text = TOPOLOGY_JS.read_text(encoding="utf-8")
    start = text.index('VA.INTERFACE_KIND_WORDS = Object.freeze(Object.assign({}, '
                       'VOCAB.table("INTERFACE_KINDS", {')
    end = text.index("\n  }), ", start)
    keys = re.findall(r'^    ([a-z_]+): "', text[start:end], flags=re.M)
    assert tuple(keys) == INTERFACE_KINDS


def test_the_gap_list_names_an_unstated_contact_and_an_unfolded_form():
    from tolerance_stack.stack import SourceRef
    from tolerance_stack.topology import (
        Dimension, Edge, Form, Node, Part, Topology)

    src = SourceRef(kind="assumed")
    topology = Topology(
        id="t", title="t", units="mm",
        parts=[Part(id="a", name="a"), Part(id="b", name="b")],
        nodes=[Node(id="na", name="na", parts=("a",), kind="datum_feature"),
               Node(id="na2", name="na2", parts=("a",), kind="datum_feature"),
               Node(id="nb", name="nb", parts=("b",), kind="datum_feature")],
        edges=[
            Edge(id="size", name="size", from_node="na", to_node="na2", part="a",
                 dimension=Dimension(id="size", name="size", nominal=6.0,
                                     min=5.95, max=6.05, source_ref=src,
                                     form=Form(kind="modifier", zone=0.02,
                                               node="na", source_ref=src))),
            Edge(id="g", name="the gap", from_node="na2", to_node="nb", kind="gap"),
        ])
    rows = B.topology_gaps(topology, [], {"entries": []})
    kinds = [(r["kind"], r["edge"]) for r in rows]
    assert ("contact_kind_not_stated", "g") in kinds
    assert ("form_not_folded", "size") in kinds
    # Stated, the contact row goes; the committed model states every one.
    topology.edges[1].interface = "clearance"
    assert all(r["kind"] != "contact_kind_not_stated"
               for r in B.topology_gaps(topology, [], {"entries": []}))


def test_a_valueless_structural_edge_is_open_and_on_the_gap_list_a_gap_edge_is_not():
    """Two edges with no dimension, two meanings
    (ISSUE_20260930_a_valueless_structural_edge_is_invisible_to_the_gap_list).

    A ``gap`` edge's missing value is the residual a study computes: value
    source ``derived``, and never a gap row. A ``structural`` edge's is a
    dimension of a named part nobody has a number for: value source ``open``,
    and a ``no_value_recorded`` row whose line is its ``open`` statement where
    it has one, else its name -- listed above the unverified values.
    """
    from tolerance_stack.stack import SourceRef
    from tolerance_stack.topology import Dimension, Edge, Node, Part, Topology

    topology = Topology(
        id="t", title="t", units="mm",
        parts=[Part(id="a", name="a"), Part(id="b", name="b")],
        nodes=[Node(id="na", name="na", parts=("a",), kind="datum_feature"),
               Node(id="na2", name="na2", parts=("a",), kind="datum_feature"),
               Node(id="na3", name="na3", parts=("a",), kind="datum_feature"),
               Node(id="nb", name="nb", parts=("b",), kind="datum_feature")],
        edges=[
            Edge(id="said", name="said open", from_node="na", to_node="na2", part="a"),
            Edge(id="quiet", name="quiet open", from_node="na2", to_node="na3", part="a"),
            Edge(id="v", name="valued", from_node="na", to_node="na3", part="a",
                 dimension=Dimension(id="v", name="valued", nominal=1.0, min=0.9,
                                     max=1.1, source_ref=SourceRef(kind="assumed"))),
            Edge(id="g", name="the gap", from_node="na3", to_node="nb", kind="gap",
                 interface="clearance"),
        ])
    assert [B.value_source(e) for e in topology.edges] == ["open", "open", "inline", "derived"]
    opens = B.open_statements({"edges": [{"id": "said", "open": "sheet 3 leaves it unplaced"},
                                         {"id": "g", "open": ""}]})
    assert opens == {"said": "sheet 3 leaves it unplaced"}
    rows = B.topology_gaps(topology, [], {"entries": []}, opens)
    assert [(r["kind"], r["edge"], r["text"]) for r in rows] == [
        ("no_value_recorded", "said", "sheet 3 leaves it unplaced"),
        ("no_value_recorded", "quiet", "quiet open"),
        ("unverified_value", "v", "valued"),
    ]
    # The kind sorts where the rows do: above `unverified_value`.
    kinds = list(B.TOPOLOGY_GAP_KINDS)
    assert kinds.index("no_value_recorded") < kinds.index("unverified_value")
    # The projected edge carries the statement, and `null` where there is none.
    assert B.project_edge(topology, topology.edges[0], opens=opens)["open"] == \
        "sheet 3 leaves it unplaced"
    assert B.project_edge(topology, topology.edges[1], opens=opens)["open"] is None


@pytest.mark.parametrize("topology_id", ["vpa_end_stop_v2", "vpa_pitch_linkage"])
def test_both_models_list_every_open_edge_and_no_derived_one(projection, topology_id):
    """On the committed models: the ``no_value_recorded`` rows are exactly the
    ``open`` edges, every one structural, and no ``derived`` edge is among them.
    v2's 104 edges once carried no value and the panel said nothing was missing
    (the issue's 2026-11-20 addendum)."""
    row = projected(projection, topology_id)
    edges = {e["id"]: e for e in row["edges"]}
    listed = [g["edge"] for g in row["gaps"] if g["kind"] == "no_value_recorded"]
    open_ids = [e["id"] for e in row["edges"] if e["value_source"] == "open"]
    assert listed == open_ids and listed, topology_id
    assert all(edges[i]["kind"] == "structural" and edges[i]["dimension"] is None
               for i in listed)
    assert all(e["kind"] == "gap" for e in row["edges"] if e["value_source"] == "derived")
    # A row's line is the edge's `open` statement where it has one.
    for gap in row["gaps"]:
        if gap["kind"] == "no_value_recorded":
            assert gap["text"] == (edges[gap["edge"]]["open"] or gap["edge_name"])


def test_v2s_unplaced_boss_reads_its_open_statement_on_the_gap_list(projection):
    row = projected(projection, "vpa_end_stop_v2")
    (gap,) = [g for g in row["gaps"]
              if g["edge"] == "hub_boss_to_tan_link_mount_fasteners"]
    assert gap["kind"] == "no_value_recorded"
    assert gap["text"].startswith("Neither 212966-006 A nor 212966-007 A.1 places")


def test_a_node_row_carries_its_size_and_its_gap():
    """``size`` (its spec-library row inside) and ``size_gap`` reach the node
    row, and a node that says neither projects both as ``null``."""
    from tolerance_stack.topology import Node, Part, Topology

    base = {"id": "bore", "name": "bore", "parts": ["a"], "kind": "datum_feature"}
    size = {"id": "bore_d", "name": "diameter", "nominal": 5.0, "min": 4.9, "max": 5.1,
            "library": {"subject": "S", "field": "bore_B"}}
    nodes = [Node.from_dict({**base, "size": size}),
             Node.from_dict({**base, "id": "gap", "size_gap": "no sheet"}),
             Node.from_dict({**base, "id": "bare"})]
    topology = Topology(id="t", title="t", units="mm",
                        parts=[Part(id="a", name="a")], nodes=nodes, edges=[])
    rows = {n.id: B.project_node(topology, n, []) for n in nodes}
    assert rows["bore"]["size"]["library"] == {"subject": "S", "field": "bore_B"}
    assert (rows["bore"]["size"]["min"], rows["bore"]["size"]["max"]) == (4.9, 5.1)
    assert rows["bore"]["size_gap"] is None and rows["bore"]["size_crop_key"] is None
    assert rows["gap"]["size"] is None and rows["gap"]["size_gap"] == "no sheet"
    assert rows["bare"]["size"] is None and rows["bare"]["size_gap"] is None


def test_v2_projection_carries_every_size_and_gap_the_loader_reads(projection):
    row = projected(projection, "vpa_end_stop_v2")
    v2 = load_topology(TOPOLOGIES_DIR / "topology_vpa_end_stop_v2.json")
    sized = {n["id"] for n in row["nodes"] if n["size"]}
    assert sized == {n.id for n in v2.nodes if n.size is not None}
    # 2026-12-03: five sizes more off 212966-006 and 215198-A, and three gaps
    # naming the blade bearings' missing sheets; 2026-12-09 the plate's pilot
    # boss and the piston body's bore (the_piston_body_is_held_in_the_end_stop_model);
    # later that day the arrived sheets close all five gaps
    # (the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps);
    # 2026-12-10 four the base body's sheets print and its nodes lacked
    # (the_first_body_is_worked_down_the_hit_list); 2026-12-11 eleven more off
    # the pitch plate's sheets, two of them the NAS6403 shanks' library size
    # (the_pitch_plate_is_worked_down_the_hit_list); 2026-12-12 the arm bolt's
    # link-bore station split into one at each tab, each with NAS8703DU8's
    # library size (the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered)
    assert len(sized) == 69
    assert sum(1 for n in row["nodes"] if n["size_gap"]) == 0
    assert sum(1 for n in row["nodes"] if n["size"] and n["size"].get("library")) == 26
    keyed = [n for n in row["nodes"] if n["size_crop_key"]]
    assert all(n["size_crop_key"] == {"topology": "vpa_end_stop_v2", "node": n["id"]}
               for n in keyed)
