"""The topology archetype: the L1 value proof, the traversal, and the guards.

Structure of this module, and what each part is for:

1. **The L1 value proof.** ``study_vpa_output_shank_out`` must fold to the
   *identical* numbers ``stack_vpa_output_to_pitch_plate.json``'s own
   ``worst_case_shank_out`` check publishes -- field for field, exactly, not to a
   tolerance. That is the whole claim this archetype makes about itself: a
   reviewed stack re-expressed as a graph is the same stack.

   The claim is strong because the topology holds **no copied numbers**: every
   edge is a ``dimension_ref`` into that stack file. So there are two things to
   pin, and both are here -- that the totals match, and that the topology really
   does reference rather than copy (``test_the_l1_topology_copies_no_value``),
   because if a later edit inlined the values the equality test would still pass
   while the guarantee behind it was gone.

2. **The traversal, and the four ways it refuses.** Branch ambiguity is the
   named one -- the not-a-solver rule made executable -- and each of the four
   error classes is exercised against the **real** pitch-system topology rather
   than a synthetic three-node fixture, so a refusal is demonstrated on the graph
   an author will actually be holding.

3. **The vocabulary pairings.** ``NODE_KINDS``, ``EDGE_KINDS`` and
   ``TRANSFORM_KINDS`` are paired word-for-word against ``docs/DAG_TOPOLOGY.md``,
   the same shape ``tests/test_sop_vocabulary.py`` uses for the SOP: the constant
   is the definition, the document is what an author reads, and neither may drift.

4. **The duck-type guard.** ``Dimension`` is not a ``StackElement`` and is fed to
   ``fold()`` anyway (see the module docstring in ``topology.py``). What makes
   that safe is not a sentence -- it is
   ``test_dimension_exposes_every_attribute_fold_reads``, which reads ``fold``'s
   own source for every ``element.<attr>`` it touches and asserts ``Dimension``
   has each one. Add a field to ``fold``'s view of an element and this goes red
   naming it, instead of a topology study raising ``AttributeError`` at the far
   end of a projection build.
"""

from __future__ import annotations

import ast
import inspect
import json
import random
import re
from dataclasses import replace
from pathlib import Path

import pytest

from tolerance_stack import load_stack
from tolerance_stack.stack import ELEMENT_ROLES, SOURCE_REF_KINDS, fold
from tolerance_stack.topology import (
    BODY_KINDS,
    EDGE_KINDS,
    FORM_KINDS,
    IDENTITY,
    INTERFACE_KINDS,
    NODE_KINDS,
    SHARED_NODE_INTERFACES,
    TRANSFORM_KINDS,
    WALK_ORDERS,
    Body,
    BranchAmbiguity,
    BrokenChain,
    CycleDetected,
    Dimension,
    Edge,
    Node,
    Part,
    StudyError,
    Topology,
    TopologyError,
    Transform,
    UnitMismatch,
    check_shared_ids,
    assembly_rollups,
    check_study,
    feature_identity_key,
    identity_topology_id,
    in_model_order,
    load_study,
    load_topology,
    summarize,
    traverse,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
TOPOLOGIES_DIR = REPO_ROOT / "docs" / "topologies"
STACKS_DIR = REPO_ROOT / "docs" / "tolerance_stacks"
DOC = REPO_ROOT / "docs" / "DAG_TOPOLOGY.md"

#: The L1 proof reads the document as it stood before 2026-10-27, when the four
#: linear-stack topologies folded into the product model
#: (`the_fastener_stacks_join_the_model`): a frozen copy, because the proof is of
#: the FORMAT (one stand-alone document, every edge a `dimension_ref`, a
#: seven-interface ring) and the model is none of those. The same study's
#: numbers are pinned through the model in `test_topology_conversions.py`.
L1_TOPOLOGY = (REPO_ROOT / "tests" / "fixtures" / "topologies_before_the_fold"
               / "topology_vpa_output_to_pitch_plate.json")
L1_STUDY = (REPO_ROOT / "tests" / "fixtures" / "topologies_before_the_fold"
            / "study_vpa_output_shank_out.json")
L1_STACK = STACKS_DIR / "stack_vpa_output_to_pitch_plate.json"
L2_TOPOLOGY = TOPOLOGIES_DIR / "topology_vpa_pitch_linkage.json"
#: Model v2 (2026-11-08, handoff ``model_v2_is_the_end_stop_linkage_in_five_
#: bodies_and_the_nav_switches_models``): the same five mechanism bodies, one
#: blade, and the two end stops -- the second topology that declares bodies.
MODEL_V2 = TOPOLOGIES_DIR / "topology_vpa_end_stop_v2.json"
#: Every topology that declares bodies, and so carries linkage's five.
BODIED_TOPOLOGIES = (L2_TOPOLOGY, MODEL_V2)
#: ``topology_pitch_system.json`` as it was the day it was folded into
#: ``L2_TOPOLOGY`` (2026-10-26), frozen for the tests that replay a figure
#: measured on that graph. Not a committed topology: nothing studies it.
L2_BEFORE_THE_FOLD = (REPO_ROOT / "tests" / "fixtures"
                      / "topology_pitch_system_before_the_fold.json")


# --------------------------------------------------------------------------- #
# 0. the corpus, and that it is not empty                                     #
# --------------------------------------------------------------------------- #

def topology_files() -> list[Path]:
    return sorted(TOPOLOGIES_DIR.glob("topology_*.json"))


def study_files() -> list[Path]:
    return sorted(TOPOLOGIES_DIR.glob("study_*.json"))


def test_the_corpus_is_what_this_module_thinks_it_is():
    """Anti-vacuity for every parametrized test below.

    A ``glob`` that matches nothing turns a parametrized suite into zero tests
    that all pass. Named files rather than a count, so a new document does not
    have to touch a number -- but the two the rest of this module reasons about
    by name must be there.
    """
    names = {p.name for p in topology_files()}
    assert {L2_TOPOLOGY.name} <= names, (
        f"docs/topologies/ holds {sorted(names)} -- this module's L1 proof and L2 "
        f"traversal tests read two specific documents and cannot find them")
    assert study_files(), "docs/topologies/ holds no study_*.json at all"


@pytest.mark.parametrize("path", topology_files(), ids=lambda p: p.stem)
def test_every_committed_topology_loads(path):
    """Every validation in ``Topology`` runs here: kinds, part membership,
    structural-vs-gap, transform units, dangling references."""
    topology = load_topology(path)
    assert topology.nodes and topology.edges


@pytest.mark.parametrize("path", study_files(), ids=lambda p: p.stem)
def test_every_committed_study_resolves_and_sums(path):
    study = load_study(path)
    topology = load_topology(TOPOLOGIES_DIR / f"topology_{study.topology}.json")
    result = summarize(topology, study)
    assert len(result.chain) == len(study.selection)
    assert result.units


@pytest.mark.parametrize("path", study_files(), ids=lambda p: p.stem)
def test_every_study_has_checks_or_says_why_not(path):
    """Check coverage, made a property of the file rather than of a sweep.

    The 2026-09-15 full-pass audit (handoff ``stack_fable_audit``) found five
    studies with no ``checks`` entry and no recorded reason -- each reason
    existed, scattered through ``notes`` or nowhere, which is invisible to a
    scan. ``no_checks_reason`` is the additive field that carries it: a real
    sentence naming why no criterion is citable (or why the criterion lives on
    a twin study), never a placeholder. Exactly one of the two must be present:
    a study with checks AND a no-checks reason is contradicting itself, and a
    study with neither is the silent gap the audit was asked to end.

    Raw JSON on purpose: ``Study.from_dict`` drops unknown fields, so the
    loader cannot see this one -- the file is the contract.
    """
    raw = json.loads(path.read_text(encoding="utf-8"))
    checks = raw.get("checks") or []
    reason = (raw.get("no_checks_reason") or "").strip()
    if checks:
        assert not reason, (
            f"{path.name} carries {len(checks)} check(s) AND a no_checks_reason "
            f"-- one of the two is stale; delete the reason or the checks")
    else:
        assert len(reason) >= 40, (
            f"{path.name} has no checks and no substantive no_checks_reason. "
            f"Either author a check whose criterion is citable in-repo, or "
            f"record why there is none yet (docs/DAG_TOPOLOGY.md, 'A study "
            f"with no checks says why').")


# --------------------------------------------------------------------------- #
# 1. the L1 value proof                                                       #
# --------------------------------------------------------------------------- #

def test_the_l1_study_folds_to_the_stacks_own_published_check():
    """**The L1 proof.** Every field, exactly equal -- no ``pytest.approx``.

    Exact equality is available and is the right assertion because both sides
    reach ``fold()`` with the *same float objects*: the topology resolves its
    dimensions out of this very stack file, and the traversal's coefficients are
    all ``1.0``. Anything that made this need a tolerance would mean a second
    arithmetic path had appeared, which is the thing the design forbids.
    """
    topology = load_topology(L1_TOPOLOGY)
    study = load_study(L1_STUDY)
    stack = load_stack(L1_STACK)

    published = stack.check("worst_case_shank_out").interval
    computed = summarize(topology, study).interval

    assert computed.as_dict() == published.as_dict(), (
        "the L1 topology study no longer folds to the numbers "
        "stack_vpa_output_to_pitch_plate.json publishes for "
        "`worst_case_shank_out`. Either the topology's structure changed (an "
        "edge's orientation, the selection, a transform), or the stack's values "
        "did. The topology REFERENCES those values, so a stack edit legitimately "
        "moves both sides together -- check which side moved before editing "
        "either."
    )
    # And the study says which check it reproduces, so the pairing above is not
    # two files that happen to agree.
    assert "worst_case_shank_out" in study.provenance["equivalent_to"]


def test_the_l1_studys_own_authored_check_matches_the_stacks_check_exactly():
    """Deliverable 1's acid test (handoff ``topology_schema_v1``, 2026-09-08).

    The test above compares a bare ``Interval``; this compares an authored
    ``checks`` entry evaluated through ``check_study`` -- verdict, criterion and
    interval, field for field -- against the stack's own ``CheckResult``. The
    study's `checks` entry carries no `limit`: the chain already sums to
    exactly what the stack's check publishes, so the criterion applies to
    `summarize()`'s own interval directly (`check_study`'s no-limit branch).
    """
    topology = load_topology(L1_TOPOLOGY)
    study = load_study(L1_STUDY)
    stack = load_stack(L1_STACK)

    published = stack.check("worst_case_shank_out")
    computed = check_study(topology, study, "worst_case_shank_out")

    assert computed.interval.as_dict() == published.interval.as_dict()
    assert computed.verdict == published.verdict
    assert computed.criterion == published.criterion
    assert computed.units == published.units


def test_the_l1_chain_is_the_joint_in_physical_order_with_derived_signs():
    """The chain order and every sign, spelled out once.

    Written down because it is the mechanism the whole archetype rests on and it
    is invisible in the JSON: not one sign is authored anywhere in either L1
    document. They come from the edges' orientation and the direction the walk
    crosses them -- five clamped members traversed against their authored
    direction, then the fastener grip with it.
    """
    chain = traverse(load_topology(L1_TOPOLOGY), load_study(L1_STUDY))
    assert [(c.edge.id, c.sign) for c in chain] == [
        ("straight_bushing", -1),
        ("spherical_bearing", -1),
        ("bushing_flange_thickness", -1),
        ("pitch_flange_thickness", -1),
        ("under_head_chamfer_washer", -1),
        ("fastener_grip", +1),
    ]
    assert all(c.transform.ratio == 1.0 for c in chain), (
        "L1 means every transform is the identity -- that is what lets this "
        "study be checked against a stack authored before transforms existed")
    # Each step leaves the node the next one enters: the chain is connected, and
    # `entered_at`/`left_at` are what a grid row aligns against.
    for earlier, later in zip(chain, chain[1:]):
        assert earlier.left_at == later.entered_at


def test_the_l1_study_is_a_lasso_not_a_path():
    """The selection's file order is not trusted, and this proves it.

    If ``traverse`` were quietly using the order the human happened to tick the
    edges off in, the branch-ambiguity check would be dead code: a shuffled
    selection would still fold correctly and a genuine fork would be resolved by
    accident of authoring order.
    """
    topology = load_topology(L1_TOPOLOGY)
    study = load_study(L1_STUDY)
    baseline = summarize(topology, study).interval

    rng = random.Random(20260831)
    for _ in range(8):
        shuffled = list(study.selection)
        rng.shuffle(shuffled)
        result = summarize(topology, replace(study, selection=shuffled))
        assert result.interval.as_dict() == baseline.as_dict()
        assert [c.edge.id for c in result.chain] == [
            "straight_bushing", "spherical_bearing", "bushing_flange_thickness",
            "pitch_flange_thickness", "under_head_chamfer_washer", "fastener_grip",
        ]


def test_the_l1_topology_copies_no_value():
    """The guarantee *behind* the proof: the L1 document holds no numbers.

    Without this, someone inlining the values would leave
    ``test_the_l1_study_folds_to_the_stacks_own_published_check`` green while the
    two files were free to drift apart on the next stack edit -- the pinned
    number would be pinning a copy against itself.
    """
    raw = json.loads(L1_TOPOLOGY.read_text(encoding="utf-8"))
    for edge in raw["edges"]:
        assert "dimension" not in edge, (
            f"edge {edge['id']!r} in {L1_TOPOLOGY.name} carries an inline "
            f"dimension. The L1 proof requires every value to be a "
            f"`dimension_ref` into the stack it re-expresses -- an inlined copy "
            f"makes the value-level test compare a number against itself.")
        if edge.get("kind") == "gap":
            assert "dimension_ref" not in edge      # the derived residual
            continue
        assert edge["dimension_ref"]["stack"] == (
            "docs/tolerance_stacks/stack_vpa_output_to_pitch_plate.json")

    # And the resolved dimensions really are the stack's own, citation included.
    topology = load_topology(L1_TOPOLOGY)
    stack = load_stack(L1_STACK)
    for edge in topology.edges:
        if edge.derived:
            continue
        element = stack.element(edge.dimension.id)
        assert edge.dimension.source_ref == element.source_ref
        assert edge.dimension.role == element.role
        assert (edge.dimension.min, edge.dimension.max, edge.dimension.nominal) == (
            element.min, element.max, element.nominal)


def test_a_dimension_ref_that_does_not_resolve_is_refused():
    """Both halves of the reference, and the reason the message names the path.

    A ref is the L1 proof's load-bearing mechanism; a silently-skipped one would
    leave an edge valueless and turn it into a "derived gap", which a study then
    refuses for the wrong reason.
    """
    raw = json.loads(L1_TOPOLOGY.read_text(encoding="utf-8"))
    original = raw["edges"][0]["dimension_ref"]["element"]
    raw["edges"][0]["dimension_ref"]["element"] = "no_such_element"
    with pytest.raises(TopologyError, match="has no element"):
        _write_and_load(raw)

    raw["edges"][0]["dimension_ref"] = {
        "stack": "docs/tolerance_stacks/stack_no_such_file.json",
        "element": original,
    }
    with pytest.raises(TopologyError, match="not in the tree"):
        _write_and_load(raw)


def _write_and_load(raw: dict):
    """Load a mutated topology document without writing into the repo.

    ``load_topology`` takes a path, so a mutation has to become a file. A
    module-level helper rather than a fixture, so the error-case tests read as
    single assertions -- and a temporary directory rather than the repo, because
    an invalid topology committed under ``docs/topologies/`` would fail the
    corpus tests at the top of this module.
    """
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "topology_mutated.json"
        path.write_text(json.dumps(raw), encoding="utf-8")
        return load_topology(path, repo_root=REPO_ROOT)


# --------------------------------------------------------------------------- #
# 2. the traversal: the L2 branch structure, and the four refusals            #
# --------------------------------------------------------------------------- #

@pytest.fixture(scope="module")
def pitch_system():
    """The one pitch-system topology, since 2026-10-26 ``vpa_pitch_linkage``.

    ``topology_pitch_system.json`` was folded into it that day (handoff
    ``pitch_system_folds_into_the_pitch_linkage_model``); the fixture keeps its
    name because every test below is about the pitch-system half of the graph,
    which the document's ``provenance.pitch_system_ids`` still names.
    """
    return load_topology(L2_TOPOLOGY)


#: The seven studies that were ``pitch_system``'s, by their unchanged file names.
PITCH_SYSTEM_STUDIES = sorted(TOPOLOGIES_DIR.glob("study_pitch_system_*.json"))


def pitch_system_half(topology):
    """The edges that came from ``pitch_system`` when it was folded in."""
    return [topology.edge(e)
            for e in topology.provenance["pitch_system_ids"]["edges"]]


def test_the_pitch_system_has_the_branch_structure_the_brief_describes(pitch_system):
    """The L2 structural claim, read off the graph rather than off the prose.

    The brief names three branches -- the gas spring (or hydraulic brake) off the
    pitch plate connection, the pitch links, and the ring gear off the blade
    roots. Each has to show up as a node where a study must choose, and the
    pitch-plate connection has to be one of them or the topology is a chain
    wearing a DAG's name.
    """
    branches = set(pitch_system.branch_nodes())
    assert "piston_rod_end_bore" in branches, (
        "the pitch plate connection is not a branch point -- the brief's branch 1 "
        "(gas spring / hydraulic brake) and branch 2 (pitch links) both leave "
        "from it")
    assert "pitch_arm_blade_root_clocking" in branches, (
        "the blade-root clocking interface is not a branch point -- the brief's "
        "further branch to the ring gear leaves from there")

    # The three ways out of the pitch plate connection, by the part each reaches.
    out_of_pitch_plate = {
        e.id for e in pitch_system.incident("piston_rod_end_bore")
        if e.part == "pitch_plate_215177_001"}
    assert out_of_pitch_plate == {
        "pitch_plate_flange_to_link_hole",
        "pitch_plate_flange_to_gas_spring_bushing",
        "pitch_plate_flange_to_brake_attachment",
    }

    # And the ring-gear branch really reaches the ring gear.
    assert [e.id for e in pitch_system.edges_on_part("ring_gear")] == [
        "ring_gear_mesh_to_hub_seat"]


def test_a_study_that_spans_a_branch_point_without_choosing_is_an_error(pitch_system):
    """**The named error of this archetype**, and the not-a-solver rule executable.

    Two branches off the pitch plate connection are selected and neither is
    withdrawn. The tool must stop and say where, because which of two
    statically-redundant paths binds is a mechanics decision.
    """
    study = load_study(TOPOLOGIES_DIR / "study_pitch_system_blade_angle_worst.json")
    ambiguous = replace(
        study,
        selection=list(study.selection) + ["pitch_plate_flange_to_gas_spring_bushing"],
        transforms=dict(study.transforms),
    )
    with pytest.raises(BranchAmbiguity) as excinfo:
        traverse(pitch_system, ambiguous)

    message = str(excinfo.value)
    assert "piston_rod_end_bore" in message, "the error must name the branch node"
    for candidate in ("pitch_plate_flange_to_link_hole",
                      "pitch_plate_flange_to_gas_spring_bushing"):
        assert candidate in message, "the error must name both candidate edges"
    assert "mechanics" in message, (
        "the message is the place a reader learns this is not a bug in their "
        "file but a decision the tool will not make")


def test_a_selection_that_is_not_a_chain_is_an_error(pitch_system):
    """Both shapes of :class:`BrokenChain`: a hole, and a stub.

    They are one class and two messages on purpose -- "the chain stops here" and
    "the chain finished with these left over" are found at different points in
    the walk and a reader needs to be told which.
    """
    study = load_study(
        TOPOLOGIES_DIR / "study_pitch_system_vertical_hub_to_pitch_arm.json")

    holed = [e for e in study.selection if e != "piston_length"]
    with pytest.raises(BrokenChain, match="no selected edge left to cross"):
        traverse(pitch_system, replace(study, selection=holed))

    stubbed = list(study.selection) + ["blade_root_clocking_to_hub_seat"]
    with pytest.raises(BrokenChain, match="never crossed"):
        traverse(pitch_system, replace(study, selection=stubbed))


def test_a_selection_that_closes_a_loop_is_an_error_before_the_walk(pitch_system):
    """The cycle guard, on a real loop of the real graph -- and its ordering.

    The pitch-link path out to the blade root and the hub's own blade-root seat
    close a ring, so this selection is a circuit rather than a chain. The walk
    would have reported it as a fork (at the hub A datum, where the ring's two
    arms both leave), which is true and unhelpful: the fix is not to choose a
    branch, it is to stop selecting the closure. So the loop is caught up front
    and the message names the edge whose removal makes the selection a chain.
    """
    study = load_study(
        TOPOLOGIES_DIR / "study_pitch_system_vertical_hub_to_pitch_arm.json")
    looping = replace(
        study,
        to_node="blade_root_oml",
        selection=list(study.selection) + [
            "pitch_arm_link_hole_to_clocking_hole",
            "blade_root_clocking_to_hub_seat",
            "hub_blade_root_seat_position",
        ],
    )
    with pytest.raises(CycleDetected) as excinfo:
        traverse(pitch_system, looping)
    message = str(excinfo.value)
    assert "hub_blade_root_seat_position" in message, (
        "the closing edge -- the last of the ring's edges the study lists -- is "
        "the one a reader can remove, so it is the one to name")
    assert "closes" in message, (
        "the message should point at `closes`, since a loop closure IS a "
        "legitimate quantity to ask for; it is just not a term")


def test_a_millimetre_study_that_crosses_the_coupling_is_refused(pitch_system):
    """The unit check, at the one place in the repo where units change.

    Extending the millimetre vertical chain across the pitch-arm coupling would
    add degrees to millimetres. The source workbook's own raw-millimetre total is
    a real instance of that class of number
    (``WORKSHEET_end_stop_graft.md`` section 2f), which is why this refuses
    instead of summing.
    """
    study = load_study(
        TOPOLOGIES_DIR / "study_pitch_system_vertical_hub_to_pitch_arm.json")
    crossing = replace(
        study,
        to_node="pitch_arm_blade_root_clocking",
        selection=list(study.selection) + ["pitch_arm_link_hole_to_clocking_hole"],
    )
    # The chain itself is fine -- it is the summation that cannot proceed.
    assert len(traverse(pitch_system, crossing)) == 11
    with pytest.raises(UnitMismatch) as excinfo:
        summarize(pitch_system, crossing)
    message = str(excinfo.value)
    assert "'mm'" in message and "'deg'" in message
    assert "pitch_arm_link_hole_to_clocking_hole" in message


def test_the_derived_gap_cannot_be_summed_and_must_be_named_in_closes():
    """``shank_out`` is the answer, so it is refused as a term.

    And the other direction: ``closes`` has to name the gap between the study's
    own two endpoints, or it is decoration.
    """
    topology = load_topology(L1_TOPOLOGY)
    study = load_study(L1_STUDY)

    with pytest.raises(StudyError, match="carries no dimension"):
        traverse(topology, replace(
            study, selection=list(study.selection) + ["shank_out"]))

    with pytest.raises(StudyError, match="also in the selection"):
        traverse(topology, replace(
            study, closes="fastener_grip"))

    with pytest.raises(StudyError, match="not this study's"):
        traverse(topology, replace(
            study, to_node="head_bearing_face",
            selection=["fastener_grip", "under_head_chamfer_washer",
                       "pitch_flange_thickness", "bushing_flange_thickness",
                       "spherical_bearing", "straight_bushing"]))


def test_the_two_sensitivity_studies_differ_only_by_their_transform_set():
    """One topology, one selection, two transform sets -- the ``transforms`` map.

    The case that shaped the schema: the source workbook runs two parallel
    sensitivity columns over one set of rows. If those had to be two topologies,
    every structural edit would have to be made twice.
    """
    topology = load_topology(L2_TOPOLOGY)
    worst = load_study(TOPOLOGIES_DIR / "study_pitch_system_blade_angle_worst.json")
    average = load_study(
        TOPOLOGIES_DIR / "study_pitch_system_blade_angle_average.json")

    assert worst.selection == average.selection
    assert (worst.from_node, worst.to_node) == (average.from_node, average.to_node)
    assert worst.transforms != average.transforms

    a, b = summarize(topology, worst), summarize(topology, average)
    assert [c.edge.id for c in a.chain] == [c.edge.id for c in b.chain]
    assert a.units == b.units == "deg"
    # The worst-case condition is the larger sensitivity at every edge, so it is
    # the wider band -- the only relationship between the two that is a fact
    # about the ratios rather than about the placeholder values.
    for x, y in zip(a.chain, b.chain):
        assert x.transform.ratio > y.transform.ratio
    assert a.interval.worst_case_half > b.interval.worst_case_half


def test_the_coupling_edge_is_the_only_declared_non_identity_default():
    """The design rule, checked rather than only written down.

    A sensitivity is a property of the study's *output quantity* and belongs in a
    study's map -- except where the conversion is intrinsic to the part, which in
    this repo is the pitch arm and nowhere else. If a second edge acquires a
    default transform, that argument needs re-making, so this fails and asks for
    it.
    """
    carriers = {}
    for path in topology_files():
        for edge in load_topology(path).edges:
            if edge.transform is not None:
                carriers[f"{path.stem}:{edge.id}"] = edge.transform
    assert carriers == {
        "topology_vpa_pitch_linkage:pitch_arm_link_hole_to_clocking_hole":
            "blade_root_tangential_to_rotary",
    }, (
        f"edges carrying a default transform: {carriers}. Only the pitch-arm "
        f"coupling should -- everywhere else the sensitivity depends on what a "
        f"study is measuring, so it belongs in that study's `transforms` map. See "
        f"the note on that edge.")


# --------------------------------------------------------------------------- #
# 3. the invariants, each shown failing                                       #
# --------------------------------------------------------------------------- #

def test_structural_and_gap_are_checked_against_the_part_membership():
    """The brief's definition of an edge, both directions.

    ``structural`` = a dimension of one part between two of that part's own
    interfaces; ``gap`` = between interfaces that share no part. Both are
    derivable from the graph, which is exactly why a document that mislabels one
    must fail rather than render a wrong lane.
    """
    raw = json.loads(L1_TOPOLOGY.read_text(encoding="utf-8"))

    # A structural dimension of a part that is not on both its interfaces.
    mislabelled = json.loads(json.dumps(raw))
    edge = next(e for e in mislabelled["edges"] if e["id"] == "fastener_grip")
    edge["part"] = "washer_ms21299c4k"
    with pytest.raises(TopologyError, match="not on both of its interfaces"):
        _write_and_load(mislabelled)

    # A gap between two interfaces that do share a part.
    as_gap = json.loads(json.dumps(raw))
    edge = next(e for e in as_gap["edges"] if e["id"] == "fastener_grip")
    edge["kind"] = "gap"
    edge.pop("part")
    with pytest.raises(TopologyError, match="share part"):
        _write_and_load(as_gap)

    # A structural edge that names no part at all.
    partless = json.loads(json.dumps(raw))
    next(e for e in partless["edges"]
         if e["id"] == "fastener_grip").pop("part")
    with pytest.raises(TopologyError, match="names the part it is a dimension of"):
        _write_and_load(partless)


def test_a_node_kind_must_agree_with_how_many_parts_meet_there():
    node = Node(id="n", name="n", parts=("a", "b"))
    assert node.kind == "mating_surface"
    with pytest.raises(TopologyError, match="disagrees with its parts"):
        Node(id="n", name="n", parts=("a",))
    with pytest.raises(TopologyError, match="disagrees with its parts"):
        Node(id="n", name="n", parts=("a", "b"), kind="datum_feature")
    with pytest.raises(TopologyError, match="at most two parts"):
        Node(id="n", name="n", parts=("a", "b", "c"))
    with pytest.raises(TopologyError, match="at least one part"):
        Node(id="n", name="n", parts=())
    with pytest.raises(TopologyError, match="lists a part twice"):
        Node(id="n", name="n", parts=("a", "a"))


def test_a_transform_ratio_is_a_positive_magnitude_like_a_coefficient():
    """The same rule ``Term.coefficient`` follows, for the same reason.

    Direction comes from the traversal here, so a negative ratio would give the
    arithmetic a second place to be backwards -- the property the one-``fold()``
    design exists to remove.
    """
    for bad in (-1.67, 0.0, float("nan"), float("inf")):
        with pytest.raises(TopologyError, match="finite number > 0"):
            Transform(id="t", kind="ratio", ratio=bad)

    with pytest.raises(TopologyError, match="means ratio 1.0"):
        Transform(id="t", kind="identity", ratio=2.0)
    with pytest.raises(TopologyError, match="cannot change units"):
        Transform(id="t", kind="identity", units_out="deg").resolved("mm")
    with pytest.raises(TopologyError, match="units_out must differ"):
        Transform(id="t", kind="linear_to_rotary", ratio=1.67).resolved("mm")
    with pytest.raises(TopologyError, match="is not the topology's units"):
        Transform(id="t", kind="ratio", units_in="in").resolved("mm")
    with pytest.raises(TopologyError, match="one of"):
        Transform(id="t", kind="scale_factor")

    # And the shape the documents use, which must go through.
    resolved = Transform(
        id="t", kind="linear_to_rotary", ratio=1.67, units_out="deg").resolved("mm")
    assert (resolved.units_in, resolved.units_out) == ("mm", "deg")


def test_a_dimension_keeps_the_stacks_role_vocabulary_and_refuses_a_new_word():
    """``role`` is optional here and shared, not forked.

    The alternative -- a topology-local role vocabulary -- is the fork the
    brief's watch item exists to prevent, so an unknown word must be refused
    rather than accepted as topology-native.
    """
    assert Dimension(id="d", name="d", nominal=0.0, min=0.0, max=0.0).role is None
    for role in ELEMENT_ROLES:
        assert Dimension(id="d", name="d", nominal=0.0, min=0.0, max=0.0,
                         role=role).role == role
    with pytest.raises(TopologyError, match="must be one of"):
        Dimension(id="d", name="d", nominal=0.0, min=0.0, max=0.0, role="pitch_link")
    with pytest.raises(TopologyError, match="min .* > max"):
        Dimension(id="d", name="d", nominal=0.0, min=1.0, max=0.0)


def test_dimension_exposes_every_attribute_fold_reads():
    """The duck-type guard: read out of ``fold``'s source, not written here.

    ``Term.element`` is annotated ``StackElement`` and ``Dimension`` is fed to it
    anyway. Nothing at runtime checks that, so what makes it safe is this: every
    ``<term>.element.<attr>`` in ``fold``'s body must be an attribute
    ``Dimension`` has. Widen ``fold``'s view of an element and this names the
    field, instead of a projection build raising ``AttributeError`` days later.
    """
    tree = ast.parse(inspect.getsource(fold))
    wanted = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Attribute)
        and node.value.attr == "element"
    }
    assert wanted, (
        "no `<x>.element.<attr>` access found in fold()'s source -- this reader "
        "has drifted from the function it reads, and the guard below is vacuous")
    missing = sorted(w for w in wanted if not hasattr(
        Dimension(id="d", name="d", nominal=0.0, min=0.0, max=0.0), w))
    assert missing == [], (
        f"fold() reads element attributes {missing} that Dimension does not have. "
        f"Either add them to Dimension, or Dimension can no longer be a term's "
        f"element and the topology needs a real StackElement.")


