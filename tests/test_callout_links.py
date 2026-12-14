"""Links from a model value to drawing-checker's parsed callout (2026-12-10).

``tolerance_stack/callout_links.py`` and ``scripts/propose_callout_links.py``.
Most of this file runs on an index **synthesized from the tracked topology**:
each linked value's callout is written with the value its hand reading has,
under the id and run its ``source_ref`` names -- exactly what drawing-checker's
index holds for 212966-006 today (the ``[real]`` checks at the bottom say so
against the real one, and skip where it is not on disk). Editing one callout in
that copy is how a new export is simulated without writing a byte into
drawing-checker.
"""

from __future__ import annotations

import copy
import dataclasses
import json
import shutil
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_topology_projection as btp  # noqa: E402
import propose_callout_links as pcl  # noqa: E402
from tolerance_stack import callout_links as cl  # noqa: E402
from tolerance_stack.stack import SourceRef  # noqa: E402
from tolerance_stack.topology import load_topology  # noqa: E402

TOPOLOGIES = REPO_ROOT / "docs" / "topologies"
V2 = TOPOLOGIES / "topology_vpa_end_stop_v2.json"
HUB = "212966-006"
STUDY = "vpa_end_stop_v2_blade_bores_to_tan_link_mount_face"
NEW_RUN = "20261231_120000_212966-006-B"
REAL_LOG = REPO_ROOT / "data" / cl.EVENTS_SUBDIR


# --------------------------------------------------------------------------- #
# a synthesized index                                                          #
# --------------------------------------------------------------------------- #


def _is_zone(band: cl.Band) -> bool:
    return band.nominal == 0 and round(band.min + band.max, 9) == 0 and band.max > 0


def synth_callout(ref, band: cl.Band, callout_id: str, run_id: str) -> dict:
    """A callout drawing-checker would have parsed for this hand reading."""
    boxes = cl.cited_boxes(dataclasses.asdict(ref))
    seen = {"run_id": run_id, "version": "v1", "revision": "A", "page": ref.sheet,
            "view": ref.view, "bbox": list(boxes[0]) if boxes else [0, 0, 1, 1],
            "key": f"gdt:{ref.sheet}:{callout_id}"}
    if _is_zone(band):
        width = round(band.max - band.min, 9)
        parsed = {"characteristic": "position", "composite": False, "outcome": "read",
                  "segments": [{"symbol": "position", "tol_value": width, "datums": []}]}
        # The frame as the citation prints it, so the form agrees.
        cited = ref.callout or ""
        frame_text = cited.split(" with ", 1)[1].split(",")[0] if " with " in cited else cited
        kind, text = "frame", frame_text
    else:
        parsed = {"nominal": band.nominal, "diameter": "Ø" in (ref.callout or "").split(" with ")[0],
                  "count": None, "tolerance": {"type": "limits",
                                               "plus": round(band.max - band.nominal, 9),
                                               "minus": round(band.min - band.nominal, 9),
                                               "sym": None}}
        kind, text = "dim", f"{band.nominal:g} {band.min:g}..{band.max:g}"
    return {"id": callout_id, "kind": kind, "raw": text, "text": text, "parsed": parsed,
            "seen": seen, "status": "live",
            "confidence": {"state": "first", "score": None, "reasons": []},
            "history": [{**seen, "text": text, "state": "first", "score": None}]}


