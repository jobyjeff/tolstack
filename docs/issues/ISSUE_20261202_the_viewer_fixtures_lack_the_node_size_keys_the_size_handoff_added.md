---
type: bug
priority: med
status: closed
area: apps/viewer fixtures
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
class: fixture_drift
resolution: triage 2026-12-04: duplicate of ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md (same two red [real] checks, same fix); not fixed by the size handoff's follow-ups (fixtures still lack the keys on 93a6ea28); staged there as the_viewer_fixtures_carry_the_node_size_keys
---

# The viewer's fixtures lack the node size keys the size handoff added, and two [real] checks are red

Two `[real]` checks in `node apps/viewer/run_tests.cjs --repo <root>` are red
against any projection built since
`a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`
(merged into `integration` 2026-12-02). That handoff ran the tier with
`[real]` skipped, so it did not see them:

- `[real] every fixture shape still matches the builder's`: crops.json's top
  level carries `by_topology_node` and `unresolved_topology_node`, and
  `apps/viewer/fixtures.js` does not.
- `[real] the topology fixture's shapes still match the builder's`:
  `topologies[].nodes[]` carries `size`, `size_crop_key` and `size_gap`, and
  `apps/viewer/topology_fixtures.js` does not ("REGENERATE it (its header says
  how)").

Measured on 2026-12-02 against a scratch root built from
`handoff/the_december_2_rulings_are_entered`: 621/623, these two the only reds.
That branch adds no projection key; it was fenced from `apps/`. The fix is the
fixtures' regeneration (and the crops fixture's two keys), the same family as
`ISSUE_20261104_a_builder_key_added_to_the_topology_projection_does_not_regenerate_the_viewer_fixture.md`.

> **Addendum 2026-12-03 (review of `the_december_2_rulings_are_entered`).** A twin
> landed on `integration` the same day, filed by another handoff:
> `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`.
> Same defect (the size handoff's `size`, `size_crop_key`, `by_topology_node`
> keys missing from `fixtures.js` / `topology_fixtures.js`). Whoever fixes one
> resolves both.
