"""Print the rule table and, per edge of the end-stop study, the zone or gap it is.

An inspection tool, run by hand, never by pytest (``tests/debug_*.py``)::

    venv-win/Scripts/python.exe -X utf8 tests/debug_zone_rules.py
    venv-win/Scripts/python.exe -X utf8 tests/debug_zone_rules.py --topologies <dir> --markdown

``--topologies`` reads another tree's models (a branch's, checked out to a
scratch directory); ``--frames`` another frames projection. ``--markdown``
prints the per-edge table as the lesson carries it.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from tolerance_stack import zone_rules as zr  # noqa: E402

MAIN_CHECKOUT = Path(r"C:\workspace\tolstack")
FRAMES = MAIN_CHECKOUT / "data" / "projections" / "feature-geometry" / "frames.json"
STUDY = "kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json"


def _short(token: str | None) -> str:
    return (token or "").split("@", 1)[-1]


def _zone_words(r: zr.EdgeZone) -> str:
    if r.zone is None:
        return ""
    params = {k: v for k, v in zr.zone_size(r.zone).items() if k != "footprint"}
    return r.zone.kind + " " + ", ".join(f"{k} {v:.4g}" for k, v in params.items())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--topologies", default=str(REPO_ROOT / "docs" / "topologies"))
    ap.add_argument("--frames", default=str(FRAMES))
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args(argv)

    model = zr.load_model(args.topologies)
    records = zr.index_frames(json.loads(Path(args.frames).read_text(encoding="utf-8")))
    edges = zr.study_edges(model, Path(args.topologies) / STUDY)

    print("## The rule table\n")
    print("| Rule | The edge is | Bounds | Zone | Size | Needs |")
    print("|---|---|---|---|---|---|")
    for row in zr.RULES:
        print(f"| `{row.id}` | {row.edge_is} | {row.bounds} | `{row.zone}` | {row.size} | {row.needs} |")

    print(f"\n## {len(edges)} edges\n")
    by_status = collections.Counter()
    by_reason = collections.Counter()
    edges_with_zone = 0
    unread = []
    print("| edge | rule | statement | status | zone | size | needed | gap reason |")
    print("|---|---|---|---|---|---|---|---|")
    for topology_id, edge_id in edges:
        results = zr.edge_zones(model, topology_id, edge_id, records)
        if any(r.status == "zone" for r in results):
            edges_with_zone += 1
        for r in results:
            by_status[r.status] += 1
            if r.reason:
                by_reason[r.reason] += 1
            if r.reason == "unread_callout":
                unread.append((edge_id, r.detail))
            stmt = r.statement.text if r.statement else ""
            gap = f"`{r.reason}`: {r.detail}" if r.reason else (r.detail if r.status == "no_zone" else "")
            print(f"| `{edge_id}` | {r.rule or ''} | {stmt} | {r.status} | {_zone_words(r)} "
                  f"| {r.size or ''} | {r.needed or ''} | {gap} |".replace("\n", " "))
            if not args.markdown:
                for note in r.notes:
                    print(f"|  |  |  |  | note: {note} |  |  |  |")
    print(f"\nresults by status: {dict(by_status)}")
    print(f"edges with at least one zone: {edges_with_zone} of {len(edges)}")
    print(f"gaps by reason: {dict(by_reason.most_common())}")
    if unread:
        print("\nunread callouts:")
        for edge_id, detail in unread:
            print(f"  {edge_id}: {detail}")

    print("\n## Callouts, as read\n")
    seen = set()
    for topology_id, edge_id in edges:
        raw = zr._raw_dimension(model, topology_id, edge_id)
        ref = raw.get("source_ref") or {}
        text = ref.get("callout")
        if text is None or text in seen:
            continue
        seen.add(text)
        reading = zr.read_callout(text, ref.get("note_number"))
        print(f"- {text!r} ({reading.source}): "
              + "; ".join(json.dumps(s.as_dict(), ensure_ascii=False) for s in reading.statements)
              + (f"  UNREAD {reading.unread!r}" if reading.unread else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
