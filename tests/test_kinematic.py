"""The kinematic study: a published sweep's Jacobian folded as tolerance sensitivities.

Added 2026-10-16 by handoff ``a_kinematic_study_folds_the_sweeps_jacobian``.
Value-level against a committed synthetic sweep (``tests/fixtures/kinematic/``:
three points, two measures, four parameters, hand-chosen entries) whose expected
intervals are derived by hand below, plus a ``[real]`` pin of the first study
against linkage run P2 by absolute path, skipped where that file is absent.
"""

from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

import pytest

from tests.test_thermal_exception_list import combining_sites, element_value_fields
from tolerance_stack.topology import load_topology
from tolerance_stack.kinematic import (
    DIRECTION_UNITS,
    LINKAGE_LENGTH_UNITS,
    PARAMETER_KINDS,
    ROW_KINDS,
    KinematicStudyError,
    STOP_STACK_HANDOFF,
    COMPOSED_ROW_KINDS,
    check_at_stop,
    compose_at_stop,
    composed_check,
    contributor_term,
    envelope,
    fold_at,
    fold_at_stop,
    load_kinematic_study,
    parameter_unit,
    range_between_stops,
    rss_check_at_stop,
    stop_index,
    zone_coefficient,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "kinematic"
FIXTURE_TOPOLOGIES = FIXTURE / "topologies"
FIXTURE_STUDY = FIXTURE_TOPOLOGIES / "kinematic_study_fixture.json"
FIXTURE_DATA = FIXTURE / "data_root"
FIXTURE_RUN = FIXTURE_DATA / "inbox" / "linkage-sweeps" / "kin-fixture-run.json"
KINEMATIC_PY = REPO_ROOT / "tolerance_stack" / "kinematic.py"
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import build_kinematic_projection as builder  # noqa: E402

REAL_STUDY = (REPO_ROOT / "docs" / "topologies"
              / "kinematic_study_vpa_pitch_linkage_blade_pitch_at_the_stops.json")
REAL_DATA = Path(r"C:\workspace\tolstack\data")
REAL_RUN = REAL_DATA / "inbox" / "linkage-sweeps" / "vpa-pitch-p2-20261105-204957.json"


def load_fixture():
    return load_kinematic_study(FIXTURE_STUDY, FIXTURE_DATA, FIXTURE_TOPOLOGIES)


def copy_fixture(tmp_path: Path, study_edit=None, sweep_edit=None):
    """A writable copy of the fixture tree, with optional edits to its two JSONs."""
    root = tmp_path / "kinematic"
    shutil.copytree(FIXTURE, root)
    study_path = root / "topologies" / FIXTURE_STUDY.name
    run_path = root / "data_root" / "inbox" / "linkage-sweeps" / FIXTURE_RUN.name
    for path, edit in ((study_path, study_edit), (run_path, sweep_edit)):
        if edit is not None:
            data = json.loads(path.read_text(encoding="utf-8"))
            edit(data)
            path.write_text(json.dumps(data), encoding="utf-8")
    return study_path, root / "data_root", root / "topologies"


# --------------------------------------------------------------------------- #
# 1. the fold, by hand                                                        #
# --------------------------------------------------------------------------- #

#: Per point: the band contributor ``link_length`` (min -0.1, max +0.3,
#: asymmetric on purpose so the sign is visible in the interval) weighted by
#: J_length, and the sphere contributor (radius 0.02) weighted by the norm of
#: J over link.point_a[0..2].
#:
#:   point 0: J_len = 2    -> [-0.2, 0.6], mid 0.1 x 2 = 0.2, half 0.4
#:            J_pt = (3,4,0), norm 5 -> +-0.1
#:            worst [-0.3, 0.7]; RSS centre 0.2, half sqrt(0.4^2 + 0.1^2)
#:   point 1: J_len = -1   -> [-0.3, 0.1] (the sign swaps which end is which)
#:            J_pt = (0,0,2), norm 2 -> +-0.04
#:            worst [-0.34, 0.14]; RSS centre -0.1, half sqrt(0.2^2 + 0.04^2)
#:   point 2: J_len = 0.5  -> [-0.05, 0.15]
#:            J_pt = (2,4,4), norm 6 -> +-0.12
#:            worst [-0.17, 0.27]; RSS centre 0.05, half sqrt(0.1^2 + 0.12^2)
HAND = {
    0: (-0.3, 0.7, 0.2, math.sqrt(0.4 ** 2 + 0.1 ** 2)),
    1: (-0.34, 0.14, -0.1, math.sqrt(0.2 ** 2 + 0.04 ** 2)),
    2: (-0.17, 0.27, 0.05, math.sqrt(0.1 ** 2 + 0.12 ** 2)),
}


@pytest.mark.parametrize("point", sorted(HAND))
def test_the_fixture_folds_to_the_hand_derived_interval_at_every_point(point):
    study, sweep = load_fixture()
    result = fold_at(study, sweep, point)
    lo, hi, centre, half = HAND[point]
    assert result.interval.nominal == pytest.approx(0.0, abs=1e-12)
    assert result.interval.min == pytest.approx(lo, abs=1e-12)
    assert result.interval.max == pytest.approx(hi, abs=1e-12)
    assert result.interval.rss_center == pytest.approx(centre, abs=1e-12)
    assert result.interval.rss_half == pytest.approx(half, abs=1e-12)
    assert result.nominal == sweep.measure_values["angle"][point]
    assert result.driver_value == sweep.driver_values[point]


def test_the_envelope_is_one_fold_per_point_in_artifact_order():
    study, sweep = load_fixture()
    env = envelope(study, sweep)
    assert [p.index for p in env] == [0, 1, 2]
    assert [p.interval.max for p in env] == pytest.approx([HAND[i][1] for i in range(3)])


def test_the_table_ranks_by_coefficient_times_half_band():
    """Point 2 is where the sphere (6 x 0.02 = 0.12) overtakes the band
    (0.5 x 0.2 = 0.1); points 0 and 1 rank the other way round."""
    study, sweep = load_fixture()
    order = {i: [r.contributor.edge for r in fold_at(study, sweep, i).rows] for i in range(3)}
    assert order[0] == ["link_length", "plate_attach_position"]
    assert order[2] == ["plate_attach_position", "link_length"]
    top = fold_at(study, sweep, 2).rows[0]
    assert top.magnitude == pytest.approx(0.12)


# --------------------------------------------------------------------------- #
# 2. the zones                                                                #
# --------------------------------------------------------------------------- #

def test_a_sphere_coefficient_is_the_norm_and_a_band_sign_follows_the_jacobian():
    assert zone_coefficient("sphere", (3.0, 4.0, 0.0)) == (1, 5.0)
    assert zone_coefficient("sphere", (-3.0, -4.0, 0.0)) == (1, 5.0)
    assert zone_coefficient("disk", (-6.0, 8.0)) == (1, 10.0)
    assert zone_coefficient("band", (2.5,)) == (1, 2.5)
    assert zone_coefficient("band", (-2.5,)) == (-1, 2.5)

    study, sweep = load_fixture()
    band, sphere = study.contributors
    for point, expected_sign in ((0, 1), (1, -1), (2, 1)):
        entries = sweep.entries("angle", band.parameters, point)
        term = contributor_term(band, entries)
        assert term.sign == expected_sign
        assert term.weight == pytest.approx(entries[0])
        assert term.element is band.dimension      # the cited band, unchanged
    sphere_term = contributor_term(sphere, sweep.entries("angle", sphere.parameters, 0))
    assert (sphere_term.sign, sphere_term.coefficient) == (1, pytest.approx(5.0))


def test_a_zone_with_zero_sensitivity_enters_no_term_and_says_so(tmp_path):
    def zero_the_sphere_at_point_1(data):
        rows = data["sensitivity"]["by_measure"]["angle"]
        rows[3][1] = 0.0
    study_path, data_root, topologies = copy_fixture(tmp_path, sweep_edit=zero_the_sphere_at_point_1)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    rows = {r.contributor.edge: r for r in fold_at(study, sweep, 1).rows}
    assert rows["plate_attach_position"].kind == "zero_sensitivity"
    assert rows["plate_attach_position"].term is None
    assert fold_at(study, sweep, 1).interval.max == pytest.approx(0.1)
    assert {r.kind for r in rows.values()} <= set(ROW_KINDS)


# --------------------------------------------------------------------------- #
# 3. cite or gap                                                              #
# --------------------------------------------------------------------------- #

def test_an_unresolvable_band_is_a_gap_row_and_contributes_no_term(tmp_path):
    def point_the_sphere_at_an_unbanded_edge(data):
        data["contributors"][1]["dimension_ref"]["edge"] = "plate_attach_unbanded"
    study_path, data_root, topologies = copy_fixture(
        tmp_path, study_edit=point_the_sphere_at_an_unbanded_edge)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    result = fold_at(study, sweep, 0)
    gap = [r for r in result.rows if r.kind == "gap"]
    assert [r.contributor.edge for r in gap] == ["plate_attach_position"]
    assert gap[0].term is None and gap[0].magnitude is None
    assert gap[0].coefficient == pytest.approx(5.0)      # its sensitivity still shows
    assert result.rows[-1] is gap[0]                    # gaps rank last
    assert result.gap_count == 1
    assert (result.interval.min, result.interval.max) == pytest.approx((-0.2, 0.6))


def test_a_contributor_with_no_band_and_no_gap_reason_is_refused(tmp_path):
    def drop_the_ref(data):
        del data["contributors"][1]["dimension_ref"]
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=drop_the_ref)
    with pytest.raises(KinematicStudyError, match="no `gap` saying why"):
        load_kinematic_study(study_path, data_root, topologies)

    def authored_gap(data):
        del data["contributors"][1]["dimension_ref"]
        data["contributors"][1]["gap"] = "no drawing read yet"
    study_path, data_root, topologies = copy_fixture(tmp_path / "b", study_edit=authored_gap)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    assert study.contributors[1].is_gap


def test_a_band_that_is_not_variation_only_is_refused(tmp_path):
    def inline_full_value(data):
        c = data["contributors"][0]
        del c["dimension_ref"]
        c["dimension"] = {"id": "len", "name": "len", "nominal": 100.0, "min": 99.9,
                          "max": 100.1, "source_ref": {"kind": "assumed", "confidence": "untraced"}}
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=inline_full_value)
    with pytest.raises(KinematicStudyError, match="variation about the sweep's own nominal"):
        load_kinematic_study(study_path, data_root, topologies)


# --------------------------------------------------------------------------- #
# 4. labels and features                                                      #
# --------------------------------------------------------------------------- #

def test_a_label_the_artifact_lacks_refuses_to_load_and_names_it(tmp_path):
    def misspell(data):
        data["contributors"][0]["parameters"] = ["link.Length"]
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=misspell)
    with pytest.raises(KinematicStudyError, match=r"no parameter 'link\.Length'"):
        load_kinematic_study(study_path, data_root, topologies)


def _features(data, plate_node="plate_attach"):
    data["geometry"]["features"] = [
        {"label": "link.length", "topology": "kin_fixture", "edge": "link_length",
         "component": None, "body": None},
        *({"label": f"link.point_a[{k}]", "topology": "kin_fixture", "node": plate_node,
           "component": "xyz"[k], "body": "plate"} for k in range(3)),
    ]


def test_geometry_features_when_present_and_agreeing_are_read(tmp_path):
    study_path, data_root, topologies = copy_fixture(tmp_path, sweep_edit=_features)
    study, _ = load_kinematic_study(study_path, data_root, topologies)
    assert [c.feature_source for c in study.contributors] == ["artifact", "artifact"]
    study, _ = load_fixture()
    assert [c.feature_source for c in study.contributors] == ["authored", "authored"]


def test_geometry_features_disagreeing_with_an_authored_label_refuses(tmp_path):
    study_path, data_root, topologies = copy_fixture(
        tmp_path, sweep_edit=lambda d: _features(d, plate_node="plate_bore"))
    with pytest.raises(KinematicStudyError, match=r"label 'link\.point_a\[0\]'"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_missing_run_is_a_refusal_naming_the_path(tmp_path):
    def other_run(data):
        data["sweep"]["run_id"] = "no-such-run"
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=other_run)
    with pytest.raises(KinematicStudyError, match="no-such-run.json"):
        load_kinematic_study(study_path, data_root, topologies)


# --------------------------------------------------------------------------- #
# 4b. a band's units against the column it scales                             #
# --------------------------------------------------------------------------- #

def _extra_parameters(*labels):
    """A sweep edit appending ``labels`` to the sensitivity table, entry 1.0."""
    def edit(data):
        for label in labels:
            data["sensitivity"]["parameters"].append(label)
            for rows in data["sensitivity"]["by_measure"].values():
                rows.append([1.0, 1.0, 1.0])
    return edit


def _inline(units, half=0.01):
    """An inline band about 0.0, cited, in ``units`` (``None``: no `units` key)."""
    dim = {"id": "b", "name": "b", "nominal": 0.0, "min": -half, "max": half,
           "source_ref": {"kind": "drawing", "document": "fixture.pdf",
                          "confidence": "traced"}}
    out = {"dimension": dim}
    if units is not None:
        out["units"] = units
    return out


def _added_contributor(zone, parameters, band):
    def edit(data):
        data["contributors"].append({
            "edge": "plate_attach_unbanded", "parameters": list(parameters),
            "feature": {"node": "plate_attach"}, "zone": zone, **band})
    return edit


def test_every_parameter_kind_has_a_unit_and_a_label_that_reads_as_it():
    study, sweep = load_fixture()
    assert parameter_unit(sweep, "link.point_a[2]") == ("length", LINKAGE_LENGTH_UNITS)
    assert parameter_unit(sweep, "link.length") == ("length", LINKAGE_LENGTH_UNITS)
    assert parameter_unit(sweep, "link.axis_a[0]") == ("direction", DIRECTION_UNITS)
    assert parameter_unit(sweep, "link.w_b[1]") == ("direction", DIRECTION_UNITS)
    assert parameter_unit(sweep, "drive.value") == ("driver", "mm")
    assert parameter_unit(sweep, "link.spring_rate") == (None, None)
    assert {parameter_unit(sweep, label)[0] for label in
            ("link.length", "link.axis_a[0]", "drive.value")} == set(PARAMETER_KINDS)
    # The fixture's own bands are mm on mm columns, so it loads as before.
    assert [c.band_units for c in study.contributors] == ["mm", "mm"]


