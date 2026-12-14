---
type: feature
priority: low
status: deferred
area: apps/viewer/map
reporter: agent
audience: strategy
found_by: docs/sessions/reviews/REVIEW_20261212_the_blade_root_is_a_line_through_its_two_bearings.md
class: topology_layout
defer_until: 2027-01-13
---

# The map draws no hinge between the hub and the blade

Until 2026-12-11, v2 had a shared node, `hub_blade1_root_bearing_bore`, between
the hub and the blade root. The map drew it as one connector wearing the rotary
symbol, and the tree's joint row read "rotary".
`the_blade_root_is_a_line_through_its_two_bearings` retired that node. The
hinge is now the line through the two bearing fits, and it exists only as
`joint_lines.blade_hinge` in the sensitivities projection.

Here is what v2's map shows now:

- `blade_root_outboard_seat_in_bearing_bore` and
  `blade_root_inboard_race_on_outer_raceway` each appear as a connector
  between the blade body and the base, with the boss-in-bore symbol.
- The hub's two shrink fits (`blade_outboard_bearing_shrink_fit` and
  `blade_inboard_bearing_outer_race_shrink_fit`) hold those bearings.
- No connector stands for the joint those two fits make together.
- No rotary symbol is drawn between the hub and the blade.

The browser map suite now pins this state, in "[real] the blade's hinge is its
two bearing fits…".

## The question for a page handoff

Should the map draw the hinge itself? It would be the line through the two
fits, a rotary joint between the blade and base districts, read from
`joint_lines`. Or are the two fits the drawing? The tolstack handoff fenced
`apps/viewer/` off, so neither choice was made there. If the hinge is drawn,
that suite's check moves with it.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13.
