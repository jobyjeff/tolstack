---
type: feature
priority: med
status: deferred
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: held_by_the_feature
found_by: docs/sessions/active/HANDOFF_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md
defer_until: 2026-12-24
resolution: deferred (triage 2026-12-10): med beyond the 3-handoff budget, 14 days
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
