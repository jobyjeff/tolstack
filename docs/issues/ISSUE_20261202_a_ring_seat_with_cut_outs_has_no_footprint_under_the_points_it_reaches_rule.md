---
type: feature
priority: med
status: deferred
area: tolerance_stack/feature_geometry
reporter: agent
audience: strategy
class: footprint
found_by: docs/sessions/HANDOFF_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md
defer_until: 2026-12-18
resolution: triage 2026-12-04: end-stop design call for the night-3 strategy chain (docs/SCOPE_end_stop_feature_solver.md), not staged by triage so it does not race that chain; med beyond budget of 3, deferred 14d; class has no program, so a date
---

# A ring seat with cut-outs has no footprint under the "points it reaches" rule

Item 6 of `a_part_held_by_several_resolves_and_two_zones_intersect` made a
plane's footprint the points the face reaches. A disc or a ring is round, with
its outer radius. A rectangle counts only where the face reaches its four
corners. Any other face has no footprint, and its zone is a `no_footprint` gap.

Measured 2026-12-02 over every bound planar face in `fits.json`: **no face that
is not round reaches its rectangle's corners.** The nearest miss is 2.06% of the
half-diagonal, against 2% allowed (the tangential flanged bushing's plate seat).
The rest miss by 40% or more. So the rule turned one derived study row into a
gap:

- `tan_link_mount_overall_height` (0.1189 / 0.0888 deg on 2026-12-01, framed on
  a 256.2 × 246.2 bounding rectangle) is now `no_footprint`. The gas-spring
  mount's base face is a circle of R 128.0, every hull node on it to 4e-6, with
  four cut-outs of about 47° each. The round test allows a 20° gap
  (`feature_geometry.FOOTPRINT_TOLERANCES`), so it is not round, and a corner of
  its rectangle is 65 mm off the face.

## Options for the session that decides

| # | Rule | What row 2 becomes | Cost |
|---|---|---|---|
| 1 | Keep the gap (tonight's) | gap | none; honest, but the composed study loses a row |
| 2 | A face whose hull lies on one circle with gaps is `round` at its **smallest reach**: the inscribed radius of the hull about the rim's centre (R 117.4 here, the chord across a 47° gap) | a number, conservative: a smaller radius bounds the tilt looser | a few lines in `plane_footprint` plus a test. The tilt is overstated by at most R_outer/R_min (9% here) |
| 3 | A **polygon** footprint: the hull itself, with an exact support function (the slab's gauge over the hull's vertices, a small L1 problem) | the exact number | a new closed form in `feature_dof`, pinned against brute force like the others |

Recommendation: 2 now and 3 when a second face needs it. Option 2 is always on
the safe side, and it equals the outer radius on a true ring. The handoff's
literal rule is option 1, which is why it shipped that way.
