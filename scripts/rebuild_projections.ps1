<#
.SYNOPSIS
    Regenerates everything Python derives for the viewer, in order, from the
    MAIN checkout: the JS vocabulary module, then every viewer projection and the part names.

.DESCRIPTION
    Runs, in this order:
      0. venv-win\Scripts\python.exe scripts\generate_js_vocabulary.py
      1. venv-win\Scripts\python.exe scripts\build_topology_projection.py
      2. venv-win\Scripts\python.exe scripts\build_viewer_projection.py
      3. venv-win\Scripts\python.exe scripts\build_part_names_projection.py
      4. <drawing-checker's venv> scripts\build_viewer_crops.py
      5. venv-win\Scripts\python.exe scripts\build_feature_identity_projection.py
      6. venv-win\Scripts\python.exe scripts\fit_bound_features.py
      7. venv-win\Scripts\python.exe scripts\build_feature_frames.py
      8. venv-win\Scripts\python.exe scripts\build_contact_suggestions.py
      9. venv-win\Scripts\python.exe scripts\build_kinematic_projection.py
     10. venv-win\Scripts\python.exe scripts\build_feature_sensitivities.py
     11. venv-win\Scripts\python.exe scripts\build_model_review_projection.py
    (PyMuPDF lives only in drawing-checker's venv -- build_viewer_crops.py's own
    docstring says so, and that fallback stays intact here.)

    Step 5 is the feature-identity bindings
    (data\projections\feature-identity\bindings.json): the fold of every
    binding, proposal and answer in data\inbox\feature-identity\, which the
    annotator reads on every load. On this rail since 2026-11-08 (handoff
    the_bindings_projection_folds_the_events_jeff_accepted). Off it, a log the
    builder refused left a stale bindings.json behind and Jeff's accepts were
    gone on reload with nothing red; a refused log now stops the rebuild here.
    What it resolves rather than refuses prints as `note:` lines.

    Step 6 is the feature fits (data\projections\feature-geometry\fits.json):
    every standing binding fitted to a nominal, in the part's frame and per
    assembly occurrence. Read by linkage (linkage/vpa.py CAD_FITS_PATH), which
    had no rail rebuild it and read whatever was last run by hand (handoff
    the_rebuild_rail_runs_the_fit). AFTER feature identity, whose log it folds.
    It reads only gitignored inputs already declared under [tests]
    candidate_inputs. An empty build over a non-empty log prints a `warning:`
    line (exit stays 0).

    Step 7 is the feature frames (data\projections\feature-geometry\frames.json):
    a frame for every feature of the end-stop study -- its own fit's, its
    mate's across a fit, or none with the reason -- and the coverage table of
    what is left to bind, which it prints. AFTER the feature fits, which it
    reads (handoff a_bound_feature_has_a_frame_a_footprint_and_a_length).

    Step 8 is the contact suggestions
    (data\projections\feature-identity\contact_suggestions.json): which faces
    could be each gap edge's interface, read off the installed meshes. BEFORE
    the kinematic step, because that step copies it into the annotator's served
    read set, as it does the part names.

    The model review step (data\projections\viewer\model-review\: the
    Checklist's lines and the served copy of data\inbox\model-review\) runs
    after the contact suggestions and before the two legs below: AFTER the crops
    and the identity log, whose crop and binding each line carries, and on this
    side of the kinematic leg so a missing sweep cannot leave the Checklist
    unbuilt (handoff every_feature_and_edge_is_on_a_hit_list).

    Step 9 is the feature sensitivities
    (data\projections\feature-geometry\sensitivities.json): blade pitch per
    unit of each freedom of every feature the end-stop study names, derived
    from the frames, the models and the sweep, with the first cut's row beside
    each edge -- folded in-process from this tree, so it needs no kinematic
    projection (handoff a_features_deviation_reaches_every_joint_on_its_body;
    BEFORE the kinematic step since the_study_is_composed_from_features_and_a_
    row_opens, 2026-12-04, which composes the study from it).

    Step 10 is the kinematic studies' projection
    (data\projections\viewer\kinematic\, read by apps/viewer/views/kinematic.js
    since 2026-10-20), each study's first cut and, where the feature layer is
    its, the study composed from that layer beside it. LAST because it is the
    leg that reads a gitignored input the page-wide legs do not -- the linkage
    sweeps under data\inbox\linkage-sweeps\ -- and a refusal or a missing
    sweep there must not leave the projections the whole page needs
    half-built, and because it reads the feature layer step 9 writes.

    Step 0 is unlike the three below it in one way worth knowing. It writes a
    TRACKED file -- apps/viewer/vocab.gen.js, which both web apps read their
    vocabularies out of -- rather than something under the gitignored data/. So
    it is the one step whose output belongs in a commit, and the one step an
    agent working in a worktree can and should run on its own:

        venv-win\Scripts\python.exe scripts\generate_js_vocabulary.py

    It is on this rail anyway, because this script is the answer to "regenerate
    what Python derives" and a second rail for one command is how the two come
    to disagree about which tree they were run against. It is FIRST because it
    is the cheap one and it needs no data: a run that stops at the crops leg
    still leaves the vocabulary correct.

    Fails loud on any non-zero exit, including the provenance gate's exit 3 --
    --allow-older-tree is passed only under -AllowOlderTree (off by default), so
    a refused rebuild stays refused and is reported, not silently worked around.

    A SCRATCH BUILD, from any tree (the one line a handoff writes):

        powershell -ExecutionPolicy Bypass -File scripts\rebuild_projections.ps1 `
            -RepoRoot C:\workspace\tolstack -DataRoot <scratch>\data `
            -Tree <worktree> -AllowOlderTree

    -DataRoot sends every write (and the closing stamps and reports) under
    <scratch>\data instead of the main checkout's data\, so a branch can prove
    a projection-input change without touching what port 8000 serves; copy
    inbox, meshes and projections there first (robocopy, from PowerShell).
    -Tree runs <worktree>\scripts\... with the main checkout's interpreters.
    -Skip <step> leaves that projection as it is in -DataRoot and says so at the
    end. A run with none of the three is what it always was.

    Before building anything, checks that -Skip names only steps on the list and
    that BOTH interpreters exist. If
    drawing-checker's is missing, says exactly what is missing and exits
    non-zero without having built a thing: a rebuild that quietly skips crops
    because the second venv wasn't there re-arms the different-trees alarm this
    script exists to kill (see docs/sessions/lessons/
    LESSONS_20260908_projections_rebuild_script.md).

    On success, prints every projection's provenance stamp (branch, sha12,
    dirty, behind_trunk, and `inputs absent: n` in yellow when the gitignored
    inputs the builders read -- projection_provenance.READ_INPUTS -- are
    missing; announced, never refused, exit stays 0) so a caller can see at a glance whether they agree,
    and then, last, how many kinematic studies built and each one that did not
    with its reason. A study that did not build still exits 0 -- a checkout
    without the gitignored sweep inbox is a normal case -- so that closing
    line is the place the difference shows.