def test_an_inch_band_on_a_millimetre_column_is_refused_naming_the_contributor(tmp_path):
    def inch_band(data):
        c = data["contributors"][0]
        del c["dimension_ref"]
        c.update(_inline("in"))
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=inch_band)
    with pytest.raises(KinematicStudyError,
                       match=r"contributor 'link_length'.s band is in 'in', but label "
                             r"'link\.length' is a length parameter in 'mm'"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_millimetre_band_on_direction_components_is_refused_and_names_the_length_it_needs(
        tmp_path):
    """The bushing-tipping case: a disk on an axis's components, banded by a
    clearance borrowed from an mm topology."""
    study_path, data_root, topologies = copy_fixture(
        tmp_path,
        study_edit=_added_contributor(
            "disk", ["link.axis_a[0]", "link.axis_a[1]"],
            {"dimension_ref": {"topology": "kin_fixture", "edge": "plate_attach_position"}}),
        sweep_edit=_extra_parameters("link.axis_a[0]", "link.axis_a[1]"))
    with pytest.raises(KinematicStudyError) as refused:
        load_kinematic_study(study_path, data_root, topologies)
    message = str(refused.value)
    assert "contributor 'plate_attach_unbanded'" in message
    assert "label 'link.axis_a[0]' is a direction parameter in 'rad'" in message
    assert "becomes a tilt only over a cited length" in message


def test_a_tilt_band_in_radians_on_direction_components_loads_and_folds(tmp_path):
    """The positive control for the refusal above: the same disk, its band a tilt."""
    study_path, data_root, topologies = copy_fixture(
        tmp_path,
        study_edit=_added_contributor("disk", ["link.axis_a[0]", "link.axis_a[1]"],
                                      _inline("rad", half=0.002)),
        sweep_edit=_extra_parameters("link.axis_a[0]", "link.axis_a[1]"))
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    rows = {r.contributor.edge: r for r in fold_at(study, sweep, 0).rows}
    disk = rows["plate_attach_unbanded"]
    assert disk.kind == "term"
    assert disk.magnitude == pytest.approx(math.sqrt(2) * 0.002)
    # ...and in degrees it is the same quantity off by 57.3, so it is refused.
    study_path, data_root, topologies = copy_fixture(
        tmp_path / "deg",
        study_edit=_added_contributor("disk", ["link.axis_a[0]", "link.axis_a[1]"],
                                      _inline("deg", half=0.1)),
        sweep_edit=_extra_parameters("link.axis_a[0]", "link.axis_a[1]"))
    with pytest.raises(KinematicStudyError, match=r"band is in 'deg'"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_band_on_the_driver_is_in_the_drivers_own_declared_unit(tmp_path):
    study_path, data_root, topologies = copy_fixture(
        tmp_path, study_edit=_added_contributor("band", ["drive.value"], _inline("mm")),
        sweep_edit=_extra_parameters("drive.value"))
    study, _ = load_kinematic_study(study_path, data_root, topologies)
    assert study.contributors[-1].band_units == "mm"
    study_path, data_root, topologies = copy_fixture(
        tmp_path / "deg", study_edit=_added_contributor("band", ["drive.value"], _inline("deg")),
        sweep_edit=_extra_parameters("drive.value"))
    with pytest.raises(KinematicStudyError,
                       match=r"label 'drive\.value' is a driver parameter in 'mm'"):
        load_kinematic_study(study_path, data_root, topologies)


def test_an_inline_band_with_no_units_is_refused(tmp_path):
    def unitless(data):
        c = data["contributors"][0]
        del c["dimension_ref"]
        c.update(_inline(None))
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=unitless)
    with pytest.raises(KinematicStudyError,
                       match=r"contributor 'link_length'.s band states no units"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_band_on_a_label_with_no_known_unit_is_refused_not_assumed(tmp_path):
    study_path, data_root, topologies = copy_fixture(
        tmp_path, study_edit=_added_contributor("band", ["link.spring_rate"], _inline("mm")),
        sweep_edit=_extra_parameters("link.spring_rate"))
    with pytest.raises(KinematicStudyError, match=r"knows no unit for that label"):
        load_kinematic_study(study_path, data_root, topologies)
    # A gap row on the same label needs no unit: it has no band to scale.
    study_path, data_root, topologies = copy_fixture(
        tmp_path / "gap",
        study_edit=_added_contributor("band", ["link.spring_rate"], {"gap": "no band cited"}),
        sweep_edit=_extra_parameters("link.spring_rate"))
    study, _ = load_kinematic_study(study_path, data_root, topologies)
    assert study.contributors[-1].is_gap


# --------------------------------------------------------------------------- #
# 5. stops and checks                                                         #
# --------------------------------------------------------------------------- #

def test_a_stop_is_found_by_measure_value_never_by_index():
    """The fixture's angles are 20, 9.6, 30.2 -- the low stop is point 1."""
    study, sweep = load_fixture()
    assert stop_index(study, sweep, "low") == 1
    assert stop_index(study, sweep, "high") == 2


def test_a_check_folds_its_limit_against_the_stop_total():
    """0.5 - [-0.34, 0.14] = [0.36, 0.84], at the low stop only."""
    study, sweep = load_fixture()
    check = check_at_stop(study, sweep, "low_margin")
    assert check.interval.min == pytest.approx(0.36)
    assert check.interval.max == pytest.approx(0.84)
    assert check.verdict == "pass" and check.margin == pytest.approx(0.36)


# --------------------------------------------------------------------------- #
# 6. the one-fold rule                                                        #
# --------------------------------------------------------------------------- #

def test_kinematic_py_combines_no_element_values_outside_fold():
    """The walker that holds thermal.py to the declared exception list, run here.

    A kinematic study derives coefficients (a norm, a sign) and hands one term
    per contributor to ``fold()``; it declares no exception, so the walker must
    find nothing -- and must find the planted site, so the empty answer means
    something.
    """
    fields = element_value_fields()
    source = KINEMATIC_PY.read_text(encoding="utf-8")
    assert combining_sites(source, fields) == ()
    planted = source + "\n\ndef planted(a, b):\n    return a.min + b.max\n"
    assert [s.function for s in combining_sites(planted, fields)] == ["planted"]


# --------------------------------------------------------------------------- #
# 7. the projection builder                                                   #
# --------------------------------------------------------------------------- #

def test_the_builder_projects_the_fixture_and_draws_its_plot():
    projection = builder.build(FIXTURE_TOPOLOGIES, FIXTURE_DATA,
                               provenance={"built_at": "fixture"})
    (row,) = projection["studies"]
    assert row["status"] == "ok", row["error"]
    assert [p["worst_case_max"] for p in row["envelope"]] == pytest.approx(
        [HAND[i][1] for i in range(3)])
    assert [p["nominal_measure"] for p in row["envelope"]] == [20.0, 9.6, 30.2]
    assert [s["index"] for s in row["stops"]] == [1, 2]
    assert row["sweep"]["run_id"] == "kin-fixture-run"
    assert row["checks"][0]["stop"] == "low" and row["checks"][0]["margin"] == 0.36
    tokens = builder.viewer_tokens()
    svg = builder.render_svg(row, tokens)
    assert svg.startswith("<svg") and "low stop" in svg and "limit ±0.5" in svg
    assert f'font-size="{tokens["--t-micro"]}"' in svg


# --------------------------------------------------------------------------- #
# 8. [real] the first study against P2                                        #
# --------------------------------------------------------------------------- #

#: Per stop: index, nominal blade pitch, the linkage terms' worst-case and RSS
#: halves there (the six direct contributors -- the envelope's own fold), the
#: stop's own worst-case and RSS halves (the linkage plus its axial stack), the
#: S461-261 reach margin and verdict, and the direct contributors' ranked table
#: as (edge, kind, sign, coefficient). Since each_stop_is_its_own_stack
#: (2026-11-03) every stop carries the chain to its own contact face, and the
#: check is one-sided reach: from the 10-29 figures (-7: 1.707/0.985, margin
#: -1.207 against the misapplied +/-0.5; +72: 0.315/0.169, +0.185) to these.
REAL = {
    "minus7": (0, -6.992, (0.290, 0.169), (2.355, 1.034), -0.363, "marginal", [
        ("pitch_plate_attach_height", "term", -1, 1.555),
        ("pitch_link_length", "term", 1, 1.574),
        ("pitch_plate_tan_link_attach_radius", "term", 1, 0.311),
        ("pitch_arm_radius", "term", 1, 1.574),
        ("tan_link_mount_height", "term", 1, 0.172),
        ("tan_link_length", "term", 1, 0.311),
    ]),
    "plus72": (79, 72.001, (0.315, 0.169), (0.784, 0.283), 1.217, "pass", [
        ("pitch_plate_attach_height", "term", -1, 1.489),
        ("pitch_plate_tan_link_attach_radius", "term", 1, 0.487),
        ("pitch_link_length", "term", 1, 1.542),
        ("tan_link_length", "term", 1, 0.487),
        ("tan_link_mount_height", "term", -1, 0.241),
        ("pitch_arm_radius", "term", 1, 1.542),
    ]),
}

#: Per stop: the axial stack's own halves in degrees, its position halves in
#: mm (worst, RSS), J there, and the RSS reach margin beside the worst one.
REAL_STACKS = {
    "minus7": ((2.065, 1.020), (1.195, 0.590), -1.728, 0.958),
    "plus72": ((0.468, 0.227), (0.375, 0.182), -1.249, 1.718),
}

#: The feather stop's axial stack, in walk order: (edge, sign, half-band mm).
FEATHER_STACK = [
    ("tan_link_mount_overall_height", -1, 0.1),
    ("gas_spring_mount_datum_a_to_end_stop", 1, 0.1),
    ("piston_head_lower_face_flatness", 1, 0.025),
    ("piston_body_shoulder_to_top", 1, 0.05),
    ("piston_body_flange_to_top", -1, 0.1),
]


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
@pytest.mark.parametrize("stop", sorted(REAL))
def test_real_the_first_study_pins_both_stops_against_p2(stop):
    study, sweep = load_kinematic_study(REAL_STUDY, REAL_DATA)
    index, nominal, linkage, total, margin, verdict, table = REAL[stop]
    assert stop_index(study, sweep, stop) == index
    result = fold_at(study, sweep, index)
    assert round(result.nominal, 3) == nominal
    assert (round(result.interval.worst_case_half, 3),
            round(result.interval.rss_half, 3)) == linkage
    assert result.gap_count == 0
    assert result.groups == ()
    assert [(r.contributor.edge, r.kind, r.sign, round(r.coefficient, 3))
            for r in result.rows] == table
    at_stop = fold_at_stop(study, sweep, stop)
    assert at_stop.point.interval == result.interval
    assert (round(at_stop.interval.worst_case_half, 3),
            round(at_stop.interval.rss_half, 3)) == total
    stack, position, entry, rss_margin = REAL_STACKS[stop]
    assert (round(at_stop.stack.interval.worst_case_half, 3),
            round(at_stop.stack.interval.rss_half, 3)) == stack
    assert (round(at_stop.stack.position.worst_case_half, 3),
            round(at_stop.stack.position.rss_half, 3)) == position
    assert round(at_stop.stack.entry, 3) == entry
    # worst case is the two sub-stacks' sum; RSS is one quadrature over both
    assert at_stop.interval.worst_case_half == pytest.approx(
        result.interval.worst_case_half + at_stop.stack.interval.worst_case_half, abs=1e-12)
    assert at_stop.interval.rss_half == pytest.approx(math.hypot(
        result.interval.rss_half, at_stop.stack.interval.rss_half), abs=1e-12)
    check = check_at_stop(study, sweep, f"s461_261_reach_at_{stop}")
    assert round(check.margin, 3) == margin
    assert round(rss_check_at_stop(study, sweep, check.check_id).min, 3) == rss_margin
    assert (check.verdict, check.verdict_scope) == (verdict, "budget")
    assert check.complete is False
    assert any("vpa_pitch_linkage_hub_to_feather_stop" in t
               and "anchored to the blade-root bores" in t for t in check.excluded_terms)


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_the_reach_checks_are_one_sided_against_s461_261():
    """+72: worst-case MINIMUM pitch >= +70; -7: worst-case MAXIMUM <= -5. The
    margin is the signed distance to the bound, read off the stop's own pitch
    (the sweep's nominal plus the fold), and S461-607 is checked nowhere."""
    study, sweep = load_kinematic_study(REAL_STUDY, REAL_DATA)
    assert {(c["check_id"], c["bound"], c["limit"]["value"], c["limit"]["source_ref"]["cell"])
            for c in study.checks} == {
        ("s461_261_reach_at_plus72", "at_least", 70, "S461-261"),
        ("s461_261_reach_at_minus7", "at_most", -5, "S461-261")}
    assert "S461-607" not in json.dumps(study.checks)
    for stop, sign, limit in (("plus72", 1, 70.0), ("minus7", -1, -5.0)):
        at_stop = fold_at_stop(study, sweep, stop)
        edge = at_stop.interval.min if sign > 0 else at_stop.interval.max
        expected = sign * (at_stop.point.nominal + edge - limit)
        assert check_at_stop(study, sweep, f"s461_261_reach_at_{stop}").margin == (
            pytest.approx(expected, abs=1e-12))


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_each_stop_carries_the_chain_to_its_own_contact_face():
    """The feather stop's stack is the mounts and the piston body (no head);
    the low stop's is the same chain plus the travel, where the heads are
    (Jeff, 2026-11-03); the hub anchor is a declared gap at both. The feather
    chain is one ref shared by both stops, so its terms are the shared ones.
    The datum is still where the driver is 0, and zeroes nothing."""
    study, sweep = load_kinematic_study(REAL_STUDY, REAL_DATA)
    assert study.datum["stop"] == "plus72"
    assert sweep.driver_values[stop_index(study, sweep, "plus72")] == 0.0
    feather, travel, anchor = study.study_refs
    assert [r.study_id for r in study.stop("plus72").axial_stack] == [
        feather.study_id, anchor.study_id]
    assert [r.study_id for r in study.stop("minus7").axial_stack] == [
        feather.study_id, travel.study_id, anchor.study_id]
    assert feather.study_id == "vpa_pitch_linkage_feather_stop_axial_position"
    assert travel.study_id == "vpa_pitch_linkage_travel_between_end_stops"
    assert (feather.stops, travel.stops, anchor.stops) == (
        ("minus7", "plus72"), ("minus7",), ("minus7", "plus72"))
    assert [(t.edge, t.sign, round(t.dimension.half_range, 3)) for t in feather.terms] == (
        FEATHER_STACK)
    assert feather.completeness["complete"] is True
    assert not {t.edge for t in feather.terms} & {
        "piston_head_lower_thickness", "piston_head_upper_thickness"}
    assert (anchor.gap is not None, anchor.terms, anchor.total) == (True, (), None)
    for stop in ("plus72", "minus7"):
        assert fold_at_stop(study, sweep, stop).stack.shared == tuple(e for e, *_ in FEATHER_STACK)
    assert study.point_refs == []


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_the_range_between_the_stops_cancels_what_both_stops_share():
    """Feather less low: 72.001 - (-6.992) = 78.992 nominal, +/-1.730 worst
    case, +/-0.977 RSS. The shared terms -- the feather stack's five and the
    six linkage terms -- enter once at the difference of their two weights;
    the travel's four remain at the low stop's."""
    study, sweep = load_kinematic_study(REAL_STUDY, REAL_DATA)
    result = range_between_stops(study, sweep)
    assert (result.high.stop.id, result.low.stop.id) == ("plus72", "minus7")
    assert round(result.nominal.nominal, 3) == 78.992
    assert (round(result.interval.worst_case_half, 3),
            round(result.interval.rss_half, 3)) == (1.730, 0.977)
    by_kind = {}
    for t in result.terms:
        by_kind.setdefault((t.kind, t.shared), []).append(t)
    assert len(by_kind[("linkage", True)]) == 6
    assert [t.edge for t in by_kind[("stop_position", True)]] == [e for e, *_ in FEATHER_STACK]
    assert [t.edge for t in by_kind[("stop_position", False)]] == [
        t.edge for t in study.stop("minus7").axial_stack[1].terms]
    shared = by_kind[("stop_position", True)]
    assert round(sum(abs(t.high) * t.half for t in shared), 3) == 0.468
    assert round(sum(abs(t.low) * t.half for t in shared), 3) == 0.648
    assert round(sum(t.magnitude for t in shared), 3) == 0.180
    for t in shared:
        assert t.coefficient == pytest.approx(t.high - t.low, abs=1e-12)
    for t in by_kind[("stop_position", False)]:
        assert t.coefficient == pytest.approx(-t.low, abs=1e-12)


def gap_claims_naming_a_banded_contributor(excluded_terms, term_edges):
    """The excluded rows that call a contributor a gap (no cited band) while
    naming one whose projected row is a ``term`` -- a list that outlived its
    gap (the 2026-10-26 banding of the tangential link left two)."""
    return [text for text in excluded_terms
            if ("no cited band" in text or "gap row" in text)
            and any(edge in text for edge in term_edges)]


def test_an_excluded_row_that_claims_a_gap_names_no_banded_contributor():
    assert gap_claims_naming_a_banded_contributor(
        ["tan_link_length -- contributors with a sensitivity and no cited band (the gap rows)",
         "temperature"], {"tan_link_length"}) == [
        "tan_link_length -- contributors with a sensitivity and no cited band (the gap rows)"]
    assert gap_claims_naming_a_banded_contributor(
        ["tan_link_length -- no cited band"], {"pitch_link_length"}) == []


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
@pytest.mark.parametrize("stop", sorted(REAL))
def test_real_no_excluded_row_calls_a_banded_contributor_a_gap(stop):
    study, sweep = load_kinematic_study(REAL_STUDY, REAL_DATA)
    term_edges = {r.contributor.edge for r in fold_at(study, sweep, REAL[stop][0]).rows
                  if r.kind == "term"}
    assert term_edges, "no term rows -- the check below would be vacuous"
    for spec in study.checks:
        assert gap_claims_naming_a_banded_contributor(
            spec.get("excluded_terms", ()), term_edges) == [], spec["check_id"]


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_the_projection_carries_every_coefficient_across_p2():
    """The by-point field, value-level on P2: 80 points per contributor, the
    stop values the table pins at its ends, and the sign change of the
    tangential-link mount height between points 44 and 45 (actuator travel
    30.505 -> 29.613 mm) that the per-stop tables could only state."""
    row = builder.project_study(REAL_STUDY, REAL_DATA, REAL_STUDY.parent)
    assert row["status"] == "ok", row["error"]
    by_edge = {c["edge"]: c["by_point"] for c in row["contributors"]}
    assert sorted(by_edge) == sorted(edge for edge, *_ in REAL["minus7"][6])
    assert {len(points) for points in by_edge.values()} == {80}
    for stop in REAL:
        index, table = REAL[stop][0], REAL[stop][6]
        assert [(edge, by_edge[edge][index]["sign"],
                 round(by_edge[edge][index]["coefficient"], 3))
                for edge, _, _, _ in table] == [(e, s, c) for e, _, s, c in table]
    mount = by_edge["tan_link_mount_height"]
    assert [p["sign"] for p in mount] == [1] * 45 + [-1] * 35
    assert (round(mount[44]["coefficient"], 4), round(mount[45]["coefficient"], 4)) == (
        0.0006, 0.0033)
    assert round(max(p["magnitude"] for p in by_edge["pitch_plate_attach_height"]), 3) == 0.156


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_every_authored_feature_join_reconciles_against_the_runs_own_features():
    """The study folds the run that names its features (2026-10-21): every
    label every contributor perturbs has a ``geometry.features[]`` entry, and
    the load's own reconciliation agreed with each one."""
    study, sweep = load_kinematic_study(REAL_STUDY, REAL_DATA)
    assert sweep.run_id == REAL_RUN.stem == study.sweep_ref["run_id"]
    assert sweep.features is not None
    unlisted = [(c.edge, label) for c in study.contributors for label in c.parameters
                if label not in sweep.features]
    assert unlisted == []
    assert [c.feature_source for c in study.contributors] == ["artifact"] * 6
    assert {c.band_units for c in study.contributors if not c.is_gap} == {"mm"}


# --------------------------------------------------------------------------- #
# 9. where the viewer reads it (handoff the_viewer_shows_a_kinematic_study)   #
# --------------------------------------------------------------------------- #

def test_the_projection_lands_inside_the_directory_the_viewer_is_served_from():
    """``projections/viewer/`` is the directory drawing-checker mounts as
    ``/tolstack/data/`` and the hosted bake copies; a kinematic projection
    anywhere else is a file the served viewer cannot fetch. Paired against the
    topology builder's own constant rather than a path written here, and
    against the two JS readers that name the file: the viewer's config and the
    freshness check's input list."""
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import build_topology_projection  # noqa: PLC0415

    assert builder.PROJECTION_SUBDIR.parent == build_topology_projection.PROJECTION_SUBDIR
    rel = f"{builder.PROJECTION_SUBDIR.name}/{builder.PROJECTION_NAME}"
    config = (REPO_ROOT / "apps" / "viewer" / "config.js").read_text(encoding="utf-8")
    assert (f'kinematicProjection: ["{builder.PROJECTION_SUBDIR.name}", '
            f'"{builder.PROJECTION_NAME}"]') in config
    freshness = (REPO_ROOT / "scripts" / "projection_freshness.cjs").read_text(
        encoding="utf-8")
    assert f'"{rel}"' in freshness
    # ...and the annotator's, which reads the same file for its sweep rail's
    # contributor rows (handoff the_sweep_rail_shows_the_mechanism) and names
    # it from the repo root, as every path in its config does.
    annotate = (REPO_ROOT / "apps" / "annotate" / "config.js").read_text(encoding="utf-8")
    parts = ("data",) + builder.PROJECTION_SUBDIR.parts + (builder.PROJECTION_NAME,)
    assert ("kinematicProjection: [" + ", ".join(f'"{x}"' for x in parts) + "]") in annotate


def _sweep(path: Path, run_id: str, ts: str, topologies, schema="linkage-sweep/v1"):
    features = [{"label": f"x{i}", "topology": t} for i, t in enumerate(topologies or [])]
    path.write_text(json.dumps({
        "schema": schema, "run_id": run_id, "ts": ts,
        "mechanism": {"name": f"mech_{run_id}", "driver": {"label": "travel", "unit": "mm"}},
        "geometry": {"features": features} if topologies is not None else {},
    }), encoding="utf-8")


def test_models_list_each_topologys_runs_newest_first_by_timestamp(tmp_path):
    sweeps = tmp_path / "inbox" / "linkage-sweeps"
    sweeps.mkdir(parents=True)
    # "a-..." sorts first by id and is the OLDER run -- the sort the annotator
    # once got wrong.
    _sweep(sweeps / "a-new.json", "a-new", "2026-10-02T00:00:00Z", ["topo_a"])
    _sweep(sweeps / "z-old.json", "z-old", "2026-10-01T00:00:00Z", ["topo_a", "topo_b"])
    _sweep(sweeps / "bare.json", "bare", "2026-10-03T00:00:00Z", None)
    _sweep(sweeps / "future.json", "future", "2026-10-04T00:00:00Z", ["topo_a"],
           schema="linkage-sweep/v9")
    (sweeps / "broken.json").write_text("{not json", encoding="utf-8")
    models = builder.project_models(builder.sweep_runs(tmp_path))
    assert [(m["topology"], m["newest_run_id"], [r["run_id"] for r in m["runs"]])
            for m in models] == [("topo_a", "a-new", ["a-new", "z-old"]),
                                 ("topo_b", "z-old", ["z-old"])]
    assert models[0]["runs"][0]["mechanism"] == "mech_a-new"


def test_a_study_that_did_not_build_is_named_on_the_builds_last_lines(tmp_path, capsys):
    """2026-10-21: with its sweep absent the study was written as `error`, the
    rebuild exited 0 and its stamp read clean -- the same output as a good
    build. The report ends the output and names the study and its reason."""
    ok = builder.build(FIXTURE_TOPOLOGIES, FIXTURE_DATA, provenance={"built_at": "f"})
    assert builder.unbuilt_report(ok) == ["kinematic studies: 1 of 1 built"]

    empty = tmp_path / "data"
    (empty / "inbox" / "linkage-sweeps").mkdir(parents=True)
    broken = builder.build(FIXTURE_TOPOLOGIES, empty, provenance={"built_at": "f"})
    lines = builder.unbuilt_report(broken)
    assert lines[0] == "kinematic studies: 0 of 1 built"
    assert lines[1].startswith("  NOT BUILT fixture: KinematicStudyError: no sweep artifact at ")
    assert "kin-fixture-run.json" in lines[1]

    # --report reads the projection already on disk and builds nothing.
    out = empty / builder.PROJECTION_SUBDIR / builder.PROJECTION_NAME
    out.parent.mkdir(parents=True)
    out.write_text(json.dumps(broken), encoding="utf-8")
    assert builder.main(["--report", "--data-root", str(empty)]) == 0
    assert capsys.readouterr().out.splitlines() == lines
    assert builder.main(["--report", "--data-root", str(tmp_path / "nowhere")]) == 1


def test_the_projection_states_its_display_precision():
    """The viewer formats with this and picks no precision of its own."""
    projection = builder.build(FIXTURE_TOPOLOGIES, FIXTURE_DATA,
                               provenance={"built_at": "fixture"})
    assert projection["display_decimals"] == builder.DISPLAY_DECIMALS == 3
    assert projection["models"] == []      # the fixture sweep names no topology


def test_every_contributor_carries_its_row_at_every_point_in_study_order():
    """`contributors[].by_point[]` (2026-10-26): the stops' coefficient field at
    every sweep point, so the page can draw a coefficient's curve. The stop
    tables are two of its points, and they must agree with it."""
    projection = builder.build(FIXTURE_TOPOLOGIES, FIXTURE_DATA,
                               provenance={"built_at": "fixture"})
    (row,) = projection["studies"]
    assert [c["edge"] for c in row["contributors"]] == [
        "link_length", "plate_attach_position"]
    link = row["contributors"][0]["by_point"]
    assert [p["index"] for p in link] == [0, 1, 2]
    # J_len = 2, -1, 0.5 (HAND above): the sign follows the Jacobian.
    assert [(p["sign"], p["coefficient"]) for p in link] == [(1, 2.0), (-1, 1.0), (1, 0.5)]
    assert [p["magnitude"] for p in link] == pytest.approx([0.4, 0.2, 0.1])
    sphere = row["contributors"][1]["by_point"]
    assert [p["coefficient"] for p in sphere] == pytest.approx([5.0, 2.0, 6.0])
    for stop in row["stops"]:
        for stop_row in stop["rows"]:
            point = next(c for c in row["contributors"]
                         if c["edge"] == stop_row["edge"])["by_point"][stop["index"]]
            assert (point["sign"], point["coefficient"], point["magnitude"]) == (
                stop_row["sign"], stop_row["coefficient"], stop_row["magnitude"])


@pytest.mark.parametrize("drawing, names, on_file", [
    ("213863-004", ["213863-004-A.pdf"], True),
    ("215177-001", ["215177-A.pdf"], True),          # exported under the base number
    ("215177-001", ["215177-002-A.pdf"], False),     # a different dash number
    ("215177-001", ["2151770-A.pdf"], False),        # a different drawing
    ("216332-001", [], False),
])
def test_a_drawing_is_on_file_when_a_pdf_is_named_for_it(drawing, names, on_file):
    assert builder.drawing_on_file(drawing, names) is on_file


def test_a_gap_row_names_the_drawing_that_would_resolve_it_and_whether_it_is_on_file(tmp_path):
    def point_the_sphere_at_an_unbanded_edge(data):
        data["contributors"][1]["dimension_ref"]["edge"] = "plate_attach_unbanded"
    _, data_root, topologies = copy_fixture(
        tmp_path, study_edit=point_the_sphere_at_an_unbanded_edge)
    topology_path = topologies / "topology_kin_fixture.json"
    topology = json.loads(topology_path.read_text(encoding="utf-8"))
    topology["parts"][1]["drawing"] = "900100-001"
    topology_path.write_text(json.dumps(topology), encoding="utf-8")
    dc_root = tmp_path / "drawing-checker"

    def gap_drawings():
        (row,) = builder.build(topologies, data_root, provenance={"built_at": "fixture"},
                               drawing_checker_root=dc_root)["studies"]
        (gap,) = row["gap_rows"]
        assert gap["edge"] == "plate_attach_position"
        return gap["drawings"]

    assert gap_drawings() == [{"part": "plate", "part_name": "Plate",
                               "drawing": "900100-001", "on_file": False}]
    inbox = dc_root / "data" / "inbox" / "drawings"
    inbox.mkdir(parents=True)
    (inbox / "900100-B.pdf").write_bytes(b"%PDF-")
    assert gap_drawings()[0]["on_file"] is True


# --------------------------------------------------------------------------- #
# linkage's joint types, read off a run's own residual rows                    #
# --------------------------------------------------------------------------- #

#: The sibling solver's joint classes. Read when it is on disk (this machine's
#: workspace); a checkout without the sibling skips, and says so.
LINKAGE_JOINTS_PY = Path(r"C:\workspace\linkage\linkage\joints.py")
REAL_SWEEPS = REAL_DATA / "inbox" / "linkage-sweeps"


def _linkage_joint_rows(source: str) -> dict:
    """``{TYPE: ROW_NAMES}`` for every class in ``linkage/joints.py`` that
    declares both, read with ``ast`` -- the sibling is never imported."""
    import ast

    out = {}
    for node in ast.parse(source).body:
        if not isinstance(node, ast.ClassDef):
            continue
        fields = {}
        for statement in node.body:
            if (isinstance(statement, ast.Assign) and len(statement.targets) == 1
                    and isinstance(statement.targets[0], ast.Name)
                    and statement.targets[0].id in ("TYPE", "ROW_NAMES")):
                fields[statement.targets[0].id] = ast.literal_eval(statement.value)
        if "TYPE" in fields and "ROW_NAMES" in fields:
            out[fields["TYPE"]] = tuple(fields["ROW_NAMES"])
    return out


def test_every_joint_type_has_its_own_row_set():
    """The reading is unambiguous only while no two types share a row tuple."""
    from tolerance_stack.kinematic import (
        LINKAGE_JOINT_ROW_NAMES, LINKAGE_JOINT_ROW_SIGNATURES, LINKAGE_JOINT_TYPES)

    rows = list(LINKAGE_JOINT_ROW_NAMES.values())
    assert len(set(rows)) == len(rows)
    assert LINKAGE_JOINT_TYPES == tuple(LINKAGE_JOINT_ROW_NAMES)
    assert [tuple(s.split(" ")) for s in LINKAGE_JOINT_ROW_SIGNATURES] == rows


@pytest.mark.skipif(not LINKAGE_JOINTS_PY.exists(),
                    reason=f"the linkage repo is not at {LINKAGE_JOINTS_PY}")
def test_the_joint_row_table_is_linkages_own():
    """A copy of the sibling's TYPE/ROW_NAMES pairs, compared whole."""
    from tolerance_stack.kinematic import LINKAGE_JOINT_ROW_NAMES

    theirs = _linkage_joint_rows(LINKAGE_JOINTS_PY.read_text(encoding="utf-8"))
    assert theirs, "no TYPE/ROW_NAMES pair read out of linkage/joints.py"
    assert dict(LINKAGE_JOINT_ROW_NAMES) == theirs


@pytest.mark.skipif(not REAL_SWEEPS.exists(), reason=f"[real] no runs at {REAL_SWEEPS}")
def test_real_every_published_joint_reads_as_exactly_one_type():
    """Every joint of every published v1 run, typed by its own rows."""
    from tolerance_stack.kinematic import LINKAGE_JOINT_ROW_NAMES

    by_rows = {rows: name for name, rows in LINKAGE_JOINT_ROW_NAMES.items()}
    seen = 0
    for path in sorted(REAL_SWEEPS.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("schema") != "linkage-sweep/v1":
            continue
        joints: dict = {}
        for label in doc["mechanism"]["row_labels"]:
            joint, _, row = label.partition(".")
            joints.setdefault(joint, []).append(row)
        for joint, rows in joints.items():
            assert tuple(rows) in by_rows, f"{path.name}: {joint} rows {rows}"
            seen += 1
    assert seen


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_the_tangential_link_length_band_is_the_topology_edges_citation_about_zero():
    """The study's inline band is authored about 0 (a contributor requires it);
    the topology edge carries the same citation about the drawn 61.40. One
    citation, two spellings: half-width and source_ref must agree."""
    study, _ = load_kinematic_study(REAL_STUDY, REAL_DATA)
    band = next(c for c in study.contributors if c.edge == "tan_link_length").dimension
    topo = load_topology(REAL_STUDY.parent / "topology_vpa_pitch_linkage.json")
    edge = topo.edge("tan_link_length").dimension
    assert (band.nominal, edge.nominal) == (0.0, 61.40)
    assert band.max == pytest.approx(0.05)
    assert edge.max - edge.nominal == pytest.approx(band.max)
    assert edge.nominal - edge.min == pytest.approx(band.max)
    assert band.source_ref == edge.source_ref
    assert edge.source_ref.confidence == "traced"


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_every_contributor_carries_the_body_its_part_moves_with():
    """Each contributor's ``body`` is read off the topology's own ``bodies``
    (2026-10-26), and where the run names a body for the contributor's feature
    the two agree -- the topology's grouping and the solver's, met on one row."""
    study, _ = load_kinematic_study(REAL_STUDY, REAL_DATA)
    topo = load_topology(REAL_STUDY.parent / "topology_vpa_pitch_linkage.json")
    for c in study.contributors:
        part = topo.edge(c.edge).part
        assert c.body == topo.body_of(part).id, c.edge
        if c.feature.get("body") is not None:
            assert c.feature["body"] == c.body, (
                f"{c.edge}: the run says {c.feature['body']!r}, the topology "
                f"puts {part!r} in {c.body!r}")
    assert {c.body for c in study.contributors} == {
        "pitch_link", "blade", "pitch_plate", "tan_link", "base"}


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_every_borrowed_band_is_an_edge_of_the_studys_own_topology():
    """Since the 2026-10-26 fold the kinematic study's bands come from inside its
    own model's topology (v1's; one topology per model since 2026-11-08): no
    contributor names another model (the cross-topology ref stays legal in the
    schema, for a document that has one to borrow from)."""
    study, _ = load_kinematic_study(REAL_STUDY, REAL_DATA)
    raw = json.loads(REAL_STUDY.read_text(encoding="utf-8"))
    refs = [c["dimension_ref"] for c in raw["contributors"] if "dimension_ref" in c]
    assert len(refs) == 5
    assert {r["topology"] for r in refs} == {study.topology}


# --------------------------------------------------------------------------- #
# 10. a contributor that is itself a study (a_contributor_may_be_a_study)     #
# --------------------------------------------------------------------------- #

#: The driver's Jacobian column for the fixture sweep, added by the edit below:
#: d(angle)/d(drive) at the three points (and a zero column for ``travel``).
#: The stops are points 1 (``low``) and 2 (``high``), so the hand cases live
#: there: J = 1.5 at ``low``, and a sign change to -2.0 at ``high``.
DRIVE_J = [0.7, 1.5, -2.0]

#: A chain study of the fixture topology, two terms: ``link_length`` walked
#: with its authored direction (+1, band -0.1..+0.3 about 0) and ``link_back``
#: walked AGAINST it (-1, band 2.8..3.4 about a nominal of 3.0 -- so about
#: zero it is -0.2..+0.4, asymmetric on purpose).
CHAIN_STUDY = {
    "schema": "joby.tolerance_stack/study/v0", "id": "fixture_chain", "title": "Fixture chain",
    "topology": "kin_fixture", "from": "link_end_a", "to": "link_end_c",
    "selection": ["link_length", "link_back"], "no_checks_reason": "fixture",
}


def copy_fixture_with_a_chain(tmp_path, driver_unit=None, stacks=("low", "high"),
                              ref_edit=None, as_contributor=False):
    """A fixture copy whose sweep carries a driver column, whose topology carries
    the two-term chain, and whose study puts a ``study_ref`` on ``drive.value``
    (the driver) into the ``axial_stack`` of each stop in ``stacks`` (the
    others get a declared gap, so every stop has a stack). ``as_contributor``
    puts the ref among the contributors instead. ``ref_edit`` edits the ref
    before it is written."""

    def sweep_edit(data):
        data["sensitivity"]["parameters"].append("drive.value")
        data["sensitivity"]["by_measure"]["angle"].append(list(DRIVE_J))
        data["sensitivity"]["by_measure"]["travel"].append([0.0, 0.0, 0.0])
        if driver_unit is not None:
            data["mechanism"]["driver"]["unit"] = driver_unit

    def study_edit(data):
        ref = {"study_ref": {
            "topology": "kin_fixture", "study_id": "fixture_chain", "parameter": "drive.value"}}
        if ref_edit is not None:
            ref_edit(ref)
        if as_contributor:
            data["contributors"].append(ref)
            return
        for stop in data["stops"]:
            stop["axial_stack"] = [ref] if stop["id"] in stacks else [dict(
                FIXTURE_UNPLACED)]

    study_path, data_root, topologies = copy_fixture(
        tmp_path, study_edit=study_edit, sweep_edit=sweep_edit)
    topology_path = topologies / "topology_kin_fixture.json"
    data = json.loads(topology_path.read_text(encoding="utf-8"))
    data["nodes"].append({"id": "link_end_c", "name": "Link end C", "parts": ["link"],
                          "kind": "datum_feature"})
    data["edges"].append({
        "id": "link_back", "name": "Link back", "from": "link_end_c", "to": "link_end_b",
        "kind": "structural", "part": "link",
        "dimension": {"id": "link_back", "name": "Link back", "nominal": 3.0, "min": 2.8,
                      "max": 3.4, "source_ref": {"kind": "spec", "document": "FIXTURE-2.pdf",
                                                 "sheet": 1, "confidence": "untraced"}}})
    topology_path.write_text(json.dumps(data), encoding="utf-8")
    (topologies / "study_fixture_chain.json").write_text(
        json.dumps(CHAIN_STUDY), encoding="utf-8")
    return study_path, data_root, topologies


#: The declared gap a stop with no chain of its own carries in these fixtures.
FIXTURE_UNPLACED = {
    "study_ref": {"topology": "kin_fixture", "study_id": "fixture_unplaced",
                  "parameter": "drive.value"},
    "title": "Fixture unplaced", "gap": "This stop's contact is not authored"}

#: The fixture's stops: id -> sweep point.
FIXTURE_STOPS = {"low": 1, "high": 2}


def test_a_stack_study_ref_enters_no_points_fold(tmp_path):
    """A ref in a stop's axial stack is where that stop is, never a term of the
    envelope: every point folds the direct contributors alone, to the hand values."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    for point in range(3):
        result = fold_at(study, sweep, point)
        assert result.groups == ()
        assert (result.interval.min, result.interval.max) == pytest.approx(HAND[point][:2])
        assert result.interval.rss_half == pytest.approx(HAND[point][3])


def test_a_study_ref_enters_its_terms_scaled_by_the_jacobian_with_signs_multiplied(tmp_path):
    """At each stop whose stack holds it, parent coefficient k = |J|; the leaves
    are k x 1 each, and the sign is sign(J) x the term's own sign (link_back is
    walked against). One ref, named by both stops."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    (ref,) = study.study_refs
    assert (ref.study_id, ref.parameter, ref.units) == ("fixture_chain", "drive.value", "mm")
    assert ref.stops == ("low", "high")
    assert [t.edge for t in ref.terms] == ["link_length", "link_back"]
    assert [t.sign for t in ref.terms] == [1, -1]
    back = ref.terms[1]
    # the leaf's band is read about zero: link_back's 2.8..3.4 about 3.0 ...
    assert (back.dimension.nominal, back.dimension.min, back.dimension.max) == (
        0.0, pytest.approx(-0.2), pytest.approx(0.4))
    # ... and its citation is the sub-study edge's own, untouched
    assert back.dimension.source_ref is back.source.source_ref
    for stop, point in FIXTURE_STOPS.items():
        j = DRIVE_J[point]
        stack = fold_at_stop(study, sweep, stop).stack
        (group,) = stack.groups
        assert group.ref is ref
        assert stack.entry == group.entry == j
        assert [c.coefficient for c in group.children] == pytest.approx([abs(j), abs(j)])
        own = (1 if j > 0 else -1)
        assert [c.sign for c in group.children] == [own * 1, own * -1]
        assert stack.shared == ("link_length", "link_back")


def test_a_stops_position_is_its_stacks_leaves_folded_once_in_the_drivers_unit(tmp_path):
    """link_length (-0.1..+0.3, ratio 1, +1) and link_back (-0.2..+0.4 about
    zero, ratio 1, walked against): position worst case [-0.1 - 0.4, 0.3 +
    0.2] = [-0.5, +0.5], half 0.5; RSS half sqrt(0.2^2 + 0.3^2) -- in mm, no J."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    for stop in FIXTURE_STOPS:
        x = fold_at_stop(study, sweep, stop).stack.position
        assert (x.min, x.max) == (pytest.approx(-0.5), pytest.approx(0.5))
        assert x.rss_half == pytest.approx(math.sqrt(0.2 ** 2 + 0.3 ** 2))


def test_worst_case_is_the_sum_over_leaves_and_rss_is_one_quadrature(tmp_path):
    """The low stop (point 1, J = 1.5), by hand. The direct contributors are
    the fixture's own [-0.34, 0.14] (RSS centre -0.1, half sqrt(0.2^2 +
    0.04^2)). The leaves are link_length (half 0.2, mid +0.1, weight +1.5) and
    link_back (half 0.3, mid +0.1, weight -1.5): worst case 1.5 x (0.2 + 0.3)
    = 0.75 each way about a centre of 1.5 x 0.1 - 1.5 x 0.1 = 0; RSS one
    quadrature over ALL FOUR terms."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    at_stop = fold_at_stop(study, sweep, "low")
    interval = at_stop.interval
    assert interval.min == pytest.approx(-0.34 - 0.75)
    assert interval.max == pytest.approx(0.14 + 0.75)
    assert interval.rss_center == pytest.approx(-0.1)
    assert interval.rss_half == pytest.approx(
        math.sqrt(0.2 ** 2 + 0.04 ** 2 + (1.5 * 0.2) ** 2 + (1.5 * 0.3) ** 2))
    assert at_stop.stack.interval.worst_case_half == pytest.approx(0.75)


