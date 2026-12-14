---
type: feature
priority: med
status: resolved
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: held_by_the_feature
found_by: docs/sessions/active/HANDOFF_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md
resolution: burndown 2026-12-11 (strategy): in `the_blade_root_is_a_line_through_its_two_bearings`. -- handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `the_blade_root_is_a_line_through_its_two_bearings` moved to completed/; not independently verified.
handoff: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
---

# The pitch arm locating boss, framed on blade 1 at last, stops as held_by_the_feature

Since 2026-12-09 (`feature_identity.restating_proposal`) proposal 0192 stands
on blade 1's own mesh: the same four surfaces Jeff bound in 0162 on the
design blade. The boss's frame is now blade 1's declared occurrence, and the
study row `blade_root_boss_in_pitch_arm_bore` of
`vpa_end_stop_v2_blade_pitch_at_the_stops` no longer stops as
`other_occurrence`. It stops one step further, at both stops (-7 and +72),
contribution 0:

> gap `held_by_the_feature` -- "the deviation reaches blade_root, the body's
> root part, through pilot blade_root_boss_in_pitch_arm_bore: the bounded
> feature is how its own part is held, so that part moves by the inverse
> through its other members"

Measured on a scratch root built from
`handoff/the_same_faces_on_another_mesh_are_not_a_correction` @ `9f1711b6`
over the live log through 0210 (`data/scratch/same1209/after/`, never on
8000). Before (the dependency's `final/` root, `10b7babd`, log through 0209):
`other_occurrence`.

`ISSUE_20261202_a_deviated_feature_that_holds_its_own_part_is_a_gap_the_propagation_does_not_resolve.md`
was this gap for the piston body's rows, and is resolved for them (they now
stop as `unreached`). The boss is the blade root's own pilot into the pitch
arm, and the blade root is the root part of its body, so the case that issue
routed (a feature holding its own part) is back on a row of the composed
study. Which way the inverse should run here (move the arm about the boss, or
keep the boss row as the root's own seat) is the propagation's call, not the
binding layer's; `body_propagation.py` was fenced out of this handoff.

## Strategy disposition, 2026-12-11 (burndown #8)

In `the_blade_root_is_a_line_through_its_two_bearings`.

## Addendum 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings): done

The arm moves about the boss, and the root stays. A fit that holds another
part, sitting on the root's own part (the arm's bore on the root's boss),
moves that part by its own holding (here the pilot's two shifts, the seat
holding the tilts), and never flags the root part. `blade_root_boss_in_pitch_arm_bore`
reads 0.087339° at -7 and 0.085569° at +72. Lesson: `docs/sessions/lessons/LESSONS_20261211_the_blade_root_is_a_line_through_its_two_bearings.md`.
