"""The same faces on another mesh are not a correction (2026-12-09).

Handoff ``the_same_faces_on_another_mesh_are_not_a_correction``: Jeff bound
the pitch arm locating boss on the design blade's mesh (event 0162), and an
agent proposed the same four surfaces on blade 1's own mesh (0192), the mesh
the study poses. Under the 2026-12-02 rule that proposal waited for his tick
as a "suggested correction", though there was no judgement of his to
correct. These pin the rule that replaced it
(``feature_identity.restating_proposal``) on the two events' own faces, and
on a pair that must stay a correction: his tangential mount bore (0179) and
the agent's r 6.145 bore beside it (0180). The numbers are copied from
``data/inbox/feature-identity/`` as written; the log itself is gitignored.
"""

from __future__ import annotations

from pathlib import Path

from tolerance_stack.feature_identity import (
    FACE_AREA_TOLERANCE,
    FACE_CENTROID_TOLERANCE,
    FeatureIdentityEvent,
    FeatureKey,
    GeometryKey,
    build_projection,
    load_models,
    same_surfaces_on_another_mesh,
)

REPO = Path(__file__).resolve().parent.parent
DESIGN_BLADE = "bb3745d2764b4f70dd30ed58f9058191ec320485af8500c8f250489fd393605c"
BLADE_ONE = "a8845282601ed94f5bcf51b4ab386f598a79087d3f3f2af14abae8c99394c995"
TAN_LINK_MOUNT = "9913d0cf" + "0" * 56  # the mesh is the same on both sides; its full sha is not the point
BOSS = FeatureKey("vpa_end_stop_v2", "blade_root", "blade_root_pitch_arm_locating_boss")
MOUNT_BORE = FeatureKey("vpa_pitch_linkage", "tan_link_mount_215175_002", "tan_link_mount_bore")

# (face id, area, centroid) as 0162 and 0192 carry them.
BOSS_0162 = [(1060, 1704.002132, (85.525011, -20.371833, 0.0)),
             (1061, 1704.002132, (85.525011, 20.371833, 0.0)),
             (6439, 1662.243944, (85.576444, -20.171565, -0.157775)),
             (6440, 1662.24401, (85.576444, 20.171566, 0.157779))]
BOSS_0192 = [(1060, 1704.002132, (85.525011, -20.371833, 0.0)),
             (1061, 1704.002132, (85.525011, 20.371833, -0.0)),
             (8742, 1662.243944, (85.576444, -20.171565, -0.157775)),
             (8743, 1662.24401, (85.576444, 20.171566, 0.157779))]
MOUNT_0179 = [(1569, 2.279396, (86.660701, 62.587204, 111.536786)),
              (1570, 2.279396, (86.657682, 62.676589, 108.463214)),
              (1571, 23.634964, (84.95385, 62.529538, 111.536786)),
              (1572, 23.634964, (84.95083, 62.618923, 108.463214))]
MOUNT_0180 = [(768, 107.529334, (87.801472, 60.793892, 106.566872)),
              (769, 107.529334, (87.674815, 64.542806, 113.433128))]


def _faces(sha, rows):
    return tuple(GeometryKey(sha, face_id, area, centroid) for face_id, area, centroid in rows)


def _bound(event_id, seq, key, faces):
    return FeatureIdentityEvent(event_id=event_id, seq=seq, created_at=f"2026-12-03T00:00:{seq % 60:02d}Z",
                                recorded_by="annotate-app:jeff", stack_key=None, feature_key=key,
                                verdict="bound", geometry_keys=faces)


def _proposed(event_id, seq, key, faces, confidence="high"):
    return FeatureIdentityEvent(event_id=event_id, seq=seq, created_at=f"2026-12-04T00:00:{seq % 60:02d}Z",
                                recorded_by="agent:tests", stack_key=None, feature_key=key,
                                verdict="proposed", geometry_keys=faces, confidence=confidence,
                                basis="test", surface_class="cylindrical")


def _fold(events):
    return build_projection(events, load_models(REPO / "docs" / "topologies"))


