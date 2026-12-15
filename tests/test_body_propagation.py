"""``tolerance_stack/body_propagation.py``: a feature's deviation carried to every joint on its body.

* **Synthetic mechanisms whose answer is read off the construction**: a lever
  (a tilt at a seat moves a joint by the tilt times the arm), the same lever
  located by a seat, a pilot and a fastener pattern (the pilot's bore tilting
  moves the arm only sideways, at the seat's plane), a link (its length, from
  its two ends) and a ball's play along the link's line.
* **[real] the rigid-motion check per body at both stops**: moving every joint of
  one body by one rigid motion changes blade pitch by nothing, except the one
  turn the measure is referenced to (a degree per degree, on the base and the
  blade).
* **[real] the hand-worked joint, value by value**: the plate's link lug,
  ⌖ Ø0.2 A B C over Ø0.1 A, both zones at once, carried to the pitch link's
  ball centre (the 2026-12-02 review's part 3b, and the strategy session's
  own recomputation). The tangential link mount's bore, rebound by Jeff on
  2026-12-02, keeps its structural checks.
* **A synthetic lug**: the press, the clamped race, the bolt held at two
  places (the line through its two supports, 2026-12-02) and the clamp whose
  faces move apart, each on the shape the model's own plate lug is.
* **A feature that holds its own part**: the lever's clocking holes, a
  cross-bore in two pieces, turn the arm by the inverse of their position.
* **[real] the projection**: every edge of the study is derived or a gap with a
  reason, and the link lengths agree with the first cut's coefficients.
* The module is held to the one-fold rule by the walker that holds
  ``thermal.py`` to it, and its gap words are paired against
  ``docs/DAG_TOPOLOGY.md``.
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pytest

from tests.projection_freshness import stale_reason
from tests.test_thermal_exception_list import combining_sites, element_value_fields
from tolerance_stack import body_propagation as bp
from tolerance_stack import feature_dof as fd
from tolerance_stack import zone_rules as zr

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PY = REPO_ROOT / "tolerance_stack" / "body_propagation.py"
DOC = REPO_ROOT / "docs" / "DAG_TOPOLOGY.md"
TOPOLOGIES = REPO_ROOT / "docs" / "topologies"
DATA = Path(r"C:\workspace\tolstack\data")
FRAMES = DATA / "projections" / "feature-geometry" / "frames.json"
SWEEP = DATA / "inbox" / "linkage-sweeps" / "vpa-pitch-p2-20261105-204957.json"
STUDY = TOPOLOGIES / "kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json"

sys.path.insert(0, str(REPO_ROOT / "scripts"))
import build_feature_sensitivities as bfs  # noqa: E402

needs_real = pytest.mark.skipif(not (FRAMES.is_file() and SWEEP.is_file()),
                                reason="[real] the main checkout's frames and sweep are absent")

# --------------------------------------------------------------------------- #
# A synthetic lever                                                           #
# --------------------------------------------------------------------------- #

EXPORT = {"status": "established", "pdf": "C:/nowhere/synthetic.pdf", "sha256": "0" * 64,
          "runs": [], "note": "synthetic"}


def cite(callout):
    return {"kind": "drawing", "document": "SYN-002", "revision": "A", "sheet": 1,
            "callout": callout, "export": EXPORT, "confidence": "traced"}


def band(edge_id, half, callout):
    return {"id": edge_id, "name": edge_id, "nominal": 0.0, "min": -half, "max": half,
            "source_ref": cite(callout)}


def node(node_id, *parts, **more):
    return {"id": node_id, "name": node_id.replace("_", " "), "parts": list(parts),
            "kind": "mating_surface" if len(parts) == 2 else "datum_feature", **more}


def structural(edge_id, part, a, b, dimension=None):
    out = {"id": edge_id, "name": edge_id, "kind": "structural", "part": part, "from": a, "to": b}
    if dimension:
        out["dimension"] = dimension
    return out


def lever_model(compound: bool):
    """Ground holds an arm by a seat (and, ``compound``, a pilot and a pattern
    too); the arm carries a ball, the body's one joint."""
    nodes = [node("ground_datum", "ground"), node("arm_seat", "arm", "ground"),
             node("arm_ball", "arm")]
    edges = [structural("seat_height", "ground", "ground_datum", "arm_seat",
                        band("seat_height", 0.1, "10.00 ±0.10")),
             structural("seat_to_ball", "arm", "arm_seat", "arm_ball")]
    if compound:
        nodes += [node("ground_pilot_bore", "ground"), node("arm_boss", "arm"),
                  node("arm_clocking", "arm", "ground", interface="fastener_pattern")]
        edges += [structural("pilot_position", "ground", "ground_datum", "ground_pilot_bore",
                             band("pilot_position", 0.1, "⌖ Ø0.2 A")),
                  structural("datum_to_clocking", "ground", "ground_datum", "arm_clocking"),
                  structural("seat_to_boss", "arm", "arm_seat", "arm_boss"),
                  structural("boss_to_clocking", "arm", "arm_boss", "arm_clocking"),
                  {"id": "arm_pilot", "name": "arm_pilot", "kind": "gap",
                   "interface": "pin_in_bore", "from": "arm_boss", "to": "ground_pilot_bore"}]
    return {"schema": "joby.tolerance_stack/topology/v0", "id": "lev", "title": "lever",
            "units": "mm", "parts": [{"id": "ground", "name": "ground"},
                                     {"id": "arm", "name": "arm"}],
            "bodies": [{"id": "frame", "name": "frame", "kind": "body",
                        "parts": ["ground", "arm"]}],
            "nodes": nodes, "edges": edges}


X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
BALL = (100.0, 0.0, 10.0)
SEAT_ORIGIN = (30.0, 0.0, 0.0)


def plane(origin, half=(20.0, 10.0)):
    return {"class": "plane", "origin": list(origin), "direction": list(Z),
            "in_plane": [list(X), list(Y)], "source": "bound",
            "size": {"half_extents": list(half), "round": False},
            "occurrence": {"which": "only"}}


RECORDS = {
    "lev:ground@ground_datum": plane((0.0, 0.0, -10.0)),
    "lev:ground@arm_seat": plane(SEAT_ORIGIN),
    "lev:arm@arm_seat": plane(SEAT_ORIGIN),
    "lev:ground@ground_pilot_bore": {
        "class": "cylinder", "origin": [0.0, 0.0, -5.0], "direction": list(Z),
        "in_plane": [list(X), list(Y)], "source": "bound", "occurrence": {"which": "only"},
        "size": {"radius": 4.0, "length": 10.0,
                 "ends": [[0.0, 0.0, -10.0], [0.0, 0.0, 0.0]], "piece_lengths": [10.0]}},
}

IDENTITY = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def one_joint_sweep(sensitivity, at=BALL, node_id="arm_ball", body="frame", extra=None):
    """A sweep of one ball joint on one body, with ``sensitivity`` (the measure
    per unit of each coordinate of its centre) at both of its two points."""
    labels = tuple(f"j.point_a[{k}]" for k in range(3))
    joints = {"j.point_a": bp.JointParameter("j", "point_a", "point", labels, body, node_id,
                                             "lev", tuple(at))}
    jacobian = [[s, s] for s in sensitivity]
    parameters = list(labels)
    for name, param, rows in (extra or ()):
        joints[name] = param
        parameters.extend(param.labels)
        jacobian.extend(rows)
    return bp.SweepGeometry(
        path=Path("synthetic"), run_id="synthetic", parameters=tuple(parameters),
        jacobian={"m": jacobian}, measure_values={"m": (0.0, 1.0)}, joints=joints,
        bodies=(body,), links={},
        to_model={body: bp.BodyMap(body, IDENTITY, (0.0, 0.0, 0.0), 0.0, ())}, world=[])


@pytest.fixture(params=[False, True], ids=["seat alone", "seat, pilot and pattern"])
def lever(request, tmp_path):
    (tmp_path / "topology_lev.json").write_text(
        json.dumps(lever_model(request.param), ensure_ascii=False), encoding="utf-8")
    return zr.load_model(tmp_path)


def results(model, sweep, edge_id):
    ctx = bp.Context(model=model, records=RECORDS, sweep=sweep, measure="m",
                     stops={"low": 0}, roots={"frame": "ground_datum"})
    return bp.edge_results(ctx, "lev", edge_id)


def test_a_tilt_at_a_seat_moves_the_joint_by_the_tilt_times_the_arm(lever):
    """The seat (origin ``SEAT_ORIGIN``, normal Z, first X) is the arm's: a
    shift along Z lifts the ball one for one, a tilt about Y (``tilt_2``) by
    ``theta`` drops it by ``theta`` times its reach along X from the seat's
    origin, and a tilt about X (``tilt_1``) swings it by its height."""
    arm = tuple(BALL[i] - SEAT_ORIGIN[i] for i in range(3))       # (70, 0, 10)
    (r,) = results(lever, one_joint_sweep((0.0, 0.0, 1.0)), "seat_height")
    assert (r.status, r.zone.zone.kind, r.moves) == ("derived", "slab", ("j.point_a",))
    g = r.stops["low"].gradient
    assert g["shift_n"] == pytest.approx(1.0)
    assert g["tilt_2"] == pytest.approx(-arm[0])                  # Y x arm has z = -70
    assert g["tilt_1"] == pytest.approx(0.0)
    (r,) = results(lever, one_joint_sweep((0.0, 1.0, 0.0)), "seat_height")
    assert r.stops["low"].gradient["tilt_1"] == pytest.approx(-arm[2])   # X x arm has y = -10
    # The arm is read from the seat's origin alone, or -- held by a seat, a
    # pilot and a pattern -- from where the pilot's axis crosses the seat's
    # plane: the same rigid motion, so the same gradient, from another point.
    lever_arm = r.stops["low"].levers[0]
    held = bool(r.held)
    reference = (0.0, 0.0, 0.0) if held else SEAT_ORIGIN
    assert lever_arm.reference == pytest.approx(reference)
    assert lever_arm.arm == pytest.approx(tuple(BALL[i] - reference[i] for i in range(3)))


def test_the_worst_case_is_the_zones_closed_form_on_the_derived_gradient(lever):
    (r,) = results(lever, one_joint_sweep((0.0, 0.0, 1.0)), "seat_height")
    stop = r.stops["low"]
    expected = 0.1 * max(1.0, 0.0 / 10.0, 70.0 / 20.0)            # t max(|g_n|, |g_1|/h2, |g_2|/h1)
    assert stop.worst_case == pytest.approx(expected)
    assert stop.rss_half_range == pytest.approx(expected)
    assert stop.tilt_part == pytest.approx(expected) and stop.translation_part == 0.0


def test_a_pilot_bores_deviation_moves_the_arm_only_across_its_axis_at_the_seat(tmp_path):
    """Seat, pilot and pattern: the bore is the ground's, so its deviation reaches
    the arm through the pilot alone, which holds the two shifts across the axis.
    The tube's tilt therefore moves the arm by the bore axis's offset where it
    crosses the seat's plane (5 per radian: the bore's middle is 5 below), and
    not by the full lever to the ball (15 per radian), which the seat stops."""
    (tmp_path / "topology_lev.json").write_text(json.dumps(lever_model(True)), encoding="utf-8")
    model = zr.load_model(tmp_path)
    (r,) = results(model, one_joint_sweep((1.0, 0.0, 0.0)), "pilot_position")
    assert (r.status, r.zone.zone.kind) == ("derived", "axis_tube")
    g = r.stops["low"].gradient
    assert g["shift_1"] == pytest.approx(1.0) and g["shift_2"] == pytest.approx(0.0)
    assert g["tilt_2"] == pytest.approx(5.0)
    assert g["tilt_1"] == pytest.approx(0.0)
    (held,) = r.held
    assert held["part"] == "arm" and held["keeps"] == ["shift_1", "shift_2"]
    assert held["origin"] == pytest.approx([0.0, 0.0, 0.0])
    assert {m["role"]: m["moved"] for m in held["members"]} == \
        {"seat": False, "pilot": True, "pattern": False}


def clocked_lever(tmp_path, pilot=True, datum_c=False):
    """The compound lever with a position on one of the arm's clocking holes,
    ⌖ Ø0.2 A B C from the ground's datum (the mount's 10X holes on the hub);
    ``pilot`` False drops the pilot, so the pattern also holds the two shifts;
    ``datum_c`` names the ground's pilot bore datum C on the same sheet."""
    model = lever_model(True)
    model["edges"].append(structural("clocking_position", "ground", "ground_datum",
                                     "arm_clocking",
                                     band("clocking_position", 0.05, "Ø 5.50 ±0.10 with ⌖ Ø0.10Ⓜ A B C")))
    if not pilot:
        model["edges"] = [e for e in model["edges"] if e["id"] != "arm_pilot"]
    if datum_c:
        model["edges"].append(structural("pilot_flat", "ground", "ground_datum",
                                         "ground_pilot_bore",
                                         band("pilot_flat", 0.025, "⏥ 0.05, datum C")))
    (tmp_path / "topology_lev.json").write_text(json.dumps(model, ensure_ascii=False),
                                                encoding="utf-8")
    return zr.load_model(tmp_path)


CLOCKED_RECORDS = dict(RECORDS, **{"lev:ground@arm_clocking": {
    "class": "cylinder", "origin": [40.0, 0.0, -3.0], "direction": list(Z),
    "in_plane": [list(X), list(Y)], "source": "bound", "occurrence": {"which": "only"},
    "size": {"radius": 2.75, "length": 6.0, "ends": [[40.0, 0.0, -6.0], [40.0, 0.0, 0.0]],
             "piece_lengths": [6.0]}}})


def clocked_results(model, edge_id="clocking_position"):
    ctx = bp.Context(model=model, records=CLOCKED_RECORDS, sweep=one_joint_sweep((1.0, 1.0, 0.0)),
                     measure="m", stops={"low": 0}, roots={"frame": "ground_datum"})
    return bp.edge_results(ctx, "lev", edge_id)


def test_a_pattern_held_only_in_its_clocking_is_a_gap_naming_its_datum_never_a_zero(tmp_path):
    """2026-12-12: the arm sits on a seat, a pilot and a fastener pattern, so the
    pattern holds nothing but its turn. A position on one hole is a tube with no
    turn: it would derive zero. It is ``no_rule``, naming the clocking datum and
    that the model does not draw it."""
    (r,) = clocked_results(clocked_lever(tmp_path))
    assert (r.status, r.reason) == ("gap", "no_clocking_rule")
    assert r.zone.rule == "position" and r.zone.zone.kind == "axis_tube"
    assert "holds the arm on the ground only in its clocking (a seat and a pilot hold the rest)"         in r.detail
    assert "⌖ Ø0.10Ⓜ A B C bounds that clocking from datum C, which the model does not draw"         in r.detail
    assert r.detail.endswith("no rule reads a pattern's clocking from a position yet")


def test_a_clocking_datum_the_model_draws_is_named_where_it_is(tmp_path):
    (r,) = clocked_results(clocked_lever(tmp_path, datum_c=True))
    assert r.reason == "no_clocking_rule"
    assert "from datum C (ground pilot bore)" in r.detail


