# Lessons — the_tree_holds_still_check_is_red_only_under_load (2026-12-09)

## Cause: the check's timing. The product closes the pane and the structure leaves.

"the tree holds still" waited for the pane's close and for a selected row with
waits that swallowed their timeouts, then read the state anyway. On a loaded
box the pane's first seconds of load hold the shell's thread, so a click, a
close and a redraw each land seconds late; the check read the column before
they did. Nothing in the product leaves `navtree__struct` behind: with the
close click given time to land, the pane was shut within 14-1737 ms of it and
the structure left the column within 6-186 ms of that, in all 13 instrumented
runs. The one capture with `"gone":1` is a pane that had not closed yet.

## Runs (`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack --only "the tree holds still"`, worktree files, main-checkout projections)

| run | load | verdict | what differed |
|---|---|---|---|
| 1 | none | 5/5 | original check |
| 2 | none | **3/5** | original check. `selected:0` (the 5 s wait for the lit row timed out) and `gone:1` (the close click's 5 s / the 10 s not-open wait swallowed) |
| 3 | none | 5/5 | `collapseClickMs` 10702, paneShut 50, structGone 12 |
| 4 | none | **4/5** | `selected:0` (5 s wait). `gone:0`; closeMs click 8106, shut 589, structGone 17 |
| 5 | none | 5/5 | click 7189, shut 42, structGone 10 |
| L1-L5 (first set) | **none really: `pytest -n 16` is refused here, the pytest never ran** | 5/5 each | selectedMs 2213-7706, structGone 7-5819 |
| L1-L5 | plain `pytest -q` beside it (the default tier) | 5/5 each | selectedMs 2433-6642 (3 of 5 past the old 5 s bound), collapseClickMs 2368-9706, paneShut 14-1737, structGone 6-186 |

Runs 2 and 4 are the check as it stood. Runs 3-5 and L-sets ran the instrumented
check. Two sub-checks were flaky, and **neither needed load**: the box's other
agents were enough. (1) "closing the pane takes the structure out of the
column", the issue's capture; (2) "selecting from the tree, a binding written
from the pane and a tree update ..." — `selected` is a 5 s wait for
`.navtree__row--on`, and that row lights when a redraw runs, which waits for a
fold's ease (`navHeld`) on a thread the pane is holding; it took up to 7.7 s.
Playwright's own `click` on `#flyout-collapse` took up to 11.7 s to land, so
a 5 s click timeout that was swallowed meant the close was never asked for
before the read.

## What changed

`scripts/run_viewer_browser_tests.mjs`, `testTreeHoldsStill` only:
- the close click, the pane's `:not([open])` and the structure leaving the
  column are three separate bounded waits (15 s / 20 s / 20 s) on the state the
  assertion reads; a timeout throws `the tree holds still: waited N ms for <what>`
  rather than being swallowed. The assertion (`gone === 0`) is unchanged.
- the `.navtree__row--on` wait is 20 s instead of 5 s, and its time is recorded
  as `selectedMs`. The assertion is unchanged.
- the DIAG carries `closeMs {collapseClickMs, paneShutMs, structGoneMs}` and a
  passing run prints them with `shutLateMs` and `selectedMs`, so a later
  regression in the product's close path shows as a number, not a flake.

Mutation witnesses: both changed guards already had one spec each and are
`WITNESSED` (2/2, 3m45s). No new spec was needed: no guard was added.

## Verification record

- Default tier, worktree, beside the browser runs: `venv-win` python from the
  main checkout, `pytest -q`: **1 failed, 3153 passed, 1 skipped, 4 deselected,
  596 s**. The one failure is `tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green`,
  the documented worktree-only red (no projection). The 596 s is inflated by
  the browser runs beside it, so it is not a budget measurement.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`: 628/628.
  `node apps/annotate/run_tests.cjs`: 335/335.
- Projections were not rebuilt: this change touches only the browser runner,
  no projection input.

## Other suites that swallow a wait timeout and then read what they waited for (listed, not fixed)

46 single-line `waitFor*(...).catch(() => {})` in `scripts/run_viewer_browser_tests.mjs`
(multi-line ones not counted), by suite: `testThreeDPane` 7,
`testAnnotateRailSuggestion` 5, `testAnnotateArmedPick` 4, `testTreeHoldsStill`
4 (its setup waits for the handle, the structure, the pane's messages and the
twisty: what they wait for is used straight after, and a missing one fails the
step that needs it, so those were left), `testPaneKeepsFramingScopeAndWidth` 3,
`testFeatureForm` 3, `testBindingFormWidthViewAndGlow` 3, 2 each in
`testWindowResizeReclamps`, `testTheMap`, `testKinematicStudyPage`,
`testGridHandleInEveryView`, `testContextMenus`, `testAnnotateRailAndScene`,
1 each in `testTheTopologyPage`, `testScenePaneOverHttp`,
`testRebuildAffordance`, `testModelDrawnAloneAndLed`, `testAnnotateSweepRail`.
Not every one reads the state afterwards; the issue filed for this lists them
for a sweep.

## Gotchas

- `pytest -n 16 --dist loadfile` (the dispatch default) is refused by this
  repo; "load" built on it is no load. Use plain `pytest -q`.
- `pkill -f run_viewer_browser_tests` was refused by the classifier (it would
  have reached other sessions' runs). A started loop of `--only` runs can't be
  cancelled from the shell here; start it only when the script is final.
