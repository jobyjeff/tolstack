"""``scripts/propose_bindings.py`` -- an agent's one write path, and what it refuses.

A synthetic store on disk: a bolt mesh (one round shank face, then a box's six
flat faces) and a plate mesh, a topology naming a diameter on the bolt and a
thickness on the plate, and an inbox. Every refusal class is reached once;
the all-or-nothing report is held; and the fitter is run over the result, so
"a proposal never produces a fitted nominal; an accept does" is checked as a
value and not as a list membership.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import fit_bound_features as fbf  # noqa: E402
import propose_bindings as pb  # noqa: E402

from tolerance_stack import feature_identity as fi  # noqa: E402

from tests.test_contact_suggestions import gap_edge, instance, write_mesh  # noqa: E402
from tests.test_interface_contact import box_faces, cylinder_face, make_mesh, translate  # noqa: E402

ACTOR = "agent:an_agent_proposes_a_face_binding_and_a_human_ratifies_it"
BOLT = "a" * 64
PLATE = "b" * 64
SHANK_FACE = 0          # the bolt's one round face
BOLT_FLAT_FACE = 1      # a flat face of the bolt's box
PLATE_TOP_FACE = 1      # +Z face of the plate's box (box_faces' order: -Z, +Z, ...)
SHANK_TAIL_FACE = 7     # the shank's other segment, past the box: one surface with face 0
COLLAR_FACE = 8         # a wider round face on the same axis: not one surface with the shank


def _with_centroids(mesh):
    """``make_mesh`` writes areas; a binding's fingerprint needs a centroid too."""
    for face in mesh.manifest["faces"]:
        ids = [i for i, f in enumerate(mesh.face_ids) if f == face["face_id"]]
        verts = [mesh.indices[3 * t + k] for t in ids for k in range(3)]
        pts = [mesh.positions[3 * v:3 * v + 3] for v in verts]
        face["centroid_native"] = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    return mesh


@pytest.fixture
def store(tmp_path):
    data = tmp_path / "data"
    meshes = data / "meshes"
    bolt = _with_centroids(make_mesh([cylinder_face(3.0, 0, 20, convex=True)] + box_faces(-4, 4, -4, 4, 20, 24)
                                     + [cylinder_face(3.0, 24, 30, convex=True),
                                        cylinder_face(5.0, 30, 34, convex=True)]))
    plate = _with_centroids(make_mesh(box_faces(-20, 20, -20, 20, 0, 5)))
    write_mesh(meshes, BOLT, "bolt_part", bolt, [instance("bolt.1", translate(0, 0, 0))])
    write_mesh(meshes, PLATE, "plate_part", plate, [instance("plate.1", translate(0, 0, 0))])
    topologies = tmp_path / "topologies"
    topologies.mkdir()
    nodes = [{"id": n, "name": name, "kind": "datum_feature", "parts": [p]}
             for n, name, p in (("shank_n", "bolt shank", "bolt_part"),
                                ("plate_bore_n", "plate clearance hole", "plate_part"),
                                ("plate_top_n", "plate top face", "plate_part"),
                                ("plate_bottom_n", "plate bottom face", "plate_part"))]
    # A seat two parts share: one node, a feature on each.
    nodes.append({"id": "head_seat_n", "name": "head seat face", "kind": "mating_surface",
                  "parts": ["bolt_part", "plate_part"]})
    topology = {
        "schema": "joby.tolerance_stack/topology/v0", "id": "fixture", "title": "Fixture",
        "units": "mm", "nodes": nodes,
        "parts": [{"id": p, "name": p} for p in ("bolt_part", "plate_part")],
        "edges": [gap_edge("shank_in_hole", "shank_n", "plate_bore_n", "clearance"),
                  dict(gap_edge("plate_thickness", "plate_top_n", "plate_bottom_n", None),
                       kind="structural", part="plate_part"),
                  dict(gap_edge("plate_bottom_to_seat", "plate_bottom_n", "head_seat_n", None),
                       kind="structural", part="plate_part")],
    }
    (topologies / "topology_fixture.json").write_text(json.dumps(topology), encoding="utf-8")
    (data / "inbox" / "feature-identity").mkdir(parents=True)
    return data, topologies


