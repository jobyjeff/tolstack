"""Link a model's drawing-cited values to drawing-checker's parsed callouts.

The one writer of ``data/inbox/callout-links/`` and of ``source_ref.element_id``
/ ``run_id`` in a topology file (``tolerance_stack/callout_links.py`` says why
both exist and how they fold). Every verb that writes an event then writes the
fold into the topology file, so the two never drift apart past one command.

Verbs::

    propose --drawing 212966-006         an agent's proposal for every value the
                                         model cites to that drawing, graded by
                                         the evidence (high stands, low waits)
    look --value edge:<id> --callout co_<12 hex> --saw "<what you saw>"
                                         an agent that looked at the crop and the
                                         callout proposes at high; refused when the
                                         parsed value is not the hand reading
    accept --value edge:<id>             Jeff: the open proposal is right
    link --value edge:<id> --callout co_<12 hex> [--reading ...] [--segment N]
                                         Jeff: this callout, whatever the evidence
    reject --value edge:<id>             Jeff: no link; the hand reading stands
    table [--drawing 212966-006]         every drawing-cited value's state

``accept``, ``link`` and ``reject`` are Jeff's and record ``actor: jeff``; an
agent never runs them. ``--value`` is ``node:<node id>`` (a node's own size) or
``edge:<edge id>``. From a worktree pass ``--data-root C:\\workspace\\tolstack\\data``:
the log lives in the main checkout's ``data/``.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tolerance_stack import callout_links as cl  # noqa: E402
from tolerance_stack.feature_identity import PROPOSAL_CONFIDENCES  # noqa: E402
from tolerance_stack.topology import load_topology  # noqa: E402

TOPOLOGIES_DIR = REPO_ROOT / "docs" / "topologies"
DEFAULT_TOPOLOGY = "vpa_end_stop_v2"


def topology_path(topologies_dir: Path, topology_id: str) -> Path:
    return topologies_dir / f"topology_{topology_id}.json"


def _value_dimension(raw: Dict[str, Any], owner: str, value_id: str) -> Optional[Dict[str, Any]]:
    table = raw.get("nodes" if owner == "node" else "edges") or []
    for item in table:
        if item.get("id") == value_id:
            return item.get("size") if owner == "node" else item.get("dimension")
    return None


def sync_topology(path: Path, topology_id: str, events: Sequence[Dict[str, Any]]) -> List[str]:
    """Write the fold's ``element_id``/``run_id`` into the topology file for
    every value the log names. Returns the values whose fields changed."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    changed = []
    for (tid, owner, value_id), folded in cl.fold(events).items():
        if tid != topology_id:
            continue
        dimension = _value_dimension(raw, owner, value_id)
        if dimension is None or not dimension.get("source_ref"):
            raise cl.CalloutLinkError(f"{topology_id} has no cited {owner} {value_id!r}")
        ref = dimension["source_ref"]
        if folded.state == cl.LINKED:
            want = (folded.event["callout"]["id"], folded.event["callout"]["run_id"])
        else:
            want = (None, None)
        if (ref.get("element_id"), ref.get("run_id")) != want:
            ref["element_id"], ref["run_id"] = want
            changed.append(f"{owner}:{value_id}")
    if changed:
        path.write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return changed


def parse_value(text: str) -> tuple:
    owner, _, value_id = text.partition(":")
    if owner not in cl.VALUE_OWNERS or not value_id:
        raise SystemExit(f"--value is node:<id> or edge:<id>, got {text!r}")
    return owner, value_id


def drawing_values(topology: Any, drawing: Optional[str] = None):
    want = cl.drawing_number(drawing) if drawing else None
    for owner, value_id, dimension in cl.drawing_values(topology):
        if want is None or cl.drawing_number(dimension.source_ref.document) == want:
            yield owner, value_id, dimension


def find_value(topology: Any, owner: str, value_id: str):
    for o, v, dimension in cl.drawing_values(topology):
        if (o, v) == (owner, value_id):
            return dimension
    raise SystemExit(f"{topology.id} cites no drawing for {owner}:{value_id}")