def test_a_stops_band_is_the_linkage_there_plus_its_stack_at_the_slope(tmp_path):
    """|J| x the position half + the linkage half at the stop, at both stops
    (J = 1.5 and -2.0, half 0.5)."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    for stop, point in FIXTURE_STOPS.items():
        at_stop = fold_at_stop(study, sweep, stop)
        direct = (HAND[point][1] - HAND[point][0]) / 2
        assert at_stop.point.interval.worst_case_half == pytest.approx(direct)
        assert at_stop.interval.worst_case_half == pytest.approx(
            abs(DRIVE_J[point]) * 0.5 + direct)


def test_a_stop_whose_stack_is_a_gap_is_its_linkage_band_and_incomplete(tmp_path):
    """stacks ["high"]: the low stop's stack is a declared gap, so its band is
    the linkage terms' own there and its check is incomplete, naming the gap;
    the high stop still carries the chain, now in its stack alone."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path, stacks=["high"]))
    low = fold_at_stop(study, sweep, "low")
    assert [r.study_id for r in low.stack.refs] == ["fixture_unplaced"]
    assert low.stack.position.worst_case_half == 0.0
    assert low.interval == low.point.interval
    assert low.stack.shared == ()
    check = check_at_stop(study, sweep, "low_margin")
    assert check.margin == pytest.approx(0.5 - HAND[1][1])      # the limit less the max
    assert check.complete is False
    assert any("fixture_unplaced" in t for t in check.excluded_terms)
    high = fold_at_stop(study, sweep, "high")
    assert high.stack.position.worst_case_half == pytest.approx(0.5)
    assert high.stack.shared == ()