def synth_index(directory: Path, topology_path: Path = V2) -> Path:
    """One index file per drawing, a callout per linked value of the model."""
    topology = load_topology(topology_path)
    containers: dict = {}
    for owner, value_id, dim in cl.drawing_values(topology):
        ref = dim.source_ref
        if not ref.element_id:
            continue
        number = cl.drawing_number(ref.document)
        doc = containers.setdefault(number, {
            "schema": cl.INDEX_SCHEMA, "container_id": f"dc_test_{number}",
            "drawing": f"{number} — TEST", "callouts": []})
        if any(c["id"] == ref.element_id for c in doc["callouts"]):
            continue
        doc["callouts"].append(synth_callout(ref, cl.band_of(dim), ref.element_id, ref.run_id))
    directory.mkdir(parents=True, exist_ok=True)
    for number, doc in containers.items():
        (directory / f"{doc['container_id']}.json").write_text(
            json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    return directory


def edit_callout(directory: Path, callout_id: str, fn) -> None:
    for path in directory.glob("*.json"):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for callout in doc["callouts"]:
            if callout["id"] == callout_id:
                fn(callout)
                path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
                return
    raise KeyError(callout_id)


def new_export(callout, nominal=None, state="carried", status="live"):
    """The callout carried to a newer export, re-read at ``nominal``."""
    if nominal is not None:
        callout["parsed"]["nominal"] = nominal
        callout["text"] = f"{nominal:g} new"
    callout["seen"] = {**callout["seen"], "run_id": NEW_RUN, "version": "v2"}
    callout["confidence"]["state"] = state
    callout["status"] = status
    callout["history"].append({**callout["seen"], "text": callout["text"], "state": state})


def hub_id(value_id: str, owner: str = "edge") -> str:
    topology = load_topology(V2)
    for o, v, dim in cl.drawing_values(topology):
        if (o, v) == (owner, value_id):
            return dim.source_ref.element_id
    raise KeyError(value_id)


def build(tmp_path, index_dir, events_dir=None):
    return btp.build(TOPOLOGIES, provenance={"built_at": "test"},
                     callout_index_dir=index_dir, callout_events_dir=events_dir)


def v2(projection):
    return next(t for t in projection["topologies"] if t["id"] == "vpa_end_stop_v2")


def study_of(projection, study_id=STUDY):
    return next(s for s in v2(projection)["studies"] if s["id"] == study_id)


def edge_of(projection, edge_id):
    return next(e for e in v2(projection)["edges"] if e["id"] == edge_id)


# --------------------------------------------------------------------------- #
# the readings                                                                 #
# --------------------------------------------------------------------------- #


def test_a_symmetric_size_reads_nominal_plus_or_minus_its_band():
    callout = {"kind": "dim", "parsed": {"nominal": 202.14, "tolerance": {
        "type": "symmetric", "sym": 0.015, "plus": 0.015, "minus": 0.015}}}
    assert cl.reading_band(callout, cl.SIZE).agrees(cl.Band(202.14, 202.125, 202.155))


def test_a_limits_size_reads_its_signed_deviations_whichever_way_they_are_printed():
    # drawing-checker writes `+0/-0.05` as plus 0.0, minus -0.05 (signed).
    callout = {"kind": "dim", "parsed": {"nominal": 215.9, "tolerance": {
        "type": "limits", "plus": 0.0, "minus": -0.05, "sym": None}}}
    assert cl.reading_band(callout, cl.SIZE).agrees(cl.Band(215.9, 215.85, 215.9))
    callout["parsed"]["tolerance"].update(plus=0.015, minus=0.0)
    assert cl.reading_band(callout, cl.SIZE).agrees(cl.Band(215.9, 215.9, 215.915))


def test_a_size_with_no_band_and_a_frame_read_as_a_size_give_nothing():
    bare = {"kind": "dim", "parsed": {"nominal": 61.4, "tolerance": {"type": "none"}}}
    assert cl.reading_band(bare, cl.SIZE) is None
    frame = {"kind": "frame", "parsed": {"segments": [{"tol_value": 0.1}]}}
    assert cl.reading_band(frame, cl.SIZE) is None
    assert cl.reading_band(bare, cl.HALF_ZONE) is None


def test_a_frame_segment_reads_half_its_zone_about_zero_and_a_composite_picks_its_segment():
    frame = {"kind": "frame", "parsed": {"segments": [{"tol_value": 0.3}, {"tol_value": 0.1}]}}
    assert cl.reading_band(frame, cl.HALF_ZONE).agrees(cl.Band(0, -0.15, 0.15))
    assert cl.reading_band(frame, cl.HALF_ZONE, 1).agrees(cl.Band(0, -0.05, 0.05))
    assert cl.reading_band(frame, cl.HALF_ZONE, 2) is None


# --------------------------------------------------------------------------- #
# events and the fold                                                          #
# --------------------------------------------------------------------------- #


def _proposal(value_id, confidence, ts, callout_id="co_aaaaaaaaaaaa"):
    return cl.new_event("agent", "proposed", "m", "edge", value_id, ts=ts,
                        confidence=confidence, reasons=[],
                        callout={"id": callout_id, "run_id": "r1"}, reading=cl.SIZE)


def test_a_high_proposal_stands_and_a_low_one_waits_on_jeff():
    folded = cl.fold([_proposal("a", "high", "2026-01-01"), _proposal("b", "low", "2026-01-01")])
    assert folded[("m", "edge", "a")].state == cl.LINKED
    assert folded[("m", "edge", "a")].callout_id == "co_aaaaaaaaaaaa"
    assert folded[("m", "edge", "b")].state == cl.WAITS
    assert folded[("m", "edge", "b")].callout_id is None


def test_jeffs_word_wins_and_no_later_proposal_overrides_it():
    reject = cl.new_event(cl.JEFF, "rejected", "m", "edge", "a", ts="2026-01-02")
    later = _proposal("a", "high", "2026-01-03")
    folded = cl.fold([_proposal("a", "high", "2026-01-01"), reject, later])
    assert folded[("m", "edge", "a")].state == cl.HAND_READING
    assert folded[("m", "edge", "a")].by_jeff
    link = cl.new_event(cl.JEFF, "linked", "m", "edge", "b", ts="2026-01-02",
                        callout={"id": "co_bbbbbbbbbbbb", "run_id": "r1"}, reading=cl.SIZE)
    folded = cl.fold([_proposal("b", "low", "2026-01-01"), link])
    assert folded[("m", "edge", "b")].callout_id == "co_bbbbbbbbbbbb"


def test_an_agent_can_never_link_or_reject_and_a_link_names_a_real_callout_id():
    with pytest.raises(cl.CalloutLinkError, match="only Jeff"):
        cl.new_event("agent", "rejected", "m", "edge", "a")
    with pytest.raises(cl.CalloutLinkError, match="co_<12 hex>"):
        cl.new_event(cl.JEFF, "linked", "m", "edge", "a", callout={"id": "gdt:1:dim:0"},
                     reading=cl.SIZE)
    with pytest.raises(cl.CalloutLinkError, match="confidence"):
        cl.new_event("agent", "proposed", "m", "edge", "a", callout={"id": "co_aaaaaaaaaaaa"},
                     reading=cl.SIZE, confidence="certain")


def test_the_log_is_append_only(tmp_path):
    event = _proposal("a", "high", "2026-01-01T00:00:00+00:00")
    cl.write_event(tmp_path, event)
    with pytest.raises(cl.CalloutLinkError, match="never overwritten"):
        cl.write_event(tmp_path, event)
    assert cl.load_events(tmp_path) == [event]


def test_a_citation_names_a_parsed_callout_by_its_id_on_the_run_it_was_linked_on():
    export = {"status": "unestablished", "why": "test"}
    ok = SourceRef(kind="drawing", document="x", export=None,
                   element_id="co_0123456789ab", run_id="20261001_181931_x")
    assert ok.element_id == "co_0123456789ab"
    with pytest.raises(ValueError, match="co_<12 hex>"):
        SourceRef(kind="drawing", element_id="gdt:3:dim:4", run_id="r")
    with pytest.raises(ValueError, match="names no run_id"):
        SourceRef(kind="drawing", element_id="co_0123456789ab")
    with pytest.raises(ValueError, match="kind 'spec'"):
        SourceRef(kind="spec", element_id="co_0123456789ab", run_id="r")
    with pytest.raises(ValueError, match="co_<12 hex>"):
        SourceRef(kind="drawing", run_id="r")
    assert export  # the export block is a sibling: a link never replaces it


# --------------------------------------------------------------------------- #
# the evidence                                                                 #
# --------------------------------------------------------------------------- #


def _hub_value(value_id, owner="edge"):
    for o, v, dim in cl.drawing_values(load_topology(V2)):
        if (o, v) == (owner, value_id):
            return dim
    raise KeyError(value_id)


def test_a_callout_with_the_value_the_box_the_view_and_the_form_is_proposed_high(tmp_path):
    index = cl.CalloutIndex.load(synth_index(tmp_path / "index"))
    dim = _hub_value("hub_top_flange_to_top_deck")
    proposal = cl.propose(dataclasses.asdict(dim.source_ref), cl.band_of(dim), index)
    assert proposal.confidence == "high" and proposal.reasons == ()
    assert proposal.candidate.callout["id"] == dim.source_ref.element_id


def test_a_callout_the_parser_puts_in_another_view_waits_and_says_why(tmp_path):
    directory = synth_index(tmp_path / "index")
    dim = _hub_value("hub_tan_link_mount_seat_to_top_deck")
    edit_callout(directory, dim.source_ref.element_id,
                 lambda c: c["seen"].update(view="VIEW-3"))
    proposal = cl.propose(dataclasses.asdict(dim.source_ref), cl.band_of(dim),
                          cl.CalloutIndex.load(directory))
    assert proposal.confidence == "low"
    assert proposal.reasons == ("the parser names another view",)


def test_two_callouts_that_both_fit_are_rivals_and_neither_stands(tmp_path):
    directory = synth_index(tmp_path / "index")
    dim = _hub_value("hub_top_flange_to_top_deck")

    def twin(doc_path):
        doc = json.loads(doc_path.read_text(encoding="utf-8"))
        original = next(c for c in doc["callouts"] if c["id"] == dim.source_ref.element_id)
        copy_ = copy.deepcopy(original)
        copy_["id"] = "co_ffffffffffff"
        doc["callouts"].append(copy_)
        doc_path.write_text(json.dumps(doc), encoding="utf-8")
    twin(next(directory.glob("*212966-006*.json")))
    proposal = cl.propose(dataclasses.asdict(dim.source_ref), cl.band_of(dim),
                          cl.CalloutIndex.load(directory))
    assert proposal.confidence == "low" and proposal.rivals == 1


def test_view_and_form_agreement():
    assert cl.view_agrees("DETAIL F (5 PLACES)", "DETAIL F / DETAIL G / DETAIL H")
    assert not cl.view_agrees("DETAIL AA (SCALE 4:1)", "VIEW-3")
    frame = {"kind": "frame", "text": "⌖ ⌀0.1Ⓛ A B C", "parsed": {}}
    assert cl.form_agrees("Ø 92.030 0.000/-0.022 (CC) with ⌖ Ø0.10Ⓛ A B C, datum D",
                          frame, cl.HALF_ZONE, 0)
    assert not cl.form_agrees("Ø 92.030 with ⌖ Ø0.10Ⓜ A B C", frame, cl.HALF_ZONE, 0)
    dim = {"kind": "dim", "parsed": {"diameter": True, "count": 5}}
    assert cl.form_agrees("5X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B C", dim, cl.SIZE, None)
    assert not cl.form_agrees("Ø 7.950 +0.015/0.000", dim, cl.SIZE, None)


# --------------------------------------------------------------------------- #
# resolution: the model reads a linked value from its callout                  #
# --------------------------------------------------------------------------- #


#: The hub's values entered after its thirteen were linked (2026-12-12, handoff
#: the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered): hand
#: readings until scripts/propose_callout_links.py links them.
HUB_HAND_READINGS = {
    "hub_blade1_outboard_to_inboard_bearing_shoulder", "hub_blade1_outboard_bearing_bore_to_shoulder",
    "hub_blade1_inboard_bearing_bore_to_shoulder",
}


def test_the_hubs_thirteen_values_are_linked_and_their_study_folds_the_same(tmp_path):
    projection = build(tmp_path, synth_index(tmp_path / "index"))
    links = v2(projection)["callout_links"]
    hub = [e["link"] for e in v2(projection)["edges"]
           if e["link"] and cl.drawing_number(e["link"]["document"]) == HUB
           and e["id"] not in HUB_HAND_READINGS]
    assert {e["id"] for e in v2(projection)["edges"] if e["id"] in HUB_HAND_READINGS
            and e["link"]["state"] == cl.HAND_READING} == HUB_HAND_READINGS
    hub += [n["size_link"] for n in v2(projection)["nodes"]
            if n["size_link"] and cl.drawing_number(n["size_link"]["document"]) == HUB]
    assert len(hub) == 13 and all(r["state"] == cl.LINKED for r in hub)
    assert all(r["value_from"] == cl.LINKED and not r["disagrees"] for r in hub)
    assert links["disagreements"] == [] and links["since_export"] == []
    study = study_of(projection)
    assert study["link_counts"] == {cl.LINKED: 4, cl.HAND_READING: 0, cl.WAITS: 0}
    assert study["result"]["nominal"] == pytest.approx(109.3)
    assert study["result"]["worst_case_half"] == pytest.approx(0.25)
    # A parsed value equal to the hand reading leaves the transcribed numbers
    # verbatim: 103.35 + 0.1 is 103.44999999999999 in floating point.
    assert edge_of(projection, "hub_main_bearing_seat_face_to_top_bearing_flange")[
        "dimension"]["max"] == 103.45


def test_without_an_index_a_linked_value_keeps_its_hand_reading(tmp_path):
    projection = build(tmp_path, None)
    row = edge_of(projection, "hub_top_flange_to_top_deck")["link"]
    assert row["state"] == cl.LINKED and row["value_from"] == cl.HAND_READING
    assert row["change"] is None and row["callout"] is None
    assert v2(projection)["callout_links"]["index"]["available"] is False


def test_every_drawing_cited_value_is_one_of_three_and_nothing_else_carries_a_link(tmp_path):
    projection = build(tmp_path, synth_index(tmp_path / "index"))
    for topology in projection["topologies"]:
        for edge in topology["edges"]:
            ref = (edge["dimension"] or {}).get("source_ref") or {}
            assert (edge["link"] is not None) == (ref.get("kind") == "drawing"), edge["id"]
            if edge["link"]:
                assert edge["link"]["state"] in cl.LINK_STATES
        counts = topology["callout_links"]["counts"]
        drawn = sum(1 for e in topology["edges"] if e["link"]) + \
            sum(1 for n in topology["nodes"] if n["size_link"])
        assert sum(counts.values()) == drawn


def test_a_new_export_changes_the_model_and_lists_what_changed(tmp_path):
    """Deliverable 6, on a copy of the index: the 18.00 ±0.05 is re-exported
    as 18.10 ±0.05. The study folds 18.10, the edge's value is 18.10, the hand
    reading stays 18.00 in the citation, and the change is listed old and new."""
    directory = synth_index(tmp_path / "index")
    before = build(tmp_path, directory)
    edit_callout(directory, hub_id("hub_top_flange_to_top_deck"),
                 lambda c: new_export(c, nominal=18.1))
    after = build(tmp_path, directory)

    assert study_of(after)["result"]["nominal"] == pytest.approx(
        study_of(before)["result"]["nominal"] + 0.1)
    edge = edge_of(after, "hub_top_flange_to_top_deck")
    assert edge["dimension"]["nominal"] == pytest.approx(18.1)
    assert edge["dimension"]["min"] == pytest.approx(18.05)
    assert edge["dimension"]["source_ref"]["note"].startswith("212966-006 sheet 3")
    row = edge["link"]
    assert row["change"] == cl.VALUE_CHANGED and row["value_from"] == cl.LINKED
    assert row["change_from"]["nominal"] == pytest.approx(18.0)
    assert row["parsed"]["nominal"] == pytest.approx(18.1)
    assert row["hand"]["nominal"] == pytest.approx(18.0)
    assert not row["disagrees"]
    assert [r["id"] for r in v2(after)["callout_links"]["since_export"]] == \
        ["hub_top_flange_to_top_deck"]


def test_a_carry_that_needs_a_look_and_a_callout_that_is_gone_keep_the_value_and_say_so(tmp_path):
    directory = synth_index(tmp_path / "index")
    edit_callout(directory, hub_id("hub_top_flange_to_top_deck"),
                 lambda c: new_export(c, nominal=18.2, state="look"))
    edit_callout(directory, hub_id("hub_main_bearing_seat_face_to_top_bearing_flange"),
                 lambda c: new_export(c, status="retired"))
    projection = build(tmp_path, directory)
    look = edge_of(projection, "hub_top_flange_to_top_deck")
    assert look["link"]["change"] == cl.NEEDS_A_LOOK
    assert look["dimension"]["nominal"] == pytest.approx(18.0)
    gone = edge_of(projection, "hub_main_bearing_seat_face_to_top_bearing_flange")
    assert gone["link"]["change"] == cl.CALLOUT_GONE
    assert gone["dimension"]["nominal"] == pytest.approx(103.35)
    assert study_of(projection)["result"]["nominal"] == pytest.approx(109.3)


def test_a_callout_parsed_with_no_band_is_no_disagreement(tmp_path):
    directory = synth_index(tmp_path / "index")
    edit_callout(directory, hub_id("hub_top_flange_to_top_deck"),
                 lambda c: c["parsed"].update(tolerance={"type": "none"}))
    projection = build(tmp_path, directory)
    row = edge_of(projection, "hub_top_flange_to_top_deck")["link"]
    assert not row["disagrees"] and row["parsed"] is None
    assert row["value_from"] == cl.HAND_READING
    assert v2(projection)["callout_links"]["disagreements"] == []


def test_a_callout_that_disagrees_with_the_hand_reading_leaves_the_hand_reading_standing(tmp_path):
    """Jeff has not ruled which wins: the hand reading stands and the value is
    listed for him with both numbers."""
    directory = synth_index(tmp_path / "index")
    edit_callout(directory, hub_id("hub_tan_link_mount_seat_to_top_deck"),
                 lambda c: c["parsed"].update(nominal=12.5))
    projection = build(tmp_path, directory)
    edge = edge_of(projection, "hub_tan_link_mount_seat_to_top_deck")
    assert edge["link"]["disagrees"] and edge["link"]["value_from"] == cl.HAND_READING
    assert edge["dimension"]["nominal"] == pytest.approx(12.05)
    assert edge["link"]["linked_on"]["nominal"] == pytest.approx(12.5)
    assert [r["id"] for r in v2(projection)["callout_links"]["disagreements"]] == \
        ["hub_tan_link_mount_seat_to_top_deck"]
    assert study_of(projection)["result"]["nominal"] == pytest.approx(109.3)


# --------------------------------------------------------------------------- #
# the script, through main([...])                                              #
# --------------------------------------------------------------------------- #


@pytest.fixture
def workspace(tmp_path):
    """A copy of the topologies with every link cleared, an empty log, and the
    synthesized index -- built from the tracked links before clearing them."""
    index_dir = synth_index(tmp_path / "index")
    topologies = tmp_path / "topologies"
    topologies.mkdir()
    raw = json.loads(V2.read_text(encoding="utf-8"))

    def clear(o):
        if isinstance(o, dict):
            if isinstance(o.get("source_ref"), dict):
                o["source_ref"].pop("element_id", None)
                o["source_ref"].pop("run_id", None)
            for v in o.values():
                clear(v)
        elif isinstance(o, list):
            for v in o:
                clear(v)
    clear(raw)
    (topologies / V2.name).write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n",
                                      encoding="utf-8")
    data = tmp_path / "data"
    args = ["--topologies-dir", str(topologies), "--data-root", str(data),
            "--callout-index", str(index_dir)]
    return {"args": args, "topology": topologies / V2.name, "events": data / cl.EVENTS_SUBDIR,
            "index": index_dir}


