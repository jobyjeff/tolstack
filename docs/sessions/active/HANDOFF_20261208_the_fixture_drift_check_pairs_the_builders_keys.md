---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-08 — the_fixture_drift_check_pairs_the_builders_keys: a worktree sees a builder-computed key the fixtures lack

Source: `docs/issues/ISSUE_20261204_the_fixture_drift_check_covers_only_verbatim_keys.md` (med,
`class: fixture_drift`). Triage sweep 2026-12-08. Baseline: tolstack `master` at `f8e62243` or
later, which carries `the_viewer_fixtures_carry_the_node_size_keys` (the fifth `fixture_drift`
sighting, fixed; `node apps/viewer/run_tests.cjs` 628/628). Scope:
`tests/test_viewer_fixtures_carry_every_key_the_tracked_inputs_carry.py` and the viewer fixtures it
checks. Edit builder code only if it needs a seam to be called without a projection root, and keep
that seam behaviour-neutral.

## Why this is staged, not left to strategy

The issue is one repo and the class has five sightings; each one cost a known red on a batch merge.
The open question it names ("can the builder functions be called without a projection root?") is
answerable by reading the code — answer it here.

## Deliverables

1. **Builder keys paired.** Extend the check so it pairs the fixtures against the keys the builders
   compute, not only the verbatim `stack` / `Part` keys: `project_node()` on a one-node `Topology`
   (with and without a size), and `build_viewer_crops.build_index()` on empty arguments. Cover
   `Node` fields the way `Part` is covered.
2. **No projection root.** The check runs on tracked code in a worktree, with no `data/`. If a
   builder needs a root, give it the smallest seam (an argument with the current default) and say so.

## Definition of done

- A witness: removing `size` (or `size_gap`) from a viewer fixture node reddens the new check in a
  worktree, and restoring it greens it. Quote both runs.
- Full suite green: `PYTHONIOENCODING=utf-8 venv-win/Scripts/python.exe -m pytest -q`, and
  `node apps/viewer/run_tests.cjs`.
- Resolve the source issue.
- Lesson (`docs/sessions/lessons/LESSONS_20261208_the_fixture_drift_check_pairs_the_builders_keys.md`):
  which builders are now paired, any builder still not covered and why.