def test_a_pattern_that_also_holds_the_shifts_is_not_held_by_its_clocking_alone(tmp_path):
    """No pilot: the pattern holds the arm's two shifts and its turn, so the
    hole's tube reaches the arm and the row derives."""
    (r,) = clocked_results(clocked_lever(tmp_path, pilot=False))
    assert r.status == "derived", (r.reason, r.detail)
    assert r.moves == ("j.point_a",)


def test_a_held_twist_keeps_only_the_named_freedoms_at_the_joints_origin():
    frame = fd.Frame((0.0, 0.0, 0.0), Z, X, Y)
    twist = bp.Twist((30.0, 0.0, 0.0), (0.5, 0.25, 1.0), (0.1, 0.2, 0.3))
    at = twist.about(frame.origin)
    seat = twist.held_by(frame, ("shift_n", "tilt_1", "tilt_2"))
    assert seat.d == pytest.approx((0.0, 0.0, at.d[2])) and seat.theta == pytest.approx((0.1, 0.2, 0.0))
    pilot = twist.held_by(frame, ("shift_1", "shift_2"))
    assert pilot.d == pytest.approx((at.d[0], at.d[1], 0.0)) and pilot.theta == (0.0, 0.0, 0.0)
    pattern = twist.held_by(frame, ("turn_n",))
    assert pattern.d == (0.0, 0.0, 0.0) and pattern.theta == pytest.approx((0.0, 0.0, 0.3))


def test_the_far_end_moves_and_a_root_on_the_features_side_moves_the_other_by_the_inverse(tmp_path):
    """Root the lever at the arm's ball instead: the seat height's bounded face
    is now nearer the root, so the ground's datum moves by the inverse."""
    (tmp_path / "topology_lev.json").write_text(json.dumps(lever_model(False)), encoding="utf-8")
    model = zr.load_model(tmp_path)
    graph = bp.body_graph(model.topologies["lev"], "frame")
    assert bp.moving_end(graph, "ground_datum", "seat_height", "arm_seat", "ground_datum") == \
        ("arm_seat", 1)
    assert bp.moving_end(graph, "arm_ball", "seat_height", "arm_seat", "ground_datum") == \
        ("ground_datum", -1)
    assert bp.dominated(graph, "ground_datum", "arm_seat") == {"arm_seat", "arm_ball"}


def _v2_plate():
    model = zr.load_model(TOPOLOGIES)
    v2 = model.topologies["vpa_end_stop_v2"]
    graph = bp.body_graph(v2, "pitch_plate")
    root = bfs.BODY_ROOTS["pitch_plate"]
    return v2, graph, root, bp.holdings(v2, graph, root)


PISTON_BODY = "gas_spring_piston_214700_002"


def test_v2_holds_the_piston_body_on_its_flange_its_pilot_and_its_bolt_circle():
    """Handoff the_piston_body_is_held_in_the_end_stop_model: the body seats on
    the plate by its flange face (the normal shift and both tilts), pilots on the
    plate's boss (the two shifts across) and is clocked by its bolt circle; and
    the sheet places its shoulder from its top face, so nothing in the body runs
    from its bore to the shoulder."""
    v2, graph, root, holds = _v2_plate()
    held = holds[PISTON_BODY]
    assert held.shape.id == "seat_pilot_pattern"
    assert {(m, tuple(k)) for _, _, m, k in held.members} == {
        ("piston_body_plate_flange_seat", ("shift_n", "tilt_1", "tilt_2")),
        ("pitch_plate_pilot_in_piston", ("shift_1", "shift_2")),
        ("gas_spring_piston_fastener_clocking", ("turn_n",))}
    into_seat = {e.id: e.other_end("piston_body_head_seat")
                 for e in v2.incident("piston_body_head_seat") if e.part == PISTON_BODY}
    assert into_seat == {"piston_body_shoulder_to_top": "piston_body_top_face"}
    flange = v2.edge("piston_body_flange_seat_to_top")
    assert (flange.from_node, flange.to_node) == ("piston_body_plate_flange_seat",
                                                  "piston_body_top_face")


def test_the_heads_do_not_place_the_shoulder_the_body_dimensions_from_its_top():
    """The heads sit on the body's shoulder and pilot on its boss: through them
    the shoulder is reached round the top face, so the plain rule moves the top
    face alone. Of the body's own nodes, a path through a part the body holds
    does not count, and the 113.67 moves the shoulder too."""
    v2, graph, root, holds = _v2_plate()
    own = set(v2.dimension_ends(v2.edge("piston_body_flange_seat_to_top")))
    assert own == {PISTON_BODY}
    assert bp.dominated(graph, root, "piston_body_top_face") == {"piston_body_top_face"}
    downstream = bp.held_downstream(v2, graph, holds, own)
    assert {"piston_head_lower_pilot_bore", "piston_heads_seat",
            "piston_head_upper_step_face"} <= downstream
    assert not downstream & {n for n in graph.nodes
                             if set(v2.node(n).parts) & (own | {"pitch_plate_215735_001"})}
    moved = bp.dominated(graph, root, "piston_body_top_face", without=downstream)
    assert moved == {"piston_body_top_face", "piston_body_head_seat"}
    # the plate holds every part of the body, so on it nothing is left
    assert bp.held_downstream(v2, graph, holds, {"pitch_plate_215735_001"}) >= downstream


def test_a_dimension_from_the_face_its_part_is_held_by_moves_its_other_end():
    """The upper head seats on the lower: its thickness, from that face, moves
    its step face, though the distance rule -- the step face reached through
    the boss's pilot, the seat round through the lower head -- would move the
    seat. A dimension neither end of which holds its part keeps the distance
    rule; a fit keeps fit_moving_end's."""
    v2, graph, root, holds = _v2_plate()
    edge = v2.edge("piston_head_upper_thickness")
    plain = bp.moving_end(graph, root, edge.id, "piston_head_upper_step_face",
                          "piston_heads_seat")
    # Since 2026-12-11 the piston body's head boss hangs off its datum B
    # (the_fresh_reads_sure_findings_are_entered_in_the_model), and the distance
    # rule reaches the step face too: both rules agree here.
    assert plain == ("piston_head_upper_step_face", 1)
    assert bp.held_face_moving_end(v2, edge, "piston_head_upper_step_face",
                                   "piston_heads_seat", holds, plain) == (
        "piston_head_upper_step_face", 1)
    # The plate-end inner race sits on its bolt by its bore: the distance rule
    # would move the bore, the held face moves the ball centre.
    race = v2.edge("pitch_link_upper_inner_race_bore_to_ball")
    plain = bp.moving_end(graph, root, race.id, "pitch_link_upper_ball_centre",
                          "pitch_link_upper_inner_race_bore")
    assert plain == ("pitch_link_upper_inner_race_bore", -1)
    assert bp.held_face_moving_end(v2, race, "pitch_link_upper_ball_centre",
                                   "pitch_link_upper_inner_race_bore", holds, plain) == (
        "pitch_link_upper_ball_centre", 1)
    shoulder = v2.edge("piston_body_shoulder_to_top")
    plain = bp.moving_end(graph, root, shoulder.id, "piston_body_top_face",
                          "piston_body_head_seat")
    assert plain == ("piston_body_head_seat", -1)
    assert bp.held_face_moving_end(v2, shoulder, "piston_body_top_face",
                                   "piston_body_head_seat", holds, plain) == plain
    pilot = v2.edge("pitch_plate_pilot_in_piston")
    assert bp.held_face_moving_end(v2, pilot, pilot.to_node, pilot.from_node, holds,
                                   ("x", 1)) == ("x", 1)


# --------------------------------------------------------------------------- #
# A part held by several: a synthetic lug                                     #
# --------------------------------------------------------------------------- #


def size(node_id, nominal, lo, hi):
    return {"id": f"{node_id}_d", "name": "diameter", "nominal": nominal, "min": lo, "max": hi,
            "source_ref": cite(f"Ø {nominal}")}


def fit(edge_id, interface, a, b):
    return {"id": edge_id, "name": edge_id, "kind": "gap", "interface": interface,
            "from": a, "to": b}


def lug_model():
    """The plate's lug, as the end-stop model draws it: a flanged bushing
    pressed into one ear, a straight bushing in the other on a transition fit,
    a race clamped between the bushing's flange and the straight bushing, and a
    bolt through all three. The race carries the body's one joint."""
    parts = ["plate", "bushing", "spacer", "bolt", "race"]
    nodes = [node("plate_datum", "plate"), node("plate_bore", "plate", size=size("pb", 10.0, 10.0, 10.015)),
             node("plate_spacer_bore", "plate", size=size("psb", 10.0, 10.0, 10.02)),
             node("bushing_od", "bushing", size=size("bo", 10.02, 10.02, 10.03)),
             node("bushing_bore", "bushing", size=size("bb", 6.0, 6.0, 6.02)),
             node("bushing_plate_seat", "bushing", "plate"),
             node("race_flange_seat", "race", "bushing"),
             node("race_clamp_seat", "race", "spacer"),
             node("race_bore", "race", size=size("rb", 6.0, 6.0, 6.02)), node("race_ball", "race"),
             node("spacer_od", "spacer", size=size("so", 10.0, 9.99, 10.0)),
             node("spacer_bore", "spacer", size=size("sb", 6.0, 6.0, 6.02)),
             node("bolt_shank_at_bushing", "bolt", size=size("b1", 6.0, 5.98, 6.0)),
             node("bolt_shank_at_race", "bolt", size=size("b2", 6.0, 5.98, 6.0)),
             node("bolt_shank_at_spacer", "bolt", size=size("b3", 6.0, 5.98, 6.0))]
    edges = [structural("bore_pos", "plate", "plate_datum", "plate_bore",
                        band("bore_pos", 0.1, "⌖ Ø0.2 A")),
             structural("spacer_bore_pos", "plate", "plate_datum", "plate_spacer_bore"),
             structural("datum_to_seat", "plate", "plate_datum", "bushing_plate_seat"),
             fit("bushing_press", "press_fit", "bushing_od", "plate_bore"),
             fit("spacer_fit", "transition_fit", "spacer_od", "plate_spacer_bore"),
             structural("bushing_wall", "bushing", "bushing_od", "bushing_bore"),
             structural("bushing_od_to_seat", "bushing", "bushing_od", "bushing_plate_seat"),
             structural("flange", "bushing", "bushing_plate_seat", "race_flange_seat",
                        band("flange", 0.05, "2.00 ±0.05")),
             fit("bolt_in_bushing", "pin_in_bore", "bolt_shank_at_bushing", "bushing_bore"),
             fit("race_on_bolt", "pin_in_bore", "bolt_shank_at_race", "race_bore"),
             fit("bolt_in_spacer", "pin_in_bore", "bolt_shank_at_spacer", "spacer_bore"),
             structural("bolt_1", "bolt", "bolt_shank_at_bushing", "bolt_shank_at_race"),
             structural("bolt_2", "bolt", "bolt_shank_at_race", "bolt_shank_at_spacer"),
             structural("race_bore_to_ball", "race", "race_bore", "race_ball"),
             structural("race_width", "race", "race_flange_seat", "race_clamp_seat"),
             structural("race_face_to_ball", "race", "race_flange_seat", "race_ball"),
             structural("spacer_wall", "spacer", "spacer_od", "spacer_bore"),
             structural("spacer_to_end", "spacer", "spacer_bore", "race_clamp_seat")]
    return {"schema": "joby.tolerance_stack/topology/v0", "id": "lug", "title": "lug",
            "units": "mm", "parts": [{"id": p, "name": p} for p in parts],
            "bodies": [{"id": "plate_body", "name": "plate", "kind": "body", "parts": parts}],
            "nodes": nodes, "edges": edges}


def axis_z(x, z0, z1, r=3.0):
    return {"class": "cylinder", "origin": [x, 0.0, (z0 + z1) / 2], "direction": list(Z),
            "in_plane": [list(X), list(Y)], "source": "bound", "occurrence": {"which": "only"},
            "size": {"radius": r, "length": z1 - z0, "ends": [[x, 0.0, z0], [x, 0.0, z1]],
                     "piece_lengths": [z1 - z0]}}


def face_z(z, r=6.0):
    return {"class": "plane", "origin": [0.0, 0.0, z], "direction": list(Z),
            "in_plane": [list(X), list(Y)], "source": "bound", "occurrence": {"which": "only"},
            "size": {"round": True, "outer_radius": r, "half_extents": [r, r]}}


LUG_RECORDS = {
    "lug:plate@plate_datum": face_z(0.0, 30.0), "lug:plate@plate_bore": axis_z(0.0, 0.0, 10.0, 5.0),
    "lug:plate@plate_spacer_bore": axis_z(0.0, 20.0, 30.0, 5.0),
    "lug:bushing@bushing_od": axis_z(0.0, 0.0, 10.0, 5.0),
    "lug:bushing@bushing_bore": axis_z(0.0, 0.0, 12.0),
    "lug:bushing@bushing_plate_seat": face_z(10.0), "lug:plate@bushing_plate_seat": face_z(10.0),
    "lug:bushing@race_flange_seat": face_z(12.0), "lug:race@race_flange_seat": face_z(12.0),
    "lug:race@race_clamp_seat": face_z(18.0), "lug:spacer@race_clamp_seat": face_z(18.0),
    "lug:race@race_bore": axis_z(0.0, 12.0, 18.0),
    "lug:race@race_ball": {"class": "sphere", "origin": [0.0, 0.0, 15.0], "direction": None,
                           "in_plane": None, "source": "bound", "occurrence": {"which": "only"},
                           "size": {"radius": 4.0}},
    "lug:spacer@spacer_od": axis_z(0.0, 18.0, 30.0, 5.0), "lug:spacer@spacer_bore": axis_z(0.0, 18.0, 30.0),
    "lug:bolt@bolt_shank_at_bushing": axis_z(0.0, 0.0, 12.0),
    "lug:bolt@bolt_shank_at_race": axis_z(0.0, 12.0, 18.0),
    "lug:bolt@bolt_shank_at_spacer": axis_z(0.0, 18.0, 30.0),
}


@pytest.fixture(scope="module")
def lug(tmp_path_factory):
    folder = tmp_path_factory.mktemp("lug")
    (folder / "topology_lug.json").write_text(json.dumps(lug_model(), ensure_ascii=False),
                                              encoding="utf-8")
    return zr.load_model(folder)


def lug_results(model, edge_id, records=LUG_RECORDS, joint=("race_ball", (0.0, 0.0, 15.0))):
    sweep = one_joint_sweep((1.0, 0.0, 0.0), at=joint[1], node_id=joint[0], body="plate_body")
    ctx = bp.Context(model=model, records=records, sweep=sweep, measure="m",
                     stops={"low": 0}, roots={"plate_body": "plate_datum"},
                     study_topology="lug")
    return [r for r in bp.edge_results(ctx, "lug", edge_id)]


