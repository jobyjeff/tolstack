---
type: feature
priority: low
status: resolved
area: viewer/checklist
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md
handoff: docs/sessions/HANDOFF_20261211_the_grid_is_the_checklist.md
resolution: burndown 2026-12-11 (strategy): Jeff's 12-10 ruling decides it, the hit-list and the grid are one surface; staged in batch 2 as `the_grid_is_the_checklist`. -- handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `the_grid_is_the_checklist` moved to completed/; not independently verified.
---

# The Checklist does not yet say where a value comes from

Deliverable 4 of the slice asked for "linked", "hand reading" or "link waits on
Jeff" on every drawing-cited value's row "and in the Checklist (if it has
landed)". The Checklist (`every_feature_and_edge_is_on_a_hit_list`) had not
landed on this branch's base, so only the grid's rows, the Preview and both
study headers say it.

The projection already carries it: each edge's `link` and each node's
`size_link` (`state`, the callout, any disagreement or change), built by
`scripts/build_topology_projection.py`. When the Checklist lands, its 2D-source
column (Jeff, 2026-12-10: "manual citation or linked to PMI") reads that field,
and the words come from `VA.LINK_STATES` (generated from
`tolerance_stack/callout_links.py`), not a copy.