def _ref(path, owner, value_id):
    raw = json.loads(path.read_text(encoding="utf-8"))
    return pcl._value_dimension(raw, owner, value_id)["source_ref"]


def test_propose_writes_an_event_per_value_and_the_fold_into_the_topology(workspace, capsys):
    assert pcl.main(["propose", "--drawing", HUB] + workspace["args"]) == 0
    assert len(cl.load_events(workspace["events"])) == 13
    ref = _ref(workspace["topology"], "edge", "hub_top_flange_to_top_deck")
    assert ref["element_id"] == hub_id("hub_top_flange_to_top_deck")
    assert ref["run_id"] == "20261001_181931_212966-006-A"
    assert "13 citation(s) written" in capsys.readouterr().out
    # Idempotent: the same evidence proposes nothing new.
    assert pcl.main(["propose", "--drawing", HUB] + workspace["args"]) == 0
    assert len(cl.load_events(workspace["events"])) == 13


def test_jeffs_reject_clears_the_link_and_a_later_propose_leaves_it_alone(workspace, capsys):
    pcl.main(["propose", "--drawing", HUB] + workspace["args"])
    assert pcl.main(["reject", "--value", "edge:hub_top_flange_to_top_deck"]
                    + workspace["args"]) == 0
    ref = _ref(workspace["topology"], "edge", "hub_top_flange_to_top_deck")
    assert ref["element_id"] is None and ref["run_id"] is None
    pcl.main(["propose", "--drawing", HUB] + workspace["args"])
    assert "Jeff has said: hand reading" in capsys.readouterr().out
    assert _ref(workspace["topology"], "edge", "hub_top_flange_to_top_deck")["element_id"] is None


