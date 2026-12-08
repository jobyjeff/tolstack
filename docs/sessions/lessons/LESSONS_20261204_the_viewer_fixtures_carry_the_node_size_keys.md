# Lessons — the_viewer_fixtures_carry_the_node_size_keys (2026-12-04)

## What changed

- `apps/viewer/topology_fixtures.js`: every demo node carries `size`, `size_gap`
  and `size_crop_key`; header paragraph "the eleventh" names the patch.
- `apps/viewer/fixtures.js`: the crops block carries `by_topology_node` and
  `unresolved_topology_node`.
- No fast check's expected value moved. The viewer's fast tier is 526/526 in
  the worktree (`[real]` skipped, as always there).

## Demo values and why they are honest

- `arm_tip`: a cited size, a 6.00 +/-.02 callout on the same demo sheet
  (215197 A.1, sheet 2, zone D10) the demo edges cite; `size_crop_key`
  `{topology: "demo_mechanism", node: "arm_tip"}` resolves to
  `by_topology_node.demo_mechanism.arm_tip`, a whole-sheet resolved entry copied
  from the demo edge's. The number is invented like every number in the demo
  mechanism, and nothing claims it is a Joby part.
- `post_strut_bushing`: `size_gap` text and no size (the builder refuses both).
- The other four nodes: `size`, `size_gap`, `size_crop_key` all `null`, as
  `project_node()` writes an unsized node.
- `unresolved_topology_node: []`: the one sized node crops, so the builder
  would write an empty list.
- Shape copied from the real projection's `hub_spindle_bore_axis` node and
  `crops.json`'s `by_topology_node` entry, not invented.

## Other drift

None found: the two `[real]` shape checks were the only reds, and both
close with these two files (see the verified run in the report).

## Fifth sighting of `fixture_drift` — why the builder-side check missed it

`tests/test_viewer_fixtures_carry_every_key_the_tracked_inputs_carry.py` asks
only about keys a builder copies *verbatim* from tracked input: the stack file
whole and `Part` fields. `project_node()` writes `size_gap` from a `Node` field
but builds `size` (with the library row folded in) and `size_crop_key`
itself, and `by_topology_node` is computed from crops entirely; nothing tracked
states them, so by that test's own stated rule they stayed `[real]`-only, and
`[real]` is skipped in every worktree. The check was meant to cover this class
and covers only its verbatim half. What would: extend it to `Node` — every
`dataclasses.fields(Node)` name the projection copies (`size_gap`) — and add a
small builder-side pairing that calls `project_node()` on a one-node
`Topology` (with and without size) and `build_index()` with empty arguments,
then asserts the fixture carries each key those return. Both run on tracked
code alone, so a worktree would see the next key. Not done here (outside the
handoff's scope: fixtures only); filed as
`docs/issues/ISSUE_20261204_the_fixture_drift_check_covers_only_verbatim_keys.md`.
