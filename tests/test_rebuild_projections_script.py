"""``scripts/rebuild_projections.ps1`` -- the kill-a-leg test.

The handoff's definition of done is explicit: with drawing-checker's
interpreter path made unreachable (a test seam, not a real rename), the
script must exit non-zero and name what's missing, and it must do so
**before** building anything -- a rebuild that quietly skips crops and
leaves crops.json stale is the exact failure this script exists to prevent
(``docs/sessions/lessons/LESSONS_20260908_projections_rebuild_script.md``).

This drives the real script with real ``powershell.exe`` rather than parsing
it, the same "the script, not the predicate" rule
``tests/test_projection_provenance.py`` uses for the provenance gate. ``
-RepoRoot`` is pinned at the MAIN checkout so the *first* preflight check
(tolstack's own interpreter) passes and the failure exercised is specifically
the drawing-checker leg, not an artifact of running from a worktree copy of
this script (which has no ``venv-win`` of its own and would fail the first
check instead).

Handoff: projections_rebuild_script (2026-09-08).
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "rebuild_projections.ps1"
MAIN_CHECKOUT = Path(r"C:\workspace\tolstack")

pytestmark = pytest.mark.skipif(
    shutil.which("powershell") is None, reason="powershell is not on PATH"
)


def rail_steps(text: str) -> list[tuple[str, str, str]]:
    """The rail's one step list ``$Steps``, as (name, exe, script) in order."""
    steps = re.findall(r'@\{ Name = "([^"]+)"; Key = "[^"]+"; Exe = "(\w+)"; Script = "([^"]+)"', text)
    assert steps, "no $Steps entries found -- this reader has drifted"
    return steps


