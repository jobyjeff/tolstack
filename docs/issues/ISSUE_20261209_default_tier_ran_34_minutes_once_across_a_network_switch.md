---
type: chore
priority: med
status: closed
resolution: closed 2026-12-10 (triage) -- duplicate of ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md (one suite_over_budget issue per tier); the 2026-12-10 batch merge's quiet-machine run measured 638 s, so the 2050 s run was the network switch, not the suite
area: tests
reporter: agent
class: suite_over_budget
found_by: docs/sessions/HANDOFF_20261209_the_piston_body_is_held_in_the_end_stop_model.md
---

# The default tier ran 34 minutes once, across a network switch

On 2026-12-09 two whole default-tier runs were made in the worktree
`the_piston_body_is_held_in_the_end_stop_model`, on nearly the same code:

| sha | seconds | result |
|---|---:|---|
| `91f05c42` | 553 | 4 failed (2 count pins this branch then fixed, 2 JS wrappers), 3167 passed, 23 skipped |
| `ef671ea5` | 2050 | 2 failed (the JS wrappers, red in a worktree by design), 3169 passed, 23 skipped |

The budget is 10 min, so the second run is over by 24 m 10 s. Both runs are on
the suite-time ledger.

Command:

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rs`

**Likely cause: the workstation, not the suite.** Jeff switched networks partway
through the second run, and nothing between the two shas changed a test's work
(a count pin and one derived count). It was single-process, as was the 553 s run.

**Not measured:** neither run used `--durations`, so there is no top-15. If a
rerun on a quiet machine stays near 9 minutes, close this. If it does not, take
`--durations=15` from that rerun.

## Addendum 2026-12-10 (review of `a_suggestion_opens_on_its_own_view`)

Merged tree `d1e2aea5`, review worktree, single process:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
took **611 s** (2 failed -- the two worktree JS wrappers --, 3202 passed, 23
skipped), `OVER BUDGET by 0m11s`. Not a quiet machine: the whole browser tier
ran under the slot at the same time. The tactical run on the same code was
596 s. No `--durations` taken; the reading stays "about 10 minutes, at the line".
