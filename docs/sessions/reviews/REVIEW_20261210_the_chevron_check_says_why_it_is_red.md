---
verdict: APPROVE
---
# Review — the_chevron_check_says_why_it_is_red (2026-12-10)

Diff: `scripts/run_viewer_browser_tests.mjs` (new `namedWait`; chevron click, `flyout-open` clear and handle return converted, 15 s bounds), lesson, issue addenda, chevron issue -> resolved.

- Cause called "stale check bound" (5 s click lapsing; measured 1.8-7 s click). Evidence is run timings, not a bisect of `the_study_prints_as_one_sheet`; the lesson says so honestly. Accepted.
- `testTheTopologyPage` site left with a reasoned justification; `testThreeDPane` twin recorded on the open swallowed-waits issue.
- Verified: merged into review branch, `node --check` OK, `--repo C:/workspace/tolstack --only "the scene pane reads over HTTP"` 10/10 (click 3025 ms, close 608 ms, handle 582 ms).
- Not re-run by me: full default pytest, fast node tiers (runner-only, no product code touched; author reported default tier 3224 passed, 2 expected worktree reds).
- Note: no red was observed under the new waits, so the failure message text is unexercised; low risk.
