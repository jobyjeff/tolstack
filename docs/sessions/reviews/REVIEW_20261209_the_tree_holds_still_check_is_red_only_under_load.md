---
type: review
handoff: docs/sessions/active/HANDOFF_20261208_the_tree_holds_still_check_is_red_only_under_load.md
reviewer: agent
date: 2026-12-09
verdict: APPROVE
blockers: 0
---

# Review — the_tree_holds_still_check_is_red_only_under_load

**Scope.** `testTreeHoldsStill` only: the close click, the pane-closed wait and a new structure-left-the-column wait are bounded and throw naming what they waited for (they used to swallow the timeout and read anyway); the lit-row wait goes 5 s -> 20 s; timings go into the DIAG. Assertions unchanged. Cause per the lesson: the check's timing, not the product. One follow-up issue filed for the other ~46 swallowing waits (listed, not fixed, as asked).

**Verified.**
- Merged `handoff/...` cleanly.
- `--only "the tree holds still"` in the main checkout on the merged files: 5/5. That run's `selectedMs` was 6073, past the old 5 s bound, which matches the lesson's diagnosis.
- `apps/annotate/run_tests.cjs` 333/333; viewer tier 526/527 with the `[real]` tier skipped (expected in a worktree).
- Witness `--changed-since integration`: 3/3 WITNESSED (both changed guards and one neighbour).
- Default pytest is red only on the JS-suite wrappers, the documented worktree-only red. I did not repeat the 5-run loaded series; I rely on the lesson's table.
- `shutLateMs` printed in the pass line is defined earlier in the same function.
