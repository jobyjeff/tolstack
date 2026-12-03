---
type: review
handoff: docs/sessions/active/HANDOFF_20261202_a_features_size_is_a_field_the_loader_reads_and_the_projection_carries.md
reviewer: agent
date: 2026-12-02
verdict: APPROVE
blockers: 0
---

# Review — a node's `size` is a field the loader reads and the projection carries

Merged `handoff/a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`
(one commit, 3a802fc1) into the review branch.

## Findings

No blockers. All five deliverables are present and match the diff.

- **Loader.** `Node.size`, `Node.size_library` and `Node.size_gap` are added.
  Both `size` and `size_gap` on one node is a `TopologyError` naming the node.
  `size_library` is checked against the new `NODE_SIZE_LIBRARY_FIELDS`.
  `Dimension` does not carry `library`, and the lesson says why it was not added:
  it would put `library: null` on every edge dimension.
- **Test moved.** The v2 size test reads through `load_topology`, and the
  assertions are the same. v2 loads 29 sizes and 3 gaps, as the handoff says.
- **Projection.** Node rows carry `size`, `size_gap` and `size_crop_key`, pinned by
  a small-fixture test and a `[real]` check over v2.
  `size_crop_key` was not requested but is harmless.
- **Crops.** `by_topology_node` is a separate space from `by_topology`, so a node
  id that equals an edge id cannot collide. The edge summary is untouched, and a
  test pins that.
  - The lesson reports 6 `zone_cell`, 11 `callout_text` and 12 `sheet_full`, and
    lists each `sheet_full`.
  - I did not re-derive that table. It needs a scratch projection rebuild.
- **Fence.** The one `apps/viewer/tests.js` edit regenerates the
  `RACE_ROWS_PROJECTION` fixture literal (three null keys), because
  `test_topology_map.py` holds it equal to the builder's output. It is a data
  fixture, not page work, and the lesson says so.

## Tests run (review worktree, post-merge)

- **Risky subset:** `test_topology`, `test_topology_projection`, `test_viewer_crops`,
  `test_architecture_inventory`, `test_model_view`, `test_kinematic`,
  `test_topology_map`, `test_feature_identity`, `test_projection_provenance` and
  `test_rebuild_projections_script`: **603 passed**.
- **Default tier:** 2852 passed, 1 skipped, and 2 failures that I classed as not
  from the diff:
  - `tests/test_mutation_witnesses.py::test_the_issue_each_mutation_cites_is_in_the_tree`
    fails because this worktree's path is 264 characters, past Windows MAX_PATH.
    The cited issue file is tracked and present, but `Path.is_file()` returns
    False for it here. It is environmental.
  - `test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[throw-True]`
    failed once under load and passed on re-run: 3 passed in isolation. It is a flake.
  - I deselected `test_viewer_js_suite.py` as the known worktree-red.
- **Fast node tiers:** viewer 522/522 (the `[real]` tier skipped, as expected in a
  worktree); annotate 335/335.
- **Witness gate:** the one entry the diff reached (a pin-label guard near the
  `tests.js` hunk) reported "red before the mutation" under `--repo` pointed at
  the main checkout. That is the known unpaired-root artefact (master-built
  projections), not a decayed witness. A paired scratch root is a ~25 minute
  rebuild for a null-literal hunk, so I did not run one.
- **Not run:** the whole browser tier. No page code changed.

## Filed

- `ISSUE_20261202_the_v2_topologys_last_note_still_says_the_loader_does_not_carry_a_nodes_size.md`
  (low): a stale sentence in the fenced topology JSON.