def test_the_retired_applies_to_form_is_refused_naming_the_handoff(tmp_path):
    """The 2026-10-29 shape -- a driver ref among the contributors, saying which
    stops it moves -- is refused, and the message names the handoff that moved
    it into each stop's axial stack."""
    def old_form(ref):
        ref["applies_to"] = ["low"]
    with pytest.raises(KinematicStudyError, match="`applies_to`, the form retired by handoff"
                       ) as refusal:
        load_kinematic_study(*copy_fixture_with_a_chain(
            tmp_path, ref_edit=old_form, as_contributor=True))
    assert STOP_STACK_HANDOFF == "each_stop_is_its_own_stack"
    assert STOP_STACK_HANDOFF in str(refusal.value)
    with pytest.raises(KinematicStudyError, match="it goes in the `axial_stack` of each stop"):
        load_kinematic_study(*copy_fixture_with_a_chain(tmp_path / "bare", as_contributor=True))
    with pytest.raises(KinematicStudyError, match="form retired by handoff"):
        load_kinematic_study(*copy_fixture_with_a_chain(tmp_path / "stacked", ref_edit=old_form))


def test_a_stop_with_no_stack_is_refused_beside_one_that_has_one(tmp_path):
    study_path, data_root, topologies = copy_fixture_with_a_chain(tmp_path)
    data = json.loads(study_path.read_text(encoding="utf-8"))
    del data["stops"][1]["axial_stack"]
    study_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(KinematicStudyError, match=r"stop\(s\) \['high'\] have no `axial_stack`"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_stop_with_no_stack_is_refused_in_a_study_with_a_datum(tmp_path):
    def datum(data):
        data["datum"] = {"stop": "low", "basis": "fixture"}
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=datum)
    with pytest.raises(KinematicStudyError, match=r"have no `axial_stack`"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_stack_ref_off_the_driver_or_named_twice_is_refused(tmp_path):
    def on_length(ref):
        ref["study_ref"]["parameter"] = "link.length"
    with pytest.raises(KinematicStudyError, match="every entry is on the sweep's driver"):
        load_kinematic_study(*copy_fixture_with_a_chain(tmp_path, ref_edit=on_length))
    study_path, data_root, topologies = copy_fixture_with_a_chain(tmp_path / "twice")
    data = json.loads(study_path.read_text(encoding="utf-8"))
    data["stops"][0]["axial_stack"].append(data["stops"][0]["axial_stack"][0])
    study_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(KinematicStudyError, match="twice in its axial_stack"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_ref_off_the_driver_still_folds_at_every_point(tmp_path):
    """Among the contributors, on link.length (J = 2, -1, 0.5): the leaves enter
    every point's fold at |J| -- the chain rule as a y-term, unchanged."""
    def on_length(ref):
        ref["study_ref"]["parameter"] = "link.length"
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(
        tmp_path, ref_edit=on_length, as_contributor=True))
    for point, j in enumerate((2.0, -1.0, 0.5)):
        result = fold_at(study, sweep, point)
        (group,) = result.groups
        assert group.entry == j
        assert result.interval.worst_case_half == pytest.approx(
            (HAND[point][1] - HAND[point][0]) / 2 + abs(j) * 0.5)


def test_the_range_enters_a_shared_term_once_at_the_difference_of_its_weights(tmp_path):
    """high (point 2) less low (point 1), by hand. Nominal 30.2 - 9.6 = 20.6.
    The linkage: link_length's J goes -1 -> 0.5, a difference of 1.5 on a 0.2
    half-band (0.3); the sphere's entries (0,0,2) -> (2,4,4) differ by (2,4,2),
    norm sqrt(24), on r = 0.02. The stack's two leaves are in both stops:
    link_length's weight goes 1.5 -> -2.0 (difference -3.5, on 0.2) and
    link_back's -1.5 -> 2.0 (3.5, on 0.3). Worst half 0.3 + sqrt(24) x 0.02 +
    0.7 + 1.05; the stack's leaves would have reached 0.75 at low and 1.0 at
    high if the range had added the two stops instead."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    result = range_between_stops(study, sweep)
    assert (result.high.stop.id, result.low.stop.id) == ("high", "low")
    assert result.nominal.nominal == pytest.approx(20.6)
    assert result.interval.nominal == pytest.approx(0.0, abs=1e-12)
    assert result.interval.worst_case_half == pytest.approx(
        0.3 + math.sqrt(24) * 0.02 + 0.7 + 1.05)
    leaves = [t for t in result.terms if t.kind == "stop_position"]
    assert [(t.edge, t.shared) for t in leaves] == [("link_length", True), ("link_back", True)]
    assert [t.coefficient for t in leaves] == pytest.approx([-3.5, 3.5])
    assert [round(abs(t.high) * t.half, 6) for t in leaves] == [0.4, 0.6]
    assert [round(abs(t.low) * t.half, 6) for t in leaves] == [0.3, 0.45]


def test_the_range_is_none_unless_the_study_has_two_stops(tmp_path):
    study, sweep = load_fixture()
    assert range_between_stops(study, sweep) is not None
    def three(data):
        data["stops"].append({"id": "mid", "label": "mid", "target": 20.0})
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=three)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    assert range_between_stops(study, sweep) is None


def test_a_reach_check_reads_the_stops_own_measure_on_the_side_its_bound_names(tmp_path):
    """The low stop: nominal 9.6, fold [-0.34, 0.14]. at_least 9.0 -> 9.6 -
    0.34 - 9.0 = 0.26; at_most 9.5 -> 9.5 - 9.6 - 0.14 = -0.24 (nominal
    already past it: fail). RSS beside: half sqrt(0.2^2 + 0.04^2) about -0.1."""
    rss = math.sqrt(0.2 ** 2 + 0.04 ** 2)

    def reach(bound, value):
        def edit(data):
            data["checks"][0]["bound"] = bound
            data["checks"][0]["limit"]["value"] = value
        return edit
    for bound, value, margin, rss_margin, verdict in (
            ("at_least", 9.0, 0.26, 9.6 - 0.1 - rss - 9.0, "pass"),
            ("at_most", 9.5, -0.24, 9.5 - 9.6 + 0.1 - rss, "fail")):
        study_path, data_root, topologies = copy_fixture(
            tmp_path / bound, study_edit=reach(bound, value))
        study, sweep = load_kinematic_study(study_path, data_root, topologies)
        check = check_at_stop(study, sweep, "low_margin")
        assert check.margin == pytest.approx(margin)
        assert check.verdict == verdict
        assert rss_check_at_stop(study, sweep, "low_margin").min == pytest.approx(rss_margin)
    study_path, data_root, topologies = copy_fixture(
        tmp_path / "bad", study_edit=reach("above", 9.0))
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    with pytest.raises(KinematicStudyError, match="a bound is one of"):
        check_at_stop(study, sweep, "low_margin")


def gap_ref(ref):
    ref["study_ref"]["study_id"] = "fixture_anchor"
    ref["title"] = "Fixture anchor"
    ref["gap"] = "Neither stop is anchored yet"


def test_a_declared_gap_ref_has_no_band_and_leaves_every_stop_it_reaches_incomplete(tmp_path):
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path, ref_edit=gap_ref))
    (ref,) = study.study_refs
    assert (ref.study_id, ref.title, ref.terms, ref.total, ref.units) == (
        "fixture_anchor", "Fixture anchor", (), None, "mm")
    low = fold_at_stop(study, sweep, "low")
    assert low.stack.position.worst_case_half == 0.0
    assert low.interval == low.point.interval
    check = check_at_stop(study, sweep, "low_margin")
    assert check.complete is False
    assert any("fixture_anchor" in t and "Neither stop is anchored yet" in t
               and "not authored yet" in t for t in check.excluded_terms)


def test_a_declared_gap_whose_study_exists_is_refused(tmp_path):
    def stale(ref):
        ref["title"] = "Fixture chain"
        ref["gap"] = "not authored"
    with pytest.raises(KinematicStudyError, match="declared a gap, but a document"):
        load_kinematic_study(*copy_fixture_with_a_chain(tmp_path, ref_edit=stale))


def test_edges_beside_a_chain_are_no_leaf_of_the_first_cut_and_its_check_names_them(tmp_path):
    """2026-12-09 (the hub chain): a stack entry names edges ``beside`` its chain.
    The first cut folds the chain's line and none of them, and the check at
    each stop it reaches says so and is incomplete; ``study_edges`` lists them
    once, after the chain, for the study composed from the features."""
    def beside(ref):
        ref["beside"] = ["plate_attach_position", "link_to_plate"]
    study_path, data_root, topologies = copy_fixture_with_a_chain(tmp_path, ref_edit=beside)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    plain, _ = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path / "plain"))
    (ref,) = study.study_refs
    assert ref.beside == ("plate_attach_position", "link_to_plate")
    assert [t.edge for t in ref.terms] == ["link_length", "link_back"]
    for stop in ("low", "high"):
        assert fold_at_stop(study, sweep, stop).interval == fold_at_stop(plain, sweep, stop).interval
    check = check_at_stop(study, sweep, "low_margin")
    assert check.complete is False
    assert any("2 edges beside its chain (plate_attach_position, link_to_plate)" in t
               for t in check.excluded_terms)
    from tolerance_stack import zone_rules as zr
    edges = [e for _, e in zr.study_edges(zr.load_model(topologies), study_path)]
    # plate_attach_position is a contributor too: still one row
    assert edges[-3:] == ["link_length", "link_back", "link_to_plate"]
    assert edges.count("plate_attach_position") == 1


@pytest.mark.parametrize("edit, refusal", [
    (lambda ref: ref.update(beside=["link_back"]), "and the chain walks it"),
    (lambda ref: ref.update(beside=["no_such_edge"]), "does not declare"),
    (lambda ref: ref.update(beside=["link_to_plate", "link_to_plate"]), "twice"),
    (lambda ref: (gap_ref(ref), ref.update(beside=["link_to_plate"])), "a gap has no chain"),
])
def test_edges_beside_a_chain_are_refused_where_they_say_nothing_new(tmp_path, edit, refusal):
    with pytest.raises(KinematicStudyError, match=refusal):
        load_kinematic_study(*copy_fixture_with_a_chain(tmp_path, ref_edit=edit))


def test_two_stops_name_one_set_of_edges_beside_one_chain(tmp_path):
    def differ(data):
        data["stops"][1]["axial_stack"][0]["beside"] = ["link_to_plate"]
    study_path, data_root, topologies = copy_fixture_with_a_chain(tmp_path)
    data = json.loads(study_path.read_text(encoding="utf-8"))
    differ(data)
    study_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(KinematicStudyError, match="one chain has one set"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_declared_gap_needs_its_title(tmp_path):
    def untitled(ref):
        gap_ref(ref)
        del ref["title"]
    with pytest.raises(KinematicStudyError, match="both `gap`"):
        load_kinematic_study(*copy_fixture_with_a_chain(tmp_path, ref_edit=untitled))


def test_a_datum_stop_is_where_the_driver_is_zero(tmp_path):
    """The fixture's low stop sits at drive 5.0, so it cannot be the datum."""
    def datum(data):
        data["datum"] = {"stop": "low", "basis": "fixture"}
    study_path, data_root, topologies = copy_fixture_with_a_chain(tmp_path)
    data = json.loads(study_path.read_text(encoding="utf-8"))
    datum(data)
    study_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(KinematicStudyError, match="datum stop 'low' sits at driver 5.0"):
        load_kinematic_study(study_path, data_root, topologies)


def test_the_chain_rule_differs_from_the_folded_interval_routes_by_a_stated_amount(tmp_path):
    """The sub-study's own total is [-0.5, +0.5] about zero (worst half 0.5, RSS
    half sqrt(0.2^2 + 0.3^2) = 0.3606). Folded first and used as one band times
    J = 1.5 (the low stop), the worst case is the same 0.75 (the chain is
    linear, so worst case cannot tell the two routes apart) but the RSS half
    would be 1.5 x 0.5 = 0.75 -- a worst-case half read as one variate --
    against the chain rule's 1.5 x 0.3606 = 0.5408: 0.2092 too wide. The
    unscaled reading, "the direct fold +/- the sub-study's interval", misses
    the motion ratio entirely: its worst case is [-0.34 - 0.5, 0.14 + 0.5],
    0.25 short each way of the chain rule's [-1.09, 0.89]."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    (ref,) = study.study_refs
    assert ref.total.worst_case_half == pytest.approx(0.5)
    assert ref.total.rss_half == pytest.approx(math.sqrt(0.2 ** 2 + 0.3 ** 2))
    at_stop = fold_at_stop(study, sweep, "low")
    (group,) = at_stop.stack.groups
    assert group.reach == pytest.approx(1.5 * ref.total.worst_case_half)
    chain_rss = math.sqrt(sum((c.coefficient * c.sub.dimension.half_range) ** 2
                              for c in group.children))
    assert chain_rss == pytest.approx(1.5 * ref.total.rss_half)
    assert 1.5 * ref.total.worst_case_half - chain_rss == pytest.approx(0.2092, abs=1e-4)
    assert at_stop.interval.min - (-0.34 - 0.5) == pytest.approx(-0.25)
    assert (0.14 + 0.5) - at_stop.interval.max == pytest.approx(-0.25)


def test_a_zero_sensitivity_parameter_enters_no_leaf(tmp_path):
    study_path, data_root, topologies = copy_fixture_with_a_chain(tmp_path)
    run = data_root / "inbox" / "linkage-sweeps" / "kin-fixture-run.json"
    data = json.loads(run.read_text(encoding="utf-8"))
    data["sensitivity"]["by_measure"]["angle"][-1][1] = 0.0
    run.write_text(json.dumps(data), encoding="utf-8")
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    result = fold_at_stop(study, sweep, "low")
    assert [c["kind"] for c in result.stack.groups[0].as_dict()["children"]] == (
        ["zero_sensitivity"] * 2)
    assert result.interval.max == pytest.approx(HAND[1][1])      # the direct fold alone


def test_a_study_ref_names_the_unit_mismatch_in_the_existing_words(tmp_path):
    study_path, data_root, topologies = copy_fixture_with_a_chain(tmp_path, driver_unit="in")
    with pytest.raises(KinematicStudyError) as refusal:
        load_kinematic_study(study_path, data_root, topologies)
    message = str(refusal.value)
    assert "contributor 'fixture_chain'" in message
    assert "is in 'mm'" in message and "'drive.value' is a driver parameter in 'in'" in message
    assert "dimensionally wrong" in message


def test_a_study_ref_on_a_label_the_sweep_lacks_is_refused_naming_it(tmp_path):
    def nope(ref):
        ref["study_ref"]["parameter"] = "actuator.nope"
    with pytest.raises(KinematicStudyError, match="actuator.nope"):
        load_kinematic_study(*copy_fixture_with_a_chain(tmp_path, ref_edit=nope))


def test_a_study_ref_that_names_a_study_holding_a_study_ref_is_refused_as_nesting(tmp_path):
    study_path, data_root, topologies = copy_fixture_with_a_chain(tmp_path)
    inner = json.loads(study_path.read_text(encoding="utf-8"))
    inner["id"] = "inner"
    inner["contributors"].append(inner["stops"][0]["axial_stack"][0] | {
        "study_ref": inner["stops"][0]["axial_stack"][0]["study_ref"] | {
            "parameter": "link.length"}})
    (topologies / "kinematic_study_inner.json").write_text(json.dumps(inner), encoding="utf-8")
    outer = json.loads(study_path.read_text(encoding="utf-8"))
    outer["stops"][0]["axial_stack"][0]["study_ref"]["study_id"] = "inner"
    study_path.write_text(json.dumps(outer), encoding="utf-8")
    with pytest.raises(KinematicStudyError, match="nested study_refs are not supported in v0"):
        load_kinematic_study(study_path, data_root, topologies)


def test_a_study_ref_with_an_edge_of_its_own_is_refused(tmp_path):
    def edged(ref):
        ref["edge"] = "link_length"
    with pytest.raises(KinematicStudyError, match="carries no edge, parameters or band"):
        load_kinematic_study(*copy_fixture_with_a_chain(tmp_path, ref_edit=edged))


def test_a_check_is_incomplete_while_a_study_ref_leaf_is_open_and_says_which(tmp_path):
    """``link_back`` cites ``confidence: untraced`` in the fixture: it is open in the
    sub-study, so it is open here -- and the check's own ``complete: true``
    cannot paper over it."""
    study, sweep = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    (ref,) = study.study_refs
    assert ref.completeness["open_terms"] == ["link_back"]
    check = check_at_stop(study, sweep, "low_margin")
    assert check.complete is False
    assert any("fixture_chain" in t and "link_back" in t for t in check.excluded_terms)


def test_the_projection_carries_the_group_and_every_leaf_at_every_point(tmp_path):
    _, data_root, topologies = copy_fixture_with_a_chain(tmp_path)
    projection = builder.build(topologies, data_root, provenance={"built_at": "fixture"})
    (row,) = projection["studies"]
    assert row["status"] == "ok", row["error"]
    assert (row["contributor_count"], row["study_ref_count"]) == (2, 1)
    (ref,) = row["study_refs"]
    assert ref["study"] == "fixture_chain" and ref["completeness"]["open_terms"] == ["link_back"]
    assert [c["edge"] for c in ref["children"]] == ["link_length", "link_back"]
    assert {len(c["by_point"]) for c in ref["children"]} == {3}
    assert [e["entry"] for e in ref["entries"]] == DRIVE_J
    assert ref["stops"] == ["low", "high"] and ref["gap"] is None
    assert "x_interval" not in json.dumps(row) and "applies_to" not in json.dumps(row)
    for stop in row["stops"]:
        (group,) = stop["groups"]
        assert group["study"] == "fixture_chain" and len(group["children"]) == 2
        assert group["stop_position"] is True
        assert [c["shared_with_other_stop"] for c in group["children"]] == [True, True]
        assert group["entry"] == stop["driver_entry"] == DRIVE_J[stop["index"]]
        linkage, position = stop["sub_stacks"]
        assert (linkage["kind"], position["kind"]) == builder.SUB_STACK_KINDS
        envelope_row = row["envelope"][stop["index"]]
        assert linkage["worst_case_half"] == envelope_row["worst_case_half"]
        assert position["position"]["worst_case_half"] == pytest.approx(0.5)
        assert position["shared"] == ["link_length", "link_back"]
        assert stop["worst_case_half"] == pytest.approx(
            linkage["worst_case_half"] + position["worst_case_half"], abs=1e-6)
    assert row["range"]["high"] == "high" and row["range"]["nominal_measure"] == pytest.approx(
        20.6)
    assert [c["kind"] for c in row["range"]["cancelled"]] == ["linkage", "stop_position"]


def test_the_projection_puts_a_declared_gap_ref_on_the_gap_list(tmp_path):
    _, data_root, topologies = copy_fixture_with_a_chain(tmp_path, ref_edit=gap_ref)
    projection = builder.build(topologies, data_root, provenance={"built_at": "fixture"})
    (row,) = projection["studies"]
    assert row["status"] == "ok", row["error"]
    gaps = [g for g in row["gap_rows"] if g.get("study")]
    assert gaps == [{"edge": None, "study": "fixture_anchor", "title": "Fixture anchor",
                     "gap": "Neither stop is anchored yet", "stops": ["low", "high"],
                     "band_source": {"kind": "gap"}, "drawings": []}]
    assert row["gap_count"] == len(row["gap_rows"])
    (ref,) = row["study_refs"]
    assert (ref["total"], ref["children"], ref["gap"]) == (
        None, [], "Neither stop is anchored yet")
    for stop in row["stops"]:
        (group,) = stop["groups"]
        assert (group["gap"], group["children"], group["stop_position"]) == (
            "Neither stop is anchored yet", [], True)


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
@pytest.mark.parametrize("stop, index, entry, children", [
    ("minus7", 0, -1.728, [("piston_head_upper_thickness", 1, 1.728, 0.432),
                           ("piston_head_lower_thickness", 1, 1.728, 0.086),
                           ("gas_spring_mount_flange_to_end_stop", 1, 1.728, 0.864),
                           ("piston_cover_flange_to_end_stop", -1, 1.728, 0.035)]),
])
def test_real_the_travel_study_enters_the_low_stop_by_its_terms(
        stop, index, entry, children):
    """The motion ratio at the low stop and the travel's four leaves it scales:
    the low stop's contact is the feather contact moved by the travel. The
    feather stop's stack does not hold it."""
    study, sweep = load_kinematic_study(REAL_STUDY, REAL_DATA)
    ref = next(r for r in study.study_refs
               if r.study_id == "vpa_pitch_linkage_travel_between_end_stops")
    assert (ref.parameter, ref.units, ref.stops) == ("actuator.value", "mm", ("minus7",))
    assert stop_index(study, sweep, stop) == index
    group = fold_at_stop(study, sweep, stop).stack.groups[1]
    assert group.ref is ref
    assert round(group.entry, 3) == entry
    assert [(c.sub.edge, c.sign, round(c.coefficient, 3), round(c.magnitude, 3))
            for c in group.children] == children
    assert ref.completeness["open_terms"] == []
    assert round(group.reach, 3) == round(abs(entry) * ref.total.worst_case_half, 3)
    assert ref not in study.stop("plus72").axial_stack


def test_a_band_about_nominal_keeps_its_asymmetry_and_its_citation(tmp_path):
    """``Dimension.about_nominal``: the sub-study term's band as a variation."""
    study, _ = load_kinematic_study(*copy_fixture_with_a_chain(tmp_path))
    source = study.study_refs[0].terms[1].source          # 2.8 .. 3.4 about 3.0
    shifted = source.about_nominal()
    assert (shifted.nominal, shifted.min, shifted.max) == (
        0.0, pytest.approx(-0.2), pytest.approx(0.4))
    assert shifted.half_range == pytest.approx(source.half_range)
    assert shifted.source_ref is source.source_ref


# --------------------------------------------------------------------------- #
# 10. the annotator's served read set (handoff                                #
#     the_scene_pane_is_one_flyout_that_reads_over_http)                      #
# --------------------------------------------------------------------------- #

def _read_set_tree(tmp_path: Path):
    data = tmp_path / "data"
    sweeps = data / "inbox" / "linkage-sweeps"
    sweeps.mkdir(parents=True)
    _sweep(sweeps / "run-old.json", "run-old", "2026-10-01T00:00:00Z", ["topo_a"])
    _sweep(sweeps / "run-new.json", "run-new", "2026-10-02T00:00:00Z", None,
           schema="linkage-sweep/v9")
    (sweeps / "broken.json").write_text("{not json", encoding="utf-8")
    meshes = data / "meshes"
    (meshes / "bb").mkdir(parents=True)
    (meshes / "bb" / "provenance.json").write_text(
        json.dumps({"label": "Bolt", "part_id": "bolt_1"}), encoding="utf-8")
    (meshes / "aa").mkdir()               # no sidecar: listed as itself
    names = data / builder.PART_NAMES_PROJECTION
    names.parent.mkdir(parents=True)
    names.write_text(json.dumps({"parts": {"123": "bolt"}}), encoding="utf-8")
    contacts = data / builder.CONTACT_SUGGESTIONS_PROJECTION
    contacts.parent.mkdir(parents=True)
    contacts.write_text(json.dumps({"topologies": []}), encoding="utf-8")
    topologies = tmp_path / "topologies"
    topologies.mkdir()
    (topologies / builder.MESH_ALIASES_NAME).write_text(
        json.dumps({"aliases": [{"part": "x", "part_id": "bolt_1"}]}), encoding="utf-8")
    return data, topologies


def test_the_read_set_lists_what_a_folder_walk_finds_and_copies_each_run_byte_for_byte(tmp_path):
    """A static mount lists no directory, so the annotator reading over HTTP
    gets the mesh list and the run list from this index -- answered the way
    apps/annotate/storage/fsa.js's walk answers (every mesh directory, its
    sidecar's label or its own name; every run file that parses, by its stem,
    whatever its schema) -- and each run's bytes from the copy beside it."""
    data, topologies = _read_set_tree(tmp_path)
    out_dir = data / builder.PROJECTION_SUBDIR
    stale = out_dir / builder.ANNOTATE_SWEEPS_SUBDIR / "gone.json"
    stale.parent.mkdir(parents=True)
    stale.write_text("{}", encoding="utf-8")
    written = builder.write_annotate_read_set(out_dir, topologies, data,
                                              {"built_at": "fixture"})
    index = json.loads((out_dir / builder.ANNOTATE_READ_SET_NAME).read_text(encoding="utf-8"))
    assert written[0] == out_dir / builder.ANNOTATE_READ_SET_NAME
    assert index["schema"] == builder.SCHEMA_ANNOTATE_READ_SET
    assert index["meshes"] == [{"sha256": "aa", "label": "aa", "part_id": None},
                               {"sha256": "bb", "label": "Bolt", "part_id": "bolt_1"}]
    assert index["mesh_aliases"] == {"aliases": [{"part": "x", "part_id": "bolt_1"}]}
    assert index["part_names"] == {"parts": {"123": "bolt"}}
    assert index["contact_suggestions"] == {"topologies": []}
    assert index["sweep_runs"] == [
        {"run_id": "run-new", "ts": "2026-10-02T00:00:00Z", "mechanism": "mech_run-new"},
        {"run_id": "run-old", "ts": "2026-10-01T00:00:00Z", "mechanism": "mech_run-old"},
    ]
    copies = sorted(p.name for p in (out_dir / builder.ANNOTATE_SWEEPS_SUBDIR).glob("*.json"))
    assert copies == ["run-new.json", "run-old.json"]      # the stale copy is wiped
    src = data / "inbox" / "linkage-sweeps" / "run-old.json"
    assert (out_dir / builder.ANNOTATE_SWEEPS_SUBDIR / "run-old.json").read_bytes() == src.read_bytes()


def test_an_empty_data_root_publishes_an_empty_read_set(tmp_path):
    """No meshes, no runs, no names: the ordinary first-run state, written as
    such rather than refused -- the annotator then reads no parts and no runs."""
    out_dir = tmp_path / "data" / builder.PROJECTION_SUBDIR
    builder.write_annotate_read_set(out_dir, tmp_path / "none", tmp_path / "data",
                                    {"built_at": "fixture"})
    index = json.loads((out_dir / builder.ANNOTATE_READ_SET_NAME).read_text(encoding="utf-8"))
    assert (index["meshes"], index["sweep_runs"], index["mesh_aliases"],
            index["part_names"], index["contact_suggestions"]) == ([], [], None, None, None)


def test_the_annotators_config_names_the_read_set_the_builder_writes():
    """apps/annotate/storage/http.js reads the read set at the paths its config
    names, relative to the directory the served mount publishes -- which is the
    builder's projection dir's parent, the one drawing-checker serves."""
    annotate = (REPO_ROOT / "apps" / "annotate" / "config.js").read_text(encoding="utf-8")

    def line(key, parts):
        return f"{key}: [" + ", ".join(f'"{x}"' for x in parts) + "]"

    served = ("data",) + builder.PROJECTION_SUBDIR.parent.parts
    assert line("servedDataDir", served) in annotate
    kin = ("data",) + builder.PROJECTION_SUBDIR.parts
    assert line("annotateReadSet", kin + (builder.ANNOTATE_READ_SET_NAME,)) in annotate
    assert line("annotateSweepsDir", kin + (builder.ANNOTATE_SWEEPS_SUBDIR,)) in annotate
    # The names the index copies are the files the folder walk reads.
    assert line("partNamesProjection", ("data",) + builder.PART_NAMES_PROJECTION.parts) in annotate
    assert line("contactSuggestions",
                ("data",) + builder.CONTACT_SUGGESTIONS_PROJECTION.parts) in annotate
    assert f'"{builder.MESH_ALIASES_NAME}"]' in annotate


# --------------------------------------------------------------------------- #
# 9. a row shows the numbers the fold used, or refuses                         #
#    (a_kinematic_row_shows_the_numbers_the_fold_uses_or_refuses, 2026-11-08)  #
# --------------------------------------------------------------------------- #

def _worst_case_from_displays(rows):
    """The worst-case interval re-summed from the displayed records alone."""
    lo = hi = 0.0
    for row in rows:
        d = row.display
        if d["refused"] or row.term is None:
            continue
        ends = (d["sensitivity"] * d["band"]["min"], d["sensitivity"] * d["band"]["max"])
        lo += min(ends)
        hi += max(ends)
    return lo, hi


def test_a_row_prints_the_skeletons_nominal_and_the_band_the_fold_used():
    study, sweep = load_fixture()
    rows = {r.contributor.edge: r for r in fold_at(study, sweep, 0).rows}
    link = rows["link_length"].display
    assert not link["refused"]
    assert link["nominal"] == 100.0                      # geometry.values, not the band's 0
    assert (link["min"], link["max"]) == pytest.approx((99.9, 100.3))
    assert link["nominal_source"] == {
        "kind": "skeleton", "sweep": sweep.run_id, "keys": ["link.length"]}
    assert link["sensitivity"] == pytest.approx(2.0)
    assert link["contribution"] == pytest.approx(0.4)    # coefficient 2 x half range 0.2
    sphere = rows["plate_attach_position"].display
    assert sphere["vector"] == [1.0, 2.0, 3.0]
    assert (sphere["min"], sphere["max"]) == (0.0, pytest.approx(0.02))


@pytest.mark.parametrize("point", [0, 1, 2])
def test_the_displayed_bands_re_sum_to_the_fold_so_a_displayed_only_edit_reddens(point):
    study, sweep = load_fixture()
    result = fold_at(study, sweep, point)
    lo, hi = _worst_case_from_displays(result.rows)
    assert (lo, hi) == pytest.approx((result.interval.min, result.interval.max), abs=1e-12)
    for row in result.rows:
        if row.term is not None:
            assert row.display["band"]["min"] == row.term.element.min
            assert row.display["band"]["max"] == row.term.element.max
            assert row.display["sensitivity"] == row.term.sign * row.term.coefficient
    # The witness: a display whose band was edited without the term it came
    # from no longer re-sums to the fold.
    edited = [{**r.display, "band": {**r.display["band"], "max": r.display["band"]["max"] + 1}}
              if r.term is not None and r.display["band"] else r.display for r in result.rows]
    drift = sum(d["sensitivity"] * d["band"]["max"] for d in edited if not d["refused"])
    assert drift != pytest.approx(result.interval.max, abs=1e-6)


def test_a_term_with_no_geometry_key_is_a_refusal_row_and_the_totals_say_incomplete(tmp_path):
    def drop_the_key(data):
        del data["contributors"][0]["geometry"]
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=drop_the_key)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    result = fold_at(study, sweep, 0)
    row = next(r for r in result.rows if r.contributor.edge == "link_length")
    d = row.display
    assert d["refused"] and "geometry key" in d["reason"]
    assert (d["nominal"], d["min"], d["max"]) == (None, None, None)
    assert d["sensitivity"] is None and d["contribution"] is None
    assert result.refused_count == 1
    assert builder.project_point(result)["refused_count"] == 1
    assert row.term is not None                  # the fold still took it: hence "incomplete"
    spec = study.checks[0]["check_id"] if study.checks else None
    if spec:
        assert check_at_stop(study, sweep, spec).complete is False


