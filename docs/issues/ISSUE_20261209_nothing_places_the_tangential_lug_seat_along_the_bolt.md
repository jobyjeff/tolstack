---
type: feature
priority: med
status: deferred
area: tolerance_stack/zone_rules
reporter: agent
audience: strategy
class: feature_model_gap
found_by: docs/sessions/HANDOFF_20261209_four_rules_derive_the_rows_that_wait_on_no_one.md
defer_until: 2026-12-24
resolution: deferred (triage 2026-12-10): med beyond the 3-handoff budget, 14 days
---

# Nothing in the end-stop model places the tangential lug seat along the bolt

The one named gap deliverable 4 of
`HANDOFF_20261209_four_rules_derive_the_rows_that_wait_on_no_one.md` leaves.
`pitch_plate_tan_link_flanged_bushing_bore_to_seat` runs from the lug's
flanged-bushing bore to the face the flange seats on, and 215735-A gives that
face a squareness to the bore and no place along it: the edge is now its two
tilts (`square_to_bore`) and nothing else. No other edge of the model reaches
`tan_link_flanged_bushing_plate_seat` along the bolt:
`pitch_plate_tan_link_flanged_bushing_radius` places the bore across its axis
(`⌖ Ø0.2 A B`), and the bore's press fit holds the bushing to the bore, not to
the face. The flange's own thickness, one step further, is worth 0.020 / 0.032
deg, so the seat's place along the bolt is not negligible.

## Which callout should carry it

215735-A sheet 2, SECTION A-A, the same frame the edge cites: `⌖ 0.2 A B C` on
the `3X 4.06 ±0.08` ear places the ear's centre plane from datums A B C (a
zone 0.2 wide, ±0.1), and the seat is one face of that ear, half the width off
it (±0.04 of the 4.06's band). An edge from the plate's datum frame to the seat
would carry both: the position as the centre plane's shift along the bolt, the
half-width beside it. The table reads neither today -- a position with no `Ø`
is `no_rule` (it bounds a centre plane), and the `±` is a size between the
ear's two faces. Both are this model's to author and the rule table's to read;
neither was moved onto the squareness edge.

## Strategy disposition, 2026-12-11 (burndown #8)

Kept. Batch 2's footprint rule closes this row's tilt, not its place along the bolt (0.02 to 0.03 deg); `four_open_rows` was amended so the row keeps naming that gap.
