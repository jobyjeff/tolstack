---
priority: high
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-02 — a_features_size_is_a_field_the_loader_reads_and_the_projection_carries: the loader, the projection and the crops carry a node's `size`

Source: `docs/issues/ISSUE_20261201_a_features_own_size_is_on_the_node_and_no_loader_carries_it.md`
(high, staged by the 2026-12-02 triage sweep). Baseline: trunk `151443f7`
(the 2026-12-02 batch merge, which carries all of night 1 of
`docs/SCOPE_end_stop_feature_solver.md`). Scope: `tolerance_stack/topology.py`,
`scripts/build_topology_projection.py`, `scripts/build_viewer_crops.py`,
`docs/DAG_TOPOLOGY.md`, and the tests for them under `tests/`. Do NOT touch
`docs/topologies/*.json` (the sizes are already authored there),
`tolerance_stack/zone_rules.py`, `tolerance_stack/body_propagation.py` and
`tolerance_stack/feature_dof.py` (night 2 of the scope ledger, staged by
strategy, owns them), and `apps/` (scope row O7: no page work outside S12 and
S14).

## Deliverables

1. **`Node` carries `size` and `size_gap`.** Since 2026-12-01, 29 nodes of
   `docs/topologies/topology_vpa_end_stop_v2.json` carry `size` (a dimension of
   the feature itself: `nominal`, `min`, `max`, a `source_ref`, and for a spec
   value `library: {subject, field}`) and 3 carry `size_gap` (the reason no
   size is cited). `Node.from_dict` (`tolerance_stack/topology.py`, ~line 542)
   keeps only dataclass fields, so both keys are dropped without a word. Add
   `size: Optional[Dimension]` (reuse `Dimension.from_dict`, ~line 699, if it
   fits the shape; otherwise say in the lesson why not) and
   `size_gap: Optional[str]`. A node that carries both is a `TopologyError`
   naming the node. Round-trip through `to_dict` if `Node` has one.
2. **Move the test off the raw file.**
   `tests/test_topology.py::test_v2_each_fit_end_cites_its_own_diameter_or_names_its_gap`
   (~line 3537) and its `V2_NODE_SIZE_KEYS` read the raw JSON. Read the sizes
   through `load_topology` instead, with the same assertions. Do not change
   what `zone_rules.py` reads (`_Size`, ~line 1060); note in the lesson the
   one-line change that would let it read the loaded field, for night 2.
3. **The projection carries it.** `scripts/build_topology_projection.py`
   serialises the loaded `Node`. Make `size` / `size_gap` appear on the node
   in `data/projections/viewer/topologies.json`, and pin that with a test over
   a small fixture (and a `[real]` check over v2: 29 sizes, 3 gaps, as of
   `151443f7`; read the counts off the file, don't trust these).
4. **The crops scan reads a node's `size.source_ref`.**
   `scripts/build_viewer_crops.py` scans edges' and stack elements'
   `source_ref`s, not nodes'. Each `size.source_ref` already names a zone, a
   bbox in its note, or a library row with a declared crop region. Add nodes'
   sizes to the scan so each cited diameter gets a crop record keyed so a page
   could find it later. Report in the lesson how many of the 29 come out
   `zone_cell` vs `sheet_full` (`sheet_full` is a whole sheet; Jeff has
   complained about those, so list each one).
5. **Docs.** `docs/DAG_TOPOLOGY.md` describes the two keys (what `size` is,
   that the fit rule reads it, and that `size_gap` is the named reason).

No guard is added here beyond the loader's both-keys refusal, which rejects a
file no author can mean. The issue's "check that the pin's band sits on the
pin's side" is **not** in scope: it is a new gate with no dated wrong outcome
behind it. If you measure a v2 fit where it is violated, file it.

The grid display of a size (the issue's item 2, second half) is scope row S14's
surface, not this handoff's. Say so in the lesson. Don't build page work.

## Definition of done

- `load_topology` on v2 returns 29 nodes with `size` and 3 with `size_gap`
  (or today's counts), and a node with both raises.
- The rebuilt `topologies.json` (run `scripts/rebuild_projections.ps1` in a
  scratch data root, or the projection builder with `--data-root` into
  `C:\workspace\tolstack\data\scratch\<slug>\`, never the shared
  `data/projections/`) shows them, and `crops.json` has a record per cited size.
- Default tier green per `CLAUDE.md`, plus the two fast node tiers. Any new
  guard gets its mutation spec (`scripts/mutation_witnesses/`) in the same
  change.
- Lesson (`docs/sessions/lessons/LESSONS_20261202_a_features_size_is_a_field_the_loader_reads_and_the_projection_carries.md`):
  the zone_cell/sheet_full table for the 29 crops, the one-line change night 2
  needs in `zone_rules._Size`, and whether `Dimension` fit the shape.
