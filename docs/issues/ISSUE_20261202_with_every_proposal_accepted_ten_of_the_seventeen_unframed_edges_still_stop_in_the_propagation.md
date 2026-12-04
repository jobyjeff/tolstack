---
type: feature
priority: high
status: resolved
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261201_the_walk_works_one_joint_by_hand_and_prints_the_scope.md
strategy: dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md
handoff: docs/sessions/HANDOFF_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md
resolution: triaged 2026-12-02 (triage): feature-layer design, an input to night 2 of docs/SCOPE_end_stop_feature_solver.md, which strategy stages from dispatch/docs/strategy/HANDOFF_20261201_2_strategy.md after Jeff's review; not staged by triage so it does not race that chain | burndown #7 2026-12-02 (strategy): Routed, all three options: the five loops and the three no-length rows in `a_part_held_by_several_resolves_and_two_zones_intersect` (items 1 and 2), the two held-by-the-feature rows in `each_stop_is_a_contact_between_two_faces`. Jeff accepted 27 of the 29 proposals on 2026-12-02, so the premise is now the real log. -- triage 2026-12-04: resolved by hand -- a_part_held_by_several_resolves_and_two_zones_intersect completed (merged 2026-12-04); remaining stopped rows are tracked in their own issues (clamped race faces_disagree; clocking holes now in the_clocking_bolts_clearance_rows issue, staged today)
---

# With every proposal accepted, ten of the seventeen unframed edges still stop in the propagation

> **Burndown #7, 2026-12-02 (strategy).** Routed, all three options: the five loops and the three no-length rows in `a_part_held_by_several_resolves_and_two_zones_intersect` (items 1 and 2), the two held-by-the-feature rows in `each_stop_is_a_contact_between_two_faces`. Jeff accepted 27 of the 29 proposals on 2026-12-02, so the premise is now the real log.

Tonight 17 of the study's 50 edges are gaps for one reason only: `no_frame`
(a surface not bound). The obvious reading is "Jeff accepts the 29 proposals
and those 17 rows derive". Measured, they do not.

## What was measured

A scratch copy of the binding log (`data/scratch/walk1202_all/`, never Jeff's
log) with every open proposal on a study end turned into a `bound` event:
the newest proposal per feature key, 26 from events 0119–0144 and three
from 0028–0030. Then the rail's last five steps (identity, fits, frames,
kinematic, sensitivities) from `integration` `674ede78`.

| | merged tree | every proposal accepted |
|---|---:|---:|
| ends: bound / mate / none | 20 / 9 / 34 | 49 / 14 / 0 |
| edges derived / gap | 11 / 39 | 18 / 32 |

The 17 `no_frame` edges, after:

| becomes | edges | which |
|---|---:|---|
| derived, nonzero | 2 | `pitch_plate_link_flanged_bushing_height` (0.6927 / 0.6787 deg, tube alone), `pitch_plate_tan_link_flanged_bushing_radius` (0.1735 / 0.2724) |
| derived, zero by construction | 5 | three press fits (`none`), `piston_head_lower_face_flatness` and `piston_head_upper_thickness` (locate no joint: S9's) |
| `unresolved_loop` | 5 | `piston_head_lower_thickness`, `pitch_arm_bore_to_link_bore`, `pitch_link_bolt_in_flanged_bushing`, `pitch_link_upper_inner_race_on_bolt`, `tan_link_flanged_bushing_flange_thickness` |
| `held_by_the_feature` | 2 | `piston_body_flange_to_top`, `piston_body_shoulder_to_top` |
| `no_length` | 3 | `pitch_arm_bore_to_clocking_holes`, `tan_link_bolt_in_flanged_bushing`, `tan_link_upper_inner_race_on_bolt` |

- **The loops** are the bolted stacks at the plate's lugs and the arm's link
  bore: a bushing, a race or a bolt held by two or three parts at once
  (`flanged_bushing_nas77a3_015a is held by pitch_plate_215735_001,
  pitch_link_upper_inner_race, bolt_nas6403u11d`). They are the
  press-plus-seat and clamped-race shapes
  `ISSUE_20261202_five_joints_of_the_end_stop_model_are_not_a_shape_the_compound_joint_reduction_knows.md`
  names, now hit by study rows.
- **`held_by_the_feature`** is the case
  `ISSUE_20261202_a_deviated_feature_that_holds_its_own_part_is_a_gap_the_propagation_does_not_resolve.md`
  filed as unbuilt "because no study edge hits it". Two do, once the piston
  body's faces are bound: the deviation reaches the plate, the body's root
  part, through four seats.
- **`no_length`**: a pin whose frame is its mate's (a bolt with no mesh, the
  pitch arm's clocking holes) has no span of its own, so the pin-in-bore
  rule cannot form an engaged length. The bore's own length is known.

## Why it matters for night 2

Night 2 composes the study (S8) from these rows. Binding alone moves 7 rows
and only 2 of them are numbers. The other 10 need the propagation and the
fit rule to grow, which is design, not binding. Options for the session that
stages it:

1. Resolve a part held by several (a bushing pressed into the plate and
   clamped by a bolt) by the order the joint is built in: the press holds
   it, the clamp adds nothing. A rule per shape, as the compound-joint
   reduction already does for seat + pilot + pattern.
2. For `no_length`, take the engaged length from the bore when the pin
   inherits its frame (the pin is at least as long as the hole it passes),
   and say so on the row.
3. Build `held_by_the_feature` as its issue proposes.

Recommendation: 1 and 2 tomorrow (they unblock 8 of the 10), 3 with S9,
since both its rows are the stop's axial chain. Small and reversible each.

## 2026-12-02 (`a_part_held_by_several_resolves_and_two_zones_intersect`): which of the ten now derive

On Jeff's real log (27 of the 29 accepted) and this handoff's branch, four of the
ten derive: `pitch_arm_bore_to_link_bore` (0.1023 / 0.1002),
`pitch_link_upper_inner_race_on_bolt` (0.0200 / 0.0196),
`tan_link_upper_inner_race_on_bolt` (0.0041 / 0.0065) and
`piston_head_lower_thickness` (0, it locates no joint). Three stop for a named
reason. `pitch_link_bolt_in_flanged_bushing` and `tan_link_bolt_in_flanged_bushing`
are `second_pilot`, the two-support shape of
`a_shaft_held_at_two_places_takes_its_axis_from_both`.
`tan_link_flanged_bushing_flange_thickness` is `faces_disagree`
(`ISSUE_20261202_a_clamped_race_whose_flange_moves_stops_because_its_far_face_floats.md`).
`pitch_arm_bore_to_clocking_holes` is `no_frame`: its binding is the proposal
that waits on a fix. The two `held_by_the_feature` rows are unchanged
(`each_stop_is_a_contact_between_two_faces`). The table is in `docs/sessions/lessons/LESSONS_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md`.