def test_the_lugs_parts_are_each_held_by_their_own_shape(lug):
    """Read before any deviation: the bushing by its press; the race clamped
    between the flange and the straight bushing and located by the bolt; the
    bolt at two places, the pin of both bushings (two supports, 2026-12-02);
    the race's seat and pilot being the race's and the bolt's fit in the
    straight bushing the bolt's, the straight bushing is left with its own fit
    in the plate, no shape. So nothing but the clamp holds the straight bushing
    along the bolt, and the race's clamp has one floating face (2026-12-09):
    the flange's face keeps its freedoms, the straight bushing's keeps none."""
    topology = lug.topologies["lug"]
    holds = bp.holdings(topology, bp.body_graph(topology, "plate_body"), "plate_datum")
    assert {part: (h.shape.id if h.shape else h.flag) for part, h in holds.items()} == {
        "bushing": "press", "race": "clamped_one_floating", "bolt": "two_supports",
        "spacer": "no_shape"}
    assert {m: k for _, _, m, k in holds["race"].members} == {
        "race_flange_seat": zr.SEAT_KEEPS, "race_clamp_seat": (), "race_on_bolt": zr.PILOT_KEEPS}
    assert {m for _, _, m, _ in holds["bolt"].members} == {"bolt_in_bushing", "bolt_in_spacer"}
    assert {m for _, _, m, _ in holds["spacer"].members} == {"spacer_fit"}
    assert bp.two_support_shafts(topology, holds) == {"bolt": {
        "bolt_in_bushing": ["bushing_bore", "plate_bore"],
        "bolt_in_spacer": ["spacer_bore", "plate_spacer_bore"]}}
    supports = bp.two_support_map(lug, topology, holds)
    assert supports == {"bolt_in_bushing": "bolt", "bolt_in_spacer": "bolt",
                        "lug:bushing@bushing_bore": "bolt", "lug:plate@plate_bore": "bolt",
                        "lug:spacer@spacer_bore": "bolt", "lug:plate@plate_spacer_bore": "bolt"}


def test_a_race_on_its_bolt_moves_on_the_bolt_by_the_two_shifts_its_clamp_leaves(lug):
    """``race_on_bolt``: the fit holds the race, so the race's end moves (by the
    inverse of the pin's deviation) and the bolt does not; the clamp holds its
    tilts, so the ball moves by the shift across the bolt alone."""
    (r,) = lug_results(lug, "race_on_bolt")
    assert (r.status, r.moving, r.sign) == ("derived", "race_bore", -1)
    g = r.stops["low"].gradient
    assert g["shift_1"] == pytest.approx(-1.0) and g["shift_2"] == pytest.approx(0.0)
    (held,) = r.held
    assert (held["part"], held["shape"], held["keeps"]) == ("race", "clamped_one_floating",
                                                            ["shift_1", "shift_2"])
    assert {m["member"]: m["moved"] for m in held["members"]} == {
        "race_flange_seat": False, "race_clamp_seat": False, "race_on_bolt": True}
    assert bp.qualifier(r) == "first_order"
    assert any("the fit holds race" in n for n in r.as_dict()["notes"])


def test_a_fit_at_one_support_turns_the_bolt_about_the_other(lug):
    """``bolt_in_bushing``: the bolt's point at the bushing (its bore's middle,
    z = 6) moves within half the clearance, 0.02; its point at the straight
    bushing (z = 24) stays. The ball on the race at z = 15 is halfway along the
    18 between them, so it moves half as far: 0.01 -- where the fit's own tube
    over its 12 would have tipped the bolt by its clearance over 12."""
    (r,) = lug_results(lug, "bolt_in_bushing")
    assert (r.status, r.zone.rule, r.zone.zone.kind) == ("derived", "support_shift", "disk")
    assert r.zone.zone.radius == pytest.approx(0.02)
    g = r.stops["low"].gradient
    assert g["shift_1"] == pytest.approx(0.5) and g["shift_2"] == pytest.approx(0.0)
    assert r.stops["low"].worst_case == pytest.approx(0.01)
    bolt = next(h for h in r.held if h["part"] == "bolt")
    assert bolt["shape"] == "two_supports" and bolt["span"] == pytest.approx(18.0)
    assert bolt["supports"] == [pytest.approx([0.0, 0.0, 6.0]), pytest.approx([0.0, 0.0, 24.0])]
    assert {m["member"]: m["moved"] for m in bolt["members"]} == {
        "bolt_in_bushing": True, "bolt_in_spacer": False}


def test_a_joint_overhung_past_a_support_moves_by_the_lever_of_the_overhang(lug):
    """A joint on the bolt itself at z = -3, half a span outside the bushing's
    support: at fraction -0.5 of the span, it moves 1.5 times the bushing's
    point. (The race does not: it is clamped, and reads the bolt midway between
    its two faces.)"""
    (r,) = lug_results(lug, "bolt_in_bushing", joint=("bolt_shank_at_race", (0.0, 0.0, -3.0)))
    assert r.stops["low"].gradient["shift_1"] == pytest.approx(1.5)
    assert r.stops["low"].worst_case == pytest.approx(0.03)


def test_a_support_with_no_frame_stops_the_row_naming_what_is_not_bound(lug):
    records = {k: v for k, v in LUG_RECORDS.items()
               if k not in ("lug:spacer@spacer_bore", "lug:plate@plate_spacer_bore")}
    (r,) = lug_results(lug, "bolt_in_bushing", records)
    assert (r.status, r.reason) == ("gap", "unframed_support")
    assert "spacer_bore, plate_spacer_bore are not bound" in r.detail


#: A joint on the race off its bolt, read along the bolt: the flange's tilt
#: about the face's own diameter moves it by its arm, 9, and the face's shift
#: by one.
OFF_BOLT_JOINT = ("race_ball", (9.0, 0.0, 15.0))


def test_a_clamp_with_one_floating_face_follows_the_held_one(lug):
    """2026-12-09 (``ISSUE_20261202_a_clamped_race_whose_flange_moves_stops_because_its_far_face_floats.md``,
    option 1). The flange's thickness moves the face the race is clamped on and
    not the other. The flange is pressed into the plate and the straight
    bushing (the spacer) is held by its transition fit alone, so the flange's
    face wins: the race takes its normal shift and both tilts, keeps its place
    across the bolt, and the spacer slides along the bolt with it."""
    sweep = one_joint_sweep((0.0, 0.0, 1.0), at=OFF_BOLT_JOINT[1], node_id=OFF_BOLT_JOINT[0],
                            body="plate_body")
    ctx = bp.Context(model=lug, records=LUG_RECORDS, sweep=sweep, measure="m",
                     stops={"low": 0}, roots={"plate_body": "plate_datum"}, study_topology="lug")
    (r,) = bp.edge_results(ctx, "lug", "flange")
    assert (r.status, r.zone.rule, r.zone.zone.kind) == ("derived", "plus_minus", "slab")
    race = next(h for h in r.held if h["part"] == "race")
    assert race["shape"] == "clamped_one_floating"
    assert {m["member"]: m["moved"] for m in race["members"]} == {
        "race_flange_seat": True, "race_clamp_seat": False, "race_on_bolt": False}
    assert race["follows"]["part"] == "spacer" and race["follows"]["face"] == "race_clamp_seat"
    # The face's tilt about its second axis (Y) moves the joint along Z by -9 per
    # radian, its shift by 1 per mm; the slab's round footprint is R 6.
    g = r.stops["low"].gradient
    assert g["shift_n"] == pytest.approx(1.0) and g["tilt_2"] == pytest.approx(-9.0)
    assert g["tilt_1"] == pytest.approx(0.0, abs=1e-12)
    assert r.stops["low"].worst_case == pytest.approx(0.05 * 9.0 / 6.0)
    # What the spacer does: it slides along the bolt by the race's motion there,
    # and nothing else.
    topology = lug.topologies["lug"]
    graph = bp.body_graph(topology, "plate_body")
    face = LUG_RECORDS["lug:bushing@race_flange_seat"]
    frame = zr._frame(face)
    motion = bp.propagate(topology, graph, "plate_datum", topology.edge("flange"),
                          "race_flange_seat", "bushing_plate_seat",
                          bp.freedom_twists("plane", frame), ctx.frame_of(topology))
    for node_id in ("spacer_od", "spacer_bore"):
        shift = motion.by_node[node_id]["shift_n"]
        assert shift.theta == (0.0, 0.0, 0.0)
        assert shift.d == pytest.approx((0.0, 0.0, 1.0))
        assert motion.by_node[node_id]["tilt_1"].d == pytest.approx((0.0, 0.0, 0.0))


def test_a_floating_clamp_brute_forced_is_the_closed_form(lug):
    """The same row, by a physical reading sampled over the zone: the race's
    clamped face lies on the moved flange face (its normal shift and two tilts)
    and its bore stays on the bolt, so a point of the race at ``p`` moves along
    the bolt by ``shift_n + (tilt x (p - c))_z`` about the bore's centre ``c``.
    The largest over 20 000 deviations of the slab (``|shift_n| + 6 ||tilt||
    <= 0.05``, boundary-weighted) reaches the closed form from below."""
    import random
    sweep = one_joint_sweep((0.0, 0.0, 1.0), at=OFF_BOLT_JOINT[1], node_id=OFF_BOLT_JOINT[0],
                            body="plate_body")
    ctx = bp.Context(model=lug, records=LUG_RECORDS, sweep=sweep, measure="m",
                     stops={"low": 0}, roots={"plate_body": "plate_datum"}, study_topology="lug")
    (r,) = bp.edge_results(ctx, "lug", "flange")
    rng = random.Random(1209)
    best = 0.0
    p, c = OFF_BOLT_JOINT[1], (0.0, 0.0, 15.0)
    for _ in range(20000):
        share = rng.random() ** 0.25
        angle = rng.uniform(0.0, 2 * math.pi)
        shift = (1.0 - share) * 0.05 * rng.choice((-1.0, 1.0))
        tilt = share * 0.05 / 6.0
        t1, t2 = tilt * math.cos(angle), tilt * math.sin(angle)
        theta = (t1, t2, 0.0)          # about the face's first (X) and second (Y)
        arm = tuple(p[i] - c[i] for i in range(3))
        along = shift + (theta[0] * arm[1] - theta[1] * arm[0])
        best = max(best, along)
    closed = r.stops["low"].worst_case
    assert best <= closed + 1e-12
    assert best == pytest.approx(closed, rel=2e-3)


def test_a_clamp_whose_two_faces_are_both_held_stops_naming_both(tmp_path):
    """With the spacer pressed into the plate too, both faces are held along the
    bolt by something other than the race: which gives way is no rule here, and
    the flange's thickness, moving one face and not the other, still stops."""
    data = lug_model()
    for edge in data["edges"]:
        if edge["id"] == "spacer_fit":
            edge["interface"] = "press_fit"
    (tmp_path / "topology_lug.json").write_text(json.dumps(data, ensure_ascii=False),
                                                encoding="utf-8")
    model = zr.load_model(tmp_path)
    topology = model.topologies["lug"]
    holds = bp.holdings(topology, bp.body_graph(topology, "plate_body"), "plate_datum")
    assert holds["spacer"].shape.id == "press" and holds["race"].shape.id == "clamped"
    (r,) = lug_results(model, "flange")
    assert (r.status, r.reason) == ("gap", "faces_disagree")
    assert "race_flange_seat on bushing and seat race_clamp_seat on spacer" in r.detail


def test_a_press_fit_carries_its_bore_in_every_freedom(lug):
    """The plate bore's position moves the pressed bushing with it whole (the
    press holds everything). The bore carries one support of the bolt, so its
    zone is its shift alone, 0.1; the bolt turns about its other support and
    the ball, halfway, moves 0.05."""
    (r,) = lug_results(lug, "bore_pos")
    assert (r.status, r.zone.rule, r.zone.zone) == ("derived", "support_shift", fd.Disk(0.1))
    bushing = next(h for h in r.held if h["part"] == "bushing")
    assert bushing["shape"] == "press" and [m["moved"] for m in bushing["members"]] == [True]
    assert next(h for h in r.held if h["part"] == "bolt")["shape"] == "two_supports"
    assert r.stops["low"].worst_case == pytest.approx(0.05)


def test_a_far_bore_located_from_the_near_one_moves_with_its_shift(tmp_path):
    """The model's own lugs: the straight bushing's bore is positioned to the
    flanged bushing's (215735-A, ⌖ Ø0.03 to G), so it follows the near bore's
    shift and the bolt moves across whole: the ball moves the full 0.1. (The
    bushing's seat is dimensioned from its bore too, as the model's is.)"""
    model = lug_model()
    for e in model["edges"]:
        if e["id"] in ("spacer_bore_pos", "datum_to_seat"):
            e["from"] = "plate_bore"
    (tmp_path / "topology_lug.json").write_text(json.dumps(model), encoding="utf-8")
    (r,) = lug_results(zr.load_model(tmp_path), "bore_pos")
    assert r.status == "derived" and r.stops["low"].worst_case == pytest.approx(0.1)


def clocking_model():
    """The compound lever, its arm clocked by a cross-bore through its boss --
    two holes on one line through the pilot's axis -- positioned from the boss:
    the pitch arm's clocking holes on the blade root."""
    model = lever_model(True)
    for e in model["edges"]:
        if e["id"] == "boss_to_clocking":
            e["dimension"] = band("boss_to_clocking", 0.015, "2X Ø 6.35 ±0.01 with ⌖ Ø0.03 A B")
    return model


CLOCKING_RECORDS = dict(RECORDS)
CLOCKING_RECORDS["lev:arm@arm_clocking"] = {
    "class": "cylinder", "origin": [0.0, 0.0, 2.0], "direction": list(Y),
    "in_plane": [list(Z), list(X)], "source": "bound", "occurrence": {"which": "only"},
    "size": {"radius": 3.175, "length": 40.0, "ends": [[0.0, -20.0, 2.0], [0.0, 20.0, 2.0]],
             "piece_lengths": [3.0, 3.0], "piece_gaps": [34.0]}}


def slide_model():
    """A slider in a ground's two guide rings: a fit between two bodies, which is
    the joint itself (the plate's slide in the gas-spring mount)."""
    nodes = [node("ground_datum", "ground"),
             node("ring_bore", "ground", size=size("rb", 20.0, 20.0, 20.04)),
             node("slider_datum", "slider"),
             node("slider_od", "slider", size=size("so", 20.0, 19.97, 19.99))]
    edges = [structural("datum_to_rings", "ground", "ground_datum", "ring_bore"),
             structural("datum_to_od", "slider", "slider_datum", "slider_od"),
             fit("slide", "cylindrical_slide", "ring_bore", "slider_od")]
    return {"schema": "joby.tolerance_stack/topology/v0", "id": "sld", "title": "slide",
            "units": "mm", "parts": [{"id": p, "name": p} for p in ("ground", "slider")],
            "bodies": [{"id": "base", "name": "base", "kind": "body", "parts": ["ground"]},
                       {"id": "plate", "name": "plate", "kind": "body", "parts": ["slider"]}],
            "nodes": nodes, "edges": edges}


SLIDE_RECORDS = {
    "sld:ground@ground_datum": face_z(-20.0, 30.0),
    "sld:ground@ring_bore": {**axis_z(0.0, 0.0, 60.0, 10.0),
                             "size": {"radius": 10.0, "length": 60.0,
                                      "ends": [[0.0, 0.0, 0.0], [0.0, 0.0, 60.0]],
                                      "piece_lengths": [6.0, 6.0], "piece_gaps": [48.0]}},
    "sld:slider@slider_datum": face_z(130.0, 30.0),
    "sld:slider@slider_od": axis_z(0.0, -10.0, 120.0, 10.0),
}


