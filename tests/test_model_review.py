"""The model's hit-list (handoff ``every_feature_and_edge_is_on_a_hit_list``).

What is pinned here, value by value:

* the Checklist has one line per node and per edge of every model, counted
  from the topology file itself;
* a sign-off is written through ``scripts/review_model.py`` only, refused
  where it could not be shown honestly, and the served copy is the inbox;
* a line whose citation moves after its sign-off reads not signed again and
  names the citation (edited in a scratch copy of the model, never the real one);
* one log folds the same in the browser (``apps/viewer/views/checklist.js``)
  and here, and an event the page builds folds here;
* a person's sign-off wins over an agent's, the latest within each.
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

import build_model_review_projection as builder  # noqa: E402
import review_model  # noqa: E402
from tolerance_stack import model_review as mr  # noqa: E402

TOPOLOGIES = REPO / "docs" / "topologies"
V2 = "vpa_end_stop_v2"
V2_FILE = TOPOLOGIES / "topology_vpa_end_stop_v2.json"
PILOT = "feature:piston_cover_pilot_bore"
BOSS = "feature:hub_spindle_bore_axis"
STUDY = "vpa_end_stop_v2_blade_pitch_at_the_stops"
ACTOR = "agent:tests"
NOW = "2026-12-10T00:00:00+00:00"

PILOT_WRONG = {
    "topology": V2, "line": PILOT, "verdict": "wrong",
    "answers": {"value_is_the_callout": "no", "callout_is_this_feature": "no",
                "crop_shows_the_callout": "no", "surface_is_this_feature": "yes"},
    "what": "its picture is the end-stop dimension 82.154 +/-0.020; it has no size citation of its own",
    "evidence": [{"document": "214958-002", "note": "the Preview's picture for the feature"}],
}


def _lists(topologies_dir=TOPOLOGIES, data_root=None):
    return {c["topology"]: c for c in mr.load_checklists(Path(topologies_dir), Path(data_root or REPO / "nonexistent"))}


@pytest.fixture(scope="module")
def v2():
    return _lists()[V2]


def _line(checklist, line_id):
    return [line for line in checklist["lines"] if line["id"] == line_id][0]


def test_every_node_and_every_edge_of_every_model_is_one_line():
    raw = {}
    for path in sorted(TOPOLOGIES.glob("topology_*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        raw[doc["id"]] = doc
    lists = _lists()
    assert set(lists) == set(raw)
    for tid, doc in raw.items():
        ids = [line["id"] for line in lists[tid]["lines"]]
        want = [f"feature:{n['id']}" for n in doc["nodes"]] + [f"edge:{e['id']}" for e in doc["edges"]]
        assert ids == want, tid
        assert len(set(ids)) == len(ids)


def test_a_line_carries_what_a_checker_reads(v2):
    boss = _line(v2, BOSS)
    assert boss["part"] == "hub" and boss["body"] == "base"
    assert boss["value"] == {"nominal": 215.9, "min": 215.85, "max": 215.9}
    assert boss["citation"]["document"] == "212966-006" and boss["citation"]["sheet"] == 3
    assert boss["citation"]["callout"] == "Ø 215.900 0.000/-0.050 with ⊥ Ø0.05 F"
    assert boss["questions"] == ["value_is_the_callout", "callout_is_this_feature",
                                 "crop_shows_the_callout", "surface_is_this_feature"]
    # A face with no size: no value, no citation, no crop. (The pilot bore
    # stood here until 2026-12-10, when it gained 214958-002's Ø 58.572 ±0.025.)
    shoulder = _line(v2, "feature:piston_cover_end_stop_shoulder")
    assert shoulder["value"] is None and shoulder["citation"] is None and shoulder["crop"] is None
    pilot = _line(v2, PILOT)
    assert pilot["value"] == {"nominal": 58.572, "min": 58.547, "max": 58.597}
    assert (pilot["citation"]["document"], pilot["citation"]["sheet"]) == ("214958-002", 3)
    edge = _line(v2, "edge:hub_boss_in_tan_link_mount_pilot")
    assert edge["ends"] == {"from": "hub_spindle_bore_axis", "to": "tan_link_mount_pilot_bore",
                            "kind": "gap", "interface": "pin_in_bore"}
    assert edge["questions"] == ["value_is_the_callout", "callout_is_this_feature",
                                 "crop_shows_the_callout", "edge_joins_its_features"]


def test_the_rows_of_the_end_stop_study_stand_on_their_edges_and_features(v2):
    link = _line(v2, "edge:pitch_link_length")
    assert {"study": STUDY, "row": "contributor:pitch_link_length", "label": link["name"]} in link["rows"]
    # A sub-study row stands on every edge it selects, and those edges' ends.
    sub = _line(v2, "edge:hub_top_flange_to_top_deck")
    assert any(r["row"] == "study:vpa_end_stop_v2_blade_bores_to_tan_link_mount_face" for r in sub["rows"])
    raw = json.loads((TOPOLOGIES / "kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json")
                     .read_text(encoding="utf-8"))
    for c in raw["contributors"]:
        assert STUDY in {r["study"] for r in _line(v2, f"edge:{c['edge']}")["rows"]}, c["edge"]
    assert PILOT not in mr.study_row_ids(v2["lines"], STUDY)


def _sign(data_root, rows, topologies_dir=TOPOLOGIES, actor=ACTOR):
    lists = _lists(topologies_dir, data_root)
    named = review_model.sign_all(rows, lists, actor, Path(data_root), now=NOW)
    mr.write_events(Path(data_root), named)
    mr.write_served_log(Path(data_root))
    return named


def test_the_pilot_bore_signed_wrong_through_the_script_is_wrong_on_the_list(tmp_path):
    assert review_model.main(["--data-root", str(tmp_path), "sign", "--actor", ACTOR,
                              "--topology", V2, "--line", PILOT, "--verdict", "wrong",
                              "--what", PILOT_WRONG["what"],
                              *sum((["--answer", f"{q}={a}"] for q, a in PILOT_WRONG["answers"].items()), []),
                              "--evidence", "document=214958-002", "--evidence", "note=the Preview"]) == 0
    events = mr.load_events(tmp_path)
    assert [e["line"] for e in events] == [PILOT]
    e = events[0]
    assert e["verdict"] == "wrong" and e["what"] == PILOT_WRONG["what"]
    assert e["answers"]["edge_joins_its_features"] == "does_not_apply"
    assert e["evidence"] == [{"document": "214958-002", "note": "the Preview"}]
    assert (tmp_path / "inbox" / "model-review" / "0001_feature_piston_cover_pilot_bore_review.json").is_file()
    served = json.loads((tmp_path / mr.SERVED_SUBDIR / mr.SERVED_LOG_NAME).read_text(encoding="utf-8"))
    assert served == {"schema": mr.SCHEMA_LOG, "files": ["0001_feature_piston_cover_pilot_bore_review.json"],
                      "events": events}
    lines = _lists(data_root=tmp_path)[V2]["lines"]
    folded = mr.fold(lines, events, V2)
    assert folded[PILOT]["state"] == "wrong" and folded[PILOT]["by"] == ACTOR
    assert mr.counts(lines, folded) == {"lines": len(lines), "signed": 1, "wrong": 1, "needs_jeff": 0}


@pytest.mark.parametrize("change, refusal", [
    ({"verdict": "checked"}, "'checked' with a no"),
    ({"verdict": "wrong", "answers": {**PILOT_WRONG["answers"], "value_is_the_callout": "yes",
                                      "callout_is_this_feature": "yes", "crop_shows_the_callout": "yes"}},
     "'wrong' names the question"),
    ({"what": ""}, "says what"),
    ({"verdict": "needs_jeff", "answers": {q: "yes" for q in PILOT_WRONG["answers"]}}, "asks him one question"),
    ({"answers": {"value_is_the_callout": "no"}}, "needs an answer"),
    ({"answers": {**PILOT_WRONG["answers"], "edge_joins_its_features": "yes"}}, "not asked of feature lines"),
    ({"evidence": []}, "evidence"),
    ({"line": "feature:no_such_node"}, "has no line"),
])
def test_a_signoff_the_page_could_not_show_honestly_is_refused_and_nothing_is_written(tmp_path, change, refusal):
    with pytest.raises(review_model.Refused, match=refusal):
        _sign(tmp_path, [dict(PILOT_WRONG, **change)])
    assert mr.load_events(tmp_path) == []


def test_a_person_signs_from_the_page_never_through_the_script(tmp_path):
    with pytest.raises(review_model.Refused, match="a person signs from the page"):
        _sign(tmp_path, [PILOT_WRONG], actor="viewer:jeff")


def test_a_report_is_all_or_nothing(tmp_path):
    good = dict(PILOT_WRONG)
    bad = dict(PILOT_WRONG, line=BOSS, verdict="checked")
    with pytest.raises(review_model.Refused, match=BOSS):
        _sign(tmp_path, [good, bad])
    assert mr.load_events(tmp_path) == []
    named = _sign(tmp_path, [good, dict(bad, answers={q: "yes" for q in PILOT_WRONG["answers"]},
                                         evidence=[{"run": "20261001_181931_212966-006-A"}])])
    assert [name for name, _ in named] == ["0001_feature_piston_cover_pilot_bore_review.json",
                                          "0002_feature_hub_spindle_bore_axis_review.json"]
    assert [e["seq"] for _, e in named] == [1, 2]


def test_a_citation_edited_after_its_signoff_unsigns_the_line_and_names_it(tmp_path):
    scratch = tmp_path / "topologies"
    shutil.copytree(TOPOLOGIES, scratch)
    data = tmp_path / "data"
    _sign(data, [dict(PILOT_WRONG, line=BOSS, verdict="checked", what=None,
                      answers={q: "yes" for q in PILOT_WRONG["answers"]})], topologies_dir=scratch)
    lines = _lists(scratch, data)[V2]["lines"]
    assert mr.fold(lines, mr.load_events(data), V2)[BOSS]["state"] == "checked"

    doc = json.loads((scratch / V2_FILE.name).read_text(encoding="utf-8"))
    node = [n for n in doc["nodes"] if n["id"] == "hub_spindle_bore_axis"][0]
    node["size"]["source_ref"]["callout"] = "Ø 215.900 0.000/-0.050"
    (scratch / V2_FILE.name).write_text(json.dumps(doc, indent=2), encoding="utf-8")

    lines = _lists(scratch, data)[V2]["lines"]
    state = mr.fold(lines, mr.load_events(data), V2)[BOSS]
    assert state["state"] == "not_checked" and state["event"] is None
    assert state["changed"] == ["citation"]
    assert state["stale"] == mr.load_events(data)[0]["event_id"]
    # The real model is untouched.
    assert _line(_lists()[V2], BOSS)["citation"]["callout"].endswith("F")


def test_the_pilot_bore_signed_wrong_reads_not_signed_once_it_gains_a_cited_size(tmp_path):
    """The handoff's own case: the pilot bore, signed wrong for having no size
    citation, is given one in a scratch copy -- and reads not signed, naming
    the value and the citation that arrived."""
    scratch = tmp_path / "topologies"
    shutil.copytree(TOPOLOGIES, scratch)
    data = tmp_path / "data"
    _sign(data, [PILOT_WRONG], topologies_dir=scratch)
    lines = _lists(scratch, data)[V2]["lines"]
    assert mr.fold(lines, mr.load_events(data), V2)[PILOT]["state"] == "wrong"

    doc = json.loads((scratch / V2_FILE.name).read_text(encoding="utf-8"))
    node = [n for n in doc["nodes"] if n["id"] == "piston_cover_pilot_bore"][0]
    node["size"] = {"id": "piston_cover_pilot_bore_diameter", "name": "pilot bore diameter",
                    "nominal": 58.572, "min": 58.572, "max": 58.6,
                    "source_ref": {"kind": "drawing", "document": "214958-002", "revision": "A", "sheet": 3,
                                   "view": "SECTION CUT A-A", "callout": "a scratch callout",
                                   "confidence": "inferred"}}
    (scratch / V2_FILE.name).write_text(json.dumps(doc, indent=2), encoding="utf-8")

    lines = _lists(scratch, data)[V2]["lines"]
    state = mr.fold(lines, mr.load_events(data), V2)[PILOT]
    assert state["state"] == "not_checked" and state["changed"] == ["value", "citation"]


def _event(event_id, seq, line, by, verdict="checked", snapshot=None, fp=None, topology=V2):
    return {"schema": mr.SCHEMA, "event_id": event_id, "seq": seq, "created_at": NOW, "recorded_by": by,
            "topology_id": topology, "line": line["id"], "answers": {}, "verdict": verdict,
            "evidence": [{"note": "x"}], "snapshot": snapshot if snapshot is not None else line["snapshot"],
            "fingerprint": fp or line["fingerprint"]}


def _log(v2):
    boss, pilot = _line(v2, BOSS), _line(v2, PILOT)
    edge = _line(v2, "edge:hub_boss_in_tan_link_mount_pilot")
    moved = dict(edge["snapshot"], value={"nominal": 1.0, "min": 0.9, "max": 1.1})
    return [
        _event("a-1", 1, boss, ACTOR),
        _event("j-2", 2, boss, "viewer:jeff", verdict="wrong"),
        _event("a-3", 3, boss, ACTOR, verdict="corrected"),       # later, but an agent's: Jeff's stands
        _event("a-5", 5, pilot, ACTOR, verdict="needs_jeff"),
        _event("a-4", 4, pilot, ACTOR),                            # earlier by seq though later in the log
        _event("s-6", 6, edge, "viewer:jeff", snapshot=moved, fp="0" * 64),   # stale: its value moved
        _event("x-7", 7, boss, ACTOR, topology="vpa_pitch_linkage"),           # another model's
        {"schema": "something/else", "event_id": "x", "seq": 99, "line": BOSS},
        dict(_event("q-9", 9, boss, "viewer:jeff", verdict="needs_jeff"), seq="9"),   # a seq that is not a number
        dict(_event("t-10", 10, boss, "viewer:jeff", verdict="needs_jeff"), seq=True),
        dict(_event("bad-8", 8, boss, "nobody"), recorded_by="nobody"),
    ]


_JS = r"""
const vm = require("vm"), fs = require("fs"), path = require("path");
const repo = process.argv[1];
const box = { console }; box.window = box; box.globalThis = box; vm.createContext(box);
for (const f of ["apps/viewer/vocab.gen.js", "apps/viewer/views/checklist.js"]) {
  vm.runInContext(fs.readFileSync(path.join(repo, f), "utf8"), box, { filename: f });
}
const VA = box.ViewerApp;
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const folded = VA.foldReview(input.lines, input.events, input.topology);
const written = VA.buildReviewEvent({ eventId: "js-1", seq: 50, createdAt: "2026-12-10T00:00:00+00:00",
  recordedBy: VA.reviewHumanActor("tester"), topologyId: input.topology, line: input.pilot,
  answers: input.answers, verdict: "wrong", what: "  the picture is another dimension ",
  evidence: [{ note: "the Checklist row as shown" }] });
