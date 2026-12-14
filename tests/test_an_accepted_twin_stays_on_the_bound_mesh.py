"""An accept whose faces twin the bound mesh keeps the feature there (2026-12-11).

Handoff ``an_accepted_twin_stays_on_the_design_mesh``. Proposals 0195/0196
name faces on blade 1's instrumented pitch link (546293-002) that are, by
fingerprint, faces of the design link (213862-002) Jeff bound. Accepting one
used to write the proposal's own faces -- a ratification had to -- and so moved
the feature onto the instrumented mesh, against the 2026-10-01 ruling that a
pitch link is the design part. Now the page writes the twins on the mesh the
feature is bound on, and the accept names each pair it was matched through
(``twins``); the ratification check verifies each pair is one surface
(``face_matches``) before it counts the proposal answered. The old same-mesh
proposals the new set holds are answered by the same tick, as agreeing.

Three cases: every face twins (the set stays), some do (the proposal is not
answered, and a hand-written pair that is not one surface is refused), none
do (nothing changes: an accept with no pairing must bind the proposed faces).
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from tolerance_stack.feature_identity import FeatureIdentityEvent, FeatureKey, GeometryKey, build_projection

REPO = Path(__file__).resolve().parent.parent

DESIGN = "d2" * 32
INSTRUMENTED = "99" * 32
KEY = FeatureKey(topology_id="vpa_pitch_linkage", part="pitch_link", node="pitch_link_upper_sphere_centre")
HUMAN = "annotate-app:tester"

# Faces 140/141 on the design mesh are 62/63 on the instrumented one: the two
# halves of the plate-end ball (data/meshes, 2026-12-11).
CENTROIDS = {140: (0.0015, -2.737532, 104.780278), 141: (0.0015, 2.737532, 107.200856)}
TWIN_OF = {62: 140, 63: 141}

_JS = r"""
const vm = require("vm"), fs = require("fs"), path = require("path");
const repo = process.argv[1];
const box = { console }; box.window = box; vm.createContext(box);
for (const f of ["apps/viewer/vocab.gen.js", "apps/viewer/identity_fold.js", "apps/annotate/config.js",
                 "apps/annotate/binding_state.js"]) {
  vm.runInContext(fs.readFileSync(path.join(repo, f), "utf8"), box, { filename: f });
}
const AA = box.AnnotateApp;
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const out = {};
for (const [name, c] of Object.entries(input.cases)) {
  const plan = AA.twinPlan(input.drawn, c.faces, c.twins, c.home);
  const map = c.twins ? c.twins.map : {};
  const faces = c.faces.map((f) => plan.onTwins ? map[f] : input.records[f]).map((d) => ({
    sourceStepSha256: d.source_step_sha256, faceId: d.face_id, areaNative2: d.area_native2,
    centroidNative: d.centroid_native }));
  out[name] = { onTwins: plan.onTwins, events: AA.planEditCommit({ featureKey: input.key, standing: input.standing,
    proposals: input.proposals, dismissed: [], faces, twins: plan.twins,
    fields: { eventId: "tick", seq: 100, createdAt: "2026-12-11T00:00:00Z", recordedBy: AA.humanActor("tester") } }) };
}
process.stdout.write(JSON.stringify(out));
"""


def _face(sha: str, face_id: int, like: int, nudge: float = 0.0) -> GeometryKey:
    return GeometryKey(sha, face_id, 114.9997 + nudge, CENTROIDS[like])


def _design(face_id: int) -> GeometryKey:
    return _face(DESIGN, face_id, face_id)


def _event(event_id: str, seq: int, verdict: str, faces, **extra) -> FeatureIdentityEvent:
    if verdict == "proposed":
        extra = dict(dict(confidence="high", basis="synthetic", surface_class="spherical"), **extra)
    return FeatureIdentityEvent(event_id=event_id, seq=seq, created_at=f"2026-12-0{min(seq, 9)}T00:00:00Z",
                                recorded_by=extra.pop("by", "agent:tests" if verdict == "proposed" else HUMAN),
                                stack_key=None, feature_key=KEY, verdict=verdict, geometry_keys=tuple(faces), **extra)


def _log(nudge: float = 0.0):
    """Jeff's bind on the design mesh, an old proposal of the same face made
    before it (0010/0013's shape), and the agent's twinned correction."""
    old = _event("p-old", 1, "proposed", [_design(140)])
    bind = _event("b1", 2, "bound", [_design(140)])
    twin = _event("p-twin", 3, "proposed", [_face(INSTRUMENTED, 62, 140), _face(INSTRUMENTED, 63, 141, nudge)])
    return [old, bind, twin]


def _plan(cases, nudge: float = 0.0):
    node = shutil.which("node")
    assert node, "node is on PATH for every tier"
    log = _log(nudge)
    record = build_projection(log).by_feature_subject[KEY.as_key()]
    twin = log[2]
    payload = {
        "drawn": DESIGN, "key": KEY.as_dict(),
        "standing": [e.as_dict() for e in record.bindings],
        "proposals": [e.as_dict() for e in record.proposals],
        "records": {str(f): _design(f).as_dict() for f in CENTROIDS},
        "twinMap": {str(TWIN_OF[f.face_id]): f.as_dict() for f in twin.faces},
        "cases": cases,
    }
    for c in cases.values():
        if c.get("twins") == "all":
            c["twins"] = {"sha256": INSTRUMENTED, "map": payload["twinMap"]}
        elif c.get("twins") == "first":
            c["twins"] = {"sha256": INSTRUMENTED, "map": {"140": payload["twinMap"]["140"]}}
    proc = subprocess.run([node, "-e", _JS, str(REPO)], input=json.dumps(payload), capture_output=True, text=True,
                          encoding="utf-8", timeout=60)
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    return log, {name: (o["onTwins"], [FeatureIdentityEvent.from_dict(d) for d in o["events"]])
                 for name, o in out.items()}


def test_every_face_twinning_the_bound_mesh_keeps_the_feature_there_and_answers_the_old_proposals_too():
    log, out = _plan({"stays": {"faces": [140, 141], "twins": "all", "home": DESIGN}})
    on_twins, events = out["stays"]
    assert on_twins is False
    assert sorted((e.verdict, e.ratifies) for e in events) == [("bound", "p-old"), ("bound", "p-twin")]
    by = {e.ratifies: e for e in events}
    accept, agree = by["p-twin"], by["p-old"]
    assert {f.source_step_sha256 for e in events for f in e.faces} == {DESIGN}
    assert dict(accept.twins) == {f"{INSTRUMENTED}:62": f"{DESIGN}:140", f"{INSTRUMENTED}:63": f"{DESIGN}:141"}
    assert agree.twins is None, "the old proposal names the design faces themselves"
    assert FeatureIdentityEvent.from_dict(accept.as_dict()) == accept
    assert accept.as_dict()["twins"] == {f"{INSTRUMENTED}:62": f"{DESIGN}:140", f"{INSTRUMENTED}:63": f"{DESIGN}:141"}
    record = build_projection(log + events).by_feature_subject[KEY.as_key()]
    assert [f.as_key() for b in record.bindings for f in b.faces] == [(DESIGN, 140), (DESIGN, 141)]
    assert record.proposals == []
    assert sorted(e.event_id for e in record.accepted_proposals) == ["p-old", "p-twin"]
    assert record.rejected_proposals == []


def test_a_feature_bound_nowhere_or_on_the_other_mesh_still_takes_the_proposals_own_faces():
    """The handoff's 'behaviour unchanged' arm: with no binding on the drawn
    mesh, a set every face of which twins is written as the faces it twins."""
    log, out = _plan({"unbound": {"faces": [140, 141], "twins": "all", "home": None},
                      "there": {"faces": [140, 141], "twins": "all", "home": INSTRUMENTED}})
    for name in ("unbound", "there"):
        on_twins, events = out[name]
        assert on_twins is True, name
        (accept,) = [e for e in events if e.ratifies == "p-twin"]
        assert (accept.ratifies, {f.source_step_sha256 for f in accept.faces}) == ("p-twin", {INSTRUMENTED}), name
        assert accept.twins is None, "the proposal's own faces need no pairing"
        # the old design-mesh proposal is held through the twins, and says so
        old = [e for e in events if e.ratifies == "p-old"]
        assert [dict(e.twins) for e in old] == [{f"{DESIGN}:140": f"{INSTRUMENTED}:62"}], name
        build_projection(log + events)


def test_a_set_only_some_faces_of_which_twin_answers_nothing_through_them():
    log, out = _plan({"some": {"faces": [140, 141], "twins": "first", "home": DESIGN}})
    on_twins, events = out["some"]
    assert on_twins is False
    assert [e.ratifies for e in events] == ["p-old"], "the twinned correction is not answered by half a pairing"
    assert all(e.twins is None for e in events)
    record = build_projection(log + events).by_feature_subject[KEY.as_key()]
    assert [p.event_id for p in record.proposals] == ["p-twin"]


def test_the_check_refuses_a_pair_that_is_not_one_surface_and_an_accept_with_no_pairing():
    """What ``_answered_proposals`` guards -- a human agreeing to a face nobody
    proposed -- still holds: a pair must fingerprint alike, and without
    ``twins`` the accept must bind the proposed faces themselves."""
    log = _log(nudge=0.01)  # face 63 is not 141's surface
    pairs = {f"{INSTRUMENTED}:62": f"{DESIGN}:140", f"{INSTRUMENTED}:63": f"{DESIGN}:141"}
    forced = _event("a", 4, "bound", [_design(140), _design(141)], ratifies="p-twin", supersedes="b1", twins=pairs)
    with pytest.raises(ValueError, match="is not the same surface"):
        build_projection(log + [forced])
    bare = _event("a", 4, "bound", [_design(140), _design(141)], ratifies="p-twin", supersedes="b1")
    with pytest.raises(ValueError, match="binds a different face or end"):
        build_projection(_log() + [bare])
    stray = _event("a", 4, "bound", [_design(140), _design(141)], ratifies="p-twin", supersedes="b1",
                   twins={f"{INSTRUMENTED}:62": f"{DESIGN}:140", f"{INSTRUMENTED}:64": f"{DESIGN}:141"})
    with pytest.raises(ValueError, match="does not propose"):
        build_projection(_log() + [stray])


@pytest.mark.parametrize("extra, words", [
    (dict(verdict="bound", twins={f"{INSTRUMENTED}:62": f"{DESIGN}:140"}), "may carry twins"),
    (dict(ratifies="p", twins={f"{INSTRUMENTED}:62": f"{DESIGN}:999"}), "not one of the faces this event binds"),
    (dict(ratifies="p", twins={f"{DESIGN}:141": f"{DESIGN}:140"}), "a twin is on another mesh"),
    (dict(ratifies="p", twins={f"{INSTRUMENTED}:62": f"{DESIGN}:140", f"{INSTRUMENTED}:63": f"{DESIGN}:140"}),
     "pairs a face twice"),
    (dict(ratifies="p", twins={}), "at least one pair"),
])
def test_twins_is_a_feature_accepts_own_field(extra, words):
    extra = dict(extra)
    extra.pop("verdict", None)
    with pytest.raises(ValueError, match=words):
        _event("a", 4, "bound", [_design(140), _design(141)], **extra)