def test_a_fit_between_two_bodies_moves_the_joint_on_its_body_and_nothing_else(tmp_path):
    """The rings' middles at z = 3 and 57 (54 apart), each within half the 0.07
    clearance; the slider's joint point, a parameter of the joint itself, at
    z = 100 -- fraction s = 97 / 54 along the span, overhung. It moves by
    ``(|1 - s| + |s|) x 0.035`` across the axis. The mount's end is not on the
    slider's body, so it is the slider's end that moves (until 2026-12-02 the
    distance rule moved the end it could not see, and nothing on the body)."""
    (tmp_path / "topology_sld.json").write_text(json.dumps(slide_model()), encoding="utf-8")
    model = zr.load_model(tmp_path)
    sweep = one_joint_sweep((0.0, 1.0, 0.0), at=(0.0, 0.0, 100.0), node_id="slider_od",
                            body="plate")
    ctx = bp.Context(model=model, records=SLIDE_RECORDS, sweep=sweep, measure="m",
                     stops={"low": 0}, roots={"plate": "slider_datum"}, study_topology="sld")
    (r,) = bp.edge_results(ctx, "sld", "slide")
    assert (r.status, r.zone.zone.kind, r.moving, r.sign) == ("derived", "axis_two_points",
                                                              "slider_od", 1)
    s = (100.0 - 3.0) / 54.0
    assert r.stops["low"].worst_case == pytest.approx((abs(1 - s) + abs(s)) * 0.035)
    assert r.held == []


def test_a_feature_that_holds_its_own_part_turns_the_part_by_its_inverse(tmp_path):
    """The clocking holes' middles are at y = -18.5 and +18.5, 37 apart, each
    within 0.015 of nominal: the line through them turns about the seat's
    normal by at most 0.03 / 37. The holes are the arm's pattern member -- the
    fasteners put them where they are -- so the arm turns by the inverse, about
    where the pilot's axis crosses the seat (the origin), and the ball at
    x = 100 moves sideways by 100 times the turn."""
    (tmp_path / "topology_lev.json").write_text(json.dumps(clocking_model()), encoding="utf-8")
    model = zr.load_model(tmp_path)
    ctx = bp.Context(model=model, records=CLOCKING_RECORDS, sweep=one_joint_sweep((0.0, 1.0, 0.0)),
                     measure="m", stops={"low": 0}, roots={"frame": "ground_datum"},
                     study_topology="lev")
    (r,) = bp.edge_results(ctx, "lev", "boss_to_clocking")
    assert (r.status, r.zone.rule, r.zone.zone.kind) == ("derived", "two_supports",
                                                         "axis_two_points")
    assert r.zone.zone.span == pytest.approx(37.0)
    assert r.stops["low"].worst_case == pytest.approx(100.0 * 0.03 / 37.0)
    (held,) = r.held
    assert (held["part"], held["role"], held["keeps"]) == ("arm", "pattern", ["turn_n"])
    assert held["origin"] == pytest.approx([0.0, 0.0, 0.0])
    assert any("the feature is how arm is held" in n for n in r.as_dict()["notes"])


def bolted_clocking_model():
    """The clocking joint as the end-stop model authors it: the arm's holes
    (``arm_holes``) and the ground's (``ground_holes``) on the same line, two
    bolts through both -- one part with a pattern fit in each part's holes --
    and the joint edge between the holes beside them."""
    model = lever_model(True)
    model["parts"].append({"id": "bolts", "name": "bolts"})
    model["bodies"][0]["parts"].append("bolts")
    drop = {"arm_clocking", "datum_to_clocking", "boss_to_clocking"}
    model["nodes"] = [n for n in model["nodes"] if n["id"] not in drop] + [
        node("arm_holes", "arm", size=size("ah", 6.35, 6.34, 6.36)),
        node("ground_holes", "ground", size=size("gh", 6.35, 6.35, 6.365)),
        node("shank_at_arm", "bolts", size=size("ba", 6.33, 6.32, 6.33)),
        node("shank_at_ground", "bolts", size=size("bg", 6.33, 6.32, 6.33))]
    model["edges"] = [e for e in model["edges"] if e["id"] not in drop] + [
        structural("boss_to_holes", "arm", "arm_boss", "arm_holes"),
        structural("datum_to_ground_holes", "ground", "ground_datum", "ground_holes"),
        structural("bolts_between", "bolts", "shank_at_ground", "shank_at_arm"),
        fit("arm_clearance", "fastener_pattern", "shank_at_arm", "arm_holes"),
        fit("ground_clearance", "fastener_pattern", "shank_at_ground", "ground_holes"),
        fit("holes_on_holes", "fastener_pattern", "ground_holes", "arm_holes")]
    return model


def bolted_records(*sides):
    records = dict(RECORDS)
    for side in sides:
        records[f"lev:{side}@{side}_holes"] = CLOCKING_RECORDS["lev:arm@arm_clocking"]
    return records


def bolted_results(tmp_path, records, edge_id):
    (tmp_path / "topology_lev.json").write_text(json.dumps(bolted_clocking_model()),
                                                encoding="utf-8")
    model = zr.load_model(tmp_path)
    ctx = bp.Context(model=model, records=records, sweep=one_joint_sweep((0.0, 1.0, 0.0)),
                     measure="m", stops={"low": 0}, roots={"frame": "ground_datum"},
                     study_topology="lev")
    return bp.edge_results(ctx, "lev", edge_id)


def test_bolts_held_by_a_pattern_on_each_part_carry_the_arms_clearance_to_its_turn(tmp_path):
    """The bolts are a pattern fit in the arm's holes and another in the
    ground's: a part held by two patterns on two parts. The arm's clearance
    (hole max 6.36 less shank min 6.32: 0.04, half 0.02 at each of the holes 37
    apart) turns the arm about the pilot's axis as the holes' own position does,
    the ball at x = 100 moving 100 * 0.04 / 37; the bolts stay with the ground."""
    (r,) = bolted_results(tmp_path, bolted_records("arm"), "arm_clearance")
    assert (r.status, r.zone.rule) == ("derived", "two_supports"), (r.reason, r.detail)
    assert r.stops["low"].worst_case == pytest.approx(100.0 * 0.04 / 37.0)
    assert r.stops["low"].gradient["tilt_1"] == pytest.approx(-100.0)
    assert {h["shape"] for h in r.held} == {"seat_pilot_pattern", "two_patterns"}
    bolts = next(h for h in r.held if h["part"] == "bolts")
    assert bolts["stays_with"] == ["ground"]


def test_a_side_of_the_bolts_without_a_zone_contributes_nothing(tmp_path):
    """The ground's holes carry no pieces here, so its clearance has no zone: a
    gap, no term -- and the arm's row is the same whether it is there or not."""
    (ground,) = bolted_results(tmp_path, bolted_records("arm"), "ground_clearance")
    assert ground.status == "gap" and ground.reason == "no_pattern_radius"
    (arm,) = bolted_results(tmp_path, bolted_records("arm"), "arm_clearance")
    assert arm.stops["low"].worst_case == pytest.approx(100.0 * 0.04 / 37.0)


def test_the_bolts_clearance_in_the_nearer_holes_turns_the_far_part_through_the_joint_they_carry(
        tmp_path):
    """With the ground's holes framed too, its clearance (hole max 6.365 less
    shank min 6.32: 0.045, half at each of the holes 37 apart) shifts the bolts
    in the ground's holes, and the arm, whose holes the same bolts pass through,
    follows them through the clocking joint they carry (2026-12-11, option 1 of
    ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md):
    the ball at x = 100 moves 100 * 0.045 / 37. Until then it was a gap."""
    records = bolted_records("arm", "ground")
    (ground,) = bolted_results(tmp_path, records, "ground_clearance")
    assert ground.status == "derived", (ground.reason, ground.detail)
    assert ground.stops["low"].worst_case == pytest.approx(100.0 * 0.045 / 37.0)
    bolts = next(h for h in ground.held if h["part"] == "bolts")
    assert (bolts["rides"], bolts["carries"]) == (["ground"], ["arm"])
    arm = next(h for h in ground.held if h["part"] == "arm")
    assert arm["carried_by"] == ["bolts"] and arm["keeps"] == ["turn_n"]
    (arm_row,) = bolted_results(tmp_path, records, "arm_clearance")
    assert arm_row.status == "derived"


def test_a_bolts_bend_between_its_two_places_turns_the_far_part(tmp_path):
    """The bolts' straightness from the ground's holes to the arm's (a rate of
    0.003 per unit length, read on an indicator, over the 3 each pair of pieces
    spans): each bolt bows on its own within half the band, 0.0045, so the line
    through the arm's two places (37 apart) turns the arm about the pilot by up
    to 0.009 / 37, and the ball at x = 100 moves 100 times that. Until
    2026-12-11 the bend moved the bolts' other end and reached nothing."""
    model = bolted_clocking_model()
    for e in model["edges"]:
        if e["id"] == "bolts_between":
            e["per_length"] = {"characteristic": "straightness", "rate": 0.003,
                               "reading": "indicator",
                               "source_ref": {**cite(".0030"), "kind": "spec"}}
    (tmp_path / "topology_lev.json").write_text(json.dumps(model), encoding="utf-8")
    records = bolted_records("arm", "ground")
    for side in ("arm", "ground"):
        records[f"lev:bolts@shank_at_{side}"] = CLOCKING_RECORDS["lev:arm@arm_clocking"]
    ctx = bp.Context(model=zr.load_model(tmp_path), records=records,
                     sweep=one_joint_sweep((0.0, 1.0, 0.0)), measure="m", stops={"low": 0},
                     roots={"frame": "ground_datum"}, study_topology="lev")
    (r,) = bp.edge_results(ctx, "lev", "bolts_between")
    assert (r.status, r.zone.rule, r.moving, r.sign) == ("derived", "two_supports",
                                                         "shank_at_arm", 1), (r.reason, r.detail)
    assert r.stops["low"].worst_case == pytest.approx(100.0 * 0.009 / 37.0)
    arm = next(h for h in r.held if h["part"] == "arm")
    assert arm["carried_by"] == ["bolts"]


def test_bolts_with_a_pilot_on_one_side_are_still_refused(tmp_path):
    """Not the two-patterns shape: a pilot (here, the ground's fit read as a pin
    in a bore) beside a pattern leaves the bolts in no shape, and the arm's
    clearance stays an unresolved loop."""
    model = bolted_clocking_model()
    for e in model["edges"]:
        if e["id"] == "ground_clearance":
            e["interface"] = "pin_in_bore"
    (tmp_path / "topology_lev.json").write_text(json.dumps(model), encoding="utf-8")
    ctx = bp.Context(model=zr.load_model(tmp_path), records=bolted_records("arm"),
                     sweep=one_joint_sweep((0.0, 1.0, 0.0)), measure="m",
                     stops={"low": 0}, roots={"frame": "ground_datum"}, study_topology="lev")
    (r,) = bp.edge_results(ctx, "lev", "arm_clearance")
    assert (r.status, r.reason) == ("gap", "unresolved_loop")


# --------------------------------------------------------------------------- #
# A stop: two faces of two bodies touching across a ring                      #
# --------------------------------------------------------------------------- #


# --------------------------------------------------------------------------- #
# A joint drawn as a line through two supports (2026-12-11)                   #
# --------------------------------------------------------------------------- #

#: Where the hinge is: a blade on two bearings in a hub, its axis along X at
#: z = 30, the outboard support at x = 100 and the inboard at x = 40.
HINGE_OUT, HINGE_IN, HINGE_Z = 100.0, 40.0, 30.0


def hinge_model():
    """The blade root as v2 draws it since 2026-12-11: no joint node, two
    radial fits between the hub's two bores and the blade's two seats. Each
    bore is placed by one callout from datum A (the hub's face, normal Z) and
    datum B (the hub's axis, Z), written as an edge from each; both hang from
    the hub's back face, the base's root. The blade's root is its boss."""
    callout = "Ø 20.000 +0.020/0.000 with ⌖ Ø0.10 A B"
    nodes = [node("hub_back", "hub"), node("hub_axis", "hub"), node("hub_face", "hub"),
             node("hub_bore_out", "hub", size=size("hbo", 20.0, 20.0, 20.02)),
             node("hub_bore_in", "hub", size=size("hbi", 20.0, 20.0, 20.02)),
             node("blade_boss", "blade"),
             node("blade_seat_out", "blade", fit_role="pin", size=size("bso", 20.0, 19.98, 19.99)),
             node("blade_seat_in", "blade", fit_role="pin", size=size("bsi", 20.0, 19.98, 19.99))]
    edges = [structural("back_to_face", "hub", "hub_back", "hub_face",
                        band("back_to_face", 0.1, "10.00 ±0.10")),
             structural("back_to_axis", "hub", "hub_back", "hub_axis"),
             structural("face_to_out", "hub", "hub_face", "hub_bore_out",
                        band("face_to_out", 0.05, callout)),
             structural("axis_to_out", "hub", "hub_axis", "hub_bore_out",
                        band("axis_to_out", 0.05, callout)),
             structural("face_to_in", "hub", "hub_face", "hub_bore_in",
                        band("face_to_in", 0.05, callout)),
             structural("axis_to_in", "hub", "hub_axis", "hub_bore_in",
                        band("axis_to_in", 0.05, callout)),
             structural("boss_to_out", "blade", "blade_boss", "blade_seat_out",
                        band("boss_to_out", 0.04, "⌖ Ø0.08 A B")),
             structural("boss_to_in", "blade", "blade_boss", "blade_seat_in"),
             fit("out_fit", "pin_in_bore", "blade_seat_out", "hub_bore_out"),
             fit("in_fit", "pin_in_bore", "blade_seat_in", "hub_bore_in")]
    return {"schema": "joby.tolerance_stack/topology/v0", "id": "hng", "title": "hinge",
            "units": "mm", "parts": [{"id": p, "name": p} for p in ("hub", "blade")],
            "bodies": [{"id": "base", "name": "base", "kind": "body", "parts": ["hub"]},
                       {"id": "blade", "name": "blade", "kind": "body", "parts": ["blade"]}],
            "nodes": nodes, "edges": edges}


def axis_x(x, r=10.0, length=10.0):
    return {"class": "cylinder", "origin": [x, 0.0, HINGE_Z], "direction": list(X),
            "in_plane": [list(Y), list(Z)], "source": "bound", "occurrence": {"which": "only"},
            "size": {"radius": r, "length": length,
                     "ends": [[x - length / 2, 0.0, HINGE_Z], [x + length / 2, 0.0, HINGE_Z]],
                     "piece_lengths": [length]}}


HINGE_RECORDS = {
    "hng:hub@hub_back": face_z(-10.0, 120.0),
    "hng:hub@hub_axis": axis_z(0.0, -20.0, 0.0, 50.0),
    "hng:hub@hub_face": face_z(0.0, 120.0),
    "hng:hub@hub_bore_out": axis_x(HINGE_OUT), "hng:hub@hub_bore_in": axis_x(HINGE_IN),
    "hng:blade@blade_boss": axis_x(10.0, 8.0),
    "hng:blade@blade_seat_out": axis_x(HINGE_OUT), "hng:blade@blade_seat_in": axis_x(HINGE_IN),
}


