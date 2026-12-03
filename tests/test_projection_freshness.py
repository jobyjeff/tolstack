"""``scripts/projection_freshness.cjs``, driven against synthetic trees.

**Why a synthetic tree and not this one.** The check answers "was the projection
this tier is about to read built from this tree?", and the interesting answers
are all *negative* -- an untracked file in a globbed input directory, a stamp
that says the builder's tree was dirty, an edit to a module the builder imports.
Producing any of those in this checkout means dirtying it, and producing them in
``data/projections/viewer/`` means overwriting the artifact **every live worktree
shares**. So each test below builds a small git repo in ``tmp_path``, writes a
provenance stamp into it by hand, and asks the real check about it. The cost is
that the fixture is a model of this repo rather than this repo; the model's one
load-bearing property -- that the builder's import closure is walked out of the
tree rather than listed -- is asserted directly
(``test_the_input_set_is_the_stamp_plus_the_builders_import_closure``).

**What each test here is a witness for.** The check bit and was believed to
subsume more than it measured: its comment, its lesson and its issue all said the
one question "are the inputs it was built from still what is on disk here?"
covered "a stale projection, a newer one, a divergent branch and an uncommitted
edit", while ``git diff <sha> -- <paths>`` answers only *do the TRACKED files at
`<sha>` still have the same content in the work tree?*
(``ISSUE_20260924_the_projection_freshness_pairing_reads_tracked_head_content_only``,
three arms, each of which reported **fresh** while the tier ran ~93 ``[real]``
comparisons against a projection that did not describe the tree). Every arm has a
test below, and each is paired with its **quiet** twin -- a gitignored file, an
edit to a module nothing imports -- because the constraint on widening this check
is not coverage but direction: an alarm that is always on is the failure
``scripts/projection_provenance.py`` already wrote down.

The mutation shadow's coupling gets the last two tests, and they are the ones
that are not about a synthetic tree: the check runs under
``scripts/run_mutation_witness_tests.mjs`` with ``--work-tree=<shadow>``, and a
path the input set names that the shadow does not hold reads as a *deletion* --
red on the clean run, with every ``fast`` witness then reporting
``TIER_ALREADY_RED`` for a reason absent from its own output. **Both arms of
that preflight are driven, and both assert on what is PRINTED rather than on the
exit code alone** -- for one commit the refusal arm exited non-zero by
*crashing*, which is indistinguishable from refusing if all you read is the code
(review, 2026-09-30).

Handoff: ``projection_freshness_pairs_with_the_tree`` (2026-09-30).
"""

from __future__ import annotations

import io
import json
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK = REPO_ROOT / "scripts" / "projection_freshness.cjs"
WITNESS_RUNNER = REPO_ROOT / "scripts" / "run_mutation_witness_tests.mjs"

#: The builder the synthetic stamp names, and the two repo-local modules it
#: imports. Written in the FIXTURE, which is the one place a module list is
#: legitimate: these files are the model tree's contents, not a claim about this
#: repo's.
BUILDER = "scripts/build_viewer_projection.py"

TREE = {
    # Only the patterns the fence needs. The real .gitignore is 80 lines; what
    # matters to this check is that `--exclude-standard` has something to read.
    ".gitignore": "__pycache__/\n*.pyc\ndata/\n",
    "docs/tolerance_stacks/stack_a.json": '{"schema": "stack/v0"}\n',
    # The import forms the real builders use, including the parenthesised one
    # that the closure walker has to follow past its opening paren.
    BUILDER: (
        "import sys\n"
        "import projection_provenance as prov\n"
        "from tolerance_stack.stack import (\n"
        "    fold,\n"
        "    Term,\n"
        ")\n"
    ),
    "scripts/projection_provenance.py": 'SCHEMA = "provenance/v0"\n',
    # Present, committed, and imported by nothing -- the quiet twin for the
    # import-closure arm.
    "scripts/unrelated.py": "VALUE = 1\n",
    "tolerance_stack/__init__.py": "from tolerance_stack.stack import fold\n",
    "tolerance_stack/stack.py": "def fold():\n    return 0\n\n\nTerm = tuple\n",
}


def _node() -> str:
    node = shutil.which("node")
    if not node:
        pytest.fail(
            "node is not on PATH, so scripts/projection_freshness.cjs was never "
            "run -- which is not the same as passing. node is already a hard "
            "requirement of tests/test_viewer_js_suite.py."
        )
    return node


