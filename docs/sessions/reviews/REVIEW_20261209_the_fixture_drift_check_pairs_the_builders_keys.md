---
type: review
handoff: docs/sessions/active/HANDOFF_20261208_the_fixture_drift_check_pairs_the_builders_keys.md
reviewer: agent
date: 2026-12-09
verdict: APPROVE
blockers: 0
---

# Review — the_fixture_drift_check_pairs_the_builders_keys

**Scope.** Test-only change plus one fixture edit: the drift check now *calls* `project_node()` (one sized node with a `size_library` row, one `size_gap` node) and `build_viewer_crops.build_index()` (empty args) and asks the fixtures for the keys they write; `Node` fields are paired the way `Part` is. The first run found a sixth drift (`size.library`), fixed on `arm_tip` with a header note. No builder code changed; neither builder needed a projection root, so no seam was added (answers the handoff's open question).

**Verified.**
- Merged `handoff/...` into the review branch (clean, no conflicts).
- New check file: 4 passed in a worktree with no `data/`.
- `node apps/viewer/run_tests.cjs`: 526/526 (one tier skipped, expected in a worktree).
- Full pytest minus `tests/test_viewer_js_suite.py` (red by design in a worktree): 3155 passed, 1 skipped.
- Witness quoted in the lesson (remove `size_gap` -> red, remove `size` -> red, restore -> 4 passed); I did not re-run it. The test's assertions read the built keys against fixture keys directly, so the red is by construction.
- Handoff text says `apps/viewer/run_tests.cjs` 628/628 at baseline; this tree reports 526 -- different suite count at this ref, not a regression signal (all pass). The viewer's browser and witness tiers were not run: the diff touches only a fixture data literal and a pytest file.

**Findings.** None blocking. The agent filed `ISSUE_20261208_the_fixture_drift_check_does_not_pair_project_edge.md` (frontmatter valid) for the one remaining callable builder; the source issue is marked resolved. Lesson present and names what is still uncovered and why.

**Inline fixes.** None.
