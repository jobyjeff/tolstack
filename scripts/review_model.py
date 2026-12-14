"""An agent's one write path into the model's hit-list: a SIGN-OFF on a line.

    docs/topologies/topology_<id>.json          (the line: a node or an edge)
  + data/inbox/feature-identity/, crops.json    (its binding, its crop)
  + data/inbox/model-review/*.json              (who signed what before)
  -> data/inbox/model-review/<NNNN>_<line>_review.json
  -> data/projections/viewer/model-review/log.json        (the served copy, rewritten)

Built 2026-12-10 by handoff ``every_feature_and_edge_is_on_a_hit_list``. The
format, the questions and the fold are ``tolerance_stack.model_review``'s; this
script reads a line as the page shows it, checks a sign-off against it, and
writes the event. Agents alter the stream through this script and never by
writing the file -- the shape ``scripts/propose_bindings.py`` set.

What it refuses, before anything is written: no such model or line; an actor
that is not ``agent:<slug>`` (a person signs from the page); a question left
unanswered or asked of the wrong kind of line; a rate's value or crop question
answered ``does_not_apply`` (``mr.RATE_QUESTIONS``); ``checked`` with a ``no``,
``wrong`` with none; ``wrong`` or ``corrected`` without ``--what``;
``needs_jeff`` without ``--question``; no evidence. ``--from-report`` is
all-or-nothing.

Usage -- from a worktree the inbox is the MAIN checkout's::

    C:\\workspace\\tolstack\\venv-win\\Scripts\\python.exe scripts/review_model.py \\
        --data-root C:\\workspace\\tolstack\\data list --topology vpa_end_stop_v2 [--state not_checked] [--body base]

    ... show --topology vpa_end_stop_v2 --line feature:piston_cover_pilot_bore

    ... sign --topology vpa_end_stop_v2 --line feature:piston_cover_pilot_bore \\
        --actor agent:<slug> --verdict wrong --what "<one line>" \\
        --answer value_is_the_callout=no --answer callout_is_this_feature=no \\
        --answer crop_shows_the_callout=no --answer surface_is_this_feature=yes \\
        --evidence document=214958-002 --evidence sheet=1 --evidence "note=<what was read>" [--dry-run]

    ... sign --actor agent:<slug> --from-report signoffs.json [--dry-run]

A report is ``{"signoffs": [{"topology", "line", "verdict", "answers": {...},
"evidence": [{...}], "what"?, "question"?}, ...]}``.

Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tolerance_stack import model_review as mr  # noqa: E402

TOPOLOGIES_DIR = REPO_ROOT / "docs" / "topologies"


class Refused(Exception):
    pass


def _checklist(args) -> Dict[str, Dict[str, Any]]:
    lists = mr.load_checklists(Path(args.topologies_dir), Path(args.data_root))
    return {c["topology"]: c for c in lists}


def _line(checklists, topology: str, line: str) -> Dict[str, Any]:
    if topology not in checklists:
        raise Refused(f"no such model: {topology!r} (models: {', '.join(sorted(checklists))})")
    for candidate in checklists[topology]["lines"]:
        if candidate["id"] == line:
            return candidate
    raise Refused(f"{topology} has no line {line!r} (a line is feature:<node> or edge:<edge>)")


def _evidence_args(pairs: List[str]) -> List[Dict[str, str]]:
    entry: Dict[str, str] = {}
    for pair in pairs or []:
        key, sep, value = pair.partition("=")
        if not sep:
            raise Refused(f"--evidence is key=value, got {pair!r}")
        entry[key.strip()] = value.strip()
    return [entry] if entry else []


def _answer_args(pairs: List[str]) -> Dict[str, str]:
    out = {}
    for pair in pairs or []:
        key, sep, value = pair.partition("=")
        if not sep:
            raise Refused(f"--answer is question=answer, got {pair!r}")
        out[key.strip()] = value.strip()
    return out


def sign_all(rows: List[Dict[str, Any]], checklists, actor: str, data_root: Path,
             now: Optional[str] = None) -> List[tuple]:
    """``(filename, event)`` for every row, checked; raises :class:`Refused` on
    the first that fails, naming it -- nothing is written by this function."""
    if mr.actor_kind(actor) != mr.ACTOR_KINDS[0]:
        raise Refused(f"the actor is agent:<handoff-slug>, got {actor!r}: a person signs from the page")
    events = mr.load_events(data_root)
    out = []
    for i, row in enumerate(rows):
        line = _line(checklists, row.get("topology"), row.get("line"))
        folded = mr.fold([line], events, row["topology"])[line["id"]]
        file_no, seq = mr.next_numbers(data_root, planned=i)
        try:
            event = mr.build_event(
                event_id=f"review-{uuid.uuid4()}", seq=seq,
                created_at=now or datetime.now(timezone.utc).isoformat(timespec="seconds"),
                recorded_by=actor, topology_id=row["topology"], line=line,
                answers=row.get("answers") or {}, verdict=row.get("verdict"),
                evidence=row.get("evidence"), what=row.get("what"), question=row.get("question"),
                supersedes=folded["event"] or folded["stale"])
        except ValueError as exc:
            raise Refused(f"{row.get('line')}: {exc}") from exc
        out.append((mr.filename(file_no, line["id"]), event))
    return out


def _print_line(line: Dict[str, Any], state: Dict[str, Any]) -> None:
    print(f"{line['id']}  [{state['state']}]  {line['name']}")
    print(f"  part {line['part']}, body {line['body']}, {line['type']}"
          + (f", {line['interface']}" if line.get("interface") else ""))
    if line.get("ends"):
        print(f"  joins {line['ends']['from']} -> {line['ends']['to']}")
    v = line.get("value")
    print(f"  value {v['nominal']} [{v['min']}, {v['max']}]" if v else "  value: none")
    c = line.get("citation")
    if c:
        print(f"  cited {c['document']} rev {c['revision']} sheet {c['sheet']} zone {c['zone']} "
              f"view {c['view']} cell {c['cell']}, {c['confidence']}")
        print(f"  callout {c['callout']}")
    else:
        print("  citation: none")
    r = line.get("rate")
    if r:
        print(f"  rate {r['characteristic']} {r['rate']} per unit length, read {r['reading']}"
              + (f", capped at {r['overall']}" if r.get("overall") is not None else "")
              + (f" (library {r['library'].get('subject')} {r['library'].get('field')})" if r.get("library") else ""))
        rc = r.get("citation") or {}
        print(f"  rate cited {rc.get('document')} sheet {rc.get('sheet')} view {rc.get('view')} "
              f"cell {rc.get('cell')}, {rc.get('confidence')}")
        print(f"  rate callout {rc.get('callout')}")
    if line.get("fit_role"):
        print(f"  fit role {line['fit_role']}")
    if line.get("open"):
        print(f"  open: {line['open']}")
    print(f"  crop {line['crop'] or 'none'}" + (" -- the whole sheet, no zone placed it" if line.get("crop_whole_sheet") else ""))
    for held in line.get("in_hand") or []:
        print(f"  a note says {held['document']} is not in hand; the inbox holds {held['file']}")
    for part, b in (line.get("binding") or {}).items():
        print(f"  bound on {part}: {', '.join(b['faces'])} by {b['by']}" + ("" if b["checked"] else " (unchecked)"))
    if not line.get("binding") and line["kind"] == mr.LINE_KINDS[0]:
        print("  bound: no")
    for r in line["rows"]:
        print(f"  stands under {r['study']}: {r['label']}")
    if state["changed"]:
        print(f"  changed since its sign-off: {', '.join(state['changed'])}")
    if state["by"]:
        print(f"  signed by {state['by']} at {state['at']}")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="the model's hit-list: list a model's lines, show one, sign one off")
    ap.add_argument("--data-root", default=str(REPO_ROOT / "data"),
                    help="the data root; from a worktree, the MAIN checkout's data/")
    ap.add_argument("--topologies-dir", default=str(TOPOLOGIES_DIR))
    sub = ap.add_subparsers(dest="command", required=True)
    ls = sub.add_parser("list", help="every line of a model, one row each")
    ls.add_argument("--topology", required=True)
    ls.add_argument("--state", choices=mr.LINE_STATES)
    ls.add_argument("--body")
    sh = sub.add_parser("show", help="one line, as a checker reads it, with the questions")
    sh.add_argument("--topology", required=True)
    sh.add_argument("--line", required=True)
    sg = sub.add_parser("sign", help="sign a line off (or every row of --from-report)")
    sg.add_argument("--actor", required=True, help="agent:<handoff-slug>")
    sg.add_argument("--from-report", help="a JSON file of sign-offs; all are written or none")
    sg.add_argument("--topology")
    sg.add_argument("--line")
    sg.add_argument("--verdict", choices=mr.VERDICTS)
    sg.add_argument("--answer", action="append", help="question=answer, once per question")
    sg.add_argument("--what", help="what is wrong, or what was corrected")
    sg.add_argument("--question", help="the one question for Jeff")
    sg.add_argument("--evidence", action="append", help="key=value, one evidence entry (keys: "
                    + ", ".join(mr.EVIDENCE_KEYS) + ")")
    sg.add_argument("--dry-run", action="store_true", help="check everything, write nothing")
    args = ap.parse_args(argv)
    data_root = Path(args.data_root)
    try:
        checklists = _checklist(args)
        if args.command == "list":
            c = checklists.get(args.topology) or _line(checklists, args.topology, "")
            folded = mr.fold(c["lines"], mr.load_events(data_root), args.topology)
            for line in c["lines"]:
                s = folded[line["id"]]
                if (args.state and s["state"] != args.state) or (args.body and line["body"] != args.body):
                    continue
                print(f"{s['state']:<12} {line['body'] or '-':<12} {line['part'] or '-':<40} {line['id']}")
            n = mr.counts(c["lines"], folded)
            print(f"{n['lines']} lines, {n['signed']} signed, {n['wrong']} wrong, {n['needs_jeff']} need Jeff")
            return 0
        if args.command == "show":
            line = _line(checklists, args.topology, args.line)
            state = mr.fold([line], mr.load_events(data_root), args.topology)[line["id"]]
            _print_line(line, state)
            print("  questions:")
            for q in line["questions"]:
                prompt = mr.RATE_QUESTION_PROMPTS[q] if q in line.get("required", ()) else mr.QUESTION_PROMPTS[q]
                print(f"    {q}: {prompt}" + (" (of the rate; yes or no)" if q in line.get("required", ()) else ""))
            return 0
        if args.from_report:
            rows = json.loads(Path(args.from_report).read_text(encoding="utf-8")).get("signoffs") or []
        else:
            rows = [{"topology": args.topology, "line": args.line, "verdict": args.verdict,
                     "answers": _answer_args(args.answer), "evidence": _evidence_args(args.evidence),
                     "what": args.what, "question": args.question}]
        named = sign_all(rows, checklists, args.actor, data_root)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    for name, event in named:
        print(f"{'would write' if args.dry_run else 'wrote'} {name}: {event['line']} {event['verdict']}")
    if not args.dry_run:
        mr.write_events(data_root, named)
        mr.write_served_log(data_root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