def test_a_topology_refuses_a_reference_it_cannot_resolve():
    """Every id in a topology document resolves, or the document does not load.

    A dangling reference in a graph format is the failure that renders: a node
    the layout cannot place, an edge with one end, a lane with no colour.
    """
    raw = json.loads(L1_TOPOLOGY.read_text(encoding="utf-8"))

    def mutate(fn):
        copy = json.loads(json.dumps(raw))
        fn(copy)
        return copy

    with pytest.raises(TopologyError, match="does not declare"):
        # One entry replaced, not the whole list: swapping a two-part mate for a
        # one-part list would trip the node-kind check first and this would pass
        # for the wrong reason.
        _write_and_load(mutate(
            lambda d: d["nodes"][0]["parts"].__setitem__(0, "no_such_part")))
    with pytest.raises(TopologyError, match="does not declare"):
        _write_and_load(mutate(
            lambda d: d["edges"][0].__setitem__("from", "no_such_node")))
    with pytest.raises(TopologyError, match="does not declare"):
        _write_and_load(mutate(
            lambda d: d["edges"][0].__setitem__("transform", "no_such_transform")))
    with pytest.raises(TopologyError, match="duplicate node id"):
        _write_and_load(mutate(lambda d: d["nodes"].append(d["nodes"][0])))
    with pytest.raises(TopologyError, match="reserved id"):
        _write_and_load(mutate(
            lambda d: d.setdefault("transforms", []).append({"id": "identity"})))
    with pytest.raises(TopologyError, match="expected schema"):
        _write_and_load(mutate(lambda d: d.__setitem__("schema", "something/else")))


def test_a_study_refuses_a_shape_that_would_sum_something_unintended():
    topology = load_topology(L1_TOPOLOGY)
    study = load_study(L1_STUDY)

    with pytest.raises(StudyError, match="selection is empty"):
        replace(study, selection=[])
    with pytest.raises(StudyError, match="more than once"):
        replace(study, selection=list(study.selection) + ["fastener_grip"])
    with pytest.raises(StudyError, match="not a node of topology"):
        traverse(topology, replace(study, from_node="no_such_node"))
    with pytest.raises(StudyError, match="sums between two locations"):
        traverse(topology, replace(study, from_node=study.to_node))
    with pytest.raises(StudyError, match="is a study of topology"):
        traverse(topology, replace(study, topology="pitch_system"))
    with pytest.raises(StudyError, match="not in the selection"):
        traverse(topology, replace(study, transforms={"shank_out": "identity"}))


# --------------------------------------------------------------------------- #
# 4. the citation discipline the repo's one rule requires                     #
# --------------------------------------------------------------------------- #

@pytest.mark.parametrize("path", topology_files(), ids=lambda p: p.stem)
def test_every_value_in_a_topology_carries_a_source_ref(path):
    """SOP "The one rule", applied to this archetype: nothing is invented.

    A ``dimension_ref``'s citation is whatever the referenced stack element
    carries, so this is one check over both authoring modes -- and it is the
    reason ``Dimension`` reuses ``SourceRef`` rather than declaring its own.
    """
    topology = load_topology(path)
    missing = [e.id for e in topology.edges
               if not e.derived and e.dimension.source_ref is None]
    assert missing == [], (
        f"{path.name}: edges {missing} carry a value with no source_ref. Every "
        f"value cites something -- a workbook cell, a drawing, or `assumed` with "
        f"the reason in its note.")
    for edge in topology.edges:
        if edge.derived:
            continue
        assert edge.dimension.source_ref.kind in SOURCE_REF_KINDS


#: The edges re-cited off real drawings instead of the founding workbook --
#: ``{edge id: confidence}``, so a sixth edge silently claiming better than
#: `untraced` still fails below. Four came from handoff
#: ``endstop_location_stack`` (2026-09-06, worksheet §3/§8b); the fifth,
#: ``tan_link_mount_height``, from ``policy_free_brief_residues`` (2026-09-22)
#: carrying §11b's 2026-09-10 disposition into this document at last -- spelled
#: ``tan_link_mount_overall_height`` since the 2026-10-26 fold, because the
#: linkage half's own ``tan_link_mount_height`` is a different feature.
#:
#: Every one of these is a disposition ``WORKSHEET_endstop_vision_baseline.md``
#: scored `traced` or `convention-traced` -- never a `candidate` or
#: `mismatch` row, which stay `untraced` on purpose (identity unresolved is not
#: a licence to claim better than the source workbook, which is exactly the
#: overclaiming this test used to refuse outright). §11 is the live example of
#: both halves: it traced row 42 and scored row 59 `candidate` off the SAME
#: drawing, and only one of them is here.
_RETRACED_CONFIDENCES = {
    "pitch_plate_flange_to_link_hole": "traced",
    "hub_blade_root_seat_position": "traced",
    "gas_spring_body_height": "traced",
    "piston_length": "inferred",
    "tan_link_mount_overall_height": "traced",
}


def test_every_placeholder_in_the_pitch_system_says_so(pitch_system):
    """The L2 honesty check: an ``assumed`` band names itself a placeholder.

    The brief authorised placeholder values -- "the topology is the deliverable,
    values arrive later" -- which makes *marking* them the whole of the
    obligation. ``kind: "assumed"`` is the repo's word for a value with no
    document behind it; this asserts each one also tells a reader in prose, since
    the viewer will show the note long before it shows the kind.
    """
    assumed = [(e.id, e.dimension.source_ref)
               for e in pitch_system_half(pitch_system)
               if not e.derived and e.dimension.source_ref.kind == "assumed"]
    assert assumed, (
        "the pitch-system topology has no `assumed` values at all -- either "
        "every band got sourced (excellent, delete this test) or the "
        "placeholders stopped declaring themselves")
    for edge_id, ref in assumed:
        assert ref.confidence == "untraced", (
            f"{edge_id}: an `assumed` value cannot be traced or inferred")
        assert "PLACEHOLDER" in (ref.note or ""), (
            f"{edge_id}: an `assumed` band must say in its note that it is a "
            f"placeholder and why no source exists. A reader meets the note "
            f"before the kind.")

    # Founding claim: this topology's only value source was a workbook that
    # traces nothing (WORKSHEET_end_stop_graft.md, 0 of 43). That stopped being
    # true of the whole document on 2026-09-06, when handoff
    # `endstop_location_stack` re-cited a handful of edges against drawings the
    # `endstop_vision_baseline`/`endstop_retrace_acquired_docs` sessions had
    # actually read -- so the overclaiming check is now an ALLOWLIST, named and
    # pinned, rather than a blanket refusal. Anything claiming better than
    # `untraced` that is not in `_RETRACED_CONFIDENCES` is still overclaiming.
    claiming = {e.id: e.dimension.source_ref.confidence
                for e in pitch_system_half(pitch_system)
                if not e.derived and e.dimension.source_ref.confidence != "untraced"}
    assert claiming == _RETRACED_CONFIDENCES, (
        f"edges claiming better than `untraced`: {claiming}; expected exactly "
        f"{_RETRACED_CONFIDENCES}. A new entry here must be a real disposition in "
        f"WORKSHEET_endstop_vision_baseline.md, not an inline upgrade -- and a "
        f"missing one means a citation this handoff traced quietly regressed.")
    for edge_id, ref in ((e.id, e.dimension.source_ref)
                         for e in pitch_system_half(pitch_system)
                         if not e.derived and e.id in _RETRACED_CONFIDENCES):
        assert ref.kind in ("drawing", "spec"), (
            f"{edge_id}: claims {ref.confidence!r} but cites kind {ref.kind!r} -- "
            f"only a real document backs a claim above `untraced`")
        assert ref.export is not None and ref.export.sha256, (
            f"{edge_id}: a `drawing` citation above `untraced` must carry an "
            f"established export (SOP Step 5b)")

@pytest.mark.parametrize("path", topology_files(), ids=lambda p: p.stem)
def test_every_declared_transform_cites_where_its_ratio_came_from(path):
    """A ratio is a value, and this repo's one rule does not exempt it.

    ``test_every_value_in_a_topology_carries_a_source_ref`` walks edges, which is
    where a *length* lives -- but a transform's ``ratio`` multiplies every one of
    them, so an uncited ratio launders further than an uncited band does. The
    four in the tree are the source sheet's D10/F10/D11/F11 and every one is an
    unsourced CAD constant, so they must say ``untraced`` and say ``PLACEHOLDER``
    in the note, exactly as an ``assumed`` band does. Added in review of
    ``dag_topology_format`` (2026-09-01): the shape was already right in both
    documents, and nothing held it there.

    ``identity`` is exempt because it asserts nothing -- ratio 1.0, units
    unchanged -- and because the default one is a module constant no document
    declares.
    """
    topology = load_topology(path)
    for transform in topology.transforms:
        if transform.kind == "identity":
            continue
        assert transform.source_ref is not None, (
            f"{path.name}: transform {transform.id!r} scales every edge that "
            f"carries it and cites nothing. A ratio is a value.")
        assert transform.source_ref.kind in SOURCE_REF_KINDS
        assert transform.source_ref.confidence == "untraced", (
            f"{path.name}: transform {transform.id!r} claims "
            f"{transform.source_ref.confidence!r}. Every ratio in the tree is an "
            f"unsourced constant in a workbook that traces nothing -- if one has "
            f"become traceable, this assertion is the place to say so.")
        assert "PLACEHOLDER" in (transform.source_ref.note or ""), (
            f"{path.name}: transform {transform.id!r} does not say in its note "
            f"that its ratio is a placeholder. A reader meets the note before "
            f"the confidence, and this ratio converts millimetres into the "
            f"degrees a study reports.")


def test_the_pitch_system_dimensions_are_variation_only(pitch_system):
    """Every pitch-system band is centred on zero, and the document says why.

    A single nominal-carrying dimension among them would make a study's
    ``nominal`` total read as a position sum when the rest are variations about
    an unstated nominal -- a plausible-looking number with no meaning, which is
    this repo's characteristic failure mode.

    Since the 2026-10-26 fold the document holds both kinds -- the linkage
    half carries absolute nominals -- so the rule is per edge set: every edge
    that came from ``pitch_system`` and every edge one of its seven studies
    selects (which adds the two pitch-link joints and ``pitch_link_length``).
    """
    assert len(PITCH_SYSTEM_STUDIES) == 7
    selected = {e for path in PITCH_SYSTEM_STUDIES
                for e in load_study(path).selection}
    edges = {e.id: e for e in pitch_system_half(pitch_system)}
    edges.update({e: pitch_system.edge(e) for e in selected})
    assert {"pitch_plate_link_joint", "pitch_arm_link_joint",
            "pitch_link_length"} <= set(edges)
    for edge in edges.values():
        if edge.derived:
            continue
        assert edge.dimension.nominal == 0.0, (
            f"{edge.id}: nominal {edge.dimension.nominal} on a pitch-system "
            f"edge. See the topology's provenance.variation_only.")
        assert edge.dimension.min == -edge.dimension.max
    assert "variation_only" in pitch_system.provenance


# --------------------------------------------------------------------------- #
# 4b. bodies: which parts move as one (2026-10-26)                             #
# --------------------------------------------------------------------------- #

#: The sibling solver's body and link part lists, read with ``ast`` when it is
#: on disk -- the sibling is never imported.
LINKAGE_VPA_PY = Path(r"C:\workspace\linkage\linkage\vpa.py")

#: Parts this topology puts in a mechanism body that linkage's list leaves out,
#: each with why. A difference is declared here or it is a defect; a row whose
#: difference has closed fails below, so this cannot quietly go stale.
BODY_PARTS_LINKAGE_DOES_NOT_LIST = {
    # Pressed into the 212956-005 assembly, so they move with it; linkage
    # lists the assembly alone because its mesh already draws both bearings.
    "tan_link": {"spherical_bearing_tan_link",
                 "spherical_bearing_tan_link_ms14103_3"},
    # The grip-length hardware of the four fastener stacks, folded in on
    # 2026-10-27 (`the_fastener_stacks_join_the_model`): linkage poses no
    # fasteners. Each goes with the body its bolt clamps to -- the pitch plate
    # for the three plate joints, the hub for the rotor balance-mass bolt.
    "base": {"fastener_family", "washer_ms21299c3", "washer_nas1149v0332_tt"},
    "pitch_plate": {
        "bolt_nas6403u11d", "bushing_214820_002", "washer_nas1149v0332h",
        "flanged_bushing_nas77a3_015a", "bolt_nas6403u13h",
        "straight_bushing_214820_002", "flanged_bushing_tan_link",
        "bolt_nas6404u13d", "washer_ms21299c4k",
        "flanged_bushing_unidentified", "plain_bushing_214943_002"},
}

#: Model v2 carries no hardware (its own notes say what it leaves out), so its
#: declared differences are the tangential link's two bearings, as v1's, and
#: the three piston parts v1 declares as riders, which v2 folds into the bodies
#: they move with (2026-11-08, Jeff: "the piston head components are rigidly
#: attached to the piston"; the cover is the base's). Since 2026-11-18 its
#: pitch plate is the 215177 assembly's plate and flanged bushings and the two
#: straight bushings beside them, at the two attachments the model draws
#: (the_pitch_plate_is_an_assembly_with_its_bushings): linkage poses the
#: assembly, whose mesh draws the plate and the flanged ones, and no bushing.
#:
#: Since 2026-11-19 (a_link_is_a_machined_part_and_two_bearings_each_two_races)
#: each v2 link is its machined part and its two bearings' outer races, and
#: each bearing's inner race is in the body of the part it is fixed to. Since
#: 2026-11-20 (the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack)
#: the pitch plate also carries the bolt through each lug, which no mesh linkage
#: poses draws. Since 2026-11-30 (the_mount_carries_its_sealed_bushing_pressed_into_its_bore)
#: ground also carries the sealed bushing pressed into the mount, which linkage
#: poses as part of the mount's mesh. Since 2026-12-01
#: (the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs)
#: the blade also carries the NAS8703DU8 bolt through the pitch arm's tabs, which
#: has no mesh for linkage to pose.
BODY_PARTS_LINKAGE_DOES_NOT_LIST_BY_TOPOLOGY = {
    L2_TOPOLOGY.stem: BODY_PARTS_LINKAGE_DOES_NOT_LIST,
    MODEL_V2.stem: {
        "tan_link": {"tan_link_213863_004", "tan_link_lower_outer_race", "tan_link_upper_outer_race"},
        "pitch_link": {"pitch_link_213861_002", "pitch_link_lower_outer_race",
                       "pitch_link_upper_outer_race"},
        "base": {"piston_cover_214958_002", "tan_link_lower_inner_race",
                 "sealed_bushing_214723_002",
                 # 2026-12-02: the mount end's screw and countersunk bushing
                 "screw_nas1153e14d", "countersunk_bushing_214936_002",
                 # 2026-12-03: the blade bearings' hub sides, drawn by the hub's
                 # assembly mesh, which linkage poses as the hub
                 "blade_outboard_bearing_kp52bfs428",
                 "blade_inboard_bearing_outer_race_212475_003"},
        "pitch_plate": {"piston_head_lower_214699_002", "piston_head_upper_214698_002",
                        "pitch_plate_215735_001", "flanged_bushing_nas77a3_015a",
                        "flanged_bushing_nas77a3_015a_tan_link", "bushing_214820_002",
                        "straight_bushing_214820_002", "pitch_link_upper_inner_race",
                        "tan_link_upper_inner_race", "bolt_nas6403u11d", "bolt_nas6403u14d"},
        "blade": {"pitch_link_lower_inner_race", "bolt_nas8703du8",
                  # 2026-12-02: Jeff named the clocking fasteners
                  "clocking_bolts_nas6304u10d"},
    },
}

#: Parts linkage lists in a body that this topology puts in NO body: an
#: assembly (or a bearing inside one) whose parts move in two bodies, so it is
#: in none (docs/DAG_TOPOLOGY.md, "Bodies"). linkage poses each one whole,
#: because its mesh draws all of it; here its members carry the body. Each must
#: be a part in no body with a member in the body linkage names.
LINKAGE_PARTS_IN_NO_BODY_BY_TOPOLOGY = {
    L2_TOPOLOGY.stem: {},
    MODEL_V2.stem: {
        "pitch_link": {"pitch_link", "spherical_bearing_pitch_link"},
        "tan_link": {"tan_link_212956_005"},
    },
}


def _two_part_topology(bodies):
    return Topology(
        id="t", title="t", units="mm",
        parts=[Part(id="a", name="a"), Part(id="b", name="b")],
        nodes=[Node(id="n", name="n", parts=("a", "b"), kind="mating_surface")],
        bodies=bodies)


def test_a_body_is_a_set_of_declared_parts_and_every_part_has_exactly_one():
    """``Body`` and the ``Topology`` constructor, each refusal shown."""
    with pytest.raises(TopologyError, match="kind must be one of"):
        Body(id="x", name="x", parts=("a",), kind="assembly")
    with pytest.raises(TopologyError, match="at least one part"):
        Body(id="x", name="x", parts=())
    with pytest.raises(TopologyError, match="lists a part twice"):
        Body(id="x", name="x", parts=("a", "a"))
    with pytest.raises(TopologyError, match="does not declare"):
        _two_part_topology([Body(id="x", name="x", parts=("a", "b", "c"))])
    with pytest.raises(TopologyError, match="moves with one body"):
        _two_part_topology([Body(id="x", name="x", parts=("a", "b")),
                            Body(id="y", name="y", parts=("b",))])
    with pytest.raises(TopologyError, match=r"no body round part\(s\) \['b'\]"):
        _two_part_topology([Body(id="x", name="x", parts=("a",))])
    with pytest.raises(TopologyError, match="duplicate body id"):
        _two_part_topology([Body(id="x", name="x", parts=("a",)),
                            Body(id="x", name="y", parts=("b",))])

    # Read from a document, a missing name is refused naming the body.
    with pytest.raises(TopologyError, match=r"body 'x' .* has no name"):
        Body.from_dict({"id": "x", "parts": ["a"], "kind": "body"})

    # Optional: a document that declares none has no body round anything.
    none = _two_part_topology([])
    assert none.body_of("a") is None
    both = _two_part_topology([Body(id="x", name="x", parts=("a", "b"), kind="link")])
    assert both.body_of("b").id == "x" and both.body("x").kind == "link"


def test_a_body_may_ride_with_another_that_is_posed():
    """``rides_with`` (2026-11-05): two bodies, one pose -- each refusal shown."""
    host = Body(id="x", name="x", parts=("a",))
    rider = Body(id="y", name="y", parts=("b",), rides_with="x")
    assert _two_part_topology([host, rider]).body("y").rides_with == "x"
    assert host.rides_with is None
    with pytest.raises(TopologyError, match="names the body itself"):
        Body(id="y", name="y", parts=("b",), rides_with="y")
    with pytest.raises(TopologyError, match="rides with 'nope', which the document does not declare"):
        _two_part_topology([host, Body(id="y", name="y", parts=("b",), rides_with="nope")])
    with pytest.raises(TopologyError, match="which itself rides with 'x'"):
        _two_part_topology([Body(id="x", name="x", parts=("a",), rides_with="y"), rider])
    with pytest.raises(TopologyError, match="is a link"):
        _two_part_topology([Body(id="x", name="x", parts=("a",), kind="link"), rider])


#: The bodies that move with another and the body each moves with, declared on
#: the product model: the three piston parts the stop stacks cite, which the
#: linkage solver does not pose (`the_piston_heads_and_cover_ride_with_their_
#: bodies_in_the_kinematic_model`). Folding them into their hosts would have
#: made them parts of those bodies, but raised the DAG walk's width and every
#: kind of crossing in it (`test_topology_projection.py`), so they stay bodies.
BODIES_THAT_RIDE = {
    "piston_head_lower_214699_002": "pitch_plate",
    "piston_head_upper_214698_002": "pitch_plate",
    "piston_cover_214958_002": "base",
}