def hinge_sweep(on_base, on_blade, at_x):
    """A hinge joint between ``base`` and ``blade`` whose node (``hinge_node``)
    the model does not draw, at x = ``at_x`` on the axis: the measure per unit
    of each coordinate of its base-side point and its blade-side point."""
    labels_a = tuple(f"hinge.point_a[{k}]" for k in range(3))
    labels_b = tuple(f"hinge.point_b[{k}]" for k in range(3))
    at = (at_x, 0.0, HINGE_Z)
    joints = {
        "hinge.point_a": bp.JointParameter("hinge", "point_a", "point", labels_a, "base",
                                           "hinge_node", "hng", at),
        "hinge.point_b": bp.JointParameter("hinge", "point_b", "point", labels_b, "blade",
                                           "hinge_node", "hng", at)}
    jacobian = [[s, s] for s in tuple(on_base) + tuple(on_blade)]
    return bp.SweepGeometry(
        path=Path("synthetic"), run_id="synthetic", parameters=labels_a + labels_b,
        jacobian={"m": jacobian}, measure_values={"m": (0.0, 1.0)}, joints=joints,
        bodies=("base", "blade"), links={},
        to_model={b: bp.BodyMap(b, IDENTITY, (0.0, 0.0, 0.0), 0.0, ()) for b in ("base", "blade")},
        world=[])


def hinge_results(tmp_path, edge_id, sweep, records=HINGE_RECORDS):
    (tmp_path / "topology_hng.json").write_text(json.dumps(hinge_model(), ensure_ascii=False),
                                                encoding="utf-8")
    ctx = bp.Context(model=zr.load_model(tmp_path), records=records, sweep=sweep, measure="m",
                     stops={"low": 0}, roots={"base": "hub_back", "blade": "blade_boss"},
                     study_topology="hng")
    return ctx, bp.edge_results(ctx, "hng", edge_id)


def test_a_joint_the_model_draws_as_two_fits_is_the_line_through_their_supports(tmp_path):
    """No node is the hinge; its two fits between the same two bodies are its
    supports, and the line through their points is its axis on both sides --
    x = 100 and x = 40, 60 apart, along X."""
    ctx, _ = hinge_results(tmp_path, "out_fit", hinge_sweep((0, 1, 0), (0, 0, 0), 70.0))
    line = ctx.joint_lines(ctx.model.topologies["hng"])["hinge"]
    assert isinstance(line, bp.JointLine)
    assert line.fits == ("out_fit", "in_fit")
    assert line.carriers == {"base": ("hub_bore_out", "hub_bore_in"),
                             "blade": ("blade_seat_out", "blade_seat_in")}
    assert line.points == ((HINGE_OUT, 0.0, HINGE_Z), (HINGE_IN, 0.0, HINGE_Z))
    assert line.span == pytest.approx(60.0) and line.n == pytest.approx((-1.0, 0.0, 0.0))
    assert ctx.supports()["out_fit"] == "the hinge joint"


def test_a_bearing_fits_play_moves_the_hinge_on_the_blade_through_the_line(tmp_path):
    """The outboard fit's clearance (bore max 20.02 less seat min 19.98: 0.04)
    is one support's shift, a disk of 0.02 (``support_shift``); the blade-side
    point at x = 70, halfway along the 60 from x = 100 to x = 40, moves half of
    the outboard point's shift. Option (a) of
    ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md:
    the slide's reading, once per bearing."""
    _, (r,) = hinge_results(tmp_path, "out_fit", hinge_sweep((0, 0, 0), (0, 1, 0), 70.0))
    assert (r.status, r.zone.rule, r.zone.zone.kind) == ("derived", "support_shift", "disk")
    assert r.zone.zone.radius == pytest.approx(0.02)
    assert r.stops["low"].worst_case == pytest.approx(0.5 * 0.02)
    # Overhung past the outboard support (x = 130), the point moves 1.5 times.
    _, (r,) = hinge_results(tmp_path, "out_fit", hinge_sweep((0, 0, 0), (0, 1, 0), 130.0))
    assert r.stops["low"].worst_case == pytest.approx(1.5 * 0.02)


def test_a_bore_placed_from_two_datums_moves_in_the_freedoms_each_datum_places(tmp_path):
    """Each hub bore is ⌖ Ø0.10 A B, written as an edge from A (the face,
    normal Z) and one from B (the axis, Z): a support's shift, a disk of 0.05
    (the bore carries the hinge's support). A places the bore along Z, B across
    it (along Y). The hinge's base-side point at x = 70 sits halfway along the
    line, so a measure that reads its Y moves by half of B's 0.05 and not at
    all by A's, and one that reads its Z the other way round."""
    reads_y, reads_z = hinge_sweep((0, 1, 0), (0, 0, 0), 70.0), hinge_sweep((0, 0, 1), (0, 0, 0), 70.0)
    for edge_id, along_y, along_z in (("axis_to_out", 0.025, 0.0), ("face_to_out", 0.0, 0.025),
                                      ("axis_to_in", 0.025, 0.0), ("face_to_in", 0.0, 0.025)):
        _, (ry,) = hinge_results(tmp_path, edge_id, reads_y)
        _, (rz,) = hinge_results(tmp_path, edge_id, reads_z)
        assert (ry.zone.rule, ry.moving, ry.sign) == ("support_shift", edge_id.split("_to_")[1]
                                                      .replace("out", "hub_bore_out")
                                                      .replace("in", "hub_bore_in"), 1), edge_id
        assert ry.stops["low"].worst_case == pytest.approx(along_y), edge_id
        assert rz.stops["low"].worst_case == pytest.approx(along_z), edge_id


def test_a_datum_that_moves_carries_the_bores_it_places_in_its_own_freedoms(tmp_path):
    """The face A sits 10.00 ±0.10 above the hub's back face. Its shift moves
    both bores along Z by the same 0.1 (A places them along its normal), so the
    hinge's point moves 0.1 along Z and nothing across: what A places follows
    A, what B places stays with B."""
    _, (rz,) = hinge_results(tmp_path, "back_to_face", hinge_sweep((0, 0, 1), (0, 0, 0), 70.0))
    assert rz.status == "derived", (rz.reason, rz.detail)
    assert rz.stops["low"].worst_case == pytest.approx(0.1)
    assert {h["feature"] for h in rz.held if h.get("shape") == "datum_placed"} == {
        "hub_bore_out", "hub_bore_in"}
    _, (ry,) = hinge_results(tmp_path, "back_to_face", hinge_sweep((0, 1, 0), (0, 0, 0), 70.0))
    assert ry.stops["low"].worst_case == pytest.approx(0.0)


def test_a_datums_share_drops_what_leaves_the_datum_where_it_is():
    """``datum_share``: a twist of an axis datum about its own axis places
    nothing (a clocking is a third datum's); a plane's slide in itself places
    nothing; and the two shares of a feature's own twist from a plane and an
    axis along its normal add back to it, less its turn about its own axis."""
    axis = fd.Frame((0.0, 0.0, 0.0), Z, X, Y)
    plane_ = fd.Frame((0.0, 0.0, 0.0), Z, X, Y)
    bore = fd.Frame((100.0, 0.0, 30.0), X, Y, Z)
    spin = bp.Twist((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 1.0))
    share = bp.datum_share(spin, axis, "cylinder", bore, of_datum=True)
    assert share.d == pytest.approx((0.0, 0.0, 0.0)) and share.theta == pytest.approx((0.0, 0.0, 0.0))
    slide = bp.Twist((0.0, 0.0, 0.0), (1.0, 2.0, 0.0), (0.0, 0.0, 0.0))
    share = bp.datum_share(slide, plane_, "plane", bore, of_datum=True)
    assert share.d == pytest.approx((0.0, 0.0, 0.0))
    t = bp.Twist(bore.origin, (0.3, -0.2, 0.7), (0.5, 0.1, -0.4))
    a = bp.datum_share(t, plane_, "plane", bore)
    b = bp.datum_share(t, axis, "cylinder", bore)
    assert bp._add(a.d, b.d) == pytest.approx(t.d)
    assert bp._add(a.theta, b.theta) == pytest.approx((0.0, 0.1, -0.4))
    assert bp.datum_share(t, axis, "sphere", bore) is None


def test_a_support_with_no_frame_on_the_posed_occurrence_stops_the_row_that_moves_it(tmp_path):
    """The inboard support framed on no occurrence the sweep poses (the
    blade's inboard race bound on another blade's mesh): the line cannot be
    drawn, and a deviation that moves one of its carriers says so."""
    records = dict(HINGE_RECORDS)
    for token in ("hng:hub@hub_bore_in", "hng:blade@blade_seat_in"):
        records[token] = {**records[token], "occurrence": {"which": None}}
    ctx, (r,) = hinge_results(tmp_path, "out_fit", hinge_sweep((0, 0, 0), (0, 1, 0), 70.0),
                              records)
    assert (r.status, r.reason) == ("gap", "unframed_support")
    assert "in_fit" in r.detail and "hinge" in r.detail
    assert ctx.joint_lines(ctx.model.topologies["hng"])["hinge"].startswith("unframed:")


def test_a_fit_that_holds_another_part_on_the_root_part_moves_that_part_not_the_root(tmp_path):
    """The compound lever's pilot (boss Ø 8.00 / 7.98 in a bore of 8.00 / 8.02:
    0.04 loose) is the arm's, and the root's part is the ground. Its play moves
    the arm across the pilot's axis by half the clearance, held in tilt by the
    seat -- the ball at x = 100 moves 0.02 sideways. Until 2026-12-11 the root
    part, the pilot's other end, stopped the row (``held_by_the_feature``):
    ISSUE_20261209_the_locating_boss_framed_on_blade_1_stops_as_held_by_the_feature.md."""
    model = lever_model(True)
    for n in model["nodes"]:
        if n["id"] == "arm_boss":
            n["size"] = size("ab", 8.0, 7.98, 8.0)
        if n["id"] == "ground_pilot_bore":
            n["size"] = size("gpb", 8.0, 8.0, 8.02)
    (tmp_path / "topology_lev.json").write_text(json.dumps(model), encoding="utf-8")
    records = dict(RECORDS)
    records["lev:arm@arm_boss"] = {**RECORDS["lev:ground@ground_pilot_bore"]}
    ctx = bp.Context(model=zr.load_model(tmp_path), records=records,
                     sweep=one_joint_sweep((0.0, 1.0, 0.0)), measure="m", stops={"low": 0},
                     roots={"frame": "ground_datum"}, study_topology="lev")
    (r,) = bp.edge_results(ctx, "lev", "arm_pilot")
    assert r.status == "derived", (r.reason, r.detail)
    assert r.stops["low"].worst_case == pytest.approx(0.02)
    (held,) = r.held
    assert (held["part"], held["shape"]) == ("arm", "seat_pilot_pattern")


def stop_model():
    """A mount (the base) with a stop face, its slide's rings and a shoulder; a
    plate whose body rides the rings and carries two heads: the lower seated
    and piloted on the body, the upper seated on the lower and piloted on the
    body and clocked to it by a fastener pattern. The feather stop is the mount's face against the lower head's (one
    node, a face of each); the low stop is the upper head's step closing a gap
    to the mount's shoulder -- the end-stop model's two contacts."""
    nodes = [node("mount_datum", "mount"), node("stop", "mount", "lower"),
             node("mount_rings", "mount"), node("cover_shoulder", "mount"),
             node("body_datum", "body"), node("body_od", "body"),
             node("body_seat", "body", "lower"), node("body_boss", "body"),
             node("lower_bore", "lower"), node("heads_seat", "lower", "upper"),
             node("upper_bore", "upper"), node("step", "upper"),
             node("upper_clocking", "upper", "body", interface="fastener_pattern"),
             node("loose_a", "loose"), node("loose_b", "loose")]
    edges = [structural("stop_height", "mount", "mount_datum", "stop",
                        band("stop_height", 0.1, "50.00 ±0.10")),
             structural("rings_pos", "mount", "mount_datum", "mount_rings"),
             structural("shoulder_height", "mount", "mount_datum", "cover_shoulder",
                        band("shoulder_height", 0.05, "120.00 ±0.05")),
             structural("body_od_pos", "body", "body_datum", "body_od"),
             structural("body_seat_pos", "body", "body_datum", "body_seat"),
             structural("body_boss_pos", "body", "body_datum", "body_boss"),
             fit("lower_pilot", "pin_in_bore", "body_boss", "lower_bore"),
             fit("upper_pilot", "pin_in_bore", "body_boss", "upper_bore"),
             structural("lower_seat_flat", "lower", "stop", "body_seat",
                        band("lower_seat_flat", 0.025, "0.00 ±0.025")),
             structural("lower_bore_to_stop", "lower", "lower_bore", "stop"),
             structural("lower_thickness", "lower", "stop", "heads_seat"),
             structural("upper_thickness", "upper", "heads_seat", "step"),
             structural("upper_bore_to_step", "upper", "upper_bore", "step"),
             structural("body_datum_to_clocking", "body", "body_datum", "upper_clocking"),
             structural("upper_clocking_to_step", "upper", "upper_clocking", "step"),
             structural("loose_length", "loose", "loose_a", "loose_b",
                        band("loose_length", 0.1, "5.00 ±0.10")),
             fit("travel", "clearance", "step", "cover_shoulder")]
    parts = ["mount", "body", "lower", "upper", "loose"]
    return {"schema": "joby.tolerance_stack/topology/v0", "id": "stp", "title": "stop",
            "units": "mm", "parts": [{"id": p, "name": p} for p in parts],
            "bodies": [{"id": "base", "name": "base", "kind": "body", "parts": ["mount"]},
                       {"id": "plate", "name": "plate", "kind": "body",
                        "parts": ["body", "lower", "upper", "loose"]}],
            "nodes": nodes, "edges": edges}


def ring_z(z, outer, inner, down=False):
    out = face_z(z, outer)
    out["size"] = {"round": True, "outer_radius": outer, "inner_radius": inner,
                   "half_extents": [outer, outer]}
    if down:
        out["direction"] = [0.0, 0.0, -1.0]
        out["in_plane"] = [list(Y), list(X)]
    return out


STOP_RECORDS = {
    "stp:mount@mount_datum": ring_z(0.0, 40.0, 0.0), "stp:mount@stop": ring_z(50.0, 30.0, 20.0),
    "stp:mount@mount_rings": axis_z(0.0, 20.0, 40.0, 15.0),
    "stp:mount@cover_shoulder": ring_z(120.0, 28.0, 22.0, down=True),
    "stp:body@body_datum": ring_z(40.0, 40.0, 0.0, down=True),
    "stp:body@body_od": axis_z(0.0, 40.0, 100.0, 15.0),
    "stp:body@body_seat": ring_z(50.0, 24.0, 16.0),
    "stp:lower@body_seat": ring_z(50.0, 26.0, 15.0, down=True),
    "stp:lower@stop": ring_z(50.0, 26.0, 15.0, down=True),
    "stp:body@body_boss": axis_z(0.0, 50.0, 60.0, 14.0),
    "stp:lower@lower_bore": axis_z(0.0, 50.0, 53.0, 14.0),
    "stp:lower@heads_seat": ring_z(53.0, 27.0, 15.0),
    "stp:upper@heads_seat": ring_z(53.0, 25.0, 15.0, down=True),
    "stp:upper@upper_bore": axis_z(0.0, 53.0, 56.0, 14.0),
    "stp:upper@step": ring_z(56.0, 25.0, 21.0),
    "stp:loose@loose_a": ring_z(200.0, 5.0, 0.0), "stp:loose@loose_b": ring_z(205.0, 5.0, 0.0),
}

