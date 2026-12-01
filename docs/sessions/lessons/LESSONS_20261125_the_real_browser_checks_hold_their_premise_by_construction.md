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

- **The annotate `--real` check is not green end to end.** `railRealPass` is green with
  v1 selected (7/7). `realPass` was never reached: on this box (~50 Chrome processes,
  other agents' pytest `-n 16`) the pass after the rail one times out in `page.goto`, or
  "Target crashed". The `TypeError … reading '0'` was therefore not reproduced, so its
  unconditional `[0]` is not found or fixed; `runPass` now prints the stack for the next
  run. The mock passes of the same file fail on 7 deterministic text mismatches (filed).
  That is the "does not pass every pass" DoD line, stated plainly.
- Should it join a tier? Yes — it is the only check of `placement_world` and the pick
  rule on real geometry, and it has rotted for three weeks unseen. Needs the mock
  failures sorted first (issue above).
- `railRealPass` and `realPass` still install their stubs by the 1 ms poll. Their race
  fails loud (a null read), so left.
- The menus suite's "step face IS bound" DoD line is covered by the `premiseLog` probe
  above, not by a browser run on a log with a bound step face.

## Issue dispositions

20261124 (menus skip) and 20261109 (race) are resolved by the change; 20261108 (v1
default) is resolved for `railRealPass`/`realPass`'s premise; 20261116 (TypeError) stays
open.