process.stdout.write(JSON.stringify({ folded, written,
  counts: VA.reviewCounts(input.lines, folded),
  study: VA.reviewStudyLines(input.lines, input.study),
  filename: VA.reviewFilename(7, input.pilot.id) }));
"""


def _run_js(payload):
    node = shutil.which("node")
    if not node:
        pytest.fail("node is not on PATH: the browser's fold cannot be compared")
    out = subprocess.run([node, "-e", _JS, str(REPO)], input=json.dumps(payload),
                         capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


def test_one_log_folds_the_same_in_the_browser_and_here(v2):
    log = _log(v2)
    got = _run_js({"lines": v2["lines"], "events": log, "topology": V2, "pilot": _line(v2, PILOT),
                   "answers": PILOT_WRONG["answers"], "study": STUDY})
    py = mr.fold(v2["lines"], log, V2)
    assert py == got["folded"]
    assert py[BOSS]["state"] == "wrong" and py[BOSS]["event"] == "j-2", "a person's wins over a later agent's"
    assert py[BOSS]["history"] == ["a-1", "j-2", "a-3"]
    assert py[PILOT]["state"] == "needs_jeff" and py[PILOT]["event"] == "a-5", "latest by seq"
    edge = py["edge:hub_boss_in_tan_link_mount_pilot"]
    assert edge["state"] == "not_checked" and edge["changed"] == ["value"] and edge["stale"] == "s-6"
    assert got["counts"] == mr.counts(v2["lines"], py)
    assert got["study"] == mr.study_row_ids(v2["lines"], STUDY)
    assert got["filename"] == mr.filename(7, PILOT)


def test_what_the_page_writes_this_module_reads_and_the_vocabularies_are_one(v2):
    got = _run_js({"lines": v2["lines"], "events": [], "topology": V2, "pilot": _line(v2, PILOT),
                   "answers": PILOT_WRONG["answers"], "study": STUDY})
    written = got["written"]
    assert written == mr.build_event(
        event_id="js-1", seq=50, created_at=NOW, recorded_by="viewer:tester", topology_id=V2,
        line=_line(v2, PILOT), answers=PILOT_WRONG["answers"], verdict="wrong",
        what="the picture is another dimension", evidence=[{"note": "the Checklist row as shown"}])
    folded = mr.fold(v2["lines"], [written], V2)[PILOT]
    assert folded["state"] == "wrong" and folded["by"] == "viewer:tester"


def test_the_builder_writes_the_checklist_and_the_served_log(tmp_path):
    _sign(tmp_path, [PILOT_WRONG])
    assert builder.main(["--data-root", str(tmp_path)]) == 0
    doc = json.loads((tmp_path / mr.SERVED_SUBDIR / mr.CHECKLIST_NAME).read_text(encoding="utf-8"))
    assert doc["schema"] == mr.SCHEMA_CHECKLIST and doc["provenance"]["built_by"] == builder.BUILT_BY
    v2 = [c for c in doc["checklists"] if c["topology"] == V2][0]
    assert v2["counts"] == {"lines": len(v2["lines"]), "signed": 1, "wrong": 1, "needs_jeff": 0}
    served = json.loads((tmp_path / mr.SERVED_SUBDIR / mr.SERVED_LOG_NAME).read_text(encoding="utf-8"))
    assert [e["line"] for e in served["events"]] == [PILOT]


def test_the_builder_notes_two_signoffs_that_carry_one_seq_and_folds_on(tmp_path, capsys):
    # The batch 2 walk's presses, made while a write was in flight, each
    # wrote an event with the same seq; the fold orders them by log position
    # without a word. The builder says so -- a warning, exit 0, no repair.
    named = _sign(tmp_path, [PILOT_WRONG])
    twin = dict(named[0][1], event_id="twin")
    mr.write_events(tmp_path, [("0002_feature_piston_cover_pilot_bore_review.json", twin)])
    capsys.readouterr()
    assert builder.main(["--data-root", str(tmp_path)]) == 0
    notes = [line for line in capsys.readouterr().err.splitlines() if "is carried by" in line]
    assert notes == ["note: seq 1 is carried by 2 sign-offs: 0001_feature_piston_cover_pilot_bore_review.json, "
                     "0002_feature_piston_cover_pilot_bore_review.json"]
    served = json.loads((tmp_path / mr.SERVED_SUBDIR / mr.SERVED_LOG_NAME).read_text(encoding="utf-8"))
    assert [e["event_id"] for e in served["events"]] == [named[0][1]["event_id"], "twin"]
    assert len(list((tmp_path / "inbox" / "model-review").glob("*.json"))) == 2
    # A log with no twin says nothing.
    clean = tmp_path / "clean"
    _sign(clean, [PILOT_WRONG])
    capsys.readouterr()
    assert builder.main(["--data-root", str(clean)]) == 0
    assert "is carried by" not in capsys.readouterr().err


# --------------------------------------------------------------------------- #
# what a sign-off pins beyond value, citation, binding and ends (2026-12-12,  #
# the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement)      #
# --------------------------------------------------------------------------- #

SPAN = "edge:pitch_link_bolt_shank_straight_to_race"
ROLE = "feature:hub_spindle_bore_axis"
OPEN = "edge:hub_boss_to_tan_link_mount_fasteners"
PLAIN = "edge:pitch_link_length"


def _yes(line_id, verdict="checked"):
    answers = {"value_is_the_callout": "yes", "callout_is_this_feature": "yes", "crop_shows_the_callout": "yes"}
    answers["edge_joins_its_features" if line_id.startswith("edge:") else "surface_is_this_feature"] = "yes"
    return {"topology": V2, "line": line_id, "verdict": verdict, "answers": answers,
            "evidence": [{"note": "a scratch sign-off"}]}


def _edit(scratch, element, change):
    doc = json.loads((scratch / V2_FILE.name).read_text(encoding="utf-8"))
    kind, eid = element.split(":", 1)
    target = [x for x in doc["nodes" if kind == "feature" else "edges"] if x["id"] == eid][0]
    change(target)
    (scratch / V2_FILE.name).write_text(json.dumps(doc, indent=2), encoding="utf-8")


def test_a_line_carries_its_rate_its_fit_role_and_its_open_statement(v2):
    span = _line(v2, SPAN)
    assert span["rate"]["characteristic"] == "straightness" and span["rate"]["rate"] == 0.004
    assert span["rate"]["reading"] == "indicator"
    assert span["rate"]["library"] == {"subject": "NAS6403U11D", "field": "shank_straightness_BB"}
    assert (span["rate"]["citation"]["document"], span["rate"]["citation"]["cell"]) == (
        "NAS6403-NAS6420 Rev 4.pdf", "row NAS6403, column BB")
    assert span["snapshot"]["rate"] == span["rate"] and span["required"] == list(mr.RATE_QUESTIONS)
    assert _line(v2, ROLE)["snapshot"]["fit_role"] == "pin"
    assert _line(v2, OPEN)["snapshot"]["open"].startswith("Neither 212966-006 A nor 212966-007 A.1")
    # A line with none of the three has none of them in its snapshot, so the
    # fingerprint it was signed with before 2026-12-12 is the one it has now.
    plain = _line(v2, PLAIN)
    assert set(plain["snapshot"]) == set(mr.SNAPSHOT_FIELDS[:4]) and plain["required"] == []
    assert plain["fingerprint"] == mr.fingerprint({f: plain["snapshot"][f] for f in mr.SNAPSHOT_FIELDS[:4]})


@pytest.mark.parametrize("element, change, field", [
    (SPAN, lambda e: e["per_length"].update(rate=0.005), "rate"),
    (SPAN, lambda e: e["per_length"].update(reading="surface_element"), "rate"),
    (SPAN, lambda e: e["per_length"]["library"].update(subject="NAS6403U12D"), "rate"),
    (SPAN, lambda e: e["per_length"]["source_ref"].update(cell="row NAS6404, column BB"), "rate"),
    (ROLE, lambda n: n.update(fit_role="hole"), "fit_role"),
    (OPEN, lambda e: e.update(open="a scratch statement"), "open"),
])
def test_a_rate_a_fit_role_or_an_open_statement_edited_after_its_signoff_unsigns_the_line(
        tmp_path, element, change, field):
    scratch = tmp_path / "topologies"
    shutil.copytree(TOPOLOGIES, scratch)
    data = tmp_path / "data"
    _sign(data, [_yes(element), _yes(PLAIN)], topologies_dir=scratch)
    before = _lists(scratch, data)[V2]["lines"]
    folded = mr.fold(before, mr.load_events(data), V2)
    assert folded[element]["state"] == "checked" and folded[PLAIN]["state"] == "checked"
    plain_print = _line({"lines": before}, PLAIN)["fingerprint"]

    _edit(scratch, element, change)
    after = _lists(scratch, data)[V2]["lines"]
    folded = mr.fold(after, mr.load_events(data), V2)
    assert folded[element]["state"] == "not_checked" and folded[element]["changed"] == [field]
    # The converse: a line carrying none of them keeps its fingerprint, and its sign-off.
    assert _line({"lines": after}, PLAIN)["fingerprint"] == plain_print
    assert folded[PLAIN]["state"] == "checked"


def test_the_rate_questions_are_asked_of_the_rate(tmp_path):
    for q in mr.RATE_QUESTIONS:
        with pytest.raises(review_model.Refused, match="asked of this line's rate"):
            _sign(tmp_path, [dict(_yes(SPAN), answers=dict(_yes(SPAN)["answers"], **{q: "does_not_apply"}))])
    assert mr.load_events(tmp_path) == []
    # A line with no rate may still answer them n/a.
    shoulder = "feature:piston_cover_end_stop_shoulder"
    _sign(tmp_path, [dict(_yes(shoulder), answers={"value_is_the_callout": "does_not_apply",
                                                   "callout_is_this_feature": "does_not_apply",
                                                   "crop_shows_the_callout": "does_not_apply",
                                                   "surface_is_this_feature": "yes"})])
    assert [e["line"] for e in mr.load_events(tmp_path)] == [shoulder]


_JS_RATE = r"""
const vm = require("vm"), fs = require("fs"), path = require("path");
const repo = process.argv[1];
const box = { console }; box.window = box; box.globalThis = box; vm.createContext(box);
for (const f of ["apps/viewer/vocab.gen.js", "apps/viewer/views/checklist.js"]) {
  vm.runInContext(fs.readFileSync(path.join(repo, f), "utf8"), box, { filename: f });
}
const VA = box.ViewerApp;
VA.fmt = (v) => String(v);  // viewer.js owns the real one; the digits here are as transcribed
const input = JSON.parse(fs.readFileSync(0, "utf8"));
let refused = null;
try {
  VA.buildReviewEvent({ eventId: "js", seq: 1, createdAt: "x", recordedBy: "viewer:t", topologyId: "t",
    line: input.span, answers: input.na, verdict: "checked", evidence: [{ note: "n" }] });
} catch (e) { refused = e.message; }
process.stdout.write(JSON.stringify({ refused,
  words: input.span.questions.map((q) => VA.reviewQuestionWords(input.span, q)),
  plain: input.plain.questions.map((q) => VA.reviewQuestionWords(input.plain, q)),
  rate: VA.reviewRateText(input.span.rate) }));
