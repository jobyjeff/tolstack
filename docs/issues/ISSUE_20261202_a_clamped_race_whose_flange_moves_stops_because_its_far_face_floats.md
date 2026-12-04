---
type: feature
priority: med
status: deferred
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: held_by_several
found_by: docs/sessions/HANDOFF_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md
defer_until: 2026-12-18
resolution: triage 2026-12-04: end-stop design call for the night-3 strategy chain (docs/SCOPE_end_stop_feature_solver.md), not staged by triage so it does not race that chain; med beyond budget of 3, deferred 14d; class has no program, so a date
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
