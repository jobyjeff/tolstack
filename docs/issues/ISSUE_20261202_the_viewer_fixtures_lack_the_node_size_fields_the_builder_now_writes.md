---
type: bug
priority: high
status: resolved
area: viewer fixtures
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261202_a_high_confidence_proposal_stands_until_jeff_says_otherwise.md
class: fixture_drift
handoff: docs/sessions/HANDOFF_20261204_the_viewer_fixtures_carry_the_node_size_keys.md
resolution: triage 2026-12-04: staged the_viewer_fixtures_carry_the_node_size_keys (re-arms the fast [real] witnesses; still red, size_crop_key/by_topology_node absent from both fixtures on 93a6ea28); twin ..._node_size_keys_the_size_handoff_added closed as its duplicate -- raised to high 2026-12-04 (triage batch merge): after the trunk rebuild it reddens trunk's default tier (test_viewer_js_suite_is_green) and voids ~33 fast mutation witnesses per gate run
---

# The viewer's fixtures lack the node-size fields the builder now writes

Commit `3a802fc1` ("topology: a node's size and size_gap are loaded, projected and cropped", on `integration`) made the builders write `topologies[].nodes[].size`, `size_crop_key` and `size_gap`, and the crops projection's top-level `by_topology_node` and `unresolved_topology_node`. Neither `apps/viewer/topology_fixtures.js` nor `apps/viewer/fixtures.js` carries them.

So `node apps/viewer/run_tests.cjs`, run against a projection built from any tree that holds `3a802fc1`, has two red `[real]` checks:

- `[real] the topology fixture's shapes still match the builder's`: "topologies[].nodes[]: the projection writes [size, size_crop_key, size_gap] … REGENERATE it"
- `[real] every fixture shape still matches the builder's`: "crops (top level): the projection writes [by_topology_node, unresolved_topology_node] … ADD THEM TO fixtures.js"

The main checkout's projections were built from `151443f7`, which is older, so the main-checkout run is green and this stays hidden until the next rebuild. Seen on a scratch root rebuilt from `handoff/a_high_confidence_proposal_stands_until_jeff_says_otherwise` (`C:\workspace\tolstack\data\scratch\hc1202`). That branch does not touch the builders or the fixtures.

Fix: regenerate `topology_fixtures.js` (its header says how), and add the two crops keys to `fixtures.js`.

> **Addendum 2026-12-04 (handoff `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`).**
> While these two stand, the viewer's fast tier is red before any mutation whenever its
> `[real]` checks are armed, so the witness runner reports every fast `[real]` entry
> "NOT WITNESSED (the tier was red before the mutation)". Measured on
> `fast__real-on-the-end-stop-model-the-resolver-s-own-and-touchi__48dab2dd` with
> `--repo C:/workspace/tolstack/data/scratch/rv_hub1203`: the clean run's only reds were
> these two. Fixing the fixtures is what arms the fast `[real]` witnesses again.