def ctx(store):
    data, topologies = store
    return pb.Context(data, topologies)


def row(**overrides):
    base = dict(topology="fixture", edge="shank_in_hole", direction="from", sha256=BOLT,
                face_id=SHANK_FACE, confidence="high", basis="round face, the bolt's only one")
    base.update(overrides)
    return pb.Proposal(**base)


def events_in(store):
    data, _ = store
    return sorted(p.name for p in (data / "inbox" / "feature-identity").glob("*.json"))


def refusal_of(store, proposal, actor=ACTOR):
    with pytest.raises(pb.Refused) as caught:
        pb.propose_all([proposal], ctx(store), actor)
    return caught.value.refusal


# ---------------------------------------------------------------------------
# the write
# ---------------------------------------------------------------------------


def test_a_proposal_is_written_as_a_proposed_event_with_the_faces_fingerprint(store):
    ((filename, event),) = pb.propose_all([row()], ctx(store), ACTOR)
    assert filename == "0001_shank_n_proposed.json"
    assert events_in(store) == [filename]
    data, _ = store
    on_disk = json.loads((data / "inbox" / "feature-identity" / filename).read_text(encoding="utf-8"))
    loaded = fi.FeatureIdentityEvent.from_dict(on_disk)
    assert loaded.verdict == "proposed"
    assert loaded.recorded_by == ACTOR
    # A FEATURE's proposal (2026-11-12): the bolt's shank, whichever end of
    # whichever dimension the row came by.
    assert loaded.feature_key == fi.FeatureKey("fixture", "bolt_part", "shank_n")
    assert loaded.stack_key is None and loaded.direction is None
    assert (loaded.confidence, loaded.surface_class) == ("high", "cylindrical")
    manifest = json.loads((data / "meshes" / BOLT / "manifest.json").read_text(encoding="utf-8"))
    face = manifest["faces"][SHANK_FACE]
    (key,) = loaded.faces
    assert key.area_native2 == pytest.approx(face["area_native2"])
    assert list(key.centroid_native) == pytest.approx(face["centroid_native"])


def test_a_row_with_a_view_writes_the_view_as_its_own_event_naming_the_proposal(store):
    # 2026-12-09 (a_suggestion_opens_on_its_own_view): the view is never inside
    # the proposal, and the served copy of the views is rewritten with it.
    data, _ = store
    view = {"frame": {"sha256": BOLT, "occurrence": None},
            "camera": {"position": [0, -40, 10], "target": [0, 0, 0], "up": [0, 0, 1]},
            "draw": {"solids": {"0": "solid"}, "others": "hide"}}
    ((filename, event),) = pb.propose_all([row(view=view)], ctx(store), ACTOR)
    on_disk = json.loads((data / "inbox" / "feature-identity" / filename).read_text(encoding="utf-8"))
    assert "view" not in on_disk
    (path,) = sorted((data / "inbox" / "feature-views").glob("*.json"))
    written = json.loads(path.read_text(encoding="utf-8"))
    assert path.name == "0001_shank_n_view.json"
    assert (written["proposal"], written["recorded_by"], written["action"]) == (event.event_id, ACTOR, "saved")
    assert written["feature_key"] == {"topology_id": "fixture", "part": "bolt_part", "node": "shank_n"}
    assert written["view"]["draw"]["others"] == "hide"
    served = json.loads((data / "projections" / "viewer" / "feature-views" / "log.json").read_text(encoding="utf-8"))
    assert [e["event_id"] for e in served["events"]] == [written["event_id"]]


def test_a_view_the_annotator_cannot_draw_is_refused_and_nothing_is_written(store):
    data, _ = store
    bad = {"frame": {"sha256": BOLT}, "camera": {"position": [0, 0], "target": [0, 0, 0]}}
    assert refusal_of(store, row(view=bad)) == "bad_view"
    elsewhere = {"frame": {"sha256": PLATE}, "camera": {"position": [0, 1, 0], "target": [0, 0, 0]}}
    assert refusal_of(store, row(view=elsewhere)) == "bad_view"
    assert events_in(store) == []
    assert not (data / "inbox" / "feature-views").exists()


