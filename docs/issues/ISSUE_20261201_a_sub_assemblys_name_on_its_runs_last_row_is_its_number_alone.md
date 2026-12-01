---
type: chore
priority: low
status: deferred
area: viewer/grid
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261130_an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d.md
defer_until: 2026-12-31
class: internal_id_as_display_name
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# A sub-assembly's name on its run's last row is its number alone

Since 2026-11-30 a bearing whose grid run starts on a race's row says its
name on the run's last free row (`VA.gridBraces`' `nameRow`,
`tvbrace__label--foot`). The label is `VA.gridPartLabel` -- the part's
number, as every bracket label is -- so on v2 it reads `MS14101-3` under a
race whose own number is also `MS14101-3`
(`docs/sessions/lessons/shots/an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d/grid_assemblies_bearing_name_3_1920.png`).
Bracket labels take no pointer (they lie over the PART cells, which are the
row's click targets), so the bearing's everyday name ("spherical bearing,
pitch arm end") is reachable only on its fold's hover, on the run's first
row; the row the name sits on has an empty description cell.

Options: (a) put the bearing's everyday name in that row's empty
description cell, muted; (b) give the foot label the description's words
instead of the number; (c) leave it -- the number is the bracket convention.
Recommendation: (a), the cell is empty and already the place a name is read.
