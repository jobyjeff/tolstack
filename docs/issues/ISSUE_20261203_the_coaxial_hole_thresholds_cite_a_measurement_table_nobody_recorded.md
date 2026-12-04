---
type: chore
priority: low
status: deferred
area: feature-geometry
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md
class: dangling_provenance_citation
defer_until: 2027-01-03
resolution: triage 2026-12-04: low deferred by default (30d); class has no program, so a date
---

# The coaxial-hole thresholds cite a measurement table nobody recorded

`tolerance_stack/feature_geometry.py`, `COAXIAL_TOLERANCES` (added 2026-12-02 by
`a_shaft_held_at_two_places_takes_its_axis_from_both`), justifies
`axis_distance_fraction: 0.1` and `axis_deg: 0.2` with a measurement "over every
pair of whole holes of equal radius ... in the 49 meshes of `data/meshes/`",
and says "the table is in
`docs/sessions/lessons/LESSONS_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md`".

It is not there. The lesson has no such table. The only other record is a
one-line summary in the resolved clocking-holes issue (1.28 % of a radius for
the farthest coaxial pair, 4.24 radii for the nearest parallel hole off the
line). Nothing says which six pairs were measured, or how to measure them again.

`tests/test_hole_pattern.py::test_the_coaxial_thresholds_sit_between_the_measured_populations`
restates the same four numbers (0.0128, 4.24, 0.0063) as literals and checks the
thresholds against them. That test is pinned to itself: if a new mesh brings a
coaxial pair 0.2 radii off, or a parallel hole 0.08 radii off, nothing goes red.

**Fix shape.** Write the measurement down as a debug script
(`tests/debug_coaxial_hole_population.py`, run by hand like the other `debug_*`
tools) that prints each pair: mesh, faces, offset as a fraction of the radius,
angle, and whether the spans overlap. Then point the constant's comment at that
script rather than at a lesson. Optionally add a `[real]` test that runs it over
the installed meshes and checks that the thresholds still separate the two
groups, so a new mesh that closes the gap goes red.

Found in review (`docs/sessions/reviews/REVIEW_20261203_a_shaft_held_at_two_places_takes_its_axis_from_both.md`).
Not a blocker: the clocking holes, the case the constant exists for, sit 7.8×
inside the threshold.
