"""Build the topology viewer's projection -- rail layout AND every study's fold.

``apps/viewer/topology.html`` is a dumb renderer, exactly like its sibling
``apps/viewer/index.html``: it never adds, subtracts or compares a tolerance.
Everything numeric it shows comes out of this file's output, which is produced by
:func:`tolerance_stack.topology.summarize` -> :func:`tolerance_stack.stack.fold`
-- the repo's single arithmetic path (``ARCHITECTURE.md``: "there is exactly one
line where a sign can be wrong").

Output: ``<data-root>/projections/viewer/topologies.json``
(schema ``joby.tolerance_stack/topology_projection/v0``). **Wipe-and-rebuild,
derived not authored** -- delete it and re-run and you get the same bytes apart
from ``built_at``. It is its own file, owned by this script alone, so a
``results.json`` or ``crops.json`` rebuild leaves it alone and vice versa.

The layout is computed here, not in JavaScript, and that is a decision
-------------------------------------------------------------------------

The rail serialisation (:func:`serialize_topology`) is a **depth-first walk of
the graph**, not a styling choice: which rail an edge lands on is a claim about
the mechanism's branch structure, and the grid row it lines up with is the same
claim read the other way. Computing it in Python buys three things a JS
implementation would not:

* ``tests/test_topology_projection.py`` can pin it under ``pytest`` -- the
  properties that matter (every element gets exactly one row, a rail never
  overlaps itself, a branch node's rails all start at its row) are assertions,
  not something a reader eyeballs on a screenshot;
* the study chain layout and the whole-topology layout come out of **one**
  serialiser, so a row cannot line up with one and not the other;
* the viewer stays a renderer. It maps rows to pixels and nothing else.

What is *not* here: pixel sizes, colours, curve radii. Those are the page's, and
a column index is not a colour.

Usage (from the repo's MAIN checkout -- ``data/`` exists only there)::

    venv-win\\Scripts\\python.exe scripts\\build_topology_projection.py

From a worktree, tracked input is read here but output must land in the main
checkout (the worktree-reality rule)::

    C:\\workspace\\tolstack\\venv-win\\Scripts\\python.exe ^
        scripts\\build_topology_projection.py --data-root C:\\workspace\\tolstack\\data

That output directory is **shared by every live worktree**, so this script stamps
which tree it built from and **refuses** to overwrite a projection built from a
tree this one does not contain -- ``scripts/projection_provenance.py`` holds
both, and ``--allow-older-tree`` overrides the refusal.

Stdlib only, plus this repo's own ``tolerance_stack`` package and its sibling
scripts (``projection_provenance``; since ``topology_projection_emits_study_
checks`` also ``build_viewer_projection``, for its confidence vocabulary; and
since ``croppable_rule_shared_predicate`` also ``build_viewer_crops``, for its
rule-1/rule-2 croppable predicate -- importing it does not pull in PyMuPDF,
which stays a lazy import inside ``build_viewer_crops`` itself).
"""

from __future__ import annotations

import argparse
import dataclasses
import heapq
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
# This script's own directory, so `projection_provenance` imports whether we were
# started as a script (sys.path[0] is scripts/ already) or imported by a test.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import projection_provenance as prov  # noqa: E402
# The confidence vocabulary and its rank order are `build_viewer_projection`'s
# ("Every confidence value this projection can write, weakest last") -- reused
# here rather than re-listed, so a third copy can't drift from the other two the
# way `docs/prompts/REVIEW_AGENT.md`'s vocabulary-drift log warns about.
# `stack_gaps` is imported for the same reason (since viewer_study_verdicts_and_
# gaps, 2026-09-15): a term a check excludes is the same gap whether a stack or a
# topology is what puts it on screen, so the derivation is called, not copied.
from build_viewer_projection import (  # noqa: E402
    count_confidence,
    rounded_check,
    stack_gaps,
    worst_confidence,
)
# A folded stack's worksheet is found by the stack's own rule, not a copy of it.
from build_viewer_projection import worksheet_for as _stack_worksheet_for  # noqa: E402
# The rule 1/2 "would this ever crop" predicate lives in build_viewer_crops.py
# so the two scripts share one copy of it (`_croppable` below is a thin local
# name for it) -- see that module's own `croppable` docstring. Importing it
# does not pull in PyMuPDF: `fitz` is imported lazily, only inside
# `build_viewer_crops._crop_from_citation`/`render`/`main`.
from build_viewer_crops import croppable as _croppable  # noqa: E402
# A part's drawing-checker runs (`drawing_checker_runs`): the runs directory is
# listed the way the crop builder lists it, and a run's drawing number is read
# the way the part-names projection reads it -- one reading of each, no second
# parser of either.
from build_viewer_crops import DEFAULT_DC_ROOT, run_dirs  # noqa: E402
from build_part_names_projection import drawing_number  # noqa: E402
from tolerance_stack.stack import CONFIDENCES, SCHEMA_HARDWARE  # noqa: E402
from tolerance_stack import callout_links, model_review  # noqa: E402
from tolerance_stack.model_view import model_view, part_label  # noqa: E402
from tolerance_stack.topology import (  # noqa: E402
    Contribution,
    Edge,
    Node,
    Study,
    StudyError,
    Topology,
    TopologyError,
    VARIANT_AXIS,
    assembly_rollups,
    check_study,
    forge_axes,
    in_model_order,
    load_study,
    load_topology,
    summarize,
    traverse,
)

SCHEMA_PROJECTION = "joby.tolerance_stack/topology_projection/v0"

TOPOLOGIES_DIR = Path("docs") / "topologies"
STACKS_DIR = Path("docs") / "tolerance_stacks"
PROJECTION_SUBDIR = Path("projections") / "viewer"
TOPOLOGIES_NAME = "topologies.json"

#: What a serialised row is. **This tuple is the definition** (the house rule
#: since ``three_field_vocabularies``, 2026-08-19: a field's domain is a
#: module-level constant, never an end-of-line comment) and
#: ``apps/viewer/topology.js``'s ``VA.TOPO_ROW_KINDS`` is its hand-copy, paired
#: word for word by ``tests/test_topology_projection.py``.
#:
#: The row mapping is the deliverable's own open question -- *"edges carry
#: values; nodes are the row boundaries -- decide the exact row mapping"* -- and
#: this is the decision: **one row per graph element, nodes and edges
#: interleaved.** A chain of n edges is 2n+1 rows. Jeff's reference image is a
#: dense git log where *every text row has its mark on a rail*, and the two
#: alternatives each drop half of that:
#:
#: * one row per **edge** only puts the interfaces between rows, so an interface
#:   -- the thing a chain's endpoints are named by, and the thing a 3D
#:   annotation surface will resolve -- has nowhere to be clicked;
#: * one row per **node** only puts the *numbers* between rows, and the numbers
#:   are what a tolerance reader came for.
#:
#: Interleaving costs vertical space and buys a page where every id in the
#: document has exactly one row, one y, and one rail mark.
ROW_KINDS = ("node", "edge")

#: The walk's own mainline, and the one column whose place is not up for
#: discussion: ``apps/viewer/topology.js``'s ``VA.spineRight`` mirrors the
#: columns so this one lands hard against the jog zone, which is where Jeff
#: asked for the spine (2026-09-14). :func:`order_columns` permutes every other
#: column around it.
TRUNK_COLUMN = 0

#: How a layout's column ids were put in the order they are in -- a field the
#: page may read, so it is a named vocabulary and not two inline strings (the
#: house rule since ``three_field_vocabularies``, 2026-08-19). ``exact`` means
#: :func:`order_columns` searched every permutation and this one is a minimum of
#: :func:`layout_crossings`' total; ``shortest_first`` means the search was too
#: wide and the layout is the **heuristic** Jeff asked for instead -- shortest
#: leg nearest the trunk -- which is a good order and not a proven-best one.
COLUMN_ORDERS = ("exact", "shortest_first")

#: The widest exact search :func:`order_columns` will run, counted in NON-trunk
#: columns (the trunk is pinned at :data:`TRUNK_COLUMN` and is not permuted).
#: Nine is where it was measured (2026-09-30), on this repo's two widest
#: topologies and in plain CPython: branch-and-bound over 9! orders settles in
#: 0.2 s on ``pitch_system`` and 1.2 s on ``rotor_fastener_length`` -- the
#: slower one because every order there scores the same, so nothing prunes and
#: the whole tree is walked. Ten columns is ten times that tree. Raise this only
#: with a fresh measurement: it runs inside ``pytest -q`` as well as inside a
#: projection build.
EXACT_ORDER_MAX_COLUMNS = 9

#: What a link between two rails is. ``branch`` fans out of a branch node into a
#: freshly allocated column; ``close`` is the edge that lands back on a node the
#: walk has already emitted -- a grounded loop's closure. Both are drawn as
#: curves; neither is a third kind of edge.
LINK_KINDS = ("branch", "close")

#: Where an edge's value comes from, as the cases ``docs/DAG_TOPOLOGY.md``
#: enumerates them ("Where an edge's value comes from"). Derived here, authored
#: nowhere: the document says which by *which key it wrote* and by the edge's
#: kind, and the viewer needs a word because the states read differently. With
#: neither key, a ``gap`` edge is ``derived`` -- no value on purpose, the
#: residual a study computes -- and a ``structural`` edge is ``open``: a
#: dimension of a named part nobody has a number for, which is a gap
#: (``no_value_recorded``). Until 2026-12-13 both read ``derived``, so the page
#: called an open dimension "the quantity a study computes"
#: (ISSUE_20260930_a_valueless_structural_edge_is_invisible_to_the_gap_list).
VALUE_SOURCES = ("inline", "stack_ref", "open", "derived")

#: What a topology's ``gaps`` row can be -- *what is missing*, as four kinds a
#: reader acts on differently. ``apps/viewer/topology.js``'s ``VA.GAP_KINDS`` is
#: the hand-copy (it holds the heading and the "what would close it" sentence
#: each kind earns), paired word for word by ``tests/test_topology_projection.py``.
#:
#: The first two are :func:`build_viewer_projection.stack_gaps`' own kinds,
#: reused by **calling it** rather than re-deriving them, so a stack's gap list
#: and the topology's cannot disagree about a term the model excludes. The last
#: two are the ones only a topology can see, because they are facts about its
#: EDGES rather than about a check:
#:
#: * ``unverified_value`` -- the edge's citation is ``untraced`` (a workbook cell
#:   or an assumption, tracing to no document) or there is no citation at all.
#:   The two are one gap to a reader: nothing behind this number can be read.
#: * ``no_tolerance_recorded`` -- ``min == max``. The value is sourced; the
#:   *band* is not, so every interval it feeds is a lower bound.
#:
#: * ``no_value_recorded`` -- a ``structural`` edge with no dimension at all
#:   (value source ``open``). Never a ``gap`` edge: that one's missing value is
#:   the residual a study computes. Its row's text is the edge's ``open``
#:   statement where it has one (``docs/DAG_TOPOLOGY.md``), else its name. It
#:   sorts above ``unverified_value``: a missing number is a stronger gap than
#:   a number with nothing behind it (2026-12-13).
#:
#: Why a topology-level list at all, when the excluded terms live on a study's
#: check: the DAG page's reader is looking at a topology, and a gap that is only
#: reachable by selecting the one study whose check happens to name it is a gap
#: nobody finds (the 2026-09-15 review's finding, one level up).
#: Two more since 2026-10-26 (``the_dag_draws_bodies_as_containers_and_joints_as_symbols``),
#: both facts about an edge's authoring rather than its value:
#:
#: * ``contact_kind_not_stated`` -- a gap edge with no ``interface``
#:   (``tolerance_stack.topology.INTERFACE_KINDS``): the DAG draws it as a
#:   plain dash because nobody has said what kind of contact it is.
#: * ``form_not_folded`` -- a form callout carried as a ``modifier`` on a size
#:   band. It can only tighten that band, and v0 folds the band as it is, so
#:   every interval the edge feeds may be wider than the callout allows
#:   (``docs/SOP_TOLERANCE_STACK.md``, "A form callout").
TOPOLOGY_GAP_KINDS = (
    "excluded_from_model",
    "hardware_entry",
    "no_value_recorded",
    "unverified_value",
    "no_tolerance_recorded",
    "contact_kind_not_stated",
    "form_not_folded",
)

#: The hardware register, beside the stack documents whose elements cite it
#: (``docs/tolerance_stacks/hardware_entries.json``). Resolved relative to the
#: topologies dir's parent, so a fixture tree can carry its own the way it
#: already carries its own mesh alias table.
HARDWARE_NAME = "hardware_entries.json"

#: The confidences that mean *nothing readable stands behind this number*. The
#: viewer's ``VA.needsAnnotation`` is the same pair for the same reason; it is
#: named here so :func:`topology_gaps` does not spell two literals inline.
UNVERIFIED_CONFIDENCES = ("untraced", "no_source_ref")

#: The confidence of a value Jeff ruled where no document prints one
#: (``tolerance_stack.stack.CONFIDENCES``; the SOP's "A ruling"). A zero band
#: carrying it is the ruling's value, not a tolerance nobody recorded.
RULED_CONFIDENCE = "ruled"
assert RULED_CONFIDENCE in CONFIDENCES

