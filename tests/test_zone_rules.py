"""``tolerance_stack/zone_rules.py``: the rule table, the callout reader, the compound joint.

* **One test per rule row**, each on a synthetic edge in a synthetic model
  whose answer is read off the construction: the zone's kind, its size and
  what it needed from the frame.
* **The callout reader on every distinct callout text** of the end-stop
  study's edges and its two axial stacks, value by value (``[real]``: the
  texts are the committed model's, so a re-worded citation reddens here).
* **The compound joint** on the three shapes it recognises, and on the three
  real joints of the model that are a seat, a pilot and a fastener pattern
  (hub to mount, mount to mount, arm to blade root).
* The table is paired against ``docs/DAG_TOPOLOGY.md``, "A callout is a zone",
  and the module is held to the one-fold rule by the walker that holds
  ``thermal.py`` to it.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

import pytest

from tests.projection_freshness import stale_reason
from tests.test_thermal_exception_list import combining_sites, element_value_fields
from tolerance_stack import feature_dof as fd
from tolerance_stack import zone_rules as zr
from tolerance_stack.stack import RULED

REPO_ROOT = Path(__file__).resolve().parent.parent
ZONE_RULES_PY = REPO_ROOT / "tolerance_stack" / "zone_rules.py"
TOPOLOGIES = REPO_ROOT / "docs" / "topologies"
DOC = REPO_ROOT / "docs" / "DAG_TOPOLOGY.md"
STUDY = TOPOLOGIES / "kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json"
FRAMES = Path(r"C:\workspace\tolstack\data\projections\feature-geometry\frames.json")

# --------------------------------------------------------------------------- #
# A synthetic model                                                           #
# --------------------------------------------------------------------------- #

EXPORT = {"status": "established", "pdf": "C:/nowhere/synthetic.pdf", "sha256": "0" * 64,
          "runs": [], "note": "synthetic"}


def cite(callout, **more):
    return {"kind": "drawing", "document": "SYN-001", "revision": "A", "sheet": 1,
            "callout": callout, "export": EXPORT, "confidence": "traced", **more}


def ruled(note="Jeff: 'model as zero'. Synthetic."):
    """A ruling where no sheet prints the value (the SOP's Step 5c): no callout."""
    return {"kind": "assumed", "document": "forge note SYN", "callout": None,
            "confidence": "ruled", "note": note}


def band(edge_id, nominal, half, ref):
    return {"id": edge_id, "name": edge_id, "nominal": nominal, "min": nominal - half,
            "max": nominal + half, "source_ref": ref}


def diameter(node_id, nominal, lo, hi):
    return {"id": f"{node_id}_diameter", "name": "diameter", "nominal": nominal, "min": lo,
            "max": hi, "source_ref": cite(f"Ø {nominal} +{hi - nominal:.3f}/-{nominal - lo:.3f}")}


def node(node_id, *parts, **more):
    return {"id": node_id, "name": node_id.replace("_", " "), "parts": list(parts),
            "kind": "mating_surface" if len(parts) == 2 else "datum_feature", **more}


def structural(edge_id, part, a, b, dimension):
    return {"id": edge_id, "name": edge_id, "kind": "structural", "part": part, "from": a,
            "to": b, "dimension": dimension}


def per_length(edge_id, a, b, rate, reading, overall=None):
    """A structural edge on the pin with no band, citing a straightness per inch."""
    spec = {"characteristic": "straightness", "rate": rate, "reading": reading,
            "source_ref": {**cite(f"{rate:.4f}"), "kind": "spec"}}
    if overall is not None:
        spec["overall"] = overall
    return {"id": edge_id, "name": edge_id, "kind": "structural", "part": "pin", "from": a,
            "to": b, "per_length": spec}


def gap(edge_id, interface, a, b, dimension=None):
    out = {"id": edge_id, "name": edge_id, "kind": "gap", "interface": interface,
           "from": a, "to": b}
    if dimension:
        out["dimension"] = dimension
    return out


PARTS = ["block", "plate", "pin", "ground", "link", "cap"]

SYNTHETIC = {
    "schema": "joby.tolerance_stack/topology/v0",
    "id": "syn",
    "title": "synthetic",
    "units": "mm",
    "parts": [{"id": p, "name": p} for p in PARTS],
    "bodies": [
        {"id": "rigid", "name": "rigid", "kind": "body", "parts": ["block", "plate", "pin", "ground", "cap"]},
        {"id": "the_link", "name": "the link", "kind": "link", "parts": ["link"]},
    ],
    "nodes": [
        node("block_base", "block"),
        node("block_top", "block"),
        node("block_bore", "block"),
        node("block_side", "block"),
        node("block_step", "block"),
        node("block_holes", "block", size=diameter("block_holes", 6.2, 6.2, 6.3)),
        node("block_guide_bore", "block", size=diameter("block_guide_bore", 20.0, 20.0, 20.04)),
        node("block_fit_bore", "block", size=diameter("block_fit_bore", 8.0, 8.0, 8.02)),
        node("block_tight_bore", "block", size=diameter("block_tight_bore", 7.98, 7.97, 7.985)),
        node("block_press_bore", "block", size=diameter("block_press_bore", 8.0, 8.0, 8.015)),
        node("pin_od", "pin", size=diameter("pin_od", 8.0, 7.99, 8.0)),
        node("pin_shank", "pin", size=diameter("pin_shank", 6.0, 5.98, 6.0)),
        node("pin_press_od", "pin", size=diameter("pin_press_od", 8.01, 8.005, 8.02)),
        node("pin_guide_od", "pin", size=diameter("pin_guide_od", 20.0, 19.97, 19.99)),
        node("pin_bare_od", "pin"),
        node("plate_face", "plate"),
        node("cap_seat", "cap", "block"),
        node("cap_clocking", "cap", "block", interface="fastener_pattern"),
        node("cap_boss", "cap", size=diameter("cap_boss", 30.0, 29.98, 30.0)),
        node("block_pilot_bore", "block", size=diameter("block_pilot_bore", 30.0, 30.0, 30.03)),
        node("ground_ball_a", "ground"),
        node("ground_ball_b", "ground"),
        node("link_centre_a", "link"),
        node("link_centre_b", "link"),
        node("pin_far", "pin"),
        node("pin_mid", "pin"),
        node("pin_ends", "pin"),
    ],
    "edges": [
        structural("pm", "block", "block_base", "block_top",
                   band("pm", 10.0, 0.1, cite("10.00 ±0.10"))),
        structural("profile", "block", "block_base", "block_top",
                   band("profile", 10.0, 0.25, cite(
                       "6. ⌓0.5 UNLESS OTHERWISE SPECIFIED.", note_number=6,
                       note="general profile note, not a dimension; the drawing should "
                            "carry an explicit tolerance. Synthetic."))),
        structural("pos", "block", "block_base", "block_bore",
                   band("pos", 0.0, 0.1, cite("Ø 8.000 +0.020/0.000 with ⌖ Ø0.2Ⓜ A B"))),
        structural("perp_face", "block", "block_base", "block_side",
                   band("perp_face", 0.0, 0.025, cite("⊥ 0.05 A"))),
        structural("perp_axis", "block", "block_base", "block_bore",
                   band("perp_axis", 0.0, 0.025, cite("⊥ Ø0.05 A"))),
        structural("flat", "block", "block_base", "block_top",
                   band("flat", 0.0, 0.025, cite("⏥0.05"))),
        structural("composite", "block", "block_base", "block_bore",
                   band("composite", 0.0, 0.1, cite("Ø 8.000 ±0.010 with ⌖ Ø0.2 A B C over Ø0.1 A"))),
        structural("concentric", "block", "block_base", "block_bore",
                   band("concentric", 0.0, 0.1, cite("◎ Ø0.2 A"))),
        structural("link_length", "link", "link_centre_a", "link_centre_b",
                   band("link_length", 100.0, 0.05, cite("100.00 ±0.05"))),
        structural("lopsided", "block", "block_base", "block_top",
                   {"id": "lopsided", "name": "lopsided", "nominal": 1.575, "min": 1.445,
                    "max": 1.575, "source_ref": cite(
                        ".062 in / 1.575 mm, +.000/-.005 in (+.00/-.13 mm)")}),
        structural("two_bands", "block", "block_base", "block_step",
                   band("two_bands", 0.0, 0.025, cite("10.00 ±0.10 with ⊥ 0.05 A"))),
        structural("pm_from_bore", "block", "block_bore", "block_top",
                   band("pm_from_bore", 4.06, 0.08, cite("3X 4.06 ±0.08"))),
        structural("ruled_wall", "block", "block_top", "block_bore",
                   band("ruled_wall", 0.0, 0.0, ruled())),
        structural("ruled_band", "block", "block_top", "block_bore",
                   band("ruled_band", 0.0, 0.05, ruled("Jeff: 'call it 0.1 wide'. Synthetic."))),
        structural("ruled_axis", "block", "block_fit_bore", "block_bore",
                   band("ruled_axis", 0.0, 0.0546, ruled("Derived over a sheet's cells. Synthetic."))),
        structural("square_ear", "block", "block_bore", "block_top",
                   band("square_ear", 0.0, 0.025,
                        cite("3X 4.06 ±0.08 with ⌖ 0.2 A B C over ⊥ 0.05 F, 3X INDIVIDUALLY"))),
        per_length("straight", "pin_od", "pin_far", 0.004, "indicator"),
        per_length("straight_line", "pin_od", "pin_far", 0.004, "surface_element"),
        per_length("straight_capped", "pin_od", "pin_far", 0.004, "surface_element",
                   overall=0.1),
        per_length("straight_clevis", "pin_ends", "pin_mid", 0.003, "indicator"),
        per_length("straight_unread", "pin_od", "pin_far", 0.004, "by eye"),
        gap("seat", "planar", "plate_face", "block_top"),
        gap("cap_pilot", "pin_in_bore", "cap_boss", "block_pilot_bore"),
        gap("pin_fit", "pin_in_bore", "pin_od", "block_fit_bore"),
        gap("pin_tight", "transition_fit", "pin_od", "block_tight_bore"),
        gap("pin_bare", "pin_in_bore", "pin_bare_od", "block_fit_bore"),
        gap("press", "press_fit", "pin_press_od", "block_press_bore"),
        gap("pattern", "fastener_pattern", "pin_shank", "block_holes"),
        gap("slide", "cylindrical_slide", "block_guide_bore", "pin_guide_od"),
        gap("ball_a", "spherical", "ground_ball_a", "link_centre_a",
            band("ball_a", 0.0, 0.01, cite("radial play 0.02"))),
        gap("ball_b", "spherical", "ground_ball_b", "link_centre_b"),
    ],
}

Z = (0.0, 0.0, 1.0)
X = (1.0, 0.0, 0.0)
Y = (0.0, 1.0, 0.0)


def plane(origin, half=(20.0, 10.0), round_radius=None, direction=Z, first=X):
    size = ({"half_extents": [round_radius, round_radius], "round": True,
             "outer_radius": round_radius} if round_radius
            else {"half_extents": list(half), "round": False})
    second = fd.Frame.from_directions(origin, direction, first).second
    return {"class": "plane", "origin": list(origin), "direction": list(direction),
            "in_plane": [list(first), list(second)], "size": size, "source": "bound"}


def cylinder(origin, z0, z1, radius=4.0, pieces=None):
    """A bore along Z from ``z0`` to ``z1``; ``pieces`` its pieces' lengths, the
    first at ``z0`` and the last ending at ``z1``, the gaps shared evenly."""
    pieces = pieces or [z1 - z0]
    gap = (z1 - z0 - sum(pieces)) / (len(pieces) - 1) if len(pieces) > 1 else 0.0
    size = {"radius": radius, "length": z1 - z0,
            "ends": [[origin[0], origin[1], z0], [origin[0], origin[1], z1]],
            "piece_lengths": pieces, "piece_gaps": [gap] * (len(pieces) - 1)}
    return {"class": "cylinder", "origin": [origin[0], origin[1], (z0 + z1) / 2.0],
            "direction": list(Z), "in_plane": [list(X), list(Y)], "size": size,
            "source": "bound"}


def sphere(origin):
    return {"class": "sphere", "origin": list(origin), "direction": None, "in_plane": None,
            "size": {"radius": 5.0}, "source": "bound"}


RECORDS = {
    "syn:block@block_base": plane((0.0, 0.0, 0.0)),
    "syn:block@block_top": plane((0.0, 0.0, 10.0)),
    "syn:block@block_side": plane((0.0, 0.0, 5.0), round_radius=6.0, direction=X, first=Y),
    "syn:block@block_step": plane((0.0, 0.0, 8.0)),
    "syn:block@block_bore": cylinder((30.0, 0.0), 0.0, 12.0),
    "syn:block@block_fit_bore": cylinder((0.0, 0.0), 0.0, 10.0),
    "syn:block@block_tight_bore": cylinder((0.0, 0.0), 0.0, 10.0),
    "syn:block@block_press_bore": cylinder((0.0, 0.0), 0.0, 10.0),
    "syn:block@block_guide_bore": cylinder((0.0, 0.0), 0.0, 60.0, radius=10.0, pieces=[6.0, 6.0]),
    "syn:block@block_holes": {"class": "pattern", "origin": [0.0, 0.0, 10.0], "direction": list(Z),
                              "in_plane": [list(X), list(Y)], "source": "bound",
                              "size": {"holes": 4, "hole_radius": 3.1, "pattern_radius": 40.0}},
    "syn:pin@pin_od": cylinder((0.0, 0.0), 4.0, 30.0),
    "syn:pin@pin_bare_od": {"class": "cylinder", "origin": [0.0, 0.0, 5.0], "direction": list(Z),
                            "in_plane": [list(X), list(Y)], "size": None, "source": "mate",
                            "size_absent": "its frame is its mate's"},
    "syn:pin@pin_press_od": cylinder((0.0, 0.0), 0.0, 10.0),
    "syn:pin@pin_shank": cylinder((40.0, 0.0), 0.0, 20.0, radius=3.0),
    "syn:pin@pin_guide_od": cylinder((0.0, 0.0), -10.0, 80.0, radius=10.0),
    "syn:plate@plate_face": plane((0.0, 0.0, 10.0)),
    "syn:cap@cap_boss": {"class": "cylinder", "origin": [0.0, 0.0, 12.0], "direction": list(Z),
                         "in_plane": [list(X), list(Y)], "size": None, "source": "mate",
                         "size_absent": "its frame is its mate's"},
    "syn:ground@ground_ball_a": sphere((0.0, 0.0, 0.0)),
    "syn:link@link_centre_a": sphere((0.0, 0.0, 0.0)),
    "syn:link@link_centre_b": sphere((100.0, 0.0, 0.0)),
    # Two places on one shank: the pin's own Ø over z 4..30, a far place 30..40,
    # and a clevis -- two end pieces over 0..20 -- round a middle place 7..13.
    "syn:pin@pin_far": cylinder((0.0, 0.0), 30.0, 40.0),
    "syn:pin@pin_ends": cylinder((0.0, 0.0), 0.0, 20.0, pieces=[4.0, 4.0]),
    "syn:pin@pin_mid": cylinder((0.0, 0.0), 7.0, 13.0),
}

#: The records a per-length edge reads: each on the occurrence the model poses.
POSED = {k: {**v, "occurrence": {"which": "only", "instance_name": k.split("@")[0]}}
         for k, v in RECORDS.items()}


@pytest.fixture(scope="module")
def syn(tmp_path_factory):
    folder = tmp_path_factory.mktemp("syn")
    (folder / "topology_syn.json").write_text(json.dumps(SYNTHETIC, ensure_ascii=False),
                                              encoding="utf-8")
    return zr.load_model(folder)


def zones(model, edge_id, records=RECORDS, supports=None):
    return zr.edge_zones(model, "syn", edge_id, records, supports)


def only(results, status="zone"):
    picked = [r for r in results if r.status == status]
    assert len(picked) == 1, [r.as_dict() for r in results]
    return picked[0]


# --------------------------------------------------------------------------- #
# One test per rule row                                                       #
# --------------------------------------------------------------------------- #


def test_rule_plus_minus_is_a_slab_on_the_far_face_with_its_footprint(syn):
    r = only(zones(syn, "pm"))
    assert (r.rule, r.zone.kind, r.feature) == ("plus_minus", "slab", "syn:block@block_top")
    assert r.zone.tolerance == pytest.approx(0.1)
    assert (r.zone.footprint.shape, r.zone.footprint.half_1, r.zone.footprint.half_2) == \
        ("rectangle", 20.0, 10.0)
    assert r.held_from == {"node": "syn:block@block_base"}
    assert r.frame.origin == (0.0, 0.0, 10.0)
    assert r.confidence == "traced" and r.citation[0]["callout"] == "10.00 ±0.10"
    assert "whose corners the face reaches" in r.needed


def test_a_face_with_no_footprint_is_a_gap_saying_why_never_its_bounding_box(syn):
    """The frames projection writes a rectangle only where the face reaches its
    corners (2026-12-02); a face it gives no footprint has none here either."""
    records = dict(RECORDS)
    records["syn:block@block_top"] = {**RECORDS["syn:block@block_top"],
                                      "size": {"round": False, "bounding_half_extents": [20, 10]},
                                      "size_absent": "no footprint: a corner is 6 off the face"}
    r = only(zones(syn, "pm", records), "gap")
    assert (r.rule, r.reason, r.detail) == ("plus_minus", "no_footprint",
                                            "no footprint: a corner is 6 off the face")


def test_rule_general_profile_is_a_slab_of_half_the_notes_width_read_from_the_field(syn):
    r = only(zones(syn, "profile"))
    assert (r.rule, r.zone.kind) == ("general_profile", "slab")
    assert r.zone.tolerance == pytest.approx(0.25)
    assert r.statement.note_number == 6


def test_rule_position_is_an_axis_tube_of_the_callouts_diameter_over_the_bore_length(syn):
    results = zones(syn, "pos")
    assert [r.status for r in results] == ["no_zone", "zone"]
    assert results[0].statement.kind == "size"
    r = results[1]
    assert (r.rule, r.zone.kind, r.feature) == ("position", "axis_tube", "syn:block@block_bore")
    assert (r.zone.diameter, r.zone.length) == (pytest.approx(0.2), pytest.approx(12.0))
    assert r.held_from == {"datums": ["A", "B"]}
    assert r.modifier == "mmc" and any("no bonus" in n for n in r.notes)


def test_rule_face_orientation_bounds_a_faces_tilts_over_its_footprint(syn):
    r = only(zones(syn, "perp_face"))
    assert (r.rule, r.zone.kind) == ("face_orientation", "orientation")
    assert r.zone.width == pytest.approx(0.05)
    assert (r.zone.footprint.shape, r.zone.footprint.half_1) == ("round", 6.0)
    assert r.zone.freedoms == ("tilt_1", "tilt_2")
    assert r.notes == ()


def test_rule_axis_orientation_bounds_an_axis_tilts_over_its_length(syn):
    r = only(zones(syn, "perp_axis"))
    assert (r.rule, r.zone.kind) == ("axis_orientation", "axis_orientation")
    assert (r.zone.diameter, r.zone.length) == (pytest.approx(0.05), pytest.approx(12.0))


def test_rule_flatness_is_a_band_of_half_the_callout_on_the_normal_and_says_so(syn):
    r = only(zones(syn, "flat"))
    assert (r.rule, r.zone.kind, r.zone.freedoms) == ("flatness", "band", ("shift_n",))
    assert r.zone.half_width == pytest.approx(0.025)
    assert any(n.startswith("decision:") for n in r.notes)


def test_rule_link_length_is_a_band_along_the_line_between_the_centres(syn):
    r = only(zones(syn, "link_length"))
    assert (r.rule, r.zone.kind, r.zone.freedoms) == ("link_length", "band", ("shift_n",))
    assert r.zone.half_width == pytest.approx(0.05)
    assert r.frame.direction == pytest.approx(X)
    assert r.frame.origin == (100.0, 0.0, 0.0)


def test_rule_seat_holds_the_normal_shift_and_both_tilts(syn):
    r = only(zones(syn, "seat"))
    assert (r.rule, r.zone.kind) == ("seat", "none")
    assert r.zone.freedoms == ("shift_n", "tilt_1", "tilt_2")
    assert r.zone.worst_case({"shift_n": 1.0, "tilt_1": 1.0}) == 0.0


def test_rule_pin_in_bore_is_a_tube_of_the_largest_clearance_over_the_engaged_length(syn):
    r = only(zones(syn, "pin_fit"))
    assert (r.rule, r.zone.kind, r.feature) == ("pin_in_bore", "axis_tube", "syn:pin@pin_od")
    # bore 8.000/8.020, pin 7.990/8.000: bore max less pin min.
    assert r.zone.diameter == pytest.approx(8.02 - 7.99)
    # pin spans z 4..30, bore 0..10: engaged 4..10, so 6 long, centred at z 7.
    assert r.zone.length == pytest.approx(6.0)
    assert r.frame.origin == pytest.approx((0.0, 0.0, 7.0))
    assert r.held_from == {"node": "syn:block@block_fit_bore"}
    assert r.confidence == "inferred" and len(r.citation) == 2


def test_rule_pin_in_bore_an_interference_holds_the_axis(syn):
    r = only(zones(syn, "pin_tight"))
    assert (r.rule, r.zone.kind) == ("pin_in_bore", "none")
    assert r.zone.freedoms == fd.FREEDOMS_BY_CLASS["cylinder"]
    assert "interference" in r.size


def test_rule_pin_in_bore_a_pin_with_no_cited_diameter_is_a_gap(syn):
    r = only(zones(syn, "pin_bare"), "gap")
    assert r.reason == "no_diameter" and "syn" not in r.detail.split(":")[0]
    assert "pin_bare_od" in r.detail


def _with(tmp_path, nodes=(), edges=()):
    model = json.loads(json.dumps(SYNTHETIC))
    model["nodes"] += list(nodes)
    model["edges"] += list(edges)
    (tmp_path / "topology_syn.json").write_text(json.dumps(model, ensure_ascii=False),
                                                encoding="utf-8")
    return zr.load_model(tmp_path)


def test_a_declared_fit_role_is_read_before_the_marks_in_the_id(tmp_path):
    """2026-12-11 (option (a) of
    ISSUE_20261209_a_fits_pin_is_read_off_its_node_id_and_the_plates_pilot_boss_keeps_v1s_id_which_names_a_bore.md):
    the plate's pilot boss keeps v1's id, which names a bore, and the piston's
    pilot bore names nothing. Read off the ids the fit has no pin; with each
    node's ``fit_role`` declared, it is a pin in a bore whose pin is the boss."""
    def spigot(role):
        return node("plate_spindle_bore_axis", "plate",
                    size=diameter("plate_spindle_bore_axis", 8.0, 7.99, 8.0),
                    **({"fit_role": role} if role else {}))

    def seat(role):
        return node("block_pilot_id", "block", size=diameter("block_pilot_id", 8.0, 8.0, 8.02),
                    **({"fit_role": role} if role else {}))

    edge = gap("spigot_fit", "pin_in_bore", "plate_spindle_bore_axis", "block_pilot_id")
    records = dict(RECORDS, **{"syn:plate@plate_spindle_bore_axis": cylinder((0.0, 0.0), 4.0, 30.0),
                               "syn:block@block_pilot_id": cylinder((0.0, 0.0), 0.0, 10.0)})
    plain = _with(tmp_path, (spigot(None), seat(None)), (edge,))
    r = only(zones(plain, "spigot_fit", records), "gap")
    assert r.reason == "no_pin" and "hole and neither" in r.detail
    declared = _with(tmp_path, (spigot("pin"), seat("hole")), (edge,))
    r = only(zones(declared, "spigot_fit", records))
    assert (r.rule, r.feature) == ("pin_in_bore", "syn:plate@plate_spindle_bore_axis")
    # The plate also seats on the block, so the pilot keeps its two shifts.
    assert r.zone.kind == "disk" and r.zone.radius == pytest.approx((8.02 - 7.99) / 2.0)
    topology = declared.topologies["syn"]
    assert zr.fit_role(topology, "plate_spindle_bore_axis") == "pin"
    assert zr.fit_role(topology, "block_fit_bore") == "hole"       # the id, where none is declared


def test_a_fit_role_is_one_of_two_words_and_only_on_a_feature_of_one_part():
    from tolerance_stack.topology import FIT_ROLES, Node, TopologyError
    assert FIT_ROLES == ("pin", "hole")
    assert Node(id="n", name="n", parts=("a",), kind="datum_feature", fit_role="pin").fit_role == "pin"
    with pytest.raises(TopologyError, match="fit_role must be one of"):
        Node(id="n", name="n", parts=("a",), kind="datum_feature", fit_role="shaft")
    with pytest.raises(TopologyError, match="fit_role on a node two parts share"):
        Node(id="n", name="n", parts=("a", "b"), kind="mating_surface", fit_role="pin")
    doc = (Path(__file__).resolve().parent.parent / "docs" / "DAG_TOPOLOGY.md").read_text(
        encoding="utf-8")
    assert "`fit_role`" in doc and "`topology.FIT_ROLES`" in doc


def test_a_fit_jeff_ruled_zero_is_held_whatever_its_ends_cite(tmp_path):
    """The inboard race's balls on their raceway: Jeff ruled the fit zero, and
    neither end cites a diameter that enters (the race's Ø 64.984 does not, by
    his ruling). A 0 / 0 / 0 ruled dimension on the fit itself holds it
    (``ruled_zero``), citing the ruling; without it the fit has no diameter."""
    nodes = (node("block_race", "block", fit_role="hole"),
             node("pin_race", "pin", fit_role="pin"))
    records = dict(RECORDS, **{"syn:block@block_race": cylinder((0.0, 0.0), 0.0, 10.0),
                               "syn:pin@pin_race": cylinder((0.0, 0.0), 0.0, 10.0)})
    bare = _with(tmp_path, nodes, (gap("race_fit", "pin_in_bore", "pin_race", "block_race"),))
    assert only(zones(bare, "race_fit", records), "gap").reason == "no_diameter"
    ruled_fit = _with(tmp_path, nodes, (gap("race_fit", "pin_in_bore", "pin_race", "block_race",
                                            band("race_fit", 0.0, 0.0, ruled())),))
    r = only(zones(ruled_fit, "race_fit", records))
    assert (r.rule, r.zone.kind, r.confidence) == ("ruled_zero", "none", RULED)
    assert r.zone.freedoms == fd.FREEDOMS_BY_CLASS["cylinder"]
    assert r.citation[0]["confidence"] == RULED


def test_rule_press_fit_holds_everything_and_prints_a_clearance_the_bands_allow(syn):
    r = only(zones(syn, "press"))
    assert (r.rule, r.zone.kind) == ("press_fit", "none")
    # bore 8.000/8.015, pin 8.005/8.020: up to 0.010 loose.
    assert any("0.01 of clearance" in n for n in r.notes)


def test_rule_spherical_is_a_ball_of_the_cited_play_else_a_gap(syn):
    r = only(zones(syn, "ball_a"))
    assert (r.rule, r.zone.kind, r.zone.radius) == ("spherical", "ball", pytest.approx(0.01))
    assert r.feature == "syn:ground@ground_ball_a"
    g = only(zones(syn, "ball_b"), "gap")
    assert g.reason == "no_play"


def test_rule_fastener_pattern_is_a_turn_of_half_the_clearance_over_the_radius(syn):
    r = only(zones(syn, "pattern"))
    assert (r.rule, r.zone.kind, r.feature) == ("fastener_pattern", "turn", "syn:block@block_holes")
    # holes 6.20/6.30, shank 5.98/6.00: clearance 0.32, half of it over a radius of 40.
    assert r.zone.half_angle == pytest.approx(0.32 / 2.0 / 40.0)
    assert r.held_from == {"node": "syn:pin@pin_shank"}


def test_rule_ruled_zero_a_ruled_zero_band_with_no_callout_holds_the_far_feature(syn):
    """A 0 / 0 / 0 band Jeff ruled, no sheet printing it: every freedom of the
    far feature held, the ruling its citation and its confidence -- not a gap
    for want of a callout (ISSUE_20261202_zone_rules_reads_a_zero_by_ruling_...)."""
    r = only(zones(syn, "ruled_wall"))
    assert (r.rule, r.zone.kind, r.feature) == ("ruled_zero", "none", "syn:block@block_bore")
    assert r.zone.freedoms == fd.FREEDOMS_BY_CLASS["cylinder"]
    assert r.confidence == RULED == r.citation[0]["confidence"]
    assert r.held_from == {"node": "syn:block@block_top"}


def test_a_ruled_band_from_a_face_to_an_axis_has_no_kind_to_read_and_stays_a_gap(syn):
    g = only(zones(syn, "ruled_band"), "gap")
    assert g.reason == "no_ruled_rule" and g.confidence == RULED
    assert "a ruled band (-0.05 to 0.05 about 0) has no callout to read a kind from" in g.detail
    assert "(plane to cylinder) are not an axis placed from an axis" in g.detail


def test_rule_ruled_band_from_an_axis_to_an_axis_is_a_disk_of_its_half_width(syn):
    """2026-12-11: a ruled band with width on an edge from one axis to another
    (the outboard bearing's bore from its outside, derived over MS27642's
    cells) is the far axis's centre across the near one, within the band's
    half-width: a disk on the two shifts, no tilt, the ruling its citation."""
    r = only(zones(syn, "ruled_axis"))
    assert (r.rule, r.zone.kind, r.feature) == ("ruled_band", "disk", "syn:block@block_bore")
    assert r.zone.radius == pytest.approx(0.0546)
    assert r.zone.freedoms == ("shift_1", "shift_2")
    assert r.confidence == RULED and r.held_from == {"node": "syn:block@block_fit_bore"}


#: The fillet's three profile frames, as 211395-007 DETAIL B stacks them.
RACE_FRAMES = "⌓ 0.05 B A, ⌓ 0.04 B, ⌓ 0.03 J↔K (CC)"


def race_model(tmp_path, document="211395-007", far="block_race"):
    """An edge from an axis to a race about it, citing the race's profile frames
    on ``document``: the blade root's boss to its inboard bearing race."""
    return _with(tmp_path, nodes=[node("block_race", "block")], edges=[
        structural("race_profile", "block", "block_fit_bore", far,
                   band("race_profile", 0.0, 0.02, {**cite(RACE_FRAMES), "document": document,
                                                    "confidence": "inferred"}))])


def race(x=0.0, direction=Z):
    """The race: a cylinder of radius 30 over z 2..6, about (x, 0) along ``direction``."""
    record = cylinder((x, 0.0), 2.0, 6.0, radius=30.0)
    record["direction"] = list(direction)
    return {**RECORDS, "syn:block@block_race": record}


def test_rule_profile_radial_a_ruled_profile_of_a_race_to_its_axis_is_a_disk_of_half_its_width(
        tmp_path):
    """2026-12-12: Jeff ruled the inboard race's ⌓ 0.04 B a radial band (a pure
    radial contact): the race's centre within 0.02 across the boss's axis, a
    disk with no tilt. The frames stacked with it on the callout say nothing
    this edge reads."""
    wide, ruled_one, form = zr.edge_zones(race_model(tmp_path), "syn", "race_profile", race())
    assert (ruled_one.rule, ruled_one.zone.kind, ruled_one.feature) == \
        ("profile_radial", "disk", "syn:block@block_race")
    assert ruled_one.zone.radius == pytest.approx(0.02)
    assert ruled_one.zone.freedoms == ("shift_1", "shift_2")
    assert ruled_one.held_from == {"node": "syn:block@block_fit_bore"}
    assert any("forge note 20261202T173820_lb9fv7" in n for n in ruled_one.notes)
    assert (wide.status, wide.statement.text) == ("no_zone", "⌓ 0.05 B A")
    assert "wider than ⌓ 0.04 B's" in wide.detail
    assert (form.status, form.statement.datums) == ("no_zone", ())
    assert "bounds the surface's form, placing nothing" in form.detail


def test_a_ruled_profile_whose_frame_is_not_about_the_axis_stops_on_its_frame(tmp_path):
    """The race bound on another blade's faces: a disk there would be a band in
    the wrong place, so the row is a frame gap that says how far off it is."""
    model = race_model(tmp_path)
    for records, says in ((race(x=12.0), "0 deg off it and its centre 12 mm from it"),
                          (race(direction=(0.0, 1.0, 1.0)), "45 deg off it")):
        results = zr.edge_zones(model, "syn", "race_profile", records)
        g = only(results, "gap")
        assert (g.rule, g.reason) == ("profile_radial", "frame_off_axis")
        assert says in g.detail and "is not about the near feature's axis" in g.detail


def test_a_profile_jeff_did_not_rule_is_still_no_rule(tmp_path):
    """Scope row O3 stays out: the same frames on a sheet no ruling names, or
    the ruled sheet's frames on an edge to a face, read nothing."""
    for sub in ("a", "b"):
        (tmp_path / sub).mkdir()
    unruled = zr.edge_zones(race_model(tmp_path / "a", document="SYN-001"), "syn",
                            "race_profile", race())
    to_a_face = zr.edge_zones(race_model(tmp_path / "b", far="block_top"), "syn",
                              "race_profile", race())
    for results in (unruled, to_a_face):
        assert [(r.status, r.reason) for r in results] == [("gap", "no_rule")] * 3


def test_a_face_plus_minus_and_its_orientation_on_two_edges_from_the_same_face_are_one_zone(
        tmp_path):
    """2026-12-12: the piston body's 113.67 from datum A and its ∥ 0.05 A, as two
    edges from A to the top face: the ±'s row takes the intersection, and the
    orientation's row is ``no_zone`` naming it."""
    model = _with(tmp_path, edges=[
        structural("top_par", "block", "block_base", "block_top",
                   band("top_par", 0.0, 0.025, cite("∥ 0.05 A")))])
    (both,) = [r for r in zones(model, "pm") if r.status == "zone"]
    assert (both.rule, both.zone.kind, both.zone.tolerance, both.zone.width) == \
        ("plus_minus", "slab_and_orientation", pytest.approx(0.1), pytest.approx(0.05))
    assert "and ∥ 0.05 A (top_par), the callout's width 0.05: the tilt within 0.025" in both.size
    assert [c["callout"] for c in both.citation] == ["10.00 ±0.10", "∥ 0.05 A"]
    (tilt,) = zones(model, "top_par")
    assert (tilt.status, tilt.detail) == (
        "no_zone", "intersected with 10.00 ±0.10 (pm): the one zone of this face is that edge's row")


def test_an_orientation_from_another_face_leaves_the_slab_and_says_so(tmp_path):
    """∥ to a face the ± is not measured from bounds the tilt against that face:
    the slab stands, its row names why, and the orientation keeps its own row."""
    model = _with(tmp_path, edges=[
        structural("top_par_step", "block", "block_step", "block_top",
                   band("top_par_step", 0.0, 0.025, cite("∥ 0.05 B")))])
    (slab,) = [r for r in zones(model, "pm") if r.status == "zone"]
    assert slab.zone.kind == "slab"
    assert ("∥ 0.05 B (top_par_step) holds this face to the block step, not to the block base "
            "this ± is measured from") in slab.detail
    (tilt,) = zones(model, "top_par_step")
    assert (tilt.status, tilt.zone.kind) == ("zone", "orientation")


def holes_in_two_pieces(pieces=(3.0, 3.0)):
    """The block's holes as the pitch arm's clocking holes: one cylinder in two
    pieces either side of the axis they clock about, 0..60 along Z."""
    records = dict(RECORDS)
    records["syn:block@block_holes"] = cylinder((0.0, 0.0), 0.0, 60.0, radius=3.1,
                                                pieces=list(pieces))
    return records


def test_a_fastener_pattern_on_holes_in_two_pieces_is_the_line_through_them(syn):
    """A bolt held at two coaxial holes: the two-support reading a pin in a bore
    of two pieces takes, half the clearance at each support, the span between
    the pieces' middles (1.5 and 58.5). It turns the part by about the
    clearance over the span."""
    r = only(zones(syn, "pattern", holes_in_two_pieces()))
    assert (r.rule, r.zone.kind, r.feature) == ("two_supports", "axis_two_points",
                                                 "syn:block@block_holes")
    # holes 6.20/6.30, shank 5.98/6.00: clearance 0.32, half of it at each support.
    assert (r.zone.radius_a, r.zone.radius_b) == (pytest.approx(0.16), pytest.approx(0.16))
    assert r.zone.span == pytest.approx(57.0)
    assert r.zone.worst_case({"tilt_1": 1.0}) == pytest.approx(0.32 / 57.0)
    assert r.held_from == {"node": "syn:pin@pin_shank"} and r.feature_class == "cylinder"


@pytest.mark.parametrize("record, says", [
    (cylinder((0.0, 0.0), 0.0, 60.0, radius=3.1),
     "the holes read as one cylinder in 1 piece(s), not a pattern"),
    ({"class": "cylinder", "origin": [0.0, 0.0, 30.0], "direction": list(Z),
      "in_plane": [list(X), list(Y)], "size": None, "source": "mate",
      "size_absent": "its frame is its mate's"},
     "framed from their mate, which carries no pieces"),
], ids=["one piece", "framed from its mate"])
def test_a_fastener_pattern_with_no_radius_says_what_the_holes_are(syn, record, says):
    records = dict(RECORDS)
    records["syn:block@block_holes"] = record
    g = only(zones(syn, "pattern", records), "gap")
    assert g.reason == "no_pattern_radius" and says in g.detail
    assert "frame's source" not in g.detail


def test_rule_cylindrical_slide_is_the_line_through_its_two_rings_middles(syn):
    """The rings are 6 long at 0..6 and 54..60: their middles at 3 and 57, 54
    apart -- not the 60 between their outer faces (until 2026-12-02)."""
    r = only(zones(syn, "slide"))
    assert (r.rule, r.zone.kind, r.feature) == ("cylindrical_slide", "axis_two_points",
                                                 "syn:pin@pin_guide_od")
    half = (20.04 - 19.97) / 2.0
    assert (r.zone.radius_a, r.zone.radius_b) == (pytest.approx(half), pytest.approx(half))
    assert r.zone.span == pytest.approx(54.0)
    assert r.frame.origin == pytest.approx((0.0, 0.0, 30.0))
    assert "each ring's own tilt is not used" in r.needed


def test_the_plates_slide_tilts_by_the_rings_clearance_over_their_spacing(syn, tmp_path):
    """Item 4 of the handoff, on a fixture: the issue's inputs -- the rings'
    middles 28.06 apart, a clearance up to 0.178 diametral -- tilt the slide's
    axis by at most 0.178 / 28.06 = 0.00634 rad, the scratch figure of
    ``ISSUE_20261201_the_bushing_tipping_band_needs_a_ruling_on_the_rings_spacing_and_the_reference_only_wall.md``
    (±0.00635). The model's own row waits on the rulings handoff's inputs."""
    model = json.loads(json.dumps(SYNTHETIC))
    for n in model["nodes"]:
        if n["id"] == "block_guide_bore":
            n["size"] = diameter("block_guide_bore", 47.70, 47.68, 47.701)
        if n["id"] == "pin_guide_od":
            n["size"] = diameter("pin_guide_od", 47.574, 47.523, 47.574)
    folder = tmp_path
    (folder / "topology_syn.json").write_text(json.dumps(model, ensure_ascii=False), encoding="utf-8")
    records = dict(RECORDS)
    records["syn:block@block_guide_bore"] = cylinder((0.0, 0.0), 0.0, 34.86, radius=23.85,
                                                     pieces=[6.8, 6.8])
    r = only(zones(zr.load_model(folder), "slide", records))
    assert r.zone.span == pytest.approx(28.06)
    assert r.zone.radius_a == pytest.approx(0.178 / 2.0)
    tilt = r.zone.worst_case({"tilt_1": 1.0})
    assert tilt == pytest.approx(0.178 / 28.06) and round(tilt, 5) == 0.00634
    # At P2's sensitivities to the slide's axis (the issue's 144.7 and 106.9 deg/rad).
    assert round(144.7 * tilt, 3) == 0.918 and round(106.9 * tilt, 3) == 0.678


def two_piece_bore(pieces=(2.2, 2.0)):
    """The block's bore as a pin's two tabs: 0..12 along Z in two pieces."""
    records = dict(RECORDS)
    records["syn:block@block_bore"] = {**cylinder((30.0, 0.0), 0.0, 12.0, pieces=list(pieces)),
                                       "in_plane": [list(X), list(Y)]}
    return records


def test_rule_two_supports_a_position_on_a_bore_in_two_pieces_is_the_line_through_their_middles(syn):
    """The pitch arm's link bore through both tabs (2.2 and 2.0 long): each
    piece's middle -- 1.1 and 11.0 -- within half the callout across the axis,
    the span 9.9 between them, never each piece tipping over its own length."""
    r = only(zones(syn, "pos", two_piece_bore()))
    assert (r.rule, r.zone.kind) == ("two_supports", "axis_two_points")
    assert (r.zone.radius_a, r.zone.radius_b) == (pytest.approx(0.1), pytest.approx(0.1))
    assert r.zone.span == pytest.approx(11.0 - 1.1)
    assert r.frame.origin == pytest.approx((30.0, 0.0, (1.1 + 11.0) / 2.0))
    assert r.frame.direction == pytest.approx(Z)
    assert any("each piece's own tilt is not used" in n for n in r.notes)


def test_rule_two_supports_a_fit_in_a_bore_of_two_pieces_takes_half_its_clearance_at_each(syn):
    records = dict(RECORDS)
    records["syn:block@block_fit_bore"] = cylinder((0.0, 0.0), 0.0, 10.0, pieces=[2.0, 2.0])
    r = only(zones(syn, "pin_fit", records))
    assert (r.rule, r.zone.kind) == ("two_supports", "axis_two_points")
    assert r.zone.radius_a == pytest.approx((8.02 - 7.99) / 2.0) == r.zone.radius_b
    assert r.zone.span == pytest.approx(8.0)


def test_the_three_support_points_jeff_named_are_read_off_the_pieces():
    record = two_piece_bore()["syn:block@block_bore"]
    assert zr.SUPPORT_POINT == "middle" and zr.SUPPORT_POINTS == ("middle", "near_edge", "far_edge")
    spans = {at: math.dist(*zr.two_support_points(record, at)) for at in zr.SUPPORT_POINTS}
    assert spans == {"middle": pytest.approx(9.9), "near_edge": pytest.approx(7.8),
                     "far_edge": pytest.approx(12.0)}
    assert zr.two_support_points(RECORDS["syn:block@block_bore"]) is None
    with pytest.raises(ValueError, match="support point"):
        zr.two_support_points(record, "ends")


def test_rule_support_shift_a_position_on_a_bore_carrying_one_support_is_its_shift_alone(syn):
    """The plate's lug: the bore a shaft held at two places passes through on one
    side. Its shift moves the support's point; its tilt is not used -- not the
    tube's over its own 12, and not a composite's lower segment either."""
    supports = {"syn:block@block_bore": "pin"}
    r = only(zones(syn, "pos", supports=supports))
    assert (r.rule, r.zone.kind, r.zone.freedoms) == ("support_shift", "disk",
                                                      ("shift_1", "shift_2"))
    assert r.zone.radius == pytest.approx(0.1)
    assert r.modifier == "mmc"
    assert any("one support of pin" in n for n in r.notes)
    results = zones(syn, "composite", supports=supports)
    results = [x for x in results if x.statement.kind == "position"]
    assert [(x.status, x.rule) for x in results] == [("zone", "support_shift"),
                                                       ("no_zone", "support_shift")]
    assert results[0].zone == fd.Disk(0.1)
    assert "own tilt is not used" in results[1].detail
    (perp,) = zones(syn, "perp_axis", supports=supports)
    assert perp.status == "no_zone"


def test_rule_support_shift_a_fit_at_one_support_takes_half_its_clearance_across_the_axis(syn):
    r = only(zones(syn, "pin_fit", supports={"pin_fit": "pin"}))
    assert (r.rule, r.zone.kind) == ("support_shift", "disk")
    assert r.zone.radius == pytest.approx((8.02 - 7.99) / 2.0)
    assert r.frame.origin == pytest.approx((0.0, 0.0, 5.0))      # the bore's middle
    assert "the propagation draws the line" in r.needed


def test_rule_square_to_bore_takes_the_squareness_as_two_tilts_and_moves_nothing_else(syn):
    """2026-12-09, 215735-A's lug ear: an edge from a bore to a face square to
    it. The ``⊥ 0.05 F`` is the face's two tilts over its footprint, held from
    the bore; the ``±0.08`` is the ear's width (another feature) and the
    ``⌖ 0.2 A B C`` places the ear's centre plane from the datums, so neither is
    moved onto this edge -- both ``no_zone``, saying so."""
    results = zones(syn, "square_ear")
    assert [(r.statement.kind, r.status) for r in results] == [
        ("plus_minus", "no_zone"), ("position", "no_zone"), ("perpendicularity", "zone")]
    assert "a size of another feature" in results[0].detail
    assert "from its datum frame" in results[1].detail
    r = results[2]
    assert (r.rule, r.zone.kind, r.zone.freedoms) == ("square_to_bore", "orientation",
                                                      ("tilt_1", "tilt_2"))
    assert r.zone.width == pytest.approx(0.05)
    assert (r.zone.footprint.half_1, r.zone.footprint.half_2) == (20.0, 10.0)
    assert r.held_from == {"node": "syn:block@block_bore", "datums": ["F"]}
    # A ± and a ⊥ on an edge from one face to another are one zone, on the ±'s row.
    assert [(r.status, r.rule) for r in zones(syn, "two_bands")] ==         [("zone", "plus_minus"), ("no_zone", "face_orientation")]


def test_rule_square_to_bore_brute_forced_over_the_faces_corners(syn):
    """The zone, sampled: a tilt the face keeps within two planes 0.05 apart --
    every corner of its 40 x 20 footprint within the width of the others -- and
    the largest ``g . tilt`` over 40 000 such tilts reaches the closed form from
    below, for three directions of ``g``."""
    import random
    zone = only(zones(syn, "square_ear")).zone
    corners = [(sx * 20.0, sy * 10.0) for sx in (-1, 1) for sy in (-1, 1)]
    rng = random.Random(9)
    tilts = []
    for _ in range(40000):
        t1, t2 = rng.uniform(-0.003, 0.003), rng.uniform(-0.002, 0.002)
        lift = [w * t1 - u * t2 for u, w in corners]     # normal lift of each corner
        if max(lift) - min(lift) <= 0.05:
            tilts.append((t1, t2))
    for g in ({"tilt_1": 1.0}, {"tilt_2": -2.0}, {"tilt_1": 0.7, "tilt_2": 0.3}):
        best = max(g.get("tilt_1", 0.0) * t1 + g.get("tilt_2", 0.0) * t2 for t1, t2 in tilts)
        assert best <= zone.worst_case(g) + 1e-12
        assert best == pytest.approx(zone.worst_case(g), rel=2e-2)


def test_rule_straightness_per_length_is_the_rate_over_the_span_the_two_places_cover(syn):
    """A rate per inch is a band over the length the two places span: the pin's
    Ø over 4..30 and the far place over 30..40 span 36, so 0.004 per unit is a
    band of 0.144. An indicator reads twice the axis's offset, so the far
    place's centre is within half of it; a line element bows as far as the
    axis, so all of it; a printed overall caps the band. A disk: no tilt."""
    r = only(zones(syn, "straight", POSED))
    assert (r.rule, r.zone.kind, r.zone.freedoms) == ("straightness_per_length", "disk",
                                                      ("shift_1", "shift_2"))
    assert r.zone.radius == pytest.approx(0.004 * 36.0 / 2.0)
    assert r.feature == "syn:pin@pin_far" and r.held_from == {"node": "syn:pin@pin_od"}
    assert r.confidence == "inferred" and "36" in r.needed
    assert only(zones(syn, "straight_line", POSED)).zone.radius == pytest.approx(0.144)
    capped = only(zones(syn, "straight_capped", POSED))
    assert capped.zone.radius == pytest.approx(0.1) and "capped" in capped.size
    # A clevis round a middle place: the span is the clevis's, end to end.
    clevis = only(zones(syn, "straight_clevis", POSED))
    assert clevis.zone.radius == pytest.approx(0.003 * 20.0 / 2.0)


def test_rule_straightness_per_length_says_why_it_reads_no_length(syn):
    unread = only(zones(syn, "straight_unread", POSED), "gap")
    assert (unread.reason, "by eye" in unread.detail) == ("no_value", True)
    elsewhere = dict(POSED)
    elsewhere["syn:pin@pin_far"] = {**POSED["syn:pin@pin_far"],
                                    "occurrence": {"which": None, "instance_name": "pin.3",
                                                   "declared_absent": "pin.1"}}
    r = only(zones(syn, "straight", elsewhere), "gap")
    assert r.reason == "no_length" and "another occurrence" in r.detail and "pin.1" in r.detail
    pieces = dict(POSED)
    pieces["syn:pin@pin_far"] = {**POSED["syn:pin@pin_ends"]}
    pieces["syn:pin@pin_od"] = {**POSED["syn:block@block_guide_bore"],
                                "size": {**POSED["syn:block@block_guide_bore"]["size"],
                                         "piece_lengths": [2.0, 2.0, 2.0],
                                         "piece_gaps": [27.0, 27.0]}}
    r = only(zones(syn, "straight", pieces), "gap")
    assert r.reason == "no_length" and "measured in pieces, 3 and 2" in r.detail
    # A shank framed from its bore across a fit (a bolt with no mesh) is where
    # its bore is.
    mate = dict(POSED)
    mate["syn:pin@pin_far"] = {**POSED["syn:pin@pin_far"], "size": None, "source": "mate",
                               "mate": {"from": "syn:block@block_bore"}}
    mate["syn:block@block_bore"] = {**POSED["syn:block@block_bore"],
                                    "size": {**POSED["syn:block@block_bore"]["size"],
                                             "ends": [[0.0, 0.0, 30.0], [0.0, 0.0, 50.0]]}}
    r = only(zones(syn, "straight", mate))
    assert r.zone.radius == pytest.approx(0.004 * 46.0 / 2.0) and "block_bore" in r.needed


def test_rule_straightness_per_length_pairs_two_shanks_measured_in_pieces(syn):
    """2026-12-11: two bolts on one line (the clocking bolts, one each side of
    the pitch axis), each place a bore in two pieces -- the near place's at
    0..6 and 60..66, the far place's at 8..18 and 46..58. Each far piece is the
    same shank as the nearest near piece along the axis: 8..18 with 0..6 spans
    18, 46..58 with 60..66 spans 20, and the row reads the longer, 20 -- never
    the 66 the two bolts span end to end."""
    two = dict(POSED)
    two["syn:pin@pin_od"] = {**POSED["syn:pin@pin_od"], **cylinder((0.0, 0.0), 0.0, 66.0,
                                                                    pieces=[6.0, 6.0])}
    two["syn:pin@pin_far"] = {**POSED["syn:pin@pin_far"], **cylinder((0.0, 0.0), 8.0, 58.0,
                                                                      pieces=[10.0, 12.0])}
    r = only(zones(syn, "straight", two))
    # Each shank bows on its own (2026-12-11): the far place is the line
    # through its pieces, each within the band's share -- two_supports.
    assert (r.rule, r.zone.kind) == ("two_supports", "axis_two_points")
    assert (r.zone.radius_a, r.zone.radius_b) == pytest.approx((0.004 * 20.0 / 2.0,) * 2)
    assert "paired with the nearest" in r.size and "18, 20" in r.size
    # The pairing is by nearness, not by order: the far place's pieces listed
    # the other way along its axis pair the same.
    flipped = dict(two)
    far = flipped["syn:pin@pin_far"]
    flipped["syn:pin@pin_far"] = {**far, "direction": [0.0, 0.0, -1.0],
                                  "size": {**far["size"], "ends": far["size"]["ends"][::-1],
                                           "piece_lengths": [12.0, 10.0]}}
    assert only(zones(syn, "straight", flipped)).zone.radius_a == pytest.approx(0.04)


def test_rule_straightness_per_length_brute_forced_over_bowed_shanks(syn):
    """The indicator reading, sampled: a shank in the clevis (its two end pieces
    on the bolt's line) whose axis bows by any shape the indicator passes --
    twice its largest offset over the 20 within 0.06 -- moves the middle
    place's centre across the axis; the largest ``g . offset`` over 20 000 bows
    reaches the closed form from below."""
    import random
    zone = only(zones(syn, "straight_clevis", POSED)).zone
    band = 0.003 * 20.0
    rng = random.Random(1209)
    stations = [i / 20.0 for i in range(21)]
    g = (0.6, -0.8)
    best = 0.0
    for _ in range(20000):
        # A bow through both ends: a random mix of half-sines, scaled so the
        # indicator's reading (twice the largest offset) is the band at most.
        modes = [(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(3)]
        offs = [tuple(sum(m[k] * math.sin((j + 1) * math.pi * z) for j, m in enumerate(modes))
                      for k in range(2)) for z in stations]
        biggest = max(math.hypot(*o) for o in offs)
        scale = rng.uniform(0.0, 1.0) ** 0.1 * (band / 2.0) / biggest
        mid = offs[10]
        best = max(best, scale * (g[0] * mid[0] + g[1] * mid[1]))
    closed = zone.worst_case({"shift_1": g[0], "shift_2": g[1]})
    assert best <= closed + 1e-12
    assert best == pytest.approx(closed, rel=2e-2)


def test_every_rule_row_has_a_synthetic_test():
    names = {n for n in globals() if n.startswith("test_rule_")}
    for row in zr.RULES:
        assert any(n.startswith(f"test_rule_{row.id}_") for n in names), row.id


# --------------------------------------------------------------------------- #
# What the rows refuse                                                        #
# --------------------------------------------------------------------------- #


def test_a_composite_frame_is_one_zone_both_segments_at_once(syn):
    """⌖ Ø0.2 A B C over Ø0.1 A on one bore: the tube and the lower segment's
    orientation bound one deviation, so the position's row carries their
    intersection and the lower segment's statement is ``no_zone`` naming it."""
    results = zones(syn, "composite")
    assert [(r.status, r.rule) for r in results] == [
        ("no_zone", None), ("zone", "position"), ("no_zone", "axis_orientation")]
    both, lower = results[1], results[2]
    assert (both.zone.kind, both.zone.diameter, both.zone.orientation) == \
        ("axis_tube_and_orientation", pytest.approx(0.2), pytest.approx(0.1))
    assert both.zone.length == pytest.approx(12.0)
    assert lower.statement.segment == "lower" and lower.held_from == {"datums": ["A"]}
    assert "intersected with" in lower.detail
    assert any("the intersection of" in n for n in both.notes)
    assert not any("intersects" in n for n in both.notes)


def test_a_callout_kind_the_table_has_no_row_for_is_a_gap_naming_it(syn):
    r = only(zones(syn, "concentric"), "gap")
    assert (r.reason, r.detail) == ("no_rule", "the table has no row for a concentricity callout")


def test_a_plus_minus_reads_its_own_band_and_says_when_it_is_lopsided(syn):
    r = only(zones(syn, "lopsided"))
    assert r.zone.tolerance == pytest.approx(0.065)
    assert any("not symmetric" in n for n in r.notes)


def test_a_plus_minus_beside_another_statement_reads_its_own_band_not_the_edges(syn):
    """``10.00 ±0.10 with ⊥ 0.05 A`` on one face: the ± reads its own band, and
    since 2026-12-12 the two are one zone on its row, the ⊥'s ``no_zone``."""
    both, tilt = zones(syn, "two_bands")
    assert (both.zone.kind, both.zone.tolerance, both.zone.width) ==         ("slab_and_orientation", pytest.approx(0.1), pytest.approx(0.05))
    assert any("the edge's own band is +/-0.025" in n for n in both.notes)
    assert any("the intersection of 10.00 ±0.10 and ⊥ 0.05 A" in n for n in both.notes)
    assert (tilt.status, tilt.statement.text) == ("no_zone", "⊥ 0.05 A")
    assert tilt.detail.startswith("intersected with 10.00 ±0.10")


def test_a_plus_minus_on_an_edge_from_an_axis_is_not_the_slab_row(syn):
    r = only(zones(syn, "pm_from_bore"), "gap")
    assert (r.rule, r.reason) == ("plus_minus", "class_mismatch")


def test_a_feature_with_no_record_is_a_gap_never_a_guess(syn):
    r = only(zones(syn, "pm", records={}), "gap")
    assert r.reason == "no_frame" and r.size == "the band's half-width 0.1"
    r = only(zones(syn, "pin_bare", records={}), "gap")
    assert r.reason == "no_diameter"


def test_an_engaged_length_needs_both_spans(syn):
    records = dict(RECORDS)
    records["syn:pin@pin_od"] = {**RECORDS["syn:pin@pin_od"], "size": None,
                                 "size_absent": "its frame is its mate's"}
    r = only(zones(syn, "pin_fit", records), "gap")
    assert r.reason == "no_length" and "pin's span" in r.detail


def test_a_pin_framed_from_its_bore_across_the_fit_takes_the_bores_length(syn):
    """A bolt with no mesh is framed from the bore it passes through
    (``tan_link_bolt_in_flanged_bushing``): its engaged length is the bore's,
    and the row says so. Framed from some other mate, it is still a gap."""
    records = dict(RECORDS)
    mate = {"interface": "pin_fit", "from": "syn:block@block_fit_bore"}
    records["syn:pin@pin_od"] = {**RECORDS["syn:pin@pin_od"], "size": None, "source": "mate",
                                 "mate": mate, "size_absent": "its frame is its mate's"}
    r = only(zones(syn, "pin_fit", records))
    assert (r.zone.kind, r.zone.length) == ("axis_tube", pytest.approx(10.0))
    assert r.frame.origin == pytest.approx((0.0, 0.0, 5.0))
    assert "the bore's" in r.needed
    records["syn:pin@pin_od"]["mate"] = dict(mate, interface="some_other_fit")
    assert only(zones(syn, "pin_fit", records), "gap").reason == "no_length"


def test_which_end_of_a_fit_is_the_pin_is_read_off_the_node_id():
    assert zr._role("tan_link_mount_sealed_bushing_bore") == "hole"
    assert zr._role("pitch_arm_bolt_shank_at_near_tab") == "pin"
    assert zr._role("blade_root_pitch_arm_clocking_holes") == "hole"
    assert zr._role("pitch_link_lower_ball_centre") is None


# --------------------------------------------------------------------------- #
# The compound joint                                                          #
# --------------------------------------------------------------------------- #


def test_the_three_shapes_reduce_and_say_what_nothing_holds():
    keeps, free = zr.reduce_joint(["seat", "pilot", "pattern"])
    assert keeps == {"seat": ("shift_n", "tilt_1", "tilt_2"), "pilot": ("shift_1", "shift_2"),
                     "pattern": ("turn_n",)}
    assert free == ()
    keeps, free = zr.reduce_joint({"seat", "pilot"})
    assert keeps["pilot"] == ("shift_1", "shift_2") and free == ("turn_n",)
    keeps, free = zr.reduce_joint({"seat", "pattern"})
    assert keeps["pattern"] == ("shift_1", "shift_2", "turn_n") and free == ()


def test_a_set_that_is_not_a_shape_is_unreduced():
    assert zr.reduce_joint({"pilot", "pattern"}) == (None, ())
    assert zr.reduce_joint({"seat", "other"}) == (None, ())
    with pytest.raises(ValueError, match="unknown joint role"):
        zr.reduce_joint({"seat", "glue"})


def test_a_second_pilot_is_counted_and_never_reduced_as_the_first():
    """Two dowels and a seat is not seat + pilot: the shapes are keyed on how
    many of each role there are (the addendum on the five-joints issue)."""
    assert zr.role_counts(["pilot", "seat", "pilot"]) == (("seat", 1), ("pilot", 2))
    assert zr.reduce_joint(["seat", "pilot"])[0] is not None
    assert zr.reduce_joint(["seat", "pilot", "pilot"]) == (None, ())
    assert zr.reduce_joint(["seat", "pilot", "pattern", "pilot"]) == (None, ())


def test_every_freedom_a_shape_keeps_is_kept_once():
    for counts, keeps in zr.JOINT_SHAPES.items():
        held = [f for freedoms in keeps.values() for f in freedoms]
        assert len(held) == len(set(held)), counts
        assert set(keeps) == {role for role, _ in counts}
        assert all(n == 1 for _, n in counts)


def test_a_pilot_in_a_seat_pilot_pattern_joint_is_a_disk_with_its_tilts_held(syn):
    r = only(zones(syn, "cap_pilot"))
    assert (r.rule, r.zone.kind, r.zone.freedoms) == ("pin_in_bore", "disk", ("shift_1", "shift_2"))
    assert r.zone.radius == pytest.approx((30.03 - 29.98) / 2.0)
    assert r.needed.startswith("nothing")
    assert any("keeps its two shifts only" in n for n in r.notes)


@pytest.fixture(scope="module")
def model():
    return zr.load_model(TOPOLOGIES)


@pytest.mark.parametrize("parts", [
    ("hub", "tan_link_mount_215175_002"),
    ("tan_link_mount_215175_002", "gas_spring_mount_213668_002"),
], ids=["hub to mount", "mount to mount"])
def test_the_models_seat_pilot_pattern_joints_reduce(model, parts):
    joint = zr.joint_between(model.topologies["vpa_end_stop_v2"], *parts)
    assert joint.roles == frozenset({"seat", "pilot", "pattern"})
    assert joint.keeps == zr.JOINT_SHAPES[(("seat", 1), ("pilot", 1), ("pattern", 1))]
    assert joint.free == ()


def test_the_arm_sits_on_the_blade_root_by_seat_and_pilot_and_is_clocked_through_its_bolts(model):
    """Since 2026-12-02 the clocking fasteners are a part (Jeff: 'Yes NAS6304U10D
    are the clocking fasteners'), with a pattern fit on each side. The arm still
    meets the root by a seat, a pilot and its clocking pattern
    (`pitch_arm_clocking_holes_on_blade_root`): without the pattern the arm is
    held by the shoulder and the boss alone and its clocking holes' position
    turns nothing (review of 2026-12-03, blocker 1)."""
    topology = model.topologies["vpa_end_stop_v2"]
    joint = zr.joint_between(topology, "blade_root", "pitch_arm")
    assert joint.roles == frozenset({"seat", "pilot", "pattern"}) and joint.recognised
    for part in ("pitch_arm", "blade_root"):
        bolts = zr.joint_between(topology, part, "clocking_bolts_nas6304u10d")
        assert bolts.roles == frozenset({"pattern"}), part


def test_a_joint_the_reduction_does_not_know_is_flagged_on_its_fit(model):
    joint = zr.joint_between(model.topologies["vpa_end_stop_v2"],
                             "piston_head_upper_214698_002", "gas_spring_piston_214700_002")
    assert joint.roles == frozenset({"pilot", "pattern"}) and not joint.recognised
    r, = zr.edge_zones(model, "vpa_end_stop_v2", "piston_body_boss_in_upper_head_pilot", {})
    assert any("not a shape the reduction knows" in n for n in r.notes)


# --------------------------------------------------------------------------- #
# The callout reader                                                          #
# --------------------------------------------------------------------------- #


def statements(text, note_number=None):
    reading = zr.read_callout(text, note_number)
    assert reading.unread is None, reading.unread
    out = []
    for s in reading.statements:
        d = s.as_dict()
        d.pop("text")
        out.append((d.pop("kind"), d.pop("value", None), d))
    return out


def test_the_reader_says_what_it_could_not_read():
    reading = zr.read_callout("⌖ Ø0.2 A B mystery words")
    assert reading.unread == "mystery words" and not reading.read
    assert zr.read_callout(None).unread == "the citation quotes no callout"
    assert zr.read_callout("see note").unread == "see note"


def test_the_reader_takes_the_kind_from_the_field_where_there_is_one():
    reading = zr.read_callout("6. ⌓0.5 UNLESS OTHERWISE SPECIFIED.", 6)
    assert reading.source == "field"
    assert [(s.kind, s.value, s.note_number) for s in reading.statements] == [
        ("general_profile", 0.5, 6)]


def test_a_modifier_and_a_composite_segment_are_read():
    assert statements("⌖ Ø0.2Ⓜ A B C over Ø0.1 A") == [
        ("position", 0.2, {"modifier": "mmc", "diametral": True, "datums": ["A", "B", "C"]}),
        ("position", 0.1, {"segment": "lower", "diametral": True, "datums": ["A"]}),
    ]


# [real] -- every distinct callout text the end-stop study's edges cite, value by
# value. The texts are the committed model's; a re-worded citation reddens here.
REAL_CALLOUTS = [
    # 2026-12-11, the pitch link's length reads its machined link's sheet (handoff
    # the_fresh_reads_sure_findings_are_entered_in_the_model)
    ("106.0 (basic, boxed) with ⌖ Ø0.15 B on Ø 14.288 ±0.006", None, [
        ("basic", 106.0, {}),
        ("position", 0.15, {"diametral": True, "datums": ["B"]}),
        ("size", 14.288, {"plus": 0.006, "minus": 0.006, "diametral": True})]),
    ("Ø 4.826 ±0.010 (CF) with ⌖ Ø0.13Ⓛ A B C, 50.00 basic from datum B", None, [
        ("size", 4.826, {"plus": 0.01, "minus": 0.01, "diametral": True}),
        ("position", 0.13, {"modifier": "lmc", "diametral": True, "datums": ["A", "B", "C"]}),
        ("basic", 50.0, {"from_datum": "B"})]),
    ("2X Ø 6.35 ±0.01 with ⌖ Ø0.03Ⓛ A B, datum C", None, [
        ("size", 6.35, {"plus": 0.01, "minus": 0.01, "count": 2, "diametral": True}),
        ("position", 0.03, {"modifier": "lmc", "diametral": True, "datums": ["A", "B"]}),
        ("datum", None, {"datums": ["C"]})]),
    ("5X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B C over Ø0.1 A", None, [
        ("size", 7.95, {"plus": 0.015, "minus": 0.0, "count": 5, "diametral": True}),
        ("position", 0.2, {"diametral": True, "datums": ["A", "B", "C"]}),
        ("position", 0.1, {"segment": "lower", "diametral": True, "datums": ["A"]})]),
    ("61.40 (basic, boxed) with ⌖Ø0.1 B on Ø 14.288 +/-0.006", None, [
        ("basic", 61.4, {}),
        ("position", 0.1, {"diametral": True, "datums": ["B"]}),
        ("size", 14.288, {"plus": 0.006, "minus": 0.006, "diametral": True})]),
    ("Ø 12.290 ±0.010 with ⌖ Ø0.2 A B, datum C, INDIVIDUALLY", None, [
        ("size", 12.29, {"plus": 0.01, "minus": 0.01, "diametral": True}),
        ("position", 0.2, {"diametral": True, "datums": ["A", "B"]}),
        ("datum", None, {"datums": ["C"]})]),
    ("Ø 4.830 ±0.015 (CF) with ⌖ Ø0.03 A B", None, [
        ("size", 4.83, {"plus": 0.015, "minus": 0.015, "diametral": True}),
        ("position", 0.03, {"diametral": True, "datums": ["A", "B"]})]),
    ("3X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B, datum C", None, [
        ("size", 7.95, {"plus": 0.015, "minus": 0.0, "count": 3, "diametral": True}),
        ("position", 0.2, {"diametral": True, "datums": ["A", "B"]}),
        ("datum", None, {"datums": ["C"]})]),
    ("3X 4.06 ±0.08 with ⌖ 0.2 A B C over ⊥ 0.05 F, 3X INDIVIDUALLY", None, [
        ("plus_minus", 4.06, {"plus": 0.08, "minus": 0.08, "count": 3}),
        ("position", 0.2, {"datums": ["A", "B", "C"]}),
        ("perpendicularity", 0.05, {"datums": ["F"]})]),
    (".062 in / 1.575 mm, +.000/-.005 in (+.00/-.13 mm)", None, [
        ("plus_minus", 1.575, {"plus": 0.0, "minus": 0.13})]),
    ("79.00 ±0.10", None, [("plus_minus", 79.0, {"plus": 0.1, "minus": 0.1})]),
    ("76.86 ±0.10", None, [("plus_minus", 76.86, {"plus": 0.1, "minus": 0.1})]),
    # 2026-12-11: the lower head's lower face cites its own parallelism to A
    ("∥0.05 A", None, [("parallelism", 0.05, {"datums": ["A"]})]),
    ("5.00 ±0.05", None, [("plus_minus", 5.0, {"plus": 0.05, "minus": 0.05})]),
    ("113.67 (no tolerance printed); sheet 1 general-tolerance block X.XX = ±0.10", None, [
        ("plus_minus", 113.67, {"plus": 0.1, "minus": 0.1})]),
    ("6. ⌓0.5 UNLESS OTHERWISE SPECIFIED.", 6, [("general_profile", 0.5, {"note_number": 6})]),
    ("2.491 ±0.050", None, [("plus_minus", 2.491, {"plus": 0.05, "minus": 0.05})]),
    ("12. ⌓ 1 UNLESS OTHERWISE SPECIFIED.", 12, [("general_profile", 1.0, {"note_number": 12})]),
    ("82.154 ±0.020", None, [("plus_minus", 82.154, {"plus": 0.02, "minus": 0.02})]),
    # 2026-12-09, the hub's chain enters the study (handoff
    # the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps): an
    # unsigned upper limit, the (CC) flag and a between indicator are read.
    ("Ø 106.310 0.000/-0.025 (CC) with ⌖ Ø0.10Ⓛ A B C, datum E, 5X INDIVIDUALLY", None, [
        ("size", 106.31, {"plus": 0.0, "minus": 0.025, "diametral": True}),
        ("position", 0.1, {"modifier": "lmc", "diametral": True, "datums": ["A", "B", "C"]}),
        ("datum", None, {"datums": ["E"]})]),
    ("103.35 ±0.10", None, [("plus_minus", 103.35, {"plus": 0.1, "minus": 0.1})]),
    ("18.00 ±0.05", None, [("plus_minus", 18.0, {"plus": 0.05, "minus": 0.05})]),
    ("12.05 ±0.05 with ⏥ 0.05, datum F", None, [
        ("plus_minus", 12.05, {"plus": 0.05, "minus": 0.05}),
        ("flatness", 0.05, {}),
        ("datum", None, {"datums": ["F"]})]),
    ("⌖ Ø0.08 A B with ⌭ 0.03 (CC)", None, [
        ("position", 0.08, {"diametral": True, "datums": ["A", "B"]}),
        ("cylindricity", 0.03, {})]),
    ("Ø 64.000 -0.025/-0.051 with ⊥ Ø0.01 A, datum B", None, [
        ("size", 64.0, {"plus": -0.025, "minus": 0.051, "diametral": True}),
        ("perpendicularity", 0.01, {"diametral": True, "datums": ["A"]}),
        ("datum", None, {"datums": ["B"]})]),
    ("⌓ 0.05 B A, ⌓ 0.04 B, ⌓ 0.03 J↔K (CC)", None, [
        ("profile", 0.05, {"datums": ["B", "A"]}),
        ("profile", 0.04, {"datums": ["B"]}),
        ("profile", 0.03, {})]),
    ("⌓ 0.050 B A, ⌓ 0.040 B, ⌓ 0.024 J↔K", None, [
        ("profile", 0.05, {"datums": ["B", "A"]}),
        ("profile", 0.04, {"datums": ["B"]}),
        ("profile", 0.024, {})]),
    ("Ø 92.030 0.000/-0.022 (CC) with ⌖ Ø0.10Ⓛ A B C, datum D, 5X INDIVIDUALLY", None, [
        ("size", 92.03, {"plus": 0.0, "minus": 0.022, "diametral": True}),
        ("position", 0.1, {"modifier": "lmc", "diametral": True, "datums": ["A", "B", "C"]}),
        ("datum", None, {"datums": ["D"]})]),
    ("Ø 215.900 0.000/-0.050 with ⊥ Ø0.05 F", None, [
        ("size", 215.9, {"plus": 0.0, "minus": 0.05, "diametral": True}),
        ("perpendicularity", 0.05, {"diametral": True, "datums": ["F"]})]),
    ("Ø 5.50 ±0.10 with ⌖ Ø0.10Ⓜ A B C", None, [
        ("size", 5.5, {"plus": 0.1, "minus": 0.1, "diametral": True}),
        ("position", 0.1, {"modifier": "mmc", "diametral": True, "datums": ["A", "B", "C"]})]),
    # 2026-12-12, the blade's axial chain: the hub's two bearing shoulders apart
    # (handoff the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered)
    ("57.750 ±0.050", None, [("plus_minus", 57.75, {"plus": 0.05, "minus": 0.05})]),
]


def test_a_size_whose_two_limits_are_both_below_its_nominal_reads():
    """2026-12-11: 211395-007 prints the pitch arm's boss 'Ø 64.000
    -0.025/-0.051'. The upper limit is negative too: plus -0.025, minus 0.051,
    and the ⊥ frame after it still reads."""
    assert statements("Ø 64.000 -0.025/-0.051") == [
        ("size", 64.0, {"plus": -0.025, "minus": 0.051, "diametral": True})]


def test_an_unsigned_upper_limit_needs_its_lower_limits_minus_sign():
    """2026-12-09: 212966-006 prints 'Ø 106.310 0.000/-0.025'. Read as a size,
    and only with the minus: a bare 'Ø 12.0 1/2' is not a band."""
    assert statements("Ø 106.310 0.000/-0.025") == [
        ("size", 106.31, {"plus": 0.0, "minus": 0.025, "diametral": True})]
    assert zr.read_callout("Ø 12.0 1/2").unread is not None


@pytest.fixture(scope="module")
def study_callouts(model):
    out = {}
    for topology_id, edge_id in zr.study_edges(model, STUDY):
        ref = zr._raw_dimension(model, topology_id, edge_id).get("source_ref") or {}
        if ref.get("callout") is not None:
            out.setdefault(ref["callout"], ref.get("note_number"))
    return out


def test_real_the_pinned_texts_are_every_distinct_callout_the_study_cites(study_callouts):
    assert [text for text, _, _ in REAL_CALLOUTS] == list(study_callouts)


@pytest.mark.parametrize("text, note_number, expected", REAL_CALLOUTS,
                         ids=[t[:40] for t, _, _ in REAL_CALLOUTS])
def test_real_the_reader_on_each_callout_the_study_cites(study_callouts, text, note_number,
                                                          expected):
    assert study_callouts[text] == note_number
    got = statements(text, note_number)
    assert [(k, v) for k, v, _ in got] == [(k, pytest.approx(v)) if v is not None else (k, v)
                                           for k, v, _ in expected]
    for (_, _, have), (_, _, want) in zip(got, expected):
        assert set(have) == set(want)
        for key, value in want.items():
            assert have[key] == (pytest.approx(value) if isinstance(value, float) else value), key


def real_frames():
    if not FRAMES.exists():
        pytest.skip(f"[real] no frames projection at {FRAMES}")
    # frames.json's stamp names only the directory it was written to, so the
    # topologies this test pairs it with are named here.
    stale = stale_reason(FRAMES, extra=("docs/topologies",))
    if stale:
        pytest.skip(f"[real] frames.json was not built from this tree: {stale}")
    return json.loads(FRAMES.read_text(encoding="utf-8"))


def test_real_every_study_edge_returns_a_zone_or_a_gap(model):
    projection = real_frames()
    records = zr.index_frames(projection)
    edges = zr.study_edges(model, STUDY)
    assert set(edges) == {(e["topology_id"], e["edge"]) for e in projection["edges"]}
    for topology_id, edge_id in edges:
        results = zr.edge_zones(model, topology_id, edge_id, records)
        assert any(r.status in ("zone", "gap") for r in results), edge_id
        for r in results:
            json.dumps(r.as_dict())


def test_real_the_three_rules_of_2026_12_11_reach_their_rows(model):
    """The outboard bearing's band is a ``ruled_band`` disk of its re-derived
    half-width (MIL-B-7949E 4.5.2: each eccentricity is twice the offset); the
    tangential lug seat's squareness tilts the seat over its rectangle at its
    smallest reach; the clocking bolts' straightness pairs the two shanks in
    pieces and reads one shank's span, never both bolts end to end."""
    records = zr.index_frames(real_frames())
    (bearing,) = zr.edge_zones(model, "vpa_end_stop_v2", "blade_outboard_bearing_od_to_bore",
                               records)
    assert (bearing.status, bearing.rule, bearing.zone.kind) == ("zone", "ruled_band", "disk")
    assert bearing.zone.radius == pytest.approx((0.0012 / 2 + 0.0016 / 2 + 0.0015 / 2) * 25.4)
    seat = only(zr.edge_zones(model, "vpa_end_stop_v2",
                              "pitch_plate_tan_link_flanged_bushing_bore_to_seat", records))
    assert (seat.rule, seat.zone.kind) == ("square_to_bore", "orientation")
    assert seat.zone.footprint.shape == "rectangle" and "smallest reach" in seat.needed
    size = records[model.token("vpa_end_stop_v2", "pitch_plate_215735_001",
                               "tan_link_flanged_bushing_plate_seat")]["size"]
    assert 0.95 < size["reach_scale"] < 1.0
    (shank,) = zr.edge_zones(model, "vpa_end_stop_v2", "pitch_arm_clocking_bolt_shank_root_to_arm",
                             records)
    # Since 2026-12-11 each bolt bows on its own: the far place is the line
    # through its two pieces, each within the pair's share (two_supports).
    assert (shank.status, shank.rule) == ("zone", "two_supports")
    assert "paired with the nearest" in shank.size
    assert shank.zone.radius_a == shank.zone.radius_b
    assert shank.zone.radius_a < 0.003 * 20.0 / 2.0   # one shank of ~12, not ~70 end to end


#: The two rows Jeff's 2026-12-02 ruling reaches: the inboard race's fillet
#: from the boss (211395-007) and the outer race's groove from its outside
#: (212475-003-B), each ⌓ 0.04 B.
RULED_RACE_ROWS = ("blade_root_boss_to_inboard_bearing_race",
                   "blade_inboard_bearing_outer_race_od_to_raceway")


def test_real_the_two_race_profiles_are_read_radial_and_stop_on_their_frame(model):
    """Hand case 2 of ``two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap``:
    each row's ⌓ 0.04 B is a disk of radius 0.04 / 2 = 0.02 across the axis --
    once its race is bound about it. Until Jeff's click on blade 1's inboard race
    (``ISSUE_20261211_blade_1s_inboard_race_is_bound_on_the_outboard_seats_faces.md``)
    the race's frame is another blade's, so both stop on their frame and say
    how far off it is; never a disk in the wrong place."""
    records = zr.index_frames(real_frames())
    for edge_id in RULED_RACE_ROWS:
        wide, ruled_one, form = zr.edge_zones(model, "vpa_end_stop_v2", edge_id, records)
        assert (wide.status, form.status) == ("no_zone", "no_zone"), edge_id
        assert ruled_one.rule == "profile_radial", edge_id
        assert ruled_one.statement.value == pytest.approx(0.04)
        assert any("20261202T173820_lb9fv7" in n for n in ruled_one.notes)
        if ruled_one.status == "zone":
            assert (ruled_one.zone.kind, ruled_one.zone.radius) == ("disk", pytest.approx(0.02))
        else:
            assert ruled_one.reason == "frame_off_axis", edge_id
            assert "deg off it and its centre" in ruled_one.detail, edge_id


def test_real_every_ruled_zero_the_study_reaches_is_held(model):
    """The study's structural edges Jeff ruled zero (a 0 / 0 / 0 band, no
    callout) are each a held zone with its ruling's confidence: nine of the
    composed study's rows were ``no_callout_text`` gaps until 2026-12-04."""
    records = zr.index_frames(real_frames())
    ruled = []
    for topology_id, edge_id in zr.study_edges(model, STUDY):
        edge = model.topologies[topology_id].edge(edge_id)
        ref = zr._raw_dimension(model, topology_id, edge_id).get("source_ref") or {}
        # a ruled band with width (MS27642-52's, 2026-12-09) is a derivation
        # with no callout, not a zero: a ruled_band disk since 2026-12-11
        zero = edge.dimension is not None and edge.dimension.min == edge.dimension.max == 0.0
        if edge.kind == "structural" and ref.get("confidence") == RULED and zero:
            ruled.append(edge_id)
            r, = zr.edge_zones(model, topology_id, edge_id, records)
            assert (r.status, r.rule, r.zone.kind, r.confidence) == (
                "zone", "ruled_zero", "none", RULED), (edge_id, r.as_dict())
    assert len(ruled) >= 9, ruled


# --------------------------------------------------------------------------- #
# Paired against the document; held to the one-fold rule                      #
# --------------------------------------------------------------------------- #


def doc_section(heading):
    text = DOC.read_text(encoding="utf-8")
    at = text.index(f"\n## {heading}\n")
    end = text.find("\n## ", at + 1)
    return text[at:end if end > 0 else len(text)]


def test_the_doc_carries_the_rule_table_row_for_row():
    section = doc_section("A callout is a zone")
    rows = re.findall(r"^\| `([a-z_]+)` \|[^|]*\|[^|]*\| `([a-z_]+)` \|[^|]*\|[^|]*\|$",
                      section, re.M)
    assert rows == [(r.id, r.zone) for r in zr.RULES], (
        "docs/DAG_TOPOLOGY.md, 'A callout is a zone', and zone_rules.RULES disagree: "
        "the constant is the definition; the doc's table is what a reader reads")


@pytest.mark.parametrize("anchor, constant", [
    ("`kind` on a callout statement is one of ", zr.CALLOUT_KINDS),
    ("A gap's reason is one of ", zr.GAP_REASONS),
], ids=["callout kinds", "gap reasons"])
def test_the_doc_spells_the_vocabularies(anchor, constant):
    section = doc_section("A callout is a zone")
    at = section.index(anchor) + len(anchor)
    start = section.index("`", at)
    words = tuple(w.strip() for w in re.sub(
        r"\s+", " ", section[start + 1:section.index("`", start + 1)]).split("|"))
    assert words == constant, anchor


def test_zone_rules_combines_no_element_values_outside_fold():
    fields = element_value_fields()
    source = ZONE_RULES_PY.read_text(encoding="utf-8")
    assert combining_sites(source, fields) == ()
    planted = source + "\n\ndef planted(a, b):\n    return a.max - b.min\n"
    assert [s.function for s in combining_sites(planted, fields)] == ["planted"]


def test_every_rule_names_a_zone_with_a_closed_form_and_every_fit_word_a_rule():
    assert all(r.zone in fd.ZONE_KINDS for r in zr.RULES)
    assert set(zr.FIT_RULES.values()) <= set(zr.RULE_IDS)
    assert set(zr.REDUCIBLE_RULES) <= set(zr.RULE_IDS)


# --------------------------------------------------------------------------- #
# A part held by several: one rule per shape, each on the model's own part    #
# --------------------------------------------------------------------------- #


def held_candidates(model, part, partners):
    """Every interface of ``part`` with each of ``partners``, as ``hold_part``
    takes them (the propagation picks the partners nearer the root)."""
    topology = model.topologies["vpa_end_stop_v2"]
    return [(partner, role, member) for partner in partners
            for role, member in zr.joint_between(topology, part, partner).members]


def test_held_a_press_fit_holds_its_part_and_the_seat_beside_it_adds_none(model):
    """The pitch link's flanged bushing, pressed into the plate and seated on it
    by its flange, under the race's face and around the bolt (Jeff's ruling,
    2026-12-02: the plate's flanged bushings are press fits)."""
    h = zr.hold_part("flanged_bushing_nas77a3_015a", held_candidates(
        model, "flanged_bushing_nas77a3_015a",
        ["pitch_plate_215735_001", "pitch_link_upper_inner_race", "bolt_nas6403u11d"]))
    assert h.shape.id == "press"
    assert [(p, r, m) for p, r, m, _ in h.members] == [
        ("pitch_plate_215735_001", "press", "pitch_link_flanged_bushing_press_fit")]
    assert h.members[0][3] == fd.FREEDOM_LABELS


def test_held_a_seat_and_a_pilot_on_one_part_hold_it_and_its_other_pilot_holds_nothing(model):
    """The NAS8703 bolt: its head on the pitch arm and its shank in the arm's
    link bore. The race it passes through is held by it, not it by the race."""
    h = zr.hold_part("bolt_nas8703du8", held_candidates(
        model, "bolt_nas8703du8", ["pitch_arm", "pitch_link_lower_inner_race"]))
    assert h.shape.id == "seat_pilot"
    assert {m: keeps for _, _, m, keeps in h.members} == {
        "pitch_arm_bolt_head_seat": zr.SEAT_KEEPS, "pitch_arm_bolt_in_link_bore": zr.PILOT_KEEPS}


@pytest.mark.parametrize("race, partners", [
    ("pitch_link_upper_inner_race",
     ["flanged_bushing_nas77a3_015a", "bushing_214820_002", "bolt_nas6403u11d"]),
    ("pitch_link_lower_inner_race", ["pitch_arm", "bolt_nas8703du8"]),
    ("tan_link_upper_inner_race",
     ["flanged_bushing_nas77a3_015a_tan_link", "straight_bushing_214820_002", "bolt_nas6403u14d"]),
], ids=["pitch link race, plate lug", "pitch link race, arm tabs", "tangential link race"])
def test_held_a_race_clamped_between_two_faces_is_held_by_them_and_located_by_its_bolt(
        model, race, partners):
    """Two seats (one part's two tabs, or a flange and a spacer) hold the normal
    shift and both tilts; the bolt, a third part, the two shifts across it."""
    h = zr.hold_part(race, held_candidates(model, race, partners))
    assert h.shape.id == "clamped"
    roles = sorted((r, keeps) for _, r, _, keeps in h.members)
    assert roles == [("pilot", zr.PILOT_KEEPS), ("seat", zr.SEAT_KEEPS), ("seat", zr.SEAT_KEEPS)]


@pytest.mark.parametrize("race, partners, held, floating", [
    ("tan_link_upper_inner_race",
     ["flanged_bushing_nas77a3_015a_tan_link", "straight_bushing_214820_002", "bolt_nas6403u14d"],
     "tan_link_upper_inner_race_flange_seat", "tan_link_upper_inner_race_clamp_seat"),
    ("pitch_link_upper_inner_race",
     ["flanged_bushing_nas77a3_015a", "bushing_214820_002", "bolt_nas6403u11d"],
     "pitch_link_upper_inner_race_flange_seat", "pitch_link_upper_inner_race_clamp_seat"),
], ids=["tangential link race", "pitch link race"])
def test_held_a_clamp_with_one_floating_face_follows_the_face_held_along_the_bolt(
        model, race, partners, held, floating):
    """2026-12-09: the flanged bushing is pressed into the plate; the straight
    bushing is held by its transition fit alone (a pilot keeps no shift along
    it), so nothing but the clamp holds it along the bolt. The flange's face
    keeps the normal shift and both tilts; the straight bushing's keeps none --
    it follows the race. Both faces held, or neither, is still ``clamped``."""
    topology = model.topologies["vpa_end_stop_v2"]
    flanged, straight, bolt = partners
    holds = {flanged: zr.hold_part(flanged, held_candidates(model, flanged,
                                                            ["pitch_plate_215735_001"])),
             straight: zr.hold_part(straight, held_candidates(model, straight,
                                                              ["pitch_plate_215735_001"]))}
    assert holds[flanged].shape.id == "press" and holds[straight].flag == "no_shape"
    assert zr.held_along(holds[flanged]) and not zr.held_along(holds[straight])
    clamp = zr.hold_part(race, held_candidates(model, race, partners))
    h = zr.float_clamp(clamp, holds)
    assert h.shape.id == "clamped_one_floating"
    assert {m: keeps for _, _, m, keeps in h.members if m in (held, floating)} == {
        held: zr.SEAT_KEEPS, floating: ()}
    both = dict(holds, **{straight: holds[flanged]})
    assert zr.float_clamp(clamp, both).shape.id == "clamped"
    assert zr.float_clamp(clamp, {}).shape.id == "clamped"    # neither in the body: both held
    assert topology.part(race) is not None


def test_held_a_seat_on_one_part_and_a_pilot_and_pattern_on_another_hold_together(model):
    """The upper piston head: seated on the lower head, bolted to the piston
    body about its boss -- the five-joints issue's first row."""
    h = zr.hold_part("piston_head_upper_214698_002", held_candidates(
        model, "piston_head_upper_214698_002",
        ["piston_head_lower_214699_002", "gas_spring_piston_214700_002"]))
    assert h.shape.id == "seated_and_located"
    assert {r: (p, keeps) for p, r, _, keeps in h.members} == {
        "seat": ("piston_head_lower_214699_002", zr.SEAT_KEEPS),
        "pilot": ("gas_spring_piston_214700_002", zr.PILOT_KEEPS),
        "pattern": ("gas_spring_piston_214700_002", ("turn_n",))}


def test_held_a_shaft_held_at_two_places_is_two_supports_when_it_is_the_pin_of_both(model):
    """The pitch link's bolt passes the flanged bushing and the straight bushing
    (the race it carries is held by it): two pilots on two parts, the bolt the
    pin of both -- a shaft held at two places (2026-12-02). Each keeps the two
    shifts across the axis at its own support; the line through the two is the
    propagation's. Without the pins named it is still flagged."""
    candidates = held_candidates(model, "bolt_nas6403u11d",
                                 ["flanged_bushing_nas77a3_015a", "bushing_214820_002"])
    pins = {"pitch_link_bolt_in_flanged_bushing", "pitch_link_bolt_in_straight_bushing"}
    h = zr.hold_part("bolt_nas6403u11d", candidates, pins)
    assert h.shape.id == "two_supports"
    assert {m: keeps for _, _, m, keeps in h.members} == {m: zr.PILOT_KEEPS for m in pins}
    h = zr.hold_part("bolt_nas6403u11d", candidates)
    assert (h.shape, h.flag) == (None, "second_pilot")
    assert "pilot pitch_link_bolt_in_flanged_bushing (flanged_bushing_nas77a3_015a)" in h.words()


def test_held_a_part_with_a_pattern_on_each_of_two_parts_is_two_patterns(model):
    """The clocking bolts: a fastener pattern in the arm's holes and another in
    the root's (2026-12-09). Anything else beside a pattern on each -- a seat, a
    pilot, a second pattern on one of the parts -- is not this shape."""
    h = zr.hold_part("clocking_bolts_nas6304u10d", held_candidates(
        model, "clocking_bolts_nas6304u10d", ["blade_root", "pitch_arm"]))
    assert h.shape.id == "two_patterns"
    assert {p: (r, keeps) for p, r, _, keeps in h.members} == {
        p: ("pattern", ("shift_1", "shift_2", "turn_n")) for p in ("blade_root", "pitch_arm")}
    # Two patterns on one part are a compound joint's business, not two parts'.
    assert zr.hold_part("x", [("a", "pattern", "p1"), ("a", "pattern", "p2")]).shape is None
    # A pattern on one part and a pilot on the other: no shape, still refused.
    h = zr.hold_part("x", [("a", "pattern", "p1"), ("b", "pilot", "p2")], {"p2"})
    assert (h.shape, h.flag) == (None, "no_shape")
    # A pattern and a seat on two parts: refused as before.
    h = zr.hold_part("x", [("a", "pattern", "p1"), ("b", "seat", "s1")])
    assert (h.shape, h.flag) == (None, "no_shape")
    # A press on one side holds the part whatever the pattern on the other does.
    h = zr.hold_part("x", [("a", "pattern", "p1"), ("b", "press", "pr1")])
    assert h.shape.id == "press"


def test_held_a_set_no_shape_names_is_flagged_and_says_what_it_is():
    h = zr.hold_part("x", [("a", "seat", "s1"), ("b", "pattern", "p1")])
    assert (h.shape, h.flag) == (None, "no_shape")
    # A bushing in a bore with a bolt through it: two pilots, the pin of one.
    h = zr.hold_part("x", [("a", "pilot", "od_in_bore"), ("b", "pilot", "bolt_in_bore")],
                     {"od_in_bore"})
    assert h.flag == "second_pilot"
    # Two pilots on one part are not two supports either.
    h = zr.hold_part("x", [("a", "pilot", "p1"), ("a", "pilot", "p2")], {"p1", "p2"})
    assert h.flag == "second_pilot"
    h = zr.hold_part("x", [("a", "seat", "s1"), ("a", "pilot", "p1"), ("b", "seat", "s2"),
                           ("b", "pilot", "p2")])
    assert h.flag == "second_pilot"
    # A clamp's pilot on a part one of its faces is on is not a clamp.
    h = zr.hold_part("x", [("a", "seat", "s1"), ("b", "seat", "s2"), ("b", "pilot", "p1")])
    assert h.shape.id == "seat_pilot" and {m for _, _, m, _ in h.members} == {"s2", "p1"}
    h = zr.hold_part("x", [("a", "seat", "s1"), ("a", "seat", "s2"), ("a", "pilot", "p1")])
    assert h.flag == "no_shape"


def test_every_held_shape_has_a_test_naming_the_models_part_that_is_it():
    names = {n for n in globals() if n.startswith("test_held_")}
    source = Path(__file__).read_text(encoding="utf-8")
    for shape in zr.HELD_SHAPES:
        if shape.id == "seat_pattern":
            continue    # no part of the end-stop model is this shape (its example says so)
        part = shape.example.split(",")[0].split(" ")[0]
        assert part in source, (shape.id, part)
    assert len(names) >= len(zr.HELD_SHAPES) - 1
    assert zr.HELD_SHAPE_IDS == tuple(s.id for s in zr.HELD_SHAPES)
    for shape in zr.HELD_SHAPES:
        assert set(shape.keeps) == {r for r, _ in shape.roles}, shape.id


def test_an_open_edge_says_why_in_its_own_words(model):
    """2026-12-09: an edge whose sheet leaves it unplaced names the sheet in its
    ``open`` field, and its ``no_value`` gap reads it; an edge without one keeps
    the plain words."""
    (r,) = zr.edge_zones(model, "vpa_end_stop_v2", "hub_boss_to_tan_link_mount_fasteners", {})
    assert (r.status, r.reason) == ("gap", "no_value")
    assert r.detail.startswith("Neither 212966-006 A nor 212966-007 A.1 places the Ø 215.900 boss")
    raw = model.raw_edges["vpa_end_stop_v2"]
    plain = next(e for e, d in raw.items()
                 if d.get("kind") == "structural" and "dimension" not in d
                 and "open" not in d and "per_length" not in d)
    (r,) = zr.edge_zones(model, "vpa_end_stop_v2", plain, {})
    assert (r.reason, r.detail) == ("no_value", "the edge carries no band")
