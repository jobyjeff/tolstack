---
type: feature
priority: med
status: open
area: tolerance_stack/feature_dof
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261201_a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them.md
---

# The feature zones leave three rules to the next link of the feature solver

`tolerance_stack/feature_dof.py` (2026-12-01) gives a closed-form worst case for
**one zone on one feature**. Three things the next links (the fit and callout
rules, the frames, the propagation; scope rows S1, S4 to S7 of
`docs/SCOPE_end_stop_feature_solver.md`) must decide were fenced out of it:

| # | Rule | Why it matters | Recommendation |
|---|---|---|---|
| 1 | **Two zones on the same feature intersect; they do not add.** A slab (`± t` location) plus a tighter orientation callout on the same face, or a position tube plus a perpendicularity of the same bore, bound one deviation set: the intersection. Summing the two zones' worst cases (or folding them as two terms) overstates the tilt the face can have. `feature_dof` has no closed form for an intersection. | Every face with a location and an orientation callout. | For the slab + orientation pair, the intersection of two cross-polytopes (rectangle) or two cones (round) has a vertex form that could be derived and pinned the same way; until then, take the zone with the smaller worst case for the functional at hand (a bound, conservative) and print that it was chosen. Do not sum. |
| 2 | **A footprint is the points the face reaches, not its bounding box.** A tilt is bounded by the face's extreme points; a face that does not fill its rectangle (an L-shape, a face with a cut-out at a corner) tilts *further* than the rectangle allows, so a bounding-box footprint understates it. A round or annular face is exact as `round` with its outer radius; a bounding square around a round face understates a diagonal tilt by up to `sqrt(2)`. | The frames handoff (S1) emits footprints. | Emit `rectangle` only for a face whose corners are on the face, `round` for a disk or annulus, and a gap otherwise. |
| 3 | **An axis zone's frame origin is the middle of its length.** `AxisTube` and `AxisOrientation` assume the axis is centred on the frame origin over `L`. A bore whose fitted axis origin sits elsewhere must be re-originated along its axis before the zone is asked anything (a shift of the origin along the axis changes no freedom, only the lever arm). | The frames and fit rules. | The fit rule places the origin at the engagement's middle and says so on the row. |