def test_the_pistons_heads_and_cover_ride_the_bodies_they_sit_on():
    """The lower head sits on the piston body (a pitch-plate part) and the upper
    head stacks on the lower; the cover's flange sits on the gas-spring mount (a
    base part). Read off the topology's own node names, so a renamed seat fails
    here instead of drifting. Every one of the three is recorded under the same
    ``P3-214700.3`` sub-assembly as the piston body in 217755 (the mesh
    provenance), which is the assembly evidence the stack's nodes cannot give for
    the upper head. v1 only: model v2 folds all three (the next test)."""
    pitch_system = load_topology(L2_TOPOLOGY)
    assert {b.id: b.rides_with for b in pitch_system.bodies if b.rides_with} == BODIES_THAT_RIDE
    assert pitch_system.body_of("gas_spring_piston_214700_002").id == "pitch_plate"
    assert pitch_system.body_of("gas_spring_mount_213668_002").id == "base"
    for node_id, bodies in (
            ("piston_body_head_seat", {"pitch_plate", "piston_head_lower_214699_002"}),
            ("piston_heads_seat", {"piston_head_lower_214699_002", "piston_head_upper_214698_002"}),
            ("piston_cover_mount_flange_seat", {"base", "piston_cover_214958_002"})):
        assert set(pitch_system.node_bodies(node_id)) == bodies, node_id


#: Model v2's bodies and parts, in Jeff's reading order (2026-11-08): "the hub,
#: the tangential link mount, the gas spring mount, the piston cover, in that
#: order" and "pitch plate, piston, lower piston head, upper piston head"; the
#: bodies in the loop's order, and the blade entered from the pitch link (arm
#: before root). The page reads in this order (``walk_order``).
MODEL_V2_BODIES = {
    # 2026-12-03: the blade's two bearings where the walk reaches them -- the
    # mount's seat face leads to the hub's datum A, A to the blade bores, each
    # bore to its bearing; since 2026-12-12 the hub's two bearing shoulders reach
    # the inboard race through its seat before the outboard bearing's fit
    "base": ["hub", "tan_link_mount_215175_002", "blade_inboard_bearing_outer_race_212475_003",
             "blade_outboard_bearing_kp52bfs428",
             "gas_spring_mount_213668_002", "piston_cover_214958_002",
             # 2026-12-02: the mount end's other cheek and the screw, where the
             # walk reaches them
             "countersunk_bushing_214936_002", "screw_nas1153e14d",
             "sealed_bushing_214723_002", "tan_link_lower_inner_race"],
    "tan_link": ["tan_link_lower_outer_race", "tan_link_213863_004", "tan_link_upper_outer_race"],
    "pitch_plate": ["tan_link_upper_inner_race",
                    "bolt_nas6403u14d",
                    "straight_bushing_214820_002",
                    "flanged_bushing_nas77a3_015a_tan_link",
                    "pitch_plate_215735_001",
                    "bushing_214820_002",
                    "bolt_nas6403u11d",
                    "flanged_bushing_nas77a3_015a",
                    "pitch_link_upper_inner_race",
                    "gas_spring_piston_214700_002",
                    "piston_head_lower_214699_002",
                    "piston_head_upper_214698_002",
                    "pitch_plate_215177_001"],
    "pitch_link": ["pitch_link_upper_outer_race", "pitch_link_213861_002",
                   "pitch_link_lower_outer_race"],
    "blade": ["pitch_link_lower_inner_race", "bolt_nas8703du8", "pitch_arm", "blade_root",
              "clocking_bolts_nas6304u10d"],
}
# Since 2026-11-19 each link reads from the end the walk enters it by, and
# each inner race is listed where its link enters the mating body (the
# walk enters a body at its earliest listed part an edge reaches). Since
# 2026-11-20 the pitch plate is listed in the order its walk first reaches
# each part: in from the tangential link's race, through that lug's bolt,
# straight and flanged bushings to the plate, out through the pitch link's
# straight bushing, bolt and flanged bushing to its race, then the piston;
# the 215177 container, which has no row, last.

#: The parts v2 puts in no body (2026-11-19): each link assembly and its two
#: bearings, whose races move in two bodies. Every other part is in one.
MODEL_V2_IN_NO_BODY = {"pitch_link", "spherical_bearing_pitch_link",
                       "spherical_bearing_pitch_link_upper", "tan_link_212956_005",
                       "spherical_bearing_tan_link", "spherical_bearing_tan_link_ms14103_3"}


def test_model_v2_folds_the_piston_heads_and_cover_into_the_bodies_they_move_with():
    """No riders on v2: the heads are the pitch plate's parts and the cover the
    base's, so the piston's three seats are inside one body each."""
    v2 = load_topology(MODEL_V2)
    assert {b.id: list(b.parts) for b in v2.bodies} == MODEL_V2_BODIES
    assert [b.id for b in v2.bodies] == list(MODEL_V2_BODIES)
    assert [b.id for b in v2.bodies if b.rides_with] == []
    assert v2.walk_order == "authored"
    for node_id, body in (("piston_body_head_seat", "pitch_plate"),
                          ("piston_heads_seat", "pitch_plate"),
                          ("piston_cover_mount_flange_seat", "base")):
        assert v2.node_bodies(node_id) == (body,), node_id


def test_no_name_on_model_v2_says_spindle():
    """Jeff, 2026-11-08: "Need to stop calling everything a spindle, the only
    spindle is the main bearings in the hub that the entire prop rotates about
    (the spindle/shaft is not even in this model)." Every authored string on v2
    a reader sees; ids keep v1's words (they are shared), and v1 keeps its own."""
    raw = json.loads(MODEL_V2.read_text(encoding="utf-8"))
    said = []

    def scan(where, obj):
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key in ("name", "title", "description", "note") and isinstance(value, str):
                    if "spindle" in value.lower():
                        said.append((where, key, value))
                else:
                    scan(f"{where}.{key}", value)
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                scan(f"{where}[{i}]", item)

    scan(MODEL_V2.name, raw)
    assert said == []


#: v2 edges carrying the dimension v1's edge of the same id holds (handoff
#: v2_carries_the_ten_citations_v1_already_has_and_its_own_stop_stacks).
V2_TAKEN_FROM_V1 = {
    "gas_spring_mount_datum_a_to_end_stop", "gas_spring_mount_flange_to_end_stop",
    "piston_cover_flange_to_end_stop", "piston_head_lower_thickness",
    "piston_head_lower_face_flatness", "piston_head_upper_thickness",
    "pitch_link_length", "tan_link_length", "tan_link_mount_overall_height",
}
# The tenth, pitch_arm_link_hole_to_clocking_hole, left v2 on 2026-12-01
# (the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs):
# its clocking node is two now, one on each part, and a shared id keeps its ends.

#: v2 edges read off 215735-A and 213863-004-A on 2026-11-23 (handoff
#: v2_reads_the_pitch_plate_the_pitch_arm_and_the_tangential_link_sheets);
#: tests/test_kinematic.py READ_OFF_THE_SHEETS pins each by value.
V2_READ_OFF_THEIR_SHEETS = {
    "pitch_plate_pilot_to_piston_flange", "pitch_plate_pilot_to_piston_fasteners",
    "pitch_plate_link_bushing_bores_position", "pitch_plate_link_flanged_bushing_radius",
    "pitch_plate_link_flanged_bushing_bore_to_seat",
    "pitch_plate_tan_link_bushing_bores_position",
    "pitch_plate_tan_link_flanged_bushing_radius",
    "pitch_plate_tan_link_flanged_bushing_bore_to_seat",
    "pitch_plate_link_flanged_bushing_height", "tan_link_race_bores",
}

#: v2 edges read off 215071-C on 2026-12-01 (handoff
#: the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs);
#: tests/test_kinematic.py READ_OFF_THE_SHEETS pins each by value.
V2_READ_OFF_215071_C = {
    "pitch_arm_bore_to_link_bore", "pitch_arm_bore_to_datum_a",
    "pitch_arm_bore_to_clocking_holes", "pitch_arm_tab_slot_width",
}

#: The two arm edges the same handoff read and left open: 215071-C calls the
#: countersink with no band, and positions the slot by its median plane.
V2_LEFT_OPEN_BY_THEIR_SHEET = {"pitch_arm_link_bore_to_countersink", "pitch_arm_datum_a_to_tab_slot"}

#: v2 edges read off the sheets already in hand on 2026-12-01 (handoff
#: v2_cites_the_sheets_already_read); tests/test_kinematic.py
#: READ_OFF_THE_SHEETS pins each by value.
V2_READ_OFF_THE_SHEETS_IN_HAND = {
    "piston_body_id_datum_to_od", "piston_body_id_datum_to_flange",
    "piston_body_head_boss_to_fasteners", "gas_spring_mount_boss_to_seat",
    "gas_spring_mount_seat_to_bushing_bore", "tan_link_mount_height",
    "tan_link_mount_pilot_to_bore", "tan_link_mount_gas_spring_pilot_to_pilot",
    "pitch_link_race_bores", "pitch_link_straight_bushing_wall",
    "tan_link_straight_bushing_wall", "blade_root_boss_to_clocking",
    "hub_spindle_to_tan_link_mount_face", "tan_link_mount_sealed_bushing_wall",
    "tan_link_mount_sealed_bushing_flange_thickness",
}

#: The ones the same handoff read and left open; each note opens "Open. "
#: and says what its sheet gives instead (test_kinematic.py
#: LEFT_OPEN_ON_THE_SHEETS_IN_HAND names the document).
#: piston_body_id_datum_to_head_seat left v2 on 2026-12-09
#: (the_piston_body_is_held_in_the_end_stop_model): 214700-002 places the
#: shoulder from the top face, V2_THE_PISTON_BODY_FROM_ITS_TOP. The piston
#: body's fastener and head-boss edges left on 2026-12-11, re-rooted on its
#: datum B: V2_READ_OFF_THE_FRESH_READ.
V2_LEFT_OPEN_BY_THE_SHEETS_IN_HAND = {
    "gas_spring_mount_boss_to_fasteners",
    "gas_spring_mount_cover_boss_to_flange", "gas_spring_mount_cover_boss_to_fasteners",
    "piston_head_upper_pilot_to_step_face", "piston_head_upper_fasteners_to_step_face",
    "piston_cover_pilot_to_end_stop", "piston_cover_fasteners_to_end_stop",
    "piston_head_lower_pilot_to_feather_stop", "tan_link_mount_fasteners_to_bore",
    "tan_link_mount_gas_spring_fasteners_to_fasteners",
    "tan_link_mount_bore_to_sealed_bushing_seat",
    "pitch_link_straight_bushing_bore_to_end", "tan_link_straight_bushing_bore_to_end",
    "hub_boss_to_tan_link_mount_fasteners",
    "tan_link_mount_sealed_bushing_bore_to_flange",
}

#: The slide the pitch plate rides, read against the Slydring catalogue and left
#: open (handoff the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets):
#: the catalogue gives the ring's wall, reference only, and no bore.
V2_LEFT_OPEN_BY_THE_SLYDRING_CATALOGUE: set = set()
# 2026-12-02 (the_december_2_rulings_are_entered): the slide's inputs are on its
# ends by Jeff's ruling (option A), so its note says the value is to come.

#: v2 edges on the standard parts that cite their spec sheet (handoff
#: v2s_standard_parts_cite_their_spec_sheets, 2026-11-22): the inner races'
#: widths (MS14101-3, MS14103-3) and the bushings' flange thicknesses (NAS77).
V2_CITE_THEIR_SPEC_SHEETS = {
    "pitch_link_upper_inner_race_width", "tan_link_upper_inner_race_width",
    # 2026-12-01 (every_fit_in_the_end_stop_study_cites_its_two_diameters):
    # the arm end's race, the same MS14101-3 (213862-002-A item 2, qty 2)
    "pitch_link_lower_inner_race_width",
    "pitch_link_flanged_bushing_flange_thickness",
    "tan_link_flanged_bushing_flange_thickness",
}

#: The other edges on those parts, read against the same sheets and left
#: open, each note saying what the sheet gives instead of the missing
#: relation: the race centre and bore edges and the bushings' wall and
#: squareness. The bolts' shank spans left on 2026-12-11 for
#: V2_STRAIGHTNESS_PER_INCH.
V2_LEFT_OPEN_BY_THEIR_SPEC_SHEET = {
    f"{k}_{s}" for k in ("pitch_link", "tan_link") for s in (
        "lower_outer_race_od_to_centre", "upper_outer_race_od_to_centre",
        "lower_inner_race_bore_to_ball", "upper_inner_race_bore_to_ball",
        "upper_inner_race_face_to_ball", "flanged_bushing_wall",
        "flanged_bushing_bore_to_flange")} | {"pitch_link_lower_inner_race_face_to_ball"} | {
    # 2026-12-01: the four ball joints, whose sheets print a breakaway torque
    # and no radial play (spec library event 0012)
    f"{k}_{end}_ball_joint" for k in ("pitch_link", "tan_link") for end in ("lower", "upper")}

#: The study's seven press fits (2026-12-01, handoff
#: every_fit_in_the_end_stop_study_cites_its_two_diameters): each note opens
#: "Press fit: " and quotes the drawing note that makes it one. The eighth, the
#: countersunk bushing, by 217755's note 8 (2026-12-11, handoff
#: the_fresh_reads_sure_findings_are_entered_in_the_model).
V2_PRESS_FITS_CITE_WHAT_MAKES_THEM_ONE = {
    f"{k}_{end}_outer_race_press_fit" for k in ("pitch_link", "tan_link") for end in ("lower", "upper")} | {
    "pitch_link_flanged_bushing_press_fit", "tan_link_flanged_bushing_press_fit",
    "tan_link_mount_sealed_bushing_press_fit", "tan_link_mount_countersunk_bushing_fit"}


#: Values Jeff ruled on 2026-12-02 where no sheet prints one (handoff
#: the_december_2_rulings_are_entered, docs/SOP_TOLERANCE_STACK.md "A ruling"):
#: zero play on the four ball joints (ruling 5), zero eccentricity on the twelve
#: ball-centre rows (ruling 6, applied to the whole class), zero wall on the two
#: flanged bushings (ruling 7). Each is `assumed` / `ruled`, zero wide.
V2_RULED_ZERO = {
    f"{k}_{s}" for k in ("pitch_link", "tan_link") for s in (
        "lower_outer_race_od_to_centre", "upper_outer_race_od_to_centre",
        "lower_inner_race_bore_to_ball", "upper_inner_race_bore_to_ball",
        "lower_inner_race_face_to_ball", "upper_inner_race_face_to_ball",
        "lower_ball_joint", "upper_ball_joint", "flanged_bushing_wall")}

#: Read 2026-12-02 off the sheets Jeff's rulings brought in: 211395-007-A's
#: fillet profile as a radial band, 215198-A's other cheek bore, MS14101-3's W on
#: the mount end's race, and 213668-002's note 12 on the rings' spacing.
V2_READ_OFF_DECEMBER_2 = {
    "blade_root_boss_to_inboard_bearing_race", "tan_link_mount_bore_to_far_cheek_bore",
    "tan_link_lower_inner_race_width", "gas_spring_mount_ring_groove_spacing",
}

#: The hub's chain (handoff the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount,
#: 2026-12-03), rooted on 212966-006's datums: each blade 1 bearing bore from A
#: and from B, and the mount's fastener holes from B, are valued; the inboard
#: bearing's ball contact is Jeff's zero clearance; so is A to the mount's seat
#: face F, through the top bearing bore's floor and the top of the boss (review
#: round 2); the two shrink fits quote 214373-003's note ("Press fit: ").
#: The two bearings' own runouts were open until their sheets arrived
#: (2026-12-09, below).
V2_READ_OFF_THE_HUB_SHEET = {
    "hub_main_bearing_seat_face_to_blade1_inboard_bearing_bore",
    "hub_main_bearing_bore_to_blade1_inboard_bearing_bore",
    "hub_main_bearing_seat_face_to_blade1_outboard_bearing_bore",
    "hub_main_bearing_bore_to_blade1_outboard_bearing_bore",
    "hub_main_bearing_bore_to_tan_link_mount_fasteners",
    "blade_root_inboard_race_on_outer_raceway",
    # review round 2: datum A to F, 103.35 + 18.00 - 12.05, all off 212966-006
    "hub_main_bearing_seat_face_to_top_bearing_flange", "hub_top_flange_to_top_deck",
    "hub_tan_link_mount_seat_to_top_deck",
}
V2_LEFT_OPEN_HUB_CHAIN: set = set()

#: The sheets that arrived 2026-12-09 (handoff
#: the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps): the
#: outboard bearing across itself off MS27642G's -52 row on Jeff's ruling, the
#: inboard race's raceway off 212475-003-B, and the countersunk bushing's bore
#: and inner end off 214936-002-A.
V2_READ_OFF_THE_ARRIVED_SHEETS = {
    "blade_outboard_bearing_od_to_bore", "blade_inboard_bearing_outer_race_od_to_raceway",
    "tan_link_mount_countersunk_bushing_wall",
    "tan_link_mount_countersunk_bushing_bore_to_race_face",
}
#: The fresh read's sure findings, entered 2026-12-11 (handoff
#: the_fresh_reads_sure_findings_are_entered_in_the_model): the piston body's
#: holes and head boss from its datum B (F7), and the gas-spring mount's boss
#: from its datum B (F9). test_kinematic.py READ_OFF_THE_SHEETS pins each value.
V2_READ_OFF_THE_FRESH_READ = {
    "piston_body_id_datum_to_fasteners", "piston_body_id_datum_to_head_boss",
    "gas_spring_mount_bushing_bore_to_boss",
}
V2_HUB_CHAIN_SHRINK_FITS = {
    "blade_outboard_bearing_shrink_fit", "blade_inboard_bearing_outer_race_shrink_fit",
}


def test_v2_hub_folds_datum_a_to_the_mount_seat_as_the_sheet_and_the_mesh_measure_it():
    """212966-006 places F from A in three: sh 2 SECTION A-A (D4) 103.35 ±0.10,
    A up to the top bearing bore's floor; sh 3 DETAIL D (G12) 18.00 ±0.05, the
    floor up to the top of the boss; sh 3 DETAIL AA (G5) 12.05 ±0.05, from F up
    to the top of the boss, so a chain from A to F crosses it backwards. The
    hub assembly's mesh puts the four faces at z -54.35, 49.00, 67.00 and 54.95:
    F 109.30 above A. Review round 2 folded the first authoring as 133.40."""
    import tolerance_stack.topology as T
    v2 = load_topology(MODEL_V2)
    study = T.Study(id="hub_a_to_f", title="datum A to F", topology=v2.id,
                    from_node="hub_main_bearing_seat_face", to_node="tan_link_mount_hub_face",
                    selection=["hub_main_bearing_seat_face_to_top_bearing_flange",
                               "hub_top_flange_to_top_deck", "hub_tan_link_mount_seat_to_top_deck"])
    result = summarize(v2, study)
    assert [c.sign for c in result.chain] == [1, 1, -1]
    assert result.interval.nominal == pytest.approx(109.30, abs=1e-9)
    assert (result.interval.min, result.interval.max) == pytest.approx((109.10, 109.50), abs=1e-9)

#: Left open on 2026-12-02, each note opening "Open. ": the outboard seat's
#: place, which 216332 already cites from the bearing node. (The mount screw's
#: race-to-countersunk span was left open the same day for want of a length;
#: since 2026-12-10 it carries the shank's rate, below.)
V2_LEFT_OPEN_DECEMBER_2: set = set()

#: The blade root on its two bearings (2026-12-11, handoff
#: the_blade_root_is_a_line_through_its_two_bearings): the joint node and the
#: three edges that hung on it are gone, 216332's ⌖ Ø0.08 A B is the outboard
#: land's place from the boss (cited once, where it belongs), and 211395-007's
#: ⊥ Ø0.01 A squares the boss to the shoulder. test_kinematic.py
#: READ_OFF_THE_SHEETS pins both by value.
V2_THE_BLADE_ROOT_ON_TWO_BEARINGS = {
    "blade_root_boss_to_outboard_bearing_seat", "blade_root_shoulder_to_pitch_arm_boss",
}
#: Read on the blade's hit list (2026-12-12, handoff
#: the_last_three_bodies_are_worked_down_the_hit_list): NAS8703DU8's head to its
#: shank, NAS8702-8716 sheet 3 note /5/, which the edge's note had said was not
#: in the inbox. Pinned by value below.
V2_READ_OFF_THE_HIT_LIST = {"pitch_arm_bolt_head_to_shank"}
#: The blade's axial chain through its inboard bearing (2026-12-12, handoff
#: the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered): the hub's
#: 57.750 between its two bearing shoulders, each shoulder's runout to its bore,
#: the race's outside square to its seated face, and the raceway and the blade's
#: integral race each placed along the axis from their datum A. Pinned by value
#: below.
V2_THE_AXIAL_CHAIN = {
    "hub_blade1_outboard_to_inboard_bearing_shoulder", "hub_blade1_outboard_bearing_bore_to_shoulder",
    "hub_blade1_inboard_bearing_bore_to_shoulder", "blade_inboard_bearing_outer_race_od_to_face",
    "blade_inboard_bearing_outer_raceway_to_face", "blade_root_inboard_bearing_race_to_shoulder",
}
V2_GONE_WITH_THE_JOINT_NODE = {
    "hub_blade_axis_offset", "blade_root_bearing_to_pitch_arm_boss",
    "blade_root_bearing_to_pitch_arm_shoulder",
}


def test_v2_the_arm_bolts_head_to_shank_is_half_its_concentricity_fim():
    """.003 FIM over a turn is twice the offset between the head's axis and the
    shank's: +/-.0015 in, 0.0381 mm, read off the spec's note and so inferred."""
    d = load_topology(MODEL_V2).edge("pitch_arm_bolt_head_to_shank").dimension
    assert (d.nominal, d.min, d.max, d.plus_minus) == pytest.approx((0.0, -0.0381, 0.0381, 0.0381))
    assert (d.source_ref.kind, d.source_ref.document, d.source_ref.sheet, d.source_ref.cell,
            d.source_ref.confidence) == ("spec", "NAS8702-8716.pdf", 3, "note /5/", "inferred")
    assert ".003 FIM" in d.source_ref.callout


def test_v2_the_blades_axial_chain_reads_its_sheets():
    """The one traced axial dimension (212966-006's 57.750 ±0.050, DETAIL F) and
    five halves of a frame, each inferred: a runout's or a perpendicularity's
    zone, or a profile's to B and A along the axis."""
    v2 = load_topology(MODEL_V2)
    d = v2.edge("hub_blade1_outboard_to_inboard_bearing_shoulder").dimension
    assert (d.nominal, d.min, d.max, d.plus_minus) == pytest.approx((57.75, 57.7, 57.8, 0.05))
    assert (d.source_ref.document, d.source_ref.sheet, d.source_ref.zone, d.source_ref.callout,
            d.source_ref.confidence) == ("212966-006", 4, "H8", "57.750 ±0.050", "traced")
    halves = {
        "hub_blade1_outboard_bearing_bore_to_shoulder": ("212966-006", 4, "C3", "↗ 0.05 D-E"),
        "hub_blade1_inboard_bearing_bore_to_shoulder": ("212966-006", 4, "F2", "↗ 0.05 D-E"),
        "blade_inboard_bearing_outer_race_od_to_face": ("212475-003", 1, "F7", "⊥ Ø0.05 A"),
        "blade_inboard_bearing_outer_raceway_to_face": ("212475-003", 2, "C4", "⌓ 0.050 B A"),
        "blade_root_inboard_bearing_race_to_shoulder": ("211395-007", 1, "E6", "⌓ 0.05 B A"),
    }
    for edge_id, (document, sheet, zone, frame) in halves.items():
        d = v2.edge(edge_id).dimension
        assert (d.nominal, d.min, d.max, d.plus_minus) == pytest.approx((0.0, -0.025, 0.025, 0.025)), edge_id
        ref = d.source_ref
        assert (ref.document, ref.sheet, ref.zone, ref.confidence) == (document, sheet, zone, "inferred"), edge_id
        assert frame in ref.callout, edge_id
    # Each profile edge runs from the feature to its datum A: written from A, a
    # plane datum reads as placing the blade's hinge support and its tilt moves
    # the hinge line (filed against body_propagation).
    assert v2.edge("blade_root_inboard_bearing_race_to_shoulder").to_node == "blade_root_pitch_arm_shoulder"
    assert v2.edge("blade_inboard_bearing_outer_raceway_to_face").to_node == "hub_blade1_inboard_bearing_shoulder"
    # The seat is one node on both parts, as every seat of v2 is.
    assert set(v2.node("hub_blade1_inboard_bearing_shoulder").parts) == {
        "blade_inboard_bearing_outer_race_212475_003", "hub"}


def test_v2_the_arm_bolt_has_a_station_at_each_tab_and_one_fit():
    """F11: the bolt is held at both tabs with the race between them, so a
    station at each, two straightness spans through the race's station, and one
    fit in the link bore (a second, from the far tab into the same bore, would
    hold the bolt by a seat and two pilots on one part, a shape the held-part
    table does not read)."""
    v2 = load_topology(MODEL_V2)
    ids = {n.id for n in v2.nodes}
    assert {"pitch_arm_bolt_shank_at_near_tab", "pitch_arm_bolt_shank_at_far_tab",
            "pitch_arm_bolt_shank_at_race"} <= ids
    assert "pitch_arm_bolt_shank_at_link_bore" not in ids
    spans = {e.id: (e.from_node, e.to_node) for e in v2.edges if e.part == "bolt_nas8703du8"
             and e.id.startswith("pitch_arm_bolt_shank_")}
    assert spans == {
        "pitch_arm_bolt_shank_near_tab_to_race": ("pitch_arm_bolt_shank_at_near_tab",
                                                  "pitch_arm_bolt_shank_at_race"),
        "pitch_arm_bolt_shank_race_to_far_tab": ("pitch_arm_bolt_shank_at_race",
                                                 "pitch_arm_bolt_shank_at_far_tab")}
    fits = [e.id for e in v2.edges if e.kind == "gap" and e.to_node == "pitch_arm_link_bore"]
    assert fits == ["pitch_arm_bolt_in_link_bore"]
    assert v2.edge("pitch_arm_bolt_in_link_bore").from_node == "pitch_arm_bolt_shank_at_near_tab"
    assert v2.edge("pitch_arm_bolt_head_to_shank").to_node == "pitch_arm_bolt_shank_at_near_tab"

