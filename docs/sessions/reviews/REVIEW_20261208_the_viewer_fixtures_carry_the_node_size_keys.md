---
verdict: APPROVE
handoff: the_viewer_fixtures_carry_the_node_size_keys
---

# Review — the_viewer_fixtures_carry_the_node_size_keys

**APPROVE.** Diff is fixtures-only (`topology_fixtures.js`, `fixtures.js`) plus lesson and issue bookkeeping; no builder, `tolerance_stack/` or runner file touched. Demo values are stated as invented, `size_crop_key` resolves into `by_topology_node`, the unsized nodes are `null`, and the follow-up issue for the verbatim-only drift check is filed.

## Run record
- Merge: `git merge handoff/...` clean onto integration `b115847b`.
- `node apps/viewer/run_tests.cjs` (worktree): 526/526, `[real]` tier skipped (expected here).
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/fx1204` (tactical's root, built from the same fixtures): 628/628, `[real]` armed. Not independently rebuilt; the builders are unchanged by this diff.
- Default tier, merged worktree: `1 failed, 3147 passed, 1 skipped, 4 deselected in 594.59s` (under the 10-minute budget). The one failure is `test_viewer_js_suite_is_green`, the documented worktree-only red (skipped `[real]` tier). Not run here: the browser tier (fixtures render nothing new) and the witness gate; I relied on the tactical record of 46/46 witnessed against `fx1204`.
- Contention header lines (`concurrent pytest processes at start`, `full-suite lock`) did not print in this repo's output; not available to quote.
