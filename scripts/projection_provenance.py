"""Which tree built this projection -- the stamp, and the gate that reads it.

``data/projections/viewer/`` is **one directory shared by every live worktree**.
``data/`` exists only in the main checkout, so every worktree's build script is
told to write there by absolute path, and each of the three scripts that write
there wipe-and-rebuilds its own file in it. Whoever runs last wins, and "last" is whichever agent happens to
finish first (``docs/issues/ISSUE_20260806_concurrent_worktrees_clobber_the_shared_viewer_projection.md``,
three recorded occurrences). Two things are needed and this module holds both:

1. **A stamp** -- :func:`stamp` -- saying which tree produced the file: branch,
   HEAD sha, whether that tree was dirty, and the ``--stacks-dir`` **resolved
   absolute**. Resolved absolute is the whole point: ``results.json`` has always
   recorded ``stacks_dir`` as the repo-relative ``docs/tolerance_stacks``, which
   is the same 21 characters in every worktree in existence and therefore names
   no tree at all.

2. **A gate** -- :func:`guard` -- that **refuses** a rebuild when the file
   already there was built from a commit that is not an ancestor of this tree's
   HEAD. Refuses, not warns: in occurrence 1 *both* sessions rebuilt and the
   loser was whoever ran first, so a warning would have been printed to the
   winner and read by nobody.

Ancestry (``git merge-base --is-ancestor``) is the test because it encodes
exactly the tie-break that worked in occurrence 3: **a review worktree holds
master + the handoff, which is the newest tree in existence**, so its build can
never be an older one clobbering a newer. The newest tree is always allowed; an
older one is refused. That makes the convention machine-checked instead of
remembered.

What the gate deliberately does **not** do:

* It does not compare *content*. Two worktrees sitting on the same sha with
  different uncommitted edits both pass; ``dirty`` in the stamp is what tells a
  reader that happened, and there is nothing cheaper that would catch it.
* Each script gates **its own** file only (``build_viewer_projection.py`` on
  ``results.json``, ``build_viewer_crops.py`` on ``crops.json``, since
  2026-08-12 ``tolerance_stack.spec_library.rebuild()`` on
  ``data/projections/spec_library/library.json``, and since 2026-08-31
  ``build_topology_projection.py`` on ``topologies.json`` -- this module is not
  viewer-specific and has four callers, not two). Gating on the
  neighbour's file would refuse the perfectly ordinary sequence "rebuild crops
  from the newest tree, then rebuild results from an older one on purpose" --
  and the pair-disagreement it would be trying to catch is a *reader's* problem,
  which the viewer's banner reports from these same two stamps.

Stdlib only, and it stays that way: ``build_viewer_crops.py`` runs under
drawing-checker's venv, not this repo's.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

SCHEMA_PROVENANCE = "joby.tolerance_stack/projection_provenance/v0"

#: The branch a projection is measured against. ``behind_trunk`` is recorded so
#: a reader (and the viewer, which cannot run git) can see that a projection was
#: built from a tree that predates commits already on trunk -- occurrence 2 in
#: one number.
TRUNK = "master"

#: The key both projection files carry the stamp under.
PROVENANCE_KEY = "provenance"


#: The gitignored inputs the projection builders read, relative to a data root
#: (``data/`` in a checkout). A rebuild over a data root where one of these is
#: missing or holds nothing but a tracked README is *announced*, never refused:
#: :func:`absent_inputs` names them and :func:`stamp` records them as
#: ``inputs_absent``, so "built from nothing" reads differently from "built from
#: everything" (2026-09-29: a merge candidate rebuilt over an empty ``data/`` and
#: stamped clean). Mirrors ``[tests] candidate_inputs`` in ``.dispatch.toml``.
READ_INPUTS = (
    "inbox/specs",
    "inbox/drawings",
    "inbox/feature-identity",
    "inbox/tolerance_stacks",
    "inbox/linkage-sweeps",
    "inbox/callout-links",
    "meshes",
)


#: The key a stamp files the linked-value inputs under (:func:`callout_inputs`).
CALLOUT_INPUTS_KEY = "callout_inputs"

#: What a cited callout's id looks like inside an index file (the same shape
#: ``tolerance_stack.callout_links.CALLOUT_ID_RE`` accepts; this module is stdlib
#: only and cannot import it).
_CALLOUT_ID = re.compile(r'"element_id"\s*:\s*"(co_[0-9a-f]{12})"')


class RebuildRefused(Exception):
    """This tree may not overwrite the projection that is already there."""


# ---------------------------------------------------------------------------
# git, defensively
# ---------------------------------------------------------------------------


def git(repo_root: Path, *args: str) -> Optional[str]:
    """``git *args`` in ``repo_root``, stripped -- or ``None`` if it failed.

    ``None`` covers every "we cannot know" case with one value: git not on PATH,
    the directory not a repo, a ref that does not exist. None of those is an
    error here -- a stamp with ``branch: null`` is honest, and the gate treats an
    unknowable ancestry as "cannot prove this is safe" separately.
    """
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except (OSError, ValueError):
        return None
    return proc.stdout.strip() if proc.returncode == 0 else None


def git_ok(repo_root: Path, *args: str) -> bool:
    """Did ``git *args`` exit 0? For the predicate commands that answer by code."""
    try:
        proc = subprocess.run(
            ["git", *args], cwd=str(repo_root), capture_output=True, text=True
        )
    except (OSError, ValueError):
        return False
    return proc.returncode == 0


def short(sha: Optional[str]) -> str:
    return (sha or "?")[:12]


# ---------------------------------------------------------------------------
# the stamp
# ---------------------------------------------------------------------------


def absent_inputs(data_root: Path) -> List[str]:
    """The :data:`READ_INPUTS` under ``data_root`` that are missing or empty.

    "Empty" ignores ``README*`` files, which a fresh worktree carries tracked.
    Reported as ``data/<relative path>`` so the prose stays portable.
    """
    absent: List[str] = []
    for rel in READ_INPUTS:
        path = Path(data_root) / rel
        try:
            has_content = path.is_dir() and any(
                not child.name.upper().startswith("README") for child in path.iterdir()
            )
        except OSError:
            has_content = False
        if not has_content:
            absent.append(f"data/{rel}")
    return absent


def _sha256_of(path: Path) -> Optional[str]:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def cited_callout_ids(source_dir: Path) -> List[str]:
    """Every ``element_id`` a ``*.json`` directly under ``source_dir`` names.

    Read as text, never parsed: this runs before a build, under the crops
    builder's venv too, and a malformed file is the builder's error to raise,
    not the stamp's.
    """
    found = set()
    try:
        paths = sorted(Path(source_dir).glob("*.json"))
    except OSError:
        return []
    for path in paths:
        try:
            found.update(_CALLOUT_ID.findall(path.read_text(encoding="utf-8")))
        except OSError:
            continue
    return sorted(found)


def callout_inputs(
    source_dirs: Sequence[Path], index_dir: Optional[Path], events_dir: Optional[Path]
) -> Dict[str, Any]:
    """What a linked value was read from, as content hashes, for the stamp.

    ``index_files`` holds one entry per drawing-checker callout-index file that
    carries a callout the ``source_dirs``' files cite by ``element_id`` -- the file
    is a drawing's whole container, so a new export of that drawing rewrites it
    and only it. ``events`` holds every file of ``data/inbox/callout-links/``.
    Both are ``{file name: sha256}``; ``tests/`` and
    ``scripts/projection_freshness.cjs`` re-hash the same files later and name
    the ones that moved. No index directory is recorded as ``index_dir: null``
    and no files: "built with no index" is a fact, and a later index then reads
    as moved.
    """
    ids = sorted({cid for d in source_dirs for cid in cited_callout_ids(d)})
    index_files: Dict[str, Optional[str]] = {}
    if index_dir is not None and Path(index_dir).is_dir() and ids:
        for path in sorted(Path(index_dir).glob("*.json")):
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            if any(f'"{cid}"' in text for cid in ids):
                index_files[path.name] = _sha256_of(path)
    events: Dict[str, Optional[str]] = {}
    if events_dir is not None and Path(events_dir).is_dir():
        for path in sorted(Path(events_dir).glob("*.json")):
            events[path.name] = _sha256_of(path)
    return {
        "index_dir": Path(index_dir).resolve().as_posix()
        if index_dir is not None and Path(index_dir).is_dir() else None,
        "index_files": index_files,
        "events_dir": Path(events_dir).resolve().as_posix()
        if events_dir is not None else None,
        "events": events,
    }


def stamp(
    repo_root: Path,
    stacks_dir: Path,
    built_by: str,
    source_key: str = "stacks_dir",
    data_root: Optional[Path] = None,
    callout_index: Optional[Path] = None,
    callout_events: Optional[Path] = None,
    callout_sources: Optional[Sequence[Path]] = None,
) -> Dict[str, Any]:
    """The provenance block to write into a projection file.

    ``repo_root`` is the **script's own** repo root, never ``--data-root``: the
    question this answers is which *tree* built the file, and the data root is
    the main checkout's for every worktree that ever writes here.

    ``stacks_dir`` is the builder's committed **input** directory, recorded
    resolved-absolute, and ``source_key`` is the name it is filed under. The two
    viewer projections are built from ``--stacks-dir`` and keep that name; the
    spec-library projection is built from ``docs/spec_library/events/`` and files
    it as ``events_dir``, because a key called ``stacks_dir`` holding a path to
    an events directory is the sort of field a reader stops trusting. Nothing in
    this module reads the key back -- :func:`guard` compares ``head_sha`` -- so it
    is a label for the reader, and it should say what it is.

    ``data_root`` is where the gitignored inputs are looked for to fill
    ``inputs_absent`` (default: this tree's own ``data/``).

    ``callout_index`` and ``callout_events`` -- drawing-checker's callout identity
    index and this repo's ``data/inbox/callout-links/`` -- are the two inputs a
    linked value is read from, and when either is given the stamp carries
    :func:`callout_inputs` under ``callout_inputs``. A builder that reads neither
    leaves the key off. ``callout_sources`` are the directories whose ``*.json``
    cite callouts (default: ``stacks_dir``).
    """
    head = git(repo_root, "rev-parse", "HEAD")
    branch = git(repo_root, "rev-parse", "--abbrev-ref", "HEAD")
    # `--untracked-files=no`, and it matters: the MAIN checkout permanently
    # carries an untracked `.dispatch.toml` (dispatch writes it there and it is
    # not gitignored), so counting untracked files made `dirty` true on every
    # build from the documented canonical invocation -- lighting the viewer's
    # alarm box, twice, on a tree where nothing was wrong. An alarm that is
    # always on is an alarm a reader learns to skip, which is the failure this
    # banner exists to prevent. `dirty` therefore means *tracked content differs
    # from `head_sha`*, which is exactly the claim the field is used to make.
    # (Corrected in `review/viewer_projection_provenance`, 2026-08-10.)
    status = git(repo_root, "status", "--porcelain", "--untracked-files=no")
    trunk_sha = git(repo_root, "rev-parse", "--verify", "--quiet", TRUNK)
    behind = None
    if trunk_sha:
        count = git(repo_root, "rev-list", "--count", f"HEAD..{TRUNK}")
        behind = int(count) if count and count.isdigit() else None
    block = {
        "schema": SCHEMA_PROVENANCE,
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "built_by": built_by,
        # Absolute, both of them. A relative path here would be the bug this
        # module exists to fix.
        "repo_root": Path(repo_root).resolve().as_posix(),
        source_key: Path(stacks_dir).resolve().as_posix(),
        "branch": branch,
        "head_sha": head,
        # The tree had uncommitted changes, so `head_sha` does not identify the
        # code that ran. The gate cannot see this (two dirty trees on one sha
        # look identical to it); a reader can.
        "dirty": bool(status) if status is not None else None,
        "trunk": TRUNK,
        "trunk_sha": trunk_sha,
        # Commits on trunk that this tree does not have, at build time. > 0 is
        # occurrence 2: a projection built from a tree that predates labels
        # already merged.
        "behind_trunk": behind,
        # The gitignored inputs this build had no content for. [] = built from
        # everything; non-empty = built over a data root with holes in it.
        "inputs_absent": absent_inputs(
            data_root if data_root is not None else Path(repo_root) / "data"
        ),
    }
    if callout_index is not None or callout_events is not None:
        block[CALLOUT_INPUTS_KEY] = callout_inputs(
            callout_sources or [Path(stacks_dir)], callout_index, callout_events
        )
    return block


def recorded(path: Path) -> Optional[Dict[str, Any]]:
    """The provenance block of the projection already at ``path``.

    ``None`` for absent, unreadable, unparseable, or written by a script that
    predates this stamp. All four mean the same thing to the gate: there is
    nothing here to compare against.
    """
    if not path.exists():
        return None
    try:
        existing = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    block = existing.get(PROVENANCE_KEY) if isinstance(existing, dict) else None
    return block if isinstance(block, dict) else None


# ---------------------------------------------------------------------------
# the gate
# ---------------------------------------------------------------------------


def describe(block: Optional[Dict[str, Any]]) -> str:
    """``<branch> @ <sha12>`` for a stamp, for use in messages."""
    if not block:
        return "an unstamped tree"
    text = f"{block.get('branch') or '(detached)'} @ {short(block.get('head_sha'))}"
    if block.get("dirty"):
        text += " (dirty)"
    if block.get("built_at"):
        text += f", built {block['built_at']}"
    return text


def guard(
    out_path: Path,
    current: Dict[str, Any],
    repo_root: Path,
    allow_older: bool,
    rebuild_command: str,
) -> List[str]:
    """Refuse if the file at ``out_path`` came from a tree this one predates.

    Returns the notes to print when the rebuild is allowed; raises
    :class:`RebuildRefused` -- whose message names the tree that wrote the file
    and what to run instead -- when it is not.

    Allowed, with a note, when there is nothing to compare: no file, no stamp in
    it, or this tree has no git at all. Refused when the recorded commit is not
    an ancestor of HEAD, **and** when the recorded commit is not in this repo's
    object database at all -- an unknown commit is unprovable, not innocent, and
    this gate fails closed.
    """
    notes: List[str] = []
    previous = recorded(out_path)
    if previous is None:
        if out_path.exists():
            notes.append(
                f"{out_path.name} carries no provenance stamp (built before "
                f"provenance stamping, or hand-edited) -- overwriting it, "
                f"because there is nothing to compare against."
            )
        return notes

    theirs = previous.get("head_sha")
    ours = current.get("head_sha")
    if not theirs or not ours:
        notes.append(
            f"{out_path.name} was built by {describe(previous)}; ancestry not "
            f"checked because one of the two commits is unknown."
        )
        return notes

    if theirs == ours:
        return notes

    known = git_ok(repo_root, "cat-file", "-e", theirs + "^{commit}")
    ancestor = known and git_ok(repo_root, "merge-base", "--is-ancestor", theirs, ours)
    if ancestor:
        notes.append(
            f"{out_path.name} was built by {describe(previous)}, which this tree "
            f"already contains -- overwriting it with a newer build."
        )
        return notes

    why = (
        f"commit {short(theirs)} is not in this repo at all"
        if not known
        else f"commit {short(theirs)} is NOT an ancestor of this tree's HEAD"
    )
    if allow_older:
        # The override is loud on purpose. The legitimate case -- a deliberate
        # rebuild from an older tree -- is real, but it is also exactly what
        # occurrences 1 and 2 look like from the inside, so it leaves a line in
        # the log saying what was overwritten.
        notes.append(
            f"--allow-older-tree: OVERWRITING {out_path.name}, which was built "
            f"by {describe(previous)} ({why})."
        )
        return notes

    raise RebuildRefused(
        "\n".join(
            [
                f"REFUSED: {out_path} was built by {describe(previous)}",
                f"         and this tree is {describe(current)}.",
                f"         {why}, so rebuilding here would overwrite a projection",
                "         built from a tree this one does not contain. That is",
                "         ISSUE_20260806_concurrent_worktrees_clobber_the_shared_viewer_projection,",
                "         which has happened three times.",
                "",
                "What to do, best first:",
                f"  1. Rebuild from the newer tree instead. It was at:",
                f"       {previous.get('repo_root') or '(not recorded)'}",
                f"     (`git worktree list` if it has moved), and run:",
                f"       {rebuild_command}",
                "  2. Or bring this branch up to date (merge/rebase onto that",
                "     commit) and re-run here, which makes it an ancestor.",
                "  3. Or, if overwriting a newer projection is deliberate, re-run",
                "     this exact command with --allow-older-tree.",
            ]
        )
    )


def note_lines(current: Dict[str, Any]) -> List[str]:
    """The one-or-two lines a build prints about the tree it is building from."""
    lines = [f"built from {describe(current)}"]
    behind = current.get("behind_trunk")
    if behind:
        lines.append(
            f"WARNING: this tree is {behind} commit(s) behind {current.get('trunk')} "
            f"-- the projection will show labels that trunk has already moved past."
        )
    absent = current.get("inputs_absent")
    if absent:
        lines.append(f"WARNING: inputs absent ({len(absent)}): {', '.join(absent)}")
    if current.get("dirty"):
        lines.append(
            "WARNING: this tree has uncommitted changes, so the recorded sha does "
            "not identify the code that ran."
        )
    return lines
