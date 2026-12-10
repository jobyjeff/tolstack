---
type: feature
priority: low
status: deferred
area: viewer/kinematic
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261209_the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps.md
defer_until: 2027-01-09
class: kinematic_grid_coverage
resolution: deferred (triage 2026-12-10): low by default, 30 days
---

# The kinematic grid shows no row for the edges beside the hub chain

Since 2026-12-09 the end-stop study's stack entry for the hub's chain names 14
edges `beside` it (the bearings, the inboard support, both bores across the
hub's axis, the boss, the mount on its boss). Each is a row of the composed
study at both stops, and the projection marks it: `composed.stops[].rows[].beside`
is the chain's study id (`null` for every other row).

The grid draws the first cut's stack, so these rows have no line in it. The
header's hover already counts and names them with the other gap rows, and the
one that derives (`hub_spindle_to_tan_link_mount_face`, ±0.022 at −7) is in the
composed total. A reader cannot open them from the grid.

Options: (a) a group under the hub chain's stack row holding its beside rows,
with the composed figure only (no first-cut cells, which they have none of);
(b) leave them to the header's list. Recommendation: (a), so the one derived
row can be opened like any other. The viewer's `[real]` check that pairs grid
rows with composed rows already allows a `beside` row off the grid.