def test_a_geometry_key_the_sweep_lacks_is_a_refusal_naming_it(tmp_path):
    def rename(data):
        data["contributors"][0]["geometry"] = ["link.no_such_length"]
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=rename)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    d = fold_at(study, sweep, 0).rows[0].display if False else next(
        r for r in fold_at(study, sweep, 0).rows if r.contributor.edge == "link_length").display
    assert d["refused"] and "link.no_such_length" in d["reason"]


def test_a_gap_row_is_a_refusal_row_that_still_shows_its_sensitivity(tmp_path):
    # Since 2026-11-22 (the_blade_pitch_study_folds_on_v2_and_names_what_v2_adds):
    # the sweep's sensitivity is real whatever the band is, and it is what
    # says what a band on a v2 part not yet cited would cost. Its contribution
    # needs a band, so it stays empty, and the row still refuses.
    def unband(data):
        data["contributors"][1]["dimension_ref"]["edge"] = "plate_attach_unbanded"
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=unband)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    gap = next(r for r in fold_at(study, sweep, 0).rows if r.kind == "gap")
    assert gap.display["refused"]
    assert gap.display["sensitivity"] == gap.sign * gap.coefficient == pytest.approx(5.0)
    assert gap.display["contribution"] is None
    assert fold_at(study, sweep, 0).refused_count == 1


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_every_linkage_row_prints_its_skeleton_nominal_and_no_row_is_blank():
    study, sweep = load_kinematic_study(REAL_STUDY, REAL_DATA)
    for stop in study.stops:
        rows = {r.contributor.edge: r.display for r in fold_at_stop(study, sweep, stop.id).point.rows}
        assert not any(d["refused"] for d in rows.values())
        link = rows["pitch_link_length"]
        assert (round(link["nominal"], 2), round(link["min"], 2), round(link["max"], 2)) == (
            105.99, 105.96, 106.02)
        tan = rows["tan_link_length"]
        assert (round(tan["nominal"], 2), round(tan["min"], 2), round(tan["max"], 2)) == (
            61.40, 61.35, 61.45)
        assert tan["nominal_source"]["kind"] == "cited"
        assert tan["nominal_source"]["skeleton"] == pytest.approx(61.4504, abs=5e-5)
        assert tan["nominal_source"]["skeleton_offset"] == pytest.approx(0.0504, abs=5e-5)
        plate = rows["pitch_plate_attach_height"]
        assert plate["band_from"]["edge"] == "pitch_plate_flange_to_link_hole"
        assert (plate["min"], plate["max"]) == pytest.approx(
            (plate["nominal"] - 0.1, plate["nominal"] + 0.1))
        assert plate["sensitivity"] is not None and plate["nominal"] == pytest.approx(79.666)


