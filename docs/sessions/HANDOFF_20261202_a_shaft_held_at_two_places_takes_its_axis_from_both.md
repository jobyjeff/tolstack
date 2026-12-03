---
priority: high
depends_on: [a_part_held_by_several_resolves_and_two_zones_intersect]
model: opus   # a new joint shape with its own closed form, read off the meshes
hitl: false
---

# HANDOFF 2026-12-02 — a_shaft_held_at_two_places_takes_its_axis_from_both: a pin, shaft or blade root carried by two supports is a line through two points

Source: Jeff's forge note `20261202T173820_lb9fv7` (2026-12-02), on the
review's part 3b: "only one side of a double shear joint was modeled, which is
likely why the sensitivity to tilt was so high. In reality the other side/tab
would keep the fastener aligned and stabilize the spherical joint center. This
similar design archetype is used in several places throughout the propeller,
most notably the gas spring bushings ... as well as the blade root bores (two
separate bearings that ride on separate seats on different metallic inserts on
the blade). It seems like for that type of joint, we should ignore the tipping
of each individual bearing axis, and instead model the pin/shaft/blade root
axis as a line passing through two points, centered, or possibly at the axial
extents of each of the two bearings."

Today nothing does this: each bore is framed alone and tilts over its own
length. Scope rows S5, S6, S7. Baseline: `integration` with
`a_part_held_by_several_resolves_and_two_zones_intersect` merged. Scope:
`tolerance_stack/zone_rules.py`, `body_propagation.py`, `feature_dof.py`,
`scripts/build_feature_frames.py` only if a span has to be measured there,
their tests. Do NOT touch the topology or study JSON, `apps/`, or the binding
log; if the model lacks a node the rule needs, file it and name the node.

## Deliverables

1. **Find them, from the model and the meshes, and print the list.** For every
   pin, bolt, shaft or body of `topology_vpa_end_stop_v2.json` that sits in
   two coaxial supports spaced along its axis: the two support features, the
   distance between their middles, and where each joint it locates sits along
   that line (0 at the first support, 1 at the second; outside 0 to 1 is
   overhung). Candidates to check, not a closed list: the pitch arm's link
   bore through both tabs (faces 78, 79 and 275, 276 of 215071-001), the
   blade root on its two bearings, the piston body in the gas-spring mount's
   two guide rings, each lug bolt on the plate.
   **Measure the plate's two lugs explicitly.** 215735-A calls the pitch-link
   bores `5X Ø 7.950`, and the proposal found one bore 3.26 long per lug with
   the ball's centre 7.17 mm off its middle. Jeff read the picture as one side
   of a double-shear joint. If the mesh shows one wall, say so with a section
   shot of the lug, bushing, bolt and race, and that row keeps its tilt. The
   list goes in the lesson as a table and is what the walk shows Jeff.
2. **The rule.** The shaft's axis is the line through two points, one at the
   middle of each support's engaged length. Each point moves across the axis
   within a disk whose radius is half the support bore's position zone (its
   shift only) plus half the fit's diametral clearance at that support (zero
   for a press fit, a swaged race or a ball joint ruled to zero play). A
   support's own tilt is not used, and the row says so. A joint on the shaft
   moves by the two points' movements weighted by where it sits; an axis the
   sweep is sensitive to turns by their difference over the span. Worst case
   is the sum over the two points of radius × the norm of that point's
   gradient; RSS by the repo's convention for a disk. Pin it against a
   brute-force check, and add two hand cases to `tests/test_feature_dof.py`: a
   ball midway between two tabs each Ø0.2 (answer: 0.1 × the shift gradient,
   no tilt term), and a joint overhung half a span past the second support.
3. **Centred against the extents.** Jeff named both. Build centred. In the
   lesson, for the three largest rows the rule touches, print what the
   supports' near and far edges would give instead, so he can choose.
4. **The plate's slide is this shape.** `pitch_plate_slide_bushings_to_piston_body`:
   the tilt is the rings' clearance over their spacing. The rulings handoff
   authors the inputs tonight; if they have landed, form the zone and compare
   with `ISSUE_20261201_the_bushing_tipping_band_needs_a_ruling_on_the_rings_spacing_and_the_reference_only_wall.md`'s
   scratch figures (±0.00635 rad; ±0.919 deg at −7, ±0.679 at +72). If they
   have not, form it on a fixture with those inputs and say the row waits.
5. **Re-solve one two-support row** through `python -m linkage.resolve`
   (`C:\workspace\linkage`, master) and print linear against re-solved.
6. **The pitch arm's clocking holes are this shape, and they are how the
   arm's turn on the blade root reaches blade pitch.**
   `ISSUE_20261201_the_pitch_arms_clocking_holes_are_two_coaxial_holes_no_fit_reads.md`:
   Jeff bound faces 266, 267, 271, 272 of 215071-001 (event 0117), two whole
   Ø6.35 holes on one line through the pitch axis, 66.8 mm apart, and
   `fit_face_set` refuses the set as neither one cylinder nor a pattern. Read
   a set of whole holes on one axis as one axis in two pieces, with the span
   between them and its own measured tolerance for "on one axis"
   (`tolerance_stack/feature_geometry.py` and `scripts/fit_bound_features.py`
   are yours for this item). Then the arm's turn about the pitch axis is the
   two holes' sideways movements, opposite in sign, over that span; each
   hole's movement is its position zone (215071-C: ⌖ Ø0.03 Ⓛ A B) plus half
   the clearance on its NAS6304U10D bolt, if the rulings handoff has authored
   the bolts. The turn reaches blade pitch through the sweep's
   `pitch_link.point_b` (the arm's link point, a blade-body point). This
   answers question 5 of
   `ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`
   without a new linkage column; say in the lesson whether the number agrees
   with one degree of pitch per degree of arm turn, which is what a rigid arm
   on the blade must give.

**When you finish, set `status: resolved` with a one-line `resolution:`** on
the clocking-holes issue.

## Definition of done

- The table of deliverable 1, with one shot per joint found (the two supports
  lit, the joint marked), in `docs/sessions/lessons/shots/<slug>/`.
- Edges derived / gap before and after on a scratch rebuild, by reason.
- For each row the rule changed: the single-bore number, the two-support
  number, the first cut's number, side by side.
- Default pytest green in the main checkout after
  `scripts/rebuild_projections.ps1`; mutation specs for new guards.
- Lesson: which joints are two-support and which are not, with the evidence;
  what the model would need for the blade root's two bearings if their nodes
  are not there yet (the hub-chain handoff authors them tonight).