def test_the_second_proposal_takes_the_next_number_and_seq(store):
    pb.propose_all([row()], ctx(store), ACTOR)
    ((filename, event),) = pb.propose_all(
        [row(edge="plate_thickness", sha256=PLATE, face_id=PLATE_TOP_FACE)], ctx(store), ACTOR)
    assert filename.startswith("0002_") and event.seq == 2


def test_the_cli_writes_one_and_a_dry_run_writes_none(store, capsys):
    data, topologies = store
    argv = ["--data-root", str(data), "--actor", ACTOR, "--topology", "fixture",
            "--edge", "shank_in_hole", "--direction", "from", "--sha", BOLT,
            "--face", str(SHANK_FACE), "--confidence", "medium", "--basis", "the one round face"]
    argv += ["--topologies-dir", str(topologies)]
    assert pb.main(argv + ["--dry-run"]) == 0
    assert events_in(store) == []
    assert pb.main(argv) == 0
    assert len(events_in(store)) == 1


# ---------------------------------------------------------------------------
# what it refuses
# ---------------------------------------------------------------------------


def test_a_proposal_made_on_a_model_that_reuses_ids_is_keyed_to_the_source_model(store):
    """A feature the reusing model shares with its source (``ids_from``) --
    the same node on the same part -- has one key, the source model's
    (``topology.feature_identity_topology_id``): proposed under the reusing
    model, it is written under the source's, so the human's answer and any
    later re-pick stay on one record. A node only the reusing model has keeps
    its own key, whichever edge it came by."""
    data, topologies = store
    raw = json.loads((topologies / "topology_fixture.json").read_text(encoding="utf-8"))
    plate = [e for e in raw["edges"] if e["id"] == "plate_thickness"][0]
    raw.update(id="fixture_v2", title="Fixture v2", ids_from="fixture",
               nodes=raw["nodes"] + [{"id": "plate_top_v2_n", "name": "plate top face", "kind": "datum_feature",
                                      "parts": ["plate_part"]}],
               edges=[e for e in raw["edges"] if e["id"] == "shank_in_hole"]
               + [dict(plate, id="plate_thickness_v2_only", **{"from": "plate_top_v2_n"})])
    (topologies / "topology_fixture_v2.json").write_text(json.dumps(raw), encoding="utf-8")
    ((_, shared),) = pb.propose_all([row(topology="fixture_v2")], ctx(store), ACTOR)
    assert shared.feature_key.topology_id == "fixture"
    ((_, own),) = pb.propose_all([row(topology="fixture_v2", edge="plate_thickness_v2_only",
                                      sha256=PLATE, face_id=PLATE_TOP_FACE)], ctx(store), ACTOR)
    assert own.feature_key == fi.FeatureKey("fixture_v2", "plate_part", "plate_top_v2_n")
    assert refusal_of(store, row(topology="fixture")) == "already_there", (
        "the same face on the same end, proposed under the source model, is the one proposal")


def test_a_diameter_on_a_flat_face_is_refused(store):
    assert refusal_of(store, row(face_id=BOLT_FLAT_FACE)) == "wrong_shape"
    assert events_in(store) == []


def test_a_face_on_the_wrong_part_is_refused_before_its_shape_is_judged(store):
    # The plate has no round face, so ask the plate end with the bolt's shank
    # mesh -- the PART check answers first, which is the order wanted: a face on
    # the wrong part is never judged by its shape.
    assert refusal_of(store, row(edge="plate_thickness", sha256=BOLT)) == "wrong_part"


