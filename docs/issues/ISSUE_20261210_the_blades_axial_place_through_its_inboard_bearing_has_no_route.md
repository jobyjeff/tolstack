---
type: bug
priority: med
status: triaged
area: topology/v2 blade root
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
handoff: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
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