#: What a part's ``mesh`` block says, and the whole of it. **Every projected part
#: carries this block**, so an absent key never has to mean anything: ``installed``
#: is the fact the viewer gates its 3D affordances on (handoff
#: ``annotate_affordances_flyout_and_mesh_gating``), and ``part_id`` names the
#: installed mesh it resolved to, or is ``None``. A ``part_id`` that differs from
#: the part's own id is the alias table having done the resolving.
#:
#: The viewer needs this as a *projection* fact because it cannot compute it:
#: under drawing-checker's data mount ``docs/`` is unmounted by design, so
#: ``docs/topologies/part_mesh_aliases.json`` is unreachable from the page, and
#: ``data/meshes/<sha>/provenance.json`` is not part of any projection it reads.
#: ``apps/viewer/topology.js``'s ``VA.MESH_FACT_FIELDS`` is this tuple's
#: hand-copy, paired word for word by ``tests/test_topology_projection.py``.
MESH_FACT_FIELDS = ("installed", "part_id")

#: What one of a part's drawing-checker runs says, and the whole of it
#: (``parts[].drawing_runs`` / ``parts[].other_dash_runs``, handoff
#: ``a_part_links_to_its_drawing_before_it_has_a_tolerance``): the run's
#: directory, which is what drawing-checker addresses a run page by
#: (``VA.runUrl``); the drawing number its page 1 states; that page's
#: revision (``None`` when the title block gave none); and the date its
#: directory name opens with.
DRAWING_RUN_FIELDS = ("run_dir", "drawing", "revision", "date")

#: Where an open dimension's drawing stands (handoff
#: ``an_open_dimension_says_where_its_drawing_stands``): the one word every
#: structural edge with no ``dimension`` carries in ``edges[].drawing_status``.
#: A cited edge is not open and carries ``None``; so does a gap edge, which is
#: no part's dimension. Read off the part's two run lists
#: (:func:`part_drawing_runs`), never a second matcher:
#:
#: * ``read`` -- the part's own drawing has a drawing-checker run, filed under
#:   its own number or under the bare base (one drawing of several dashes);
#: * ``other_dash_read`` -- only a different dash number of the base has one;
#: * ``not_read`` -- the part names a drawing and nothing of its base has a run;
#: * ``no_drawing`` -- the part has no drawing number (hardware off a spec sheet);
#: * ``unknown`` -- drawing-checker's runs could not be read at all (no root, or
#:   no run in it). Never ``not_read``: an absent listing is not evidence that a
#:   drawing was never read, the same three-state rule the spec library keeps.
DRAWING_STATUSES = ("read", "other_dash_read", "not_read", "no_drawing", "unknown")

#: What one ``edges[].drawing_status`` says, and the whole of it: the word, the
#: part's drawing number (``None`` for ``no_drawing``), the newest run of it
#: (``read``) or of another dash number of it (``other_dash_read``), a
#: :data:`DRAWING_RUN_FIELDS` row or ``None``, and for ``no_drawing`` the spec
#: document the part's own cited rows read off, or ``None``.
DRAWING_STATUS_FIELDS = ("status", "drawing", "run", "spec")

#: A drawing-checker run directory opens with the run's timestamp
#: (``20261112_104250_214373-003_A.1_...``). A directory without one is not a
#: drawing run (an eval, a smoke test) and is never offered.
_RUN_STAMP = re.compile(r"^(\d{4})(\d{2})(\d{2})_\d{6}_")

#: Where the installed meshes live under a data root, and what one's sidecar is
#: called (``data/meshes/README.md``).
MESHES_SUBDIR = "meshes"
MESH_PROVENANCE_NAME = "provenance.json"

#: The alias table, beside the topology documents whose ``part`` vocabulary it
#: bridges (``docs/topologies/part_mesh_aliases.json``, handoff
#: ``mesh_part_alias_table``). Resolved relative to the topologies dir, so a
#: fixture tree carries its own table the same way it carries its own topologies.
MESH_ALIASES_NAME = "part_mesh_aliases.json"

#: How a study came out. A study that raises is a **real state the page shows**,
#: not a build failure: ``BranchAmbiguity``/``BrokenChain``/``CycleDetected``/
#: ``UnitMismatch`` all carry messages written for a human author, and an author
#: lassoing interactively will hit them constantly. Swallowing one here would
#: delete the archetype's most useful output.
STUDY_STATUSES = ("ok", "error")

# Fold outputs are rounded here, on the Python side, where the arithmetic already
# lives -- the same rule and the same two constants as
# `scripts/build_viewer_projection.py`, so a number printed on one page reads
# identically on the other. Dimension nominal/min/max are NEVER touched: those
# are transcribed values and ride through verbatim.
INTERVAL_DECIMALS = 6
COEFFICIENT_DECIMALS = 9


# ---------------------------------------------------------------------------
# The rail serialisation
# ---------------------------------------------------------------------------


class Layout:
    """A serialised graph: ordered rows, the rails they sit on, and the curves.

    Three lists, and the renderer needs nothing else:

    ``rows``
        In display order, top to bottom. Every row carries its ``column``, so a
        grid row and its rail mark share one y and one x by construction.
    ``rails``
        ``{column, start, end}`` spans, inclusive of both row indices. A rail is
        one continuous vertical line; a column may hold **several** disjoint
        rails once a branch has ended and its column been reused, which is why
        this is a list of spans and not a per-column extent.
    ``links``
        The two places a rail changes column: a ``branch`` fan-out at a branch
        node's row, and a ``close`` curve from a loop-closing edge back up to the
        node it lands on.
    """

    def __init__(self) -> None:
        self.rows: List[Dict[str, Any]] = []
        self.rails: List[Dict[str, int]] = []
        self.links: List[Dict[str, Any]] = []
        self.columns = 0
        #: One of :data:`COLUMN_ORDERS` -- how the column ids below were put in
        #: the order they are in. Written by :func:`order_columns`, which every
        #: serialisation ends with, so it is never absent.
        self.column_order = COLUMN_ORDERS[0]
        #: :func:`body_spans` over the finished rows: where each body's
        #: container is drawn. Empty when the topology declares no bodies (and
        #: always, for a chain's one-rail layout).
        self.bodies: List[Dict[str, Any]] = []

    def as_dict(self) -> Dict[str, Any]:
        return {
            "columns": self.columns,
            "column_order": self.column_order,
            "rows": self.rows,
            "rails": self.rails,
            "links": self.links,
            "bodies": self.bodies,
        }


class _Serializer:
    """The column bookkeeping behind :func:`serialize_topology`.

    A class rather than a nest of closures because the free-column list, the
    open-rail table and the row list are one piece of state with four operations
    on it, and the invariant that matters -- *a column allocated at a branch node
    is not handed to anything inside the branch that runs first* -- is a
    statement about that state.
    """

    def __init__(self) -> None:
        self.layout = Layout()
        self._free: List[int] = []
        self._open: Dict[int, Dict[str, int]] = {}

    # -- columns ----------------------------------------------------------

    def allocate(self, start_row: int, avoid: Optional[int] = None) -> int:
        """Open a rail in the lowest free column, starting at ``start_row``.

        ``start_row`` is the row of the node the branch fans out of, **not** the
        branch's first row: the rail has to be drawn from the fork downwards, or
        the reader cannot see where the branch left from. That is also why the
        allocation happens before the walk recurses -- see
        :func:`serialize_topology`.

        ``avoid`` is never handed out: the column of the node an edge on this
        rail closes back onto (:meth:`allocate_clear` says why).
        """
        usable = [c for c in self._free if c != avoid]
        if usable:
            column = min(usable)
            self._free.remove(column)
            heapq.heapify(self._free)
        else:
            column = self.layout.columns
            self.layout.columns += 1
        rail = {"column": column, "start": start_row, "end": start_row}
        self.layout.rails.append(rail)
        self._open[column] = rail
        return column

    def allocate_clear(self, start_row: int, avoid: Optional[int] = None) -> int:
        """Open a rail from an EARLIER row: the lowest free column no rail has
        used at or below ``start_row``, else a fresh one.

        :meth:`allocate` may hand back any free column because its fork is the
        row just emitted, so nothing below it has been drawn yet. A deferred
        edge (:func:`serialize_topology`, bodies) forks from a node emitted
        rows ago, and a column released in between may hold a rail across
        exactly those rows -- reusing it would draw two rails on one line.

        ``avoid`` is a column the edge must not take: the column of the node
        a deferred edge CLOSES on. A close on its own column is a straight
        vertical curve laid over every rail in that column between its two
        rows, which on the merged model hid a whole leg from the pointer.
        """
        last: Dict[int, int] = {}
        for rail in self.layout.rails:
            last[rail["column"]] = max(last.get(rail["column"], -1), rail["end"])
        clear = [c for c in self._free
                 if last.get(c, -1) < start_row and c != avoid]
        if not clear:
            column = self.layout.columns
            self.layout.columns += 1
        else:
            column = min(clear)
            self._free.remove(column)
            heapq.heapify(self._free)
        rail = {"column": column, "start": start_row, "end": start_row}
        self.layout.rails.append(rail)
        self._open[column] = rail
        return column

    def release(self, column: int) -> None:
        """Close the rail in ``column``; the column becomes reusable.

        It does **not** touch the rail's ``end``: that was set by the last row
        actually emitted in this column, and extending it to "wherever the walk
        happens to be now" would draw a line past the branch it belongs to.
        """
        self._open.pop(column)
        heapq.heappush(self._free, column)

    def _extend(self, column: int) -> None:
        self._open[column]["end"] = len(self.layout.rows) - 1

    # -- rows -------------------------------------------------------------

    def node_row(self, node: Node, column: int, branch: bool,
                 body: Optional[str] = None) -> int:
        row = len(self.layout.rows)
        self.layout.rows.append({
            "row": row,
            "kind": "node",
            "id": node.id,
            "column": column,
            "branch": branch,
            # The body whose block this row is drawn in (`body_spans`): a node's
            # own body, or for a joint node -- on two bodies -- the one the walk
            # was in when it got there. `null` with no bodies declared.
            "body": body,
        })
        self._extend(column)
        return row

    def edge_row(self, edge: Edge, column: int, entered_at: str,
                 left_at: str, closes_row: Optional[int],
                 closes_column: Optional[int], body: Optional[str] = None) -> int:
        row = len(self.layout.rows)
        self.layout.rows.append({
            "row": row,
            "kind": "edge",
            "id": edge.id,
            "column": column,
            # Which way the WALK crossed it, which is not the same as the edge's
            # own orientation and is not a sign: a study's sign is its own, and
            # comes from `Contribution`. This pair is here so a row can say which
            # interface it left and which it reached, in the order the page reads.
            "entered_at": entered_at,
            "left_at": left_at,
            # The row/column of the already-emitted node this edge lands back on,
            # when it closes a loop. `null` for every edge that extends the walk.
            "closes_row": closes_row,
            "closes_column": closes_column,
            # `Topology.edge_body`: the body this edge lies inside, `null` for a
            # joint between two bodies (and for every edge with none declared).
            "body": body,
        })
        self._extend(column)
        return row


def _as_layout_dict(layout: Any) -> Dict[str, Any]:
    """A :class:`Layout` or an already-serialised one, as the plain dict."""
    return layout.as_dict() if isinstance(layout, Layout) else layout


def layout_crossings(layout: Any) -> Dict[str, int]:
    """How many times a drawn line crosses a rail it has no business touching.

    The legibility number, in three terms, because they are three different
    lines and a reader who loses one of them loses a different thing:

    ``branch``
        a fan-out curve at a fork, drawn across a rail standing between the
        fork's column and the freshly allocated one. **Rails opened at the same
        fork do not count**: a fan-out into five columns is one junction, and
        reading it as ten crossings would say the picture is worse the more
        honestly it draws a branch point.
    ``close``
        a loop-closing curve, drawn from its edge's row back up to the node it
        lands on, across any rail that occupies a column between the two and is
        on screen anywhere in that row span.
    ``leader``
        a node's leader line, which leaves its dot towards the grid --
        ``apps/viewer/topology.js`` mirrors the columns (``VA.spineRight``), so
        "towards the grid" is **towards column 0** here -- and crosses every
        rail in a smaller column that spans the node's row.

    All three are counted per RAIL, not per column: a reused column holds
    several disjoint rails and a line only crosses the one that is on screen at
    its row.

    One honest approximation, in the leader term: the page draws a leader for
    every *non-internal* node (``VA.gridPlan``), and which nodes those are is a
    fact about the topology's parts, not about a layout. So this counts a leader
    for every node row -- a superset, and a monotone one, since dropping rows
    from the sum cannot make a worse order look better. Measured on the live
    ``pitch_system`` as allocated: 52 here against the 43 the page actually
    draws.
    """
    d = _as_layout_dict(layout)
    rows = d.get("rows") or []
    rails = d.get("rails") or []
    links = d.get("links") or []
    counts = {"branch": 0, "close": 0, "leader": 0}
    for link in links:
        lo, hi = sorted((link["from_column"], link["to_column"]))
        top, bottom = sorted((link["row"], link["to_row"]))
        for rail in rails:
            if not lo < rail["column"] < hi:
                continue
            if link["kind"] == "branch":
                if rail["start"] == link["row"]:
                    continue        # a sibling of this very fan-out
                if rail["start"] <= link["row"] <= rail["end"]:
                    counts["branch"] += 1
            elif max(rail["start"], top) <= min(rail["end"], bottom):
                counts["close"] += 1
    for row in rows:
        if row["kind"] != "node":
            continue
        for rail in rails:
            if (rail["column"] < row["column"]
                    and rail["start"] <= row["row"] <= rail["end"]):
                counts["leader"] += 1
    return counts