def test_a_mesh_recording_the_parts_declared_occurrence_is_that_parts_mesh(store):
    # Blade 1's case (2026-12-03): the model draws the bolt at one occurrence,
    # and that occurrence is recorded on another mesh (an instrumented
    # variant), not on the one the part's id resolves to. A face on the
    # variant is the part's; a face on a mesh at any other occurrence is not.
    # The occurrence is declared by another model stating the same part, as v2
    # declares it for the parts it keys under v1.
    data, topologies = store
    other = json.loads((topologies / "topology_fixture.json").read_text(encoding="utf-8"))
    other.update(id="fixture_two", edges=[])
    other["parts"][0]["occurrence"] = "asm/bolt.9"
    (topologies / "topology_fixture_two.json").write_text(json.dumps(other), encoding="utf-8")
    bolt = _with_centroids(make_mesh([cylinder_face(3.0, 0, 20, convex=True)]))
    write_mesh(data / "meshes", "e" * 64, "bolt_variant", bolt,
               [instance("bolt.9", translate(0, 0, 0))])
    write_mesh(data / "meshes", "f" * 64, "bolt_sibling", bolt,
               [instance("bolt.8", translate(0, 0, 0))])
    assert refusal_of(store, row(sha256="f" * 64)) == "wrong_part"
    ((_, event),) = pb.propose_all([row(sha256="e" * 64)], ctx(store), ACTOR)
    assert [g.source_step_sha256 for g in event.faces] == ["e" * 64]


def test_a_face_on_the_other_part_of_a_shared_seat_is_refused(store):
    # The seat is on both parts; this edge's end is the plate's, so the bolt's
    # flat face, though on a part the node names, is not this feature's.
    seat = dict(edge="plate_bottom_to_seat", direction="to")
    assert refusal_of(store, row(sha256=BOLT, face_id=BOLT_FLAT_FACE, **seat)) == "wrong_part"
    ((_, event),) = pb.propose_all([row(sha256=PLATE, face_id=PLATE_TOP_FACE, **seat)], ctx(store), ACTOR)
    assert event.feature_key == fi.FeatureKey("fixture", "plate_part", "head_seat_n")


def test_an_unknown_sha_or_face_is_refused(store):
    assert refusal_of(store, row(sha256="c" * 64)) == "unknown_sha"
    assert refusal_of(store, row(face_id=999)) == "unknown_sha"


def test_no_such_key_is_refused(store):
    assert refusal_of(store, row(edge="no_such_edge")) == "no_such_key"
    assert refusal_of(store, row(topology="no_such_topology")) == "no_such_key"


def test_a_face_on_the_other_ends_part_is_refused(store):
    assert refusal_of(store, row(direction="to")) == "wrong_part"


def test_an_actor_that_is_not_an_agent_is_refused(store):
    assert refusal_of(store, row(), actor="annotate-app:jeff") == "bad_actor"
    assert refusal_of(store, row(), actor="agent:") == "bad_actor"


def test_the_same_face_cannot_be_proposed_twice_for_one_end(store):
    pb.propose_all([row()], ctx(store), ACTOR)
    assert refusal_of(store, row()) == "already_there"
    # ...nor twice inside one report, before either is written.
    with pytest.raises(pb.Refused):
        pb.propose_all([row(edge="plate_thickness", sha256=PLATE, face_id=PLATE_TOP_FACE)] * 2,
                       ctx(store), ACTOR)


def _human_answer(store, verdict, proposal_event, seq, filename):
    data, _ = store
    event = {
        "schema": fi.SCHEMA_EVENT_V1, "event_id": f"human-{seq}", "seq": seq,
        "created_at": "2026-10-28T12:00:00Z", "recorded_by": "annotate-app:jeff",
        "feature_key": proposal_event.feature_key.as_dict(), "verdict": verdict,
    }
    if verdict == "rejected":
        event["rejects"] = proposal_event.event_id
    else:
        event.update(geometry_keys=[f.as_dict() for f in proposal_event.faces],
                     ratifies=proposal_event.event_id)
    (data / "inbox" / "feature-identity" / filename).write_text(json.dumps(event), encoding="utf-8")


def test_a_rejected_face_is_never_proposed_again_for_that_key(store):
    ((_, proposal),) = pb.propose_all([row()], ctx(store), ACTOR)
    _human_answer(store, "rejected", proposal, 2, "0002_shank_in_hole_rejected.json")
    assert refusal_of(store, row()) == "rejected_before"
    # The other end of the same edge is a different feature, and stays open.
    assert refusal_of(store, row(direction="to", sha256=PLATE, face_id=PLATE_TOP_FACE)) == "wrong_shape"


def test_an_end_already_bound_is_not_proposed_for(store):
    ((_, proposal),) = pb.propose_all([row()], ctx(store), ACTOR)
    _human_answer(store, "bound", proposal, 2, "0002_shank_in_hole_bound.json")
    assert refusal_of(store, row()) == "already_there"