#: The driver's sensitivity at the low stop (point 0, the plate 64 up the
#: slide) and at the feather stop (point 1, the as-modelled pose).
G_DRIVER = (-2.0, -1.5)


def stop_sweep():
    def joint(name, attribute, kind, body, node_id, value):
        labels = tuple(f"{name}.{attribute}[{k}]" for k in range(3))
        return bp.JointParameter(name, attribute, kind, labels, body, node_id, "stp", value)

    joints = {}
    for j in (joint("plate_slide", "point_a", "point", "base", "mount_rings", (0.0, 0.0, 30.0)),
              joint("plate_slide", "axis_a", "direction", "base", "mount_rings", Z),
              joint("plate_slide", "u_a", "direction", "base", "mount_rings", X),
              joint("plate_slide", "w_a", "direction", "base", "mount_rings", Y),
              joint("plate_slide", "point_b", "point", "plate", "body_od", (0.0, 0.0, 30.0)),
              joint("plate_slide", "u_b", "direction", "plate", "body_od", X),
              joint("plate_slide", "w_b", "direction", "plate", "body_od", Y),
              joint("actuator", "point_a", "point", "base", "mount_datum", (0.0, 0.0, 0.0)),
              joint("actuator", "point_b", "point", "plate", "body_datum", (0.0, 0.0, 0.0)),
              joint("actuator", "axis_a", "direction", "base", "mount_datum", Z)):
        joints[j.name] = j
    parameters = [label for j in joints.values() for label in j.labels] + ["actuator.value"]
    jacobian = {"m": [[0.0, 0.0] for _ in parameters[:-1]] + [list(G_DRIVER)]}
    still = {"rotvec": [0.0, 0.0, 0.0], "translation": [0.0, 0.0, 0.0]}
    world = [{"poses": {"base": still, "plate": {"rotvec": [0.0, 0.0, 0.0],
                                                  "translation": [0.0, 0.0, 64.0]}}},
             {"poses": {"base": still, "plate": still}}]
    return bp.SweepGeometry(
        path=Path("synthetic"), run_id="synthetic", parameters=tuple(parameters),
        jacobian=jacobian, measure_values={"m": (-7.0, 72.0)}, joints=joints,
        bodies=("base", "plate"), links={},
        to_model={b: bp.BodyMap(b, IDENTITY, (0.0, 0.0, 0.0), 0.0, ()) for b in ("base", "plate")},
        world=world)


@pytest.fixture(scope="module")
def stop_ctx(tmp_path_factory):
    folder = tmp_path_factory.mktemp("stp")
    (folder / "topology_stp.json").write_text(json.dumps(stop_model(), ensure_ascii=False),
                                              encoding="utf-8")
    model = zr.load_model(folder)
    sweep = stop_sweep()
    drive = bp.drive_of(sweep)
    topology = model.topologies["stp"]
    bodies = (drive.base, drive.plate)
    contacts = {"minus7": bp._contact(model, topology, "minus7", ("closes", "travel"),
                                      STOP_RECORDS, bodies),
                "plus72": bp._contact(model, topology, "plus72", ("crossing", "stop"),
                                      STOP_RECORDS, bodies)}
    return bp.Context(model=model, records=STOP_RECORDS, sweep=sweep, measure="m",
                      stops={"minus7": 0, "plus72": 1},
                      roots={"base": "mount_datum", "plate": "body_datum"},
                      study_topology="stp", drive=drive, contacts=contacts)


def test_the_sweeps_driver_and_its_slide_are_read_off_its_parameters(stop_ctx):
    assert stop_ctx.drive == bp.Drive("actuator", "actuator.value", "base", "plate",
                                      "plate_slide")
    low, feather = stop_ctx.contacts["minus7"], stop_ctx.contacts["plus72"]
    assert (low.base_node, low.plate_node, low.radius, low.inner_radius) == \
        ("cover_shoulder", "step", 25.0, 22.0)
    assert low.approach == pytest.approx(Z)
    assert (feather.base_node, feather.plate_node, feather.radius, feather.inner_radius) == \
        ("stop", "stop", 26.0, 20.0)
    assert feather.approach == pytest.approx((0.0, 0.0, -1.0))


def test_a_stop_faces_shift_moves_the_driver_by_the_shift_at_its_own_stop(stop_ctx):
    """The mount's face, ±0.1 over a radius of 30, meeting the lower head
    across a ring of 26: at the feather stop the plate follows the face by its
    shift, 0.1 x 1.5 = 0.15 (its tilt reaches only 0.1 / 30 x 26 x 1.5 = 0.13).
    The low stop's faces are the shoulder and the step, which the face moves
    neither of: nothing there."""
    (r,) = bp.edge_results(stop_ctx, "stp", "stop_height")
    assert r.status == "derived" and bp.qualifier(r) == "first_order"
    assert "actuator.value" in r.moves
    feather = r.stops["plus72"]
    assert feather.worst_case == pytest.approx(0.15)
    assert (feather.translation_part, feather.tilt_part) == (pytest.approx(0.15), 0.0)
    assert abs(feather.contact["measure_change"]) == pytest.approx(0.15)
    assert abs(feather.contact["driver_change"]) == pytest.approx(0.1)
    assert r.stops["minus7"].worst_case == 0.0 and r.stops["minus7"].contact is None


def test_a_tilt_the_faces_share_through_the_slide_closes_by_its_shift_alone(stop_ctx):
    """A seat under the mount tilting the stop face and the rings together:
    the rings re-pose the plate by the same tilt, so the two faces stay
    parallel and the ring closes by nothing; the seat's shift closes it by
    the shift."""
    topology = stop_ctx.model.topologies["stp"]
    seat = fd.Frame((0.0, 0.0, 10.0), Z, X, Y)
    twists = bp.freedom_twists("plane", seat)
    motion = bp.Motion(moving="stop", sign=1,
                       by_node={"stop": dict(twists), "mount_rings": dict(twists)})
    cols = bp.contact_columns(stop_ctx, topology, "base", motion, list(twists),
                              stop_ctx.contacts["plus72"], 1)
    assert cols.touches
    assert cols.closure == pytest.approx({"shift_n": -1.0, "tilt_1": 0.0, "tilt_2": 0.0},
                                         abs=1e-12)
    assert all(t == pytest.approx((0.0, 0.0), abs=1e-12) for t in cols.tilt.values())
    assert cols.k == pytest.approx(1.5)


def test_a_face_tilted_against_the_slide_meets_first_at_the_rings_outer_rim(stop_ctx):
    """The rings tilting alone (an orientation of 0.04 over a radius of 20):
    the plate tilts with them against the still stop face, and the ring of 26
    closes first at its rim, by 0.02 / 20 x 26 = 0.026 mm: 0.039 of measure at
    1.5 per mm. The rim point that governs is 26 from the centre, square to the
    tilt."""
    topology = stop_ctx.model.topologies["stp"]
    rings = fd.Frame((0.0, 0.0, 30.0), Z, X, Y)
    twists = {f: t for f, t in bp.freedom_twists("plane", rings).items() if f != "shift_n"}
    motion = bp.Motion(moving="mount_rings", sign=1, by_node={"mount_rings": dict(twists)})
    contact = stop_ctx.contacts["plus72"]
    cols = bp.contact_columns(stop_ctx, topology, "base", motion, list(twists), contact, 1)
    assert cols.closure == pytest.approx({"tilt_1": 0.0, "tilt_2": 0.0}, abs=1e-12)
    assert math.hypot(*cols.tilt["tilt_1"]) == pytest.approx(1.0)
    zone = fd.Orientation(0.04, fd.Footprint.round(20.0))
    out = bp._contact_stop_result(zone, {}, cols, contact, 1, 72.0, [])
    assert out.worst_case == pytest.approx(0.02 / 20.0 * 26.0 * 1.5)
    assert abs(out.contact["measure_change"]) == pytest.approx(out.worst_case)
    p = out.contact["governs"]
    arm = [p[i] - contact.centre[i] for i in range(3)]
    assert math.hypot(*arm) == pytest.approx(26.0)
    tilt = [out.worst_deviation["tilt_1"], out.worst_deviation["tilt_2"]]
    assert arm[0] * tilt[0] + arm[1] * tilt[1] == pytest.approx(0.0, abs=1e-9)


def test_a_head_held_by_the_bounded_face_carries_the_head_seated_on_it(stop_ctx):
    """The lower head's seat face ±0.025 from its stop face: the face is how
    the head is held, so the head moves by the inverse -- and the upper head,
    seated on the lower and piloted on the body, follows by its seat. The
    feather stop moves by 0.025 x 1.5; the low stop's step by 0.025 x 2 (the
    upper head's tilt over the step's 25 reaches only 0.025 / 26 x 25 x 2)."""
    (r,) = bp.edge_results(stop_ctx, "stp", "lower_seat_flat")
    assert r.status == "derived", r.detail
    assert r.stops["plus72"].worst_case == pytest.approx(0.025 * 1.5)
    assert r.stops["minus7"].worst_case == pytest.approx(0.025 * 2.0)
    parts = {h["part"] for h in r.held}
    assert {"lower", "upper"} <= parts


def test_a_stop_row_that_slides_the_plate_past_first_order_says_so():
    """The driver's travel along the sweep's own path has its own threshold:
    0.5 mm, read off linkage's re-solve of the stop rows."""
    def row(driver_change):
        s = stop({"shift_n": 0.1}, 0.0)
        s.contact = {"driver_change": driver_change}
        return s
    assert bp._first_order_notes([row(-0.5)]) == ()
    (note,) = bp._first_order_notes([row(-0.6)])
    assert "slides the plate 0.6 mm" in note


def test_a_feature_no_path_reaches_from_its_bodys_root_is_unreached(stop_ctx):
    (r,) = bp.edge_results(stop_ctx, "stp", "loose_length")
    assert (r.status, r.reason) == ("gap", "unreached")
    assert "loose_b" in r.detail and "body_datum" in r.detail


def test_a_stops_contact_is_read_off_the_end_stop_studys_axial_stacks():
    """The model's own study: the feather stop crosses from the mount to the
    lower head at their shared face; the low stop's last chain closes the
    travel between the stops, the cover's shoulder against the upper head's
    step. The rings are read where the faces' frames say."""
    model = zr.load_model(TOPOLOGIES)
    v2 = model.topologies["vpa_end_stop_v2"]
    faces = {("gas_spring_mount_213668_002", "endstop_feather_contact"):
                 ring_z(210.86, 28.48, 24.72),
             ("piston_head_lower_214699_002", "endstop_feather_contact"):
                 ring_z(210.84, 27.44, 21.0, down=True),
             ("piston_cover_214958_002", "piston_cover_end_stop_shoulder"):
                 ring_z(284.35, 27.49, 25.9, down=True),
             ("piston_head_upper_214698_002", "piston_head_upper_step_face"):
                 ring_z(219.88, 27.39, 24.89)}
    records = {model.token(v2.id, part, n): rec for (part, n), rec in faces.items()}
    drive = bp.Drive("actuator", "actuator.value", "base", "pitch_plate", "plate_slide")
    contacts, gaps = bp.stop_contacts(model, STUDY, records, drive)
    assert gaps == {}
    feather, low = contacts["plus72"], contacts["minus7"]
    assert (feather.source, feather.interface, feather.radius, feather.inner_radius) == \
        ("crossing", "endstop_feather_contact", 27.44, 24.72)
    assert (low.source, low.interface, low.base_node, low.plate_node, low.radius) == \
        ("closes", "travel_between_end_stops", "piston_cover_end_stop_shoulder",
         "piston_head_upper_step_face", 27.39)
    del records[model.token(v2.id, "piston_cover_214958_002", "piston_cover_end_stop_shoulder")]
    contacts, gaps = bp.stop_contacts(model, STUDY, records, drive)
    assert set(contacts) == {"plus72"} and "no frame" in gaps["minus7"]


def stop(worst_deviation, travel):
    out = bp.StopResult(index=0, measure_value=0.0, gradient={}, worst_case=1.0,
                        rss_half_range=1.0, worst_deviation=worst_deviation,
                        translation_part=0.0, tilt_part=1.0)
    out.travel = travel
    out.tilt = math.hypot(*[v for f, v in worst_deviation.items() if f in fd.ROTATION_FREEDOMS])
    return out


def test_past_first_order_is_the_joints_travel_and_the_note_prints_the_tilts_magnitude():
    """Decision 11 of the 2026-12-02 review: the joint's travel, not the
    feature's tilt, and the tilt's magnitude, never its largest component
    (0.3 and 0.4 print as 0.5)."""
    tilted = {"shift_1": 0.0, "tilt_1": 0.3, "tilt_2": 0.4}
    assert bp._first_order_notes([stop(tilted, bp.FIRST_ORDER_TRAVEL * 0.99)]) == ()
    (note,) = bp._first_order_notes([stop(tilted, bp.FIRST_ORDER_TRAVEL * 1.01)])
    assert "its tilt 0.5 rad" in note and "past first order" in note


def test_a_derived_row_says_what_kind_of_answer_it_is(lug):
    """One word per derived row from one vocabulary: held, locates no joint,
    past first order, or a first-order number."""
    (r,) = lug_results(lug, "race_on_bolt")
    assert bp.qualifier(r) == "first_order"
    r.stops["low"].travel = bp.FIRST_ORDER_TRAVEL * 2
    assert bp.qualifier(r) == "past_first_order"
    r.moves = ()
    assert bp.qualifier(r) == "locates_no_joint"
    (press,) = lug_results(lug, "bushing_press")
    assert bp.qualifier(press) == "held"
    assert bp.DERIVED_QUALIFIERS == ("held", "locates_no_joint", "past_first_order", "first_order")
    gap = bp.EdgeResult(topology_id="lug", edge="x", zone=r.zone, status="gap", reason="no_body")
    assert bp.qualifier(gap) is None


# --------------------------------------------------------------------------- #
# A link is its length                                                        #
# --------------------------------------------------------------------------- #


def link_sweep(s_len):
    param = bp.JointParameter("rod", "length", "length", ("rod.length",), None, None, "lev",
                              (100.0,))
    return one_joint_sweep((0.0, 0.0, 0.0), extra=[("rod.length", param, [[s_len, s_len]])])


def test_a_links_length_is_read_from_its_two_ends():
    """B moves along the line A -> B: the length grows one for one. Across the
    line, or by a tilt about A, it does not grow at all (to first order)."""
    sweep = link_sweep(2.5)
    a, b = (0.0, 0.0, 0.0), (0.0, 60.0, 80.0)                     # length 100, u = (0, .6, .8)
    moved = {"along": bp.Twist(b, (0.0, 0.6, 0.8), (0.0, 0.0, 0.0)),
             "across": bp.Twist(b, (1.0, 0.0, 0.0), (0.0, 0.0, 0.0)),
             "tilt": bp.Twist(a, (0.0, 0.0, 0.0), (1.0, 0.0, 0.0))}
    g = bp.link_gradient(sweep, "m", 0, "rod", a, b, moved, list(moved))
    assert g["along"] == pytest.approx(2.5)
    assert g["across"] == pytest.approx(0.0)
    assert g["tilt"] == pytest.approx(0.0)