# --------------------------------------------------------------------------- #
# 9. a model that reuses another's ids, shared columns, and the v2 study       #
#    (handoff the_blade_pitch_study_folds_on_v2_and_names_what_v2_adds)        #
# --------------------------------------------------------------------------- #

V2_STUDY = (REPO_ROOT / "docs" / "topologies"
            / "kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json")

#: v1's six contributors, each by the v2 edge that stands where it does. The
#: table of the handoff's deliverable 3, and the only place it is written.
V1_TO_V2 = {
    "pitch_link_length": "pitch_link_length",
    # Since 2026-12-01 v2 states the arm's lever on its own edge from the
    # blade root bore: pitch_arm_radius's v1 ends (a seat on both parts) are
    # not v2's, where face A and the shoulder are two faces across a gap.
    "pitch_arm_radius": "pitch_arm_bore_to_link_bore",
    "pitch_plate_attach_height": "pitch_plate_link_flanged_bushing_height",
    "tan_link_length": "tan_link_length",
    "tan_link_mount_height": "tan_link_mount_height",
    "pitch_plate_tan_link_attach_radius": "pitch_plate_tan_link_flanged_bushing_radius",
}


#: v2's contributors with columns of their own that stand where no v1
#: contributor does, each with why it is there.
V2_OWN_ROWS = {
    "pitch_plate_slide_bushings_to_piston_body": (
        "the piston body tipping in the mount's two guide rings (handoff "
        "the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets)"),
}


def _relabel_fixture(root: Path, ids_from):
    """The copied fixture topology, declaring ``ids_from`` (or not), and a
    second model ``kin_upstream`` -- the fixture's own graph under another id
    -- for a band or a run to come from."""
    path = root / "topologies" / "topology_kin_fixture.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    upstream = dict(data, id="kin_upstream")
    (root / "topologies" / "topology_kin_upstream.json").write_text(
        json.dumps(upstream), encoding="utf-8")
    if ids_from is not None:
        data["ids_from"] = ids_from
    path.write_text(json.dumps(data), encoding="utf-8")


def _features_from(topology):
    def edit(data):
        _features(data)
        for entry in data["geometry"]["features"]:
            entry["topology"] = topology
    return edit


def test_a_run_naming_the_model_this_one_reuses_ids_from_is_read(tmp_path):
    study_path, data_root, topologies = copy_fixture(
        tmp_path, sweep_edit=_features_from("kin_upstream"))
    _relabel_fixture(topologies.parent, ids_from="kin_upstream")
    study, _ = load_kinematic_study(study_path, data_root, topologies)
    assert [c.feature_source for c in study.contributors] == ["artifact", "artifact"]


@pytest.mark.parametrize("ids_from", [None, "kin_upstream"])
def test_a_run_naming_any_other_model_still_refuses(tmp_path, ids_from):
    # Without ids_from the upstream model is just another model; with it, a
    # third model is still another one.
    named = "kin_upstream" if ids_from is None else "kin_third"
    study_path, data_root, topologies = copy_fixture(
        tmp_path, sweep_edit=_features_from(named))
    _relabel_fixture(topologies.parent, ids_from=ids_from)
    with pytest.raises(KinematicStudyError,
                       match=rf"topology '{named}' vs 'kin_fixture'.*refusing to fold"):
        load_kinematic_study(study_path, data_root, topologies)


def _second_on_the_length_column(data):
    """Two more rows on link.length: a banded one (its own term on the same
    coefficient) and a route row with no value."""
    data["contributors"] += [
        {"edge": "plate_attach_position", "parameters": ["link.length"],
         "geometry": ["link.length"], "feature": {"edge": "link_length"}, "zone": "band",
         "dimension_ref": {"topology": "kin_fixture", "edge": "plate_attach_position"}},
        {"edge": "plate_attach_unbanded", "parameters": ["link.length"],
         "geometry": ["link.length"], "feature": {"edge": "link_length"}, "zone": "band",
         "route_of": "link_length", "gap": "no value yet"},
    ]
    data["contributors"][1]["edge"] = "link_to_plate"


def test_two_contributors_may_share_a_column_each_its_own_term(tmp_path):
    """Point 0, J_len = 2: link_length's [-0.1, 0.3] -> [-0.2, 0.6], the
    second band's +-0.02 -> +-0.04, the sphere's +-0.1 as before; the route
    row shows the same coefficient and enters nothing."""
    study_path, data_root, topologies = copy_fixture(
        tmp_path, study_edit=_second_on_the_length_column)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    rows = {r.contributor.edge: r for r in fold_at(study, sweep, 0).rows}
    assert rows["plate_attach_position"].term.coefficient == pytest.approx(2.0)
    assert rows["link_length"].term.coefficient == pytest.approx(2.0)
    route = rows["plate_attach_unbanded"]
    assert route.kind == "gap" and route.term is None
    assert (route.sign, route.coefficient) == (rows["link_length"].sign,
                                               rows["link_length"].coefficient)
    assert route.display["sensitivity"] == pytest.approx(2.0)
    interval = fold_at(study, sweep, 0).interval
    assert (interval.min, interval.max) == pytest.approx((-0.34, 0.74))


def _route_to_nothing(c):
    c["route_of"] = "no_such_edge"


def _route_on_other_columns(c):
    c.update(parameters=["link.point_a[0]"], geometry=["link.point_a[0]"],
             feature={"node": "plate_attach"})


@pytest.mark.parametrize("edit, match", [
    (_route_to_nothing, "not a contributor"),
    (_route_on_other_columns, "but reads"),
])
def test_a_route_row_names_a_contributor_on_its_own_columns(tmp_path, edit, match):
    def bad_route(data):
        _second_on_the_length_column(data)
        edit(data["contributors"][-1])
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=bad_route)
    with pytest.raises(KinematicStudyError, match=match):
        load_kinematic_study(study_path, data_root, topologies)


def _inline_length(data, lender, half=None):
    band = {"id": "link_length", "name": "Link length", "nominal": 0.0, "min": -0.1,
            "max": 0.3, "source_ref": {"kind": "spec", "document": "FIXTURE-1.pdf",
                                       "sheet": 1, "confidence": "traced"}}
    if half is not None:
        band.update(min=-half, max=half)
    c = data["contributors"][0]
    del c["dimension_ref"]
    c.update(dimension=band, units="mm", borrowed_from=lender)


def test_an_inline_band_borrowed_from_another_models_edge_is_paired_and_says_so(tmp_path):
    lender = {"topology": "kin_upstream", "edge": "link_length"}
    study_path, data_root, topologies = copy_fixture(
        tmp_path, study_edit=lambda d: _inline_length(d, lender))
    _relabel_fixture(topologies.parent, ids_from=None)
    study, sweep = load_kinematic_study(study_path, data_root, topologies)
    by_edge = {c.edge: c for c in study.contributors}
    assert by_edge["link_length"].value_from("kin_fixture") == "other_model"
    assert by_edge["plate_attach_position"].value_from("kin_fixture") == "this_model"
    assert fold_at(study, sweep, 0).interval.max == pytest.approx(HAND[0][1])


def test_an_inline_band_that_is_not_its_lenders_refuses(tmp_path):
    lender = {"topology": "kin_upstream", "edge": "link_length"}
    study_path, data_root, topologies = copy_fixture(
        tmp_path, study_edit=lambda d: _inline_length(d, lender, half=0.05))
    _relabel_fixture(topologies.parent, ids_from=None)
    with pytest.raises(KinematicStudyError, match="is not edge 'link_length'"):
        load_kinematic_study(study_path, data_root, topologies)


def test_value_from_is_none_for_a_gap_and_other_model_for_a_cross_model_ref(tmp_path):
    def cross(data):
        data["contributors"][1]["dimension_ref"]["topology"] = "kin_upstream"
        data["contributors"].append(
            {"edge": "plate_attach_unbanded", "parameters": ["link.length"],
             "geometry": ["link.length"], "feature": {"edge": "link_length"},
             "zone": "band", "gap": "no value yet"})
    study_path, data_root, topologies = copy_fixture(tmp_path, study_edit=cross)
    _relabel_fixture(topologies.parent, ids_from=None)
    study, _ = load_kinematic_study(study_path, data_root, topologies)
    assert [c.value_from("kin_fixture") for c in study.contributors] == [
        "this_model", "other_model", "none"]


#: v1's stop stacks that v2 now has its own twin of, by id. The edges each one
#: selects exist in v2 under the same id and carry v1's dimension.
V1_TO_V2_STUDY = {
    "vpa_pitch_linkage_travel_between_end_stops":
        "vpa_end_stop_v2_travel_between_end_stops",
    # 2026-12-09 (the_piston_body_is_held_in_the_end_stop_model): v2 carries the
    # piston body's top face, so the feather chain walks v2's own edges
    "vpa_pitch_linkage_feather_stop_axial_position":
        "vpa_end_stop_v2_feather_stop_axial_position",
}

#: A stop stack's edge v2 carries under its own id: v1's flange node is on the
#: body alone and v2's flange is the seat both parts share, so the edge's ends,
#: and with them its id, differ. Same citation, same band.
V1_TO_V2_STACK_EDGES = {"piston_body_flange_to_top": "piston_body_flange_seat_to_top"}

#: The hub's chain, v2's own and v1 has no twin (authored on the model
#: 2026-12-03, a declared gap until 2026-12-09, handoff
#: the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps): the blade
#: 1 outboard bore from datum A, and A to the mount's seat face F.
V2_HUB_CHAIN_STUDIES = {"vpa_end_stop_v2_blade_bores_to_tan_link_mount_face"}

#: Its four leaves, each folded at both stops with the driver's |J|, the band
#: the first cut reads (the edges beside the chain are the composed study's).
V2_HUB_CHAIN_LEAVES = {
    ("vpa_end_stop_v2_blade_bores_to_tan_link_mount_face", edge): half for edge, half in (
        ("hub_main_bearing_seat_face_to_blade1_outboard_bearing_bore", 0.05),
        ("hub_main_bearing_seat_face_to_top_bearing_flange", 0.10),
        ("hub_top_flange_to_top_deck", 0.05),
        ("hub_tan_link_mount_seat_to_top_deck", 0.05))}

#: The ten v2 edges that took the citation v1 holds under the same id (handoff
#: v2_carries_the_ten_citations_v1_already_has_and_its_own_stop_stacks).
TEN_COPIED = (
    "gas_spring_mount_datum_a_to_end_stop", "gas_spring_mount_flange_to_end_stop",
    "piston_cover_flange_to_end_stop", "piston_head_lower_thickness",
    "piston_head_upper_thickness", "tan_link_length", "tan_link_mount_overall_height",
    "piston_head_lower_face_flatness",
)
# The tenth, pitch_arm_link_hole_to_clocking_hole, left v2 on 2026-12-01: its
# band is the clocking holes' zone, now read off 215071-C onto
# pitch_arm_bore_to_clocking_holes (READ_OFF_THE_SHEETS). Two more left on
# 2026-12-11 (handoff the_fresh_reads_sure_findings_are_entered_in_the_model):
# pitch_link_length reads 213861-002 (V2_DIFFERS_FROM_V1), and
# piston_head_lower_face_flatness cites the lower face's own ∥ 0.05 A, the same
# width as the ⏥ 0.05 v1 kept (TEN_COPIED_THEN_RECITED). v1 took the same
# ∥ 0.05 A on 2026-12-13 (handoff v1_is_worked_down_the_hit_list: the ⏥ 0.05
# is datum A's, the upper face), so the edge is a copy again.
TEN_COPIED_THEN_RECITED = ()

#: Each of v2's six contributors, where its band comes from on v2 and why it
#: still equals v1's. Every band is v2's own edge's since 2026-11-23 (handoff
#: v2_reads_the_pitch_plate_the_pitch_arm_and_the_tangential_link_sheets); a
#: contributor whose v2 reading parts from v1's moves to V2_DIFFERS_FROM_V1.
V2_EQUALS_V1_BECAUSE = {
    "pitch_plate_link_flanged_bushing_height": (
        "read off 215735-A: the 5X frame v1's pitch_plate_flange_to_link_hole cites, "
        "read the same way"),
    "tan_link_length": (
        "read off 213863-004-A onto tan_link_race_bores: the callout v1's "
        "tan_link_length cites"),
    "tan_link_mount_height": "copied from v1: 215198-A",
    "pitch_plate_tan_link_flanged_bushing_radius": (
        "read off 215735-A: the 3X frame v1's pitch_plate_tan_link_attach_radius cites"),
}

#: v2 contributors whose band now differs from v1's, with the reading that
#: moved it: (the reading, v2's half-band, v1's half-band).
V2_DIFFERS_FROM_V1 = {
    "pitch_arm_bore_to_link_bore": (
        "read off 215071-C: the link bore's ⌖ Ø0.13Ⓛ A B C at basic 50.00 from the "
        "blade root bore (handoff the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_"
        "clocking_holes_and_clamps_the_race_between_its_tabs), where v1 reads the "
        "end-stop workbook's B26", 0.065, 0.015),
    "pitch_link_length": (
        "read off 213861-002 onto pitch_link_race_bores: the ⌖ Ø0.15 B about the basic "
        "106.0 (handoff the_fresh_reads_sure_findings_are_entered_in_the_model), where v1 "
        "reads the end-stop workbook's B31, untraced", 0.075, 0.03),
}

#: v2's own numbers since 2026-12-01, measured: per stop the worst-case and
#: RSS halves and the S461-261 reach margin; and the range between the stops
#: (worst, RSS). v1's are REAL and REAL_STACKS, unchanged.
# 2026-12-09: the hub chain's four leaves enter both stops (before: -7
# 2.434 / 1.039 / -0.442, +72 0.861 / 0.299 / 1.140; the range 1.836 / 0.986).
# 2026-12-11: the pitch link's length reads 213861-002's +/-0.075, where it read
# the workbook's +/-0.03 (before: -7 2.866 / 1.064 / -0.874, +72 1.173 / 0.342 /
# 0.828; the range 1.956 / 0.988).
V2_REAL = {"minus7": (2.937, 1.069, -0.945), "plus72": (1.242, 0.358, 0.758)}

