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
FIRST_CUT = DATA / "projections" / "viewer" / "kinematic" / "kinematic_studies.json"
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
    in the plate, no shape."""
    topology = lug.topologies["lug"]
    holds = bp.holdings(topology, bp.body_graph(topology, "plate_body"), "plate_datum")
    assert {part: (h.shape.id if h.shape else h.flag) for part, h in holds.items()} == {
        "bushing": "press", "race": "clamped", "bolt": "two_supports", "spacer": "no_shape"}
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
    assert (held["part"], held["shape"], held["keeps"]) == ("race", "clamped",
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


def test_a_clamp_whose_two_faces_move_apart_stops_naming_both(lug):
    """The flange's thickness moves the face the race is clamped on and not the
    other: the race cannot be held by both, and which gives way is no rule here."""
    (r,) = lug_results(lug, "flange")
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
    if not (FRAMES.is_file() and FIRST_CUT.is_file()):
        pytest.skip("[real] the main checkout's frames or first-cut projection is absent")
    # Both are gitignored and shared by every worktree; the study this module
    # pairs them with is tracked, and neither stamp names it (frames.json's
    # names only its own directory).
    stale = stale_reason(FRAMES, FIRST_CUT, extra=("docs/topologies",))
    if stale:
        pytest.skip(f"[real] the frames or first-cut projection was not built from "
                    f"this tree: {stale}")
    out = tmp_path_factory.mktemp("sensitivities")
    _, data = bfs.build(DATA, out, allow_older=True)
    return data


def _edge(data, edge_id):
    (row,) = [e for e in data["edges"] if e["edge"] == edge_id]
    return row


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