def test_another_set_on_a_feature_a_human_bound_is_a_suggested_correction_never_used(store):
    """2026-12-02: an agent may propose a different set where Jeff bound one
    -- it is shown and listed for him -- and his binding still stands."""
    data, topologies = store
    ((_, proposal),) = pb.propose_all([row(confidence="medium")], ctx(store), ACTOR)
    _human_answer(store, "bound", proposal, 2, "0002_shank_in_hole_bound.json")
    ((_, correction),) = pb.propose_all([row(more_face_ids=(SHANK_TAIL_FACE,))], ctx(store), ACTOR)
    record = pb.Context(data, topologies).projection.for_feature(correction.feature_key)
    assert (record.state, record.standing, [e.event_id for e in record.bindings]) == ("bound", None, ["human-2"])
    assert [f.face_id for f in record.faces] == [SHANK_FACE]
    assert [e.event_id for e in record.proposals] == [correction.event_id]


# ---------------------------------------------------------------------------
# a proposal names the whole feature (2026-12-02)
# ---------------------------------------------------------------------------


def test_a_proposal_names_every_face_of_a_split_feature_in_one_event(store):
    ((filename, event),) = pb.propose_all([row(more_face_ids=(SHANK_TAIL_FACE,))], ctx(store), ACTOR)
    assert [f.face_id for f in event.faces] == [SHANK_FACE, SHANK_TAIL_FACE]
    data, _ = store
    loaded = fi.FeatureIdentityEvent.from_dict(json.loads(
        (data / "inbox" / "feature-identity" / filename).read_text(encoding="utf-8")))
    manifest = json.loads((data / "meshes" / BOLT / "manifest.json").read_text(encoding="utf-8"))
    assert [(k.face_id, k.area_native2) for k in loaded.faces] == [
        (f, pytest.approx(manifest["faces"][f]["area_native2"])) for f in (SHANK_FACE, SHANK_TAIL_FACE)]
    assert loaded.surface_class == "cylindrical"


def test_a_report_row_and_the_cli_take_several_faces(store, tmp_path):
    data, topologies = store
    (proposal,) = [pb.Proposal.from_dict(dict(topology="fixture", edge="shank_in_hole", direction="from",
                                              sha256=BOLT, face_ids=[SHANK_FACE, SHANK_TAIL_FACE],
                                              confidence="high", basis="both segments"))]
    assert proposal.face_ids == (SHANK_FACE, SHANK_TAIL_FACE)
    assert pb.main(["--data-root", str(data), "--actor", ACTOR, "--topologies-dir", str(topologies),
                    "--topology", "fixture", "--edge", "shank_in_hole", "--direction", "from",
                    "--sha", BOLT, "--face", str(SHANK_FACE), str(SHANK_TAIL_FACE),
                    "--confidence", "high", "--basis", "both segments"]) == 0
    (name,) = events_in(store)
    on_disk = json.loads((data / "inbox" / "feature-identity" / name).read_text(encoding="utf-8"))
    assert [k["face_id"] for k in on_disk["geometry_keys"]] == [SHANK_FACE, SHANK_TAIL_FACE]


def test_faces_that_are_not_one_feature_are_refused(store):
    # Each face is round, as a diameter asks; together they are two cylinders.
    assert refusal_of(store, row(more_face_ids=(COLLAR_FACE,))) == "wrong_shape"
    # ...and one flat face in a round set is refused face by face.
    assert refusal_of(store, row(more_face_ids=(BOLT_FLAT_FACE,))) == "wrong_shape"


def test_a_set_that_adds_a_face_to_an_open_proposal_is_new_and_a_smaller_one_is_not(store):
    pb.propose_all([row()], ctx(store), ACTOR)
    ((_, wider),) = pb.propose_all([row(more_face_ids=(SHANK_TAIL_FACE,))], ctx(store), ACTOR)
    assert [f.face_id for f in wider.faces] == [SHANK_FACE, SHANK_TAIL_FACE]
    assert refusal_of(store, row(face_id=SHANK_TAIL_FACE)) == "already_there"
    assert refusal_of(store, row(more_face_ids=(SHANK_TAIL_FACE,))) == "already_there"


