---
handoff: the_rebuild_rail_takes_a_data_root
verdict: APPROVE
reviewed: 2026-12-12
---

# Review — the_rebuild_rail_takes_a_data_root — APPROVE

Branch `handoff/the_rebuild_rail_takes_a_data_root` (4 commits, head f37c8f15) merged into `review/the_rebuild_rail_takes_a_data_root`
as a fast-forward; no conflicts; no inline fixes made. Not previously merged into `integration`.

## What was checked
- Diff read in full: `scripts/rebuild_projections.ps1` (one `$Steps` list + one loop; `-DataRoot`, `-Tree`, `-AllowOlderTree`, `-Skip`),
  its tests, the CLAUDE.md / ARCHITECTURE.md lines, the issue's `handoff:` frontmatter, the lesson, one witness spec re-pointed.
- Scope fence respected: no builder, `apps/`, `tolerance_stack/` or topology file touched.
- Deliverables 1–6 present. `-Skip` takes short keys (the handoff's own DoD spelling `-Skip contacts`); unknown key and `-Tree` without
  `-DataRoot` both fail before any step runs (tested). Default-path behavior (no flags) is unchanged: the four steps that always took
  `--data-root` still do; `--allow-older-tree` is forwarded only to builders whose source takes it (a test pairs each row's `Older`).
- `tests/test_rebuild_projections_script.py`: 14 passed.
- Default tier in the worktree: 3301 passed, 26 skipped, 2 failed in 11m07s — the two failures are the designed worktree reds
  (`test_viewer_js_suite`, `test_annotate_js_suite`: `[real]` tier cannot arm outside the main checkout).
- Witness gate `--changed-since integration`: 1/1 reached, WITNESSED (the re-pointed `Script =` anchor).

## Not re-run by me (stated, not hidden)
- The 19-minute full scratch build and `node apps/viewer/run_tests.cjs --repo <scratch>`: I rely on the lesson's reported run
  (stamps, `-Skip contacts` byte-identity, 652/652). Rationale: the diff changes the rail's driver script, no projection input or app code;
  the two fast node tiers and browser tier read the main checkout's trunk-built projections and would not exercise this change.

## Observations (no action required)
- Handoff text says "eleven" steps while listing twelve names; the implementation and tests use twelve. Handoff wording only.
- `blade1211`'s `--topologies-dir` is not forwarded by the rail (lesson notes it); a possible follow-up, not a defect here.
