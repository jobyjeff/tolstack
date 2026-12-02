---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-01 — the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran: a run that dies says so, and every ledger row names the tree and the time it actually ran

Source: triage sweep 2026-12-01, routing three issues of one shape (what a
browser-backed runner writes about itself is not what it ran):

- `docs/issues/ISSUE_20261130_the_whole_browser_tier_exited_1_mid_suite_with_no_summary_and_no_ledger_row.md` (bug/med)
- `docs/issues/ISSUE_20261130_a_browser_runs_ledger_row_names_the_tree_at_its_end_not_the_tree_it_ran.md` (bug/low)
- `docs/issues/ISSUE_20261029_a_witness_gate_recorded_over_budget_counts_its_browser_slot_queue.md` (chore/low)

Read all three before starting; each carries its measurements. Baseline: trunk
at or after `59b292a2`. Scope: `scripts/browser_runner.mjs`, the ledger and
exit paths of `scripts/run_viewer_browser_tests.mjs` (its top-level `main`,
`reportTimings` and process handlers only, not any suite) and of
`scripts/run_mutation_witness_tests.mjs`, their tests (`tests/test_browser_runner.py`
and siblings), and `CLAUDE.md`'s test-table sentence about ledger rows if its
wording changes. Do NOT touch any suite body in `run_viewer_browser_tests.mjs`
(the staged `the_answered_folder_suite_sets_its_own_fetch_order` owns
`testAnsweredFolderReadsTheInbox`, and other suites have their own issues), and
do not touch dispatch: `dispatch suite-time record` stays as it is.

## Deliverables

1. **A run that dies says so.** On 2026-11-30 (tree `ff3a2d97`) the whole
   browser tier exited 1 inside the suite `a feature's form (…)` and printed no
   suite line, no FAIL, no TIMING table, no total and wrote no
   `suite_times.jsonl` row; the suite alone straight after was 14/14. Make
   every exit path that is not the normal end (an uncaught exception, an
   unhandled rejection, a signal, the browser slot or the runner's own kill
   path ending it) print one line naming why it is exiting, the suite it was in,
   and the suites it never reached, then append a ledger row for what did run.
   **Decision taken here (reversible):** that row is tier `partial` with
   `ended: "<reason>"` and the per-suite rows it has, never tier `merge`, so
   dispatch's report cannot count an aborted run as a whole one. The rejected
   alternative was a new tier name, which dispatch's report would need to
   learn. Investigate first why the 11-30 run died (the issue has the console
   tail); if the cause is a bug in the runner, fix it and say so in the lesson.
   If it cannot be reproduced, say that too and show the new exit line by
   forcing an exit in a test.
2. **The row names the tree that ran.** `appendLedgerRow` stamps
   `treeIdentity(root)` at the end of the run, so a commit made mid-run (the
   11-30 row at `2026-11-30T23:17:50Z` carries `ea2c5926`, while the run
   started at `879d3fd1`) names a tree whose suites were not run. Take the
   identity once at the start of the run and pass it in. If `HEAD` differs at
   the end, write the start identity and add `moved_to: <sha>` (and print a
   line saying the tree moved). Same for the witness runner's rows.
3. **The witness gate's row is the run, not the queue.** A whole-tier witness
   run is recorded today by whoever ran it, with the shell's wall time, which
   includes the wait for the machine's one browser slot (2050 s recorded,
   29m04s of running, `OVER BUDGET by 4m10s`). Have
   `run_mutation_witness_tests.mjs` write its own row for a whole run, the way
   the browser tier already does (`slot_wait_s` beside `seconds`, `seconds`
   being the run alone), and update the batch-merge and review rows of
   `CLAUDE.md`'s test table so they stop telling the caller to record it by
   hand. Keep `--only` rows `partial` as they are.

## Definition of done

- A test (in `tests/test_browser_runner.py` or a sibling) that forces each
  abnormal exit you handle and reads the printed line and the `partial` row
  with its `ended` field; one that commits (or fakes a `HEAD` move) mid-run
  and reads the start identity and `moved_to`.
- One whole-tier witness run's ledger row with `slot_wait_s` and a `seconds`
  that excludes it, cited in the lesson (timestamp and both numbers). Do not run
  the whole browser tier for this; `--only` runs of one suite are enough to see
  the start-identity row.
- Default pytest green in the main checkout; the two fast node tiers green.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran.md`):
  what killed the 11-30 run, if found; every exit path now covered and any
  left uncovered, with the reason.