def test_a_low_proposal_waits_until_jeff_accepts_it(workspace):
    edit_callout(workspace["index"], hub_id("hub_tan_link_mount_seat_to_top_deck"),
                 lambda c: c["seen"].update(view="VIEW-3"))
    pcl.main(["propose", "--drawing", HUB] + workspace["args"])
    ref = _ref(workspace["topology"], "edge", "hub_tan_link_mount_seat_to_top_deck")
    assert ref.get("element_id") is None
    report = cl.resolve(load_topology(workspace["topology"]),
                        cl.CalloutIndex.load(workspace["index"]),
                        cl.load_events(workspace["events"]))
    row = report["values"]["edge:hub_tan_link_mount_seat_to_top_deck"]
    assert row["state"] == cl.WAITS
    assert row["proposal"]["reasons"] == ["the parser names another view"]
    assert pcl.main(["accept", "--value", "edge:hub_tan_link_mount_seat_to_top_deck"]
                    + workspace["args"]) == 0
    ref = _ref(workspace["topology"], "edge", "hub_tan_link_mount_seat_to_top_deck")
    assert ref["element_id"] == hub_id("hub_tan_link_mount_seat_to_top_deck")


def test_an_agent_that_looked_links_at_high_but_never_a_disagreeing_value(workspace):
    callout_id = hub_id("hub_tan_link_mount_seat_to_top_deck")
    edit_callout(workspace["index"], callout_id, lambda c: c["seen"].update(view="VIEW-3"))
    assert pcl.main(["look", "--value", "edge:hub_tan_link_mount_seat_to_top_deck",
                     "--callout", callout_id, "--saw", "DETAIL AA on the sheet"]
                    + workspace["args"]) == 0
    event = cl.load_events(workspace["events"])[-1]
    assert event["confidence"] == "high" and event["looked"] == "DETAIL AA on the sheet"
    assert event["evidence"] == {"value": True, "box": True, "view": False, "form": True}
    # A later propose grades the same callout low again; the look settled it,
    # so nothing is written and the link stands.
    pcl.main(["propose", "--drawing", HUB] + workspace["args"])
    assert [e for e in cl.load_events(workspace["events"])
            if e["value"]["id"] == "hub_tan_link_mount_seat_to_top_deck"] == [event]
    ref = _ref(workspace["topology"], "edge", "hub_tan_link_mount_seat_to_top_deck")
    assert ref["element_id"] == callout_id
    other = hub_id("hub_top_flange_to_top_deck")
    with pytest.raises(SystemExit, match="cannot make a link that disagrees stand"):
        pcl.main(["look", "--value", "edge:hub_tan_link_mount_seat_to_top_deck",
                  "--callout", other, "--saw", "x"] + workspace["args"])


