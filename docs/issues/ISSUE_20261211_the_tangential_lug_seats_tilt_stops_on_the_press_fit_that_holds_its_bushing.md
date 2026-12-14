---
type: feature
priority: low
status: deferred
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: unresolved_loop
found_by: docs/sessions/HANDOFF_20261211_four_open_rows_close_on_what_is_already_in_hand.md
defer_until: 2027-01-13
---

# The tangential lug seat's tilt stops on the press fit that holds its bushing

`pitch_plate_tan_link_flanged_bushing_bore_to_seat` now has a zone. The seat
(215735-001 face 577) has a footprint: the rectangle at its smallest reach,
22.42 x 18.87, scale 0.9692 (2026-12-11, `feature_geometry.rectangle_reach`).
The `⊥ 0.05 F` reads as the seat's two tilts over it (`square_to_bore`).

The composed row still stops at both stops, now on a different reason:

> `unresolved_loop`: the deviation moves `['tan_link_flanged_bushing_plate_seat']`
> of `flanged_bushing_nas77a3_015a_tan_link`, which is held (press) by members
> it does not move: press `tan_link_flanged_bushing_press_fit` on
> `pitch_plate_215735_001` (still)

The seat is a node that the plate shares with the NAS77A3 bushing's flange. The
seat's tilt moves that node. The bushing, though, is held to the plate by its
press fit alone (`zone_rules.hold_part`). A press fit holds every freedom,
and it does not move, so the propagation finds a part moved through a node that
is not one of the members holding it, and stops.

## Options

| # | Reading | This row |
|---|---|---|
| 1 | **The press fit holds the bushing.** A node of a held part that is not one of its holding members moves nothing: the seat's tilt does not reach the bushing. | 0 (held) at both stops, a term |
| 2 | **The flange seats the bushing.** Its holding is a press fit plus a seat. The bore keeps the two shifts and the flange keeps the normal shift and both tilts, as `clamped` reads a race between two faces. | the seat's tilt over its footprint moves the bushing and the tangential link's upper race on it: a term near the 0.02 / 0.03 deg of the flange's own thickness row |
| 3 | Keep the gap | gap |

Recommendation: **2**. It is how a flanged bushing is installed: pressed until
the flange is home. It also matches what the model already reads for the
flange's thickness (`tan_link_flanged_bushing_flange_thickness`, which derives
0.020 / 0.032 deg through the same flange). Option 1 makes the row a zero that
the part does not justify.

Either way, the seat's place along the bolt stays a separate named gap
(`ISSUE_20261209_nothing_places_the_tangential_lug_seat_along_the_bolt.md`).

## Addendum 2026-12-12 (the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered): a second sighting, on the blade's axial chain

The same stop on another part. `hub_blade1_outboard_to_inboard_bearing_shoulder`
(212966-006's 57.750 ±0.050 between the hub's two bearing shoulders) moves
`hub_blade1_inboard_bearing_shoulder`, the seat the 212475-003 inboard race's
datum A sits on. The race is held by its shrink fit
(`blade_inboard_bearing_outer_race_shrink_fit`) in every freedom, so the row
reads `unresolved_loop` at both stops: "held (press) by members it does not
move". Physically the shrink fit holds the race across the axis and the seat
places it along it (214373-003 note 6, fully seated). Even once the race
moves, the inboard joint (`blade_root_inboard_race_on_outer_raceway`,
`pin_in_bore`) carries no axial freedom to the blade, so a press-and-seat rule
here is half the route; the other half is an angular contact bearing's axial
place, which no joint reads yet (the model's notes say so on the joint).

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13; class unresolved_loop's program landed 12-08, so a date.
