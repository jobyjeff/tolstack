# Lessons — a_ruled_band_waits_on_a_rule_not_a_drawing (2026-12-10)

## What changed
- `tolerance_stack/zone_rules.py`: new gap reason `no_ruled_rule`, emitted by `_ruled` for a ruled band
  with width and no callout. `no_callout_text` stays for a citation that quotes no callout.
- `apps/viewer/views/kinematic.js`: `no_ruled_rule` -> group `built`; `no_callout_text` stays `drawing`.
  `vocab.gen.js` regenerated. `docs/DAG_TOPOLOGY.md` reason list and prose updated.
- Tests: `tests/test_zone_rules.py` (two sites) and one pin in `apps/viewer/tests.js` for both groups.

## Sites
The reason is read by the page header counts, the sheet's grouped list (`sheet.js`) and the row's open-reason
words, all through `VA.KINEMATIC_COMPOSED_GAP_REASONS`, so one table row moves them all. No test or fixture
restated "2 a drawing" (the `SCOPE_end_stop_feature_solver.md` S14 line is a dated build record; left as history).

## Gotcha: the kinematic projection reads a precomputed layer
`build_kinematic_projection.py` reads `feature-geometry/sensitivities.json`. Rebuilding only the kinematic
projection left `no_callout_text` in place; `build_feature_sensitivities.py` has to run first.
`rebuild_projections.ps1` refuses to run from a worktree (no venv), so I ran those two builders by hand with
`--data-root C:/workspace/tolstack/data`. Result on the real projection: the row
`blade_outboard_bearing_od_to_bore` is now `no_ruled_rule` -> built; distinct open rows 1 drawing / 8 built.
No screenshot: the page needs the injected-data harness; the browser `--only "kinematic"` suite is green (22/22).

## Not fixed (per handoff)
The band's own reading: `ISSUE_20261209_the_outboard_bearings_ruled_band_reads_ms27642s_eccentricity_as_a_centre_distance_on_no_sheet.md`.

## Verified
Worktree: `pytest -q` 3202 passed, 23 skipped, 2 failed (the two documented worktree-only js-suite tests: no
projection under the worktree), 13m03s (over the 10-min budget; an open suite_over_budget issue is the place for it).
`node apps/viewer/run_tests.cjs` 531/531 (1 tier skipped: [real], worktree); `node apps/annotate/run_tests.cjs` 339/339;
browser `--only "kinematic"` 1/1. No mutation spec added or changed, so no witness run.
