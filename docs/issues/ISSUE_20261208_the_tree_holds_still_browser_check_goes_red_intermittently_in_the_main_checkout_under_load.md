---
type: bug
priority: med
status: resolved
area: viewer/tree
reporter: agent
found_by: dispatch/docs/sessions/lessons/LESSONS_20261208_triage_sweep.md
class: browser_check_timing_under_load
handoff: docs/sessions/HANDOFF_20261208_the_tree_holds_still_check_is_red_only_under_load.md
resolution: resolved 2026-12-09 (the_tree_holds_still_check_is_red_only_under_load): the check, not the product -- its close click, pane-closed and lit-row waits swallowed seconds-long timeouts and read the column anyway; now bounded waits on the state read (docs/sessions/lessons/LESSONS_20261209_the_tree_holds_still_check_is_red_only_under_load.md)
---

# The browser check "the tree holds still" goes red intermittently in the main checkout under load

Found by the 2026-12-08 triage batch merge (trunk `8971ccf4` -> `7920f715`, then
`815efeeb` for the sweep's own issue notes). It ran the whole browser TRUTH tier
in the main checkout after the merge and a clean projection rebuild (stamps
`branch=master sha12=815efeebac85 dirty=False`):

    node scripts/run_viewer_browser_tests.mjs

**51/52 browser checks passed, 3284.7 s**. The one failure:

    FAILED: the tree holds still (open, close, select, a write, a pane update, a scene pick, the pane closed and reopened)
    4/5 sub-checks passed

The failing sub-check was the last one, `[real] ...closing the pane takes the
structure out of the column, and reopening it brings it back with the same folds
and the same scroll` (`scripts/run_viewer_browser_tests.mjs`, around line 15226).
Its DIAG had `"gone":1`: after the runner clicked `#flyout-collapse` and waited
for `#annotate-flyout:not([open])`, one `#navtree div.navtree__struct` was still
in the column. Every other field was in range (`closedRows 0`, `studies 1`,
`keptOpen 1`, `cs [90,90]`, `c [292,292]`, `shutLateMs 931`). The collapse click
(`timeout: 5000`) and the not-open wait (`timeout: 10000`) both swallow their
timeouts with `.catch(() => {})`. So a pane that has not closed yet reads the
same as a pane whose structure did not leave.

Re-runs, same tree, same checkout:

- `node scripts/run_viewer_browser_tests.mjs --only "the tree holds still"`:
  **3/5 FAIL** (the run did not capture which two sub-checks failed).
- the same command again: **5/5 PASS**, 86.3 s. The pane opened in 9491 ms
  and then 2013 ms.

**The merge did not cause it.** The merged range touched no viewer or annotate
application code. Under `apps/`, only the node-suite fixtures changed
(`apps/viewer/fixtures.js`, `apps/viewer/topology_fixtures.js`). In
`scripts/run_viewer_browser_tests.mjs`, only the right-click menus suite changed.
The box was heavily loaded: merge workers for drawing-checker and
forge/wiki/cadbom were running their suites at the same time, and the browser
tier itself took 54m45s against a 30-min merge budget. So the likely cause is a
check whose waits are shorter than the pane's load under contention. Related:
`ISSUE_20261202_the_panes_first_seconds_load_holds_the_shells_thread_and_a_tree_close_lands_late.md`
(long tasks of ~3.5 s on the shell thread while the pane loads) and
`ISSUE_20261204_the_tree_moves_its_rows_when_the_pointer_arrives_over_it.md`.
Nobody knows yet whether the product also leaves the structure in the column
when the close lands late, because the check cannot tell the two cases apart.
