# Lessons — the real browser checks hold their premise by construction

## What changed

- `testContextMenus` no longer skips on Jeff's log. A route rewrites the served
  `feature-identity/log.json` through `premiseLog`: no event about the upper piston
  head's step face, and the pilot bore keeps only its `bound` events. Shell and pane
  both fold that served log, so one rewrite covers both. Probed with a log carrying
  step-bound, step-retracted and pilot-retracted events: 0 step events, pilot still
  bound. The suite ran 10/10 with no skip line.
- `installRealAnnotatorReads` installs its stub the instant `AnnotateApp.MemoryAdapter`
  is assigned (accessor traps), not from a 1 ms poll. All ~17 callers get it. The
  "annotate model in the scene" suite also gets an empty served log, since "no binding
  in the inbox" is its premise. The issue's race was only a hypothesis (MemoryAdapter's
  default read returns null, not the real projection); the shell's served-log read is
  the other candidate channel, and both are now closed. 22/22 on five consecutive
  `--only` runs; a pytest subset (117 tests, 18 s) ran alongside the first, not all five.
- `run_browser_check.mjs --real`: both `[real]` passes select `vpa_pitch_linkage`
  explicitly (`REAL_TOPOLOGY`). **Chose v1, not re-targeting at v2:** the run was solved
  on v1 (99 edges, riders, tangential link at three occurrences) and v2 has four edges
  and no riders. The run names no topology, so "opening P2 selects the topology the run
  names" was never true — it passed only while v1 was the default; the check is renamed
  for what it pins. `?topology=` cannot do this: `planEntryCommands` makes a sweep link
  exclusive of it. `runPass` now prints the stack.

## Suites gated on live log state (named)

- `testContextMenus` — fixed here (step face and pilot).
- `testAnnotateModelInTheScene` — fixed here (empty served log).
- `testFeatureForm`, `testTheMap` — raw-history reads, red variant only; filed in
  `ISSUE_20261130_the_annotate_run_browser_check_mock_passes_…`.
- `testOppositePattern`, `testAPressThatWritesSaysSo` — earlier sightings, already fixed.
- The 3D-pane suite's `boundInLog` falls back and never skips.

## Not shown / honest limits

- **Rework after review (2026-11-30): `realPass` is green; the file is not.**
  `--pass realPass` runs 63 checks and every `[real]` one passes. Two causes, both
  load on this box, neither a product defect:
  - The `.an__sweep-bodies > summary` click timed out at Playwright's "stable" wait.
    Probed: visible, on top at its centre, no animation. The wait needs two animation
    frames with the box unchanged, and the real scene under SwiftShader draws fewer than
    two in 30 s. It is now a DOM click.
  - "playback advances with the real meshes" (and its ghost half) waited 60 s for the
    index to move; a frame took ~100 s (0.00-0.01 fps, 2.1 M triangles). The wait is 240 s.
    The fps is still only reported, never asserted.
- **The `TypeError ... reading '0'` did not reproduce** in four `realPass` runs with v1
  selected, so its unconditional `[0]` is not located. Likeliest reading: it came from
  running the v1 run's pass on the v2 default (v2 has no riders or tangential link),
  which the explicit `select-topology` removed. That is an inference, not a measurement.
  Issue 20261116 stays open; `runPass` prints the stack if it returns.
- **The full file is still red** (88/101 on a busy box). Deterministic, selectors or text
  the app moved past: the 7 mock text mismatches in the issue, plus `correctionPass`
  (`.an__end[data-direction=from]`) and both `proposalPass`es (`.an__proposal`) -- neither
  class name exists in `apps/annotate/app.js` any more, so those are not load.
  Load-bound: `reducedMotionTimingPass` (`page.goto` timeout); not separated on a quiet
  box, because the box was not quiet in any run. Left red and filed: rewriting ten
  checks for the form-replaced UI is its own handoff.
- **Witness runs.** `--changed-since master --budget-min 10`: 2/2 reached WITNESSED,
  16 left to the sweep (none of them the menus specs). Run by `--only`, the menus specs
  "a right-click on a bound feature's row opens its menu", "a right-drag over the scene
  opens no menu" and "Esc closes the menu first" are each WITNESSED. The first attempt at
  the last two was red BEFORE the mutation (the tree's accept wrote nothing in 120 s,
  twice) and passed on rerun and when the suite ran directly (10/10): a load flake in that
  sub-check, not a decayed witness. This branch added and changed no spec.
- `railRealPass` and `realPass` still install their stubs by the 1 ms poll. Their race
  fails loud (a null read), so left.
- Should it join a tier? Yes — it is the only check of `placement_world` and the pick
  rule on real geometry, and it has rotted for three weeks unseen. Needs the mock
  failures sorted first (issue above).
- The menus suite's "step face IS bound" DoD line is covered by the `premiseLog` probe
  above, not by a browser run on a log with a bound step face.

## Issue dispositions

20261124 (menus skip) and 20261109 (race) are resolved by the change; 20261108 (v1
default) is resolved for `railRealPass`/`realPass`'s premise; 20261116 (TypeError) stays
open.
