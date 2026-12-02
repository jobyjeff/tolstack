---
verdict: APPROVE
---

# Review 2026-12-01 — the_answered_folder_suite_sets_its_own_fetch_order

Branch `handoff/the_answered_folder_suite_sets_its_own_fetch_order` (1 commit,
`1b98c3a9`) merged into `review/...`; the only conflict was two addenda appended
to the same default-tier issue (kept both).

## What was checked
- Diff is confined to `scripts/run_viewer_browser_tests.mjs`, issue/lesson docs;
  nothing under `apps/`, fsa.js untouched (scope respected).
- Mechanism: init-script holds `queryPermission`/`requestPermission` on one
  promise, released only after the served `log.json` response resolved
  (`waitForResponse`), so the order is set by the test. Premise also compares two
  page-clock stamps (served fetch started within `PERMISSION_WAIT_MS.query` of the
  look), which is what keeps the premise witness red under a late read.
- Suite alone on the merged tree: 2/2 (`served log fetched true`).
- Witnesses `--only`: premise guards `a6ec072e`, `77d23a76` and the second
  sub-check's `1ab2d341` all WITNESSED (second sub-check can still fail).
- annotate 335/335; viewer 521/521 (real tier skipped in a worktree, by design);
  `tests/test_mutation_witnesses.py` + `tests/test_claims_registry.py` 89 passed.
- Class grep claim (one other request-log site, no ordering premise) matches the
  runner.

## Not re-run
Whole browser tier and the full default pytest: the tactical lesson records a
whole-tier run (ledger `2026-12-02T00:50:05Z`, this suite 2/2) and a serial pytest
run; not repeated here. Post-merge whole-tier by the batch merge covers it.

## Findings
None blocking.
