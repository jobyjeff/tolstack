"""Build the model's hit-list -- every feature and edge of every model, one line each.

    docs/topologies/*.json + data/inbox/feature-identity/ + crops.json
 -> data/projections/viewer/model-review/checklist.json    (the lines, stamped)
 +  data/inbox/model-review/
 -> data/projections/viewer/model-review/log.json          (the served copy of the inbox)

Built 2026-12-10 by handoff ``every_feature_and_edge_is_on_a_hit_list``. The
lines and their snapshots are ``tolerance_stack.model_review``'s; this script
writes them where the viewer's Checklist reads them, under the directory
drawing-checker serves, and rewrites the served copy of the sign-off inbox.
The page folds the log against the lines itself, so a sign-off written since
the last build shows without one -- but a line's binding or crop is as of this
build.

It runs after the crops and the identity log are rebuilt
(``scripts/rebuild_projections.ps1``, step "model review"). The checklist is
stamped with the tree that built it and gated like every other projection
here (``scripts/projection_provenance.py``; ``--allow-older-tree`` overrides,
loudly). The served log is a copy of data, built from no tree, and carries no
stamp.

Stdlib only, plus its sibling script ``projection_provenance``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
for _p in (str(REPO_ROOT), str(SCRIPTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import projection_provenance as prov  # noqa: E402
from tolerance_stack import model_review as mr  # noqa: E402

BUILT_BY = "scripts/build_model_review_projection.py"
TOPOLOGIES_DIR = Path("docs") / "topologies"


def build(topologies_dir: Path, data_root: Path, provenance: Dict[str, Any]) -> Dict[str, Any]:
    checklists = mr.load_checklists(topologies_dir, data_root)
    events = mr.load_events(data_root)
    for c in checklists:
        folded = mr.fold(c["lines"], events, c["topology"])
        c["counts"] = mr.counts(c["lines"], folded)
    return {
        "schema": mr.SCHEMA_CHECKLIST,
        "built_at": provenance.get("built_at"),
        "built_by": BUILT_BY,
        "provenance": provenance,
        "checklists": checklists,
    }


def twin_seq_notes(data_root: Path) -> List[str]:
    """One line per seq two or more sign-offs carry -- a warning, never a
    refusal and never a repair (the walk of 2026-12-12 wrote some)."""
    return [f"seq {seq} is carried by {len(names)} sign-offs: {', '.join(names)}"
            for seq, names in mr.twin_seqs(mr.load_named_events(data_root))]


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data-root", default=str(REPO_ROOT / "data"),
                    help="repo data/ dir (MAIN checkout's, if you are in a worktree)")
    ap.add_argument("--topologies-dir", default=str(REPO_ROOT / TOPOLOGIES_DIR),
                    help="directory holding the topology documents")
    ap.add_argument("--allow-older-tree", action="store_true",
                    help="overwrite a projection built from a tree this one does not "
                    "contain (see scripts/projection_provenance.py)")
    args = ap.parse_args(argv)

    data_root = Path(args.data_root)
    topologies_dir = Path(args.topologies_dir)
    out_path = data_root / mr.SERVED_SUBDIR / mr.CHECKLIST_NAME
    provenance = prov.stamp(REPO_ROOT, topologies_dir, BUILT_BY, "topologies_dir", data_root=data_root)
    rebuild_command = f"python scripts\\build_model_review_projection.py --data-root {args.data_root}"
    try:
        notes = prov.guard(out_path, provenance, REPO_ROOT, args.allow_older_tree, rebuild_command)
    except prov.RebuildRefused as refusal:
        print(str(refusal), file=sys.stderr)
        return 3
    for line in notes + prov.note_lines(provenance) + twin_seq_notes(data_root):
        print(f"note: {line}", file=sys.stderr)

    projection = build(topologies_dir, data_root, provenance)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()
    out_path.write_text(json.dumps(projection, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log = mr.write_served_log(data_root)
    print(f"wrote {out_path}")
    print(f"wrote {log}")
    for c in projection["checklists"]:
        n = c["counts"]
        print(f"  {c['topology']}: {n['lines']} lines, {n['signed']} signed, {n['wrong']} wrong, "
              f"{n['needs_jeff']} need Jeff")
    return 0


if __name__ == "__main__":
    sys.exit(main())
