---
type: feature
priority: low
status: resolved
area: viewer/preview
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
class: preview_reach
resolution: burndown 2026-12-11 (strategy): fixed by `a_feature_shows_its_own_citation_or_none` (completed 2026-12-10): a sized node shows its own size's crop (`apps/viewer/element_record.js`, `size_crop_key`); acceptance A3 passed on 2026-12-11.
---

# A node's Preview shows its part's first crop, not the crop of its own cited size

Seen in review of the hub-chain handoff, 2026-12-03
(`docs/sessions/lessons/shots/the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount/10_hub_outboard_bore.png`).

Selecting `hub_blade1_outboard_bearing_bore` opens a Preview whose note quotes
its size, 212966-006 sheet 4 DETAIL F, `Ø 106.310 0.000/-0.025`. The picture
under it is sheet 3 DETAIL D with `Ø 215.900` lit: the hub part's first
resolved crop, which `apps/viewer/views/topology.js` shows for each side's part
under every node of that part (the `detail__sides` block, "the part's first
resolved crop").

The node's own crop exists. `build_viewer_crops.py` resolves it
(`by_topology_node.vpa_end_stop_v2.hub_blade1_outboard_bearing_bore`, page 4,
zone B12, the right callout), and the topology projection carries
`size_crop_key` on the node. No viewer code reads `size_crop_key` outside its
tests. So a reader sees one callout's words over another callout's picture,
for every sized node on a part with more than one citation.

Options: (a) a node with a cited size shows its size's crop, and the part's
picture only when it has none; (b) show both, the size's first; (c) keep it,
and label the part's picture as the part's. Recommendation: (a). It is the
smallest change and makes the picture match the words above it.

## Strategy disposition, 2026-12-11 (burndown #8)

Fixed by `a_feature_shows_its_own_citation_or_none` (completed 2026-12-10): a sized node shows its own size's crop (`apps/viewer/element_record.js`, `size_crop_key`); acceptance A3 passed on 2026-12-11.
