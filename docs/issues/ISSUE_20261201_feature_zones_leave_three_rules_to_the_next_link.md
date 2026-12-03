---
type: feature
priority: med
status: resolved
area: tolerance_stack/feature_dof
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261201_a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them.md
strategy: dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md
handoff: docs/sessions/HANDOFF_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md
resolution: triaged 2026-12-02 (triage): feature-layer design, an input to night 2 of docs/SCOPE_end_stop_feature_solver.md, which strategy stages from dispatch/docs/strategy/HANDOFF_20261201_2_strategy.md after Jeff's review; not staged by triage so it does not race that chain | burndown #7 2026-12-02 (strategy): Routed. Rule 1 (two zones intersect) is item 3 of `a_part_held_by_several_resolves_and_two_zones_intersect`, with the lug's hand value 0.425025 / 0.416455 recomputed by the strategy session. Rule 2 (a footprint is the points the face reaches) is its item 6. Rule 3 landed 2026-12-01 (a frame's origin is its feature's middle). | resolved 2026-12-02 (a_part_held_by_several_resolves_and_two_zones_intersect): rule 1, a tube and an orientation on one axis intersect (feature_dof.AxisTubeAndOrientation, exact, the lug 0.425025 / 0.416455); rule 2, a rectangle footprint only where the face reaches its corners, else no footprint; rule 3 landed 2026-12-01 (a frame origin is its feature middle)
---

# The feature zones leave three rules to the next link of the feature solver

> **Burndown #7, 2026-12-02 (strategy).** Routed. Rule 1 (two zones intersect) is item 3 of `a_part_held_by_several_resolves_and_two_zones_intersect`, with the lug's hand value 0.425025 / 0.416455 recomputed by the strategy session. Rule 2 (a footprint is the points the face reaches) is its item 6. Rule 3 landed 2026-12-01 (a frame's origin is its feature's middle).

`tolerance_stack/feature_dof.py` (2026-12-01) gives a closed-form worst case for
**one zone on one feature**. Three things the next links (the fit and callout
rules, the frames, the propagation; scope rows S1, S4 to S7 of
`docs/SCOPE_end_stop_feature_solver.md`) must decide were fenced out of it:

| # | Rule | Why it matters | Recommendation |
|---|---|---|---|
| 1 | **Two zones on the same feature intersect; they do not add.** A slab (`± t` location) plus a tighter orientation callout on the same face, or a position tube plus a perpendicularity of the same bore, bound one deviation set: the intersection. Summing the two zones' worst cases (or folding them as two terms) overstates the tilt the face can have. `feature_dof` has no closed form for an intersection. | Every face with a location and an orientation callout. | For the slab + orientation pair, the intersection of two cross-polytopes (rectangle) or two cones (round) has a vertex form that could be derived and pinned the same way; until then, take the zone with the smaller worst case for the functional at hand (a bound, conservative) and print that it was chosen. Do not sum. |
| 2 | **A footprint is the points the face reaches, not its bounding box.** A tilt is bounded by the face's extreme points; a face that does not fill its rectangle (an L-shape, a face with a cut-out at a corner) tilts *further* than the rectangle allows, so a bounding-box footprint understates it. A round or annular face is exact as `round` with its outer radius; a bounding square around a round face understates a diagonal tilt by up to `sqrt(2)`. | The frames handoff (S1) emits footprints. | Emit `rectangle` only for a face whose corners are on the face, `round` for a disk or annulus, and a gap otherwise. |
| 3 | **An axis zone's frame origin is the middle of its length.** `AxisTube` and `AxisOrientation` assume the axis is centred on the frame origin over `L`. A bore whose fitted axis origin sits elsewhere must be re-originated along its axis before the zone is asked anything (a shift of the origin along the axis changes no freedom, only the lever arm). | The frames and fit rules. | The fit rule places the origin at the engagement's middle and says so on the row. |

## Addendum 2026-12-02 (walk `the_walk_works_one_joint_by_hand_and_prints_the_scope`): the interim rule in row 1 undercounts a tube plus an orientation

Row 1's interim suggestion, "take the zone with the smaller worst case ... (a
bound, conservative)", holds only when both zones bound the same freedoms. A
position tube bounds the two shifts and the two tilts; an axis orientation
zone bounds the tilts alone. Its worst case counts no shift, so it is not a
bound on the pair.

Measured on the plate's link lug (`pitch_plate_link_flanged_bushing_height`,
`⌖ Ø0.2 A B C over Ø0.1 A`, L = 3.2600), with the lug's proposal (event 0128)
accepted in a scratch copy of the log only. Degrees of blade pitch, worst
case:

| | −7 | +72 |
|---|---:|---:|
| the tube alone (the code's row) | 0.6927 | 0.6787 |
| the orientation zone alone | 0.3463 | 0.3394 |
| **both at once** (SLSQP over the end displacements, 40 starts; a 41 × 180 grid agrees to 0.01%) | **0.4250** | **0.4165** |

The smaller of the two would print 0.346, which is 19% under the joint
answer. The intersection is a small convex problem: the end displacements
`p+`, `p−` each in a disk of radius t/2, and `|p+ − p−| ≤ t_o`. For tube plus
orientation the optimum puts one end at the centre and the other at radius
t_o along the tilt's gradient (both stops, above), so a closed form looks
reachable. linkage's re-solve agrees with the linear 0.4250 to 0.46%
(re-solved 0.4231).

## Resolved 2026-12-02 (`a_part_held_by_several_resolves_and_two_zones_intersect`)

Rule 1, a tube and an orientation on one axis intersect (feature_dof.AxisTubeAndOrientation, exact, the lug 0.425025 / 0.416455); rule 2, a rectangle footprint only where the face reaches its corners, else no footprint; rule 3 landed 2026-12-01 (a frame origin is its feature middle). The measurement is in
`docs/sessions/lessons/LESSONS_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md`.