def test_a_balls_play_enters_along_the_links_line_with_its_ends_sign():
    sweep = link_sweep(2.0)
    line = (0.0, 0.0, 10.0)
    at_b = bp.ball_gradient(sweep, "m", 0, "rod", line, at_b=True)
    at_a = bp.ball_gradient(sweep, "m", 0, "rod", line, at_b=False)
    assert at_b == pytest.approx({"shift_1": 0.0, "shift_2": 0.0, "shift_n": 2.0})
    assert at_a == pytest.approx({"shift_1": 0.0, "shift_2": 0.0, "shift_n": -2.0})
    assert fd.Ball(0.01).worst_case(at_b) == pytest.approx(0.02)


def test_a_body_maps_rotation_comes_back_from_a_rotation_vector():
    quarter = bp.rotation_from_rotvec((0.0, 0.0, math.pi / 2))
    assert quarter[0] == pytest.approx((0.0, -1.0, 0.0))
    assert quarter[1] == pytest.approx((1.0, 0.0, 0.0))


# --------------------------------------------------------------------------- #
# [real] the sweep                                                            #
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="module")
def real_sweep():
    if not SWEEP.is_file():
        pytest.skip(f"[real] no sweep at {SWEEP}")
    return bp.load_sweep_geometry(SWEEP)


@pytest.fixture(scope="module")
def real_stops(real_sweep):
    targets = {s["id"]: s["target"] for s in json.loads(STUDY.read_text(encoding="utf-8"))["stops"]}
    return bp.stop_points(real_sweep, "blade_pitch", targets)


RIGID_TOLERANCE = 1e-9
DEGREES_PER_RADIAN = 180.0 / math.pi
#: The one rigid motion per body that the measure is referenced to, and what it
#: is worth: blade pitch is the blade's turn about the assembly X axis read
#: against the base, so turning every base joint about X turns the blade with
#: them (+1 degree per degree) and turning every blade joint about X turns the
#: blade back (-1). Every other motion of every body is worth nothing.
REFERENCED = {("base", "turn_x"): DEGREES_PER_RADIAN, ("blade", "turn_x"): -DEGREES_PER_RADIAN}


@pytest.mark.parametrize("body", ["base", "pitch_plate", "blade"])
def test_real_a_rigid_motion_of_every_joint_of_a_body_changes_pitch_only_where_the_measure_is_referenced(
        real_sweep, real_stops, body):
    """[real] Per body, at both stops: the sweep's sensitivities times one rigid
    motion of all the body's joints sum to zero within float noise -- the root
    does not matter -- except the turn the measure is referenced to."""
    for stop, index in real_stops.items():
        residuals = bp.rigid_motion_residuals(real_sweep, "blade_pitch", body, index)
        for motion, value in residuals.items():
            expected = REFERENCED.get((body, motion), 0.0)
            assert value == pytest.approx(expected, abs=RIGID_TOLERANCE), (body, stop, motion)


def test_real_the_body_maps_are_read_off_the_sweep_and_the_blades_is_its_as_modelled_pitch(
        real_sweep):
    """[real] The base and the plate are written in the as-modelled frame; the
    blade at 0 degrees pitch, so its map is a turn about X by the as-modelled
    pitch (72 degrees, the sweep's reference configuration)."""
    for body in ("base", "pitch_plate"):
        m = real_sweep.to_model[body]
        for row, expected in zip(m.rotation, IDENTITY):
            assert row == pytest.approx(expected, abs=1e-12)
        assert m.translation == pytest.approx((0.0, 0.0, 0.0), abs=1e-9)
    blade = real_sweep.to_model["blade"]
    angle = math.degrees(math.atan2(blade.rotation[2][1], blade.rotation[1][1]))
    # The reference configuration is the sweep point where the blade's pose is
    # the identity; its pitch is the map's angle (72.0006, not a typed 72).
    (reference,) = [i for i, p in enumerate(real_sweep.world)
                    if max(abs(c) for c in p["poses"]["blade"]["rotvec"]) < 1e-6]
    assert angle == pytest.approx(real_sweep.measure_values["blade_pitch"][reference], abs=1e-9)
    assert angle == pytest.approx(72.0, abs=1e-3)
    assert blade.rotation[0] == pytest.approx(X, abs=1e-12)
    assert all(m.residual < bp.FRAME_MAP_TOLERANCE for m in real_sweep.to_model.values())


# --------------------------------------------------------------------------- #
# [real] the hand-worked joint                                                #
# --------------------------------------------------------------------------- #

HAND_EDGE = "pitch_plate_link_flanged_bushing_height"
#: The review's hand arithmetic for the lug (``REVIEW_20261202_one_joint_by_hand.md``,
#: part 3b): its shift gradients, to the digits printed there. Since 2026-12-02
#: (``a_shaft_held_at_two_places_takes_its_axis_from_both``) the lug's bore is one
#: support of the bolt held at two places, so its zone is its shift alone -- a
#: disk of 0.1 -- and its tilt over its own 3.26 is not used: the worst case is
#: 0.1 times the shift gradient's norm, 0.1574 / 0.1542, where both zones at
#: once over that length gave 0.4250 / 0.4165.
HAND = {
    "minus7": {"shift_1": 0.238744, "shift_2": 1.555469, "worst_case": 0.157368},
    "plus72": {"shift_1": 0.399454, "shift_2": 1.489313, "worst_case": 0.154195},
}
MOUNT_EDGE = "tan_link_mount_height"


@pytest.fixture(scope="module")
def real_projection(tmp_path_factory, real_sweep):
    if not FRAMES.is_file():
        pytest.skip("[real] the main checkout's frames projection is absent")
    # Gitignored and shared by every worktree; the study this module pairs it
    # with is tracked, and its stamp names only its own directory. The first
    # cut beside each row is folded in the build from this tree (2026-12-04).
    stale = stale_reason(FRAMES, extra=("docs/topologies",))
    if stale:
        pytest.skip(f"[real] the frames projection was not built from this tree: {stale}")
    out = tmp_path_factory.mktemp("sensitivities")
    _, data = bfs.build(DATA, out, allow_older=True)
    return data


def _edge(data, edge_id):
    (row,) = [e for e in data["edges"] if e["edge"] == edge_id]
    return row


#: The rows ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md
#: and the three issues that hang on it named, each a gap on 2026-12-11 and
#: each derived since the_blade_root_is_a_line_through_its_two_bearings.
THE_HINGES_ROWS = (
    "hub_main_bearing_seat_face_to_blade1_outboard_bearing_bore",
    "hub_main_bearing_seat_face_to_blade1_inboard_bearing_bore",
    "hub_main_bearing_bore_to_blade1_outboard_bearing_bore",
    "hub_main_bearing_bore_to_blade1_inboard_bearing_bore",
    "hub_main_bearing_seat_face_to_top_bearing_flange", "hub_top_flange_to_top_deck",
    "hub_tan_link_mount_seat_to_top_deck",
    "blade_root_outboard_seat_in_bearing_bore", "blade_root_inboard_race_on_outer_raceway",
    "hub_boss_in_tan_link_mount_pilot", "blade_root_boss_in_pitch_arm_bore",
    "blade_root_clocking_fastener_clearance", "blade_outboard_bearing_od_to_bore",
    "pitch_arm_clocking_bolt_shank_root_to_arm",
)


@needs_real
def test_real_the_blade_hinge_is_the_line_through_its_two_bearings(real_projection):
    """v2 draws no hinge node: the line runs through the KP52BFS428 inner
    ring's bore and the 212475-003 race's outside, about 70.8 apart along the
    blade's axis; and every row that waited on it derives, the hub's datum rows
    through the per-datum reading."""
    line = real_projection["joint_lines"]["blade_hinge"]
    assert line["fits"] == ["blade_root_outboard_seat_in_bearing_bore",
                            "blade_root_inboard_race_on_outer_raceway"]
    assert line["framed_by"] == ["blade_outboard_bearing_bore",
                                 "blade_inboard_bearing_outer_race_od"]
    assert line["span"] == pytest.approx(70.83, abs=0.05)
    assert abs(line["direction"][0]) == pytest.approx(1.0, abs=1e-6)
    assert real_projection["roots"]["blade"] == "blade_root_pitch_arm_locating_boss"
    for edge_id in THE_HINGES_ROWS:
        row = _edge(real_projection, edge_id)
        assert row["status"] == "derived", (edge_id, row.get("reason"), row.get("detail"))
    # The hub's axial chain moves the line: its 103.35 reaches pitch at both stops.
    chain = _edge(real_projection, "hub_main_bearing_seat_face_to_top_bearing_flange")
    (result,) = chain["results"]
    assert result["qualifier"] == "first_order"
    assert any(l["parameter"].startswith("blade_hinge.") for l in result["stops"]["minus7"]["levers"])


#: The mount's fastener pattern on the hub: derived as a quiet 0.000 from
#: 2026-12-11 until 2026-12-12, when a pattern held only in its clocking became
#: a gap naming its datum.
MOUNT_CLOCKING = "hub_main_bearing_bore_to_tan_link_mount_fasteners"


@needs_real
def test_real_the_mounts_clocking_row_is_a_gap_naming_datum_c(real_projection):
    """[real] Hand case 3 of ``two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap``:
    the rule table reads 212966-006's ⌖ Ø0.10Ⓜ A B C as a tube on one hole, and
    the propagation says why that tube reaches nothing: the mount is held on
    the hub by a seat, a pilot and the pattern, so the pattern holds only its
    clocking, from datum C, which v2 does not draw."""
    model = zr.load_model(TOPOLOGIES)
    records = bp.choose_records(json.loads(FRAMES.read_text(encoding="utf-8")))
    (z,) = [r for r in zr.edge_zones(model, "vpa_end_stop_v2", MOUNT_CLOCKING, records)
            if r.status != "no_zone"]
    assert (z.status, z.rule, z.zone.kind, z.zone.freedoms) ==         ("zone", "position", "axis_tube", ("shift_1", "shift_2", "tilt_1", "tilt_2"))
    row = _edge(real_projection, MOUNT_CLOCKING)
    (r,) = row["results"]
    assert (row["status"], r["status"], r["reason"]) == ("gap", "gap", "no_rule")
    assert (r["rule"], r["zone"]["kind"], r["zone"]["diameter"]) ==         ("position", "axis_tube", pytest.approx(0.10))
    assert ("holds the 215175-001 tangential link mount on the propeller hub only in its "
            "clocking (a seat and a pilot hold the rest)") in r["detail"]
    assert ("⌖ Ø0.10Ⓜ A B C bounds that clocking from datum C, which the model does not "
            "draw") in r["detail"]


@needs_real
def test_real_the_lug_reaches_the_pitch_links_ball_value_by_value(real_projection):
    """[real] The hand-worked joint: ⌖ Ø0.2 A B C over Ø0.1 A on the plate's
    link lug, one support of the bolt held at two places: its shift alone,
    carried to ``pitch_link.point_a``. Value by value against the review's
    arithmetic, and the shift along -Z is the first cut's own coefficient.
    Skipped, never red, while the lug waits on its binding."""
    row = _edge(real_projection, HAND_EDGE)
    if row["status"] == "gap":
        pytest.skip(f"[real] the lug has no frame: {row.get('detail')}")
    (r,) = [r for r in row["results"] if r["status"] == "derived"]
    assert r["moves"] == ["pitch_link.point_a"]
    assert (r["rule"], r["zone"]["kind"], r["zone"]["radius"]) == \
        ("support_shift", "disk", pytest.approx(0.1))
    lever = r["stops"]["minus7"]["levers"][0]
    assert lever["arm"] == pytest.approx([7.17177, -0.20549, -0.00014], abs=1e-4)
    for stop, expected in HAND.items():
        got = r["stops"][stop]
        for f in ("shift_1", "shift_2"):
            assert got["gradient"][f] == pytest.approx(expected[f], abs=5e-6), (stop, f)
        assert got["worst_case"] == pytest.approx(expected["worst_case"], abs=5e-5), stop
    assert r["stops"]["minus7"]["gradient"]["shift_2"] == pytest.approx(
        row["first_cut"]["minus7"]["coefficient"], rel=1e-5)
    assert r["qualifier"] == row["qualifier"] == "first_order"


@needs_real
def test_real_the_mount_bore_reaches_the_tangential_links_ball(real_projection):
    """[real] ⌖ Ø0.2 A B on the mount's attachment bore, carried to
    ``tan_link.point_a``: the shift across the bore that lies along -Z is the
    first cut's own Z coefficient. Its numbers follow Jeff's binding (rebound
    2026-12-02, events 0178 and 0179), so they are not pinned here.

    Since 2026-12-02 (the_december_2_rulings_are_entered, the burndown's option
    A) the NAS1153E14D screw runs through the sealed bushing in this bore and
    the 214936-002 countersunk bushing in the mount's other cheek: a shaft held
    at two places by two parts, so the bore is one support and its position is
    that support's shift (``support_shift``, a ``disk`` of half the Ø0.2), no
    longer an ``axis_tube``. The disk does not say the screw cannot tilt: its
    axis is the line through the two supports' middles, one each side of the
    race's ball, so a support's shift tilts it by the shift over that span, and
    the propagation carries that tilt. What drops out is the bore's own tilt
    over its 3.4 mm length: a screw held at a second place, in the other
    cheek, does not follow it. The shift across the bore along -Z is the
    first cut's coefficient either way."""
    row = _edge(real_projection, MOUNT_EDGE)
    (r,) = [r for r in row["results"] if r["status"] == "derived"]
    assert (r["rule"], r["zone"]["kind"], r["moves"]) == ("support_shift", "disk",
                                                          ["tan_link.point_a"])
    assert r["zone"]["radius"] == pytest.approx(0.1)
    assert any("screw_nas1153e14d" in note for note in r.get("notes", ())), r.get("notes")
    cut = row["first_cut"]["minus7"]
    assert -r["stops"]["minus7"]["gradient"]["shift_2"] == pytest.approx(cut["coefficient"],
                                                                         rel=1e-5)


@needs_real
@pytest.mark.parametrize("edge_id", ["pitch_link_length", "tan_link_length"])
def test_real_a_links_length_is_the_first_cuts_coefficient(real_projection, edge_id):
    """[real] A band on a link's length: the derived gradient is the sweep's
    length sensitivity, which is what the first cut attached by hand."""
    row = _edge(real_projection, edge_id)
    (r,) = row["results"]
    for stop in ("minus7", "plus72"):
        assert r["stops"][stop]["gradient"]["shift_n"] == pytest.approx(
            row["first_cut"][stop]["coefficient"], rel=1e-12)


