"""A feature's view is folded the same way in the browser and here.

Handoff ``a_suggestion_opens_on_its_own_view`` (2026-12-09) gave a feature a
view -- the camera and what is drawn that show its faces -- as its own event
stream, ``data/inbox/feature-views/``. Two writers write it (the annotator's
Save view and Put back, ``AA.buildFeatureViewEvent``; an agent's proposal,
``scripts/feature_views.build_event`` through ``propose_bindings.py``) and two
folds read it (``AA.foldFeatureViews``; ``feature_views.fold``). This folds one
log both ways, and has each language read what the other wrote, so neither
writer can mint an event the other's fold drops.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import feature_views as fv  # noqa: E402

SHA = "ab" * 32
KEY = {"topology_id": "vpa_end_stop_v2", "part": "blade_root", "node": "boss"}
OTHER = {"topology_id": "vpa_end_stop_v2", "part": "pitch_plate", "node": "lug"}

_JS = r"""
const vm = require("vm"), fs = require("fs"), path = require("path");
const repo = process.argv[1];
const box = { console }; box.window = box; vm.createContext(box);
for (const f of ["apps/viewer/vocab.gen.js", "apps/annotate/config.js", "apps/annotate/commands.js",
                 "apps/annotate/sweep.js", "apps/annotate/feature_view.js"]) {
  vm.runInContext(fs.readFileSync(path.join(repo, f), "utf8"), box, { filename: f });
}
const AA = box.AnnotateApp;
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const folded = AA.foldFeatureViews(input.events);
const ids = (m) => Object.fromEntries(Object.entries(m).map(([k, e]) => [k, e.event_id]));
const written = AA.buildFeatureViewEvent({ eventId: "js-1", seq: 50, createdAt: "2026-12-10T00:00:00Z",
  recordedBy: "annotate-app:tester", featureKey: input.key, action: "saved", view: input.view });
const adjusted = AA.buildFeatureViewEvent({ eventId: "js-2", seq: 51, createdAt: "2026-12-10T00:00:00Z",
  recordedBy: "annotate-app:tester", featureKey: input.key, action: "adjusted", settings: input.settings });
const views = { ARM_OTHERS_MODES: AA.ARM_OTHERS_MODES, VIEW_LOOKS: AA.VIEW_LOOKS,
  FEATURE_VIEW_ACTIONS: AA.FEATURE_VIEW_ACTIONS, VIEW_SETTING_KEYS: AA.VIEW_SETTING_KEYS,
  schema: AA.FEATURE_VIEW_SCHEMA, log: AA.FEATURE_VIEW_LOG_SCHEMA,
  filename: AA.featureViewFilename(7, "blade_root_pitch_arm_locating_boss") };
process.stdout.write(JSON.stringify({ folded: { saved: ids(folded.saved), proposed: ids(folded.proposed),
  adjusted: ids(folded.adjusted) }, written, adjusted, views }));