"""


def test_the_page_refuses_what_the_script_refuses_on_a_rate_and_says_what_is_asked(v2):
    span = _line(v2, SPAN)
    na = dict(_yes(SPAN)["answers"], value_is_the_callout="does_not_apply")
    node = shutil.which("node")
    if not node:
        pytest.fail("node is not on PATH: the page's sign-off cannot be compared")
    out = subprocess.run([node, "-e", _JS_RATE, str(REPO)],
                         input=json.dumps({"span": span, "plain": _line(v2, PLAIN), "na": na}),
                         capture_output=True, text=True, encoding="utf-8", check=True)
    got = json.loads(out.stdout)
    with pytest.raises(ValueError, match="asked of this line's rate"):
        mr.check_signoff(span, na, "checked")
    assert got["refused"] == "the rate's questions are yes or no"
    assert got["words"][0] == "Rate and reading are the table's"
    assert got["words"][2] == "The picture shows that table cell"
    assert got["plain"][0] == "Value and band are the callout's"
    assert got["rate"].startswith("straightness 0.004 per unit length, read by indicator — NAS6403-NAS6420 Rev 4.pdf")


def test_a_whole_sheet_crop_is_the_crop_builders_last_fallback():
    source = (REPO / "scripts" / "build_viewer_crops.py").read_text(encoding="utf-8")
    assert f'"located_by": "{mr.CROP_WHOLE_SHEET}"' in source


def test_a_line_whose_crop_is_the_whole_sheet_says_so():
    from tolerance_stack.topology import load_topology
    t = load_topology(V2_FILE)
    crops = {"by_topology": {V2: {
        "pitch_link_length": {"status": "resolved", "png": "a.png", "located_by": mr.CROP_WHOLE_SHEET},
        "pitch_link_bolt_shank_straight_to_race": {"status": "resolved", "png": "b.png", "located_by": "zone_cell"}}}}
    lines = {line["id"]: line for line in mr.build_lines(t, {t.id: t}, topologies_dir=TOPOLOGIES, crops=crops)}
    assert lines[PLAIN]["crop"] == "a.png" and lines[PLAIN]["crop_whole_sheet"] is True
    assert lines[SPAN]["crop"] == "b.png" and lines[SPAN]["crop_whole_sheet"] is False
    assert lines[ROLE]["crop_whole_sheet"] is False
    # A mark beside the questions, never a fact a sign-off pins.
    assert "crop_whole_sheet" not in lines[PLAIN]["snapshot"]


def test_a_dimension_ref_line_reads_its_stacks_crop():
    """v1's fastener grips take their value from a stack element, and the crop
    builder files that crop under ``by_stack``, not ``by_topology``."""
    from tolerance_stack.topology import load_topology
    v1 = TOPOLOGIES / "topology_vpa_pitch_linkage.json"
    t = load_topology(v1)
    edge = "fastener_grip_u2h"
    ref = {e.id: e.dimension_ref for e in t.edges}[edge]
    stack_id = json.loads((REPO / ref["stack"]).read_text(encoding="utf-8"))["id"]
    resolved = {"status": "resolved", "png": "stack.png", "located_by": "declared_region"}

    def line(crops):
        lines = mr.build_lines(t, {t.id: t}, topologies_dir=TOPOLOGIES, crops=crops)
        return {x["id"]: x for x in lines}[mr.line_id("edge", edge)]

    assert line({"by_stack": {stack_id: {ref["element"]: resolved}}})["crop"] == "stack.png"
    # An unresolved stack crop is no crop, and the topology's own wins where it has one.
    assert line({"by_stack": {stack_id: {ref["element"]: {"status": "unresolvable", "png": None}}}})["crop"] is None
    assert line(None)["crop"] is None
    both = {"by_stack": {stack_id: {ref["element"]: resolved}},
            "by_topology": {t.id: {edge: dict(resolved, png="own.png")}}}
    assert line(both)["crop"] == "own.png"


@pytest.mark.parametrize("note, held", [
    # The 2026-12-11 case: a note saying NAS8703's sheet was absent ten days after it arrived.
    ("Open. NAS8703's table is not in data/inbox/specs/.", [("NAS8703", "NAS8702-8716.pdf")]),
    ("The modelled hub is 214373-002, whose sheet is in neither inbox; -003 is the nearest dash in hand.", []),
    ("INSTALL PER JPS00078, SHRINK FIT.' The hub 214373-002 is in neither inbox.", []),
    ("214723-002's sheet is not in the inbox.", [("214723-002", "214723-002-A.pdf")]),
    ("215735 is not in data/inbox/drawings/.", [("215735", "215735-A.pdf")]),
    ("NAS1125 is not in data/inbox.", [("NAS1125", "NAS1121 THRU 1128_REV_14.pdf")]),
    ("NAS1153 is cited. ISO-2768-mK's table is not in data/inbox/specs/.", []),
])
def test_a_note_that_says_a_held_sheet_is_missing_is_marked(note, held):
    names = ["NAS8702-8716.pdf", "214723-002-A.pdf", "215735-A.pdf", "NAS1121 THRU 1128_REV_14.pdf",
             "NAS1151- NAS1158.PDF", "[PRELIM] 214373-003 A.1 HUB.pdf", "JPS00078 Installation.pdf"]
    got = mr.sheets_in_hand({"note": note, "dimension": {"source_ref": {"note": "unrelated"}}}, names)
    assert [(h["document"], h["file"]) for h in got] == held


def test_the_inboxes_a_note_is_checked_against(tmp_path):
    (tmp_path / "inbox" / "specs").mkdir(parents=True)
    (tmp_path / "inbox" / "specs" / "NAS8702-8716.pdf").write_bytes(b"")
    dc = tmp_path / "dc"
    (dc / "data" / "inbox" / "drawings").mkdir(parents=True)
    (dc / "data" / "inbox" / "drawings" / "214723-002-A.pdf").write_bytes(b"")
    assert mr.inbox_names(mr.inbox_dirs(tmp_path, dc)) == ["NAS8702-8716.pdf", "214723-002-A.pdf"]