#: The shank edges whose sheets print straightness per inch of length
#: (2026-12-09, handoff four_rules_derive_the_rows_that_wait_on_no_one): no
#: dimension, a cited ``per_length`` rate the zone rules read over the span.
#: The mount screw's second span joined on 2026-12-10 (handoff
#: the_first_body_is_worked_down_the_hit_list): one shank, one rate. The two
#: NAS6403 bolts' four spans joined on 2026-12-11 (handoff
#: the_pitch_plate_is_worked_down_the_hit_list): their BB, as NAS6304's. The
#: arm bolt's one span became two on 2026-12-12 (a station at each tab).
V2_STRAIGHTNESS_PER_INCH = {
    "pitch_arm_bolt_shank_near_tab_to_race", "pitch_arm_bolt_shank_race_to_far_tab",
    "pitch_arm_clocking_bolt_shank_root_to_arm",
    "tan_link_mount_screw_shank_sealed_to_race", "tan_link_mount_screw_shank_race_to_countersunk",
} | {f"{k}_bolt_shank_{s}" for k in ("pitch_link", "tan_link")
     for s in ("straight_to_race", "race_to_flanged")}

#: The piston body placed as 214700-002 A dimensions it (2026-12-09, handoff
#: the_piston_body_is_held_in_the_end_stop_model): from the flange face up to
#: the top face, then down to the shoulder the lower head seats on. v1's two
#: citations; the shoulder's edge keeps v1's id, the flange's starts on v2's seat.
V2_THE_PISTON_BODY_FROM_ITS_TOP = {
    "piston_body_flange_seat_to_top", "piston_body_shoulder_to_top",
}


def test_model_v2_locates_the_tan_link_mount_by_boss_seat_and_fasteners():
    """Jeff, 2026-11-08: the mount sits on the hub's top face, is located
    radially by the hub's circular boss, and is clocked by the fasteners round
    its perimeter. And the hub's axis reaches the pitch plate nowhere: the
    plate is located through the piston, the piston through the mount's
    bushings."""
    v2 = load_topology(MODEL_V2)
    pilot = v2.edge("hub_boss_in_tan_link_mount_pilot")
    assert (pilot.kind, pilot.interface) == ("gap", "pin_in_bore")
    assert (pilot.from_node, pilot.to_node) == ("hub_spindle_bore_axis",
                                                "tan_link_mount_pilot_bore")
    assert set(v2.node("tan_link_mount_fastener_clocking").parts) == {
        "tan_link_mount_215175_002", "hub"}
    into_bore = {e.other_end("tan_link_mount_bore") for e in v2.incident("tan_link_mount_bore")
                 if e.part == "tan_link_mount_215175_002"}
    # ... and, since 2026-11-30, the face its sealed bushing's flange seats on.
    assert into_bore == {"tan_link_mount_hub_face", "tan_link_mount_pilot_bore",
                         "tan_link_mount_fastener_clocking",
                         "tan_link_mount_sealed_bushing_seat",
                         # and, since 2026-12-02, its other cheek's bore
                         "tan_link_mount_far_cheek_bore"}
    # Its joint with the gas-spring mount (2026-11-17) is located from the hub
    # joint's: the upper bore from the pilot bore, the upper ring from the lower.
    upper = {e.id: (e.from_node, e.to_node) for e in v2.edges
             if e.part == "tan_link_mount_215175_002" and "gas_spring" in e.id}
    assert upper == {
        "tan_link_mount_gas_spring_pilot_to_pilot": (
            "tan_link_mount_gas_spring_pilot_bore", "tan_link_mount_pilot_bore"),
        "tan_link_mount_gas_spring_fasteners_to_fasteners": (
            "gas_spring_mount_fastener_clocking", "tan_link_mount_fastener_clocking")}
    # The ten edges that took v1's citation and the ten read off their own
    # sheets (both 2026-11-23) are valued; the two pitch arm edges 215071-C
    # leaves open say what it has instead; every other v2 edge still waits on
    # its own drawing.
    for edge in v2.edges:
        if edge.id in (V2_TAKEN_FROM_V1 | V2_READ_OFF_THEIR_SHEETS
                       | V2_CITE_THEIR_SPEC_SHEETS | V2_READ_OFF_215071_C
                       | V2_READ_OFF_THE_SHEETS_IN_HAND | V2_RULED_ZERO
                       | V2_READ_OFF_DECEMBER_2 | V2_READ_OFF_THE_HUB_SHEET
                       | V2_THE_PISTON_BODY_FROM_ITS_TOP | V2_READ_OFF_THE_ARRIVED_SHEETS
                           | V2_READ_OFF_THE_FRESH_READ | V2_THE_BLADE_ROOT_ON_TWO_BEARINGS
                           | V2_READ_OFF_THE_HIT_LIST | V2_THE_AXIAL_CHAIN):
            assert edge.dimension is not None, edge.id
            continue
        assert edge.dimension is None, edge.id
        if edge.id in V2_LEFT_OPEN_BY_THEIR_SHEET:
            assert (edge.note or "").startswith("Open. 215071-C"), edge.id
            continue
        if edge.id in V2_LEFT_OPEN_BY_THE_SLYDRING_CATALOGUE:
            assert (edge.note or "").startswith(
                "Open. trelleborg_aerospace_gb_en.pdf"), edge.id
            continue
        if edge.id in ((V2_LEFT_OPEN_BY_THEIR_SPEC_SHEET - V2_RULED_ZERO)
                       | V2_LEFT_OPEN_BY_THE_SHEETS_IN_HAND | V2_LEFT_OPEN_DECEMBER_2
                       | V2_LEFT_OPEN_HUB_CHAIN):
            assert (edge.note or "").startswith("Open. "), edge.id
            continue
        if edge.id in V2_STRAIGHTNESS_PER_INCH:
            assert (edge.note or "").startswith("Straightness per inch: "), edge.id
            continue
        if edge.id in V2_PRESS_FITS_CITE_WHAT_MAKES_THEM_ONE | V2_HUB_CHAIN_SHRINK_FITS:
            assert (edge.note or "").startswith("Press fit: "), edge.id
            assert "JPS00078" in edge.note, edge.id
            continue
        assert "Value to come" in (edge.note or ""), edge.id
    assert "hub_to_pitch_plate_spindle_coaxiality" not in {e.id for e in v2.edges}
    assert {e.other_end("pitch_plate_spindle_bore_axis")
            for e in v2.incident("pitch_plate_spindle_bore_axis")} == {
        # each lug's flanged bushing bore (2026-11-20: v1's attachment bores
        # are not in v2; the bolt stack says where the link attaches)
        "pitch_plate_link_flanged_bushing_bore", "pitch_plate_tan_link_flanged_bushing_bore",
        "pitch_plate_pilot_in_piston_id",
        # the piston body's flange seat and fastener pattern (2026-11-17)
        "piston_body_plate_flange_seat", "gas_spring_piston_fastener_clocking"}


def test_model_v2_base_is_a_stack_hub_tan_link_mount_gas_spring_mount_cover():
    """Jeff, 2026-11-10, asked whether the gas-spring mount seats on the
    tangential link mount only: "Yes, mount on mount." So the base's contacts
    run hub -> tangential link mount -> gas-spring mount -> piston cover, the
    hub touches the gas-spring mount nowhere, and the mount's base reaches the
    feather stop by one route: 213668-002 dimensions the top face straight
    from datum A, and the cover flange only from the stop."""
    v2 = load_topology(MODEL_V2)
    base = {"hub", "tan_link_mount_215175_002", "gas_spring_mount_213668_002",
            "piston_cover_214958_002"}
    contacts = {frozenset(n.parts) for n in v2.nodes
                if len(n.parts) == 2 and set(n.parts) <= base}
    assert contacts == {
        frozenset({"hub", "tan_link_mount_215175_002"}),
        frozenset({"tan_link_mount_215175_002", "gas_spring_mount_213668_002"}),
        frozenset({"gas_spring_mount_213668_002", "piston_cover_214958_002"})}
    assert set(v2.node("tan_link_mount_gas_spring_seat").parts) == {
        "gas_spring_mount_213668_002", "tan_link_mount_215175_002"}
    for node in v2.nodes:
        assert set(node.parts) != {"hub", "gas_spring_mount_213668_002"}, node.id
    assert "gas_spring_mount_hub_face" not in {n.id for n in v2.nodes}
    hub_reaches = {e.other_end("hub_spindle_bore_axis")
                   for e in v2.incident("hub_spindle_bore_axis")}
    assert not any("gas_spring_mount_213668_002" in v2.node(n).parts for n in hub_reaches)
    height = v2.edge("tan_link_mount_overall_height")
    assert (height.part, height.from_node, height.to_node) == (
        "tan_link_mount_215175_002", "tan_link_mount_gas_spring_seat",
        "tan_link_mount_hub_face")
    from_seat = {e.id: e.other_end("tan_link_mount_gas_spring_seat")
                 for e in v2.incident("tan_link_mount_gas_spring_seat")
                 if e.part == "gas_spring_mount_213668_002"}
    assert from_seat == {
        "gas_spring_mount_seat_to_bushing_bore": "gas_spring_mount_bushing_bore",
        "gas_spring_mount_datum_a_to_end_stop": "endstop_feather_contact",
        # the boss that locates the seat radially (2026-11-17)
        "gas_spring_mount_boss_to_seat": "gas_spring_mount_locating_boss"}
    into_flange = {e.other_end("piston_cover_mount_flange_seat")
                   for e in v2.incident("piston_cover_mount_flange_seat")
                   if e.part == "gas_spring_mount_213668_002"}
    assert into_flange == {"endstop_feather_contact", "gas_spring_mount_cover_locating_boss"}


def test_walk_order_is_a_word_the_topology_checks():
    assert WALK_ORDERS[0] == "nearest_fork"
    assert _bare("t").walk_order == WALK_ORDERS[0]
    with pytest.raises(TopologyError, match="walk_order must be one of"):
        Topology(id="t", title="t", units="mm", walk_order="by_hand")


@pytest.mark.parametrize("path", BODIED_TOPOLOGIES, ids=lambda p: p.stem)
def test_the_pitch_system_declares_a_body_round_every_part(path):
    """The two topologies that declare bodies -- one per model since
    2026-11-08 -- and the shape each declares."""
    topology = load_topology(path)
    assert topology.bodies, f"{topology.id} declares no bodies"
    in_none = MODEL_V2_IN_NO_BODY if path == MODEL_V2 else set()
    for part in topology.parts:
        assert (topology.body_of(part.id) is None) == (part.id in in_none), part.id
    kinds = {b.id: b.kind for b in topology.bodies}
    assert {k for k, v in kinds.items() if v == "link"} == {"pitch_link", "tan_link"}
    # Every topology that does not declare them still loads, and none do.
    for other in topology_files():
        if other not in BODIED_TOPOLOGIES:
            assert load_topology(other).bodies == []


@pytest.mark.parametrize("path", topology_files(), ids=lambda p: p.stem)
def test_a_model_that_reuses_anothers_ids_means_the_same_feature_by_each(path):
    """``ids_from`` (docs/DAG_TOPOLOGY.md, "Models") lets the 3D surface read
    the other model's bindings and sweeps on every id the two share, so each
    shared id must name the same thing in both: a node its kind and parts, an
    edge its kind, ends, part and interface. A shared id that drifted would
    carry a binding onto the wrong face without a word. The check is
    :func:`check_shared_ids`; a finer model may state a shared feature on a
    part inside the other's (2026-11-19), pinned on a fixture below."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    source = raw.get("ids_from")
    if source is None:
        return
    other_path = TOPOLOGIES_DIR / f"topology_{source}.json"
    assert other_path.exists(), f"{path.name}: ids_from names {source!r}, not committed"
    shared = check_shared_ids(load_topology(path), load_topology(other_path))
    assert shared, f"{path.name} declares ids_from {source!r} and shares no id with it"


def test_model_v2_is_the_projections_first_model():
    """The nav opens the projection's first model when the reader has chosen
    none (``VA.bootModel``). The builder lists a model ahead of the model it
    reuses ids from (``in_model_order``) and keeps file-name order otherwise,
    so v2 is first because it supersedes v1 -- not because its name sorts
    first."""
    ordered = in_model_order([load_topology(p) for p in topology_files()])
    assert ordered[0].id == load_topology(MODEL_V2).id


def _bare(topology_id, ids_from=None, edges=("shared",)):
    nodes = [Node(id="a", name="a", kind="datum_feature", parts=["p"]),
             Node(id="b", name="b", kind="datum_feature", parts=["p"])]
    return Topology(id=topology_id, title=topology_id, units="mm", ids_from=ids_from,
                    parts=[Part(id="p", name="p")], nodes=nodes,
                    edges=[Edge(id=e, name=e, kind="structural", from_node="a", to_node="b", part="p")
                           for e in edges])


def test_a_model_is_listed_ahead_of_the_model_it_reuses_ids_from():
    """Whatever the file names: z reuses a's ids, so z comes first; an
    unrelated model keeps its place."""
    a, m, z = _bare("a"), _bare("m"), _bare("z", ids_from="a")
    assert [t.id for t in in_model_order([a, m, z])] == ["z", "a", "m"]
    assert [t.id for t in in_model_order([a, m])] == ["a", "m"]
    assert [x[0] for x in in_model_order([("pa", a), ("pz", z)])] == ["pz", "pa"], (
        "the builder's (path, raw, topology) rows sort by their topology")


def test_a_shared_id_has_one_identity_key_the_source_models():
    """``identity_topology_id``: an edge id a model shares with the model it
    reuses ids from is keyed to that model; an id only it has, or any id of a
    model with no ``ids_from``, keeps its own. The annotator's
    ``AA.identityKey`` applies the same rule before it writes."""
    v1 = _bare("v1")
    v2 = _bare("v2", ids_from="v1", edges=("shared", "new_edge"))
    both = {"v1": v1, "v2": v2}
    assert identity_topology_id(v2, "shared", both) == "v1"
    assert identity_topology_id(v2, "new_edge", both) == "v2"
    assert identity_topology_id(v1, "shared", both) == "v1"
    assert identity_topology_id(v2, "shared", {"v2": v2}) == "v2", "source absent: never a guess"
    live = {t.id: t for t in (load_topology(p) for p in topology_files())}
    v2_live = live[load_topology(MODEL_V2).id]
    assert identity_topology_id(v2_live, "pitch_link_length", live) == v2_live.ids_from
    assert identity_topology_id(v2_live, "pitch_plate_pilot_in_piston", live) == v2_live.id


def test_a_feature_moved_onto_a_member_keeps_the_source_models_key():
    """``feature_identity_key`` (2026-11-19, a_link_is_a_machined_part_and_two_
    bearings_each_two_races): v2's link sphere centres sit on the outer races,
    where v1 puts them on the link assemblies, and stay v1's features -- keyed
    under v1's part, so Jeff's bindings on v1's are the one record both read.
    A node only v2 has, and v1's node on the same part, keep their own rule."""
    live = {t.id: t for t in (load_topology(p) for p in topology_files())}
    v2 = live[load_topology(MODEL_V2).id]
    v1_id = v2.ids_from
    moved = {"pitch_link_lower_sphere_centre": ("pitch_link_lower_outer_race", "pitch_link"),
             "pitch_link_upper_sphere_centre": ("pitch_link_upper_outer_race", "pitch_link"),
             "tan_link_lower_sphere_centre": ("tan_link_lower_outer_race", "tan_link_212956_005"),
             "tan_link_upper_sphere_centre": ("tan_link_upper_outer_race", "tan_link_212956_005")}
    from tolerance_stack.model_view import model_view  # noqa: PLC0415 -- as the other model-view checks here
    view = {f["id"]: f["identity"] for f in model_view(v2, None, live)["features"]}
    for node, (race, assembly) in moved.items():
        assert v2.node(node).parts == (race,)
        assert feature_identity_key(v2, race, node, live) == (v1_id, assembly)
        assert view[f"{race}@{node}"] == {"topology_id": v1_id, "part": assembly, "node": node}
    assert feature_identity_key(v2, "pitch_link_lower_inner_race", "pitch_link_lower_ball_centre",
                                live) == (v2.id, "pitch_link_lower_inner_race")
    assert feature_identity_key(v2, "hub", "hub_spindle_bore_axis", live) == (v1_id, "hub")
    assert feature_identity_key(v2, "pitch_link_lower_outer_race", "pitch_link_lower_sphere_centre",
                                {v2.id: v2}) == (v2.id, "pitch_link_lower_outer_race"), \
        "source absent: never a guess"


@pytest.mark.parametrize("bad", ["", "v2", 7])
def test_ids_from_names_another_topology(bad):
    with pytest.raises(TopologyError, match="ids_from"):
        _bare("v2", ids_from=bad)


def _linkage_part_lists(source: str) -> dict:
    """``{"BODY_PARTS": {...}, "LINK_PARTS": {...}}`` out of ``linkage/vpa.py``."""
    import ast

    out = {}
    for node in ast.parse(source).body:
        target = (node.target if isinstance(node, ast.AnnAssign)
                  else node.targets[0] if isinstance(node, ast.Assign)
                  and len(node.targets) == 1 else None)
        if isinstance(target, ast.Name) and target.id in ("BODY_PARTS", "LINK_PARTS"):
            out[target.id] = ast.literal_eval(node.value)
    return out


@pytest.mark.skipif(not LINKAGE_VPA_PY.exists(),
                    reason=f"the linkage repo is not at {LINKAGE_VPA_PY}")
@pytest.mark.parametrize("path", BODIED_TOPOLOGIES, ids=lambda p: p.stem)
def test_the_mechanism_bodies_are_linkages_own(path):
    """The five bodies linkage poses carry linkage's part lists, compared whole.

    ``kind`` follows the list it came from: ``BODY_PARTS`` are bodies,
    ``LINK_PARTS`` are links. The only difference allowed is the declared one.
    Linkage reading this file instead of keeping its own lists is linkage's
    change to make, later.
    """
    pitch_system = load_topology(path)
    theirs = _linkage_part_lists(LINKAGE_VPA_PY.read_text(encoding="utf-8"))
    assert set(theirs) == {"BODY_PARTS", "LINK_PARTS"}, (
        f"read {sorted(theirs)} out of linkage/vpa.py")
    expected = {**{k: ("body", set(v)) for k, v in theirs["BODY_PARTS"].items()},
                **{k: ("link", set(v)) for k, v in theirs["LINK_PARTS"].items()}}
    ours = {b.id: (b.kind, set(b.parts)) for b in pitch_system.bodies
            if b.id in expected}
    assert set(ours) == set(expected), (
        f"linkage poses {sorted(expected)}; this topology declares "
        f"{sorted(ours)} of them")
    for body_id, (kind, parts) in expected.items():
        our_kind, our_parts = ours[body_id]
        extra = BODY_PARTS_LINKAGE_DOES_NOT_LIST_BY_TOPOLOGY[path.stem].get(body_id, set())
        unbodied = LINKAGE_PARTS_IN_NO_BODY_BY_TOPOLOGY[path.stem].get(body_id, set())
        assert our_kind == kind, f"{body_id}: {our_kind!r} here, {kind!r} in linkage"
        assert unbodied <= parts, (
            f"{body_id}: linkage no longer lists {sorted(unbodied - parts)} -- delete them "
            f"from LINKAGE_PARTS_IN_NO_BODY_BY_TOPOLOGY")
        for part_id in unbodied:
            assert pitch_system.body_of(part_id) is None, f"{part_id} is in a body here"
            assert any(pitch_system.within(p, part_id) for p in our_parts), (
                f"{part_id} has no member in {body_id}")
        assert our_parts == (parts - unbodied) | extra, (
            f"{body_id}: {sorted(our_parts)} here, {sorted(parts)} in linkage, and the declared "
            f"difference is {sorted(extra)} added, {sorted(unbodied)} in no body")
        assert not (extra & parts), (
            f"{body_id}: linkage now lists {sorted(extra & parts)} itself -- "
            f"delete them from BODY_PARTS_LINKAGE_DOES_NOT_LIST")


# --------------------------------------------------------------------------- #
# 5. the vocabularies, paired with the document an author reads               #
# --------------------------------------------------------------------------- #

#: ``(what, anchor, constant)`` -- the same pairing shape
#: ``tests/test_sop_vocabulary.py`` uses, for the same reason: the constant is
#: the definition and the document is what an author reads, and a word must
#: reach both.
_DOC_VOCABULARIES = (
    ("Node.kind", "\n`kind` on a node is one of ", NODE_KINDS),
    ("Edge.kind", "\n`kind` on an edge is one of ", EDGE_KINDS),
    ("Transform.kind", "\n`kind` on a transform is one of ", TRANSFORM_KINDS),
    ("Body.kind", "\n`kind` on a body is one of ", BODY_KINDS),
    ("Edge.interface", "\n`interface` on a gap edge is one of ", INTERFACE_KINDS),
    ("Node.interface", "\n`interface` on a node two parts share is one of ",
     SHARED_NODE_INTERFACES),
    ("Topology.walk_order", "\n`walk_order` on a topology is one of ", WALK_ORDERS),
    ("Form.kind", "\n`kind` on a form callout is one of ", FORM_KINDS),
)


def doc_pipe_list(anchor: str, text: str | None = None) -> tuple[str, ...]:
    body = text if text is not None else DOC.read_text(encoding="utf-8")
    at = body.find(anchor)
    assert at >= 0, (
        f"docs/DAG_TOPOLOGY.md no longer contains {anchor!r}, so this pairing "
        f"reads nothing. Re-anchor it on the sentence that now carries the list "
        f"-- do not delete the check.")
    assert body.find(anchor, at + 1) < 0, (
        f"{anchor!r} appears twice in docs/DAG_TOPOLOGY.md; the pairing would "
        f"silently read whichever came first")
    start = body.index("`", at + len(anchor))
    end = body.index("`", start + 1)
    return tuple(w.strip()
                 for w in re.sub(r"\s+", " ", body[start + 1:end]).split("|"))


@pytest.mark.parametrize("what, anchor, constant", _DOC_VOCABULARIES,
                         ids=[row[0] for row in _DOC_VOCABULARIES])
def test_the_doc_spells_the_same_vocabularies_the_code_enforces(what, anchor, constant):
    spelled = doc_pipe_list(anchor)
    assert set(spelled) == set(constant), (
        f"docs/DAG_TOPOLOGY.md and `{what}` disagree about the vocabulary:\n"
        f"  the doc teaches, the code refuses: {sorted(set(spelled) - set(constant))}\n"
        f"  the code accepts, the doc omits:   {sorted(set(constant) - set(spelled))}\n"
        f"A word must reach both. The constant is the definition; the doc's list "
        f"is what an author reads.")
    assert spelled == tuple(constant), (
        f"same words, different order: doc {spelled} vs {tuple(constant)}")


def test_the_vocabulary_pairing_can_fail():
    """A pairing demonstrated only by passing has not shown it reads anything."""
    live = DOC.read_text(encoding="utf-8")
    for _what, anchor, constant in _DOC_VOCABULARIES:
        spelled = doc_pipe_list(anchor, live)
        assert spelled == tuple(constant)          # anti-vacuity, on the real text

        span = " | ".join(constant)
        widened = live.replace(f"{anchor}`{span}`", f"{anchor}`{span} | invented`")
        assert widened != live, f"could not rewrite the {anchor!r} list in place"
        assert doc_pipe_list(anchor, widened) != tuple(constant)

        narrowed = live.replace(
            f"{anchor}`{span}`",
            f"{anchor}`{' | '.join(constant[:-1])}`")
        assert doc_pipe_list(anchor, narrowed) != tuple(constant)


def test_the_doc_states_the_not_a_solver_rule():
    """The brief's locked decision 2: *"Write this into the repo docs so nobody
    drifts into constraint solving."* This is that instruction, mechanised at the
    level a doc-scan guard can reach -- the words have to be there.
    """
    text = DOC.read_text(encoding="utf-8")
    for phrase in ("not a solver", "statically redundant", "human"):
        assert re.search(re.escape(phrase), text, re.I), (
            f"docs/DAG_TOPOLOGY.md does not say {phrase!r}. The locked brief's "
            f"decision 2 requires the not-a-solver rule to be written down where "
            f"an author reads it, so nobody drifts into constraint solving.")


def test_the_doc_names_every_committed_document():
    """A format doc that does not name its own examples sends a reader hunting."""
    text = DOC.read_text(encoding="utf-8")
    missing = [p.name for p in topology_files() + study_files()
               if p.name not in text]
    assert missing == [], (
        f"docs/DAG_TOPOLOGY.md does not name {missing}. Every committed topology "
        f"and study is an example the doc should point at.")


def test_the_default_transform_is_the_identity_and_is_safe_to_share():
    """``IDENTITY`` is a module-level constant handed to every transformless edge.

    That is only safe because ``Transform`` is frozen and ``resolved()`` returns a
    new object: otherwise one topology's units would leak into the next one's
    default. Both halves are asserted, because the second is the non-obvious one.
    """
    assert (IDENTITY.kind, IDENTITY.ratio) == ("identity", 1.0)
    assert (IDENTITY.units_in, IDENTITY.units_out) == (None, None)

    mm = IDENTITY.resolved("mm")
    assert (mm.units_in, mm.units_out) == ("mm", "mm")
    inch = IDENTITY.resolved("in")
    assert (inch.units_in, inch.units_out) == ("in", "in")
    assert (IDENTITY.units_in, IDENTITY.units_out) == (None, None), (
        "resolved() mutated the shared default instead of returning a new one")

    with pytest.raises(Exception):
        IDENTITY.ratio = 2.0            # frozen

    # An edge that declares no transform gets it, rather than carrying a copy.
    edge = Edge(id="e", name="e", from_node="a", to_node="b", part="p")
    assert edge.transform is None