def _crossing_incidences(layout: Layout) -> Tuple[Dict[Tuple[int, int], int],
                                                  Dict[int, List[Tuple[int, int, int]]]]:
    """:func:`layout_crossings`' answer, re-expressed as facts about COLUMN IDS.

    Whether a line crosses a rail is two questions multiplied together: a
    vertical one -- does the rail span the row -- and a horizontal one -- is its
    column between the line's. Renumbering the columns cannot move a row, so the
    vertical half is the same for every permutation and is worth computing once:

    ``leaders[(c, d)]``
        how many (node row in column ``d``, rail in column ``c`` spanning it)
        pairs there are. The pair crosses when ``c`` ends up nearer the trunk
        than ``d``.
    ``triples[x]``
        for each column ``x``, the ``(other_end, rail_column, count)`` rows of
        every link with ``x`` at one end. The triple crosses when the rail's
        column ends up strictly between the link's two.

    That is the whole objective as a function of the ordering alone, which is
    what makes a 9!-wide search affordable.
    """
    leaders: Dict[Tuple[int, int], int] = {}
    triples: Dict[int, List[Tuple[int, int, int]]] = {}
    pairs: Dict[Tuple[int, int, int], int] = {}
    for link in layout.links:
        a, b = link["from_column"], link["to_column"]
        if a == b:
            continue
        top, bottom = sorted((link["row"], link["to_row"]))
        for rail in layout.rails:
            column = rail["column"]
            if column in (a, b):
                continue            # never strictly between its own endpoints
            if link["kind"] == "branch":
                if rail["start"] == link["row"]:
                    continue
                spans = rail["start"] <= link["row"] <= rail["end"]
            else:
                spans = max(rail["start"], top) <= min(rail["end"], bottom)
            if spans:
                key = (min(a, b), max(a, b), column)
                pairs[key] = pairs.get(key, 0) + 1
    for (a, b, column), count in pairs.items():
        triples.setdefault(a, []).append((b, column, count))
        triples.setdefault(b, []).append((a, column, count))
    for row in layout.rows:
        if row["kind"] != "node":
            continue
        for rail in layout.rails:
            if rail["column"] == row["column"]:
                continue
            if rail["start"] <= row["row"] <= rail["end"]:
                key = (rail["column"], row["column"])
                leaders[key] = leaders.get(key, 0) + 1
    return leaders, triples


def _shortest_first(layout: Layout) -> List[int]:
    """The non-trunk column ids, shortest leg nearest the trunk.

    Jeff's own words, on the real ``pitch_system`` (2026-09-30): *"moving the
    shorter legs to be closer to the trunk would help a lot"*. A column's leg
    length is the last row it reaches -- the bottom of its lowest rail, since a
    reused column holds several and they travel together -- and the allocated id
    breaks the tie, so this is total and deterministic.
    """
    ends: Dict[int, int] = {}
    for rail in layout.rails:
        ends[rail["column"]] = max(ends.get(rail["column"], -1), rail["end"])
    return sorted((c for c in range(layout.columns) if c != TRUNK_COLUMN),
                  key=lambda c: (ends.get(c, -1), c))


def _best_order(layout: Layout, candidates: Sequence[int]) -> Tuple[List[int], str]:
    """Search the orderings of ``candidates`` for one that crosses least.

    Depth-first over positions, nearest the trunk first, with the running cost
    accumulated as each column is placed: a column's own cost is settled the
    moment it is placed, because every leader pair and every link triple it
    takes part in is decided by which of its members was placed last. Costs are
    non-negative, so a partial order already at or above the best complete one
    can be abandoned -- and the bound starts at the heuristic's own score, which
    is why this is cheap enough to run inside ``pytest``.

    Ties go to the order enumerated first, and ``candidates`` arrives in
    shortest-first order, so a tie reads as Jeff's rule wherever the count does
    not care. The exact minimum is therefore never worse than the heuristic and
    agrees with it whenever both are available.
    """
    leaders, triples = _crossing_incidences(layout)
    n = len(candidates)
    if n < 2:
        return list(candidates), COLUMN_ORDERS[0]

    def score(order: Sequence[int]) -> int:
        position = {TRUNK_COLUMN: 0}
        for i, column in enumerate(order, start=1):
            position[column] = i
        total = 0
        for (c, d), count in leaders.items():
            if position[c] < position[d]:
                total += count
        for x, rows in triples.items():
            for other, rail_column, count in rows:
                if position[x] > position[other] and position[x] > position[rail_column] \
                        and position[rail_column] > position[other]:
                    total += count
        return total

    heuristic = list(candidates)
    best_order = heuristic
    best = score(heuristic)
    if n > EXACT_ORDER_MAX_COLUMNS:
        return _improved(heuristic, score), COLUMN_ORDERS[1]

    placed = [TRUNK_COLUMN]
    position = {TRUNK_COLUMN: 0}
    chosen: List[int] = []
    remaining = list(candidates)

    def step_cost(x: int) -> int:
        cost = 0
        for p in placed:
            cost += leaders.get((p, x), 0)
        for other, rail_column, count in triples.get(x, ()):
            # `x` is the last of the three placed, so the triple crosses exactly
            # when the rail's column was placed after the link's far end.
            if other in position and rail_column in position \
                    and position[rail_column] > position[other]:
                cost += count
        return cost

    def descend(running: int) -> None:
        nonlocal best, best_order
        if not remaining:
            if running < best:
                best = running
                best_order = list(chosen)
            return
        for i in range(len(remaining)):
            x = remaining.pop(i)
            cost = running + step_cost(x)
            if cost < best:
                position[x] = len(placed)
                placed.append(x)
                chosen.append(x)
                descend(cost)
                chosen.pop()
                placed.pop()
                del position[x]
            remaining.insert(i, x)

    descend(0)
    return best_order, COLUMN_ORDERS[0]


def _improved(order: Sequence[int], score: Any) -> List[int]:
    """Past the exact search, the shortest-first order improved by moving ONE
    column at a time: take the first column, nearest the trunk first, whose
    move to some other position lowers the count, make the first such move,
    and start again; stop when no single move helps. Deterministic, never
    worse than where it started, and still a heuristic -- a local minimum,
    which is why ``column_order`` keeps saying ``shortest_first``.

    Added with body-major walking (2026-10-26): the merged product model is
    the one topology past the exact width, and its deferred joint rails cross
    170 times in shortest-first order and 109 after this pass, in well under a
    second.
    """
    current = list(order)
    best = score(current)
    moved = True
    while moved:
        moved = False
        for i, column in enumerate(current):
            rest = current[:i] + current[i + 1:]
            for j in range(len(rest) + 1):
                if j == i:
                    continue
                candidate = rest[:j] + [column] + rest[j:]
                value = score(candidate)
                if value < best:
                    best, current, moved = value, candidate, True
                    break
            if moved:
                break
    return current


def order_columns(layout: Layout) -> Layout:
    """Renumber the columns so the picture crosses itself as little as possible.

    The walk (:func:`serialize_topology`) allocates the lowest free column at
    every fork, which is a claim about *when* a branch opened and a very poor
    claim about where it should be drawn: on the live ``pitch_system`` the two
    branches opened at row 0 run almost the whole diagram and sit nearest the
    trunk, so every later fork's rail is opened outside them and every one of
    its links hops over both. Jeff, with that diagram in front of him
    (2026-09-30): *"When possible, rearrange the dag to minimize self-crossings
    (makes it hard to trace the lines) ... moving the shorter legs to be closer
    to the trunk would help a lot."* That is the ruling item 2 of
    ``docs/strategy/BRIEF_20260914_dag_layout_geometry_tradeoffs.md`` was
    waiting for: column order **may** be chosen.

    So the walk is untouched and this is a second pass over its output --
    a **permutation of the column ids**, applied to every field that holds one.
    A renumbering is a bijection on column indices, exactly as the page's own
    right-justifying mirror is, so rail continuity, column reuse and the
    one-dashed-curve-per-cycle invariant all survive it untouched: they are
    properties of which column a row is on *relative to the others*, and every
    one of those relations is carried through. The trunk -- the column of the
    walk's first node -- stays :data:`TRUNK_COLUMN`, because the page mirrors it
    to the right-hand edge and the spine is the one column whose place is
    already decided.

    What it is **not** is a solver and not a layout engine. The objective is
    :func:`layout_crossings`' three terms, equally weighted; the search is
    exhaustive up to :data:`EXACT_ORDER_MAX_COLUMNS` non-trunk columns and
    Jeff's shortest-leg-first rule beyond it, and ``layout.column_order`` says
    which, so a wide diagram never claims a minimum it did not prove. The
    trade, which Jeff accepted when he asked for this: column order is now a
    function of the whole graph, so **adding one edge can re-order the
    columns**. The ROOT is still never chosen by heuristic -- the author's
    document order picks it, and that is what stops the picture moving for
    unrelated reasons.
    """
    candidates = _shortest_first(layout)
    order, how = _best_order(layout, candidates)
    layout.column_order = how
    renumbered = {TRUNK_COLUMN: TRUNK_COLUMN}
    for index, column in enumerate(order, start=1):
        renumbered[column] = index
    for row in layout.rows:
        row["column"] = renumbered[row["column"]]
        if row.get("closes_column") is not None:
            row["closes_column"] = renumbered[row["closes_column"]]
    for rail in layout.rails:
        rail["column"] = renumbered[rail["column"]]
    for link in layout.links:
        link["from_column"] = renumbered[link["from_column"]]
        link["to_column"] = renumbered[link["to_column"]]
    return layout


