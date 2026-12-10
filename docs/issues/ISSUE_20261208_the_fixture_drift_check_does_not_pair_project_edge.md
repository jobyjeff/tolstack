---
type: chore
priority: low
status: deferred
area: tests/viewer fixtures
reporter: agent
class: fixture_drift
found_by: docs/sessions/active/HANDOFF_20261208_the_fixture_drift_check_pairs_the_builders_keys.md
defer_until: 2027-01-09
resolution: deferred (triage 2026-12-10): low by default, 30 days
---

# The worktree-side fixture drift check does not pair `project_edge()`

`project_node()` and `build_viewer_crops.build_index()` are now called by
`tests/test_viewer_fixtures_carry_every_key_the_tracked_inputs_carry.py`.
`project_edge()` (`scripts/build_topology_projection.py`) is the same shape and
is not: a key it gains is seen only by the `[real]` shape check, skipped in every
worktree. It needs a `Topology` with an edge and a transform, so it is a slightly
larger fixture than the node one. Per-crop row keys (`resolve_pdf`, PyMuPDF) and
`project_part`'s mesh/run facts stay `[real]`-only for want of a callable seam.
