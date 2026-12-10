# Lessons — the_fixture_drift_check_pairs_the_builders_keys (2026-12-08)

## What changed

`tests/test_viewer_fixtures_carry_every_key_the_tracked_inputs_carry.py` now also
*calls* two builders on hand-built input and asks the fixtures for the keys they
write:

- `build_topology_projection.project_node()` on a `Topology` holding one sized
  node (with a `size_library` row) and one `size_gap` node: every key it writes
  must be on a node in `topology_fixtures.js`, every `Node` field (bar
  `size_library`, which `node_size()` folds into `size["library"]`) must be a key
  it writes, and every key of the built `size` must be on a fixture node's size.
- `build_viewer_crops.build_index()` on empty arguments: every top-level key must
  be on `demoFixture().crops`.

## The projection-root question

Neither builder needs a root. `project_node` and `build_index` are pure functions
of their arguments, so **no builder seam was added** and no builder code changed.
The test imports the scripts the way `test_projection_provenance.py` does
(`sys.path` insert of `scripts/`).

## The check found a sixth drift on its first run

No fixture node's `size` carried `library` — the `{subject, field}` row
`node_size()` writes when a node has `size_library`. Added to `arm_tip` (a demo
value; it sits beside a drawing citation only to carry the key — header note in
`topology_fixtures.js`). The viewer reads `size.library` nowhere yet.

## Witness

Worktree, same test file: removing `size_gap` from the fixture nodes → `project_node() writes ['size_gap'] ... 1 failed, 3 passed`; removing `size` → `project_node() writes ['size'] ... 1 failed, 3 passed`; restored → `4 passed`.

## Still not covered

Builder-computed keys that need real inputs stay `[real]`-only: `project_edge`
(needs a transform, drawing status), `project_part`'s mesh/run facts, the
per-crop row keys (need PyMuPDF and a PDF — `main()` is not callable), provenance
counts and `checks`. `project_edge` is the obvious next sibling; not filed as its
own issue because it is the same class and the same pattern.