def serialize_topology(topology: Topology) -> Layout:
    """Depth-first serialisation of a whole topology, with rail continuity.

    The rule, which is the brief's suggestion verified against the pitch system:
    **a branch keeps its column until it rejoins or ends.** Concretely --

    * the walk starts at the topology's **first node in document order**, and
      continues from any node still unvisited when that walk finishes (a
      topology with two components serialises as two blocks rather than
      silently dropping one). The author's node order is therefore the layout's
      spine: put the datum first and the page reads from it downwards. That is a
      deliberate refusal to be clever -- a heuristic root ("lowest degree",
      "most-cited") would move the whole picture when an unrelated edge is
      added, and the author already ordered the document.
    * at a node with k unwalked edges, the first continues in the node's own
      column and the other k-1 each get a fresh column, **all allocated before
      the recursion**. Allocating lazily is the bug that looks correct: branch 2
      would take a column branch 1's subtree had already used and released, and
      its rail -- which starts back up at the fork -- would be drawn straight
      through branch 1's rows.
    * an edge whose far node is already emitted is a **loop closure**. It gets a
      row and a ``close`` link back up to that node; it does not re-walk it.

    Every node and every edge of the topology gets exactly one row. That is what
    makes the grid an index of the document rather than a view of part of it.

    What the allocation above decides is **which rows share a rail**; it does
    not decide where that rail is drawn. :func:`order_columns` runs over the
    finished walk and renumbers the non-trunk columns to cross as little as
    possible -- shortest leg nearest the trunk -- and that is the pass the
    picture's left-to-right order comes out of. Eager allocation is still what
    keeps branch 2 off branch 1's rows; it is simply no longer also a claim
    about distance from the spine.
    """
    ser = _Serializer()
    visited: Dict[str, int] = {}
    used: set = set()
    # `Topology.branch_nodes()`, not a second `> 2` here: the grid row's fork
    # marker and the preview pane's BRANCH POINT chip are the same claim read off
    # two projection fields (`layout.rows[].branch` and `nodes[].branch`), and
    # this is what stops them being two rules. Pinned over every topology by
    # `test_every_fork_mark_is_one_of_the_topologys_own_branch_nodes`.
    branch_nodes = set(topology.branch_nodes())

    # Bodies (the_dag_draws_bodies_as_containers_and_joints_as_symbols,
    # 2026-10-26): with `bodies[]` declared the walk is BODY-MAJOR, so every
    # body's rows are one block the page can draw a container behind. At a node
    # the walk takes only the edges inside the body it is in; every other edge
    # there -- a joint, or an edge of the other body a joint node is on -- is
    # DEFERRED, and walked from that node once the body is finished: the edges
    # of the body just started first, so it closes up, and otherwise the most
    # recently deferred, whose fork is nearest and whose rail is therefore
    # shortest (`next_deferred`; first-in-first-out measured 364 crossings on
    # the merged model against 170 for this, before ordering). A deferred edge forks from
    # a row emitted earlier, so its rail takes a column that is clear below that
    # row (`allocate_clear`). With no bodies declared nothing is deferred and
    # the walk is the one this function always did.
    has_bodies = bool(topology.bodies)
    deferred: List[Tuple[str, Edge]] = []
    started: List[str] = []

    def edge_block(edge: Edge) -> Optional[str]:
        return topology.edge_body(edge) if has_bodies else None

    def enter_body(node_id: str, inside: Optional[str]) -> Optional[str]:
        """The body a walk arriving at ``node_id`` continues in: the edge's own
        when it lies inside one, else the node's first body not yet drawn."""
        if not has_bodies:
            return None
        if inside is not None:
            return inside
        bodies = topology.node_bodies(node_id)
        fresh = [b for b in bodies if b not in started]
        return (fresh or list(bodies) or [None])[0]

    def start(body: Optional[str]) -> None:
        if body is not None and body not in started:
            started.append(body)

    # `walk_order: "authored"` (2026-11-08,
    # the_end_stop_model_names_its_datums_right_and_folds_its_riders): the
    # document is the reading order -- bodies in `bodies[]` order and, inside a
    # body, parts in its `parts` order. It only breaks ties the walk above
    # leaves open (which edge at a node goes first, which deferred edge is
    # walked next), so the author re-orders the page by re-ordering the
    # document. Not the default: on the product model it widens the walk and
    # raises its crossings (pinned in tests/test_topology_projection.py).
    authored = has_bodies and topology.walk_order == "authored"
    body_rank = {b.id: i for i, b in enumerate(topology.bodies)}
    part_rank = {p: i for b in topology.bodies for i, p in enumerate(b.parts)}

    def part_order(near_id: str, edge: Edge) -> int:
        """Where the part ``edge`` leads into stands in its body's ``parts``:
        the far node's earliest part the near node is not on, else the edge's
        own part (or the near node's), so staying on a part comes first."""
        near = topology.node(near_id).parts
        into = [part_rank[p] for p in topology.node(edge.other_end(near_id)).parts
                if p not in near and p in part_rank]
        if into:
            return min(into)
        own = [edge.part] if edge.part else list(near)
        return min((part_rank[p] for p in own if p in part_rank), default=0)

    def target_body(near_id: str, edge: Edge) -> Optional[str]:
        """The body walking ``edge`` from ``near_id`` enters."""
        return edge_block(edge) or enter_body(edge.other_end(near_id), None)

    def next_deferred() -> int:
        """The current body's own edges first, so it closes up; else the most
        recently deferred, whose fork is nearest and whose rail is therefore
        shortest. ``authored``: the body's own edges by its parts order, then
        the edge into the earliest authored body not yet drawn, entering at
        its earliest authored part, before the nearest fork. Ties keep the
        order the default has: the earlier deferral inside the body, the later
        across."""
        focus = started[-1] if started else None
        if not authored:
            for i, (_, edge) in enumerate(deferred):
                if edge.id not in used and edge_block(edge) == focus:
                    return i
            return len(deferred) - 1
        live = [i for i, (_, edge) in enumerate(deferred) if edge.id not in used]
        own = [i for i in live if edge_block(deferred[i][1]) == focus]
        if own:
            return min(own, key=lambda i: (part_order(*deferred[i]), i))
        fresh = [i for i in live if target_body(*deferred[i]) not in started]
        if fresh:
            return min(fresh, key=lambda i: (body_rank.get(target_body(*deferred[i]), 0),
                                             part_order(*deferred[i]), -i))
        return len(deferred) - 1

    def walk(node: Node, column: int, body: Optional[str] = None) -> None:
        pending = [e for e in topology.incident(node.id) if e.id not in used]
        if has_bodies:
            deferred.extend((node.id, e) for e in pending
                            if edge_block(e) is None or edge_block(e) != body)
            pending = [e for e in pending
                       if edge_block(e) is not None and edge_block(e) == body]
            if authored:
                pending.sort(key=lambda e: part_order(node.id, e))
        # Claimed up front, all of them: a deeper walk that reaches one of these
        # edges from its far end must NOT consume it, or the branch this node
        # already allocated a column for would silently vanish from the page.
        for edge in pending:
            used.add(edge.id)
        fork_row = visited[node.id]

        def lands_on(edge: Edge) -> Optional[int]:
            """The column of the already-drawn node ``edge`` closes onto."""
            far_id = edge.other_end(node.id)
            return (ser.layout.rows[visited[far_id]]["column"]
                    if far_id in visited else None)

        # An edge that would close back onto a node in THIS column goes last,
        # and onto a column of its own: on its node's column it is a straight
        # vertical curve laid over every rail there between its two rows. A
        # stable sort, so a walk with no such edge is the walk it always was.
        pending.sort(key=lambda e: lands_on(e) == column)
        columns = [column]
        if pending and lands_on(pending[0]) == column:
            columns = []
        for edge in pending[len(columns):]:
            branch_column = ser.allocate(fork_row, avoid=lands_on(edge))
            ser.layout.links.append({
                "kind": "branch",
                "row": fork_row,
                "from_column": column,
                "to_row": fork_row,
                "to_column": branch_column,
            })
            columns.append(branch_column)

        for edge, edge_column in zip(pending, columns):
            step(node, edge, edge_column, body)
            if edge_column != column:
                ser.release(edge_column)

    def step(node: Node, edge: Edge, edge_column: int,
             body: Optional[str]) -> None:
        """One edge out of ``node`` on ``edge_column``: its row, then the far
        node's row and the walk on from it -- or a ``close`` back up to it."""
        far_id = edge.other_end(node.id)
        closing = far_id in visited
        row = ser.edge_row(
            edge, edge_column, entered_at=node.id, left_at=far_id,
            closes_row=visited.get(far_id) if closing else None,
            closes_column=(ser.layout.rows[visited[far_id]]["column"]
                           if closing else None),
            body=edge_block(edge),
        )
        if closing:
            ser.layout.links.append({
                "kind": "close",
                "row": row,
                "from_column": edge_column,
                "to_row": visited[far_id],
                "to_column": ser.layout.rows[visited[far_id]]["column"],
            })
            return
        far = topology.node(far_id)
        far_body = enter_body(far_id, edge_block(edge)) if has_bodies else body
        start(far_body)
        visited[far_id] = ser.node_row(
            far, edge_column, branch=far_id in branch_nodes, body=far_body)
        walk(far, edge_column, far_body)

    def drain() -> None:
        while deferred:
            node_id, edge = deferred.pop(next_deferred())
            if edge.id in used:
                continue
            used.add(edge.id)
            fork_row = visited[node_id]
            fork_column = ser.layout.rows[fork_row]["column"]
            far_id = edge.other_end(node_id)
            lands = (ser.layout.rows[visited[far_id]]["column"]
                     if far_id in visited else None)
            edge_column = ser.allocate_clear(fork_row, avoid=lands)
            ser.layout.links.append({
                "kind": "branch",
                "row": fork_row,
                "from_column": fork_column,
                "to_row": fork_row,
                "to_column": edge_column,
            })
            start(edge_block(edge))
            step(topology.node(node_id), edge, edge_column, edge_block(edge))
            ser.release(edge_column)

    # The walk starts at the first node in document order -- `authored`: the
    # first one on the first body's first part.
    first_part = topology.bodies[0].parts[0] if authored else None
    starts = sorted(topology.nodes, key=lambda n: first_part not in n.parts)
    for node in starts:
        if node.id in visited:
            continue
        column = ser.allocate(len(ser.layout.rows))
        body = enter_body(node.id, None)
        start(body)
        visited[node.id] = ser.node_row(
            node, column, branch=node.id in branch_nodes, body=body)
        walk(node, column, body)
        ser.release(column)
        drain()

    layout = order_columns(ser.layout)
    layout.bodies = body_spans(layout.rows)
    return layout


