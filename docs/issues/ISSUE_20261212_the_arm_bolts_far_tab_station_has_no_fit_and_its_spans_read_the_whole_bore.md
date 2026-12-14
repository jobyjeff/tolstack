---
type: feature
priority: low
status: deferred
area: tolerance_stack/zone_rules
reporter: agent
audience: strategy
class: held_shape
found_by: docs/sessions/HANDOFF_20261212_the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered.md
defer_until: 2027-01-13
---

# The arm bolt's far-tab station has no fit, and its spans read the whole bore

F11 split the NAS8703DU8 bolt's link-bore station into
`pitch_arm_bolt_shank_at_near_tab` and `pitch_arm_bolt_shank_at_far_tab`, with
the race's station between them, as the other three bolt stacks are. Two
things the rules cannot yet read keep it from being the "line through two
points" Jeff's rule asks for:

1. **One fit, not two.** The far tab is the same bore (215071-C's one
   Ø 4.826 callout through both tabs). A second `pin_in_bore` from the far
   station to `pitch_arm_link_bore` holds the bolt by a seat and two pilots
   on one part, which no `zone_rules.HELD_SHAPES` row reads: measured, the
   bolt goes `second_pilot` and three rows stop, among them
   `pitch_arm_bore_to_link_bore` (0.102290 at −7). So only the countersunk
   tab's station has the fit, and the far station hangs on the shank's
   straightness alone: `pitch_arm_bolt_shank_race_to_far_tab` stops
   `no_frame` at both stops. A shape for "a pin held at two places in one
   part, with a seat" (the `two_supports` reading with both supports on one
   partner) would let both fits stand.
2. **Each span reads the whole bore.** A station framed from its bore takes
   the bore's measured span (`_place_span`), and the link bore is one node
   across both tabs (−10.34 to 1.00, 11.34 long). So
   `pitch_arm_bolt_shank_near_tab_to_race` reads 0.004 × 11.34 (0.035685 at
   −7, the same as the one span before the split), not the near tab to the
   race. A station needs its own tab's piece of the bore (the bore's two
   cylinders, faces 78/79 and 275/276) for its span to be its own.

Neither moves a total today: the near span equals the old one, and the far
span is a named gap.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13.
