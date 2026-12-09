---
type: bug
priority: med
status: deferred
defer_until: 2026-12-15
resolution: deferred 2026-11-16 triage -- med beyond the per-repo budget (3 staged); 14-day date | woke 2026-12-01: still live (close/kill path unchanged); belongs with the_browser_runners_say_why_they_stopped..., which the board launched before it could be added; date; med beyond budget (3/3), deferred 14 days
area: browser runner / kill witness
class: browser_tier_flake_under_load
reporter: agent
found_by: docs/sessions/HANDOFF_20261115_the_hub_is_one_part_in_the_grid_and_the_dag.md
---

# The kill witness's throw case reddens again after its fix

`tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[throw-True]`
failed twice in a row on 2026-11-15 from the worktree
`the_hub_is_one_part_in_the_grid_and_the_dag` (a five-file pytest run, then
`--lf`), after passing in the same session's full default run:

```
AssertionError: ended by throw: Chrome 14640 exited 1, so it was killed by the
exit handler rather than closed -- the close this path owns did not happen
tests\test_browser_runner.py:337
```

The earlier issue for this class,
`ISSUE_20261022_the_browser_runner_kill_witness_reddens_under_load_here_as_it_did_in_drawing_checker.md`,
is `resolved` (closed automatically when its port handoff completed, "not
independently verified"), so it is no longer read by triage. The handoff that
saw this one changed only `apps/viewer/` and witness specs, not
`scripts/browser_runner.mjs`. Other agents were using the box at the time. No
load was generated to reproduce it.

## Addendum 2026-12-08 (review of a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes)

Seen again, twice in a row: `test_a_runner_that_ends_leaves_no_chrome[throw-True]`
red in the review's post-merge default tier (`subprocess.TimeoutExpired` after
150 s on `tests/browser_runner_witness.mjs throw`) and red again on an
immediate re-run of that file alone (1 failed, 2 passed, 64 s); green on a
third run of the one case. The diff under review touched only
`tolerance_stack/zone_rules.py`, `tolerance_stack/stack.py` and their tests,
nothing on the browser or kill path. Other agents were using the box; no load
was generated.