def evidence_fields(candidate: cl.Candidate, hand: cl.Band) -> Dict[str, Any]:
    return {
        "callout": cl.callout_block(candidate.container_id, candidate.callout),
        "reading": candidate.reading,
        "segment": candidate.segment,
        "evidence": {"value": candidate.value, "box": candidate.box,
                     "view": candidate.view, "form": candidate.form},
        "parsed": candidate.band.as_dict() if candidate.band else None,
        "hand": hand.as_dict(),
    }


def same_proposal(event: Optional[Dict[str, Any]], fields: Dict[str, Any], confidence: str) -> bool:
    # A look settled this callout: the evidence grading it low again is not news.
    return bool(event) and event["action"] == "proposed" \
        and event["callout"]["id"] == fields["callout"]["id"] \
        and event.get("reading") == fields["reading"] \
        and event.get("segment") == fields["segment"] \
        and (event.get("confidence") == confidence or bool(event.get("looked")))


def cmd_propose(args, topology, index, events, events_dir) -> int:
    folded = cl.fold(events)
    wrote = 0
    for owner, value_id, dimension in drawing_values(topology, args.drawing):
        key = cl.value_key(topology.id, owner, value_id)
        log = folded.get(key)
        hand = cl.band_of(dimension)
        proposal = cl.propose(dataclasses.asdict(dimension.source_ref), hand, index)
        label = f"{owner}:{value_id}"
        if log is not None and log.by_jeff:
            print(f"  {label:60s} Jeff has said: {log.state}")
            continue
        if proposal.candidate is None:
            print(f"  {label:60s} none -- {'; '.join(proposal.reasons)}")
            continue
        fields = evidence_fields(proposal.candidate, hand)
        if same_proposal(log.event if log else None, fields, proposal.confidence):
            print(f"  {label:60s} already proposed ({proposal.confidence})")
            continue
        event = cl.new_event("agent", "proposed", topology.id, owner, value_id,
                             confidence=proposal.confidence,
                             reasons=list(proposal.reasons), looked=None,
                             by=args.by, **fields)
        if not args.dry_run:
            cl.write_event(events_dir, event)
            events.append(event)
        wrote += 1
        print(f"  {label:60s} {proposal.confidence:5s} {fields['callout']['id']} "
              f"{fields['callout']['text']!r} ({proposal.candidate.reading})"
              + (f" -- {'; '.join(proposal.reasons)}" if proposal.reasons else ""))
    print(f"{wrote} proposal(s) {'would be ' if args.dry_run else ''}written")
    return 0


def _candidate_for(topology, index, owner, value_id, callout_id, reading, segment):
    dimension = find_value(topology, owner, value_id)
    hand = cl.band_of(dimension)
    found = [c for c in cl.candidates(dataclasses.asdict(dimension.source_ref), hand, index)
             if c.callout["id"] == callout_id
             and (reading is None or c.reading == reading)
             and (segment is None or c.segment == segment)]
    if not found:
        hit = index.callout(callout_id)
        if hit is None:
            raise SystemExit(f"{callout_id} is in no drawing-checker index")
        container, callout = hit
        reading = reading or (cl.SIZE if callout.get("kind") == "dim" else cl.HALF_ZONE)
        band = cl.reading_band(callout, reading, segment)
        return cl.Candidate(container["container_id"], callout, reading, segment, band,
                            hand.agrees(band), False, False, False), hand
    return found[0], hand


def cmd_look(args, topology, index, events, events_dir) -> int:
    owner, value_id = parse_value(args.value)
    candidate, hand = _candidate_for(topology, index, owner, value_id, args.callout,
                                     args.reading, args.segment)
    if not candidate.value:
        raise SystemExit(
            f"{args.callout} reads {candidate.band.words() if candidate.band else 'no band'}"
            f", the hand reading is {hand.words()}: an agent cannot make a link that "
            f"disagrees stand. Leave it for Jeff (`link` is his).")
    fields = evidence_fields(candidate, hand)
    event = cl.new_event("agent", "proposed", topology.id, owner, value_id,
                         confidence=PROPOSAL_CONFIDENCES[0],
                         reasons=list(candidate.reasons()), looked=args.saw,
                         by=args.by, **fields)
    cl.write_event(events_dir, event)
    events.append(event)
    print(f"proposed {owner}:{value_id} -> {args.callout} at high, after a look")
    return 0


