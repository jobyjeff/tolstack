---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-08 — the_tree_holds_still_check_is_red_only_under_load: make "the tree holds still" tell a slow close from a wrong one

Source: the 2026-12-08 triage batch merge. It found the browser check "the tree
holds still" red in a whole-tier run, then 3/5 and 5/5 in two `--only` re-runs
on the same tree. The issue
`docs/issues/ISSUE_20261208_the_tree_holds_still_browser_check_goes_red_intermittently_in_the_main_checkout_under_load.md`
carries the DIAG and the commands; read it first. Baseline: tolstack trunk at
`815efeeb` or later. Scope: `scripts/run_viewer_browser_tests.mjs` (the suite
for "the tree holds still", around lines 15000-15240). Touch `apps/viewer/`
nav-tree code only if item 1 shows the product is wrong. Do NOT touch other
browser suites, the mutation witness registry beyond the specs for guards you
change, or `apps/annotate/` load scheduling (that belongs to
`ISSUE_20261202_the_panes_first_seconds_load_holds_the_shells_thread_and_a_tree_close_lands_late.md`,
which is deferred).

The browser tier needs `node_modules/playwright-core`, which exists only in the
main checkout (`C:\workspace\tolstack`). Run the browser runner there against
your worktree's files, as tolstack `CLAUDE.md` describes for tactical sessions.

## Deliverables

1. **Find out which sub-checks go red under load, and why.** Reproduce with
   `node scripts/run_viewer_browser_tests.mjs --only "the tree holds still"`,
   at least 5 runs with a CPU load beside it (for example the default pytest
   tier running at the same time) and at least 5 without. Record each run's
   sub-check verdicts and DIAG. The one captured failure had `"gone":1` on the
   last sub-check. That read came after the `#flyout-collapse` click and
   `waitForSelector("#annotate-flyout:not([open])")`, and both of those swallow
   their timeouts. Decide, with evidence, which case it is: the pane had not
   closed yet (a defect in the check's timing), or the pane closed and left
   `navtree__struct` behind (a defect in the product).
2. **Fix what item 1 found.** If it is the check's timing: wait on the state the
   assertion reads (the structure leaving the column, the pane really closed),
   with a bounded wait that fails loudly and names what it waited for. Do not
   swallow the timeout and then read the state anyway. Never loosen what the
   sub-check asserts. If it is the product: fix the close path so the
   structure leaves the column whenever the pane closes, however late.
3. **Witness it.** Every guard you add or change gets its mutation-witness spec,
   run once with `--only "<guard>"`.

## Definition of done

- The lesson tables item 1's runs (run, under load or not, verdicts, the DIAG
  fields that differed) and names the cause.
- `node scripts/run_viewer_browser_tests.mjs --only "the tree holds still"`
  passes 5/5 in at least 5 consecutive runs with a CPU load beside it, in the
  main checkout, on your branch's files.
- The default pytest tier, the two fast node tiers and the witness runner for
  changed guards all ran, per the tactical row of tolstack `CLAUDE.md`.
- The issue above is resolved, with the cause and the fix.
- Lesson (`docs/sessions/lessons/LESSONS_<YYYYMMDD>_the_tree_holds_still_check_is_red_only_under_load.md`):
  which sub-checks were flaky and under what load. Also list (do not fix) any
  other suite in the runner that swallows a wait timeout and then reads the
  state it waited for.