# --------------------------------------------------------------------------- #
# [real]: the tracked links against drawing-checker's index and this log       #
# --------------------------------------------------------------------------- #


def _real_index():
    index = cl.CalloutIndex.load(cl.DEFAULT_INDEX_DIR)
    if not index.available:
        pytest.skip(f"[real] drawing-checker's callout index is not at {cl.DEFAULT_INDEX_DIR}")
    return index


def _linked_refs():
    for path in sorted(TOPOLOGIES.glob("topology_*.json")):
        for owner, value_id, dim in cl.drawing_values(load_topology(path)):
            if dim.source_ref.element_id:
                yield path, owner, value_id, dim


def test_real_every_element_id_is_a_callout_in_drawing_checkers_index_on_its_run():
    """Null is a hand reading; set is an id drawing-checker's index holds, seen
    on the run the link names, on the drawing the citation names."""
    index = _real_index()
    refs = list(_linked_refs())
    assert refs, "no value is linked -- the slice's links are gone from the topology"
    for path, owner, value_id, dim in refs:
        ref = dim.source_ref
        hit = index.callout(ref.element_id)
        assert hit is not None, f"{path.name} {owner}:{value_id}: {ref.element_id} not in the index"
        container, callout = hit
        assert cl.drawing_number(container["drawing"].split(" ")[0]) == \
            cl.drawing_number(ref.document)
        assert cl.history_at(callout, ref.run_id) is not None, (value_id, ref.run_id)


