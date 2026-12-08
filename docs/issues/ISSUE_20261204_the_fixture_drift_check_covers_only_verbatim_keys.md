---
type: chore
priority: med
status: open
area: tests/viewer fixtures
reporter: agent
class: fixture_drift
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261204_the_viewer_fixtures_carry_the_node_size_keys.md
---

# The worktree-side fixture drift check covers only verbatim keys

`tests/test_viewer_fixtures_carry_every_key_the_tracked_inputs_carry.py` pairs
the fixtures against tracked input for `stack` and `Part` keys only. The fifth
`fixture_drift` sighting (node `size`, `size_gap`, `size_crop_key`, crops
`by_topology_node`, `unresolved_topology_node`) was builder-computed, so only
the `[real]` shape checks saw it, and they are skipped in every worktree.

Proposal: pair `project_node()` (called on a one-node `Topology`, with and
without a size) and `build_viewer_crops.build_index()` (empty arguments)
against the fixtures, and cover `Node` fields the same way `Part` is. Both run
on tracked code, so a worktree sees the next key. Needs a call on whether the
builder functions can be called without a projection root.