def body_spans(rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Per body, the blocks of the walk it is drawn as: every maximal run of
    consecutive rows tagged with that body, as ``{body, start, end, lo, hi}``
    -- first and last row, leftmost and rightmost column (as serialised, before
    the page mirrors them). Body-major walking makes that one span per body on
    every committed topology (pinned); a list, because a body whose rows only
    meet through another body's nodes can be reopened, and a container drawn
    over the gap would claim rows it does not hold.

    ``apps/viewer/topology.js``'s ``VA.bodySpans`` re-derives the same list
    from a layout's rows (the fast tier pins the two equal), because a hidden
    or collapsed walk has rows this function never saw."""
    spans: List[Dict[str, Any]] = []
    for row in rows:
        body = row.get("body")
        last = spans[-1] if spans else None
        if body is None:
            continue
        if last is not None and last["body"] == body and last["end"] == row["row"] - 1:
            last["end"] = row["row"]
            last["lo"] = min(last["lo"], row["column"])
            last["hi"] = max(last["hi"], row["column"])
        else:
            spans.append({"body": body, "start": row["row"], "end": row["row"],
                          "lo": row["column"], "hi": row["column"]})
    return spans


def serialize_chain(chain: Sequence[Contribution]) -> Layout:
    """The same row model over one study's ordered chain: a single rail.

    A chain **is** linear -- that is what :func:`~tolerance_stack.topology.traverse`
    guarantees and what ``BranchAmbiguity`` exists to enforce -- so this is the
    degenerate case of :func:`serialize_topology` with one column, and it is
    written out rather than derived from it so the two cannot disagree about the
    row model. Rows come out ``node, edge, node, edge, ..., node``, in the order
    the sum runs, which is the order ``StudyResult.chain`` is in.
    """
    ser = _Serializer()
    layout = ser.layout
    if not chain:
        return layout
    column = ser.allocate(0)
    ser.layout.rows.append({
        "row": 0, "kind": "node", "id": chain[0].entered_at,
        "column": column, "branch": False,
    })
    ser._extend(column)
    for contribution in chain:
        ser.layout.rows.append({
            "row": len(layout.rows), "kind": "edge", "id": contribution.edge.id,
            "column": column, "entered_at": contribution.entered_at,
            "left_at": contribution.left_at,
            "closes_row": None, "closes_column": None,
        })
        ser._extend(column)
        ser.layout.rows.append({
            "row": len(layout.rows), "kind": "node", "id": contribution.left_at,
            "column": column, "branch": False,
        })
        ser._extend(column)
    ser.release(column)
    return order_columns(layout)


# ---------------------------------------------------------------------------
# serialising the model objects
# ---------------------------------------------------------------------------


def rounded(values: Dict[str, float], decimals: int = INTERVAL_DECIMALS
            ) -> Dict[str, float]:
    return {k: (round(v, decimals) if isinstance(v, float) else v)
            for k, v in values.items()}


def as_plain(obj: Any) -> Any:
    """A dataclass (``Dimension``, ``SourceRef``, ``SourceExport``) as JSON.

    ``dataclasses.asdict`` recurses, which is what is wanted here: a dimension's
    citation and that citation's export block come through with every field, so
    the preview pane reads the same ``source_ref`` shape ``results.json`` gives
    the stack viewer and reuses its renderers unchanged.
    """
    return None if obj is None else dataclasses.asdict(obj)


def value_source(edge: Edge) -> str:
    """One of :data:`VALUE_SOURCES`, from which key the document wrote."""
    if edge.dimension is None:
        return "derived" if edge.kind == "gap" else "open"
    return "stack_ref" if edge.dimension_ref else "inline"


def crop_key(topology: Topology, edge: Edge,
             rate_source_ref: Any = None) -> Optional[Dict[str, str]]:
    """This edge's crop-lookup key in ``crops.json`` -- two disjoint spaces.

    A ``dimension_ref`` edge re-expresses a committed stack element -- same id,
    same citation, same crop -- so it addresses ``crops.json``'s existing
    ``by_stack`` space, keyed ``{stack, element}``, exactly as before (the
    topology handoff's lesson, section 6). The stack **id** is taken from the
    referenced file's own ``id`` field, not from its filename: ``by_stack`` is
    keyed by ``raw["id"]`` (``scripts/build_viewer_crops.py``), and the two
    agree today only by convention.

    An **inline** edge is in no stack, so it cannot use that space at all --
    not merely "should not": a topology's own id can equal a stack's
    (``vpa_output_to_pitch_plate`` names both today), and an edge id landing in
    that same stack's element-keyed bucket would silently collide with one of
    its elements. So an inline edge whose dimension carries a croppable
    ``source_ref`` (:func:`~build_viewer_crops.croppable`, imported here as
    ``_croppable``) addresses a **separate** space instead,
    keyed ``{topology, edge}`` by this topology's own id and the edge's own id.
    ``scripts/build_viewer_crops.py`` resolves it into ``crops.json``'s
    ``by_topology``; the viewer's existing ``VA.cropFor`` reads only
    ``by_stack`` and does not (yet) look there -- see this handoff's lesson for
    what ``viewer_v2_single_nav`` needs to add.

    Neither space covers a workbook/assumed inline dimension, or a derived gap
    (no dimension at all): both are ``None`` here, and legitimately so -- the
    crops builder reports the workbook/assumed case as unresolvable with a
    reason, exactly like a spreadsheet-sourced stack element does today.
    """
    ref = edge.dimension_ref
    if ref:
        stack_path = REPO_ROOT / ref["stack"]
        if not stack_path.exists():
            return None
        raw = json.loads(stack_path.read_text(encoding="utf-8"))
        return {"stack": raw["id"], "element": ref["element"]}
    dimension = edge.dimension
    if dimension is None:
        # An edge with no value of its own but a rate per length
        # (``per_length``) crops that rate's citation, into the same
        # ``by_topology`` space (``scripts/build_viewer_crops.py`` reads it
        # there).
        if _croppable(rate_source_ref):
            return {"topology": topology.id, "edge": edge.id}
        return None
    if not _croppable(dimension.source_ref):
        return None
    return {"topology": topology.id, "edge": edge.id}


def confidence_of(dimension: Any) -> Optional[str]:
    """The citation's confidence, ``no_source_ref`` when there is none.

    ``None`` -- and only ``None`` -- for a **derived** gap, which carries no
    dimension at all. That is a different fact from "a dimension with no
    citation", and the two must not render alike: one is the answer a study
    computes, the other is an unsourced number.
    """
    if dimension is None:
        return None
    return dimension.source_ref.confidence if dimension.source_ref else "no_source_ref"


# ---------------------------------------------------------------------------
# Mesh availability: is there a 3D model of this part to open?
# ---------------------------------------------------------------------------
#
# Stamped at build time so the viewer can offer an "open this part in 3D"
# affordance ONLY where opening it would land on something (handoff
# `annotate_affordances_flyout_and_mesh_gating`). Two installed meshes and one
# alias at 2026-09-14 against ~29 topology parts: nearly every such link
# dead-ended in the annotator's empty state, which is exactly the dead link a
# UI must not offer.
#
# The resolution order is `apps/annotate/commands.js`'s `resolveMeshIdentifier`,
# mirrored: direct sha256, then direct `part_id`, then the alias table, then
# nothing. NEVER fuzzy -- a part whose identity is not evidenced has no mesh,
# and the honest fix is an evidenced alias entry, not a prefix match. The sha256
# pass is carried even though a topology `part` id is not a hash, because that
# function is the contract and half-mirroring it is how the two drift apart.


def installed_meshes(meshes_dir: Optional[Path]) -> List[Dict[str, str]]:
    """``[{sha256, part_id}]`` for every installed mesh, in directory order.

    ``data/meshes/<source_step_sha256>/provenance.json`` is the sidecar
    (``data/meshes/README.md``); the directory name is the sha and the sidecar
    repeats it. A mesh dir with no readable sidecar is **skipped, not guessed
    at** -- an unnamed mesh cannot be claimed as any part.
    """
    if meshes_dir is None or not meshes_dir.is_dir():
        return []
    meshes: List[Dict[str, str]] = []
    for entry in sorted(meshes_dir.iterdir()):
        sidecar = entry / MESH_PROVENANCE_NAME
        if not entry.is_dir() or not sidecar.is_file():
            continue
        try:
            raw = json.loads(sidecar.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        part_id = raw.get("part_id")
        if not part_id:
            continue
        meshes.append({"sha256": raw.get("source_step_sha256") or entry.name,
                       "part_id": part_id})
    return meshes


def load_mesh_aliases(topologies_dir: Path) -> List[Dict[str, str]]:
    """The declared alias table's entries, or ``[]`` when there is no table."""
    path = topologies_dir / MESH_ALIASES_NAME
    if not path.is_file():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return list(raw.get("aliases") or [])


#: The map's layout file beside a model: ``map_<topology id>.json``
#: (the_map_draws_the_end_stop_model, 2026-11-16). A part's place on a coarse
#: grid, one entry per top-level part; everything else the map draws is
#: computed in the browser (``apps/viewer/map.js``; docs/DAG_TOPOLOGY.md,
#: "The map"). Not ``topology_<id>.map.json``: every reader of the directory
#: globs ``topology_*.json`` for the models themselves.
MAP_NAME = "map_{topology_id}.json"
SCHEMA_MAP = "joby.tolerance_stack/topology_map/v0"


def map_path(topologies_dir: Path, topology_id: str) -> Path:
    return topologies_dir / MAP_NAME.format(topology_id=topology_id)


def outlined_assemblies(topology: Topology) -> List[str]:
    """The assemblies the map draws as a labelled outline and no box
    (an_assembly_is_an_outline_and_its_parts_may_sit_in_two_bodies,
    2026-11-19): a part with parts and no feature of its own. An assembly
    that still owns a node keeps its box inside its outline. The browser
    reads the same rule off the model view (``VA.mapLayout``)."""
    return [p.id for p in topology.parts
            if topology.children_of(p.id) and not topology.nodes_on_part(p.id)]


def _needs_place(topology: Topology, part_id: str, outlined: Iterable[str]) -> bool:
    """A part the map draws a box for in a cell of its own: one that is not
    an outline, whose parent is none or an outline. A part whose parent has
    a box may go unplaced -- it sits in its parent's cell."""
    outlined = set(outlined)
    parent = topology.part(part_id).parent
    return part_id not in outlined and (parent is None or parent in outlined)


def computed_map_places(topology: Topology) -> Dict[str, List[int]]:
    """Every part that needs a place on the map's grid (:func:`_needs_place`),
    for a model with no layout file
    (the_map_is_the_only_drawing_and_classic_retires, 2026-11-17): each body
    a column, in the order the model declares its bodies, and its parts
    stacked down that column in tree order (:meth:`Topology.tree_order`, the
    one order every surface walks a body). A part in no body takes one more
    column after the bodies'; a model that declares no bodies is that one
    column. A part whose parent has a box is never placed: the map sits it in
    its parent's cell. An outline is never placed: it is drawn round its
    parts, wherever their bodies put them.

    A place only. Everything else the map draws is computed in the browser
    from the model either way (``apps/viewer/map.js``), so an authored file
    overrides these places and nothing else changes."""
    outlined = outlined_assemblies(topology)
    places: Dict[str, List[int]] = {}
    column = 0
    for body in topology.bodies:
        top = [p for p in topology.tree_order(body.parts) if _needs_place(topology, p, outlined)]
        for row, part_id in enumerate(top):
            places[part_id] = [column, row]
        if top:
            column += 1
    loose = [p for p in topology.tree_order(q.id for q in topology.parts)
             if _needs_place(topology, p, outlined) and p not in places]
    for row, part_id in enumerate(loose):
        places[part_id] = [column, row]
    return places


def _places_inside_outlines(topology: Topology, places: Dict[str, List[int]]
                            ) -> Dict[str, List[int]]:
    """The places an authored layout leaves to the builder: a part of an
    outlined assembly with no place of its own takes its assembly's place,
    the next one the cell under it, and so on down that column, passing over
    a cell another part's box takes. The assembly's own place is where its
    parts start, never a box. A part of a nested outline with no place of
    its own continues the same column; a nested outline with a place of its
    own starts its parts there."""
    outlined = outlined_assemblies(topology)
    taken = {tuple(v) for k, v in places.items() if k not in outlined}
    out: Dict[str, List[int]] = {}

    def fill(assembly: str, cursor: List[int]) -> List[int]:
        for child in topology.children_of(assembly):
            if child in places:
                continue
            if child in outlined:
                cursor = fill(child, cursor)
                continue
            while tuple(cursor) in taken:
                cursor = [cursor[0], cursor[1] + 1]
            out[child] = list(cursor)
            taken.add(tuple(cursor))
            cursor = [cursor[0], cursor[1] + 1]
        return cursor

    for part_id in topology.tree_order(p.id for p in topology.parts):
        if part_id in outlined and part_id in places:
            fill(part_id, list(places[part_id]))
    return out


def load_topology_map(topologies_dir: Path, topology: Topology) -> Dict[str, Any]:
    """The model's map layout: the authored file beside it, verbatim, or --
    where the model has none (v1 today) -- the places
    :func:`computed_map_places` gives it, marked ``computed: true``. Every
    model has a map; the file only decides where its parts sit. A file may
    place any part; a part of an outlined assembly it leaves unplaced gets a
    place inside the outline (:func:`_places_inside_outlines`), added to
    ``places`` and named in ``computed_places`` -- the file is verbatim
    otherwise.

    Present-but-wrong is refused, as :func:`load_hardware` refuses a register
    it cannot read: a layout that places a part the model has no part for, or
    leaves a part that needs a place (:func:`_needs_place`) without one,
    would draw a map with a part missing -- and the map's whole claim is that
    nothing in the model is left undrawn. A part whose parent has a box may
    be unplaced: it sits in its parent's cell.
    """
    path = map_path(topologies_dir, topology.id)
    if not path.is_file():
        return {"schema": SCHEMA_MAP, "topology": topology.id, "computed": True,
                "places": computed_map_places(topology)}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if raw.get("schema") != SCHEMA_MAP:
        raise ValueError(f"{path}: schema is {raw.get('schema')!r}, expected {SCHEMA_MAP!r}")
    if raw.get("topology") != topology.id:
        raise ValueError(f"{path}: names topology {raw.get('topology')!r}, not {topology.id!r}")
    places = raw.get("places")
    if not isinstance(places, dict) or not places:
        raise ValueError(f"{path}: carries no places")
    part_ids = {p.id for p in topology.parts}
    unknown = sorted(set(places) - part_ids)
    if unknown:
        raise ValueError(f"{path}: places parts the model has not: {unknown}")
    for part_id, place in places.items():
        if not (isinstance(place, list) and len(place) == 2
                and all(isinstance(v, int) and v >= 0 for v in place)):
            raise ValueError(f"{path}: {part_id}'s place must be [column, row], got {place!r}")
    inside = _places_inside_outlines(topology, places)
    outlined = outlined_assemblies(topology)
    unplaced = sorted(p.id for p in topology.parts
                      if _needs_place(topology, p.id, outlined)
                      and p.id not in places and p.id not in inside)
    if unplaced:
        raise ValueError(f"{path}: leaves top-level parts, or an outline's parts with no "
                         f"place to start from, unplaced: {unplaced}")
    # What a joint is drawn as is the model's word for it (an interface's
    # kind), never the layout's: the `symbols` key that named one until the
    # model could (handoff a_joint_says_what_kind_it_is, 2026-11-17) is
    # refused rather than ignored, so a layout still carrying it says so.
    if "symbols" in raw:
        raise ValueError(f"{path}: carries `symbols`; a joint's symbol is its interface word "
                         f"in the model (docs/DAG_TOPOLOGY.md, \"The map\")")
    if inside:
        raw = dict(raw, places=dict(places, **inside), computed_places=sorted(inside))
    return raw


def load_hardware(path: Path) -> Dict[str, Any]:
    """The hardware register, or an empty one where there is no file.

    Empty, not absent: :func:`topology_gaps` reads ``entries`` unconditionally,
    and the register is an *input to the gap list*, never a gate on building the
    projection at all -- a tree without one is a tree whose topologies have no
    hardware-entry gaps, which is a true thing to project.

    **Absent is tolerated; present-but-wrong-schema is not**, and the asymmetry
    is the whole of this function's judgement. A missing file is a fixture tree
    honestly carrying no register, so "no hardware-entry gaps" is a true
    statement about it. A file that has been renamed, re-schema'd or replaced is
    a register this code cannot read, and reading ``entries`` off it anyway
    yields the *same* empty list -- which on the DAG page's "What's missing"
    panel is not silence but a positive claim that nothing is missing, over the
    ``hardware_entry`` rows -- the largest single kind in that list. So it
    raises, exactly as ``build_viewer_projection.build()`` already does against
    the same constant for the same file (added 2026-09-16; ``load_hardware``
    shipped 2026-09-15 with no schema check at all, so the classic view refused
    a file its sibling quietly projected an empty gap list from).
    """
    if not path.is_file():
        return {"entries": []}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if raw.get("schema") != SCHEMA_HARDWARE:
        raise ValueError(
            f"{path}: expected schema {SCHEMA_HARDWARE!r}, "
            f"got {raw.get('schema')!r}"
        )
    return {"entries": list(raw.get("entries") or [])}


def resolve_mesh(meshes: Sequence[Dict[str, str]], identifier: Optional[str],
                 aliases: Sequence[Dict[str, str]]) -> Optional[Dict[str, str]]:
    """``apps/annotate/commands.js``'s ``AA.resolveMeshIdentifier``, in Python."""
    if not identifier:
        return None
    for mesh in meshes:
        if mesh["sha256"] == identifier:
            return mesh
    for mesh in meshes:
        if mesh["part_id"] == identifier:
            return mesh
    for alias in aliases:
        if alias.get("topology_part") != identifier:
            continue
        for mesh in meshes:
            if mesh["part_id"] == alias.get("mesh_part_id"):
                return mesh
    return None


def mesh_fact(part_id: str, meshes: Sequence[Dict[str, str]],
              aliases: Sequence[Dict[str, str]]) -> Dict[str, Any]:
    """The ``MESH_FACT_FIELDS`` block for one part -- always both keys."""
    mesh = resolve_mesh(meshes, part_id, aliases)
    return {"installed": mesh is not None,
            "part_id": mesh["part_id"] if mesh else None}


def _read_page(path: Path) -> Optional[Dict[str, Any]]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def drawing_checker_runs(dc_root: Optional[Path]) -> List[Dict[str, Any]]:
    """Every drawing-checker run whose page 1 states a drawing number, newest
    first -- the ``DRAWING_RUN_FIELDS`` row for each.

    The drawing number is the one the part-names projection reads off the same
    file (``build_part_names_projection.drawing_number``: the title block's,
    else the number the PDF's own name opens with), so a run is filed under one
    number everywhere in this repo. A run that extracted no page 1 -- a run that
    stopped early, an eval -- has no number to be filed under and is left out.
    ``None`` (a test that does not care, a machine with no drawing-checker) is
    no runs.
    """
    if dc_root is None:
        return []
    runs: List[Dict[str, Any]] = []
    for run in run_dirs(dc_root):
        stamp = _RUN_STAMP.match(run.name)
        if not stamp:
            continue
        doc: Optional[Dict[str, Any]] = None
        number: Optional[str] = None
        for page in sorted(run.glob("*_p01.json")):
            doc = _read_page(page)
            number = drawing_number(doc) if doc is not None else None
            if number:
                break
        if not number or doc is None:
            continue
        revision = (doc.get("title_block") or {}).get("revision") or doc.get("revision")
        runs.append({
            "run_dir": run.name,
            "drawing": number,
            "revision": (revision.strip() if isinstance(revision, str) and revision.strip()
                         else None),
            "date": "-".join(stamp.groups()),
        })
    runs.sort(key=lambda r: r["run_dir"], reverse=True)
    return runs


def part_drawing_runs(number: Optional[str], runs: Sequence[Dict[str, Any]]
                      ) -> Dict[str, List[Dict[str, Any]]]:
    """A part's two run lists, newest first, out of :func:`drawing_checker_runs`.

    ``drawing_runs`` are the runs of the part's own drawing: those whose number
    **is** the part's, base and dash, and those filed under the bare base. One
    drawing details several dash numbers -- 215175 is one sheet for the CW -001
    and the CCW -002, a quantity column each -- and its title block states the
    base, so a run of it is the drawing of every dash it details (handoff
    ``the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read``).
    A run that names a different dash is not: the end-stop model's hub is
    214373-002, and the newest hub run is the 214373-003 assembly, which is not
    its drawing. ``other_dash_runs`` are offered only when the part has no run
    of its own: the runs of a different dash number of the same base, for the
    page to show *marked* as not the part's own. A display choice, never a
    citation. A part with no drawing number has neither.
    """
    if not number:
        return {"drawing_runs": [], "other_dash_runs": []}
    base = number.split("-")[0]
    own = [dict(r) for r in runs if r["drawing"] in (number, base)]
    if own:
        return {"drawing_runs": own, "other_dash_runs": []}
    other = [dict(r) for r in runs if r["drawing"].split("-")[0] == base]
    return {"drawing_runs": [], "other_dash_runs": other}


def part_spec(topology: Topology, part_id: str) -> Optional[str]:
    """The spec document a part's own cited rows read off -- the first
    ``source_ref`` of kind ``spec`` on one of its valued edges -- or ``None``.

    Where a part with no drawing gets its dimensions, read off a citation and
    never off the part's prose: the viewer's ``VA.partReferences`` reads the
    same rows for its "standard part — dimensions from" line.
    """
    for edge in topology.edges:
        ref = edge.dimension.source_ref if edge.dimension is not None else None
        if edge.part == part_id and ref is not None and ref.kind == "spec" and ref.document:
            return ref.document
    return None


def dimension_drawing_status(edge: Edge, part_row: Optional[Dict[str, Any]],
                             runs_known: bool, spec: Optional[str] = None
                             ) -> Optional[Dict[str, Any]]:
    """Where an open dimension's drawing stands (:data:`DRAWING_STATUSES`), as a
    :data:`DRAWING_STATUS_FIELDS` row; ``None`` for an edge that is not open --
    one with a ``dimension``, or a gap edge.

    ``part_row`` is the edge's projected part (:func:`project_part`), whose run
    lists are the join. ``runs_known`` is false when drawing-checker's runs
    could not be read, and then every open dimension is ``unknown``.
    """
    if edge.kind != "structural" or edge.dimension is not None:
        return None
    part_row = part_row or {}
    drawing = part_row.get("drawing")
    own = part_row.get("drawing_runs") or []
    other = part_row.get("other_dash_runs") or []
    run: Optional[Dict[str, Any]] = None
    if not runs_known:
        status = "unknown"
    elif not drawing:
        status = "no_drawing"
    elif own:
        status, run = "read", dict(own[0])
    elif other:
        status, run = "other_dash_read", dict(other[0])
    else:
        status = "not_read"
    return {"status": status, "drawing": drawing or None, "run": run,
            "spec": spec if status == "no_drawing" else None}


def drawing_status_counts(edges: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    """How many of a model's open dimensions stand where, every word present."""
    counts = {status: 0 for status in DRAWING_STATUSES}
    for edge in edges:
        if edge.get("drawing_status"):
            counts[edge["drawing_status"]["status"]] += 1
    return counts


def drawings_read_uncited(edges: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The drawings that are read and still wait on transcription: one row per
    drawing number whose open dimensions are ``read``, with the newest run, the
    parts and edges waiting on it and how many, most waiting first.
    """
    rows: Dict[str, Dict[str, Any]] = {}
    for edge in edges:
        status = edge.get("drawing_status")
        if not status or status["status"] != "read":
            continue
        row = rows.setdefault(status["drawing"], {
            "drawing": status["drawing"], "run": dict(status["run"]),
            "parts": [], "edges": [], "waiting": 0})
        if edge["part"] not in row["parts"]:
            row["parts"].append(edge["part"])
        row["edges"].append(edge["id"])
        row["waiting"] += 1
    return sorted(rows.values(), key=lambda r: (-r["waiting"], r["drawing"]))


def node_size(node: Node) -> Optional[Dict[str, Any]]:
    """``node.size`` as JSON, its ``library`` row inside as the document wrote it."""
    if node.size is None:
        return None
    row = as_plain(node.size)
    if node.size_library is not None:
        row["library"] = dict(node.size_library)
    return row


def project_node(topology: Topology, node: Node, branch_nodes: Sequence[str],
                 links: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return {
        "id": node.id,
        "name": node.name,
        "kind": node.kind,
        "parts": list(node.parts),
        "face": dict(node.face) if node.face else None,
        "hardware_ref": node.hardware_ref,
        # The kind of joint a node two parts share states (INTERFACE_KINDS,
        # since 2026-11-17), `null` for a seat and on every one-part node.
        "interface": node.interface,
        # Which end of a fit a one-part node is, where its id would misread it
        # (topology.FIT_ROLES, since 2026-12-11); `null` where the id decides.
        "fit_role": node.fit_role,
        "note": node.note,
        "source_ref": as_plain(node.source_ref),
        "confidence": node.source_ref.confidence if node.source_ref else None,
        # The feature's own size (docs/DAG_TOPOLOGY.md, "A node's own size"):
        # the dimension with its spec-library row inside, and the reason when
        # none is cited. `null` on a node that says neither.
        "size": node_size(node),
        "size_gap": node.size_gap,
        # Where the size's value comes from when its drawing is cited
        # (tolerance_stack/callout_links.py): a parsed callout, a hand reading,
        # or a link waiting on Jeff. `null` on a size cited to anything else.
        "size_link": (links or {}).get(f"node:{node.id}"),
        # Where this size's crop is in `crops.json`'s `by_topology_node`
        # (`scripts/build_viewer_crops.py`), `null` when its citation could
        # never be cropped.
        "size_crop_key": ({"topology": topology.id, "node": node.id}
                          if node.size is not None and _croppable(node.size.source_ref)
                          else None),
        "degree": len(topology.incident(node.id)),
        "branch": node.id in branch_nodes,
    }


def project_edge(topology: Topology, edge: Edge,
                 drawing_status: Optional[Dict[str, Any]] = None,
                 links: Optional[Dict[str, Any]] = None,
                 opens: Optional[Dict[str, str]] = None,
                 rates: Optional[Dict[str, Dict[str, Any]]] = None) -> Dict[str, Any]:
    dimension = edge.dimension
    transform = topology.transform(edge.transform)
    rate = (rates or {}).get(edge.id)
    return {
        "id": edge.id,
        "name": edge.name,
        "kind": edge.kind,
        "part": edge.part,
        "from": edge.from_node,
        "to": edge.to_node,
        "note": edge.note,
        "properties": edge.properties,
        "value_source": value_source(edge),
        # What an `open` edge waits on, in the author's words (`open_statements`);
        # `null` where the document says nothing.
        "open": (opens or {}).get(edge.id),
        "dimension_ref": edge.dimension_ref,
        # The rate per length an edge carries in place of a band
        # (`rate_statements`), as the hit list words it; `null` on any other.
        "rate": rate["rate"] if rate else None,
        # Resolved, not verbatim: `topology_vpa_output_to_pitch_plate.json`
        # contains no numbers at all, so the verbatim document cannot carry the
        # values this page renders. `load_topology` resolved them out of the
        # stack file, citation and role included, and this is that result.
        "dimension": as_plain(dimension),
        "confidence": confidence_of(dimension),
        # min == max: no document gives this dimension a tolerance, so every
        # interval it feeds is a LOWER bound on the real spread. Same axis, same
        # word and same colour as the stack viewer's. A zero by ruling is the
        # ruling's value, not a missing tolerance (the SOP's "A ruling").
        "zero_width": bool(dimension is not None and dimension.min == dimension.max
                           and confidence_of(dimension) != RULED_CONFIDENCE),
        "crop_key": crop_key(topology, edge, rate["source_ref"] if rate else None),
        # The edge's DEFAULT transform, already unit-resolved. A study may
        # override it; the study's own chain rows carry what actually applied.
        "transform": {
            "id": transform.id,
            "kind": transform.kind,
            "ratio": transform.ratio,
            "units_in": transform.units_in,
            "units_out": transform.units_out,
        },
        "transform_declared": edge.transform,
        # The kind of contact a gap edge crosses (INTERFACE_KINDS), `null`
        # when unstated and on every structural edge. The DAG's glyph.
        "interface": edge.interface,
        # Where this dimension's drawing stands, when it has no value
        # (`dimension_drawing_status`); `null` on a cited edge and a gap edge.
        "drawing_status": drawing_status,
        # Where the value comes from when its drawing is cited
        # (tolerance_stack/callout_links.py); `null` otherwise.
        "link": (links or {}).get(f"edge:{edge.id}"),
    }


def link_counts(study: Study, links: Dict[str, Any]) -> Dict[str, int]:
    """How many of a study's drawing-cited edges read each link state."""
    counts = {state: 0 for state in callout_links.LINK_STATES}
    for edge_id in study.selection:
        row = links.get(f"edge:{edge_id}")
        if row is not None:
            counts[row["state"]] += 1
    return counts


def project_links(report: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """The model's linked values in the three lists the page reads: every
    disagreement between a hand reading and its callout, every change since
    the export a link was made on, and every link waiting on Jeff."""
    report = report or {"values": {}, "counts": {s: 0 for s in callout_links.LINK_STATES},
                        "index": {"available": False, "directory": None}}
    rows = list(report["values"].values())
    return {
        "states": list(callout_links.LINK_STATES),
        "counts": report["counts"],
        "index": report.get("index"),
        "disagreements": [r for r in rows if r["disagrees"]],
        "since_export": [r for r in rows if r["change"]],
        "waiting": [r for r in rows if r["state"] == callout_links.WAITS],
    }


def project_contribution(contribution: Contribution) -> Dict[str, Any]:
    """``Contribution.as_dict()`` with the derived floats rounded for display.

    The transcribed ``value_*`` fields are **not** rounded -- they are the
    document's own numbers and ride through as written, exactly as the stack
    viewer prints an element's nominal. What is rounded is what the traversal
    computed: the signed, scaled contribution, and the weight it was scaled by.
    """
    row = contribution.as_dict()
    for key in ("nominal", "min", "max"):
        row[key] = round(row[key], INTERVAL_DECIMALS)
    for key in ("ratio", "weight"):
        row[key] = round(row[key], COEFFICIENT_DECIMALS)
    return row


def project_study_check(topology: Topology, study: Study,
                        chain: Sequence[Contribution], spec: Dict[str, Any]
                        ) -> Dict[str, Any]:
    """One ``study.checks`` entry, in ``project_stack``'s check shape exactly.

    ``check_study`` is already proven field-for-field equal to a stack's own
    ``CheckResult`` for the L1 acid test (``tests/test_topology.py::
    test_the_l1_studys_own_authored_check_matches_the_stacks_check_exactly``);
    this merges that same ``CheckResult`` into a row the way
    :func:`project_stack` merges a stack's. The one difference: a study check
    has no separate ``terms`` list to walk -- ``check_study`` checks the whole
    chain ``traverse()`` already built -- so the confidence scoreboard is read
    off the chain's own contributions instead of a term list.
    """
    result = rounded_check(check_study(topology, study, spec["check_id"]))
    counts = count_confidence([c.dimension for c in chain])
    result.update(
        {
            # No topology archetype generates a study's checks (there is no
            # thermal_fit-style generated-check archetype here) -- every one is
            # authored, so this is always False.
            "generated": False,
            "input_confidence": counts,
            "worst_confidence": worst_confidence(counts),
            "workbook_cells": spec.get("workbook_cells"),
        }
    )
    return result


def project_study(topology: Topology, study: Study, path: Path,
                  raw: Dict[str, Any]) -> Dict[str, Any]:
    """One study: its fold and its chain layout, or the error it raises.

    An error is a **result**, not a build failure. ``docs/DAG_TOPOLOGY.md``'s
    "Not a solver" is the whole reason the four exceptions exist and the reason
    their messages are written for a human author; a projection that dropped a
    study which raises would hide the archetype's most useful output behind a
    stack trace nobody reads.
    """
    row: Dict[str, Any] = {
        "id": study.id,
        "title": study.title,
        # The title's demotion target: the qualification a short noun-phrase
        # title sheds, rendered as the nav's hover tooltip. Descriptive only.
        "description": study.description,
        "topology": study.topology,
        "from": study.from_node,
        "to": study.to_node,
        "closes": study.closes,
        "selection": list(study.selection),
        "transforms": dict(study.transforms),
        # Descriptive only -- never read by traverse()/summarize(). Added
        # 2026-09-08 closing DAG_TOPOLOGY.md's "What v0 cannot do" gap 3.
        "configuration": dict(study.configuration),
        "source_file": as_posix_rel(path),
        "notes": list(study.notes),
        "tags": dict(study.tags),
        "provenance": raw.get("provenance") or {},
        "status": "ok",
        "error": None,
        "result": None,
        "layout": None,
        "checks": None,
    }
    try:
        chain = traverse(topology, study)
        result = summarize(topology, study)
    except (StudyError, TopologyError) as failure:
        row["status"] = "error"
        row["error"] = {"type": type(failure).__name__, "message": str(failure)}
        return row

    projected = result.as_dict()
    projected["chain"] = [project_contribution(c) for c in result.chain]
    projected.update(rounded(result.interval.as_dict()))
    # Each assembly's share of the chain, folded on its own (`topology.
    # assembly_rollups`): what the grid's one row for a collapsed assembly
    # prints, so the browser adds nothing up.
    projected["assemblies"] = {
        part_id: {"edges": list(edges), "units": result.units,
                  **rounded(interval.as_dict())}
        for part_id, (edges, interval) in assembly_rollups(topology, result).items()
    }
    row["result"] = projected
    row["layout"] = serialize_chain(chain).as_dict()
    row["checks"] = [project_study_check(topology, study, chain, spec)
                     for spec in study.checks]
    return row


def worksheet_for(path: Path, raw: Dict[str, Any]) -> Tuple[Optional[Path], Optional[str]]:
    """``(worksheet path | None, how)`` for a topology file.

    The identical two-rule convention ``scripts/build_viewer_projection.py``
    established for a stack (its own ``worksheet_for``), added here 2026-09-08
    (handoff ``topology_schema_v1``, deliverable 3) rather than shared, because
    each viewer builder is a self-contained stdlib-only script:

    1. **A declared worksheet wins** -- ``provenance.worksheet`` in the topology
       file. Expected to be the *common* case here, unlike a stack's: a
       topology's id rarely shares a stem with the worksheet documenting its
       source workbook (``topology_vpa_pitch_linkage.json``'s is ``WORKSHEET_end_
       stop_graft.md``, named for the workbook, not the system).
    2. **Otherwise match by name**, ``topology_X.json`` -> ``WORKSHEET_X.md``,
       and report ``None`` when there is none.

    A declared path is resolved against the topology file's own directory and
    then the repo root, never the process cwd, and a declared worksheet that
    resolves nowhere **raises** -- the author asserted the file exists.
    """
    declared = (raw.get("provenance") or {}).get("worksheet")
    if declared:
        tried = ([Path(declared)] if Path(declared).is_absolute()
                 else [path.parent / declared, REPO_ROOT / declared])
        for resolved in tried:
            if resolved.exists():
                return resolved, "declared"
        raise FileNotFoundError(
            f"{path}: provenance.worksheet names {declared!r}, which is at none of "
            + ", ".join(str(t) for t in tried)
        )
    by_name = path.parent / path.name.replace("topology_", "WORKSHEET_", 1).replace(
        ".json", ".md"
    )
    return (by_name, "by_name") if by_name.exists() else (None, None)


#: Where a whole-product topology keeps the ``joint`` block of each grip stack
#: folded into it (handoff ``the_fastener_stacks_join_the_model``): a map from
#: the stack's id to ``{joint, title, re_expresses, ...}``. The document's own
#: ``joint`` is ``{}`` -- a product is no one physical joint -- so this is the
#: only place those four blocks live.
GRIP_STACK_JOINTS_KEY = "grip_stack_joints"


def study_stack(topology: Topology, raw: Dict[str, Any],
                study: Study) -> Optional[Dict[str, Any]]:
    """The folded stack a study's chain re-expresses, or ``None``.

    Since the four fastener topologies were folded into the product model a
    worksheet's subject is the **selected study**, not the page (handoff
    ``a_study_shows_the_worksheet_and_joint_of_the_stack_it_folds``): a study
    whose chain is a folded grip stack carries that stack's ``joint`` block and
    its authored worksheet, so the page reads one field.

    Resolved from what the documents already say, nothing new authored: the
    stack is the one file every ``dimension_ref`` edge of the study's selection
    names, and its block is the ``provenance.grip_stack_joints`` row whose
    ``re_expresses`` is that file. A study naming no stack (the mechanism's
    inline-valued chains), more than one, or one the topology carries no block
    for resolves ``None`` rather than a guess. The worksheet is the stack's own,
    by ``build_viewer_projection.worksheet_for`` -- the rule ``results.json``
    already applies to that file -- and ``None`` when it has none.
    """
    edges = {e.id: e for e in topology.edges}
    refs = {edges[eid].dimension_ref["stack"] for eid in study.selection
            if eid in edges and edges[eid].dimension_ref}
    if len(refs) != 1:
        return None
    (ref,) = refs
    joints = (raw.get("provenance") or {}).get(GRIP_STACK_JOINTS_KEY) or {}
    for stack_id, block in joints.items():
        if not isinstance(block, dict) or block.get("re_expresses") != ref:
            continue
        stack_path = REPO_ROOT / ref
        stack_raw = json.loads(stack_path.read_text(encoding="utf-8"))
        worksheet, worksheet_source = _stack_worksheet_for(stack_path, stack_raw)
        return {
            "id": stack_raw["id"],
            "title": block.get("title") or stack_raw.get("title"),
            "re_expresses": ref,
            "joint": dict(block.get("joint") or {}),
            "worksheet_file": as_posix_rel(worksheet) if worksheet else None,
            "worksheet_source": worksheet_source,
        }
    return None


def project_part(part: Any, meshes: Sequence[Dict[str, str]],
                 aliases: Sequence[Dict[str, str]],
                 runs: Sequence[Dict[str, Any]] = ()) -> Dict[str, Any]:
    """The authored part, plus the derived facts the viewer cannot compute."""
    row = dataclasses.asdict(part)
    row["mesh"] = mesh_fact(part.id, meshes, aliases)
    # The drawing-checker runs of the part's own drawing, and failing those
    # another dash number's (`part_drawing_runs`): read at build time, because
    # the page cannot list drawing-checker's runs directory.
    row.update(part_drawing_runs(part.drawing, runs))
    # The one way the part is named on a surface (tolerance_stack.model_view.
    # part_label, 2026-11-10): written here so no surface composes it again.
    row["label"] = part_label(part)
    return row


def project_body(topology: Topology, body: Any) -> Dict[str, Any]:
    """One authored body, every key present (``note`` and ``rides_with`` ``None``
    when unwritten)."""
    return {"id": body.id, "name": body.name, "kind": body.kind,
            "parts": list(body.parts), "note": body.note, "tags": dict(body.tags),
            "rides_with": body.rides_with,
            # Where this body meets another (`Topology.joint_nodes`): the count
            # a collapsed body carries on its face.
            "joint_nodes": topology.joint_nodes(body.id)}


def gap_row(kind: str, text: str, hardware_id: Optional[str] = None,
            edge: Optional[str] = None, edge_name: Optional[str] = None
            ) -> Dict[str, Any]:
    """One ``gaps`` row, every key present.

    A uniform shape, zeros and ``None``s included, for the reason
    :func:`count_confidence` gives for its own: a key that appears only on some
    rows is a key the page has to guess at, and "absent" and "not applicable"
    stop being tellable apart.
    """
    return {"kind": kind, "text": text, "hardware_id": hardware_id,
            "edge": edge, "edge_name": edge_name}


def open_statements(raw: Dict[str, Any]) -> Dict[str, str]:
    """Each edge's ``open`` statement, by edge id: what a structural edge with
    no value waits on, in the author's words (``docs/DAG_TOPOLOGY.md``). Read
    off the document, since the loader's ``Edge`` does not carry it."""
    return {e["id"]: e["open"] for e in raw.get("edges") or []
            if isinstance(e, dict) and e.get("id") and e.get("open")}


def rate_statements(raw: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Each edge's ``per_length`` block by edge id: ``rate`` as the hit list
    words it (:func:`tolerance_stack.model_review.rate_of`) and the block's own
    ``source_ref``, which the crop builder reads whole. Read off the document,
    since the loader's ``Edge`` does not carry it."""
    out: Dict[str, Dict[str, Any]] = {}
    for e in raw.get("edges") or []:
        rate = model_review.rate_of(e) if isinstance(e, dict) else None
        if rate and e.get("id"):
            out[e["id"]] = {"rate": rate, "source_ref": e["per_length"].get("source_ref")}
    return out


def topology_gaps(topology: Topology, studies: Sequence[Dict[str, Any]],
                  hardware: Dict[str, Any],
                  opens: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
    """*What is missing* for one topology -- the DAG page's gap list.

    Seven kinds (:data:`TOPOLOGY_GAP_KINDS`), in the order a reader needs them:
    a term the model excludes outright is the most consequential and comes
    first, exactly as ``stack_gaps`` orders its own two; a dimension with no
    value comes next, then the value gaps; the two authoring
    gaps (an unstated contact kind, an unfolded form modifier) come after the
    value gaps and before the hardware rows.

    **The excluded terms and the hardware rows are `stack_gaps`' output**, from
    the studies' own projected checks. Two lookups find the hardware entries,
    unioned and de-duplicated, because either alone has a real hole:

    * ``stack_gaps`` matches an entry's ``used_by`` prefix against the id it is
      given -- here the *topology's* id, which is also the covered stack's id for
      every topology that re-expresses one. A topology that covers no stack
      (``vpa_pitch_linkage``) matches nothing this way, and that is correct for a
      ``used_by`` list keyed by stack.
    * ...which is why the edges are asked too: an entry named by a
      ``hardware_ref`` on an edge of THIS topology is hardware on this page,
      whatever any ``used_by`` list says. This is the lookup that survives a
      topology whose id is not a stack id.

    No prose is scraped and no gap is invented: every row here is a field the
    document or the check already carries.
    """
    checks = [c for study in studies for c in (study.get("checks") or [])]
    from_stack = stack_gaps(checks, topology.id, hardware)
    excluded = [gap_row("excluded_from_model", g["text"])
                for g in from_stack if g["kind"] == "excluded_from_model"]

    hardware_rows: List[Dict[str, Any]] = []
    seen_hardware = set()
    for gap in from_stack:
        if gap["kind"] != "hardware_entry":
            continue
        seen_hardware.add((gap["hardware_id"], gap["text"]))
        hardware_rows.append(
            gap_row("hardware_entry", gap["text"], hardware_id=gap["hardware_id"]))

    refs = []
    for edge in topology.edges:
        ref = getattr(edge.dimension, "hardware_ref", None) if edge.dimension else None
        if ref and ref not in refs:
            refs.append(ref)
    for entry in hardware.get("entries", []):
        if entry.get("id") not in refs:
            continue
        for text in entry.get("gaps") or []:
            if (entry.get("id"), text) in seen_hardware:
                continue
            seen_hardware.add((entry.get("id"), text))
            hardware_rows.append(
                gap_row("hardware_entry", text, hardware_id=entry.get("id")))

    no_value = []
    unverified = []
    no_band = []
    for edge in topology.edges:
        dimension = edge.dimension
        if dimension is None:
            # A `derived` gap edge carries no value ON PURPOSE -- it is the
            # quantity a study computes. Reporting it as an unsourced dimension
            # would invert its meaning, which is the same trap VA.VALUE_SOURCES
            # documents on the rendering side. A structural edge with no value
            # is the opposite: a dimension of a named part nobody has a
            # number for, and the gap list is where a reader looks for it.
            if value_source(edge) == "open":
                no_value.append(gap_row("no_value_recorded",
                                        (opens or {}).get(edge.id) or edge.name,
                                        edge=edge.id, edge_name=edge.name))
            continue
        if confidence_of(dimension) in UNVERIFIED_CONFIDENCES:
            unverified.append(gap_row("unverified_value", edge.name,
                                      edge=edge.id, edge_name=edge.name))
        # A zero by ruling (the SOP's "A ruling") is a decision, not a band
        # nobody recorded: the gap list does not call it one.
        if dimension.min == dimension.max and confidence_of(dimension) != RULED_CONFIDENCE:
            no_band.append(gap_row("no_tolerance_recorded", edge.name,
                                   edge=edge.id, edge_name=edge.name))
    # Every gap edge, valued or not: what kind of contact it crosses is a
    # question about the joint, not about its number.
    no_contact = [gap_row("contact_kind_not_stated", edge.name,
                          edge=edge.id, edge_name=edge.name)
                  for edge in topology.edges
                  if edge.kind == "gap" and edge.interface is None]
    unfolded = [gap_row("form_not_folded", edge.name,
                        edge=edge.id, edge_name=edge.name)
                for edge in topology.edges
                if edge.dimension is not None and edge.dimension.form is not None
                and edge.dimension.form.kind == "modifier"]
    return excluded + no_value + unverified + no_band + no_contact + unfolded + hardware_rows


def project_topology(path: Path, raw: Dict[str, Any], topology: Topology,
                     studies: Sequence[Tuple[Path, Dict[str, Any], Study]],
                     meshes: Sequence[Dict[str, str]] = (),
                     aliases: Sequence[Dict[str, str]] = (),
                     hardware: Optional[Dict[str, Any]] = None,
                     runs: Sequence[Dict[str, Any]] = (),
                     models: Optional[Dict[str, Topology]] = None,
                     links: Optional[Dict[str, Any]] = None,
                     ) -> Dict[str, Any]:
    branch_nodes = topology.branch_nodes()
    link_rows = (links or {}).get("values") or {}
    counts: Dict[str, int] = {}
    for edge in topology.edges:
        confidence = confidence_of(edge.dimension)
        if confidence is not None:
            counts[confidence] = counts.get(confidence, 0) + 1
    worksheet, worksheet_source = worksheet_for(path, raw)
    study_rows = []
    for p, r, s in studies:
        row = project_study(topology, s, p, r)
        # The stack this study's chain re-expresses: its joint block and its
        # worksheet are the selected study's, not the page's (`study_stack`).
        row["stack"] = study_stack(topology, raw, s)
        # Its drawing-cited values by link state: the study header's counts.
        row["link_counts"] = link_counts(s, link_rows)
        study_rows.append(row)
    part_rows = [project_part(p, meshes, aliases, runs) for p in topology.parts]
    parts_by_id = {row["id"]: row for row in part_rows}
    # An empty listing reads as unknown, never as "nothing is read".
    runs_known = bool(runs)

    def drawing_status(edge: Edge) -> Optional[Dict[str, Any]]:
        part = parts_by_id.get(edge.part) if edge.part else None
        spec = (part_spec(topology, edge.part)
                if part is not None and not part.get("drawing") else None)
        return dimension_drawing_status(edge, part, runs_known, spec)

    opens = open_statements(raw)
    rates = rate_statements(raw)
    edge_rows = [project_edge(topology, e, drawing_status(e), link_rows, opens, rates)
                 for e in topology.edges]
    return {
        "id": topology.id,
        "title": topology.title,
        "description": topology.description,
        # The model whose ids this one reuses, or None (docs/DAG_TOPOLOGY.md,
        # "Models"): its bindings are read here and a sweep published against
        # it plays here.
        "ids_from": topology.ids_from,
        "units": topology.units,
        "source_file": as_posix_rel(path),
        # The authored document, verbatim, exactly as `results.json` embeds a
        # stack. The derived blocks sit BESIDE it, never on top of it.
        "topology": raw,
        # Free-form assembly/context prose, mirroring a stack's own `joint` --
        # added 2026-09-08, deliverable 2. `{}` when the topology spans more
        # than one physical joint (vpa_pitch_linkage).
        "joint": dict(topology.joint),
        "worksheet_file": as_posix_rel(worksheet) if worksheet else None,
        # `declared` (provenance.worksheet) or `by_name`, the same pairing
        # `results.json` carries for a stack.
        "worksheet_source": worksheet_source,
        "parts": part_rows,
        "nodes": [project_node(topology, n, branch_nodes, link_rows) for n in topology.nodes],
        "edges": edge_rows,
        "transforms": [dataclasses.asdict(topology.transform(t.id))
                       for t in topology.transforms],
        # The rigid bodies, as authored (docs/DAG_TOPOLOGY.md, "Bodies"); `[]`
        # for a topology that declares none. Drawn as the DAG's containers,
        # where `layout.bodies` says.
        "bodies": [project_body(topology, b) for b in topology.bodies],
        # The model, derived once (tolerance_stack.model_view, 2026-11-10):
        # bodies > parts > features, dimensions, interfaces and joints, with
        # membership read off `Topology` and nowhere else. Every surface that
        # asks which part is in which body reads this block.
        # `models` (every topology by id) keys a feature this model shares
        # with the one it reuses ids from under that one (`identity`).
        "model": model_view(topology, lambda part_id: mesh_fact(part_id, meshes, aliases), models),
        # The map's layout: the authored file beside the model, verbatim, or
        # the places computed from its bodies where it has none
        # (load_topology_map). Every model draws a map.
        "map": load_topology_map(path.parent, topology),
        "branch_nodes": branch_nodes,
        "layout": serialize_topology(topology).as_dict(),
        "confidence_counts": counts,
        "notes": list(topology.notes),
        "studies": study_rows,
        # What is missing, as structured rows rather than as prose only the
        # worksheet carries (see `topology_gaps`). Studies first: the excluded
        # terms come off their projected checks.
        "gaps": topology_gaps(topology, study_rows, hardware or {"entries": []}, opens),
        # Where every open dimension's drawing stands, counted, and the
        # drawings that are read and still uncited -- the list a transcription
        # session works from.
        "drawing_status_counts": drawing_status_counts(edge_rows),
        "drawings_read_uncited": drawings_read_uncited(edge_rows),
        # Every drawing-cited value's link, and the three lists that need a
        # reader: disagreements, changes since an export, links waiting on Jeff.
        "callout_links": project_links(links),
    }


def as_posix_rel(path: Path) -> str:
    """Repo-relative POSIX path, so the projection stays portable prose."""
    try:
        return path.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


BUILT_BY = "scripts/build_topology_projection.py"


def build(topologies_dir: Path,
          provenance: Optional[Dict[str, Any]] = None,
          meshes_dir: Optional[Path] = None,
          hardware_path: Optional[Path] = None,
          drawing_checker_root: Optional[Path] = None,
          callout_index_dir: Optional[Path] = None,
          callout_events_dir: Optional[Path] = None) -> Dict[str, Any]:
    """The whole projection. ``meshes_dir`` is the data root's ``meshes/``.

    ``callout_index_dir`` is drawing-checker's callout identity index and
    ``callout_events_dir`` this repo's ``data/inbox/callout-links/``: every
    linked value is resolved from them before any study folds
    (:func:`tolerance_stack.callout_links.resolve_all`). ``None`` means no
    index, and every linked value keeps its hand reading.

    ``drawing_checker_root`` is the drawing-checker checkout whose
    ``data/runs/`` a part's ``drawing_runs`` are read from
    (:func:`drawing_checker_runs`); ``None`` means no runs, and every part
    carries two empty lists.

    ``None`` (the default, and what a test that does not care passes) means **no
    mesh is installed**, and every part says so -- never "unknown". The CLI hands
    it ``<data-root>/meshes``; a test hands it a fixture tree.

    ``hardware_path`` is the ``hardware_entries.json`` whose per-entry ``gaps``
    feed :func:`topology_gaps`. It defaults to the **topologies dir's own**
    sibling stacks dir, so a fixture tree carries its own table exactly the way
    it already carries its own alias table -- and a tree with no such file
    projects no hardware gaps rather than reaching into the repo behind the
    fixture's back.
    """
    topologies: List[Tuple[Path, Dict[str, Any], Topology]] = []
    for path in sorted(topologies_dir.glob("topology_*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        topologies.append((path, raw, load_topology(path)))

    studies: Dict[str, List[Tuple[Path, Dict[str, Any], Study]]] = {}
    orphans: List[Dict[str, str]] = []
    known = {t.id for _, _, t in topologies}
    for path in sorted(topologies_dir.glob("study_*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        study = load_study(path)
        if study.topology not in known:
            # Named and carried, never dropped: a study pointing at a topology
            # that is not here is a finding about the documents, and the page
            # says so in the banner.
            orphans.append({"study": study.id, "topology": study.topology,
                            "source_file": as_posix_rel(path)})
            continue
        studies.setdefault(study.topology, []).append((path, raw, study))

    if provenance is None:
        provenance = prov.stamp(REPO_ROOT, topologies_dir, BUILT_BY)

    models = {t.id: t for _, _, t in topologies}
    # Before anything folds: a linked value takes its parsed callout's value.
    links = callout_links.resolve_all(models.values(), callout_index_dir,
                                      callout_events_dir)
    meshes = installed_meshes(meshes_dir)
    aliases = load_mesh_aliases(topologies_dir)
    runs = drawing_checker_runs(drawing_checker_root)
    hardware = load_hardware(
        hardware_path if hardware_path is not None
        else topologies_dir.parent / STACKS_DIR.name / HARDWARE_NAME)

    return {
        "schema": SCHEMA_PROJECTION,
        "built_at": provenance["built_at"],
        "built_by": BUILT_BY,
        prov.PROVENANCE_KEY: provenance,
        "topologies_dir": as_posix_rel(topologies_dir),
        "row_kinds": list(ROW_KINDS),
        "link_kinds": list(LINK_KINDS),
        "value_sources": list(VALUE_SOURCES),
        "study_statuses": list(STUDY_STATUSES),
        # The one axis the page's second dimming reason reads; the page holds no
        # copy of the word (`docs/DAG_TOPOLOGY.md`, "Tags").
        "variant_axis": VARIANT_AXIS,
        "topologies": [
            project_topology(path, raw, topology, studies.get(topology.id, []),
                             meshes, aliases, hardware, runs, models,
                             links.get(topology.id))
            for path, raw, topology in in_model_order(topologies)
        ],
        "orphan_studies": orphans,
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--data-root",
        default=str(REPO_ROOT / "data"),
        help="repo data/ dir (MAIN checkout's, if you are in a worktree)",
    )
    ap.add_argument(
        "--topologies-dir",
        default=str(REPO_ROOT / TOPOLOGIES_DIR),
        help="directory holding topology_*.json + study_*.json",
    )
    ap.add_argument(
        "--allow-older-tree",
        action="store_true",
        help="overwrite a projection built from a tree this one does not contain "
        "(the gate refuses by default -- see scripts/projection_provenance.py)",
    )
    ap.add_argument(
        "--drawing-checker-root",
        default=str(DEFAULT_DC_ROOT),
        help="the drawing-checker checkout whose data/runs/ a part's drawing "
        "runs are read from",
    )
    ap.add_argument(
        "--callout-index",
        default=None,
        help="drawing-checker's callout identity index (default: "
        "<drawing-checker-root>/data/callout_identity/index); a copy in a scratch "
        "root shows what a new export would change",
    )
    args = ap.parse_args(argv)

    topologies_dir = Path(args.topologies_dir)
    if not topologies_dir.is_dir():
        print(f"SKIP: no topologies dir at {topologies_dir}", file=sys.stderr)
        return 1

    out_dir = Path(args.data_root) / PROJECTION_SUBDIR
    out_path = out_dir / TOPOLOGIES_NAME

    # The gate runs BEFORE the build, not before the write: refusing after the
    # work would still be correct and would still read as a crash.
    index_dir = Path(args.callout_index) if args.callout_index \
        else Path(args.drawing_checker_root) / callout_links.INDEX_SUBDIR
    events_dir = Path(args.data_root) / callout_links.EVENTS_SUBDIR
    provenance = prov.stamp(REPO_ROOT, topologies_dir, BUILT_BY,
                            data_root=Path(args.data_root),
                            callout_index=index_dir, callout_events=events_dir)
    rebuild_command = (
        f"python scripts\\build_topology_projection.py "
        f"--data-root {Path(args.data_root)}"
    )
    try:
        notes = prov.guard(
            out_path, provenance, REPO_ROOT, args.allow_older_tree, rebuild_command
        )
    except prov.RebuildRefused as refusal:
        print(str(refusal), file=sys.stderr)
        return 3
    for line in notes:
        print(f"note: {line}", file=sys.stderr)
    for line in prov.note_lines(provenance):
        print(line, file=sys.stderr)

    if forge_axes() is None:
        print("note: forge's identity.toml is not on disk -- tag axes were not "
              "validated", file=sys.stderr)

    meshes_dir = Path(args.data_root) / MESHES_SUBDIR
    if not meshes_dir.is_dir():
        # Said out loud rather than silently projecting "no part has a mesh":
        # from a worktree, `data/` is the MAIN checkout's and pointing at the
        # wrong one would turn every 3D affordance off with no explanation.
        print(f"note: no meshes dir at {meshes_dir} -- every part projects "
              f"mesh.installed=false", file=sys.stderr)

    dc_root = Path(args.drawing_checker_root)
    if not (dc_root / "data" / "runs").is_dir():
        # Said out loud for the meshes note's reason: an absent runs dir would
        # otherwise read as "no part has a drawing run".
        print(f"note: no drawing-checker runs at {dc_root / 'data' / 'runs'} -- "
              f"every part projects no drawing runs", file=sys.stderr)

    if not index_dir.is_dir():
        print(f"note: no callout identity index at {index_dir} -- every linked "
              f"value keeps its hand reading", file=sys.stderr)
    projection = build(topologies_dir, provenance, meshes_dir,
                       drawing_checker_root=dc_root,
                       callout_index_dir=index_dir,
                       callout_events_dir=events_dir)

    # Wipe-and-rebuild, but only this script's own file.
    out_dir.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()
    out_path.write_text(
        json.dumps(projection, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print(f"wrote {out_path}")
    for topology in projection["topologies"]:
        layout = topology["layout"]
        meshed = [p for p in topology["parts"] if p["mesh"]["installed"]]
        print(
            f"  {topology['id']:28s} {len(topology['nodes']):2d} nodes, "
            f"{len(topology['edges']):2d} edges, "
            f"{len(topology['branch_nodes'])} branch point(s), "
            f"{len(layout['rows'])} rows over {layout['columns']} rail(s), "
            f"{len(meshed)}/{len(topology['parts'])} parts with an installed mesh, "
            f"{sum(1 for p in topology['parts'] if p['drawing_runs'])} with a "
            f"drawing run"
        )
        links = topology["callout_links"]
        print("    drawing-cited values: " + ", ".join(
            f"{n} {s}" for s, n in links["counts"].items())
            + f"; {len(links['disagreements'])} disagreement(s), "
            f"{len(links['since_export'])} change(s) since an export")
        for part in meshed:
            via = "" if part["mesh"]["part_id"] == part["id"] else \
                f" (alias -> {part['mesh']['part_id']})"
            print(f"    3D: {part['id']}{via}")
        for study in topology["studies"]:
            if study["status"] == "ok":
                result = study["result"]
                checks_note = ""
                if study["checks"]:
                    checks_note = ", " + ", ".join(
                        f"{c['check_id']}={c['verdict']}" for c in study["checks"])
                print(
                    f"    {study['id']:44s} {len(result['chain'])} contributions, "
                    f"±{result['worst_case_half']} {result['units']} worst case, "
                    f"±{result['rss_half']} RSS{checks_note}"
                )
            else:
                print(f"    {study['id']:44s} {study['error']['type']}: "
                      f"{study['error']['message'][:70]}")
    for orphan in projection["orphan_studies"]:
        print(f"  ORPHAN {orphan['study']}: no topology {orphan['topology']!r}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