"""


def _view(x=1.0, **draw):
    return {"frame": {"sha256": SHA, "occurrence": "blade1"},
            "camera": {"position": [x, 0, 0], "target": [0, 0, 0], "up": [0, 0, 1]},
            "draw": draw, "cut": None}


def _event(event_id, seq, action="saved", key=KEY, **extra):
    view = extra.pop("view", _view(seq) if action == "saved" else None)
    return fv.build_event(event_id=event_id, seq=seq, created_at="2026-12-10T00:00:00Z",
                          recorded_by=extra.pop("by", "annotate-app:tester"), feature_key=key, action=action,
                          view=view, **extra)


def _log():
    bad = _event("bad-others", 9)
    bad["view"]["draw"]["others"] = "translucent"
    return [
        _event("v-3", 3),                                    # written after v-1, numbered after it
        _event("v-1", 1, view=_view(1, solids={"29": "solid"}, others="wireframe")),
        _event("agent-2", 2, by="agent:tests", proposal="proposal-0209"),
        _event("agent-5", 5, by="agent:tests", proposal="proposal-0209"),
        _event("other-4", 4, key=OTHER),
        _event("other-cleared-6", 6, action="cleared", key=OTHER),
        _event("set-8", 8, action="adjusted", settings={"cut": True}),
        _event("set-7", 7, action="adjusted", settings={"snap": False, "others": "hide"}),
        _event("other-set-10", 10, action="adjusted", key=OTHER, settings={}),
        bad,                                                 # refused, skipped by both
        {"schema": "something/else", "event_id": "x", "seq": 99},
    ]


def _node():
    node = shutil.which("node")
    if not node:
        pytest.fail("node is not on PATH: the browser's fold cannot be compared")
    return node


def _run_js(payload):
    out = subprocess.run([_node(), "-e", _JS, str(REPO)], input=json.dumps(payload),
                         capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


def test_one_log_folds_the_same_in_the_browser_and_here():
    log = _log()
    got = _run_js({"events": log, "key": KEY, "view": _view(2), "settings": {}})
    py = fv.fold(log)
    assert py == got["folded"]
    assert py["saved"] == {fv.feature_key_string(KEY): "v-3"}, "latest by seq; the other feature cleared"
    assert py["proposed"] == {"proposal-0209": "agent-5"}
    # A feature's settings fold apart from its view: the other feature's
    # `cleared` left its settings alone, and its view stays cleared.
    assert py["adjusted"] == {fv.feature_key_string(KEY): "set-8", fv.feature_key_string(OTHER): "other-set-10"}


def test_what_the_browser_writes_this_module_reads_and_the_vocabularies_are_one():
    settings = {"others": "wireframe", "cut": True}
    got = _run_js({"events": [], "key": KEY, "view": _view(2, solids={"2": "solid"}), "settings": settings})
    written = got["written"]
    assert fv.normalise_view(written["view"]) == written["view"], "the JS writer's view is already normal"
    assert fv.fold([written, got["adjusted"]]) == {"saved": {fv.feature_key_string(KEY): "js-1"}, "proposed": {},
                                                   "adjusted": {fv.feature_key_string(KEY): "js-2"}}
    assert fv.build_event(event_id="js-1", seq=50, created_at="2026-12-10T00:00:00Z",
                          recorded_by="annotate-app:tester", feature_key=KEY, action="saved",
                          view=_view(2, solids={"2": "solid"})) == written, "the two writers write one shape"
    assert fv.build_event(event_id="js-2", seq=51, created_at="2026-12-10T00:00:00Z",
                          recorded_by="annotate-app:tester", feature_key=KEY, action="adjusted",
                          settings=settings) == got["adjusted"], "...for a feature's settings too"
    v = got["views"]
    assert tuple(v["ARM_OTHERS_MODES"]) == fv.OTHERS_MODES
    assert tuple(v["VIEW_LOOKS"]) == fv.VIEW_LOOKS
    assert tuple(v["FEATURE_VIEW_ACTIONS"]) == fv.ACTIONS
    assert tuple(v["VIEW_SETTING_KEYS"]) == fv.SETTING_KEYS
    assert (v["schema"], v["log"]) == (fv.SCHEMA, fv.SCHEMA_LOG)
    assert v["filename"] == fv.filename(7, "blade_root_pitch_arm_locating_boss")


def test_the_inbox_is_append_only_and_its_served_copy_is_the_inbox(tmp_path):
    data = tmp_path / "data"
    assert fv.next_numbers(data) == (1, 1)
    fv.write_events(data, [(fv.filename(1, "boss"), _event("v-1", 1))])
    assert fv.next_numbers(data) == (2, 2)
    with pytest.raises(FileExistsError):
        fv.write_events(data, [(fv.filename(1, "boss"), _event("v-2", 2))])
    served = json.loads(fv.write_served_log(data).read_text(encoding="utf-8"))
    assert served["schema"] == fv.SCHEMA_LOG
    assert [e["event_id"] for e in served["events"]] == ["v-1"]


def test_a_view_the_annotator_could_not_draw_is_refused():
    for bad in ({"frame": {"sha256": "nope"}}, dict(_view(), camera={"position": [0, 0], "target": [0, 0, 0]}),
                _view(solids={"x": "solid"}), _view(others="translucent")):
        with pytest.raises(ValueError):
            fv.normalise_view(bad)
    with pytest.raises(ValueError):
        _event("c", 1, action="cleared", view=_view())
    for bad in ({"snap": "yes"}, {"others": "translucent"}, {"zoom": True}, []):
        with pytest.raises(ValueError):
            fv.normalise_settings(bad)
    with pytest.raises(ValueError):
        _event("s", 1, action="adjusted", settings={"cut": True}, proposal="proposal-0209")
    with pytest.raises(ValueError):
        _event("s", 1, action="saved", settings={})  # the JS writer refuses it too
