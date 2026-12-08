---
priority: high
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-04 — the_viewer_fixtures_carry_the_node_size_keys: the viewer's fixtures carry the size keys the builders write since 12-02

Source: the 2026-12-04 triage sweep, from
`docs/issues/ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`
(its twin, `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_keys_the_size_handoff_added.md`,
is closed as a duplicate of it). Baseline: master `93a6ea28` (night 2 of the
end-stop feature solver merged, including
`a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`).
Scope: `apps/viewer/fixtures.js`, `apps/viewer/topology_fixtures.js`, and the
viewer's fast-tier checks only if a fixture change needs a check's expected
value moved. Do NOT touch: the builders (`scripts/build_topology_projection.py`,
`scripts/build_viewer_crops.py`), `tolerance_stack/` (a staged sibling,
`a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes`, owns
`zone_rules.py` and waits on this one), `scripts/run_viewer_browser_tests.mjs`
(the staged `the_right_click_premise_strips_the_step_faces_proposals_too` owns it).
Never write to `C:\workspace\tolstack\data\inbox\feature-identity\`.

## Why this matters now

Since `3a802fc1` the builders write `topologies[].nodes[].size`,
`size_crop_key` and `size_gap`, and the crops projection's top-level
`by_topology_node` and `unresolved_topology_node`. Neither fixture carries
them, so `node apps/viewer/run_tests.cjs --repo <root>`, against any root
rebuilt from a tree holding night 2 (now master), has two red `[real]` checks:

- `[real] the topology fixture's shapes still match the builder's`: "topologies[].nodes[]: the projection writes [size, size_crop_key, size_gap] … REGENERATE it"
- `[real] every fixture shape still matches the builder's`: "crops (top level): the projection writes [by_topology_node, unresolved_topology_node] … ADD THEM TO fixtures.js"

Measured four times on 2026-12-02..04 (621/623, 626/628; the walk's scratch
root `C:\workspace\tolstack\data\scratch\walk1203`). The main checkout's
projections are older, so the main checkout is green only until its next
rebuild; then the default tier's `test_viewer_js_suite` goes red on master.
And while these two stand, the witness runner reports every fast `[real]`
entry "NOT WITNESSED (the tier was red before the mutation)" (measured on
`fast__real-on-the-end-stop-model-the-resolver-s-own-and-touchi__48dab2dd`,
`--repo C:/workspace/tolstack/data/scratch/rv_hub1203`). This handoff re-arms them.

## Deliverables

1. **`topology_fixtures.js` carries `size`, `size_crop_key` and `size_gap` on
   every node.** Its header says how it is made: the real builder's
   `project_topology()` over the demo documents, with named hand patches
   recorded in the header. The demo documents no longer exist, so (as the
   header's second patch did) add the three fields with honest demo values and
   name the patch in the header: at least one node with a cited size and a
   `size_crop_key` that resolves into `fixtures.js`'s demo crops index, one
   with a `size_gap`, and the rest `null` the way the builder writes an
   unsized node. Read `scripts/build_topology_projection.py` for each field's
   exact shape when absent and when present; do not invent a shape.
2. **`fixtures.js`'s crops block carries `by_topology_node` and
   `unresolved_topology_node`**, beside the existing `by_topology` /
   `unresolved_topology` (around lines 439 and 466), shaped as
   `build_viewer_crops.py` writes them and addressed by the node that item 1
   gave a `size_crop_key`.
3. **No other drift left.** Run the two shape checks against a root rebuilt
   from master today; if a third key has drifted since, carry it too and say so
   in the lesson.

Sites: only the two fixture files and, if a fast check reads a count from
them, that check's expectation. No viewer code reads `size_crop_key` yet
(`ISSUE_20261203_a_nodes_preview_shows_its_parts_first_crop_not_its_own_size_crop.md`
is deferred), so nothing renders the new fields; that is deliberate.

## Definition of done

- `node apps/viewer/run_tests.cjs --repo <scratch root rebuilt from your tree>`
  (projections via `rebuild_projections.ps1 -RepoRoot`, plus a copy of `docs/`
  so the worksheet checks can read their sheets) is fully green with `[real]`
  armed; name the root and the count.
- `node apps/viewer/run_tests.cjs` (worktree, `[real]` skipped) green.
- The witness runner over the fast `[real]` entries, against the same root,
  reports them witnessed rather than "the tier was red before the mutation";
  record the command and its summary line.
- Default tier green (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`).
- Resolve `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`
  in its frontmatter when done (dispatch also auto-advances it from `handoff:`).
- Lesson (`docs/sessions/lessons/LESSONS_20261204_the_viewer_fixtures_carry_the_node_size_keys.md`):
  the demo values chosen and why they are honest; whether any other key had drifted;
  this is the fifth sighting of class `fixture_drift`
  (`ISSUE_20261104_a_builder_key_added_to_the_topology_projection_does_not_regenerate_the_viewer_fixture.md`
  is the fourth) — say in one paragraph why the builder-side check from
  `HANDOFF_20261030_display_name_reaches_the_viewer_fixtures_and_fixture_drift_is_caught_without_a_projection`
  did not catch this one before a rebuild (it was meant to), and what would.