@needs_real
def test_real_every_edge_of_the_study_is_derived_or_a_gap_with_a_reason(real_projection):
    """[real] All the edges the study and its axial stacks name, each derived or
    a gap whose reason is a word the vocabularies know."""
    model = zr.load_model(TOPOLOGIES)
    assert len(real_projection["edges"]) == len(zr.study_edges(model, STUDY))
    for row in real_projection["edges"]:
        assert row["status"] in bp.RESULT_STATUSES
        if row["status"] == "gap":
            assert row["reason"] in bp.GAP_REASONS, row["edge"]
    summary = real_projection["summary"]
    assert sum(summary["by_status"].values()) == len(real_projection["edges"])
    assert summary["by_status"]["derived"] >= 11
    assert sum(summary["derived_by_qualifier"].values()) == summary["by_status"]["derived"]
    for row in real_projection["edges"]:
        assert (row.get("qualifier") in bp.DERIVED_QUALIFIERS) == (row["status"] == "derived")
    assert set(real_projection["rigid_motion"]) == {"base", "pitch_plate", "blade"}


@needs_real
def test_real_the_clocking_holes_turn_the_arm_one_degree_of_pitch_per_degree(real_projection):
    """[real] Item 6 of ``a_shaft_held_at_two_places_takes_its_axis_from_both``:
    the arm's clocking holes, one axis in two pieces, turn the arm about the
    pitch axis, and the turn reaches blade pitch through ``pitch_link.point_b``
    at a degree per degree -- what a rigid arm on the blade must give."""
    row = _edge(real_projection, "pitch_arm_bore_to_clocking_holes")
    # Only a frame waiting on a binding (live data Jeff alone moves) skips. Any
    # other gap is the model's, and fails: since 2026-12-02 the two NAS6304U10D
    # bolts are a part, and before the arm's clocking joint on the root was
    # authored beside their two fits (`pitch_arm_clocking_holes_on_blade_root`)
    # this row was an `unresolved_loop` and the test skipped it -- a red no run
    # could see (review of the_december_2_rulings_are_entered, 2026-12-03).
    if row["status"] == "gap" and row.get("reason") == "no_frame":
        pytest.skip(f"[real] the clocking holes have no frame: {row.get('detail')}")
    assert row["status"] == "derived", (row.get("reason"), row.get("detail"))
    (r,) = [r for r in row["results"] if r["status"] == "derived"]
    assert (r["rule"], r["zone"]["kind"], r["moves"]) == ("two_supports", "axis_two_points",
                                                          ["pitch_link.point_b"])
    for stop in ("minus7", "plus72"):
        g = r["stops"][stop]["gradient"]
        assert math.hypot(g["tilt_1"], g["tilt_2"]) == pytest.approx(DEGREES_PER_RADIAN, rel=1e-6)
        assert math.hypot(g["shift_1"], g["shift_2"]) == pytest.approx(0.0, abs=1e-9)


@needs_real
def test_real_the_arms_clocking_clearance_turns_the_arm_by_the_hand_figure(real_projection):
    """[real] The bolts held by a pattern on each of two parts: the arm's
    clearance row (0.0354, 0.0177 at each hole, span 66.81) is ±0.0354 / 66.81
    rad of pitch at both stops, 0.0304 deg (the issue's hand figure)."""
    row = _edge(real_projection, "pitch_arm_clocking_fastener_clearance")
    if row["status"] == "gap" and row.get("reason") in ("no_frame", "unframed_support"):
        pytest.skip(f"[real] the clocking holes have no frame: {row.get('detail')}")
    assert row["status"] == "derived", (row.get("reason"), row.get("detail"))
    (r,) = row["results"]
    for stop in ("minus7", "plus72"):
        assert r["stops"][stop]["worst_case"] == pytest.approx(
            0.0354 / 66.80764489999653 * DEGREES_PER_RADIAN, rel=1e-3)
    assert any(h.get("shape") == "two_patterns" for h in r["held_through"])


@needs_real
@pytest.mark.parametrize("edge_id", ["pitch_link_bolt_in_flanged_bushing",
                                     "tan_link_bolt_in_flanged_bushing"])
def test_real_a_lug_bolt_is_held_at_two_supports(real_projection, edge_id):
    """[real] Each lug bolt is the pin of the flanged bushing and the straight
    bushing: two supports, never a second pilot. Until the far wall is bound
    the row says which support has no frame; once it is, it is derived."""
    row = _edge(real_projection, edge_id)
    (r,) = row["results"]
    assert r["rule"] == "support_shift"
    if row["status"] == "gap":
        assert row["reason"] == "unframed_support", row["reason"]
    else:
        bolt = next(h for h in r["held_through"] if h["shape"] == "two_supports")
        assert bolt["span"] > 0


LUG_EDGE = "pitch_plate_link_flanged_bushing_height"


def assert_the_lug_is_waiting_or_derived(row):
    """The lug's edge is a ``no_frame`` gap until Jeff binds its bore in the
    annotator, and derived with finite numbers once he has. Either is a state of
    live data he alone moves, so the test holds both -- it used to hold only the
    first and went red on whichever branch next ran ``pytest -q`` after his click
    (``ISSUE_20261202_a_real_test_turns_the_suite_red_when_jeff_accepts_the_lug_
    binding``). The cue to move the lesson's hand case to the lug is the addendum
    on ``ISSUE_20261023_bind_the_pitch_plate_link_hole_in_the_annotator``, not a
    red here."""
    if row["status"] == "gap":
        assert row["reason"] == "no_frame", row["reason"]
    else:
        assert row["status"] == "derived", row["status"]
        for result in row["results"]:
            assert result["status"] == "derived"
            for stop in result["stops"].values():
                assert math.isfinite(stop["worst_case"])
    # The first cut's number is the study's, independent of the binding.
    assert row["first_cut"]["minus7"]["contribution"] == pytest.approx(0.15554689, abs=1e-6)


@needs_real
def test_real_the_lug_is_waiting_on_its_binding_or_derived(real_projection):
    """[real] The plate's link lug -- the handoff's joint to work by hand."""
    assert_the_lug_is_waiting_or_derived(_edge(real_projection, LUG_EDGE))


#: The stops' axial-stack rows the contact reaches, by the stop each moves:
#: the feather stack's two faces move both stops, the travel's only the low.
STOP_ROWS = {
    "gas_spring_mount_datum_a_to_end_stop": ("minus7", "plus72"),
    "gas_spring_mount_flange_to_end_stop": ("minus7",),
    "piston_cover_flange_to_end_stop": ("minus7",),
    "piston_head_lower_thickness": ("minus7",),
    "piston_head_upper_thickness": ("minus7",),
}

#: The stop rows whose callout is an orientation to a datum, not a slab: each
#: tilts its face across a round footprint, so the ring it meets moves by the
#: tilt at the ring's radius. Since 2026-12-11 the lower head's lower face cites
#: its own ∥ 0.05 A (handoff the_fresh_reads_sure_findings_are_entered_in_the_model).
STOP_TILT_ROWS = {
    "piston_head_lower_face_flatness": ("minus7", "plus72"),
}


@needs_real
def test_real_the_composed_study_covers_the_first_cut_and_folds_its_rows(real_projection):
    """[real] The study composed from the live feature layer
    (``kinematic.compose_at_stop``, review round 1 of
    ``the_study_is_composed_from_features_and_a_row_opens``): at every stop
    every edge the first cut has a row for is a composed row, the stop's worst
    case is the sum of its rows' and its RSS their quadrature, and its gaps'
    first-cut figure is the fold of theirs. Structural identities, no pinned
    counts."""
    import math
    from tolerance_stack import kinematic as kin
    study, _ = kin.load_kinematic_study(STUDY, DATA, TOPOLOGIES)
    for stop in study.stops:
        composed = kin.compose_at_stop(study, real_projection, stop.id)
        edges = {r.edge for r in composed.rows}
        cut = {e["edge"] for e in real_projection["edges"] if stop.id in e["first_cut"]}
        assert cut and cut <= edges, sorted(cut - edges)
        rows = [r.interval for r in composed.rows]
        assert composed.interval.worst_case_half == pytest.approx(
            math.fsum(i.worst_case_half for i in rows), abs=1e-12)
        assert composed.interval.rss_half == pytest.approx(
            math.sqrt(math.fsum(i.rss_half ** 2 for i in rows)), abs=1e-12)
        assert composed.gap_first_cut.worst_case_half == pytest.approx(
            math.fsum(abs(r.first_cut) for r in composed.gap_rows if r.first_cut), abs=1e-12)
        for r in composed.rows:
            assert r.kind in kin.COMPOSED_ROW_KINDS
            assert (r.kind == "gap") == (not r.parts), r.edge


@needs_real
def test_real_each_stop_row_moves_its_stops_contact_by_the_first_cuts_number(real_projection):
    """[real] The two contacts are read off the study (the feather face a node
    of both bodies, the low stop the travel it closes), and each axial-stack
    row the contact reaches moves its stop by exactly the first cut's
    contribution: every face is at least as wide as the ring it meets, so a
    slab's shift reaches further than its tilt. A row the first cut gives one
    stop moves only that one. A row whose callout is an orientation to a datum
    (STOP_TILT_ROWS) is no slab: it tilts across its round footprint, and the
    ring inside it moves by the first cut's number times the ring's radius over
    the footprint's -- equal to the first cut where the ring is at the edge of
    the face (+72), a little under it where the ring is inside (-7). The piston body's two rows (2026-12-09, handoff
    the_piston_body_is_held_in_the_end_stop_model) reach both contacts through
    the shoulder the top face places: their slab is on the top face, whose
    reach (19) is narrower than the ring it tilts, so the tilt governs -- the
    first cut's number times the ring's radius over that reach."""
    contacts = real_projection["contacts"]
    assert (contacts["plus72"]["source"], contacts["plus72"]["interface"]) == \
        ("crossing", "endstop_feather_contact")
    assert (contacts["minus7"]["source"], contacts["minus7"]["interface"]) == \
        ("closes", "travel_between_end_stops")
    for edge_id, moved in STOP_ROWS.items():
        row = _edge(real_projection, edge_id)
        if row["status"] == "gap":
            assert row["reason"] in bp.GAP_REASONS, edge_id
            continue
        (result,) = [r for r in row["results"] if r["status"] == "derived"]
        for stop in ("minus7", "plus72"):
            got = result["stops"][stop]
            if stop in moved:
                want = row["first_cut"][stop]["contribution"]
                assert got["worst_case"] == pytest.approx(want, rel=1e-9), (edge_id, stop)
                assert got["contact"]["stop"] == stop
                assert "actuator.value" in result["moves"]
            else:
                assert got["worst_case"] == 0.0, (edge_id, stop)
    for edge_id, moved in STOP_TILT_ROWS.items():
        row = _edge(real_projection, edge_id)
        (result,) = [r for r in row["results"] if r["status"] == "derived"]
        assert result["rule"] == "face_orientation", edge_id
        footprint = result["zone"]["footprint"]
        assert footprint["shape"] == "round", edge_id
        reach = footprint["half_1"]
        for stop in moved:
            got = result["stops"][stop]
            want = row["first_cut"][stop]["contribution"]
            radius = got["contact"]["radius"]
            assert radius <= reach * (1 + 1e-9), (edge_id, stop)
            assert got["contact"]["stop"] == stop
            assert got["worst_case"] == pytest.approx(got["tilt_part"], rel=1e-12)
            assert got["worst_case"] == pytest.approx(
                want * min(radius, reach) / reach, rel=1e-6), (edge_id, stop)
    for edge_id in ("piston_body_flange_seat_to_top", "piston_body_shoulder_to_top"):
        row = _edge(real_projection, edge_id)
        assert (row["status"], row["topology_id"]) == ("derived", "vpa_end_stop_v2"), edge_id
        (result,) = row["results"]
        reach = result["zone"]["footprint"]["half_1"]
        for stop in ("minus7", "plus72"):
            got = result["stops"][stop]
            want = row["first_cut"][stop]["contribution"]
            assert got["contact"]["radius"] > reach, (edge_id, stop)
            assert got["worst_case"] == pytest.approx(got["tilt_part"], rel=1e-12)
            assert got["worst_case"] == pytest.approx(
                want * got["contact"]["radius"] / reach, rel=1e-6), (edge_id, stop)


def _lug_row(status, reason=None, worst=1.0):
    result = {"status": status, "stops": {"minus7": {"worst_case": worst}}}
    return {"status": status, "reason": reason, "results": [result],
            "first_cut": {"minus7": {"contribution": 0.15554689}}}


def test_the_lug_check_holds_a_gap_and_a_derived_edge_and_nothing_else():
    assert_the_lug_is_waiting_or_derived(_lug_row("gap", "no_frame"))
    assert_the_lug_is_waiting_or_derived(_lug_row("derived"))
    for refused in (_lug_row("gap", "no_sweep"), _lug_row("derived", worst=math.nan),
                    _lug_row("derived", worst=math.inf), _lug_row("unknown")):
        with pytest.raises(AssertionError):
            assert_the_lug_is_waiting_or_derived(refused)
    moved = _lug_row("gap", "no_frame")
    moved["first_cut"]["minus7"]["contribution"] = 0.2
    with pytest.raises(AssertionError):
        assert_the_lug_is_waiting_or_derived(moved)


# --------------------------------------------------------------------------- #
# The rules the module is held to                                             #
# --------------------------------------------------------------------------- #


def test_body_propagation_combines_no_element_values_outside_fold():
    fields = element_value_fields()
    source = MODULE_PY.read_text(encoding="utf-8")
    assert combining_sites(source, fields) == ()
    planted = source + "\n\ndef planted(a, b):\n    return a.max - b.min\n"
    assert [s.function for s in combining_sites(planted, fields)] == ["planted"]


def test_the_doc_spells_the_propagation_gap_reasons():
    text = DOC.read_text(encoding="utf-8")
    anchor = "A propagation gap's reason is one of "
    at = text.index(anchor) + len(anchor)
    start = text.index("`", at)
    words = tuple(w.strip() for w in re.sub(
        r"\s+", " ", text[start + 1:text.index("`", start + 1)]).split("|"))
    assert words == bp.PROPAGATION_GAP_REASONS


def test_the_gap_words_extend_the_zone_rules_and_repeat_none_of_them():
    assert bp.GAP_REASONS[:len(zr.GAP_REASONS)] == zr.GAP_REASONS
    assert not set(bp.PROPAGATION_GAP_REASONS) & set(zr.GAP_REASONS)


def test_the_builders_roots_are_nodes_of_their_bodies_in_the_study_model():
    model = zr.load_model(TOPOLOGIES)
    study = model.topologies["vpa_end_stop_v2"]
    for body, root in bfs.BODY_ROOTS.items():
        assert body in study.node_bodies(root), (body, root)


def _doc_words(anchor):
    text = DOC.read_text(encoding="utf-8")
    at = text.index(anchor) + len(anchor)
    start = text.index("`", at)
    return tuple(w.strip() for w in re.sub(
        r"\s+", " ", text[start + 1:text.index("`", start + 1)]).split("|"))


def test_the_doc_spells_the_derived_qualifiers():
    assert _doc_words("A derived row's qualifier is one of ") == bp.DERIVED_QUALIFIERS


def test_the_docs_held_shape_table_is_the_rule_tables_shapes_in_order():
    text = DOC.read_text(encoding="utf-8")
    block = text[text.index("**A part held by several**"):]
    block = block[:block.index("\n\n", block.index("| Shape |"))]
    rows = [line for line in block.splitlines() if line.startswith("| `")]
    ids = tuple(i for line in rows for i in re.findall(r"`([a-z_]+)`", line.split("|")[1]))
    assert ids == zr.HELD_SHAPE_IDS