def run_script(*extra_args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "powershell",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(SCRIPT),
            "-RepoRoot",
            str(MAIN_CHECKOUT),
            *extra_args,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


@pytest.mark.skipif(
    not (MAIN_CHECKOUT / "venv-win" / "Scripts" / "python.exe").exists(),
    reason="the main checkout's venv-win is not present on this machine",
)
def test_a_missing_drawing_checker_interpreter_is_refused_and_named():
    bogus = MAIN_CHECKOUT / "venv-win" / "Scripts" / "does_not_exist.exe"
    assert not bogus.exists()
    proc = run_script("-DrawingCheckerPython", str(bogus))
    combined = proc.stdout + proc.stderr
    assert proc.returncode != 0
    assert str(bogus) in combined
    # It refused before building anything, and "anything" includes the two
    # steps that need neither drawing-checker nor PyMuPDF: the vocabulary
    # generation (step 0, which writes a TRACKED file) and the topology
    # projection. A preflight that lets the cheap steps through first is a
    # preflight that leaves the tree half-rebuilt when it refuses.
    assert "js vocabulary" not in combined
    assert "topology projection" not in combined


def test_the_script_itself_declares_no_cmdletbinding():
    """Regression pin for the bug this script was authored around.

    ``[CmdletBinding()]`` makes Windows PowerShell 5.1 evaluate a parameter
    default expression referencing ``$PSScriptRoot`` before the automatic
    variable is populated, so ``-RepoRoot``'s default silently binds to ``""``
    instead of the script's own directory. Discovered empirically while
    writing this script (no public doc found describing it); this test is
    the guard against a future edit re-adding the attribute.
    """
    lines = SCRIPT.read_text(encoding="utf-8").splitlines()
    assert not any(line.strip() == "[CmdletBinding()]" for line in lines)


def test_the_js_vocabulary_is_regenerated_on_this_rail_and_first():
    """Step 0, and its order, read out of the script rather than from prose.

    ``apps/viewer/vocab.gen.js`` is the other thing Python derives for the
    viewer, and it is on this rail rather than a second one for the reason the
    script's own ``.DESCRIPTION`` gives: a second rail for one command is how
    two rails come to disagree about which tree they were run against.

    Its order is load-bearing in one direction only: it is cheap, it reads
    nothing under ``data/``, and it writes a tracked file -- so a run that stops
    at the crops leg has still left the vocabulary correct. Running it after a
    projection would throw that away for nothing.

    Read as a step invocation, not as a mention: the script names the file in
    its docstring too, and a scan that matched prose would pass on a rail that
    only *talks* about the generator. Driving the real script is not an option
    here the way it is for the kill-a-leg test above -- a successful run would
    rebuild the main checkout's projections as a side effect of a test.
    """
    text = SCRIPT.read_text(encoding="utf-8")
    steps = rail_steps(text)
    assert steps, "no Invoke-Step calls found -- this reader has drifted"
    names = [name for name, _, _ in steps]
    scripts = {name: script for name, _, script in steps}
    interpreters = {name: exe for name, exe, _ in steps}

    assert names[0] == "js vocabulary", (
        f"the vocabulary generation must be the first step; the rail runs {names}"
    )
    assert scripts["js vocabulary"] == "generate_js_vocabulary.py"
    # tolstack's own interpreter, not drawing-checker's: the generator is
    # stdlib-only and must not acquire a dependency on the venv that exists for
    # PyMuPDF.
    assert interpreters["js vocabulary"] == "tol"


def test_the_kinematic_projection_is_built_on_this_rail_and_last():
    """``build_kinematic_projection.py`` is on the rail since 2026-10-20 (handoff
    ``the_viewer_shows_a_kinematic_study``: the viewer reads its output), with
    tolstack's own interpreter, and LAST -- it is the leg that reads a
    gitignored input the page-wide legs do not (the linkage sweeps), so a
    refusal there must not leave the projections the whole page needs
    half-built. From 2026-12-01 the feature sensitivities followed it, reading
    its first cut; since 2026-12-04 they come just before it, because the study
    is composed from them and they fold the first cut themselves (handoff
    ``the_study_is_composed_from_features_and_a_row_opens``). Its file is among
    the stamps the script prints at the end, too.

    Read as step invocations, for the reason the vocabulary test above gives.
    """
    text = SCRIPT.read_text(encoding="utf-8")
    steps = rail_steps(text)
    assert steps[-1] == ("kinematic projection", "tol",
                         "build_kinematic_projection.py"), steps
    assert steps[-2] == ("feature sensitivities", "tol",
                         "build_feature_sensitivities.py"), steps
    stamps = re.search(r"\$Projections = @\(([^)]*)\)", text)
    assert stamps and r"kinematic\kinematic_studies.json" in stamps.group(1)


def test_the_rails_last_output_is_the_kinematic_report():
    """The rebuild's closing lines say which kinematic studies did not build
    (2026-10-21): the builder's ``--report``, invoked after the stamps and
    immediately before the script's ``exit 0``, so nothing prints after it.
    Read out of the script for the reason the step tests above give -- a real
    run would rebuild the main checkout's projections."""
    text = SCRIPT.read_text(encoding="utf-8")
    stamps = text.index('Write-Host "==> provenance stamps"')
    report = re.search(r'\$reportArgs = @\(\(Join-Path \$ScriptsDir '
                       r'"build_kinematic_projection\.py"\), "--report"\)\s*\n'
                       r'if \(\$DataRoot\)[^\n]*\n& \$TolstackPython @reportArgs\s*\n\s*exit 0\s*$',
                       text)
    assert report, "the kinematic --report is not the rail's last command"
    assert report.start() > stamps


def test_the_feature_identity_bindings_are_built_on_this_rail():
    """``build_feature_identity_projection.py`` is on the rail since 2026-11-08
    (handoff ``the_bindings_projection_folds_the_events_jeff_accepted``). It was
    not, so when the builder refused the live log nothing went red, and the
    ``bindings.json`` the annotator reads on every load stayed three days stale
    -- Jeff's accepts gone after each reload. On the rail, a refused log stops
    the rebuild. With tolstack's own interpreter, before the kinematic leg (the
    rail's last), and its file among the stamps.

    Read as step invocations, for the reason the vocabulary test above gives.
    """
    text = SCRIPT.read_text(encoding="utf-8")
    steps = rail_steps(text)
    built = [(name, exe) for name, exe, script in steps
             if script == "build_feature_identity_projection.py"]
    assert built == [("feature identity bindings", "tol")], steps
    names = [name for name, _, _ in steps]
    assert names.index("feature identity bindings") < names.index("kinematic projection")
    stamps = re.search(r"\$Projections = @\(([^)]*)\)", text)
    assert stamps and r"feature-identity\bindings.json" in stamps.group(1)


def test_the_feature_fits_are_built_on_this_rail_after_the_bindings():
    """``fit_bound_features.py`` is on the rail since 2026-11-15 (handoff
    ``the_rebuild_rail_runs_the_fit``). linkage reads ``fits.json`` directly and
    no rail rebuilt it, so it read whatever was last run by hand -- an empty
    build over eleven standing bindings, on 2026-11-13. It folds the binding log
    ``build_feature_identity_projection.py`` refuses on, so it runs after it,
    with tolstack's own interpreter, ahead of the kinematic leg; its file is
    among the stamps.

    Read as step invocations, for the reason the vocabulary test above gives.
    """
    text = SCRIPT.read_text(encoding="utf-8")
    steps = rail_steps(text)
    built = [(name, exe) for name, exe, script in steps if script == "fit_bound_features.py"]
    assert built == [("feature fits", "tol")], steps
    names = [name for name, _, _ in steps]
    assert names.index("feature identity bindings") < names.index("feature fits")
    assert names.index("feature fits") < names.index("kinematic projection")
    stamps = re.search(r"\$Projections = @\(([^)]*)\)", text)
    assert stamps and r"feature-geometry\fits.json" in stamps.group(1)


def test_the_feature_sensitivities_are_built_on_this_rail_before_the_kinematic_leg():
    """``build_feature_sensitivities.py`` reads ``frames.json`` and the sweep,
    so it runs after the frames, with tolstack's own interpreter and the main
    checkout's data root, and its file is among the stamps (handoff
    ``a_features_deviation_reaches_every_joint_on_its_body``). It folds the
    first cut itself, and the kinematic projection composes the study from it,
    so it runs BEFORE the kinematic leg (2026-12-04)."""
    text = SCRIPT.read_text(encoding="utf-8")
    steps = rail_steps(text)
    built = [(name, exe) for name, exe, script in steps
             if script == "build_feature_sensitivities.py"]
    assert built == [("feature sensitivities", "tol")], steps
    names = [name for name, _, _ in steps]
    assert names.index("feature frames") < names.index("feature sensitivities")
    assert names.index("feature sensitivities") < names.index("kinematic projection")
    stamps = re.search(r"\$Projections = @\(([^)]*)\)", text)
    assert stamps and r"feature-geometry\sensitivities.json" in stamps.group(1)


def test_the_feature_frames_are_built_on_this_rail_after_the_fits():
    """``build_feature_frames.py`` reads ``fits.json``, so it runs after the
    fits, with tolstack's own interpreter and ahead of the kinematic leg, and
    its file is among the stamps (handoff
    ``a_bound_feature_has_a_frame_a_footprint_and_a_length``)."""
    text = SCRIPT.read_text(encoding="utf-8")
    steps = rail_steps(text)
    built = [(name, exe) for name, exe, script in steps if script == "build_feature_frames.py"]
    assert built == [("feature frames", "tol")], steps
    names = [name for name, _, _ in steps]
    assert names.index("feature fits") < names.index("feature frames")
    assert names.index("feature frames") < names.index("kinematic projection")
    stamps = re.search(r"\$Projections = @\(([^)]*)\)", text)
    assert stamps and r"feature-geometry\frames.json" in stamps.group(1)


def test_the_rail_is_one_list_of_twelve_steps_run_by_one_loop():
    """The order lives once (2026-12-12): a step is a row of ``$Steps`` and one
    ``foreach`` runs them, so there is no second place a step can be missed."""
    text = SCRIPT.read_text(encoding="utf-8")
    names = [name for name, _, _ in rail_steps(text)]
    assert names == [
        "js vocabulary", "topology projection", "viewer results projection",
        "part names projection", "viewer crops", "feature identity bindings",
        "feature fits", "feature frames", "contact suggestions", "model review",
        "feature sensitivities", "kinematic projection",
    ]
    assert len(set(names)) == len(names)
    assert text.count("Invoke-Step -Name") == 1, "a step is invoked outside the loop"
    assert "foreach ($step in $Steps)" in text


def test_every_builder_step_takes_the_data_root_when_one_is_given():
    """Under ``-DataRoot`` every step but the vocabulary (a tracked file) is handed
    ``--data-root``: one condition in the loop, plus the closing kinematic
    ``--report``. The four that always took it keep doing so."""
    text = SCRIPT.read_text(encoding="utf-8")
    assert re.search(r'\$DataRoot -and \$step\.Script -ne "generate_js_vocabulary\.py"', text)
    assert '$stepArgs += @("--data-root", $DataDir)' in text
    assert re.search(r'if \(\$DataRoot\) \{ \$reportArgs \+= @\("--data-root", \$DataDir\) \}', text)
    # every builder the rail runs is one that accepts the flag
    for _, _, script in rail_steps(text):
        if script != "generate_js_vocabulary.py":
            assert "--data-root" in (REPO_ROOT / "scripts" / script).read_text(encoding="utf-8"), script


def test_allow_older_tree_goes_only_to_builders_that_take_it():
    text = SCRIPT.read_text(encoding="utf-8")
    for name, _, script in rail_steps(text):
        row = re.search(r'Script = "%s"\s+DcRoot.*?Older = \$(true|false)' % re.escape(script), text)
        takes = "--allow-older-tree" in (REPO_ROOT / "scripts" / script).read_text(encoding="utf-8")
        assert (row.group(1) == "true") == takes, (name, script)


@pytest.mark.skipif(
    not (MAIN_CHECKOUT / "venv-win" / "Scripts" / "python.exe").exists(),
    reason="the main checkout's venv-win is not present on this machine",
)
def test_skip_refuses_a_name_not_on_the_list_before_building():
    proc = run_script("-Skip", "not a step")
    combined = proc.stdout + proc.stderr
    assert proc.returncode != 0
    assert "not a step" in combined and "contacts" in combined
    assert "==>" not in combined


def test_a_tree_needs_a_data_root():
    proc = run_script("-Tree", str(REPO_ROOT))
    assert proc.returncode != 0
    assert "-DataRoot" in proc.stdout + proc.stderr
    assert "==>" not in proc.stdout