.PARAMETER RepoRoot
    tolstack's MAIN checkout (the interpreters, and by default the scripts and
    data\). Defaults to this script's own parent directory. A worktree copy of
    this script has no venv-win of its own, so running it from a worktree
    without -RepoRoot C:\workspace\tolstack fails the preflight check below
    -- correctly; venv-win and data/ exist only in the main checkout.

.PARAMETER DrawingCheckerPython
    drawing-checker's venv interpreter. Overriding this is the kill-a-leg test
    seam: point it at a path that does not exist to exercise the missing-leg
    failure without touching the real drawing-checker checkout.

.PARAMETER DrawingCheckerRoot
    drawing-checker's repo root, forwarded to build_viewer_crops.py's own
    --drawing-checker-root so an overridden -DrawingCheckerPython and the root
    it resolves runs against never disagree.

.PARAMETER DataRoot
    A data directory to build into instead of <RepoRoot>\data, forwarded to
    every builder as --data-root. Required with -Tree.

.PARAMETER Tree
    A worktree whose scripts\ are run (the interpreters stay the main
    checkout's). Needs -DataRoot: a worktree's own data\ is deleted with it.

.PARAMETER AllowOlderTree
    Forward --allow-older-tree to every builder that takes it, for a scratch
    build whose copied projections were built by trunk. Printed once.

.PARAMETER Skip
    Step keys (the Key column of $Steps: vocabulary, topology, viewer, part names, crops, identity, fits, frames, contacts, model review, sensitivities, kinematic) not to rebuild. The projection stays
    as it is in the data root and prints as SKIPPED beside the stamps.
#>
param(
    [string]$RepoRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$DrawingCheckerPython = "C:\workspace\drawing-checker\venv-win\Scripts\python.exe",
    [string]$DrawingCheckerRoot = "C:\workspace\drawing-checker",
    [string]$DataRoot = "",
    [string]$Tree = "",
    [switch]$AllowOlderTree,
    [string[]]$Skip = @()
)

# NOTE: this script deliberately declares no [CmdletBinding()]. Adding one
# makes Windows PowerShell 5.1 evaluate parameter default values (the
# $PSScriptRoot expressions above) before the automatic variable is populated,
# so $RepoRoot silently binds to "" instead of the script's own directory --
# discovered the hard way while writing this script; see the lesson file above.

$ErrorActionPreference = "Stop"

# --- the rail: ONE list, in order -------------------------------------------
#
# Exe: tol = tolstack's interpreter, dc = drawing-checker's. DcRoot: the builder
# takes --drawing-checker-root. Root: it always gets --data-root (the four that
# did before -DataRoot existed); every step but the vocabulary gets it under
# -DataRoot. Older: it takes --allow-older-tree. Out: the file it writes under
# the data root, which a -Skip leaves as copied (the vocabulary writes a tracked
# file, so it has none).
$Steps = @(
    @{ Name = "js vocabulary"; Key = "vocabulary"; Exe = "tol"; Script = "generate_js_vocabulary.py"
       DcRoot = $false; Root = $false; Older = $false; Out = $null },
    @{ Name = "topology projection"; Key = "topology"; Exe = "tol"; Script = "build_topology_projection.py"
       DcRoot = $true; Root = $false; Older = $true; Out = "projections\viewer\topologies.json" },
    @{ Name = "viewer results projection"; Key = "viewer"; Exe = "tol"; Script = "build_viewer_projection.py"
       DcRoot = $false; Root = $false; Older = $true; Out = "projections\viewer\results.json" },
    @{ Name = "part names projection"; Key = "part names"; Exe = "tol"; Script = "build_part_names_projection.py"
       DcRoot = $true; Root = $false; Older = $true; Out = "projections\parts\names.json" },
    @{ Name = "viewer crops"; Key = "crops"; Exe = "dc"; Script = "build_viewer_crops.py"
       DcRoot = $true; Root = $false; Older = $true; Out = "projections\viewer\crops.json" },
    @{ Name = "feature identity bindings"; Key = "identity"; Exe = "tol"; Script = "build_feature_identity_projection.py"
       DcRoot = $false; Root = $false; Older = $false; Out = "projections\feature-identity\bindings.json" },
    @{ Name = "feature fits"; Key = "fits"; Exe = "tol"; Script = "fit_bound_features.py"
       DcRoot = $false; Root = $true; Older = $true; Out = "projections\feature-geometry\fits.json" },
    @{ Name = "feature frames"; Key = "frames"; Exe = "tol"; Script = "build_feature_frames.py"
       DcRoot = $false; Root = $true; Older = $true; Out = "projections\feature-geometry\frames.json" },
    @{ Name = "contact suggestions"; Key = "contacts"; Exe = "tol"; Script = "build_contact_suggestions.py"
       DcRoot = $false; Root = $false; Older = $true; Out = "projections\feature-identity\contact_suggestions.json" },
    @{ Name = "model review"; Key = "model review"; Exe = "tol"; Script = "build_model_review_projection.py"
       DcRoot = $false; Root = $true; Older = $true; Out = "projections\viewer\model-review\checklist.json" },
    @{ Name = "feature sensitivities"; Key = "sensitivities"; Exe = "tol"; Script = "build_feature_sensitivities.py"
       DcRoot = $false; Root = $true; Older = $true; Out = "projections\feature-geometry\sensitivities.json" },
    @{ Name = "kinematic projection"; Key = "kinematic"; Exe = "tol"; Script = "build_kinematic_projection.py"
       DcRoot = $false; Root = $false; Older = $true; Out = "projections\viewer\kinematic\kinematic_studies.json" }
)

$StepNames = @($Steps | ForEach-Object { $_.Key })
$unknown = @($Skip | Where-Object { $StepNames -notcontains $_ })
if ($unknown.Count -gt 0) {
    Write-Error -ErrorAction Continue (
        "-Skip names no step: $($unknown -join ', '). The steps are: " +
        "$($StepNames -join ', '). Nothing has been built."
    )
    exit 1
}

if ($Tree -and -not $DataRoot) {
    Write-Error -ErrorAction Continue (
        "-Tree runs a worktree's scripts, whose own data\ is deleted with the " +
        "worktree -- pass -DataRoot <dir> too. Nothing has been built."
    )
    exit 1
}

$TolstackPython = Join-Path $RepoRoot "venv-win\Scripts\python.exe"
$ScriptsDir = Join-Path $(if ($Tree) { $Tree } else { $RepoRoot }) "scripts"
$DataDir = if ($DataRoot) { $DataRoot } else { Join-Path $RepoRoot "data" }

if (-not (Test-Path $TolstackPython)) {
    Write-Error -ErrorAction Continue (
        "tolstack's own interpreter is missing at $TolstackPython -- venv-win " +
        "exists only in the main checkout (C:\workspace\tolstack). Pass " +
        "-RepoRoot C:\workspace\tolstack, with -Tree <worktree> -DataRoot <dir> " +
        "to build a worktree's scripts into a scratch root. Nothing has been built."
    )
    exit 1
}

if (-not (Test-Path $DrawingCheckerPython)) {
    Write-Error -ErrorAction Continue (
        "drawing-checker's interpreter is missing at $DrawingCheckerPython -- " +
        "PyMuPDF lives only there, and build_viewer_crops.py needs it to render " +
        "drawing crops. A rebuild that skipped crops here and left crops.json " +
        "stale is exactly the failure this script exists to prevent, so nothing " +
        "has been built. Install drawing-checker's venv (its setup.ps1) or pass " +
        "-DrawingCheckerPython to point at the real one."
    )
    exit 1
}

if ($AllowOlderTree) {
    Write-Host "-AllowOlderTree was passed: the provenance gate will not refuse an older tree."
}

function Invoke-Step {
    param(
        [string]$Name,
        [string]$Exe,
        [string[]]$Arguments
    )
    Write-Host ""
    Write-Host "==> $Name"
    Write-Host "    $Exe $($Arguments -join ' ')"
    & $Exe @Arguments
    $code = $LASTEXITCODE
    if ($code -ne 0) {
        Write-Error -ErrorAction Continue (
            "$Name exited $code -- stopping here. Nothing after this step ran."
        )
        exit $code
    }
}

foreach ($step in $Steps) {
    if ($Skip -contains $step.Key) { continue }
    $stepArgs = @((Join-Path $ScriptsDir $step.Script))
    if ($step.DcRoot) { $stepArgs += @("--drawing-checker-root", $DrawingCheckerRoot) }
    if ($step.Root -or ($DataRoot -and $step.Script -ne "generate_js_vocabulary.py")) {
        $stepArgs += @("--data-root", $DataDir)
    }
    if ($AllowOlderTree -and $step.Older) { $stepArgs += "--allow-older-tree" }
    $exe = if ($step.Exe -eq "dc") { $DrawingCheckerPython } else { $TolstackPython }
    Invoke-Step -Name $step.Name -Exe $exe -Arguments $stepArgs
}

# --- provenance stamps, so a caller can see at a glance whether they agree --

$ProjDir = Join-Path $DataDir "projections\viewer"
$Projections = @("topologies.json", "results.json", "crops.json",
    "kinematic\kinematic_studies.json", "..\feature-identity\bindings.json",
    "..\feature-geometry\fits.json", "..\feature-geometry\frames.json",
    "..\feature-geometry\sensitivities.json", "model-review\checklist.json")

Write-Host ""
Write-Host "==> provenance stamps"
foreach ($name in $Projections) {
    $path = Join-Path $ProjDir $name
    $doc = Get-Content $path -Raw | ConvertFrom-Json
    $p = $doc.provenance
    $sha12 = if ($p.head_sha) { $p.head_sha.Substring(0, 12) } else { "?" }
    $behind = if ($null -eq $p.behind_trunk) { "null" } else { $p.behind_trunk }
    Write-Host ("    {0,-34} branch={1} sha12={2} dirty={3} behind_trunk={4}" -f `
        $name, $p.branch, $sha12, $p.dirty, $behind) -NoNewline
    # Announced, never refused: a rebuild over missing gitignored inputs still
    # exits 0, but its stamp says so (provenance.inputs_absent).
    $absent = @($p.inputs_absent)
    if ($absent.Count -gt 0) {
        Write-Host (" inputs absent: {0}" -f $absent.Count) -ForegroundColor Yellow
    } else {
        Write-Host ""
    }
}

# --- a skipped step is as copied, and says so ---------------------------------

foreach ($step in $Steps) {
    if ($Skip -contains $step.Key) {
        Write-Host ""
        Write-Host ("SKIPPED {0}: {1} is as copied" -f $step.Name, (Join-Path $DataDir $step.Out)) -ForegroundColor Yellow
    }
}

# --- where every model's open dimensions' drawings stand --------------------
#
# One line per model, out of topologies.json's `drawing_status_counts`
# (build_topology_projection.DRAWING_STATUSES, every word present): how many
# dimensions with no value have their part's drawing read in drawing-checker,
# read under another dash, not read, or no drawing at all.
Write-Host ""
Write-Host "==> open dimensions, by where their drawing stands"
$Topologies = Get-Content (Join-Path $ProjDir "topologies.json") -Raw | ConvertFrom-Json
foreach ($t in $Topologies.topologies) {
    $words = @($t.drawing_status_counts.PSObject.Properties |
        ForEach-Object { "{0}={1}" -f $_.Name, $_.Value })
    Write-Host ("    {0,-28} {1}" -f $t.id, ($words -join ", "))
}

# --- the kinematic studies that did not build, LAST -------------------------
#
# A study that refuses to load (most often: its sweep is absent from this
# checkout's gitignored data\inbox\linkage-sweeps\) is written as `error`
# and its step still exits 0, so the stamps above read clean either way. The
# builder's own report is the closing line of this output so the difference
# is the last thing a caller reads. Not a failure exit: see the builder's
# main() for why.
Write-Host ""
Write-Host "==> kinematic studies"
$reportArgs = @((Join-Path $ScriptsDir "build_kinematic_projection.py"), "--report")
if ($DataRoot) { $reportArgs += @("--data-root", $DataDir) }
& $TolstackPython @reportArgs

exit 0
