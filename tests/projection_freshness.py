"""The one question a ``[real]`` pytest reader asks before it trusts a shared projection.

``data/projections/`` is gitignored, shared by every worktree and rebuilt by hand
(``scripts/rebuild_projections.ps1``), so a test that compares *this tree's*
tracked files against it is comparing two trees whenever they are not the same
one -- and agrees with itself, or goes red on a diff that never touched it.

The answer is ``scripts/projection_freshness.cjs`` -- the same one the viewer's
fast tier asks (``apps/viewer/run_tests.cjs``) and the annotate runner now asks.
This module is only the Python door to it: it shells out and hands back either
``None`` (paired with this tree) or the reason, which a caller turns into
``pytest.skip``. A stale projection is a *skip with a reason*, never a failure
and never a silent pass.

``extra`` names tracked paths the caller itself pairs against the projection
that no stamp names -- ``frames.json``'s stamp names only the directory it was
written to, so a test comparing it with ``docs/topologies/`` says so here.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK = REPO_ROOT / "scripts" / "projection_freshness.cjs"

#: The checkout that owns ``data/`` -- the only place a projection exists.
MAIN_CHECKOUT = Path("C:/workspace/tolstack")


def data_root_of(projection: Path) -> Path:
    """The checkout whose ``data/projections/`` holds ``projection``."""
    resolved = Path(projection).resolve()
    for parent in resolved.parents:
        if parent.name == "projections" and parent.parent.name == "data":
            return parent.parent.parent
    return MAIN_CHECKOUT


@lru_cache(maxsize=None)
def _ask(data_root: str, tree: str, files: tuple, extra: tuple,
         callout_index: str = "") -> Optional[str]:
    node = shutil.which("node")
    if not node:
        return ("node is not on PATH, so which tree built the projection could not "
                "be established (scripts/projection_freshness.cjs)")
    argv = [node, str(CHECK), "--repo", data_root, "--tree", tree,
            "--files", ",".join(files), "--json"]
    if extra:
        argv += ["--extra", ",".join(extra)]
    if callout_index:
        argv += ["--callout-index", callout_index]
    proc = subprocess.run(argv, cwd=tree, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120)
    try:
        verdict = json.loads(proc.stdout)
    except ValueError:
        return ("scripts/projection_freshness.cjs printed no verdict "
                f"(exit {proc.returncode}): {proc.stderr.strip()[:300]}")
    if verdict.get("fresh"):
        return None
    reasons = verdict.get("stale") or [verdict.get("why", "not paired with this tree")]
    return "; ".join(str(r) for r in reasons)


def stale_reason(*projections: Path, tree: Path = REPO_ROOT,
                 extra: Iterable[str] = (),
                 callout_index: Optional[Path] = None) -> Optional[str]:
    """Why the projection(s) were not built from ``tree``, or ``None`` if they were.

    Every path is a projection file under one checkout's ``data/projections/``;
    a path that is not on disk is not stale (the caller's own absent-skip owns
    that). ``callout_index`` hashes the recorded index files in that directory
    instead of the recorded one (a copy holding a simulated export). The
    reason names each stamp's sha and the inputs that moved.
    """
    present = [Path(p) for p in projections if Path(p).is_file()]
    if not present:
        return None
    roots = {data_root_of(p) for p in present}
    if len(roots) != 1:
        return "the projections sit in more than one checkout"
    (root,) = roots
    files = tuple(sorted(
        p.resolve().relative_to((root / "data" / "projections").resolve()).as_posix()
        for p in present))
    return _ask(str(root), str(tree), files, tuple(extra),
                str(callout_index) if callout_index else "")
