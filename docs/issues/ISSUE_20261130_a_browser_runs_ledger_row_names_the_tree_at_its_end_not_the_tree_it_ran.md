---
type: bug
priority: low
status: resolved
area: tests/browser-runner ledger
class: ledger_row_names_the_wrong_tree
reporter: agent
found_by: docs/sessions/HANDOFF_20261125_the_pane_opening_browser_suites_are_green_every_run.md
handoff: docs/sessions/active/HANDOFF_20261201_the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran.md
resolution: triage 2026-12-01: staged the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran -- handoff completed 2026-12-01 -- closed automatically by dispatch when handoff `the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran` moved to completed/; not independently verified.
---

# A browser run's ledger row names the tree at its end, not the tree it ran

`appendLedgerRow` in `scripts/browser_runner.mjs` stamps `sha` and `tree` with
`treeIdentity(root)`. It calls that once the run has finished, so the stamp
reads `HEAD` at the end of the run. Node loads the runner and every suite when
the run starts. If the branch moves during the run, the row names a tree that
was never run.

Measured 2026-11-30 (review of `the_pane_opening_browser_suites_are_green_every_run`):
the tactical session started the whole tier at `879d3fd1` (its lesson: "the runner
as read at start"). It then committed `ea2c5926`, which changed two suites in that
runner, while the tier was still running. The ledger row at `2026-11-30T23:17:50Z`
(tier `merge`, 2164 s) carries `sha: ea2c5926`, `tree: 90e01c24`. A review or a
batch merge that cites a same-tree whole-tier green (`CLAUDE.md`'s test table)
would cite this row for a tree whose suites it did not run.

**Fix:** take `treeIdentity()` at the start of the run, and pass it to
`appendLedgerRow`. If `HEAD` differs at the end, either add a `moved_to:` field or
write the start identity and print that the tree moved. The witness runner's
row should get the same treatment.