# --------------------------------------------------------------------------- #
# 6. the structural inventory: the counts a document states, derived          #
# --------------------------------------------------------------------------- #

#: ``label stem -> how the graph computes it``. These are the six numbers a
#: reader of ``docs/DAG_TOPOLOGY.md``, or of a topology's own notes, is given
#: about the shape of a graph they are not holding -- and every one is a one-line
#: derivation, which is why none of them may be maintained by hand. Added in
#: review of ``dag_topology_format`` (2026-09-01) after two of the six shipped
#: wrong: the pitch system was introduced as having "three grounded loops" where
#: its cycle rank is 4 (the hydraulic-brake path, modelled in the same document,
#: is the fourth), and the L1 topology as having "six interfaces" where it has 7.
_COUNTABLES = {
    "part": lambda t: len(t.parts),
    "interface": lambda t: len(t.nodes),
    "edge": lambda t: len(t.edges),
    "branch point": lambda t: len(t.branch_nodes()),
    "grounded loop": lambda t: _cycle_rank(t),
    "gap edge": lambda t: sum(1 for e in t.edges if e.kind == "gap"),
}

#: Number *words* count, because they age exactly like digits -- "twenty-three
#: edges" is how one of the two wrong figures above was spelled. Zero is
#: deliberately absent: ``no`` is a determiner far more often than a count ("it
#: names no part"), and admitting it would make this scanner fire on prose.
#: Spell a zero as ``0``, which the digit branch reads.
_NUMBER_WORDS = {
    w: i for i, w in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve "
        "thirteen fourteen fifteen sixteen seventeen eighteen nineteen "
        "twenty".split())
}
_NUMBER_WORDS.update({"twenty-" + w: 20 + i for i, w in enumerate(
    "one two three four five six seven eight nine".split(), start=1)})
del _NUMBER_WORDS["zero"]


def _cycle_rank(topology) -> int:
    """Independent cycles, from the module that owns the graph.

    It lived here until 2026-09-30, when a second test needed it
    (``tests/test_topology_projection.py``'s spanning-walk check) and a graph
    property computed in two places became a graph property that could disagree
    with itself. ``Topology.cycle_rank`` carries the derivation and the reason
    it counts components rather than assuming one; this stays as the name the
    pairing below reads, because that is what this module's own
    falsifiability check names.
    """
    return topology.cycle_rank()


def stated_counts(sentence: str) -> dict:
    """Every ``<number> <label>`` in one sentence, as ``{label stem: [values]}``."""
    words = "|".join(sorted(_NUMBER_WORDS, key=len, reverse=True))
    found = {}
    for stem in _COUNTABLES:
        pattern = (r"\b(\d+|" + words + r")\s+"
                   + stem.replace(" ", r"\s+") + r"s?\b")
        for token in re.findall(pattern, sentence, re.IGNORECASE):
            value = (int(token) if token.isdigit()
                     else _NUMBER_WORDS[token.lower()])
            found.setdefault(stem, []).append(value)
    return found


def inventory_sentences(text: str) -> list:
    """The sentences of ``text`` that count **two or more** different labels.

    That threshold is the whole discrimination this scanner makes, and it is
    worth stating plainly because it is also its blind spot. A sentence counting
    one label is nearly always a claim about a *subset* -- "modelled here as two
    parts because the referenced element names no part for the flange" -- and
    reading those as inventory claims produced a false positive on the first run
    of this guard. A sentence counting two or more is describing the graph. So a
    single-label restatement of a whole-graph count is **not** caught here; the
    review overlay carries that as a reviewer's item.
    """
    flat = re.sub(r"\s+", " ", text)
    return [s for s in re.split(r"(?<=[.;:])\s", flat)
            if len(stated_counts(s)) >= 2]


#: The topology document's OWN prose -- the fields a reader with the file open
#: is given, and therefore every field that can carry a hand-copied count.
#:
#: Named rather than spelled inline inside the guard below, because
#: ``test_every_prose_field_the_count_pairing_claims_is_really_scanned``
#: replays the scan over each one: a key dropped from here is a surface that
#: silently stops being paired, which is the one failure a passing guard cannot
#: report about itself. ``description`` was exactly that between
#: ``stack_title_style_pass`` (2026-09-14), which added the field and moved a
#: structural inventory of two graphs into it, and this list --
#: ``ISSUE_20260914_topology_description_sits_outside_the_structural_count_guard``.
#: It is also the copy the **viewer renders** (the nav rail's hover tooltip),
#: so the unguarded copy was the one a reader is shown.
PROSE_FIELDS = ("title", "description", "notes", "provenance")


def own_prose(raw: dict) -> str:
    """A topology document's own scanned prose, as one blob to scan.

    ``json.dumps`` rather than a join because ``provenance`` is a nested object:
    dumping it reaches its strings without this function having to know its
    shape, and the punctuation it adds is what the sentence splitter reads as a
    boundary anyway.
    """
    return json.dumps({k: v for k, v in raw.items() if k in PROSE_FIELDS})


def prose_candidates(raw: dict) -> dict:
    """Every **top-level** field of a topology document that is prose rather than
    structure: a string, a flat list of strings the way ``notes`` is, or a flat
    object of strings the way ``provenance`` is.

    This is deliberately independent of ``PROSE_FIELDS`` -- it is what the
    completeness arm of the pairing test measures that tuple *against*, so it
    must not read it. Nested prose (an edge's note, a study's description) is
    out of scope on purpose: the guard this serves was written for the
    document's own header, and widening it is a decision with its own false
    positives, not a tidy-up.

    **The list arm is load-bearing and was missing until review.** ``notes`` is
    a ``list[str]``, and it is the field carrying the primary hand-copied
    inventory this whole guard exists for -- so a version of this function that
    knew only ``str`` and ``dict`` could not see the one key that matters, and
    the completeness arm below silently could not fire for it. (``own_prose``
    was never affected: it dumps the raw value, so the *guard proper* has always
    scanned ``notes``. What was overstated was the completeness arm's claim.)
    ``test_every_prose_field_the_count_pairing_claims_is_really_scanned``'s
    reachability arm now measures exactly that, per field, so a fourth JSON
    shape cannot arrive unnoticed the way the second did.
    """
    prose = {}
    for key, value in raw.items():
        if isinstance(value, str):
            prose[key] = value
        elif isinstance(value, (dict, list)) and value and all(
                isinstance(v, str) for v in
                (value.values() if isinstance(value, dict) else value)):
            prose[key] = json.dumps(value)
    return prose


def unlisted_inventory_fields(fields: tuple) -> list[str]:
    """``<file>:<key>`` for every top-level prose field of a committed topology
    that states an inventory of the graph and is **not** in ``fields``.

    ``fields`` is an argument rather than a read of ``PROSE_FIELDS``, and that
    is the whole design: it is what lets the test below replay this scan against
    a tuple with one key removed and require the removal to be *reported*. A
    scan that reads the constant it is measuring cannot notice a key leaving it
    -- the defect this function answers, which this repo has now shipped twice
    in the same fortnight, once in the guard and once in the guard's own
    falsifiability check.
    """
    unlisted = []
    for path in topology_files():
        raw = json.loads(path.read_text(encoding="utf-8"))
        for key, text in prose_candidates(raw).items():
            if inventory_sentences(text) and key not in fields:
                unlisted.append(f"{path.name}:{key}")
    return unlisted


def doc_section_for(topology_file: Path) -> str:
    """The ``###`` section of ``docs/DAG_TOPOLOGY.md`` that names this document.

    Anchored on the file name rather than on a heading level or an ordinal, so
    the pairing survives the document being reorganised.
    """
    text = DOC.read_text(encoding="utf-8")
    sections = [s for s in re.split(r"^### ", text, flags=re.M)[1:]
                if topology_file.name in s.split("\n", 1)[0]]
    assert len(sections) == 1, (
        f"docs/DAG_TOPOLOGY.md has {len(sections)} `###` sections whose heading "
        f"names {topology_file.name}; this pairing needs exactly one. Every "
        f"committed topology gets a section that introduces it -- do not delete "
        f"the check, re-anchor it.")
    return sections[0]


@pytest.mark.parametrize("path", topology_files(), ids=lambda p: p.stem)
def test_the_doc_states_this_graphs_whole_shape_and_states_it_right(path):
    """``docs/DAG_TOPOLOGY.md`` introduces each topology with a **complete**,
    derived inventory -- all six counts, in one sentence, each one the graph's.

    Completeness is asserted, not just correctness, because the failure a
    doc-scan guard is otherwise blind to is a *deleted* number rather than a
    wrong one (the overlay's 2026-08-12 entry). Requiring every label means
    dropping four of the six goes red instead of silently reducing the guard's
    reach.
    """
    topology = load_topology(path)
    expected = {stem: how(topology) for stem, how in _COUNTABLES.items()}

    sentences = inventory_sentences(doc_section_for(path))
    assert len(sentences) == 1, (
        f"docs/DAG_TOPOLOGY.md's {path.name} section has {len(sentences)} "
        f"sentences counting the graph, and this pairing wants exactly one: "
        f"{sentences}")
    stated = stated_counts(sentences[0])
    assert sorted(stated) == sorted(_COUNTABLES), (
        f"docs/DAG_TOPOLOGY.md's inventory of {path.name} states "
        f"{sorted(stated)}; it must state all of {sorted(_COUNTABLES)}, because "
        f"a count that is simply absent is the one this guard cannot see.")
    assert {k: v[0] for k, v in stated.items()} == expected, (
        f"docs/DAG_TOPOLOGY.md's inventory of {path.name} says "
        f"{ {k: v[0] for k, v in stated.items()} }; the graph is {expected}. Do "
        f"not retype these -- `_COUNTABLES` in this module computes every one.")


@pytest.mark.parametrize("path", topology_files(), ids=lambda p: p.stem)
def test_a_topologys_own_notes_count_the_graph_they_describe(path):
    """The same check where the second copy lives: the document's own prose.

    A topology's ``description``/``notes``/``provenance`` restate its shape for a
    reader who has the file open, which is a hand-copy of something derivable and
    therefore ages the way every other hand-copy in this repo has. The fields
    scanned are ``PROSE_FIELDS``; do not spell them again here.
    """
    topology = load_topology(path)
    expected = {stem: how(topology) for stem, how in _COUNTABLES.items()}
    raw = json.loads(path.read_text(encoding="utf-8"))
    prose = own_prose(raw)

    for sentence in inventory_sentences(prose):
        for stem, values in stated_counts(sentence).items():
            wrong = sorted({v for v in values if v != expected[stem]})
            assert not wrong, (
                f"{path.name} states {wrong} {stem}(s); the graph has "
                f"{expected[stem]}. In: {sentence!r}")


def test_the_structural_count_pairing_can_fail():
    """The scanner reads; and the two figures it was written for come back wrong.

    Both halves matter. A pairing shown only by passing has not shown it parses
    anything, and this one has a regex, a number-word table and a sentence
    splitter between it and the text.
    """
    # It parses digits and words the same way, and does not match a label
    # through an intervening word.
    assert stated_counts("23 edges and 1 gap edge") == {
        "edge": [23], "gap edge": [1]}
    assert stated_counts("twenty-three edges")["edge"] == [23]
    assert stated_counts("no node has three incident edges") == {}
    # One label is a subset claim and is skipped; two or more is an inventory.
    assert inventory_sentences("Modelled here as two parts because.") == []
    assert len(inventory_sentences("It has 2 parts and 3 edges.")) == 1

    # The two figures that shipped wrong on 2026-08-31, replayed verbatim.
    l2_as_shipped = ("Twelve parts, twenty interfaces, twenty-three edges, four "
                     "branch points, three grounded loops (pitch links, gas "
                     "spring, ring gear), one gap edge (the end stop).")
    assert stated_counts(l2_as_shipped)["grounded loop"] == [3]
    assert _cycle_rank(load_topology(L2_BEFORE_THE_FOLD)) == 4, (
        "the pitch system's cycle rank -- 4, not the 3 the document shipped")
    assert stated_counts(l2_as_shipped)["interface"] == [20]     # this one was right

    l1_as_shipped = ("graph: six interfaces, five clamped members in series, the "
                     "fastener grip in parallel with them, and 1 gap edge.")
    assert stated_counts(l1_as_shipped)["interface"] == [6]
    assert len(load_topology(L1_TOPOLOGY).nodes) == 7, (
        "the L1 topology's interface count -- 7, not the 6 the document shipped")

    # And the live text really is read by the completeness assertion above: the
    # inventory sentence exists and every label reaches it.
    for path in topology_files():
        sentences = inventory_sentences(doc_section_for(path))
        assert len(sentences) == 1
        assert sorted(stated_counts(sentences[0])) == sorted(_COUNTABLES)


def test_every_prose_field_the_count_pairing_claims_is_really_scanned():
    """The pairing's **scope**, replayed -- not just its parser.

    ``test_the_structural_count_pairing_can_fail`` above proves the scanner
    reads; it says nothing about *where* the scanner is pointed, and the defect
    this test exists for was entirely a scope defect: ``description`` carried a
    correct-today inventory of two graphs for a fortnight while the tuple listed
    three other fields
    (``ISSUE_20260914_topology_description_sits_outside_the_structural_count_guard``).

    Four arms, and the same lesson learned twice getting to them.

    1. **Parser + per-field reach.** A wrong inventory planted in each
       ``PROSE_FIELDS`` entry in turn comes back wrong through ``own_prose``.
    2. **The filter filters** -- a key outside the tuple is not scanned, which
       is what makes arm 1 a claim about scope rather than about strings.
    3. **Reachability.** Every listed field is one ``prose_candidates`` returns
       for some committed topology.
    4. **Completeness, and its own replay.** Nothing in the corpus states an
       inventory in a field the tuple omits -- and dropping any key that has
       something to report *is* reported. Which keys those are is **derived**
       from the corpus, never listed: a hand-listed set makes appending one
       correct, guarded inventory sentence redden the guard's own
       demonstration, which is a spurious red in the last place you want one
       (``ISSUE_20260915_the_prose_field_replay_pins_which_fields_the_corpus_states_an_inventory_in``).

    Arms 1 and 2 alone were vacuous, and measurably so: a loop over
    ``PROSE_FIELDS`` cannot notice a key **leaving** it, it just does one fewer
    iteration (measured: dropping ``description`` left this test green, which is
    the same vacuity one level up from the defect it was written for). So arm 4
    measures the tuple against the corpus via ``prose_candidates``, which does
    not read it.

    Arm 3 is there because arm 4 then failed the same way one field over, and
    review caught it rather than a tier: ``notes`` is a ``list[str]``, a shape
    the first ``prose_candidates`` did not know, so dropping ``notes`` -- the key
    carrying the primary hand-copy this entire guard exists for -- also left the
    whole module green. Reachability is the question that separates "this field
    states no inventory today" from "this field is invisible to the scanner",
    and only the first of those is a safe silence.
    """
    topology = load_topology(L1_TOPOLOGY)
    expected = {stem: how(topology) for stem, how in _COUNTABLES.items()}
    # Two labels, so the sentence splitter reads it as an inventory rather than
    # a subset claim, and both figures wrong so either label catches it.
    planted = (f"As a graph: {expected['part'] + 1} parts, "
               f"{expected['edge'] + 1} edges.")

    for field in PROSE_FIELDS:
        sentences = inventory_sentences(own_prose({field: planted}))
        assert len(sentences) == 1, (
            f"a planted inventory in {field!r} produced {len(sentences)} "
            f"inventory sentences; {field!r} is in PROSE_FIELDS, so the guard "
            f"claims to read it")
        stated = stated_counts(sentences[0])
        assert {stem: values[0] for stem, values in stated.items()} == {
            "part": expected["part"] + 1, "edge": expected["edge"] + 1}, (
            f"the planted counts in {field!r} did not come back wrong: {stated}")

    # And the filter really filters: a field outside the tuple is not scanned,
    # which is what makes the loop above a claim about scope at all.
    assert inventory_sentences(own_prose({"id": planted})) == []

    # REACHABILITY. Every field PROSE_FIELDS lists is one `prose_candidates`
    # can actually see in the corpus -- which is NOT the same question as
    # whether it happens to state an inventory today, and it is the question
    # that was missed: `notes` is a `list[str]`, so a `prose_candidates` that
    # knew only `str` and `dict` returned it for no document, and the
    # completeness arm below could not fire for the very field the guard exists
    # for. A field listed here but invisible there has an UNMEASURED reach, not
    # a clean one.
    reachable = set()
    # The frozen L1 document is part of the corpus this arm measures: it is the
    # one remaining carrier of a flat-string `provenance`.
    for path in [*topology_files(), L1_TOPOLOGY]:
        raw = json.loads(path.read_text(encoding="utf-8"))
        reachable |= set(prose_candidates(raw))
    assert set(PROSE_FIELDS) <= reachable, (
        f"PROSE_FIELDS lists {sorted(set(PROSE_FIELDS) - reachable)}, which "
        f"`prose_candidates` returns for no committed topology -- so the "
        f"completeness arm below cannot see those fields and would stay green "
        f"if they left the tuple. Either teach prose_candidates that field's "
        f"JSON shape (it knows str, list[str] and flat dict[str]), or drop the "
        f"key until a document carries it.")

    # COMPLETENESS. Every top-level prose field of every committed topology
    # that states an inventory is one PROSE_FIELDS lists.
    assert unlisted_inventory_fields(PROSE_FIELDS) == [], (
        f"{unlisted_inventory_fields(PROSE_FIELDS)} state an inventory of the "
        f"graph and PROSE_FIELDS does not list them, so nothing pairs those "
        f"copies to the graph they describe. Add the key -- never retype the "
        f"counts.")

    # ...and that arm REPLAYED, per member: dropping a key from the tuple has
    # to be reported, for every key the corpus gives it something to report.
    # The first version of this test only looped over PROSE_FIELDS, which
    # cannot see a key leave; this one runs the scan against a reduced tuple
    # and requires the reduction to name the field it removed.
    replayed = set()
    for field in PROSE_FIELDS:
        without = tuple(f for f in PROSE_FIELDS if f != field)
        named = unlisted_inventory_fields(without)
        if not named:
            continue    # nothing in the corpus states an inventory there
        replayed.add(field)
        assert all(n.endswith(f":{field}") for n in named), (
            f"dropping {field!r} from PROSE_FIELDS reported {named}, which "
            f"names some other field -- the scan is not attributing what it "
            f"finds to the key that went missing.")
    # Which fields SHOULD have been replayed, derived rather than listed. Run
    # with an empty tuple, `unlisted_inventory_fields` reports every top-level
    # prose field of every committed topology that states an inventory at all
    # -- so this is the same one scanner, asked the question from the other
    # end, with nothing hand-maintained between the two.
    #
    # It used to be the literal `{"description", "notes"}`, which pinned *which
    # fields the corpus happens to state an inventory in*: appending one
    # correct, already-guarded inventory sentence to `provenance.structure` --
    # an ordinary authoring act, caught by the guard proper if it went wrong --
    # reddened the guard's own demonstration, with a message that diagnosed the
    # opposite case (a field MISSING from the set, when the reader was holding
    # one that had been added). A demonstration that fails for an unrelated
    # reason is how a guard gets deleted.
    #
    # The intersection is belt-and-braces: the completeness arm above has
    # already asserted that nothing outside PROSE_FIELDS states an inventory,
    # so this line does not depend on that arm having run first.
    expects_replay = {n.rsplit(":", 1)[1]
                      for n in unlisted_inventory_fields(())} & set(PROSE_FIELDS)
    assert expects_replay, (
        "no committed topology states an inventory in ANY prose field, so the "
        "replay below has nothing to prove and would pass having run zero "
        "iterations. Either the corpus lost every hand-copied count -- check "
        "they moved somewhere still guarded -- or `inventory_sentences` has "
        "gone blind, which arms 1 and 2 above are what catch.")
    assert replayed == expects_replay, (
        f"dropping a key reddens for {sorted(replayed)}, and the corpus states "
        f"an inventory in {sorted(expects_replay)}: those fields must be "
        f"replayed and were not. `unlisted_inventory_fields` is not honouring "
        f"its `fields` argument for the difference -- which is precisely the "
        f"defect that argument exists to rule out, since a scan that reads the "
        f"constant it is measuring cannot notice a key leaving it.")


# --------------------------------------------------------------------------- #
# 7. a row's own numbers are the fold's, not a second arithmetic              #
# --------------------------------------------------------------------------- #

@pytest.mark.parametrize("path", study_files(), ids=lambda p: p.stem)
def test_a_contributions_own_numbers_sum_to_the_fold_it_lands_in(path):
    """``Contribution.nominal``/``min``/``max`` are a *display* of ``fold``'s rule.

    They restate, per term, the worst-case convention ``fold`` applies to the
    whole list -- a positive weight contributes its ``max`` to the maximum, a
    negative one its ``min`` -- and a grid row is what a reader checks the total
    against. Nothing paired the two until this test: change ``fold``'s convention
    and every row would keep rendering the old one, silently disagreeing with the
    total printed beside it. Added in review of ``dag_topology_format``
    (2026-09-01). ``Contribution`` gets no arithmetic of its own to be right or
    wrong about, and that is the property pinned here.
    """
    study = load_study(path)
    topology = load_topology(TOPOLOGIES_DIR / f"topology_{study.topology}.json")
    result = summarize(topology, study)
    published = result.interval.as_dict()

    assert sum(c.nominal for c in result.chain) == pytest.approx(
        published["nominal"], abs=1e-12)
    assert sum(c.min for c in result.chain) == pytest.approx(
        published["worst_case_min"], abs=1e-12)
    assert sum(c.max for c in result.chain) == pytest.approx(
        published["worst_case_max"], abs=1e-12)

    # And the row a viewer projects carries the weight it was scaled by, so a
    # non-unity transform cannot be drawn as a bare +/- term (ARCHITECTURE.md,
    # "a term rendered without its coefficient is a wrong term list").
    for contribution, row in zip(result.chain, result.as_dict()["chain"]):
        assert row["weight"] == contribution.sign * contribution.transform.ratio
        assert row["ratio"] > 0 and row["sign"] in (1, -1)


# --------------------------------------------------------------------------- #
# 8. a study's own errors are one class                                       #
# --------------------------------------------------------------------------- #

def test_a_study_naming_an_id_its_topology_lacks_raises_a_study_error():
    """The likeliest authoring slip must not escape ``StudyError``.

    A typo'd edge id used to surface as a bare ``KeyError`` naming only the
    topology. Everything else a study can get wrong is a ``StudyError``, and that
    is the class this module tells its consumers to catch and render -- so the
    one error an author will actually hit was the one arriving as an unhandled
    exception. Fixed in review of ``dag_topology_format`` (2026-09-01).
    """
    topology = load_topology(L1_TOPOLOGY)
    study = load_study(L1_STUDY)

    typo = [e if e != "straight_bushing" else "straigt_bushing"
            for e in study.selection]
    cases = (
        (replace(study, selection=typo), "selection names edge"),
        (replace(study, closes="shank_ot"), "`closes` names edge"),
        (replace(study, transforms={"fastener_grip": "no_such_transform"}),
         "does not declare"),
    )
    for bad, phrase in cases:
        with pytest.raises(StudyError) as excinfo:
            traverse(topology, bad)
        message = str(excinfo.value)
        assert phrase in message
        # Named, so a build over many studies says which one is wrong.
        assert study.id in message


# --------------------------------------------------------------------------- #
# 9. requirement-cited checks: the -7/+72 end-stop studies                    #
# --------------------------------------------------------------------------- #

#: ``(path, check_id, expected total worst_case_half in degrees)``. The third
#: field is pinned literally -- not recomputed and compared against itself --
#: so a structural edit that quietly changes either study's chain (an added
#: edge, a swapped transform) reddens this test instead of silently reproducing
#: whatever the new number happens to be. Recomputed once, by hand, from
#: `summarize()` and never re-derived: -7 deg borrows the worst-case
#: sensitivity (larger ratios, wider band); +72 deg the full-sweep-average one.
END_STOP_STUDIES = (
    (TOPOLOGIES_DIR / "study_pitch_system_end_stop_minus7.json",
     "s461_607_margin_at_minus7", 1.091240625),
    (TOPOLOGIES_DIR / "study_pitch_system_end_stop_plus72.json",
     "s461_607_margin_at_plus72", 0.816796875),
)

#: The main checkout's copy of the requirements pull, gitignored (`data/` is
#: shared and absent in a worktree, per this repo's standing environment
#: rules) -- absent on another machine or in CI. Read when present, skipped
#: when not, the same shape `test_tolerance_stack.py`'s traced-ratio-publisher
#: check uses for the identical reason.
REQUIREMENTS_PULL = Path(
    r"C:\workspace\tolstack\data\inbox\requirements"
    r"\S461_equipmentrequirements_20260906.json")


def _stripped_c_description(item: dict) -> str:
    """``c_description`` with its ``text/html:`` prefix and tags stripped.

    The exact transform the handoff's item 1 requires of every citation of this
    artifact: ``c_description`` is HTML-ish, so a citation quotes the *text*,
    never the markup.
    """
    text = item["c_description"]
    if text.startswith("text/html:"):
        text = text[len("text/html:"):]
    return re.sub(r"<[^>]+>", "", text).strip()


@pytest.mark.parametrize("path, check_id, expected_half", END_STOP_STUDIES,
                          ids=lambda v: v if isinstance(v, str) else
                          (v.stem if isinstance(v, Path) else str(v)))