def test_a_set_holding_a_rejected_face_is_never_proposed(store):
    ((_, proposal),) = pb.propose_all([row()], ctx(store), ACTOR)
    _human_answer(store, "rejected", proposal, 2, "0002_shank_in_hole_rejected.json")
    assert refusal_of(store, row(face_id=SHANK_TAIL_FACE, more_face_ids=(SHANK_FACE,))) == "rejected_before"


def test_an_accept_of_a_set_binds_the_whole_set_and_the_fitter_fits_one_cylinder(store, tmp_path):
    data, topologies = store
    ((_, proposal),) = pb.propose_all([row(more_face_ids=(SHANK_TAIL_FACE,))], ctx(store), ACTOR)
    _human_answer(store, "bound", proposal, 2, "0002_shank_in_hole_bound.json")
    events = fi.load_events(data / "inbox" / "feature-identity")
    record = pb.Context(data, topologies).projection.for_feature(proposal.feature_key)
    assert record.state == "bound" and len(events) == 2
    _out, fits = fbf.build(data / "inbox" / "feature-identity", data / "meshes", tmp_path / "fits",
                           topologies_dir=topologies)
    (fit,) = fits["fits"]
    assert fit["local"]["surface"] == "cylindrical"
    assert fit["local"]["geometry"]["radius"] == pytest.approx(3.0, abs=1e-3)


def test_a_report_is_all_or_nothing(store, tmp_path):
    data, topologies = store
    report = tmp_path / "report.json"
    rows = [dict(row().__dict__), dict(row(face_id=BOLT_FLAT_FACE).__dict__)]
    report.write_text(json.dumps({"proposals": rows}), encoding="utf-8")
    assert pb.main(["--data-root", str(data), "--actor", ACTOR, "--from-report", str(report),
                    "--topologies-dir", str(topologies)]) == 2
    assert events_in(store) == []


def test_every_refusal_word_is_reached_by_a_test_here():
    source = Path(__file__).read_text(encoding="utf-8")
    for word in pb.REFUSALS:
        assert f'== "{word}"' in source, f"no test here asserts the refusal {word!r}"


# ---------------------------------------------------------------------------
# value level: the fitter reads bindings -- and, since 2026-12-02, a high
# proposal no human has answered, which stands as one
# ---------------------------------------------------------------------------


def test_a_high_proposal_is_fitted_at_once_and_a_medium_one_is_not(store, tmp_path):
    data, topologies = store
    events_dir = data / "inbox" / "feature-identity"
    ((_, high),) = pb.propose_all([row()], ctx(store), ACTOR)
    pb.propose_all([row(edge="plate_thickness", sha256=PLATE, face_id=PLATE_TOP_FACE, confidence="medium")],
                   ctx(store), ACTOR)
    _out, fits = fbf.build(events_dir, data / "meshes", tmp_path / "fits", topologies_dir=topologies)
    (fit,) = fits["fits"]
    assert fit["event_id"] == high.event_id, "the high one stands; the medium one waits for a human"
    assert fit["local"]["geometry"]["radius"] == pytest.approx(3.0, abs=1e-3)


def test_a_medium_proposal_produces_no_fitted_nominal_and_its_accept_does(store, tmp_path):
    data, topologies = store
    events_dir = data / "inbox" / "feature-identity"
    ((_, proposal),) = pb.propose_all([row(confidence="medium")], ctx(store), ACTOR)

    _out, before = fbf.build(events_dir, data / "meshes", tmp_path / "fits_before",
                             topologies_dir=topologies)
    assert before["fits"] == [] and before["summary"]["bindings"] == 0

    _human_answer(store, "bound", proposal, 2, "0002_shank_in_hole_bound.json")
    _out, after = fbf.build(events_dir, data / "meshes", tmp_path / "fits_after",
                            topologies_dir=topologies)
    (fit,) = after["fits"]
    assert fit["event_id"] == "human-2"
    assert fit["local"]["surface"] == "cylindrical"
    assert fit["local"]["geometry"]["radius"] == pytest.approx(3.0, abs=1e-3)
