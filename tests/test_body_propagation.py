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
* **[real] the hand-worked joint, value by value** (the lesson works it): the
  tangential link mount's bore, ⌖ Ø0.2 A B, carried to the link's ball centre.
  The plate's link lug (the handoff's first choice) has no frame yet.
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

HAND_EDGE = "tan_link_mount_height"
#: The lesson's hand arithmetic (``LESSONS_20261201_a_features_deviation_reaches_
#: every_joint_on_its_body.md``, "One joint by hand"), to the digits printed there.
HAND = {
    "minus7": {"shift_1": 0.25842, "shift_2": -0.172423, "tilt_1": -1.247215,
               "tilt_2": -1.869453, "worst_case": 1.495842},
    "plus72": {"shift_1": 0.423224, "shift_2": 0.240509, "tilt_1": 1.739842,
               "tilt_2": -3.061594, "worst_case": 2.34391},
}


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
def test_real_the_mount_bore_reaches_the_tangential_links_ball_value_by_value(real_projection):
    """[real] The hand-worked joint: ⌖ Ø0.2 A B on the mount's attachment bore,
    carried across a 7.23 mm lever to ``tan_link.point_a``. Value by value
    against the lesson's arithmetic, and the shift across the bore that lies
    along -Z is the first cut's own Z coefficient (the frame's second direction
    is -Z within 2e-6)."""
    row = _edge(real_projection, HAND_EDGE)
    (r,) = [r for r in row["results"] if r["status"] == "derived"]
    assert r["moves"] == ["tan_link.point_a"] and r["zone"]["kind"] == "axis_tube"
    assert r["zone"]["diameter"] == pytest.approx(0.2)
    lever = r["stops"]["minus7"]["levers"][0]
    assert lever["arm"] == pytest.approx([-7.2311, -0.2020, 0.0269], abs=1e-4)
    for stop, expected in HAND.items():
        got = r["stops"][stop]
        for f in ("shift_1", "shift_2", "tilt_1", "tilt_2"):
            assert got["gradient"][f] == pytest.approx(expected[f], abs=1e-6), (stop, f)
        assert got["worst_case"] == pytest.approx(expected["worst_case"], abs=1e-6), stop
    cut = row["first_cut"]["minus7"]
    assert -r["stops"]["minus7"]["gradient"]["shift_2"] == pytest.approx(cut["coefficient"],
                                                                         rel=1e-5)
    assert any("past first order" in n for n in r["notes"])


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
    assert set(real_projection["rigid_motion"]) == {"base", "pitch_plate", "blade"}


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