def test_an_end_stop_study_loads_its_check_and_folds_a_real_margin(
        path, check_id, expected_half):
    """``check_study`` computes -- the L1 grip-check pattern, over a real study.

    Not a synthetic fixture: this is the actual committed L2 topology and the
    actual committed study, so the numbers pinned here are the numbers a reader
    of the file would get. ``expected_half`` is pinned literally in
    ``END_STOP_STUDIES``, not recomputed and compared against itself.
    """
    topology = load_topology(L2_TOPOLOGY)
    study = load_study(path)
    assert study.checks and study.checks[0]["check_id"] == check_id

    total = summarize(topology, study).interval
    assert total.nominal == 0.0
    assert total.worst_case_half == pytest.approx(expected_half)

    result = check_study(topology, study, check_id)
    assert result.check_id == check_id
    assert result.units == "deg"
    assert result.complete is False
    assert result.verdict_scope == "budget", (
        "a check crossing untraced/assumed edges and a borrowed sensitivity "
        "condition must never render as a hardware verdict -- the standing "
        "CheckResult rule")
    assert result.excluded_terms, (
        "complete: false with no excluded_terms is refused by CheckResult "
        "itself; this asserts the spec actually named something")

    # The margin really is `limit - study_total`, not a second arithmetic path:
    # recompute it by hand from summarize()'s own interval and compare exactly.
    assert result.interval.nominal == pytest.approx(0.5 - total.nominal)
    assert result.interval.min == pytest.approx(0.5 - total.max)
    assert result.interval.max == pytest.approx(0.5 - total.min)


@pytest.mark.parametrize(
    "new_path, source_path",
    [
        (TOPOLOGIES_DIR / "study_pitch_system_end_stop_minus7.json",
         TOPOLOGIES_DIR / "study_pitch_system_blade_angle_worst.json"),
        (TOPOLOGIES_DIR / "study_pitch_system_end_stop_plus72.json",
         TOPOLOGIES_DIR / "study_pitch_system_blade_angle_average.json"),
    ],
    ids=("minus7-vs-worst", "plus72-vs-average"),
)
def test_an_end_stop_study_s_selection_and_transforms_equal_its_source_study(
        new_path, source_path):
    """This test backs each new study's own "byte-for-byte identical" claim
    (its `notes`) -- the verification `test_provenance.py` requires an asserted
    byte-identity to name. It checks the two fields the claim is actually
    about (`selection`, `transforms`) rather than the whole file, since the id,
    title, provenance and `checks` are exactly what the two documents are
    meant to differ on.
    """
    new_raw = json.loads(new_path.read_text(encoding="utf-8"))
    source_raw = json.loads(source_path.read_text(encoding="utf-8"))
    assert new_raw["selection"] == source_raw["selection"]
    assert new_raw["transforms"] == source_raw["transforms"]


def test_check_study_refuses_an_unknown_check_id():
    topology = load_topology(L2_TOPOLOGY)
    study = load_study(TOPOLOGIES_DIR / "study_pitch_system_end_stop_minus7.json")
    with pytest.raises(StudyError, match="has no check"):
        check_study(topology, study, "no_such_check")


@pytest.mark.parametrize("path, check_id, _expected_half", END_STOP_STUDIES,
                          ids=lambda v: v if isinstance(v, str) else
                          (v.stem if isinstance(v, Path) else str(v)))
def test_an_end_stop_checks_requirement_citations_are_shaped_correctly(
        path, check_id, _expected_half):
    """The shape every citation must have, checkable with no external file:
    kind, the pull artifact's filename, the requirement id, and `c_status` in
    the note -- deliverable 2's "id + verbatim text + c_status + the pull
    artifact's filename", minus the text itself (pinned separately below,
    against the live artifact, when it is present to pin against).
    """
    raw = json.loads(path.read_text(encoding="utf-8"))
    check = raw["checks"][0]
    assert check["check_id"] == check_id
    limit_ref = check["limit"]["source_ref"]
    context_ref = check["context_ref"]
    for ref, c_id in ((limit_ref, "S461-607"), (context_ref, "S461-241")):
        assert ref["kind"] == "requirement"
        assert ref["kind"] in SOURCE_REF_KINDS
        assert ref["cell"] == c_id
        assert ref["document"] == "S461_equipmentrequirements_20260906.json"
        assert "c_status: draft" in ref["note"]
    assert limit_ref["confidence"] == "traced"
    # excluded_terms must name the S461-805 TBD gap and the borrowed-sensitivity
    # mismatch this study's own provenance argues for -- not just say `complete:
    # false` and leave a reader to re-derive why.
    joined = " ".join(check["excluded_terms"])
    assert "S461-805" in joined and "TBD" in joined
    assert "end_stop_clearance" in joined, (
        "the end stop itself -- the row this repo is least willing to "
        "overclaim -- must be named, not just implied by `complete: false`")


def test_the_end_stop_checks_quote_the_pulled_requirements_artifact_verbatim():
    """Deliverable 2's value-level pairing, against the artifact itself: the
    quoted text, the status, the id set. Skipped, not failed, where the
    gitignored pull is absent (another worktree, another machine, CI) -- the
    same shape `test_tolerance_stack.py`'s traced-ratio-publisher check uses.
    """
    if not REQUIREMENTS_PULL.exists():
        pytest.skip(f"{REQUIREMENTS_PULL} is gitignored and not present here")
    items = json.loads(REQUIREMENTS_PULL.read_text(encoding="utf-8"))["items"]
    by_id = {i["c_id"]: i for i in items}
    assert {"S461-241", "S461-607", "S461-805"} <= set(by_id)

    for path, _check_id, _expected_half in END_STOP_STUDIES:
        raw = json.loads(path.read_text(encoding="utf-8"))
        check = raw["checks"][0]
        limit_ref = check["limit"]["source_ref"]
        context_ref = check["context_ref"]
        for ref, c_id in ((limit_ref, "S461-607"), (context_ref, "S461-241")):
            item = by_id[c_id]
            assert ref["callout"] == _stripped_c_description(item), (
                f"{path.name}: the quoted text for {c_id} has drifted from the "
                f"pulled artifact")
            assert item["c_status"] == "draft", (
                f"{c_id}'s c_status moved off `draft` in the live pull -- the "
                f"citation's `c_status: draft` note is now stale")

        # The TBD gap named in excluded_terms is the requirement's own words,
        # not this session's paraphrase of them.
        assert "TBD deg" in _stripped_c_description(by_id["S461-805"])
        joined = " ".join(check["excluded_terms"])
        assert "S461-805" in joined


# --------------------------------------------------------------------------- #
# 10. mechanical-stroke stack: the gas-spring stop and the appended S461-617   #
#    margin checks                                                            #
# --------------------------------------------------------------------------- #

#: ``(path, check_id, expected margin nominal/min/max in degrees or mm)``.
#: Pinned by hand from ``4.0 - {existing study total}`` (the two end-stop
#: studies) and ``3.289067 - 0.10`` (the new gas-spring-stroke study), the same
#: reason ``END_STOP_STUDIES`` pins its own numbers literally: a structural
#: edit that quietly changes a chain should redden this test, not silently
#: reproduce whatever number falls out.
MECHANICAL_STROKE_CHECKS = (
    (TOPOLOGIES_DIR / "study_pitch_system_end_stop_minus7.json",
     "s461_617_margin_at_minus7", "deg", 4.0, 2.908759375, 5.091240625),
    (TOPOLOGIES_DIR / "study_pitch_system_end_stop_plus72.json",
     "s461_617_margin_at_plus72", "deg", 4.0, 3.183203125, 4.816796875),
    (TOPOLOGIES_DIR / "study_pitch_system_gas_spring_mechanical_stroke.json",
     "s461_617_margin_gas_spring_stroke", "mm", 3.289067, 3.189067, 3.389067),
)


@pytest.mark.parametrize(
    "path, check_id, units, nominal, lo, hi", MECHANICAL_STROKE_CHECKS,
    ids=lambda v: v if isinstance(v, str) else (v.stem if isinstance(v, Path) else str(v)))
def test_a_mechanical_stroke_check_folds_a_real_margin(
        path, check_id, units, nominal, lo, hi):
    """The gas-spring-stroke study's own check, and the two checks handoff
    `mechanical_stroke_stack` appended to the pre-existing end-stop studies --
    additive, not an edit of either study's `selection`/`transforms` or its
    first (S461-607) `checks` entry, which `test_an_end_stop_study_loads_its_
    check_and_folds_a_real_margin` above still pins unchanged.
    """
    topology = load_topology(L2_TOPOLOGY)
    study = load_study(path)
    ids = [c["check_id"] for c in study.checks]
    assert check_id in ids, f"{path.name}: no check named {check_id!r} in {ids}"

    result = check_study(topology, study, check_id)
    assert result.check_id == check_id
    assert result.units == units
    assert result.complete is False
    assert result.verdict_scope == "budget"
    assert result.excluded_terms

    assert result.interval.nominal == pytest.approx(nominal)
    assert result.interval.min == pytest.approx(lo)
    assert result.interval.max == pytest.approx(hi)


def test_the_end_stop_studies_first_check_is_unchanged_by_the_appended_second():
    """`mechanical_stroke_stack` appended a `checks[1]`; `checks[0]` -- the
    S461-607 margin `endstop_location_stack` authored -- must still be exactly
    what `END_STOP_STUDIES` pins above, or "appended, not edited" is just a
    claim in prose.
    """
    for path, check_id, expected_half in END_STOP_STUDIES:
        raw = json.loads(path.read_text(encoding="utf-8"))
        assert len(raw["checks"]) == 2, (
            f"{path.name}: expected exactly 2 checks (the original S461-607 "
            f"margin plus the appended S461-617 one), found {len(raw['checks'])}")
        assert raw["checks"][0]["check_id"] == check_id
        topology = load_topology(L2_TOPOLOGY)
        study = load_study(path)
        result = check_study(topology, study, check_id)
        assert result.interval.min == pytest.approx(0.5 - expected_half)
        assert result.interval.max == pytest.approx(0.5 + expected_half)


