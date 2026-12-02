# Lessons 2026-12-01 — the answered-folder suite sets its own fetch order

## Mechanism
`testAnsweredFolderReadsTheInbox` now holds the browser's permission answer
(an init-script stub of `queryPermission`/`requestPermission` returning one
held promise) until the served `log.json` response has arrived, then releases
`granted`. The inbox read (`readIdentityThroughGrant`) only runs once `init()`
answers READY, so it cannot start before the served read: the order is set by
the test, not waited for. It cannot invert under load because the only thing
that could start the inbox read is the release, and the release is sequenced
after the response in the test's own code.

## The witness needed a stricter premise
Holding the answer alone was not enough: the premise witness (`await
writer.init()` before `loadAll`) went NOT WITNESSED, because the app's look
is bounded (`PERMISSION_WAIT_MS.query`, 1500 ms) -- the mutated pane merely
read the served log 1.5 s late. The premise now also compares two stamps on the
page's own clock: the served log's fetch started less than that wait after the
look was asked. Both stamps are taken by page code, so machine load does not
move them. Both guard specs are WITNESSED.

## Class grep
`fetched.some(` / `page.on("request"`: two sites. The other
(`testUnansweredFolderCheck`, ~line 12028) pins no order between two loads --
its premise is `asks.query >= 1` after waiting on the sweep, so nothing to fix.
No other request-log premises in the runner.

## Env
A fresh worktree has no `node_modules`; junction it from PowerShell. Viewer
tier prints 521/521 with its `[real]` tier skipped in a worktree (by design).

## Verification record
- Suite alone, 5 runs in a row (before and after the stricter premise): 2/2 each.
- Whole browser tier, worktree with `--repo C:/workspace/tolstack`, 2854 s,
  ledger `2026-12-02T00:50:05Z`: this suite 2/2; 47/49 overall -- the other
  red was `a feature's form (two shoulders ...)`, unrelated, 14/14 when run
  `--only` straight after (a load flake).
- Witness `--only` for both guards: WITNESSED.
- Viewer node tier 521/521 (real tier skipped in a worktree), annotate 335/335.
- Default pytest, worktree, serial: 2720 passed, 1 failed, 1 skipped, 1042 s
  (over budget; addendum on the open default-tier issue). The failure is the
  documented worktree-only `test_viewer_js_suite` (no projections here).
