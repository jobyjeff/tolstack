---
type: bug
priority: med
status: resolved
area: feature-geometry
reporter: agent
found_by: docs/sessions/HANDOFF_20261201_a_bound_feature_has_a_frame_a_footprint_and_a_length.md
strategy: dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md
audience: strategy
handoff: docs/sessions/HANDOFF_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md
resolution: resolved 2026-12-02 (a_shaft_held_at_two_places_takes_its_axis_from_both): whole holes on one axis now fit as one cylinder in two pieces (feature_geometry.COAXIAL_TOLERANCES), so the arm's clocking holes have a frame and their position row turns the arm on the blade root, 0.0257 deg at both stops, one degree of pitch per degree of arm turn | triaged 2026-12-02 (triage): feature-layer design, an input to night 2 of docs/SCOPE_end_stop_feature_solver.md, which strategy stages from dispatch/docs/strategy/HANDOFF_20261201_2_strategy.md after Jeff's review; not staged by triage so it does not race that chain | burndown #7 2026-12-02 (strategy): Routed, first fix shape: whole holes on one axis read as one axis in two pieces with the span between them (item 6 of `a_shaft_held_at_two_places_takes_its_axis_from_both`). The binding is not split: the two holes are one of the two-support joints Jeff described on 2026-12-02.
---

# The pitch arm's clocking holes are two coaxial holes, and no fit reads them

> **Burndown #7, 2026-12-02 (strategy).** Routed, first fix shape: whole holes on one axis read as one axis in two pieces with the span between them (item 6 of `a_shaft_held_at_two_places_takes_its_axis_from_both`). The binding is not split: the two holes are one of the two-support joints Jeff described on 2026-12-02.

Jeff bound `vpa_end_stop_v2:pitch_arm@pitch_arm_clocking_holes` on 2026-12-01
(event 0117): faces 266, 267, 271, 272 of mesh `e1c41692…` (215071-001). Each
pair is a whole Ø6.35 hole (two 180 degree halves). `fits.json` refuses the
set as `unreadable` -- "the faces are not one cylindrical surface and not one
pattern of like holes" -- so the feature has no frame (`frames.json`,
`reason: unresolved`).

Measured: the two holes share one axis direction (0.0063 degrees apart) and
their axis points are 66.8 mm apart ALONG that axis, 0.0405 mm off it -- 1.28 %
of the radius. They are one cross-bore broken by the boss between them, not a
pattern (a pattern's holes sit side by side on one plane) and, at
`SAME_SURFACE_TOLERANCES.axis_distance_fraction` 0.2 %, not "one surface"
either.

Repro (main checkout):

    venv-win/Scripts/python.exe -c "from tolerance_stack import feature_geometry as fg; m=fg.read_mesh(r'data/meshes/e1c41692e17abe1256eac6bf2fdd5007aa788f8abab505422758b6bfb11c447b'); print(fg.fit_face_set(m,[266,267,271,272]).why)"

Fix shape: `fit_face_set` reads a set of whole holes on one axis as one
cylinder in two pieces (`feature_size` already reports the pieces and the gap
between them), with its own measured tolerance for "on one axis" -- or the
binding is split into one feature per hole if the drawing calls them out
separately. Which is right depends on the drawing's callout for 215071-001's
clocking holes.

## Resolved 2026-12-02 (`a_shaft_held_at_two_places_takes_its_axis_from_both`)

`fit_face_set` reads a set of whole holes on one axis, spaced along it, as one
cylinder in pieces (`feature_geometry.COAXIAL_TOLERANCES`, measured over every
mesh in `data/meshes/`: the clocking holes are the farthest-off coaxial pair
at 1.28 % of the radius; the nearest same-radius parallel hole off the line is
4.24 radii off). The binding is not split. On a scratch rebuild the feature
has a frame (two pieces of 3.09, middles 66.81 apart, the line through the
pitch axis), and `pitch_arm_bore_to_clocking_holes` (⌖ Ø0.03 Ⓛ A B) is derived:
the arm turns about the pitch axis by at most 0.03 / 66.81 rad, worth
0.02573 deg at both stops, re-solved by `linkage.resolve` within 0.02 %.
The fastener clearance row (`pitch_arm_clocking_fastener_clearance`) still
waits on the NAS6304U10D bolts (the rulings handoff authors them). See
`docs/sessions/lessons/LESSONS_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md`.