def test_0192_stands_on_blade_ones_mesh_and_the_boss_reads_checked():
    his = _bound("0162", 162, BOSS, _faces(DESIGN_BLADE, BOSS_0162))
    agent = _proposed("0192", 192, BOSS, _faces(BLADE_ONE, BOSS_0192))
    record = _fold([his, agent]).for_feature(BOSS)
    assert (record.state, record.outcome, record.standing, record.restating) == ("bound", "set", None, "0192")
    assert [b.event_id for b in record.bindings] == ["0192", "0162"], "his binding stays beside it"
    assert [(f.source_step_sha256, f.face_id) for f in record.faces] == \
        [(BLADE_ONE, 1060), (BLADE_ONE, 1061), (BLADE_ONE, 8742), (BLADE_ONE, 8743)]
    assert [p.event_id for p in record.proposals] == ["0192"], "still open: nobody answered it"
    assert record.as_dict()["restating"] == "0192"


def test_the_match_is_one_for_one_within_the_identity_tolerance():
    design, blade_one = _faces(DESIGN_BLADE, BOSS_0162), _faces(BLADE_ONE, BOSS_0192)
    assert same_surfaces_on_another_mesh(blade_one, design)
    assert same_surfaces_on_another_mesh(tuple(reversed(blade_one)), design), "order does not matter"
    assert not same_surfaces_on_another_mesh(design, design), "the same mesh is not another mesh"
    assert not same_surfaces_on_another_mesh(blade_one[:3], design), "a face fewer"
    nudged = list(BOSS_0192)
    nudged[3] = (8743, 1662.24401 + 2 * FACE_AREA_TOLERANCE, nudged[3][2])
    assert not same_surfaces_on_another_mesh(_faces(BLADE_ONE, nudged), design)
    moved = list(BOSS_0192)
    moved[0] = (1060, moved[0][1], (85.525011 + 2 * FACE_CENTROID_TOLERANCE, -20.371833, 0.0))
    assert not same_surfaces_on_another_mesh(_faces(BLADE_ONE, moved), design)
    # two faces that fingerprint alike are one twin, not two
    twice = [BOSS_0192[0], BOSS_0192[0], BOSS_0192[2], BOSS_0192[3]]
    assert not same_surfaces_on_another_mesh(_faces(BLADE_ONE, twice), design)


def test_0180_stays_a_correction_of_0179():
    his = _bound("0179", 179, MOUNT_BORE, _faces(TAN_LINK_MOUNT, MOUNT_0179))
    agent = _proposed("0180", 180, MOUNT_BORE, _faces(TAN_LINK_MOUNT, MOUNT_0180), confidence="medium")
    record = _fold([his, agent]).for_feature(MOUNT_BORE)
    assert (record.restating, [b.event_id for b in record.bindings]) == (None, ["0179"])
    assert [f.face_id for f in record.faces] == [1569, 1570, 1571, 1572]
    # ...and at high it is still a correction: different surfaces on the same mesh
    high = _proposed("0180", 180, MOUNT_BORE, _faces(TAN_LINK_MOUNT, MOUNT_0180))
    assert _fold([his, high]).for_feature(MOUNT_BORE).restating is None


def test_only_a_high_proposal_written_after_his_binding_restates_it():
    his = _bound("0162", 162, BOSS, _faces(DESIGN_BLADE, BOSS_0162))
    medium = _proposed("0192", 192, BOSS, _faces(BLADE_ONE, BOSS_0192), confidence="medium")
    assert _fold([his, medium]).for_feature(BOSS).restating is None
    before = _proposed("0161", 161, BOSS, _faces(BLADE_ONE, BOSS_0192))
    record = _fold([before, his]).for_feature(BOSS)
    assert (record.restating, [b.event_id for b in record.bindings]) == (None, ["0162"])
    # his later word ends it: a new set supersedes his own, and the proposal
    # is older than every binding it would repeat
    again = FeatureIdentityEvent(event_id="0300", seq=300, created_at="2026-12-10T00:00:00Z",
                                 recorded_by="annotate-app:jeff", stack_key=None, feature_key=BOSS,
                                 verdict="bound", geometry_keys=_faces(DESIGN_BLADE, BOSS_0162[:2]),
                                 supersedes="0162")
    agent = _proposed("0192", 192, BOSS, _faces(BLADE_ONE, BOSS_0192))
    assert _fold([his, agent, again]).for_feature(BOSS).restating is None