def _git(cwd: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    assert proc.returncode == 0, f"git {' '.join(args)} failed:\n{proc.stderr}"
    return proc.stdout.strip()


def _write(root: Path, rel: str, text: str) -> Path:
    full = root / rel
    full.parent.mkdir(parents=True, exist_ok=True)
    # LF, explicitly: the fixture's content must not depend on the checkout's
    # autocrlf setting, and a stray CRLF here would show up as content drift.
    with io.open(full, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return full


def _stamp(root: Path, head_sha: str, **overrides: object) -> dict:
    """A provenance stamp of the shape ``projection_provenance.stamp`` writes."""
    posix = root.resolve().as_posix()
    block = {
        "schema": "joby.tolerance_stack/projection_provenance/v0",
        "built_at": "2026-09-30T00:00:00+00:00",
        "built_by": BUILDER,
        "repo_root": posix,
        "stacks_dir": posix + "/docs/tolerance_stacks",
        "branch": "handoff/synthetic",
        "head_sha": head_sha,
        "dirty": False,
        "trunk": "master",
        "trunk_sha": head_sha,
        "behind_trunk": 0,
    }
    block.update(overrides)
    return block


def _project(root: Path, stamp: dict) -> None:
    """Write ``data/projections/viewer/results.json`` carrying ``stamp``."""
    _write(
        root,
        "data/projections/viewer/results.json",
        json.dumps({"stacks": [], "provenance": stamp}, indent=1) + "\n",
    )


def _commit_tree(root: Path, files: dict) -> Path:
    """A committed synthetic repo of ``files`` with a projection stamped from HEAD."""
    root.mkdir(parents=True, exist_ok=True)
    for rel, text in files.items():
        _write(root, rel, text)
    _git(root, "init", "--quiet")
    _git(root, "config", "user.email", "agent@example.invalid")
    _git(root, "config", "user.name", "synthetic tree")
    _git(root, "add", "--all")
    _git(root, "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "the model tree")
    _project(root, _stamp(root, _git(root, "rev-parse", "HEAD")))
    return root


@pytest.fixture()
def tree(tmp_path: Path) -> Path:
    """A committed synthetic repo with a projection stamped from its own HEAD."""
    return _commit_tree(tmp_path / "model", TREE)


def _verdict(root: Path) -> dict:
    proc = subprocess.run(
        [_node(), str(CHECK), "--repo", str(root), "--tree", str(root), "--json"],
        cwd=str(root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    assert proc.stdout, f"the check printed nothing (stderr:\n{proc.stderr})"
    verdict = json.loads(proc.stdout)
    # The exit code and the verdict are one fact; a caller that reads only one
    # of them must not be able to disagree with a caller that reads the other.
    assert (proc.returncode == 0) is bool(verdict["fresh"]), (
        f"exit {proc.returncode} against fresh={verdict['fresh']!r}"
    )
    return verdict


def _inputs(root: Path) -> list[str]:
    proc = subprocess.run(
        [_node(), str(CHECK), "--repo", str(root), "--tree", str(root), "--inputs"],
        cwd=str(root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


# --------------------------------------------------------------------------- #
# the clean tree, and what the input set is derived from                      #
# --------------------------------------------------------------------------- #

def test_a_projection_built_from_this_tree_is_paired(tree: Path) -> None:
    verdict = _verdict(tree)
    assert verdict["fresh"], verdict["why"]
    assert verdict["paired"] == [
        "results.json @ " + _git(tree, "rev-parse", "HEAD")[:12]
    ]


def test_the_input_set_is_the_stamp_plus_the_builders_import_closure(tree: Path) -> None:
    # The stamp's source directory, the script it names, the two repo-local
    # modules that script imports -- one reached through a parenthesised
    # multi-line `from ... import (`, so the walker is not just reading the
    # single-line form -- and the PACKAGE directory rather than the one module
    # inside it that resolved. `scripts/unrelated.py` is committed and imported
    # by nothing, so it is not here; `sys` is not in the tree, so it is not
    # here either.
    assert _inputs(tree) == [
        "docs/tolerance_stacks",
        BUILDER,
        "scripts/projection_provenance.py",
        "tolerance_stack",
    ]


# --------------------------------------------------------------------------- #
# arm 1: an untracked file in a globbed input directory                       #
# --------------------------------------------------------------------------- #

def test_an_untracked_file_in_a_globbed_input_directory_is_drift(tree: Path) -> None:
    # Measured in the 2026-09-24 review against the real tree: dropping
    # `docs/tolerance_stacks/ZZZ_probe.json` in left the banner reading
    # "projection paired with this tree" and the total at 516/516. The builder
    # globs the directory (`stacks_dir.glob("stack_*.json")`), so this file is
    # an input the projection was built without.
    _write(tree, "docs/tolerance_stacks/stack_zzz_probe.json", '{"schema": "x"}\n')
    verdict = _verdict(tree)
    assert not verdict["fresh"], "an untracked input file read as paired"
    assert "untracked" in verdict["why"]
    assert "stack_zzz_probe.json" in verdict["why"]


def test_a_gitignored_file_in_an_input_directory_is_not_drift(tree: Path) -> None:
    # The fence. `dirty` counted untracked files once and lit the viewer's alarm
    # box on every build from the documented invocation, which is why this arm
    # is asked with `--exclude-standard` rather than by listing the directory.
    _write(tree, "docs/tolerance_stacks/__pycache__/cached.pyc", "not source\n")
    verdict = _verdict(tree)
    assert verdict["fresh"], verdict["why"]


# --------------------------------------------------------------------------- #
# arm 2: a stamp that says the tree that built it was dirty                   #
# --------------------------------------------------------------------------- #

def test_a_dirty_stamp_is_not_paired(tree: Path) -> None:
    # `projection_provenance.stamp` records `dirty` precisely because
    # "head_sha does not identify the code that ran"; the 2026-09-24 reader read
    # every other field of the stamp and not this one, so a projection built out
    # of uncommitted edits, read later from a clean tree at the same sha,
    # diffed empty and reported fresh.
    _project(tree, _stamp(tree, _git(tree, "rev-parse", "HEAD"), dirty=True))
    verdict = _verdict(tree)
    assert not verdict["fresh"], "a dirty-tree build read as paired"
    assert "dirty: true" in verdict["why"]


def test_a_dirty_field_of_null_is_not_by_itself_drift(tree: Path) -> None:
    # `null` is "git could not be asked", and it only ever arrives alongside a
    # `head_sha` of null -- which the unstamped arm already refuses. Treating it
    # as drift here would redden a stamp whose other half already answers.
    _project(tree, _stamp(tree, _git(tree, "rev-parse", "HEAD"), dirty=None))
    verdict = _verdict(tree)
    assert verdict["fresh"], verdict["why"]


# --------------------------------------------------------------------------- #
# arm 3: a module the builder imports, which no stamp names                   #
# --------------------------------------------------------------------------- #

def test_an_edit_to_a_module_the_builder_imports_is_drift(tree: Path) -> None:
    # The measured instance: `scripts/build_topology_projection.py` imports
    # `projection_provenance`, `build_viewer_projection` and
    # `build_viewer_crops`, and none of those is in any stamp. An edit to one
    # changes what a rebuild writes into `topologies.json` and used to leave it
    # reading fresh.
    _write(tree, "scripts/projection_provenance.py", 'SCHEMA = "provenance/v1"\n')
    verdict = _verdict(tree)
    assert not verdict["fresh"], "an edit to an imported module read as paired"
    assert "scripts/projection_provenance.py" in verdict["why"]


def test_a_builder_missing_from_the_tree_is_not_paired(tree: Path) -> None:
    # Found in review, 2026-09-30. The hand-written path list this derivation
    # replaced pushed `built_by` UNCONDITIONALLY, so a renamed or deleted
    # builder showed up as a deletion in the diff. Deriving the set by walking
    # the closure and keeping only what came back lost that: `importClosure`
    # reads files, an unreadable entry contributes nothing, and a projection
    # whose builder is not in the tree read `paired with this tree` -- with the
    # closure of every OTHER projection that imports it quietly narrowing in the
    # same run. `built_by` is seeded before the walk for exactly this.
    (tree / BUILDER).unlink()
    verdict = _verdict(tree)
    assert not verdict["fresh"], "a projection whose builder is gone read as paired"
    assert BUILDER in verdict["why"]


def test_a_module_the_builder_imports_going_missing_is_not_paired(tree: Path) -> None:
    # The same defect one site over, and the reason the fix is not just
    # "seed `built_by`". `scripts/projection_provenance.py` is no projection's
    # `built_by` and every builder's import: resolving imports against the work
    # tree alone meant renaming it dropped it from every input set and all
    # three real projections reported paired. Resolving against `<sha>`'s
    # tracked listing as well (`treeAt`) is what keeps a module that WAS local
    # at the stamped commit in the set, where its disappearance is drift.
    (tree / "scripts" / "projection_provenance.py").unlink()
    verdict = _verdict(tree)
    assert not verdict["fresh"], "a renamed imported module read as paired"
    assert "scripts/projection_provenance.py" in verdict["why"]


def test_a_third_party_import_stays_invisible(tree: Path) -> None:
    # The twin, and the reason the union above cannot simply be "every name an
    # import statement mentions". `fitz` (PyMuPDF) is imported by the real crop
    # builder and is local at neither end, so it must contribute nothing --
    # otherwise the input set names a path that is never in the tree and the
    # check is red on every clean run forever.
    _write(tree, BUILDER, "import fitz\nimport projection_provenance as prov\n")
    _git(tree, "add", "--all")
    _git(tree, "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "import a stranger")
    _project(tree, _stamp(tree, _git(tree, "rev-parse", "HEAD")))
    assert "fitz" not in " ".join(_inputs(tree))
    verdict = _verdict(tree)
    assert verdict["fresh"], verdict["why"]


def test_an_untracked_file_in_a_derived_package_directory_is_not_drift(tree: Path) -> None:
    # The fence, on the sharpest edge of question 4. Two kinds of directory sit
    # in the input set: the source directory the STAMP names, which a builder
    # really does glob a new file out of, and a PACKAGE the closure derived. A
    # new module in a package becomes an input only when some tracked file
    # starts importing it, and that edit is in the diff -- so asking question 4
    # of the package took all three real projections stale on one scratch file
    # nothing imports, and printed "rebuild the projections" as the remedy
    # (measured in review, 2026-09-30). Its twin two tests up -- the same file
    # in the stamp's own directory -- must stay loud.
    _write(tree, "tolerance_stack/zzz_scratch.py", "X = 1\n")
    verdict = _verdict(tree)
    assert verdict["fresh"], verdict["why"]


def test_a_relative_import_is_followed_out_of_its_package(tmp_path: Path) -> None:
    # `from . import x` resolved to nothing until review, 2026-09-30 -- the one
    # import form the closure could not see, in a derivation whose whole claim
    # is that it replaces a hand list. No builder in this repo writes it today,
    # which is why it needs a tree of its own to be witnessed at all: the chain
    # here reaches `second_pkg` ONLY through the relative import in
    # `tolerance_stack/__init__.py`.
    root = _commit_tree(tmp_path / "relative", {
        ".gitignore": "__pycache__/\ndata/\n",
        "docs/tolerance_stacks/stack_a.json": '{"schema": "stack/v0"}\n',
        BUILDER: "import tolerance_stack\n",
        "tolerance_stack/__init__.py": "from . import stack\n",
        "tolerance_stack/stack.py": "from second_pkg.core import thing\n",
        "second_pkg/__init__.py": "",
        "second_pkg/core.py": "thing = 1\n",
    })
    assert "second_pkg" in _inputs(root), (
        "the closure did not follow `from . import stack`, so it never reached "
        "the package that module imports"
    )


def test_an_edit_to_a_module_nothing_imports_is_not_drift(tree: Path) -> None:
    # The fence, again, and the reason the input set is an import closure rather
    # than `scripts/`: a tracked file in the same directory that no builder
    # reaches cannot change what a rebuild writes.
    _write(tree, "scripts/unrelated.py", "VALUE = 2\n")
    verdict = _verdict(tree)
    assert verdict["fresh"], verdict["why"]


def test_an_edit_to_a_tracked_input_file_is_drift(tree: Path) -> None:
    # The arm the check was written for in the first place, kept here so the
    # widening above cannot quietly cost it.
    _write(tree, "docs/tolerance_stacks/stack_a.json", '{"schema": "stack/v1"}\n')
    verdict = _verdict(tree)
    assert not verdict["fresh"], "an edited tracked input read as paired"
    assert "stack_a.json" in verdict["why"]


def test_an_input_absent_from_the_work_tree_names_the_shadow(tree: Path) -> None:
    # A partial work tree -- which is what the mutation shadow is. The message
    # has to say so, because the alternative is an unexplained "1 of its input
    # file(s) differ" naming a file the reader can see is simply not there.
    #
    # The path removed here is one the STAMP names. A path the closure derives
    # cannot arrive at this arm -- the closure is walked in the work tree under
    # test, so removing `tolerance_stack/` removes it from the input set rather
    # than from the tree it names. That is a silent narrowing, not a false red,
    # and the thing that covers it is the preflight in the test below: it
    # computes the input set from the FULL checkout and holds it against
    # SHADOWED, so a derived input the shadow would not hold is refused before
    # any tier runs.
    shutil.rmtree(tree / "docs" / "tolerance_stacks")
    verdict = _verdict(tree)
    assert not verdict["fresh"]
    assert "not in this work tree at all" in verdict["why"]
    assert "SHADOWED" in verdict["why"]


# --------------------------------------------------------------------------- #
# the coupling: SHADOWED against the input set this tree actually produces    #
# --------------------------------------------------------------------------- #

def _main_checkout() -> Path:
    """The checkout that owns ``data/`` -- a worktree's projections live there.

    ``--git-common-dir`` resolves to the main checkout's git dir wherever it is
    run, so this names that one place without hardcoding a path (the same
    derivation ``tests/test_viewer_js_suite.py`` uses).
    """
    try:
        common = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=30,
        )
    except OSError:
        return REPO_ROOT
    if common.returncode != 0 or not common.stdout.strip():
        return REPO_ROOT
    return Path(common.stdout.strip()).parent


def _preflight(data_root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [_node(), str(WITNESS_RUNNER),
         "--check-shadow-covers-projection-inputs", "--repo", str(data_root)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
    )


def test_the_mutation_shadow_covers_every_input_the_freshness_check_names() -> None:
    data_root = _main_checkout()
    proc = _preflight(data_root)
    # An exit code alone is not enough here, and that is the whole reason this
    # line exists: a node crash also exits non-zero, and for one commit this
    # preflight's refusal arm did exactly that inside a `const`'s temporal dead
    # zone while its own mutation witness reported WITNESSED over the wreckage
    # (review, 2026-09-30). Both arms assert on what is PRINTED.
    assert "ReferenceError" not in (proc.stdout + proc.stderr), (
        "the preflight crashed rather than answering:\n" + proc.stdout + proc.stderr
    )
    assert proc.returncode == 0, (
        "the mutation shadow would not hold every path the viewer tier's "
        "freshness check names, so that tier would be red on its CLEAN run and "
        "every `fast` witness would report TIER_ALREADY_RED:\n"
        + proc.stdout + proc.stderr
    )
    stamped = (data_root / "data" / "projections" / "viewer" / "results.json").exists()
    if stamped:
        assert "SHADOWED covers all" in proc.stdout, proc.stdout
    else:
        # Said out loud rather than passed over: with no projection under
        # `data_root` the input set is empty and this test asserted nothing
        # about SHADOWED. It is not a failure -- `data/` is gitignored by design
        # -- but it is not coverage either.
        assert "no stamped projection" in proc.stdout, proc.stdout


#: A path this repo really has and `SHADOWED` really does not copy. Used to
#: reach the preflight's refusal arm without editing `SHADOWED` (which is the
#: thing under test) -- `docs/reference/` is insert-only imported text, so it is
#: in no tier's read set and is a fair stand-in for the next input a derivation
#: reaches that nobody copied.
UNSHADOWED_INPUT = "docs/reference"


def test_the_shadow_coverage_refusal_names_the_path_and_the_remedy(tmp_path: Path) -> None:
    """The preflight's FAILING arm, asserted on what it prints.

    The success arm touches no module-level constant and the refusal arm does,
    so for one commit this printed two lines and then
    ``ReferenceError: Cannot access 'MISS' before initialization`` exactly where
    the remedy goes -- a node stack trace in place of reader-facing copy, on the
    one surface the lesson and the reviewer checklist both advertise. The
    mutation witness could not see it either, because a crash exits non-zero
    just like a refusal does. So this drives the arm directly, with a data root
    whose stamp names a real path ``SHADOWED`` does not copy.
    """
    data_root = tmp_path / "doctored"
    stamp = _stamp(REPO_ROOT, "0" * 40)
    # The source directory is found BY SHAPE -- an absolute path under the
    # recorded repo root -- so pointing `stacks_dir` at an unshadowed directory
    # of this repo is all it takes to produce a gap.
    stamp["stacks_dir"] = REPO_ROOT.as_posix() + "/" + UNSHADOWED_INPUT
    stamp["built_by"] = "scripts/build_viewer_projection.py"
    _project(data_root, stamp)

    proc = _preflight(data_root)
    out = proc.stdout + proc.stderr
    assert "ReferenceError" not in out, (
        "the refusal arm crashed instead of printing its remedy:\n" + out
    )
    assert proc.returncode == 1, out
    assert proc.stderr == "", f"the refusal arm wrote to stderr:\n{proc.stderr}"
    # The path, the consequence, and the remedy. The crash printed the first and
    # lost the other two, so the discriminator is the LAST paragraph: it is
    # emitted after the `MISS` reference that threw. The wording of the
    # consequence itself is not asserted -- that sentence is `MISS`'s
    # vocabulary, and a test restating it would be the hand-copy this repo keeps
    # paying for.
    assert UNSHADOWED_INPUT in proc.stdout, proc.stdout
    assert "DELETION" in proc.stdout, proc.stdout
    assert "SHADOWED" in proc.stdout, proc.stdout
    assert "run_mutation_witness_tests.mjs" in proc.stdout, proc.stdout


# --------------------------------------------------------------------------- #
# the readers' door: --files, --extra, and tests/projection_freshness.py      #
# --------------------------------------------------------------------------- #
# ``a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click``
# (2026-12-02): the pytest and annotate readers of the OTHER projection
# directories ask the same check, naming their own file and the tracked paths
# they pair it with.

FRAMES_REL = "feature-geometry/frames.json"


def _frames(root: Path, stamp: dict) -> None:
    posix = root.resolve().as_posix()
    _write(root, "data/projections/" + FRAMES_REL,
           json.dumps({"edges": [], "provenance": dict(
               stamp, fits_dir=posix + "/data/projections/feature-geometry")}) + "\n")


def _ask(root: Path, *args: str) -> dict:
    proc = subprocess.run(
        [_node(), str(CHECK), "--repo", str(root), "--tree", str(root), "--json", *args],
        cwd=str(root), capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=120)
    return json.loads(proc.stdout)


def test_a_stamp_naming_data_is_an_output_directory_not_an_input(tree: Path) -> None:
    # frames.json's stamp names `fits_dir` under data/, which is gitignored and
    # absent from a worktree; counting it made every worktree read stale.
    _frames(tree, _stamp(tree, _git(tree, "rev-parse", "HEAD")))
    verdict = _ask(tree, "--files", FRAMES_REL)
    assert verdict["fresh"], verdict["why"]
    assert verdict["paired"] == [FRAMES_REL + " @ " + _git(tree, "rev-parse", "HEAD")[:12]]


def test_an_extra_input_the_caller_names_is_drift_when_it_moves(tree: Path) -> None:
    _frames(tree, _stamp(tree, _git(tree, "rev-parse", "HEAD")))
    assert _ask(tree, "--files", FRAMES_REL, "--extra", "docs/tolerance_stacks")["fresh"]
    _write(tree, "docs/tolerance_stacks/stack_a.json", '{"schema": "stack/v1"}\n')
    verdict = _ask(tree, "--files", FRAMES_REL, "--extra", "docs/tolerance_stacks")
    assert not verdict["fresh"]
    assert any("stack_a.json" in line and "built from" in line for line in verdict["stale"])


def test_the_pytest_door_returns_none_when_paired_and_a_reason_when_not(
        tree: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from tests import projection_freshness as door

    monkeypatch.setattr(door, "_ask", door._ask.__wrapped__)
    projection = tree / "data" / "projections" / "viewer" / "results.json"
    assert door.stale_reason(projection, tree=tree) is None
    _write(tree, "docs/tolerance_stacks/stack_a.json", '{"schema": "stack/v1"}\n')
    reason = door.stale_reason(projection, tree=tree)
    sha = _git(tree, "rev-parse", "HEAD")[:12]
    assert reason and sha in reason and "stack_a.json" in reason
    # Absent is the caller's own skip, not a stale answer.
    assert door.stale_reason(tree / "data" / "projections" / "nowhere.json", tree=tree) is None


def test_a_stale_source_makes_the_smallest_chain_claim_unavailable(tree: Path) -> None:
    from tests import claims_registry as cr

    _write(tree, "data/projections/viewer/topologies.json", json.dumps(
        {"topologies": [], "provenance": _stamp(tree, _git(tree, "rev-parse", "HEAD"))}))
    _write(tree, "docs/tolerance_stacks/stack_a.json", '{"schema": "stack/v1"}\n')
    claim = cr.Claim(path="x.md", line=1, metric="smallest_chain",
                     fields={"topology": "t", "studies": "s", "value": "s1"})
    outcome = cr._derive_smallest_chain(claim, tree)
    assert outcome.status == cr.UNAVAILABLE, outcome
    assert "not built from this tree" in outcome.detail