def test_the_gas_spring_stroke_edge_reuses_an_existing_node_and_stays_connected():
    """The design decision this session made instead of a second brand-new
    node: the topology must stay a single connected component, because the
    viewer's projection builder (`scripts/build_topology_projection.py`) and
    `tests/test_topology_projection.py::test_the_number_of_closing_edges_is_
    the_graphs_cycle_count` both assert `components == 1` rather than deriving
    it. An isolated 2-node stroke subgraph was the first design tried in this
    session and it broke that projection test; this asserts the shape that
    replaced it, so a future edit re-isolating the edge fails here first.
    """
    topology = load_topology(L2_TOPOLOGY)
    edge = topology.edge("gas_spring_mechanical_stroke")
    assert edge.to_node == "gas_spring_mount_flange", (
        "the stroke edge's `to` end must reuse an existing node -- see its own "
        "`properties` note for why a second brand-new node was rejected")
    assert {edge.from_node, edge.to_node} <= {n.id for n in topology.nodes}

    parent = {}

    def find(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for e in topology.edges:
        parent[find(e.from_node)] = find(e.to_node)
    components = len({find(n.id) for n in topology.nodes})
    # The mechanism is one component; the four fastener stacks folded in on
    # 2026-10-27 are four more, each a bolt's own grip loop with no edge to the
    # mechanism (a gap there would be a value nobody sourced).
    assert components == 1 + 4, (
        "the product model is the mechanism plus the four fastener grip "
        "stacks -- see test_topology_projection.py's identical assertion")


def test_mechanical_stroke_checks_requirement_citations_quote_the_pulled_artifact_verbatim():
    """Value-level pairing for this session's new citations (S461-241,
    S461-516, S461-617), the same shape `test_the_end_stop_checks_quote_the_
    pulled_requirements_artifact_verbatim` uses for S461-241/S461-607/S461-805
    -- skipped, not failed, where the gitignored pull is absent.
    """
    if not REQUIREMENTS_PULL.exists():
        pytest.skip(f"{REQUIREMENTS_PULL} is gitignored and not present here")
    items = json.loads(REQUIREMENTS_PULL.read_text(encoding="utf-8"))["items"]
    by_id = {i["c_id"]: i for i in items}
    assert {"S461-241", "S461-516", "S461-617"} <= set(by_id)

    assert by_id["S461-241"]["c_status"] == "draft"
    assert by_id["S461-516"]["c_status"] == "validated"
    assert by_id["S461-617"]["c_status"] == "validated"

    for path, check_id, *_ in MECHANICAL_STROKE_CHECKS:
        raw = json.loads(path.read_text(encoding="utf-8"))
        check = next(c for c in raw["checks"] if c["check_id"] == check_id)
        context_ref = check["context_ref"]
        assert context_ref["cell"] == "S461-617"
        assert context_ref["callout"] == _stripped_c_description(by_id["S461-617"]), (
            f"{path.name}: the quoted text for S461-617 has drifted from the "
            f"pulled artifact")

    # The two Polarion-quoted fragments the derived `limit` callouts embed --
    # not the arithmetic, which is this session's own and not the artifact's
    # to verify, but the source figures the arithmetic starts from.
    assert "-7" in _stripped_c_description(by_id["S461-241"])
    assert "72" in _stripped_c_description(by_id["S461-241"])
    assert "61.67" in _stripped_c_description(by_id["S461-516"])
    assert "75" in _stripped_c_description(by_id["S461-516"])


def test_the_near_duplicate_requirement_pairs_are_byte_identical_not_variants():
    """The handoff's own instruction: read each near-duplicate pair's
    `c_description` rather than assume a per-variant split. Pinned against the
    live pull so a future re-baseline that actually DOES differentiate a pair
    reddens this test instead of leaving a stale claim in prose
    (`docs/DAG_TOPOLOGY.md`'s provenance note, this topology's
    `provenance.mechanical_stroke_extension_20260906`). Verified below by a
    direct string-equality assert in this file, `tests/test_topology.py` --
    not a claim resting on this docstring alone.
    """
    if not REQUIREMENTS_PULL.exists():
        pytest.skip(f"{REQUIREMENTS_PULL} is gitignored and not present here")
    items = json.loads(REQUIREMENTS_PULL.read_text(encoding="utf-8"))["items"]
    by_id = {i["c_id"]: i for i in items}
    pairs = (
        ("S461-610", "S461-636"), ("S461-516", "S461-637"),
        ("S461-616", "S461-638"), ("S461-617", "S461-639"),
    )
    for a, b in pairs:
        assert by_id[a]["c_title"] == by_id[b]["c_title"], (a, b)
        assert (_stripped_c_description(by_id[a])
                == _stripped_c_description(by_id[b])), (
            f"{a}/{b} used to be a byte-identical duplicate pair and no longer "
            f"is -- re-read both descriptions before trusting anything cited "
            f"off either id")
        assert by_id[a]["c_id"] != by_id[b]["c_id"]


# --------------------------------------------------------------------------- #
# 11. schema gaps closed 2026-09-08 (handoff topology_schema_v1):             #
#     joint, study configuration                                             #
# --------------------------------------------------------------------------- #

def test_the_l1_topologys_joint_block_mirrors_its_stacks():
    """Deliverable 2. The L1 topology re-expresses one physical joint, so its
    `joint` mirrors the stack's field for field -- the same claim `notes`
    already makes in prose for the axial order.
    """
    topology = load_topology(L1_TOPOLOGY)
    stack = load_stack(L1_STACK)
    assert topology.joint, "the L1 topology's `joint` is the worked example"
    for key in ("assembly_drawing", "assembly_revision", "sheet", "view",
                "zone", "description", "scope"):
        assert topology.joint.get(key) == stack.joint.get(key), key


def test_the_pitch_system_topology_carries_no_joint_block():
    """The negative case: a topology spanning a whole mechanism, not one
    physical joint, carries no `joint` rather than a misleading one."""
    topology = load_topology(L2_TOPOLOGY)
    assert topology.joint == {}


def test_a_studys_configuration_is_free_form_and_defaults_empty():
    """Deliverable 5, gap 3 (load cases). Descriptive only -- nothing here
    reads it, which this asserts by construction: `traverse`/`summarize` take
    no `configuration` argument at all.
    """
    topology = load_topology(L1_TOPOLOGY)
    study = load_study(L1_STUDY)
    assert study.configuration == {}, "the L1 study declares no load case"

    branch = load_study(
        TOPOLOGIES_DIR / "study_pitch_system_gas_spring_branch.json")
    assert branch.configuration.get("load_case", "").startswith("collective")

    pitch_system = load_topology(L2_TOPOLOGY)
    baseline = summarize(pitch_system, branch).interval
    reconfigured = summarize(
        pitch_system, replace(branch, configuration={"load_case": "anything"})
    ).interval
    assert reconfigured.as_dict() == baseline.as_dict(), (
        "configuration must not change what a study folds to")


def test_check_study_expresses_a_check_with_no_external_limit():
    """`check_study`'s no-`limit` branch, isolated from the L1 acid test above:
    a synthetic study whose own total must equal a hand-picked criterion with
    nothing folded against it.
    """
    topology = load_topology(L1_TOPOLOGY)
    study = load_study(L1_STUDY)
    spec = {
        "check_id": "no_limit_smoke_test",
        "label": "smoke test",
        "criterion": ">= 0",
    }
    direct = replace(study, checks=list(study.checks) + [spec])
    result = check_study(topology, direct, "no_limit_smoke_test")
    expected = summarize(topology, study)
    assert result.interval.as_dict() == expected.interval.as_dict()
    assert result.units == expected.units


# --- a topology part's drawing identity, paired against the citations --------


#: Topology ``parts[]`` entries that state a drawing REVISION, and the revision
#: each must state. Curated, so the guard below cannot quietly stop having a
#: subject: ``revision`` is optional on a part and most parts omit it, so a
#: derived-only check would go green the moment the last one was dropped.
TOPOLOGY_PART_REVISIONS = {
    ("topology_vpa_pitch_linkage.json", "gas_spring_mount_213668_002"):
        ("213668-002", "A.1"),
    ("topology_vpa_end_stop_v2.json", "gas_spring_mount_213668_002"):
        ("213668-002", "A.1"),
}


def test_a_topology_parts_drawing_and_revision_are_a_pair_something_cites():
    """A topology part's ``drawing``/``revision`` is what the viewer RENDERS,
    and nothing paired it against the citations it is carried over from.

    Written 2026-09-16 (``citation_identity_correctness``, review finding F2)
    after exactly that gap bit. Re-citing the pitch plate moved three elements
    from 215197 A.1 to 215735 A and correctly moved both topology parts'
    ``name`` and ``drawing`` -- and left ``revision: "A.1"`` behind on both,
    describing a revision of 215735 that does not exist. The same object's own
    ``note`` said "215735 A sheet 2" two clauses later, so the note and the
    field disagreed and the field, which is the one a reader sees, was wrong.
    Nothing failed. The handoff's restating inventory enumerated ``name``,
    ``drawing``, ``note`` and ``provenance.part_identity``; a carrier field it
    did not list is exactly the kind that survives a rename.

    The pairing is deliberately loose -- *some* citation in the repo names this
    ``(document, revision)`` pair -- rather than "the element this part was
    carried over from", because a topology part declares no element and
    inventing that link here would be the guess this repo exists not to make.
    Loose is still enough: it catches a part left on a revision of a document
    nobody cites, which is the whole failure above.
    """
    cited = set()
    for path in sorted(STACKS_DIR.glob("stack_*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        for element in raw.get("elements", []):
            ref = element.get("source_ref") or {}
            if ref.get("document") and ref.get("revision"):
                cited.add((str(ref["document"]), str(ref["revision"])))
    for path in sorted(TOPOLOGIES_DIR.glob("topology_*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        for edge in raw.get("edges", []):
            ref = ((edge.get("dimension") or {}).get("source_ref")) or {}
            if ref.get("document") and ref.get("revision"):
                cited.add((str(ref["document"]), str(ref["revision"])))
    assert cited, "no citation names a document AND a revision -- vacuous"

    found, wrong = {}, []
    for path in sorted(TOPOLOGIES_DIR.glob("topology_*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        for part in raw.get("parts", []):
            if not part.get("revision"):
                continue
            pair = (str(part.get("drawing") or ""), str(part["revision"]))
            found[(path.name, part["id"])] = pair
            if pair not in cited:
                wrong.append(f"  {path.name}:{part['id']} states {pair}, which "
                             f"no element or edge cites")
    assert not wrong, (
        "a topology part names a drawing revision nothing in this repo cites "
        "-- the field the viewer renders has drifted from the citations it was "
        "carried over from:\n" + "\n".join(wrong))

    # Non-vacuity, and the half that catches the opposite drift: a part losing
    # its revision, or a new one appearing unclassified, both want a human.
    assert found == TOPOLOGY_PART_REVISIONS


# --------------------------------------------------------------------------- #
# the interface vocabulary on gap edges, and the form rule (2026-10-26,        #
# the_dag_draws_bodies_as_containers_and_joints_as_symbols)                     #
# --------------------------------------------------------------------------- #

from tolerance_stack.kinematic import (  # noqa: E402
    LINKAGE_JOINT_INTERFACES, LINKAGE_JOINT_ROW_NAMES, LINKAGE_JOINT_TYPES)
from tolerance_stack.stack import SourceRef, Term  # noqa: E402
from tolerance_stack.topology import Form  # noqa: E402

LINKAGE_TOPOLOGY = TOPOLOGIES_DIR / "topology_vpa_pitch_linkage.json"

#: The sweep the kinematic study reads, in the main checkout's gitignored inbox.
LINKAGE_SWEEP = Path(r"C:\workspace\tolstack\data\inbox\linkage-sweeps"
                     r"\vpa-pitch-p2-20261105-204957.json")

#: Which of linkage's swept joints each interface stands at -- a gap edge, or
#: (since 2026-11-17) a node two parts share that states its word -- read off
#: the sweep's own ``links[]`` (a ``distance`` joint is the link between two
#: ball joints, so both ends stand at it), the plate's slide on the spindle and
#: the blade's hinge in the hub. A test-side table because the topology names
#: no sweep joint; the test below derives each joint's TYPE from the sweep's
#: own rows, so the only thing written here is which interface is at which
#: joint.
SWEPT_JOINT_EDGES = {
    "hub_blade1_root_bearing_bore": "blade_hinge",
    "pitch_arm_link_joint": "pitch_link",
    "pitch_plate_link_joint": "pitch_link",
    "tan_link_mount_joint": "tan_link",
    "tan_link_plate_joint": "tan_link",
    "pitch_plate_slide_bushings_to_piston_body": "plate_slide",
}


def _gap_topology(interface=None, kind="gap"):
    parts = [Part(id="a", name="a"), Part(id="b", name="b")]
    nodes = [Node(id="na", name="na", parts=("a",), kind="datum_feature"),
             Node(id="nb", name="nb", parts=("b",), kind="datum_feature"),
             Node(id="na2", name="na2", parts=("a",), kind="datum_feature")]
    edge = (Edge(id="e", name="e", from_node="na", to_node="nb", kind="gap",
                 interface=interface)
            if kind == "gap" else
            Edge(id="e", name="e", from_node="na", to_node="na2", part="a",
                 interface=interface))
    return Topology(id="t", title="t", units="mm", parts=parts, nodes=nodes,
                    edges=[edge])


def test_an_interface_is_a_gap_edges_word_and_only_a_gap_edges():
    assert _gap_topology().edges[0].interface is None      # optional in v0
    for word in INTERFACE_KINDS:
        assert _gap_topology(word).edges[0].interface == word
    with pytest.raises(TopologyError, match="interface must be one of"):
        _gap_topology("ball_joint")
    with pytest.raises(TopologyError, match="on a 'structural' edge"):
        _gap_topology("planar", kind="structural")


def test_every_gap_edge_of_the_product_model_states_its_contact_kind():
    topology = load_topology(LINKAGE_TOPOLOGY)
    gaps = [e for e in topology.edges if e.kind == "gap"]
    unstated = [e.id for e in gaps if e.interface is None]
    assert not unstated, f"gap edges with no interface: {unstated}"
    assert len(gaps) >= 13


def test_the_linkage_joint_types_map_onto_the_interface_words():
    assert tuple(LINKAGE_JOINT_INTERFACES) == LINKAGE_JOINT_TYPES
    assert set(LINKAGE_JOINT_INTERFACES.values()) - {None} <= set(INTERFACE_KINDS)
    assert LINKAGE_JOINT_INTERFACES["distance"] == "spherical"
    assert LINKAGE_JOINT_INTERFACES["revolute"] == "revolute"
    assert LINKAGE_JOINT_INTERFACES["screw"] == "thread"
    assert LINKAGE_JOINT_INTERFACES["fixed"] is None
    assert LINKAGE_JOINT_INTERFACES["axial_position"] is None


def _swept_joint_types(sweep) -> dict:
    """``{joint: linkage joint type}``, read off the sweep's own residual rows."""
    rows: dict = {}
    for label in sweep["mechanism"]["row_labels"]:
        joint, row = label.split(".", 1)
        rows.setdefault(joint, []).append(row)
    type_of = {}
    for joint, names in rows.items():
        matches = [t for t, sig in LINKAGE_JOINT_ROW_NAMES.items()
                   if tuple(names) == sig]
        assert len(matches) == 1, (joint, names)
        type_of[joint] = matches[0]
    return type_of


def _swept_joint_bodies(sweep) -> dict:
    """``{joint: (body, body)}`` -- the two bodies each swept joint joins, read
    off the sweep's own geometry features (``<joint>.point_a`` / ``point_b``
    name the body each end is on). A ``distance`` joint's link is named by
    ``links[]`` and lies between the two."""
    ends: dict = {}
    for feature in sweep["geometry"]["features"]:
        joint, _, rest = feature["label"].partition(".")
        side = rest.split("[")[0]
        if side in ("point_a", "point_b") and feature.get("body"):
            ends.setdefault(joint, {})[side] = feature["body"]
    return {j: (e["point_a"], e["point_b"]) for j, e in ends.items()
            if "point_a" in e and "point_b" in e}


def test_an_edge_at_a_swept_joint_says_what_the_joints_type_suggests():
    """The sweep's joint type, read off its own residual rows, suggests the
    word; an authored interface that disagrees fails here -- a gap edge's word
    or, since 2026-11-17, a shared node's. One set of words.

    And from the solver's side: each of its joints that is a contact (the
    cylindrical slide, the revolute hinge, and the two ball ends of each
    distance link) has a model interface of the mapped word between parts of
    the two bodies it joins, read off the sweep's own features. On 2026-11-16
    the merged page drew the blade's bearing as a flat seat while the solver
    turned the blade about it, and nothing compared the two: this check read
    gap edges only."""
    if not LINKAGE_SWEEP.exists():
        pytest.skip(f"{LINKAGE_SWEEP} is not on disk (gitignored inbox)")
    from tolerance_stack.model_view import model_view  # noqa: PLC0415

    sweep = json.loads(LINKAGE_SWEEP.read_text(encoding="utf-8"))
    type_of = _swept_joint_types(sweep)
    topology = load_topology(LINKAGE_TOPOLOGY)
    interfaces = model_view(topology)["interfaces"]
    kind_of = {i["id"]: i["kind"] for i in interfaces}
    wrong = []
    for interface_id, joint in SWEPT_JOINT_EDGES.items():
        suggested = LINKAGE_JOINT_INTERFACES[type_of[joint]]
        authored = kind_of.get(interface_id)
        if authored != suggested:
            wrong.append(f"{interface_id}: {authored!r}, joint {joint} "
                         f"({type_of[joint]}) suggests {suggested!r}")
    assert not wrong, "\n".join(wrong)

    links = {link["joint"]: link for link in sweep["links"]}
    body_of = {p: b.id for b in topology.bodies for p in b.parts}
    missing = []
    compared = 0
    for joint, (body_a, body_b) in sorted(_swept_joint_bodies(sweep).items()):
        word = LINKAGE_JOINT_INTERFACES[type_of[joint]]
        if word is None:
            continue
        if type_of[joint] == "distance":
            link_bodies = {body_of[p] for p in links[joint]["parts"]}
            assert len(link_bodies) == 1, (joint, link_bodies)
            (link_body,) = link_bodies
            pairs = [(link_body, body_a), (link_body, body_b)]
        else:
            pairs = [(body_a, body_b)]
        for pair in pairs:
            compared += 1
            hits = [i["id"] for i in interfaces if i["kind"] == word
                    and sorted(body_of[p] for p in i["parts"]) == sorted(pair)]
            if not hits:
                missing.append(f"{joint} ({type_of[joint]}): no {word!r} interface "
                               f"between {pair[0]} and {pair[1]}")
    assert not missing, "\n".join(missing)
    # Non-vacuity: the slide, the hinge, and the two ball ends of each link.
    assert compared == 6, compared


def test_a_shared_node_may_state_its_joint_kind_and_a_one_part_node_may_not():
    """2026-11-17: a node two parts share may say it is a bearing or a
    fastener pattern; one that states nothing is the seat it was. The words
    for free space between two parts are refused where the parts touch."""
    shared = dict(id="n", name="n", parts=("a", "b"))
    assert Node(**shared).interface is None
    for word in SHARED_NODE_INTERFACES:
        assert Node(**shared, interface=word).interface == word
    for word in set(INTERFACE_KINDS) - set(SHARED_NODE_INTERFACES):
        with pytest.raises(TopologyError, match="two parts share must be one of"):
            Node(**shared, interface=word)
    assert set(INTERFACE_KINDS) - set(SHARED_NODE_INTERFACES) == {"planar", "clearance"}
    with pytest.raises(TopologyError, match="two parts share must be one of"):
        Node(**shared, interface="ball_joint")
    with pytest.raises(TopologyError, match="on a node of one part"):
        Node(id="n", name="n", parts=("a",), kind="datum_feature", interface="revolute")


def test_the_model_view_reads_a_shared_nodes_word_and_a_seat_for_none():
    from tolerance_stack.model_view import CONTACT_KIND, model_view  # noqa: PLC0415

    for path in (LINKAGE_TOPOLOGY, TOPOLOGIES_DIR / "topology_vpa_end_stop_v2.json"):
        topology = load_topology(path)
        kinds = {i["id"]: i["kind"] for i in model_view(topology)["interfaces"]
                 if i["source"] == "node"}
        stated = {n.id: n.interface for n in topology.nodes if len(n.parts) == 2}
        assert kinds == {k: (v or CONTACT_KIND) for k, v in stated.items()}, path.name
        if path == LINKAGE_TOPOLOGY:
            assert kinds["hub_blade1_root_bearing_bore"] == "revolute", path.name
        else:
            # v2 draws the blade's hinge as the line through its two bearings
            # (2026-12-11): two fits, no joint node.
            assert "hub_blade1_root_bearing_bore" not in kinds, path.name
        clocking = ("pitch_arm_blade_root_clocking" if path == LINKAGE_TOPOLOGY
                    else "tan_link_mount_fastener_clocking")
        assert kinds[clocking] == "fastener_pattern", path.name
        assert CONTACT_KIND in kinds.values(), f"{path.name}: some node must still be a seat"


def _form_edge(form, nominal=0.0, lo=-0.025, hi=0.025, kind="structural"):
    dimension = Dimension(
        id="e", name="e", nominal=nominal, min=lo, max=hi,
        source_ref=SourceRef(kind="assumed"), form=form)
    if kind == "gap":
        return Edge(id="e", name="e", from_node="na", to_node="nb", kind="gap",
                    dimension=dimension)
    return Edge(id="e", name="e", from_node="na", to_node="na2", part="a",
                dimension=dimension)


def test_a_form_callout_on_an_attached_surface_is_a_structural_edge_of_nominal_zero():
    """Case one of the form rule: nothing else bands the surface, so the
    callout IS the element -- nominal 0, plus or minus half its zone."""
    edge = _form_edge(Form(kind="element", zone=0.05))
    assert edge.dimension.form.kind == "element"
    with pytest.raises(TopologyError, match="a form element is a structural edge"):
        _form_edge(Form(kind="element", zone=0.05), kind="gap")
    with pytest.raises(TopologyError, match="nominal 0 and plus or minus half"):
        _form_edge(Form(kind="element", zone=0.05), lo=-0.05, hi=0.05)
    with pytest.raises(TopologyError, match="nominal 0 and plus or minus half"):
        _form_edge(Form(kind="element", zone=0.05), nominal=1.0, lo=0.975, hi=1.025)
    with pytest.raises(TopologyError, match="names no node"):
        _form_edge(Form(kind="element", zone=0.05, node="na"))


def test_a_form_callout_on_a_size_band_only_tightens_it_and_the_fold_is_unchanged():
    """Case two: a modifier on a feature that already has a size band. A zone
    inside the band loads, a wider one is refused, and v0's fold reads the size
    band alone -- the total is the same with and without the callout."""
    tight = _form_edge(Form(kind="modifier", zone=0.02, node="na"),
                       nominal=6.0, lo=5.95, hi=6.05)
    plain = Dimension(id="e", name="e", nominal=6.0, min=5.95, max=6.05,
                      source_ref=SourceRef(kind="assumed"))
    assert fold([Term(tight.dimension, 1)]) == fold([Term(plain, 1)])
    _form_edge(Form(kind="modifier", zone=0.1, node="na2"),
               nominal=6.0, lo=5.95, hi=6.05)          # equal to the band: allowed
    with pytest.raises(TopologyError, match="can only tighten the size band"):
        _form_edge(Form(kind="modifier", zone=0.2, node="na"),
                   nominal=6.0, lo=5.95, hi=6.05)
    with pytest.raises(TopologyError, match="one of the edge's two ends"):
        _form_edge(Form(kind="modifier", zone=0.02, node="nb"),
                   nominal=6.0, lo=5.95, hi=6.05)
    with pytest.raises(TopologyError, match="one of the edge's two ends"):
        _form_edge(Form(kind="modifier", zone=0.02), nominal=6.0, lo=5.95, hi=6.05)
    with pytest.raises(TopologyError, match="kind must be one of"):
        Form(kind="flatness", zone=0.02)
    with pytest.raises(TopologyError, match="zone must be a finite number"):
        Form(kind="modifier", zone=0.0)


def test_a_form_callout_loads_from_json_and_rides_through_about_nominal():
    raw = json.loads(LINKAGE_TOPOLOGY.read_text(encoding="utf-8"))
    edge = next(e for e in raw["edges"]
                if e.get("kind", "structural") == "structural"
                and e.get("dimension") and e["dimension"]["max"] > e["dimension"]["min"])
    dim = edge["dimension"]
    zone = (dim["max"] - dim["min"]) / 2
    dim["form"] = {"kind": "modifier", "zone": zone, "node": edge["from"],
                   "source_ref": {"kind": "assumed"}}
    loaded = _write_and_load(raw).edge(edge["id"])
    assert loaded.dimension.form == Form(kind="modifier", zone=zone,
                                         node=edge["from"],
                                         source_ref=SourceRef(kind="assumed"))
    assert loaded.dimension.about_nominal().form == loaded.dimension.form


def test_which_body_an_element_is_in_on_the_product_model():
    topology = load_topology(LINKAGE_TOPOLOGY)
    # A ball joint between two bodies is a joint, in no body.
    assert topology.edge_body(topology.edge("pitch_arm_link_joint")) is None
    # A bearing's centre and the link it is pressed into: inside the link.
    assert topology.edge_body(
        topology.edge("pitch_link_lower_centre_is_this_bearing")) == "pitch_link"
    assert set(topology.node_bodies("blade_root_hub_seat")) == {"blade", "base"}
    assert topology.joint_nodes("pitch_link")[:2] == [
        "pitch_link_lower_sphere_centre", "pitch_link_upper_sphere_centre"]
    # ... and since the grip stacks joined, the faces where the link's bearing
    # meets the plate's clamped hardware are joints of the link too.
    assert {"bushing_eye_face", "eye_flange_face"} <= set(
        topology.joint_nodes("pitch_link"))
    # Every body meets another somewhere: the model is one component.
    assert all(topology.joint_nodes(b.id) for b in topology.bodies)


# --------------------------------------------------------------------------- #
# the pitch plate's slide is the mount's bushings on the piston body, and an   #
# end may declare which face it is (2026-11-03,                                #
# the_slide_joint_is_the_mounts_bushings_against_the_piston_body)              #
# --------------------------------------------------------------------------- #

from tolerance_stack import feature_geometry as fg  # noqa: E402
from tolerance_stack.topology import NODE_FACE_FIELDS  # noqa: E402


def test_the_pitch_plate_slide_is_the_mounts_bushings_on_the_piston_body():
    """Jeff, 2026-11-03: the slide's two surfaces are the gas-spring mount's
    bushings (GR04WB328AT11) and the piston body's OD -- not the hub spindle."""
    topology = load_topology(LINKAGE_TOPOLOGY)
    edge = topology.edge("pitch_plate_slide_bushings_to_piston_body")
    assert (edge.kind, edge.interface) == ("gap", "cylindrical_slide")
    assert (edge.from_node, edge.to_node) == ("gas_spring_mount_bushing_bore",
                                              "gas_spring_piston_body_od")
    bushing = topology.node(edge.from_node)
    assert bushing.parts == ("gas_spring_mount_213668_002",)
    assert bushing.hardware_ref == "GR04WB328AT11"
    assert bushing.face == {"part": "gas_spring_mount_213668_002", "surface": "cylindrical"}
    piston = topology.node(edge.to_node)
    assert piston.parts == ("gas_spring_piston_214700_002",)
    assert piston.face == {"part": "gas_spring_piston_214700_002", "surface": "cylindrical"}
    # The two ends sit on ground and on the plate's rigid body.
    assert topology.body_of("gas_spring_mount_213668_002").id == "base"
    assert topology.body_of("gas_spring_piston_214700_002").id == "pitch_plate"
    # The joint Jeff said does not exist is gone, and no study selects it (the
    # topology's own notes keep its id as history).
    assert "gas_spring_bushing_coaxiality" not in {e.id for e in topology.edges}
    stale = [p.name for p in TOPOLOGIES_DIR.glob("*study_*.json")
             if "gas_spring_bushing_coaxiality" in p.read_text(encoding="utf-8")]
    assert stale == []


def test_the_hub_node_says_one_thing_and_keeps_its_edges():
    topology = load_topology(LINKAGE_TOPOLOGY)
    hub = topology.node("hub_spindle_bore_axis")
    assert hub.name == "hub spindle bore axis"
    assert hub.parts == ("hub",)
    coaxial = topology.edge("hub_to_pitch_plate_spindle_coaxiality")
    assert (coaxial.from_node, coaxial.to_node) == ("hub_spindle_bore_axis",
                                                    "pitch_plate_spindle_bore_axis")
    assert {e.id for e in topology.incident("hub_spindle_bore_axis")} == {
        "hub_blade_axis_offset", "hub_to_pitch_plate_spindle_coaxiality",
        "hub_spindle_to_gas_spring_mount_face", "hub_spindle_to_tan_link_mount_face"}


def test_the_pitch_plate_end_declares_its_face_is_the_plates_boss():
    """Jeff, 2026-11-03: the plate's tabs make a broken 41.04 boss that pilots
    into the piston's 41.072 ID -- the face is on the plate, and cylindrical,
    though the node's name no longer carries a word that says so."""
    topology = load_topology(LINKAGE_TOPOLOGY)
    plate = topology.node("pitch_plate_spindle_bore_axis")
    assert plate.face == {"part": "pitch_plate_215177_001", "surface": "cylindrical"}
    assert fg.required_surface_class(plate.name) is None
    pilot = topology.node("pitch_plate_pilot_in_piston_id")
    # The pilot node is the piston's ID datum alone (2026-11-04): declared as the
    # plate's and the piston's, no edge incident on it carried the plate, which
    # the viewer's [real] declared-parts check refuses. The plate's side of the
    # pilot is `pitch_plate_spindle_bore_axis` above.
    assert pilot.parts == ("gas_spring_piston_214700_002",)
    assert pilot.face["part"] == "gas_spring_piston_214700_002"
    link = topology.edge("piston_body_id_datum_to_od")
    assert (link.kind, link.part) == ("structural", "gas_spring_piston_214700_002")
    assert (link.from_node, link.to_node) == ("pitch_plate_pilot_in_piston_id",
                                              "gas_spring_piston_body_od")


def test_a_declared_face_answers_before_the_name_and_names_one_of_the_nodes_parts():
    assert NODE_FACE_FIELDS == ("part", "surface")
    node = Node(id="n", name="something with no shape word", parts=("a", "b"),
                face={"part": "b", "surface": "planar"})
    assert (node.face_part, node.face_surface) == ("b", "planar")
    undeclared = Node(id="m", name="a bore", parts=("a", "b"))
    assert (undeclared.face_part, undeclared.face_surface) == ("a", None)
    assert fg.end_surface_class("a bore", "a bore", "planar")["surface"] == "planar"
    assert fg.end_surface_class("a bore", "a bore", "planar")["where"] == "declared"
    assert fg.end_surface_class("a bore", "a bore")["surface"] == "cylindrical"
    with pytest.raises(TopologyError, match="not one of the interface's parts"):
        Node(id="n", name="n", parts=("a",), kind="datum_feature",
             face={"part": "c", "surface": "planar"})
    with pytest.raises(TopologyError, match="face surface must be one of"):
        Node(id="n", name="n", parts=("a",), kind="datum_feature",
             face={"part": "a", "surface": "other"})
    with pytest.raises(TopologyError, match="face must carry exactly"):
        Node(id="n", name="n", parts=("a",), kind="datum_feature", face={"part": "a"})


def test_every_node_hardware_ref_resolves_to_a_hardware_entry():
    """The SOP's Step 4 convention, held for topology nodes as for stack elements."""
    entries = json.loads((STACKS_DIR / "hardware_entries.json").read_text(encoding="utf-8"))
    ids = {e["id"] for e in entries["entries"]}
    refs = {(path.name, node.id, node.hardware_ref)
            for path in sorted(TOPOLOGIES_DIR.glob("topology_*.json"))
            for node in load_topology(path).nodes if node.hardware_ref}
    assert refs, "no node carries a hardware_ref -- the guard would be vacuous"
    assert [r for r in refs if r[2] not in ids] == []


def test_the_contact_builder_and_the_proposer_read_a_declared_face():
    """Both ask the node, not its first-named part or its words."""
    import sys
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import build_contact_suggestions as bcs

    class Store:
        provenance: dict = {}

        def resolve(self, part):
            return {"sha256": "s-" + part, "part_id": part}

        def place(self, topology, part):
            return None, True

    topology = load_topology(LINKAGE_TOPOLOGY)
    edge = topology.edge("hub_to_pitch_plate_spindle_coaxiality")
    end = bcs._end(topology, edge, "pitch_plate_spindle_bore_axis", Store())
    assert (end["part"], end["asks"]) == ("pitch_plate_215177_001", "cylindrical")
    source = (REPO_ROOT / "scripts" / "propose_bindings.py").read_text(encoding="utf-8")
    assert "node.face_surface" in source and "node.face_part" in source


# --- a part may contain parts (a_part_may_contain_parts, 2026-11-14) -----------
#
# A part may name a `parent` part: the parent is declared, in the same body,
# and no part is its own ancestor. An assembly's share of a study is the one
# fold over its subtree's terms (`assembly_rollups`), which is what the grid's
# collapsed row prints.

LINKAGE = REPO_ROOT / "docs" / "topologies" / "topology_vpa_pitch_linkage.json"


def _with_parents(path: Path, parents: dict) -> dict:
    raw = json.loads(path.read_text(encoding="utf-8"))
    for part in raw["parts"]:
        if part["id"] in parents:
            part["parent"] = parents[part["id"]]
    return raw


def test_a_parent_the_document_does_not_declare_is_refused():
    raw = _with_parents(MODEL_V2, {"spherical_bearing_pitch_link": "no_such_link"})
    with pytest.raises(TopologyError, match="names parent 'no_such_link', which the document does not declare"):
        _write_and_load(raw)


def test_an_assembly_listed_in_a_body_its_parts_are_not_in_is_refused():
    # The machined pitch link inside the pitch arm: the arm is in the blade
    # and owns nodes, so it cannot become an assembly of parts in two bodies.
    raw = _with_parents(MODEL_V2, {"pitch_link_213861_002": "pitch_arm"})
    with pytest.raises(TopologyError, match="assembly 'pitch_arm' is in body 'blade', but the parts "
                                            r"under it move with \['pitch_link'\]"):
        _write_and_load(raw)


# --- an assembly's parts may sit in two bodies (2026-11-19) ---------------------
#
# The tree says what is built into what, a body what moves as one, and neither
# nests in the other (an_assembly_is_an_outline_and_its_parts_may_sit_in_two_
# bodies). The fixture is a link assembly whose two spherical bearings each
# have an outer race in the link's body and an inner race in the body of the
# part it is bolted to.

TWO_BODIES = REPO_ROOT / "tests" / "fixtures" / "topology_assembly_in_two_bodies.json"


def _two_bodies() -> dict:
    return json.loads(TWO_BODIES.read_text(encoding="utf-8"))


def test_an_assembly_whose_parts_sit_in_two_bodies_is_in_none():
    topology = load_topology(TWO_BODIES, identity_path=None)
    for assembly in ("link_asm", "bearing_a", "bearing_b"):
        assert topology.body_of(assembly) is None, assembly
    assert topology.body_of("outer_a").id == "link"
    assert topology.body_of("inner_a").id == "base"
    assert topology.body_of("inner_b").id == "arm"
    # The tree reads as before.
    assert topology.children_of("link_asm") == ["link_body", "bearing_a", "bearing_b"]
    assert topology.children_of("bearing_a") == ["outer_a", "inner_a"]
    assert topology.subtree("link_asm") == [
        "link_asm", "link_body", "bearing_a", "outer_a", "inner_a", "bearing_b", "outer_b", "inner_b"]
    # A body's tree order: a part whose assembly is in no body is top-level in it.
    assert topology.tree_order(topology.body("link").parts) == ["link_body", "outer_a", "outer_b"]
    assert topology.tree_order(topology.body("base").parts) == ["base_asm", "base", "spacer", "inner_a"]
    assert topology.body_of("base_asm").id == "base"
    assert topology.within("inner_b", "link_asm") and not topology.within("arm", "link_asm")


def test_an_assembly_whose_parts_are_all_in_one_body_is_in_that_body():
    raw = _two_bodies()
    # Every part of bearing A in the link's body: the bearing is listed there, or refused.
    raw["bodies"][0]["parts"] = ["base_asm", "base", "spacer"]
    raw["bodies"][1]["parts"] += ["inner_a"]
    with pytest.raises(TopologyError, match="assembly 'bearing_a' is in no body, but every part under it "
                                            "moves with body 'link'"):
        _write_and_load(raw)
    raw["bodies"][1]["parts"] += ["bearing_a"]
    assert _write_and_load(raw).body_of("bearing_a").id == "link"


def test_a_part_with_children_carries_no_node():
    """2026-11-20 (the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack):
    an assembly is a container, and its features are its parts'. The merged
    page of 2026-11-19 drew 215177-001's own box beside its plate, and it read
    to Jeff as a second pitch plate. Refused by name, for an assembly in no
    body, one in a body, and in a model that declares no bodies; an assembly's
    own dimension between its parts' features stays allowed."""
    for assembly in ("link_asm", "base_asm"):
        raw = _two_bodies()
        raw["nodes"].append({"id": "name_plate", "name": "name plate", "kind": "datum_feature",
                             "parts": [assembly]})
        with pytest.raises(TopologyError, match=f"node 'name_plate' is on part '{assembly}', which has "
                                                f"parts of its own"):
            _write_and_load(raw)
        raw["bodies"] = []
        with pytest.raises(TopologyError, match="An assembly carries no feature"):
            _write_and_load(raw)
    # A node two parts share, one of them an assembly, is refused the same way.
    raw = _two_bodies()
    seat = next(n for n in raw["nodes"] if len(n["parts"]) == 2)
    seat["parts"] = [seat["parts"][0], "link_asm"]
    with pytest.raises(TopologyError, match="which has parts of its own"):
        _write_and_load(raw)
    # v2 complies: no part with children carries a node.
    v2 = load_topology(MODEL_V2)
    assemblies = {p.id for p in v2.parts if v2.children_of(p.id)}
    assert "pitch_plate_215177_001" in assemblies
    assert [n.id for n in v2.nodes if assemblies & set(n.parts)] == []
    assert [e.id for e in v2.edges_on_part("pitch_plate_215177_001")] == []


def test_an_assemblys_dimension_between_its_parts_features_in_one_body():
    topology = load_topology(TWO_BODIES, identity_path=None)
    edge = topology.edge("link_centres")
    assert topology.dimension_ends(edge) == ("outer_a", "outer_b")
    assert topology.edge_body(edge) == "link"
    assert [e.id for e in topology.edges_on_part("link_asm")] == ["link_centres"]
    # Its ends in two bodies: ball A's parts and the arm's seat share none.
    raw = _two_bodies()
    raw["edges"][1]["to"] = "arm_seat_b"
    with pytest.raises(TopologyError, match="edge 'link_centres' is a dimension of assembly 'link_asm' "
                                            ".* move with no one body together"):
        _write_and_load(raw)
    # A part with no parts of its own still spans only its own interfaces.
    raw = _two_bodies()
    raw["edges"][1]["part"] = "link_body"
    with pytest.raises(TopologyError, match="not on both of its interfaces"):
        _write_and_load(raw)


def test_a_finer_model_states_a_shared_feature_on_the_member_that_carries_it():
    """``check_shared_ids``: the coarse model puts the ball on the bearing
    assemblies; the finer one on the races inside them. A node moved onto a
    part that is not inside the coarse one's is refused."""
    seat = {"id": "race_a_seat_to_ball", "name": "race A seat to ball", "kind": "structural",
            "part": "outer_a", "from": "race_seat_a", "to": "ball_a"}
    fine_raw = _two_bodies()
    fine_raw["edges"].append(seat)
    fine = _write_and_load(fine_raw)

    def coarse(ball_parts, seat_part=None):
        raw = _two_bodies()
        raw["id"], raw["bodies"] = "coarse", []
        # The coarse model declares no tree, as v1 declares none: an assembly
        # carries no feature (since 2026-11-20), and the latitude reads the
        # finer model's tree alone. So it has no assembly dimension either.
        for part in raw["parts"]:
            part.pop("parent", None)
        raw["edges"] = [e for e in raw["edges"] if e["id"] != "link_centres"]
        for node in raw["nodes"]:
            if node["id"] == "ball_a":
                node["parts"] = ball_parts
            if node["id"] == "race_seat_a" and seat_part:
                node["parts"] = ["link_body", seat_part]
        if seat_part:
            raw["edges"].append(dict(seat, part=seat_part))
        return _write_and_load(raw)

    # The ball on the race and the bearing round the other race; the seat
    # dimension on the bearing round the race that carries it.
    assert check_shared_ids(fine, coarse(["outer_a", "bearing_a"], "bearing_a")) == (
        len(fine.nodes) + len(fine.edges) - 1)
    # The same node on a part the fine one's race is not inside.
    with pytest.raises(TopologyError, match="node 'ball_a' is 'mating_surface' on"):
        check_shared_ids(fine, coarse(["outer_a", "base"]))
    # The latitude runs one way: the edge on the link assembly here and on
    # the race in the other model is not the other's edge.
    fine_raw["edges"][-1]["part"] = "link_asm"
    with pytest.raises(TopologyError, match="edge 'race_a_seat_to_ball' is not the edge"):
        check_shared_ids(_write_and_load(fine_raw), coarse(["outer_a", "bearing_a"], "outer_a"))


def test_a_part_that_is_its_own_ancestor_is_refused():
    raw = _with_parents(MODEL_V2, {"pitch_link": "spherical_bearing_pitch_link"})
    with pytest.raises(TopologyError, match="its own ancestor"):
        _write_and_load(raw)
    with pytest.raises(TopologyError, match="another part's id"):
        Part(id="pitch_link", name="pitch link", parent="pitch_link")


def test_a_parent_is_checked_without_bodies_too():
    raw = _with_parents(MODEL_V2, {"spherical_bearing_tan_link": "spherical_bearing_tan_link_ms14103_3",
                                      "spherical_bearing_tan_link_ms14103_3": "spherical_bearing_tan_link"})
    raw["bodies"] = []
    with pytest.raises(TopologyError, match="its own ancestor"):
        _write_and_load(raw)


def test_children_and_the_tree_order_of_model_v2():
    topology = load_topology(MODEL_V2)
    # 2026-11-19: each link is its machined part and two bearings, each
    # bearing an outer and an inner race (Jeff: "the spherical bearing itself
    # is two bodies joined by the spherical joint").
    assert topology.children_of("pitch_link") == [
        "pitch_link_213861_002", "spherical_bearing_pitch_link", "spherical_bearing_pitch_link_upper"]
    assert topology.subtree("tan_link_212956_005") == [
        "tan_link_212956_005", "tan_link_213863_004",
        "spherical_bearing_tan_link", "tan_link_lower_outer_race", "tan_link_lower_inner_race",
        "spherical_bearing_tan_link_ms14103_3", "tan_link_upper_outer_race", "tan_link_upper_inner_race"]
    for bearing in ("spherical_bearing_pitch_link", "spherical_bearing_pitch_link_upper",
                    "spherical_bearing_tan_link", "spherical_bearing_tan_link_ms14103_3"):
        outer, inner = topology.children_of(bearing)
        assert outer.endswith("_outer_race") and inner.endswith("_inner_race"), bearing
        assert topology.body_of(bearing) is None
        assert topology.body_of(outer).kind == "link", bearing
        assert topology.body_of(inner).kind == "body", bearing
    # The link body's parts, walked as a tree, keep the body's listed order:
    # their assemblies are in no body, so each is top-level here. The inner
    # races are listed in their mating parts' bodies.
    assert topology.tree_order(topology.body("tan_link").parts) == [
        "tan_link_lower_outer_race", "tan_link_213863_004", "tan_link_upper_outer_race"]
    # 2026-11-18: the plate assembly holds its machined plate and the flanged
    # bushings; the straight bushings are top-level (Jeff: "the straight
    # bushings aren't assembled until the top level").
    assert topology.children_of("pitch_plate_215177_001") == [
        "pitch_plate_215735_001", "flanged_bushing_nas77a3_015a",
        "flanged_bushing_nas77a3_015a_tan_link"]
    for straight in ("bushing_214820_002", "straight_bushing_214820_002"):
        assert topology.part(straight).parent is None, straight
        assert straight in topology.body("pitch_plate").parts, straight


def _with_lug_assembly(parents: dict) -> dict:
    """v1, in a copy (v1 is untouched), with the pitch link lug's bushings in an
    assembly of their own. Since 2026-11-20 an assembly carries no feature, so
    the plate -- which carries v1's features -- cannot be the one."""
    raw = _with_parents(LINKAGE, parents)
    raw["parts"].append({"id": "lug_asm", "name": "pitch link lug bushings"})
    for body in raw["bodies"]:
        if "bushing_214820_002" in body["parts"]:
            body["parts"].append("lug_asm")
    return raw


def test_an_assemblys_roll_up_is_the_fold_of_its_subtrees_terms():
    # v1's cotter-hole clearance with the lug's two bushings nested in one
    # assembly. Pinned by id: the assembly's share is the two bushings' own
    # contributions, and the rest of the chain plus that share is the study's
    # total. (Until 2026-11-20 the plate held them and its flange, -4.06
    # +/-0.10, was in the share too.)
    raw = _with_lug_assembly({"bushing_214820_002": "lug_asm",
                              "flanged_bushing_nas77a3_015a": "lug_asm"})
    topology = _write_and_load(raw)
    study = load_study(REPO_ROOT / "docs" / "topologies" / "study_pitch_link_cotter_hole_clearance.json")
    result = summarize(topology, study)
    rollups = assembly_rollups(topology, result)
    assert list(rollups) == ["lug_asm"]
    edges, interval = rollups["lug_asm"]
    assert edges == ("flange_bushing_flange_pitch_link", "bushing_214820")
    mine = [c for c in result.chain if c.edge.id in edges]
    assert interval.nominal == pytest.approx(sum(c.nominal for c in mine))
    assert interval.min == pytest.approx(sum(c.min for c in mine))
    assert interval.max == pytest.approx(sum(c.max for c in mine))
    assert (round(interval.nominal, 4), round(interval.min, 4), round(interval.max, 4)) == (
        -6.3348, -6.3348, -6.0778)
    rest = fold(c.term for c in result.chain if c.edge.id not in edges)
    assert rest.nominal + interval.nominal == pytest.approx(result.interval.nominal)
    assert rest.min + interval.min == pytest.approx(result.interval.min)
    assert rest.max + interval.max == pytest.approx(result.interval.max)


def test_an_assembly_the_chain_does_not_reach_has_no_roll_up():
    raw = _with_lug_assembly({"bushing_214820_002": "lug_asm"})
    topology = _write_and_load(raw)
    study = load_study(REPO_ROOT / "docs" / "topologies" / "study_rotor_fastener_grip_u2h.json")
    assert assembly_rollups(topology, summarize(topology, study)) == {}


#: Each lug's stack at the pitch plate (2026-11-20, handoff
#: the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack; Jeff's
#: note 20261119T142516_ci28ci): eight joints, ``(id, kind, the two parts)``,
#: a seat being a node the two parts share.
V2_LUG_JOINTS = {
    "pitch_link": [
        ("pitch_link_flanged_bushing_press_fit", "press_fit",
         {"flanged_bushing_nas77a3_015a", "pitch_plate_215735_001"}),
        ("pitch_link_flanged_bushing_plate_seat", "seat",
         {"flanged_bushing_nas77a3_015a", "pitch_plate_215735_001"}),
        ("pitch_link_bolt_in_flanged_bushing", "pin_in_bore",
         {"bolt_nas6403u11d", "flanged_bushing_nas77a3_015a"}),
        ("pitch_link_upper_inner_race_flange_seat", "seat",
         {"pitch_link_upper_inner_race", "flanged_bushing_nas77a3_015a"}),
        ("pitch_link_upper_inner_race_on_bolt", "pin_in_bore",
         {"bolt_nas6403u11d", "pitch_link_upper_inner_race"}),
        ("pitch_link_upper_inner_race_clamp_seat", "seat",
         {"pitch_link_upper_inner_race", "bushing_214820_002"}),
        ("pitch_link_bolt_in_straight_bushing", "pin_in_bore",
         {"bolt_nas6403u11d", "bushing_214820_002"}),
        ("pitch_link_straight_bushing_transition_fit", "transition_fit",
         {"bushing_214820_002", "pitch_plate_215735_001"}),
    ],
    "tan_link": [
        ("tan_link_flanged_bushing_press_fit", "press_fit",
         {"flanged_bushing_nas77a3_015a_tan_link", "pitch_plate_215735_001"}),
        ("tan_link_flanged_bushing_plate_seat", "seat",
         {"flanged_bushing_nas77a3_015a_tan_link", "pitch_plate_215735_001"}),
        ("tan_link_bolt_in_flanged_bushing", "pin_in_bore",
         {"bolt_nas6403u14d", "flanged_bushing_nas77a3_015a_tan_link"}),
        ("tan_link_upper_inner_race_flange_seat", "seat",
         {"tan_link_upper_inner_race", "flanged_bushing_nas77a3_015a_tan_link"}),
        ("tan_link_upper_inner_race_on_bolt", "pin_in_bore",
         {"bolt_nas6403u14d", "tan_link_upper_inner_race"}),
        ("tan_link_upper_inner_race_clamp_seat", "seat",
         {"tan_link_upper_inner_race", "straight_bushing_214820_002"}),
        ("tan_link_bolt_in_straight_bushing", "pin_in_bore",
         {"bolt_nas6403u14d", "straight_bushing_214820_002"}),
        ("tan_link_straight_bushing_transition_fit", "transition_fit",
         {"straight_bushing_214820_002", "pitch_plate_215735_001"}),
    ],
}


def test_model_v2_each_lug_is_the_bolt_stack_jeff_described():
    v2 = load_topology(MODEL_V2)
    edges, nodes = {e.id: e for e in v2.edges}, {n.id: n for n in v2.nodes}
    for lug, joints in V2_LUG_JOINTS.items():
        for joint_id, kind, parts in joints:
            if kind == "seat":
                node = nodes[joint_id]
                assert (node.kind, set(node.parts)) == ("mating_surface", parts), joint_id
            else:
                edge = edges[joint_id]
                assert (edge.kind, edge.interface) == ("gap", kind), joint_id
                ends = {v2.node(edge.from_node).parts[0], v2.node(edge.to_node).parts[0]}
                assert ends == parts, joint_id
        # Exactly this and no more: every gap or seat touching the lug's bolt,
        # straight bushing or flanged bushing is one of the eight, except the
        # inner race's own ball joint.
        bolt = next(p for _, _, ps in joints for p in ps if p.startswith("bolt_"))
        # The bolt is its shank, one length in each bore, joined by its two
        # dimensions (the handoff's "the bolt's shank").
        assert {n.id for n in v2.nodes_on_part(bolt)} == {
            f"{lug}_bolt_shank_at_straight", f"{lug}_bolt_shank_at_race", f"{lug}_bolt_shank_at_flanged"}
        assert {e.id for e in v2.edges_on_part(bolt) if e.kind == "structural"} == {
            f"{lug}_bolt_shank_straight_to_race", f"{lug}_bolt_shank_race_to_flanged"}
        stack = {j for j, _, _ in joints}
        # The plate end only: the tangential link's mount end has a bushing too
        # (2026-11-30), in ground.
        plate = set(next(b for b in v2.bodies if b.id == "pitch_plate").parts)
        touching = {e.id for e in v2.edges if e.kind == "gap" and any(
            bolt in v2.node(end).parts or "bushing" in v2.node(end).parts[0]
            for end in (e.from_node, e.to_node)) and lug in e.id
            and all(v2.node(end).parts[0] in plate for end in (e.from_node, e.to_node))}
        touching |= {n.id for n in v2.nodes if len(n.parts) == 2 and lug in n.id
                     and any("bushing" in p for p in n.parts) and set(n.parts) <= plate}
        assert touching <= stack, sorted(touching - stack)
    # The stand-ins and the attachment bores are not in v2; v1 keeps the bores.
    gone = {"pitch_plate_link_attach_bore", "pitch_plate_tan_link_attach_bore",
            "pitch_plate_attach_radius", "pitch_plate_tan_link_attach_radius",
            "pitch_link_upper_inner_race_on_pitch_plate", "tan_link_upper_inner_race_on_pitch_plate"}
    assert not gone & (set(edges) | set(nodes))
    v1 = load_topology(LINKAGE)
    assert {"pitch_plate_link_attach_bore", "pitch_plate_tan_link_attach_bore"} <= {n.id for n in v1.nodes}


def test_model_v2_each_links_plate_end_reaches_the_plate_through_race_bolt_and_bushing():
    """A path from each link's outer race seat centre to the plate's flanged
    bushing bore: the ball, the inner race, the bolt, the flanged bushing, its
    press fit -- walked edge by edge, each edge leaving from the node the last
    one reached. (The race's seat on the flange is a second, axial route the
    stack also has.)"""
    v2 = load_topology(MODEL_V2)
    for lug, start, goal in (("pitch_link", "pitch_link_upper_sphere_centre", "pitch_plate_link_flanged_bushing_bore"),
                             ("tan_link", "tan_link_upper_sphere_centre", "pitch_plate_tan_link_flanged_bushing_bore")):
        path = [f"{lug}_upper_ball_joint", f"{lug}_upper_inner_race_bore_to_ball",
                f"{lug}_upper_inner_race_on_bolt", f"{lug}_bolt_shank_race_to_flanged",
                f"{lug}_bolt_in_flanged_bushing",
                f"{lug}_flanged_bushing_wall", f"{lug}_flanged_bushing_press_fit"]
        at, parts = start, []
        for edge_id in path:
            edge = v2.edge(edge_id)
            assert at in (edge.from_node, edge.to_node), (lug, edge_id, at)
            at = edge.other_end(at)
            parts.append(v2.node(at).parts[0])
        assert at == goal, lug
        bolt = "bolt_nas6403u11d" if lug == "pitch_link" else "bolt_nas6403u14d"
        flanged = "flanged_bushing_nas77a3_015a" + ("" if lug == "pitch_link" else "_tan_link")
        assert parts == [f"{lug}_upper_inner_race", f"{lug}_upper_inner_race", bolt, bolt, flanged, flanged,
                         "pitch_plate_215735_001"], parts
        assert v2.body_of(v2.node(start).parts[0]).id == lug
        assert {v2.body_of(p).id for p in parts} == {"pitch_plate"}


#: What a node a fit ends on says about its own size (2026-12-01, handoff
#: every_fit_in_the_end_stop_study_cites_its_two_diameters): ``size`` is a
#: dimension of the feature itself, a bore's or a shank's diameter, and
#: ``size_gap`` is the reason none is cited. Exactly one of the two on every end
#: of :data:`V2_STUDY_FITS`. The loader carries both (``Node.size``,
#: ``Node.size_gap``, since 2026-12-02), and the test reads them there.
V2_NODE_SIZE_KEYS = ("size", "size_gap")

#: The blade-pitch study's eleven clearance fits and seven press fits (two
#: added 2026-12-02: the mount end's screw in its sealed bushing, the clocking
#: bolts in the blade root).
V2_STUDY_FITS = {
    "blade_root_boss_in_pitch_arm_bore", "pitch_arm_bolt_in_link_bore",
    "pitch_link_lower_inner_race_on_bolt", "pitch_link_bolt_in_flanged_bushing",
    "pitch_link_upper_inner_race_on_bolt", "tan_link_lower_inner_race_on_mount",
    "tan_link_bolt_in_flanged_bushing", "tan_link_upper_inner_race_on_bolt",
    "pitch_arm_clocking_fastener_clearance",
    "tan_link_mount_screw_in_sealed_bushing", "blade_root_clocking_fastener_clearance",
} | V2_PRESS_FITS_CITE_WHAT_MAKES_THEM_ONE

#: Each fit end whose diameter is a spec library value: (subject, field).
V2_FIT_END_SPEC_SIZES = {
    "pitch_link_lower_inner_race_bore": ("MS14101-3", "bore_B"),
    "pitch_link_upper_inner_race_bore": ("MS14101-3", "bore_B"),
    "tan_link_lower_inner_race_bore": ("MS14101-3", "bore_B"),
    "tan_link_upper_inner_race_bore": ("MS14103-3", "bore_B"),
    "pitch_link_lower_outer_race_od": ("MS14101-3", "od_D"),
    "pitch_link_upper_outer_race_od": ("MS14101-3", "od_D"),
    "tan_link_lower_outer_race_od": ("MS14101-3", "od_D"),
    "tan_link_upper_outer_race_od": ("MS14103-3", "od_D"),
    "pitch_link_flanged_bushing_bore": ("NAS77A3-015A", "bore_B"),
    "tan_link_flanged_bushing_bore": ("NAS77A3-015A", "bore_B"),
    "pitch_link_flanged_bushing_od": ("NAS77A3-015A", "od_D"),
    "tan_link_flanged_bushing_od": ("NAS77A3-015A", "od_D"),
    "pitch_link_bolt_shank_at_flanged": ("NAS6403U11D", "shank_dia"),
    "pitch_link_bolt_shank_at_race": ("NAS6403U11D", "shank_dia"),
    "tan_link_bolt_shank_at_flanged": ("NAS6403U14D", "shank_dia"),
    "tan_link_bolt_shank_at_race": ("NAS6403U14D", "shank_dia"),
    # 2026-12-02: the three fasteners Jeff named
    "pitch_arm_bolt_shank_at_near_tab": ("NAS8703DU8", "shank_dia"),
    "pitch_arm_bolt_shank_at_race": ("NAS8703DU8", "shank_dia"),
    "pitch_arm_clocking_bolt_shanks_at_arm": ("NAS6304U10D", "shank_dia"),
    "pitch_arm_clocking_bolt_shanks_at_root": ("NAS6304U10D", "shank_dia"),
    "tan_link_mount_screw_shank_at_sealed_bushing": ("NAS1153E14D", "shank_diameter"),
    "tan_link_mount_screw_shank_at_race": ("NAS1153E14D", "shank_diameter"),
}

#: Each fit end whose diameter is a drawing callout, value by value as the
#: sheet prints it: (document, sheet, nominal, min, max).
V2_FIT_END_DRAWING_SIZES = {
    "pitch_arm_blade_root_bore": ("215071-C", 2, 64.03, 64.03, 64.06),
    "pitch_arm_link_bore": ("215071-C", 2, 4.826, 4.816, 4.836),
    "pitch_arm_clocking_holes": ("215071-C", 2, 6.35, 6.34, 6.36),
    "blade_root_pitch_arm_clocking_holes": ("216332", 4, 6.35, 6.35, 6.365),
    "tan_link_mount_sealed_bushing_bore": ("214723-002", 1, 4.83, 4.815, 4.845),
    "tan_link_mount_sealed_bushing_od": ("214723-002", 1, 12.32, 12.305, 12.335),
    "tan_link_mount_bore": ("215198-A", 2, 12.29, 12.28, 12.3),
    "pitch_link_lower_race_bore": ("213861-002", 1, 14.288, 14.282, 14.294),
    "pitch_link_upper_race_bore": ("213861-002", 1, 14.288, 14.282, 14.294),
    "tan_link_lower_race_bore": ("213863-004-A", 1, 14.288, 14.282, 14.294),
    "tan_link_upper_race_bore": ("213863-004-A", 1, 15.876, 15.87, 15.882),
    "pitch_plate_link_flanged_bushing_bore": ("215735-A", 2, 7.95, 7.95, 7.965),
    "pitch_plate_tan_link_flanged_bushing_bore": ("215735-A", 2, 7.95, 7.95, 7.965),
    # 2026-12-02: the inboard root fitting, Jeff's "64 -0.025/-0.051"
    "blade_root_pitch_arm_locating_boss": ("211395-007", 1, 64.0, 63.949, 63.975),
    # 2026-12-11: the countersunk bushing's fit is a press fit by 217755's note 8
    "tan_link_mount_far_cheek_bore": ("215198-A", 2, 9.0, 9.0, 9.015),
    "tan_link_mount_countersunk_bushing_od": ("214936-002", 1, 8.995, 8.98, 9.01),
}

#: The fit ends with no size, and the document their reason names.
V2_FIT_END_SIZE_GAPS: dict = {}
# Empty since 2026-12-02: the boss is 211395-007's and the bolt NAS8703's.


def test_v2_each_fit_end_cites_its_own_diameter_or_names_its_gap():
    """S11 (docs/SCOPE_end_stop_feature_solver.md): the fit rule reads bore max
    minus pin min off a fit's two ends, so each end carries its own diameter,
    cited, or the reason it has none; the fit edge carries no clearance."""
    from tolerance_stack import build_library, load_events
    library = build_library(load_events(
        Path(__file__).resolve().parent.parent / "docs" / "spec_library" / "events"))
    v2 = load_topology(MODEL_V2)
    nodes = {n.id: n for n in v2.nodes}
    ends = set()
    for fit in V2_STUDY_FITS:
        edge = v2.edge(fit)
        assert (edge.kind, edge.dimension) == ("gap", None), fit
        ends |= {edge.from_node, edge.to_node}
    assert ends == set(V2_FIT_END_SPEC_SIZES) | set(V2_FIT_END_DRAWING_SIZES) | set(V2_FIT_END_SIZE_GAPS)
    for node_id in ends:
        held = [k for k in V2_NODE_SIZE_KEYS if getattr(nodes[node_id], k) is not None]
        assert len(held) == 1, (node_id, held)
    for node_id, (subject, field) in V2_FIT_END_SPEC_SIZES.items():
        dim = nodes[node_id].size
        assert dim.id == f"{node_id}_diameter", node_id
        resolved = library.value(subject, field)
        lib = resolved.value
        scale = 25.4 if lib.units == "in" else 1.0
        assert (dim.min, dim.max) == (round(lib.min * scale, 4), round(lib.max * scale, 4)), node_id
        assert nodes[node_id].size_library == {"subject": subject, "field": field}, node_id
        ref = dim.source_ref
        assert (ref.kind, ref.confidence, ref.document) == ("spec", "traced", resolved.document), node_id
        assert resolved.event_id in ref.note, node_id
    for node_id, (document, sheet, nominal, lo, hi) in V2_FIT_END_DRAWING_SIZES.items():
        dim = nodes[node_id].size
        assert (dim.nominal, dim.min, dim.max) == (nominal, lo, hi), node_id
        ref = dim.source_ref
        assert (ref.kind, ref.confidence, ref.document, ref.sheet) == (
            "drawing", "traced", document, sheet), node_id
        assert ref.export.status == "established" and ref.export.sha256, node_id
    for node_id, document in V2_FIT_END_SIZE_GAPS.items():
        assert document in nodes[node_id].size_gap, node_id
    # the shank is the pin: in each bolt fit it is the smaller of the two bands
    shank = nodes["pitch_link_bolt_shank_at_flanged"].size
    bore = nodes["pitch_link_flanged_bushing_bore"].size
    assert (shank.max, bore.min) == (4.8133, 4.826)


def test_a_node_loads_its_size_and_its_gap_and_refuses_both():
    """``size`` becomes a ``Dimension`` (its ``library`` row beside it),
    ``size_gap`` a string, and a node carrying both is refused by name."""
    base = {"id": "bore", "name": "bore", "parts": ["a"], "kind": "datum_feature"}
    size = {"id": "bore_d", "name": "diameter", "nominal": 5.0, "min": 4.9, "max": 5.1,
            "library": {"subject": "S", "field": "bore_B"}}
    node = Node.from_dict({**base, "size": size})
    assert (node.size.min, node.size.max) == (4.9, 5.1)
    assert node.size_library == {"subject": "S", "field": "bore_B"} and node.size_gap is None
    assert Node.from_dict({**base, "size_gap": "no sheet"}).size_gap == "no sheet"
    assert Node.from_dict(base).size is None
    with pytest.raises(TopologyError, match="bore.*both size and size_gap"):
        Node.from_dict({**base, "size": size, "size_gap": "no sheet"})
    with pytest.raises(TopologyError, match="size.library"):
        Node.from_dict({**base, "size": {**size, "library": {"subject": "S"}}})


def test_v2_loads_every_cited_size_and_every_named_gap():
    v2 = load_topology(MODEL_V2)
    # 2026-12-03: the hub's datum B and two blade bores, its boss and the
    # mount's pilot bore cited; the KP52BFS428's two rings and the 212475-003
    # race's outside each name the sheet that is missing; 2026-12-09: the
    # plate's pilot boss and the piston body's bore, the pilot that holds the
    # body across the axis (the_piston_body_is_held_in_the_end_stop_model);
    # later on 2026-12-09 the sheets arrived: the KP52BFS428's two rings off
    # MS27642G's -52 row (Jeff's ruling), the 212475-003-B race's outside and
    # the 214936-002-A countersunk bushing's outside and bore, five gaps closed
    # (the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps);
    # 2026-12-10, the base body worked down its hit-list: the two mount-on-mount
    # pilots' boss and bore (213668-002 Ø 220.37, 215198-A Ø 220.42) and the
    # piston cover's boss and pilot bore (213668-002 Ø 58.458, 214958-002
    # Ø 58.572), four sizes the sheets print and the nodes did not carry
    # (the_first_body_is_worked_down_the_hit_list); 2026-12-11, the pitch plate's
    # eleven: its two straight bushing bores, the straight bushings' outside and
    # bore on each link, the two bolts' shank at the straight bushing, the
    # piston body's spigot and both heads' pilot bores
    # (the_pitch_plate_is_worked_down_the_hit_list)
    assert sum(n.size is not None for n in v2.nodes) == 69
    assert sum(n.size_gap is not None for n in v2.nodes) == 0


def test_v2_standard_part_edges_cite_the_library_value_they_name():
    """Each valued edge's band is the library's, value for value, and its
    citation names the sheet the library read it from."""
    from tolerance_stack import build_library, load_events
    library = build_library(load_events(
        Path(__file__).resolve().parent.parent / "docs" / "spec_library" / "events"))
    v2 = load_topology(MODEL_V2)
    pins = {
        "pitch_link_upper_inner_race_width": ("MS14101-3", "ball_width_W", 21),
        "tan_link_upper_inner_race_width": ("MS14103-3", "ball_width_W", 22),
        "pitch_link_lower_inner_race_width": ("MS14101-3", "ball_width_W", 21),
        "pitch_link_flanged_bushing_flange_thickness": ("NAS77A3-015A", "flange_thickness_F", 1),
        "tan_link_flanged_bushing_flange_thickness": ("NAS77A3-015A", "flange_thickness_F", 1),
    }
    assert set(pins) == V2_CITE_THEIR_SPEC_SHEETS
    for edge_id, (subject, field, sheet) in pins.items():
        dim = v2.edge(edge_id).dimension
        lib = library.value(subject, field).value
        assert (dim.nominal, dim.min, dim.max) == (lib.nominal, lib.min, lib.max), edge_id
        ref = dim.source_ref
        assert (ref.kind, ref.confidence, ref.sheet) == ("spec", "traced", sheet), edge_id
        assert ref.document == library.value(subject, field).document, edge_id
    assert v2.edge("pitch_link_upper_inner_race_width").dimension.nominal == 7.14
    assert v2.edge("tan_link_upper_inner_race_width").dimension.nominal == 11.10
    assert v2.edge("tan_link_flanged_bushing_flange_thickness").dimension.min == 1.445
