---
type: feature
priority: med
status: resolved
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: unresolved_loop
found_by: docs/sessions/HANDOFF_20261204_a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes.md
resolution: triaged 2026-12-08 into the_clocking_bolts_carry_both_clearances_into_the_propagation (option 1: the note on pitch_arm_clocking_holes_on_blade_root says the joint's play is the bolts' two clearances); resolved 2026-12-09: the bolts are the `two_patterns` held shape; the arm's clearance row derives 0.030360 deg of pitch at each stop (0.0354 / 66.80764 rad x 57.2958, the hand figure ±0.0304); it was an unresolved_loop gap and no term of the pitch stack
handoff: docs/sessions/HANDOFF_20261208_the_clocking_bolts_carry_both_clearances_into_the_propagation.md
---

# The clocking bolts, held by two patterns, stop the arm's clocking row in the propagation

Since `a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes`,
`zone_rules` gives `pitch_arm_clocking_fastener_clearance` a zone:
`two_supports`, `axis_two_points`, 0.0177 at each of the arm's two clocking
holes, span 66.81 (215071-C 2X Ø 6.35 ±0.01 less the NAS6304U10D shank's
.2490 in min: clearance 0.0354). The propagation stops it:

> `unresolved_loop`: clocking_bolts_nas6304u10d is held by ['blade_root',
> 'pitch_arm'], in no shape the rules know, and the deviation reaches it

The bolts' part has one `pattern` fit on each side (the arm's holes and the
root's holes), and `body_propagation`'s holding table knows no shape made of
two patterns on two parts. Putting the zone on the bolts' shank instead of the
arm's holes (how `pin_in_bore` places its feature) gives the same gap, measured
on a scratch rebuild. `body_propagation.py` was fenced from that handoff.

**Size, by hand:** the zone in the frame of `pitch_arm_bore_to_clocking_holes`
(the same record, frame and span) with that row's gradient (−57.2958 deg per
rad of `tilt_2`, at both stops) gives **±0.0304 deg** of pitch at each stop:
0.0354 / 66.81 rad. The first cut carries the row meanwhile; no total moved.

**Options for the strategy session:**

1. Read the bolts as a part held by two fastener patterns on two parts: the
   arm's turn about the root is the sum of the two clearances' turns, so the
   bolts move with whichever side holds them and each clearance row adds its
   own turn. Recommended: it matches the authored note on
   `pitch_arm_clocking_holes_on_blade_root` ("the joint's play is the bolts'
   two clearances").
2. Treat the bolts as a press fit on one side by ruling, so the other side's
   clearance is the joint's whole play. Smaller, but it needs a ruling Jeff has
   not made.

The blade-root row (`blade_root_clocking_fastener_clearance`) stops earlier,
in `zone_rules`, on its holes' frame:
`ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`.
