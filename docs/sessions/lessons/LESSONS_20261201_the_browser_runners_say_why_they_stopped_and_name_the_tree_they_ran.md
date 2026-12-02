# Lessons — the browser runners say why they stopped and name the tree they ran (2026-12-01)

Handoff `HANDOFF_20261201_the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran`.

## What killed the 2026-11-30 run: not found, and probably not the runner

I could not reproduce it and found no bug to fix. The issue's evidence: exit **1**,
the console stopped mid-suite, and **nothing** was printed after it, not even the
"viewer browser test runner failed to launch" line the runner's own `catch` prints.
So the code path was not any throw, rejection or `process.exit` in this repo: every
one of those prints, and the new handler would now print too. The one ending that is
silent on Windows is a hard kill (`TerminateProcess`, which `taskkill /F` and a job
closing both use, and whose usual exit code is 1). The fixture's `kill` case shows a
process killed outright runs no handler at all and leaves its sentinel at `started`.
Suspects, unproven: the background Bash task being stopped, or something cleaning up
the browser slot's job. Nothing in the issue can tell which.

So that case is reported by the one process that survives it, the wrapper that queued
the run (`takeTheBrowserSlot`): when the run's sentinel file still says `started` and
the exit code is not 0 or the slot's 75, it prints
`browser slot: the run under the slot exited N without saying why`. It cannot write a
ledger row, because it never saw a suite. **That path is not covered by a test of the
wrapper itself** (it would have to take the real slot); the test pins the sentinel it
reads and the condition's text in the source.

## Every exit path now covered, and what is not

`beginRun` (in `scripts/browser_runner.mjs`) prints one `RUN ENDED EARLY -- <why>; it was
in "<unit>"; N never reached: ...` line and appends a `partial` row (`ended`, `in_unit`,
`never_reached`, `units`, `slot_wait_s`) for:

| Ending | Test |
|---|---|
| uncaught exception (from a timer) | `test_a_run_that_ends_early_says_why_where_and_what_it_never_reached[throw]` |
| unhandled rejection (also what a top-level throw in an ES module is reported as) | `[reject]` |
| `process.exit(n)` from anywhere | `[exit]` |
| an error a runner's own `catch` notes (`noteEndReason`; the viewer runner's main `catch` does) | `[noted]` |
| a signal (Ctrl-Break here) | `test_a_signal_is_named_in_the_line_and_the_row` |
| the wrapper that queued the run going away | not run: it calls `noteEndReason` before the existing line, same exit path as `[exit]` |
| hard kill / slot kill | cannot be reported by the process; wrapper line above |

Not covered: SIGTERM on Windows (never arrives as a signal), and a run that ends by
the event loop draining with units left (it reads as exit 0 and `finish()` never ran,
so it *is* reported, but there is no fixture for it).

A run that ends normally, including with failing suites, calls `finish()` and says
nothing extra.

## The row names the tree the run started on

`appendLedgerRow` takes the `identity` from `beginRun` (taken once, before the first
suite). If `HEAD` differs at the end the row keeps the start sha and tree and adds
`moved_to`, and the runner prints "the tree moved during the run". Both runners and the
abort path use it. `test_a_row_names_the_tree_the_run_started_on_and_where_head_went`
commits mid-run in a scratch repo.

Decision not in the handoff: the browser tier's `seconds` was `runSeconds + slot wait`
(the 2026-11-10 lesson chose that on purpose). The handoff describes it as the run
alone, and the issue's whole point is that the budget should be judged on the run, so
I changed it: `seconds` is the run alone for both runners, `slot_wait_s` beside it. A
reader of old rows must remember that rows before this change include the queue.

## The witness gate's own row

`run_mutation_witness_tests.mjs` now writes a row for a whole run (`merge`; `sweep` for
`--full`; `--only` stays `partial`) with `selected`/`reached`/`witnessed`/`left`,
`changed_since`, `budget_min`, `slot_wait_s`. `CLAUDE.md`'s test-table prose says so and
stops describing hand-recording (the table rows themselves did not tell the caller to
record by hand; dispatch's own prompts may, and are not mine to edit).

One whole-tier row, from this run
(`node scripts/run_mutation_witness_tests.mjs --changed-since master --budget-min 10 --repo C:/workspace/tolstack`,
1 of 1001 entries reached, 1/1 witnessed): ledger `ts` `2026-12-01T23:45:04Z`,
`seconds: 156`, `slot_wait_s: 167` (it queued behind another agent's browser run),
`sha 408cc281`. The shell's wall time would have been about 323 s.

A capped run still lands at its cap plus the entry in flight, so a 30-minute-cap run can
still read `over` against the 30-minute `merge` budget with the queue now out of it. That
is the other half of the old issue and is not changed here.

## Suites I touched

None. Only `main`'s catch, the suite loop's bookkeeping, `reportTimings` and its two
ledger calls in `run_viewer_browser_tests.mjs`. The `--only` row above shows
`seconds: 26`, `slot_wait_s: 1` for a 26 s suite run.

## Sites

- Reached: both runners' whole and `--only` rows, the abort path, the viewer runner's main
  `catch`, the wrapper. The witness runner's browser *children* (`TOLSTACK_NO_LEDGER`) write
  no row but do print the `RUN ENDED EARLY` line, and the sentinel path is removed from
  their environment so they do not overwrite their parent's.
- Not reached: `tests/debug_*.mjs` scripts and `tests/browser_runner_witness.mjs`, which
  never call `beginRun` (nothing to report; they have no units).

## Verification record

- Default tier, worktree (`venv-win` of the main checkout): 2730 passed, 1 skipped, 1 failed, 886 s
  (over the 10 min budget; measurement appended to the open default-tier `suite_over_budget` issue). The one
  failure is `test_viewer_js_suite_is_green`, red in every worktree by design (no `data/projections/`).
  I could not run the default tier in the main checkout (it does not hold this branch).
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` 622/622; `node apps/annotate/run_tests.cjs` 335/335.
- Browser `--only "a saved folder the browser answers"`: 1/1, partial row `seconds 26`, `slot_wait_s 1`, sha = start HEAD.
- Witness `--changed-since master --budget-min 10`: 1/1 witnessed (row cited above). No new guard was added, so no new spec.
- Flake: `test_a_runner_that_ends_leaves_no_chrome[throw-True]` failed once under load, 3/3 alone.