def test_real_the_hubs_parsed_values_are_its_hand_readings():
    """At the export each link was made on, the parse is the hand reading.

    Never "nothing changed since": a real second export of 212966-006 is the
    event the page lists as a state, and must not redden this tier."""
    index = _real_index()
    report = cl.resolve(load_topology(V2), index, [])
    hub = {k: r for k, r in report["values"].items() if cl.drawing_number(r["document"]) == HUB
           and r["id"] not in HUB_HAND_READINGS}
    assert len(hub) == 13
    assert [k for k, r in hub.items() if r["state"] != cl.LINKED] == []
    assert [k for k, r in hub.items() if r["disagrees"]] == []


def test_real_the_topologys_links_are_the_fold_of_the_log():
    if not REAL_LOG.is_dir():
        pytest.skip(f"[real] no callout-link log at {REAL_LOG}")
    folded = cl.fold(cl.load_events(REAL_LOG))
    for path in sorted(TOPOLOGIES.glob("topology_*.json")):
        topology = load_topology(path)
        for owner, value_id, dim in cl.drawing_values(topology):
            log = folded.get((topology.id, owner, value_id))
            if log is None:
                assert dim.source_ref.element_id is None, (
                    f"{owner}:{value_id} is linked in {path.name} and the log never "
                    f"says so -- scripts/propose_callout_links.py is the one writer")
                continue
            assert dim.source_ref.element_id == log.callout_id, (owner, value_id)
