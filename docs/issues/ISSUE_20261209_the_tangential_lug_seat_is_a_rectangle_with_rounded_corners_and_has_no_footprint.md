---
type: feature
priority: med
status: resolved
area: tolerance_stack/feature_geometry
reporter: agent
audience: strategy
class: footprint
found_by: docs/sessions/HANDOFF_20261209_four_rules_derive_the_rows_that_wait_on_no_one.md
resolution: burndown 2026-12-11 (strategy): batch 2's `four_open_rows_close_on_what_is_already_in_hand`, deliverable 3, is this issue's option 2. -- handoff completed 2026-12-11 -- closed automatically by dispatch when handoff `four_open_rows_close_on_what_is_already_in_hand` moved to completed/; not independently verified.
handoff: docs/sessions/HANDOFF_20261211_four_open_rows_close_on_what_is_already_in_hand.md
---

# The tangential lug seat is a rectangle with rounded corners, and has no footprint

`pitch_plate_tan_link_flanged_bushing_bore_to_seat` now reads its callout the
way 215735-A means it (`zone_rules`' `square_to_bore`, 2026-12-09): the
`⊥ 0.05 F` is the seat's two tilts over its footprint, the `±0.08` and the
`⌖ 0.2 A B C` are `no_zone`. It still stops, on `no_footprint`: the plate's
face 577 (mesh `0d6f23ee`, 215735-001) is a 23.14 x 19.47 rectangle whose
corners are rounded, so a corner of the rectangle is 0.311 off the face --
2.06% of the half-diagonal, against the 2% `corner_fraction` allows. Its hull
is not on one circle, so the ring-with-cut-outs rule does not reach it either.
The pitch arm's datum A is the only other bound planar face with no footprint
(27% miss).

## Options

| # | Rule | This row | Cost |
|---|---|---|---|
| 1 | Keep the gap | gap | none |
| 2 | **A rectangle at its smallest reach**: a face that misses its corners is the same rectangle scaled about its centre until every corner is on the hull -- the rectangle analogue of the ring rule, always on the safe side | a number; overstated by about 2% here | a few lines in `plane_footprint` beside `hull_reach`, a brute-force test; it also gives the pitch arm's datum A a footprint (about 0.7 scale) |
| 3 | An exact polygon footprint (the ring issue's option 3): the slab's support over the hull's vertices | the exact number | a new closed form in `feature_dof` |
| 4 | Raise `corner_fraction` | a number, not always on the safe side | one constant; wrong in kind -- 0.31 is a fillet, not float noise |

Recommendation: 2, for the same reason the ring rule was taken; 3 when a face
needs the exact number.

## Strategy disposition, 2026-12-11 (burndown #8)

Batch 2's `four_open_rows_close_on_what_is_already_in_hand`, deliverable 3, is this issue's option 2.