def cmd_jeff(args, topology, index, events, events_dir) -> int:
    owner, value_id = parse_value(args.value)
    log = cl.fold(events).get(cl.value_key(topology.id, owner, value_id))
    if args.verb == "reject":
        event = cl.new_event(cl.JEFF, "rejected", topology.id, owner, value_id,
                             answers=log.event["id"] if log and log.event else None)
    else:
        if args.verb == "accept":
            if log is None or log.event is None or log.event["action"] != "proposed":
                raise SystemExit(f"{owner}:{value_id} has no open proposal to accept")
            callout_id = log.event["callout"]["id"]
            reading, segment = log.event["reading"], log.event.get("segment")
        else:
            callout_id, reading, segment = args.callout, args.reading, args.segment
        candidate, hand = _candidate_for(topology, index, owner, value_id, callout_id,
                                         reading, segment)
        event = cl.new_event(cl.JEFF, "linked", topology.id, owner, value_id,
                             answers=log.event["id"] if log and log.event else None,
                             **evidence_fields(candidate, hand))
    cl.write_event(events_dir, event)
    events.append(event)
    print(f"{args.verb}: {owner}:{value_id}")
    return 0


def cmd_table(args, topology, index, events) -> int:
    report = cl.resolve(topology, index, events)
    want = cl.drawing_number(args.drawing) if args.drawing else None
    for key, row in report["values"].items():
        if want and cl.drawing_number(row["document"]) != want:
            continue
        callout = row["callout"] or (row["proposal"] or {}).get("callout") or {}
        extra = []
        if row["disagrees"]:
            extra.append("DISAGREES")
        if row["change"]:
            extra.append(row["change"])
        print(f"  {row['document']:13s} {key:62s} {row['state']:19s} "
              f"{callout.get('id') or '':16s} {' '.join(extra)}")
    print("  " + ", ".join(f"{n} {s}" for s, n in report["counts"].items()))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("verb", choices=("propose", "look", "accept", "link", "reject", "table"))
    ap.add_argument("--topology", default=DEFAULT_TOPOLOGY)
    ap.add_argument("--topologies-dir", default=str(TOPOLOGIES_DIR))
    ap.add_argument("--data-root", default=str(REPO_ROOT / "data"),
                    help="repo data/ dir (the MAIN checkout's, if you are in a worktree)")
    ap.add_argument("--callout-index", default=str(cl.DEFAULT_INDEX_DIR),
                    help="drawing-checker's callout identity index directory (read-only)")
    ap.add_argument("--drawing", help="propose/table: only values cited to this drawing")
    ap.add_argument("--value", help="node:<id> or edge:<id>")
    ap.add_argument("--callout", help="a drawing-checker callout id, co_<12 hex>")
    ap.add_argument("--reading", choices=cl.LINK_READINGS)
    ap.add_argument("--segment", type=int)
    ap.add_argument("--saw", help="look: what the agent saw that settles it")
    ap.add_argument("--by", default=None, help="the proposing agent's handoff slug")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    started = time.perf_counter()
    topologies_dir = Path(args.topologies_dir)
    path = topology_path(topologies_dir, args.topology)
    topology = load_topology(path)
    index = cl.CalloutIndex.load(Path(args.callout_index))
    if not index.available:
        print(f"no callout index at {args.callout_index}", file=sys.stderr)
        return 2
    events_dir = Path(args.data_root) / cl.EVENTS_SUBDIR
    events = cl.load_events(events_dir)

    if args.verb == "table":
        return cmd_table(args, topology, index, events)
    if args.verb == "propose":
        if not args.drawing:
            raise SystemExit("propose needs --drawing")
        code = cmd_propose(args, topology, index, events, events_dir)
    elif args.verb == "look":
        if not (args.value and args.callout and args.saw):
            raise SystemExit("look needs --value, --callout and --saw")
        code = cmd_look(args, topology, index, events, events_dir)
    else:
        if not args.value or (args.verb == "link" and not args.callout):
            raise SystemExit(f"{args.verb} needs --value" +
                             (" and --callout" if args.verb == "link" else ""))
        code = cmd_jeff(args, topology, index, events, events_dir)
    if not args.dry_run:
        changed = sync_topology(path, topology.id, events)
        print(f"{path.name}: {len(changed)} citation(s) written"
              + (f" ({', '.join(changed)})" if changed else ""))
    print(f"took {time.perf_counter() - started:.1f} s")
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
