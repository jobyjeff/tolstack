---
type: bug
priority: med
status: resolved
area: tests/browser-runner
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read.md
handoff: docs/sessions/active/HANDOFF_20261201_the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran.md
class: unreported_runner_exit
resolution: triage 2026-12-01: staged the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran (already launched by the board) -- handoff completed 2026-12-01 -- closed automatically by dispatch when handoff `the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran` moved to completed/; not independently verified.
---

# The whole browser tier exited 1 mid-suite with no summary and no ledger row

Review of `the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read`,
2026-11-30 (tree `ff3a2d97`). `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`
from the review worktree (with a `node_modules` junction), run in a background
Bash task, exited **1** after printing the console lines of the suite
`a feature's form (…)` up to "the pattern wrote …; Next not offered". No
`[a feature's form …] N/N` line, no FAIL line, no TIMING table, no
"N/M browser checks passed" total, no `BROWSER LEFT RUNNING`, and **no
`suite_times.jsonl` row**. The 43 suites before it had all printed PASS.

Run alone straight after, on the same tree, `--only "a feature's form"` was
14/14 in 173 s, and the five suites the run never reached passed one
invocation each (one flaked once: see
`ISSUE_20261130_the_right_click_menus_refused_unbind_check_flaked_once.md`).

What is wrong: a run that dies outside a suite's own try/catch prints nothing
that says it died, so the output reads like a truncated log and the reader has
to work out which suites never ran. The runner should print why it is exiting
(the uncaught error, a signal, or the slot ending it) and the suites it did not
reach, and record a `partial` ledger row for what it did run.

Not caused by the diff under review (it changes topology names and the
drawing-run join; nothing either suite reads).
