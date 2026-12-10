---
type: feature
priority: med
status: resolved
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: held_by_several
found_by: docs/sessions/HANDOFF_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md
resolution: resolved 2026-12-09 by handoff four_rules_derive_the_rows_that_wait_on_no_one -- option 1: the held shape clamped_one_floating; the face held along the bolt by something else wins, the straight bushing slides with the race; the row is 0.020154 / 0.031566 deg (docs/sessions/lessons/LESSONS_20261209_four_rules_derive_the_rows_that_wait_on_no_one.md)
---

# A clamped race whose flange moves stops, because its far face floats

`tan_link_flanged_bushing_flange_thickness` (the tangential link flanged
bushing's flange, `+0/-0.13`) is the one loop of the five that neither derives
nor is the next handoff's two-support shape. On 2026-12-02 it stops with
`faces_disagree`:

> `tan_link_upper_inner_race` is held (clamped) by seat
> `tan_link_upper_inner_race_flange_seat` on `flanged_bushing_nas77a3_015a_tan_link`
> and seat `tan_link_upper_inner_race_clamp_seat` on `straight_bushing_214820_002`
> in shift_n, tilt_1, tilt_2, and the deviation moves one and not the other.

Jeff's rule was "a race clamped between two faces is held by them". That holds
while the two faces move together. Here the flange's thickness moves one face
and not the other. Physically the bolt's preload pushes the stack along: the
race and the straight bushing both shift by the flange's change, and the straight
bushing slides in its transition fit. Which face gives way depends on which one
is held along the bolt by something other than the race. The flange is a press
fit in the plate. The straight bushing is held only by its transition fit and
the bolt (a second pilot), so nothing holds it along its axis.

## Options

1. **The face held along the normal by something else wins** (here the flange,
   through its press fit), and the far face follows the race. That is one more
   row of `HELD_SHAPES`, a clamp with one floating face, plus a test on this
   part. It would derive this row.
2. Leave it stopped until the clamp's preload path is in the model (the nut
   and washer of NAS6403U14D are not).

Recommendation: 1, which is small and reversible. It also has to say what the
straight bushing then does, since it moves with the race.

## Resolved 2026-12-09

Option 1, as `zone_rules.HELD_SHAPES`' `clamped_one_floating`
(`zone_rules.float_clamp`, read by `body_propagation.holdings` once every
part's own holding is known). A face's part is held along the bolt when its
holding has a member that keeps a normal shift (a press fit, a seat); the
straight bushing, in no shape, is not. The race takes the flange's normal shift
and both tilts and stays on its bolt across it; the straight bushing slides
along the bolt by the race's motion there and nothing else
(`body_propagation._follow_the_clamp`). Two faces held, or neither, is still
`clamped` and still stops. `tan_link_flanged_bushing_flange_thickness` is now
0.020154 deg at -7 and 0.031566 at +72, all tilt. The tangential link's lower
race and the pitch link's upper race read the same shape; no deviation of the
study moves one of their faces alone, so no other row moved.
