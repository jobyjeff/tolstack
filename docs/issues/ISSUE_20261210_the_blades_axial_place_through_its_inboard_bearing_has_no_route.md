---
type: bug
priority: med
status: deferred
area: topology/v2 blade root
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
class: unresolved_loop
defer_until: 2026-12-28
---

# The blade's axial place through its inboard bearing has no route in v2

**Fix in one line:** add the axial chain: hub shoulder → 212475-003 end face
→ raceway → the 211395-007 flange (face A's partner). Name the inboard joint
as an angular-contact ball bearing, not as `pin_in_bore` alone.

**What the drawings show:**
- 214373-003 sheet 2, DETAIL B, note 6: the 212475-003 outer race is seated on
  the hub's shoulder (within 50 µm).
- 216231 B.1 sheet 3, SECTION C-C, and its parts list (find 3): 21 balls,
  WB13/32SN2-1G5 (13/32 in, 10.319 mm, grade 5 Si3N4), slot loaded.
- They carry the blade's axial load onto the integral raceway of the 211395-007
  inboard fitting (R5.31; 212475's is R5.417).

So the inboard bearing places the blade along its axis as well as across it.

**What v2 has:**
- `blade_root_inboard_race_on_outer_raceway` is a radial `pin_in_bore`.
- No node on the hub's shoulder or on the race's end face.
- The only route from the hub to the blade's pitch-arm shoulder is
  `hub_blade1_root_bearing_bore`
  (`ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md`),
  which carries no axial dimension.
- The edge's note says the ball diameter is not in hand. 216231 find 3 gives
  it.

**Effect on the study:** where the pitch-link bore sits along the blade axis
(215071's tab from A) has no route back to the hub. This is likely second
order for the stop angle, so the priority is med, not high.

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f04_blade_axial_location.png`.

## Addendum 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings): not done, set back to open

The handoff fenced this in only "if it falls out", and it did not: the blade's
hinge is now the line through its two bearings, a radial reading on both
bodies (each support's shift across the axis), and nothing places the blade
along its axis. So the gap this issue names is unchanged: no node on the hub's
shoulder or on the race's end face, no axial chain. Two facts gathered on the
way, for whoever takes it:

- 212966-006 sheet 4, DETAIL G (8:1): the shoulder the outer race seats
  against is the step from the Ø 92.030 bore (datum D) down to a Ø 79.985
  +0.000/-0.025 lip, 2.40 +0.05/-0.25 deep, ↗ 0.05 D-E. 214373-003 note 6
  ("fully seated ... 50 micron max") is flagged on sheet 2's SECTION A-A, not
  DETAIL B (DETAIL B is the spindle bearing).
- 212475-003 prints no axial place for its raceway's centre (note 3 defers to
  the model), and 211395-007's DETAIL B gives a boxed 9.00 from face A to the
  land/raceway boundary in blue, absent from the text layer: possibly a
  markup, to be confirmed before use.

The `handoff:` line is removed so this handoff's Complete does not resolve it
unfixed.

## Addendum 2026-12-12 (the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered): the chain is in the model; the route stops in the propagation

Entered in v2, each value cited:

- `hub_blade1_outboard_bearing_shoulder` (212966-006 DETAIL H) and
  `hub_blade1_inboard_bearing_shoulder`, one node on the hub and the
  212475-003 race: DETAIL G's face with the race's datum A seated on it
  (214373-003 note 6 a note on the seat). Bound by proposals 0212 and 0213
  (hub mesh faces 202 and 118, high, unchecked until Jeff's tick).
- The shoulder's axial place: **DETAIL F's 57.750 ±0.050** between the two
  shoulders (traced, zone H8). DETAIL G's 2.40 is the relief's width, not the
  face's place (correcting the 12-11 addendum's reading).
- Each shoulder's ↗ 0.05 D-E to its bore; the race's ⊥ Ø0.05 A; the raceway
  along the axis from A (⌓ 0.050 B A, ±0.025; note 3 leaves its basic place
  to the model); the blade's integral race along the axis from 211395-007's
  A (⌓ 0.05 B A, ±0.025).
- **The 9.00 of DETAIL B is not confirmed.** It is in the text layer (spelled
  '9 . 0 0', so a plain search misses it), boxed as basic, but it is the only
  dimension on the sheet drawn in blue, the page carries no PDF annotation,
  and the sheet is stamped PRELIMINARY 05/28/2025. Not used; the edge's band
  is the black profile frame's.

What still stops: the 57.750 row is `unresolved_loop` (the race's shrink fit
holds it in every freedom; addendum on
`ISSUE_20261211_the_tangential_lug_seats_tilt_stops_on_the_press_fit_that_holds_its_bushing.md`),
the two profile rows are `no_rule`, and the inboard joint stays `pin_in_bore`,
so no axial freedom crosses to the blade. Status stays `open`: the gap this
issue names is now a propagation gap, not a model gap.

## 2026-12-14 triage sweep

Med beyond budget, deferred to 2026-12-28: the chain is in the model (12-12 addendum); what is left is the 57.750 row's unresolved loop and the inboard joint's naming, batch 4's model work (REVIEW_20261213_batch_3.md, 'What batch 4 would hold'), held by the plan's third stop rule until Jeff answers. Class unresolved_loop (its program landed 12-08, so a date).
