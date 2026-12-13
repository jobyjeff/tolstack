---
type: feature
priority: low
status: resolved
area: viewer/checklist
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261210_every_feature_and_edge_is_on_a_hit_list.md
handoff: docs/sessions/HANDOFF_20261211_the_grid_is_the_checklist.md
resolution: burndown 2026-12-11 (strategy): Jeff's 12-10 ruling decides it, the hit-list and the grid are one surface; staged in batch 2 as `the_grid_is_the_checklist`. -- handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `the_grid_is_the_checklist` moved to completed/; not independently verified.
---

# The Checklist sits in the short results pane under the grid, and has no address

The hit-list (`apps/viewer/views/checklist.js`) is drawn in the results column,
above the Preview. That keeps the map and the grid on screen, so a row selects
its element on both (the handoff's deliverable 4). On a 1700 × 1100 window the
pane is about 450 px tall under the grid's band, so a checker scrolls a
263-row table through a short window. The walk's shots are
`docs/sessions/lessons/shots/every_feature_and_edge_is_on_a_hit_list/02_*.png`
and `04_*.png`.

The page also has no address for the Checklist: `?topology=vpa_end_stop_v2`
opens the model, and the Checklist is one click further. A `checklist`
deep-link parameter would mean changing `VA.DEEP_LINK_PARAMS`, which is paired
against `apps/viewer/README.md`'s contract.

Options for a strategy session:

1. Let the Checklist take the grid's region while it is open. The map stays,
   and the grid's selection light moves to the table's row.
2. Keep it where it is, and give the results pane a remembered height while
   the Checklist is open.
3. Leave it as it is, and add only the deep link.

Recommendation: 1 plus the deep link. The grid repeats the edges the Checklist
already lists.
