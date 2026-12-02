"""Print the derived sensitivities beside the first cut, edge by edge and stop by stop.

An inspection tool, run by hand, never by pytest (``tests/debug_*.py``) -- the
walk's table::

    venv-win/Scripts/python.exe -X utf8 tests/debug_body_propagation.py
    venv-win/Scripts/python.exe -X utf8 tests/debug_body_propagation.py --markdown
    venv-win/Scripts/python.exe -X utf8 tests/debug_body_propagation.py --edge tan_link_mount_height

It reads ``data/projections/feature-geometry/sensitivities.json`` in the main
checkout, or ``--projection`` another one. ``--edge`` prints one edge whole:
its frame, its zone, every lever arm and every gradient entry.
"""

from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

PROJECTION = Path(r"C:\workspace\tolstack\data\projections\feature-geometry\sensitivities.json")


def _short(token):
    return (token or "").split("@", 1)[-1]


def _zone(r):
    z = r.get("zone")
    if not z:
        return ""
    size = {k: v for k, v in z.items() if k in ("tolerance", "width", "diameter", "length",
                                                 "radius", "half_width", "half_angle")}
    return z["kind"] + " " + ", ".join(f"{k} {v:.4g}" for k, v in size.items())


def _first_cut(row, stop):
    cut = (row.get("first_cut") or {}).get(stop)
    if not cut:
        return "—"
    contribution = cut.get("contribution")
    params = ",".join(p for p in (cut.get("parameters") or []) if p)
    return (f"{cut['coefficient']:.4g} on {params}"
            + (f" = {contribution:.4g}" if contribution is not None else " (gap)"))


def table(data, markdown: bool) -> None:
    stops = list(data["stops"])
    print(f"## {data['summary']['edges']} edges: {data['summary']['by_status']}; "
          f"gaps by reason {data['summary']['gaps_by_reason']}\n")
    head = ["edge", "statement", "feature", "frame", "zone", "status"]
    for stop in stops:
        head += [f"{stop} T", f"{stop} tilt", f"{stop} worst", f"{stop} first cut"]
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for row in data["edges"]:
        for r in row["results"] or [{"status": row["status"], "reason": row.get("reason")}]:
            cells = [f"`{row['edge']}`", r.get("statement") or "", _short(r.get("feature")),
                     r.get("frame_source") or "", _zone(r),
                     r["status"] if r["status"] == "derived" else f"gap `{r.get('reason')}`"]
            for stop in stops:
                st = (r.get("stops") or {}).get(stop)
                if st:
                    cells += [f"{st['translation_part']:.4g}", f"{st['tilt_part']:.4g}",
                              f"{st['worst_case']:.4g}"]
                else:
                    cells += ["", "", ""]
                cells.append(_first_cut(row, stop))
            print("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
            if not markdown:
                for note in r.get("notes") or []:
                    print(f"|  | note: {note} |")
    print("\n## Rigid motion of every joint of a body (deg per mm, deg per rad)\n")
    for body, by_stop in data["rigid_motion"].items():
        for stop, residuals in by_stop.items():
            print(f"- {body} at {stop}: " + ", ".join(f"{k} {v:.3g}" for k, v in residuals.items()))
    print(f"\nroots: {data['roots']}")
    counts = collections.Counter(e["reason"] for e in data["edges"] if e["status"] == "gap")
    print(f"edges by first gap reason: {dict(counts.most_common())}")


def one(data, edge_id: str) -> None:
    (row,) = [e for e in data["edges"] if e["edge"] == edge_id]
    print(json.dumps({k: v for k, v in row.items() if k != "results"}, indent=1,
                     ensure_ascii=False))
    for r in row["results"]:
        r = {k: v for k, v in r.items() if k != "citation"}
        print(json.dumps(r, indent=1, ensure_ascii=False))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--projection", default=str(PROJECTION))
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--edge")
    args = ap.parse_args(argv)
    data = json.loads(Path(args.projection).read_text(encoding="utf-8"))
    if args.edge:
        one(data, args.edge)
    else:
        table(data, args.markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