#: The route rows Jeff ruled zero on 2026-12-02 (handoff
#: the_december_2_rulings_are_entered): each reads its edge's band, zero wide by
#: ruling, so it enters as a term of zero width and moves no total.
V2_RULED_ZERO_ROWS = {
    f"{k}_{s}" for k in ("pitch_link", "tan_link")
    for s in ("lower_outer_race_od_to_centre", "upper_outer_race_od_to_centre",
              "lower_ball_joint", "upper_ball_joint", "flanged_bushing_wall")} | {
    "pitch_link_lower_inner_race_bore_to_ball", "tan_link_lower_inner_race_bore_to_ball",
    "tan_link_upper_inner_race_face_to_ball"}
V2_REAL_RANGE = (1.957, 0.988)


def _both_real():
    v1 = load_kinematic_study(REAL_STUDY, REAL_DATA)
    v2 = load_kinematic_study(V2_STUDY, REAL_DATA)
    return v1, v2


def _terms_by_edge(result, rename=None):
    """{edge: (sign, coefficient, min, max)} for each term a stop's fold took."""
    out = {}
    for row in result.point.rows:
        if row.term is not None:
            edge = (rename or {}).get(row.contributor.edge, row.contributor.edge)
            out[edge] = (row.term.sign, row.term.coefficient,
                         row.term.element.min, row.term.element.max)
    for group in (*result.point.groups, *result.stack.groups):
        for child in group.children:
            if child.term is not None:
                out[(V1_TO_V2_STUDY.get(group.ref.study_id, group.ref.study_id)
                     if rename else group.ref.study_id,
                     V1_TO_V2_STACK_EDGES.get(child.sub.edge, child.sub.edge)
                     if rename else child.sub.edge)] = (
                    child.term.sign, child.term.coefficient,
                    child.term.element.min, child.term.element.max)
    return out


def _range_terms(result, rename):
    return {(rename.get(t.edge, t.edge), t.kind): (t.coefficient, t.half)
            for t in result.terms if t.term is not None}


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_v2_folds_to_v1s_numbers_at_both_stops_and_over_the_range():
    """(a) Parity, computed: v2's study is v1's study on v2's parts -- the same
    total and the same terms at each stop and in the range between them, with
    v2's own edges under every band. Which contributor equals v1's and why is
    V2_EQUALS_V1_BECAUSE; one that differs is V2_DIFFERS_FROM_V1."""
    assert set(V2_EQUALS_V1_BECAUSE) | set(V2_DIFFERS_FROM_V1) == set(V1_TO_V2.values())
    assert not set(V2_EQUALS_V1_BECAUSE) & set(V2_DIFFERS_FROM_V1)
    (s1, w1), (s2, w2) = _both_real()
    for stop in ("plus72", "minus7"):
        a, b = fold_at_stop(s1, w1, stop), fold_at_stop(s2, w2, stop)
        mine, theirs = _terms_by_edge(b), _terms_by_edge(a, rename=V1_TO_V2)
        for edge, why in V2_EQUALS_V1_BECAUSE.items():
            assert mine.get(edge) == theirs.get(edge), f"{edge} ({why}) at {stop}"
        # A band that moved keeps its contributor's sign and coefficient: the
        # sensitivity is the sweep's, the band is the reading's.
        for edge, (why, half, v1_half) in V2_DIFFERS_FROM_V1.items():
            sign, coefficient, low, high = mine.pop(edge)
            v1_sign, v1_coefficient, v1_low, v1_high = theirs.pop(edge)
            assert (sign, coefficient) == (v1_sign, v1_coefficient), f"{edge} at {stop}"
            assert (low, high) == pytest.approx((-half, half)), f"{edge} ({why})"
            assert (v1_low, v1_high) == pytest.approx((-v1_half, v1_half)), edge
        for edge in V2_RULED_ZERO_ROWS:
            assert mine.pop(edge)[2:] == (0.0, 0.0), f"{edge} at {stop}"
        for leaf, half in V2_HUB_CHAIN_LEAVES.items():
            assert mine.pop(leaf)[2:] == pytest.approx((-half, half)), f"{leaf} at {stop}"
        assert mine == theirs
        worst, rss, margin = V2_REAL[stop]
        assert (b.interval.worst_case_half, b.interval.rss_half) == pytest.approx(
            (worst, rss), abs=5e-4), stop
        assert b.interval.worst_case_half > a.interval.worst_case_half, stop
    r1, r2 = range_between_stops(s1, w1), range_between_stops(s2, w2)
    assert (r2.interval.worst_case_half, r2.interval.rss_half) == pytest.approx(
        V2_REAL_RANGE, abs=5e-4)
    assert r2.nominal.as_dict() == r1.nominal.as_dict()
    moved = {(V1_TO_V2.get(e, e), k) for (e, k) in _range_terms(r1, V1_TO_V2)
             if e in V2_DIFFERS_FROM_V1}
    ruled = {k: v for k, v in _range_terms(r2, {}).items() if k[0] in V2_RULED_ZERO_ROWS}
    assert {k[0] for k in ruled} == V2_RULED_ZERO_ROWS
    assert all(half == 0.0 for _, half in ruled.values())
    hub = {(edge, "stop_position") for _, edge in V2_HUB_CHAIN_LEAVES}
    assert hub <= set(_range_terms(r2, {}))
    keep = lambda terms: {k: v for k, v in terms.items()
                          if k not in moved and k not in ruled and k not in hub}
    assert keep(_range_terms(r2, {})) == keep(_range_terms(r1, {**V1_TO_V2, **V1_TO_V2_STACK_EDGES}))
    for check in s1.checks:
        c2 = check_at_stop(s2, w2, check["check_id"])
        assert c2.margin == pytest.approx(V2_REAL[c2.check_id.rsplit("_", 1)[-1]][2],
                                          abs=5e-4), check["check_id"]
        assert c2.complete is False


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_v2_reads_the_v1_run_and_every_contributor_is_v2s_edge():
    _, (s2, _) = _both_real()
    owners = [c for c in s2.contributors if c.route_of is None]
    assert sorted(c.edge for c in owners) == sorted([*V1_TO_V2.values(), *V2_OWN_ROWS])
    assert {c.feature_source for c in s2.contributors} == {"artifact"}
    words = {c.edge: c.value_from(s2.topology) for c in owners}
    # v2's own rows have no band yet: their value comes from nowhere.
    assert {words.pop(edge) for edge in V2_OWN_ROWS} == {"none"}
    assert set(words.values()) == {"this_model"}, words
    assert {r.topology for r in s2.study_refs} == {"vpa_end_stop_v2"}
    assert {r.study_id for r in s2.study_refs if r.topology == "vpa_end_stop_v2"} == set(
        V1_TO_V2_STUDY.values()) | V2_HUB_CHAIN_STUDIES


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_every_added_v2_row_shows_its_contributors_sensitivity_and_enters_no_term():
    """(b) Each row of deliverable 4 reads its contributor's columns: the same
    Jacobian entries and coefficient at every point, shown, and no term."""
    _, (s2, w2) = _both_real()
    added = [c for c in s2.contributors if c.route_of is not None]
    ruled = [c for c in added if c.edge in V2_RULED_ZERO_ROWS]
    gaps = [c for c in added if c.edge not in V2_RULED_ZERO_ROWS]
    assert {c.edge for c in ruled} == V2_RULED_ZERO_ROWS
    assert gaps and all(c.is_gap and c.value_from(s2.topology) == "none" for c in gaps)
    # 2026-12-02: a zero by ruling is a value -- this model's edge, zero wide
    assert all(not c.is_gap and c.value_from(s2.topology) == "this_model"
               and (c.dimension.min, c.dimension.max) == (0.0, 0.0) for c in ruled)
    for point in range(w2.n_points):
        rows = {r.contributor.edge: r for r in fold_at(s2, w2, point).rows}
        for c in added:
            row, owner = rows[c.edge], rows[c.route_of]
            if c.edge in V2_RULED_ZERO_ROWS:
                assert row.kind in ("term", "zero_sensitivity") and row.magnitude == 0.0
            else:
                assert row.term is None and row.kind == "gap"
            assert row.entries == owner.entries
            assert (row.sign, row.coefficient) == (owner.sign, owner.coefficient)
            assert row.display["sensitivity"] == row.sign * row.coefficient
    assert fold_at(s2, w2, 0).refused_count == len(gaps) + len(V2_OWN_ROWS)


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_the_projection_says_where_each_v2_value_comes_from():
    row = builder.project_study(V2_STUDY, REAL_DATA, V2_STUDY.parent)
    assert row["status"] == "ok" and row["ids_from"] == "vpa_pitch_linkage"
    stop = row["stops"][0]
    words = {r["edge"]: r["value_from"] for r in stop["rows"]}
    assert {words[e] for e in V1_TO_V2.values()} == {"this_model"}
    assert set(words.values()) == {"this_model", "none"}
    leaves = {g["study"]: {c["value_from"] for c in g["children"]}
              for g in stop["groups"] if g["children"]}
    assert {study: leaves[study] for study in V1_TO_V2_STUDY.values()} == {
        study: {"this_model"} for study in V1_TO_V2_STUDY.values()}
    tan = next(r for r in stop["rows"] if r["edge"] == "tan_link_length")
    assert tan["display"]["nominal_source"]["kind"] == "cited"
    assert tan["display"]["nominal"] == pytest.approx(61.40)
    v1 = builder.project_study(REAL_STUDY, REAL_DATA, REAL_STUDY.parent)
    assert {r["value_from"] for r in v1["stops"][0]["rows"]} == {"this_model"}
    assert v1["ids_from"] is None


def unlinked(dimension):
    import dataclasses
    return dataclasses.replace(dimension, source_ref=dataclasses.replace(
        dimension.source_ref, element_id=None, run_id=None))


def test_real_the_ten_copied_edges_carry_v1s_dimension_exactly():
    from tolerance_stack.topology import load_topology
    t1 = load_topology(REPO_ROOT / "docs" / "topologies" / "topology_vpa_pitch_linkage.json")
    t2 = load_topology(REPO_ROOT / "docs" / "topologies" / "topology_vpa_end_stop_v2.json")
    for edge in TEN_COPIED:
        e1, e2 = t1.edge(edge), t2.edge(edge)
        assert (e2.part, e2.from_node, e2.to_node) == (e1.part, e1.from_node, e1.to_node), edge
        # A link to the parsed callout is each model's own (the callout-link log
        # keys it by topology), so the copy is the dimension without it.
        assert e2.dimension is not None and unlinked(e2.dimension) == unlinked(e1.dimension), edge
    # re-cited on v2 alone: the same edge and the same band, another callout
    for edge in TEN_COPIED_THEN_RECITED:
        e1, e2 = t1.edge(edge), t2.edge(edge)
        assert (e2.part, e2.from_node, e2.to_node) == (e1.part, e1.from_node, e1.to_node), edge
        d1, d2 = e1.dimension, e2.dimension
        assert (d2.nominal, d2.min, d2.max) == (d1.nominal, d1.min, d1.max), edge
        assert d2.source_ref.document == d1.source_ref.document, edge
        assert d2.source_ref.callout != d1.source_ref.callout, edge


def test_each_links_length_and_its_race_bores_state_one_callout():
    """The fresh read's F5 (2026-12-11): a link's length runs sphere centre to
    sphere centre and its race bores run bore to bore, inside one body, and the
    two must say the same thing -- one callout of the machined link's sheet, the
    same half-width. The pitch link's carries it about zero (the study reads it
    as a variation about the sweep's nominal), the tangential link's about the
    basic, as v1 has it."""
    from tolerance_stack.topology import load_topology
    t2 = load_topology(REPO_ROOT / "docs" / "topologies" / "topology_vpa_end_stop_v2.json")
    for link, nominal in (("pitch_link", 0.0), ("tan_link", 61.4)):
        length = t2.edge(f"{link}_length").dimension
        bores = t2.edge(f"{link}_race_bores").dimension
        assert length.nominal == nominal, link
        assert length.plus_minus == bores.plus_minus, link
        assert (length.min, length.max) == pytest.approx(
            (nominal - bores.plus_minus, nominal + bores.plus_minus)), link
        a, b = length.source_ref, bores.source_ref
        assert (a.kind, a.document, a.revision, a.sheet, a.confidence) == (
            b.kind, b.document, b.revision, b.sheet, b.confidence), link
        assert a.export.sha256 == b.export.sha256, link
        assert f"{link}_race_bores" in t2.edge(f"{link}_length").note, link


#: The v2 edges read off their sheets on 2026-11-23 (handoff
#: v2_reads_the_pitch_plate_the_pitch_arm_and_the_tangential_link_sheets), by
#: value: (nominal, plus_minus, document, sheet, zone, confidence, callout).
READ_OFF_THE_SHEETS = {
    "pitch_plate_pilot_to_piston_flange": (
        0.0, 0.05, "215735-A", 1, "D8", "inferred", "Ø 41.040 ±0.025 with ⊥ Ø0.1 A, datum B"),
    "pitch_plate_pilot_to_piston_fasteners": (
        0.0, 0.15, "215735-A", 1, "H8", "traced",
        "5X Ø 5.20 ±0.10 with ⌖ Ø0.3Ⓜ A B C over Ø0.1Ⓜ A B"),
    "pitch_plate_link_bushing_bores_position": (
        0.0, 0.015, "215735-A", 2, "B9", "traced",
        "5X Ø 8.520 ±0.008 with ⌖ Ø0.03Ⓜ GⓂ, 5X INDIVIDUALLY"),
    "pitch_plate_link_flanged_bushing_radius": (
        0.0, 0.1, "215735-A", 2, "B9", "traced",
        "5X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B C over Ø0.1 A"),
    "pitch_plate_link_flanged_bushing_height": (
        0.0, 0.1, "215735-A", 2, "B9", "traced",
        "5X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B C over Ø0.1 A"),
    "pitch_plate_link_flanged_bushing_bore_to_seat": (
        0.0, 0.025, "215735-A", 2, "D10", "inferred",
        "5X 4.06 ±0.10 with ⌖ 0.2 A B C over ⊥ 0.05 G, 5X INDIVIDUALLY"),
    "pitch_plate_tan_link_bushing_bores_position": (
        0.0, 0.015, "215735-A", 2, "D3", "traced",
        "3X Ø 8.520 ±0.008 with ⌖ Ø0.03Ⓜ FⓂ, 3X INDIVIDUALLY"),
    "pitch_plate_tan_link_flanged_bushing_radius": (
        0.0, 0.1, "215735-A", 2, "C4", "traced",
        "3X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B, datum C"),
    "pitch_plate_tan_link_flanged_bushing_bore_to_seat": (
        0.0, 0.025, "215735-A", 2, "B4", "inferred",
        "3X 4.06 ±0.08 with ⌖ 0.2 A B C over ⊥ 0.05 F, 3X INDIVIDUALLY"),
    "tan_link_race_bores": (
        61.4, 0.05, "213863-004-A", 1, "E7", "traced",
        "61.40 (basic, boxed) with ⌖ Ø0.1 B on Ø 14.288 ±0.006"),
}

#: The four pitch arm edges read off 215071-C on 2026-12-01 (handoff
#: the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs):
#: datum A is the face on the blade root's shoulder (Jeff, 2026-11-30).
READ_OFF_THE_SHEETS.update({
    "pitch_arm_bore_to_link_bore": (
        0.0, 0.065, "215071-C", 2, "E10", "traced",
        "Ø 4.826 ±0.010 (CF) with ⌖ Ø0.13Ⓛ A B C, 50.00 basic from datum B"),
    "pitch_arm_bore_to_datum_a": (
        0.0, 0.025, "215071-C", 2, "F8", "inferred",
        "Ø 64.030 +0.030/0.000 with ⊥ Ø0.05 A, datum B"),
    "pitch_arm_bore_to_clocking_holes": (
        0.0, 0.015, "215071-C", 2, "G2", "traced",
        "2X Ø 6.35 ±0.01 with ⌖ Ø0.03Ⓛ A B, datum C"),
})

#: The hub's chain read off 212966-006 on 2026-12-03 (handoff
#: the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount): each blade 1
#: bearing bore's Ø0.10 zone from A (along the hub's axis) and from B (across
#: it), and the mount's fastener holes from B.
_IN = "Ø 92.030 0.000/-0.022 (CC) with ⌖ Ø0.10Ⓛ A B C, datum D, 5X INDIVIDUALLY"
_OUT = "Ø 106.310 0.000/-0.025 (CC) with ⌖ Ø0.10Ⓛ A B C, datum E, 5X INDIVIDUALLY"
READ_OFF_THE_SHEETS.update({
    "hub_main_bearing_seat_face_to_blade1_inboard_bearing_bore": (
        0.0, 0.05, "212966-006", 4, "C5", "traced", _IN),
    "hub_main_bearing_bore_to_blade1_inboard_bearing_bore": (
        0.0, 0.05, "212966-006", 4, "C5", "traced", _IN),
    "hub_main_bearing_seat_face_to_blade1_outboard_bearing_bore": (
        0.0, 0.05, "212966-006", 4, "B12", "traced", _OUT),
    "hub_main_bearing_bore_to_blade1_outboard_bearing_bore": (
        0.0, 0.05, "212966-006", 4, "B12", "traced", _OUT),
    "hub_main_bearing_bore_to_tan_link_mount_fasteners": (
        0.0, 0.05, "212966-006", 6, "B9", "traced", "Ø 5.50 ±0.10 with ⌖ Ø0.10Ⓜ A B C"),
})

#: v2 edges read off the sheets already in hand on 2026-12-01 (handoff
#: v2_cites_the_sheets_already_read): 214700-002, 213668-002, 215198-A,
#: 213861-002, 214820-002, 216332, 212966-006 (another dash of the hub) and
#: 214723-002. The flange thickness is banded by its sheet's general note.
READ_OFF_THE_SHEETS.update({
    "piston_body_id_datum_to_od": (
        0.0, 0.1, "214700-002", 2, "D8", "traced",
        "Ø 41.072 ±0.025 with ⌖ Ø0.2 A B, M to N"),
    "piston_body_id_datum_to_flange": (
        0.0, 0.1, "214700-002", 2, "D8", "inferred",
        "Ø 41.072 ±0.025 with ⌖ Ø0.2 A B, M to N"),
    "piston_body_head_boss_to_fasteners": (
        0.0, 0.05, "214700-002", 2, "E1", "traced",
        "3X Ø 5.300 ±0.100 with ⌖ Ø0.1Ⓜ CⓂ, datum D"),
    "gas_spring_mount_boss_to_seat": (
        0.0, 0.1, "213668-002", 2, "G7", "inferred",
        "Ø 220.37 0.00/-0.08 (CF) with ⌖ Ø0.2 A B"),
    "gas_spring_mount_seat_to_bushing_bore": (
        0.0, 0.025, "213668-002", 2, "F12", "inferred",
        "Ø 50.77 +0.03/0.00 (CF) with ⊥ Ø0.05 A, datum B"),
    "tan_link_mount_height": (
        0.0, 0.1, "215198-A", 2, "B11", "traced",
        "Ø 12.290 ±0.010 with ⌖ Ø0.2 A B, datum C, INDIVIDUALLY"),
    "tan_link_mount_pilot_to_bore": (
        0.0, 0.1, "215198-A", 2, "B11", "traced",
        "Ø 12.290 ±0.010 with ⌖ Ø0.2 A B, datum C, INDIVIDUALLY"),
    "tan_link_mount_gas_spring_pilot_to_pilot": (
        0.0, 0.1, "215198-A", 1, "G5", "traced",
        "2X Ø 220.42 +0.08/0.00 with ⌖ Ø0.2 A B"),
    "pitch_link_race_bores": (
        106.0, 0.075, "213861-002", 1, "E7", "traced",
        "106.0 (basic, boxed) with ⌖ Ø0.15 B on Ø 14.288 ±0.006"),
    "pitch_link_straight_bushing_wall": (
        0.0, 0.01, "214820-002", 1, "D7", "traced",
        "Ø 4.826 +0.038/0.000 with ⌖ Ø0.02 A"),
    "tan_link_straight_bushing_wall": (
        0.0, 0.01, "214820-002", 1, "D7", "traced",
        "Ø 4.826 +0.038/0.000 with ⌖ Ø0.02 A"),
    "blade_root_boss_to_outboard_bearing_seat": (
        0.0, 0.04, "216332", 4, None, "traced", "⌖ Ø0.08 A B with ⌭ 0.03 (CC)"),
    "blade_root_shoulder_to_pitch_arm_boss": (
        0.0, 0.005, "211395-007", 1, "H8", "traced",
        "Ø 64.000 -0.025/-0.051 with ⊥ Ø0.01 A, datum B"),
    "blade_root_boss_to_clocking": (
        0.0, 0.025, "216332", 4, "D2", "traced",
        "Ø 6.350 +0.015/0.000 (CF, CC) with ⌖ Ø0.05 A B, datum C"),
    "hub_spindle_to_tan_link_mount_face": (
        0.0, 0.025, "212966-006", 3, "H9", "inferred",
        "Ø 215.900 0.000/-0.050 with ⊥ Ø0.05 F"),
    "tan_link_mount_sealed_bushing_wall": (
        0.0, 0.015, "214723-002", 1, "B8", "traced",
        "Ø 4.830 ±0.015 (CF) with ⌖ Ø0.03 A B"),
    "tan_link_mount_sealed_bushing_flange_thickness": (
        # zone H11 since 2026-12-02 (every_fit_...): its crop is the flange, not the sheet
        1.58, 0.25, "214723-002", 1, "H11", "traced",
        "4. ⌓0.5 UNLESS OTHERWISE SPECIFIED."),
})

#: The fresh read's sure findings, entered 2026-12-11 (handoff
#: the_fresh_reads_sure_findings_are_entered_in_the_model): the pitch link's
#: length reads its race bores' callout about zero (F5), the piston body's holes
#: and head boss are placed from its datum B (F7), the gas-spring mount's boss
#: from its datum B (F9), and the lower head's lower face cites its own
#: parallelism (F14).
READ_OFF_THE_SHEETS.update({
    "pitch_link_length": (
        0.0, 0.075, "213861-002", 1, "E7", "traced",
        "106.0 (basic, boxed) with ⌖ Ø0.15 B on Ø 14.288 ±0.006"),
    "piston_body_id_datum_to_fasteners": (
        0.0, 0.1, "214700-002", 2, "D2", "traced",
        "5X Ø 4.900 +0.100/0.000 with ⌖ Ø0.2Ⓜ A B over Ø0.1Ⓜ A"),
    "piston_body_id_datum_to_head_boss": (
        0.0, 0.0125, "214700-002", 2, "F5", "traced",
        "Ø 40.000 0.000/-0.016 with ⌖ Ø0.025Ⓜ A B, datum C"),
    "gas_spring_mount_bushing_bore_to_boss": (
        0.0, 0.1, "213668-002", 2, "G7", "traced",
        "Ø 220.37 0.00/-0.08 (CF) with ⌖ Ø0.2 A B"),
    "piston_head_lower_face_flatness": (
        0.0, 0.025, "214699-002", 1, "B6", "inferred", "∥0.05 A"),
})

#: The edges the same handoff read and left open, each with the document its
#: note names: what the sheet gives instead, and why that is not the edge.
LEFT_OPEN_ON_THE_SHEETS_IN_HAND = {
    "gas_spring_mount_boss_to_fasteners": "213668-002",
    "gas_spring_mount_cover_boss_to_flange": "213668-002",
    "gas_spring_mount_cover_boss_to_fasteners": "213668-002",
    "piston_head_upper_pilot_to_step_face": "214698-002",
    "piston_head_upper_fasteners_to_step_face": "214698-002",
    "piston_cover_pilot_to_end_stop": "214958-002",
    "piston_cover_fasteners_to_end_stop": "214958-002",
    "piston_head_lower_pilot_to_feather_stop": "214699-002",
    "tan_link_mount_fasteners_to_bore": "215198-A",
    "tan_link_mount_gas_spring_fasteners_to_fasteners": "215198-A",
    "tan_link_mount_bore_to_sealed_bushing_seat": "215198-A",
    "pitch_link_straight_bushing_bore_to_end": "214820-002",
    "tan_link_straight_bushing_bore_to_end": "214820-002",
    "hub_boss_to_tan_link_mount_fasteners": "212966-006",
    "tan_link_mount_sealed_bushing_bore_to_flange": "214723-002",
}

#: The slot between the tabs, a unilateral band: (nominal, min, max).
TAB_SLOT = ("pitch_arm_tab_slot_width", 7.14, 7.14, 7.19, "B9",
            "7.14 +0.05/0.00 with ⌖ 0.2 A, P to Q")

#: The two arm edges 215071-C answers with no band: the countersink, and the
#: slot's position from A, which is its median plane, not a tab face.
LEFT_OPEN_ON_215071_C = ("pitch_arm_link_bore_to_countersink", "pitch_arm_datum_a_to_tab_slot")


def test_the_v2_edges_read_off_their_sheets_carry_the_printed_callout_by_value():
    from tolerance_stack.topology import load_topology
    t2 = load_topology(REPO_ROOT / "docs" / "topologies" / "topology_vpa_end_stop_v2.json")
    for edge, (nominal, half, document, sheet, zone, confidence, callout) in (
            READ_OFF_THE_SHEETS.items()):
        d = t2.edge(edge).dimension
        assert d is not None, edge
        assert (d.nominal, d.min, d.max, d.plus_minus) == pytest.approx(
            (nominal, nominal - half, nominal + half, half)), edge
        ref = d.source_ref
        assert (ref.kind, ref.document, ref.sheet, ref.zone, ref.confidence, ref.callout) == (
            "drawing", document, sheet, zone, confidence, callout), edge
    for edge in LEFT_OPEN_ON_215071_C:
        assert t2.edge(edge).dimension is None, edge
        assert "215071-C" in t2.edge(edge).note, edge
    for edge, document in LEFT_OPEN_ON_THE_SHEETS_IN_HAND.items():
        assert t2.edge(edge).dimension is None, edge
        assert t2.edge(edge).note.startswith(f"Open. {document} "), edge
    edge, nominal, low, high, zone, callout = TAB_SLOT
    d = t2.edge(edge).dimension
    assert (d.nominal, d.min, d.max) == pytest.approx((nominal, low, high))
    assert (d.source_ref.document, d.source_ref.zone, d.source_ref.confidence,
            d.source_ref.callout) == ("215071-C", zone, "traced", callout)


def test_real_each_v2_stop_stack_folds_to_its_v1_twin():
    """Both folded by the one fold, compared by computing both."""
    from tolerance_stack.topology import load_study, load_topology, summarize
    d = REPO_ROOT / "docs" / "topologies"
    t1 = load_topology(d / "topology_vpa_pitch_linkage.json")
    t2 = load_topology(d / "topology_vpa_end_stop_v2.json")
    for v1_id, v2_id in V1_TO_V2_STUDY.items():
        a = summarize(t1, load_study(d / f"study_{v1_id}.json"))
        b = summarize(t2, load_study(d / f"study_{v2_id}.json"))
        assert b.interval.as_dict() == a.interval.as_dict(), v2_id
        assert [(c.edge.id, c.sign) for c in b.chain] == [
            (V1_TO_V2_STACK_EDGES.get(c.edge.id, c.edge.id), c.sign) for c in a.chain]


#: P2's sensitivity of blade pitch to the slide axis's tilt, at each stop: the
#: norm over plate_slide.axis_a[0] and [1], deg per rad (measured 2026-12-01).
SLIDE_TILT_SENSITIVITY = {"minus7": 144.710, "plus72": 106.942}


@pytest.mark.skipif(not REAL_RUN.exists(), reason=f"[real] P2 not at {REAL_RUN}")
def test_real_v2s_slide_tilt_row_shows_p2s_sensitivity_and_enters_no_term():
    """Handoff the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets.
    The workbook's largest angular term is a row of the study: a disk on the
    slide's two cross components, its sensitivity read from P2 at each stop.
    Its band is a tilt -- the clearance over the rings' spacing -- and neither
    is cited (the catalogue prints no ring bore; no drawing places the rings),
    so it is a gap: shown, and never folded. The study's totals are
    V2_REAL's, unmoved."""
    _, (s2, w2) = _both_real()
    row_of = lambda result: next(r for r in result.point.rows
                                 if r.contributor.edge in V2_OWN_ROWS)
    for stop, sensitivity in SLIDE_TILT_SENSITIVITY.items():
        result = fold_at_stop(s2, w2, stop)
        row = row_of(result)
        assert row.contributor.zone == "disk"
        assert row.contributor.parameters == ("plate_slide.axis_a[0]", "plate_slide.axis_a[1]")
        assert row.kind == "gap" and row.term is None
        assert row.coefficient == pytest.approx(sensitivity, abs=5e-4), stop
        worst, rss, _ = V2_REAL[stop]
        assert (result.interval.worst_case_half, result.interval.rss_half) == pytest.approx(
            (worst, rss), abs=5e-4), stop
    topology = load_topology(V2_STUDY.parent / "topology_vpa_end_stop_v2.json")
    edge = topology.edge("pitch_plate_slide_bushings_to_piston_body")
    assert edge.dimension is None


# --------------------------------------------------------------------------- #
# The study composed from the feature layer (S8)                              #
# --------------------------------------------------------------------------- #

def _layer_result(worst, qualifier="first_order", shift=None, tilt=0.0, contact=False,
                  status="derived"):
    at = {"index": 1, "measure": 9.6, "worst_case": worst, "rss_half_range": worst,
          "translation_part": worst if shift is None else shift, "tilt_part": tilt,
          "travel": 0.0, "levers": []}
    if contact:
        at["contact"] = {"interface": "stop_face", "radius": 10.0}
    return {"status": status, "qualifier": qualifier, "statement": "1.00 ±0.10",
            "stops": {"low": at}}


def _layer(study_id="fixture"):
    """A feature layer over the fixture's low stop, by hand: a tilt-led term,
    a held fit, a gap with a first-cut figure, a face that locates no joint
    and reaches no contact (a gap here), and one that reaches the contact."""
    def edge(name, results, status="derived", reason=None, first=None, qualifier=None):
        out = {"topology_id": "fixture_topology", "edge": name, "status": status,
               "results": results,
               "first_cut": {"low": {"contribution": first}} if first is not None else {}}
        if reason:
            out.update(reason=reason, detail=f"{name} has no frame")
        else:
            out["qualifier"] = qualifier or results[0]["qualifier"]
        return out
    return {"study": study_id, "stops": {"low": {"index": 1, "measure": 9.6}},
            "edges": [
                edge("tilted_face", [_layer_result(0.3, shift=0.1, tilt=0.2)], first=0.25),
                edge("held_fit", [_layer_result(0.0, qualifier="held")], first=0.0),
                edge("unframed_bore", [], status="gap", reason="no_frame", first=0.05),
                edge("loose_face", [_layer_result(0.0, qualifier="locates_no_joint")]),
                edge("stop_face", [_layer_result(0.4, qualifier="locates_no_joint",
                                                 contact=True)], first=0.4),
            ]}


def test_a_composed_stop_folds_each_derived_zone_once_and_counts_what_it_misses():
    """Worst case 0.3 + 0.4 = 0.7, RSS sqrt(0.09 + 0.16) = 0.5; the held fit is
    a zero, the face that locates no joint and reaches no contact a gap (the
    contact's to supply): two gaps, one of them with a first-cut figure, 0.05."""
    study, _ = load_fixture()
    composed = compose_at_stop(study, _layer(), "low")
    kinds = {r.edge: (r.kind, r.reason) for r in composed.rows}
    assert kinds == {"tilted_face": ("term", "first_order"), "held_fit": ("zero", "held"),
                     "unframed_bore": ("gap", "no_frame"),
                     "loose_face": ("gap", "locates_no_joint"),
                     "stop_face": ("term", "locates_no_joint")}
    assert set(COMPOSED_ROW_KINDS) == {k for k, _ in kinds.values()}
    assert composed.interval.worst_case_half == pytest.approx(0.7)
    assert composed.interval.rss_half == pytest.approx(0.5)
    assert (composed.index, composed.nominal) == (1, 9.6)
    assert [r.edge for r in composed.gap_rows] == ["unframed_bore", "loose_face"]
    assert composed.gap_first_cut.worst_case_half == pytest.approx(0.05)
    assert not composed.complete
    (tilted,) = [r for r in composed.rows if r.edge == "tilted_face"]
    assert (tilted.parts[0]["shift"], tilted.parts[0]["tilt"]) == (0.1, 0.2)
    assert tilted.first_cut == 0.25
    # a first cut of exactly 0 is a figure, not an absence (review round 1)
    (held,) = [r for r in composed.rows if r.edge == "held_fit"]
    assert held.first_cut == 0.0


def test_a_composed_check_folds_the_same_limit_against_the_composed_band():
    """The fixture's low_margin: 0.5 - [-0.7, 0.7] = [-0.2, 1.2], a budget
    that names both missing rows; with the RSS band, 0.5 - 0.5 = 0."""
    study, _ = load_fixture()
    composed = compose_at_stop(study, _layer(), "low")
    check = composed_check(study, composed, "low_margin")
    assert (check.interval.min, check.interval.max) == (pytest.approx(-0.2),
                                                        pytest.approx(1.2))
    assert check.verdict_scope == "budget"
    assert check.excluded_terms == ("unframed_bore (no_frame)",
                                    "loose_face (locates_no_joint)")
    assert composed_check(study, composed, "low_margin", rss=True).interval.min == \
        pytest.approx(0.0)


def test_a_layer_of_another_study_or_without_the_stop_is_refused():
    study, _ = load_fixture()
    with pytest.raises(KinematicStudyError, match="other"):
        compose_at_stop(study, _layer("other"), "low")
    with pytest.raises(KinematicStudyError, match="no stop 'high'"):
        compose_at_stop(study, _layer(), "high")


def test_the_builder_carries_the_composed_study_beside_the_first_cut(tmp_path):
    """With a layer for the study, ``composed`` holds the stop's fold, its rows
    and the check; with none, or another study's, it says why it is absent."""
    study, _ = load_fixture()
    absent = builder.project_composed(study, None)
    assert absent["status"] == builder.COMPOSED_STATUSES[1] and absent["reason"]
    assert builder.project_composed(study, _layer("other"))["status"] == \
        builder.COMPOSED_STATUSES[1]
    built = builder.project_composed(study, _layer())
    assert built["status"] == builder.COMPOSED_STATUSES[0]
    (low,) = built["stops"]
    assert (low["worst_case_half"], low["term_count"], low["zero_count"],
            low["gap_count"], low["gap_first_cut_count"]) == (0.7, 2, 1, 2, 1)
    assert low["gap_first_cut"]["worst_case_half"] == pytest.approx(0.05)
    (check,) = built["checks"]
    assert (check["check_id"], check["margin"], check["rss_margin"]) == \
        ("low_margin", -0.2, 0.0)
    assert set(built["edges"]) == {e["edge"] for e in _layer()["edges"]}
