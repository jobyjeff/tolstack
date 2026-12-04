---
type: feature
priority: med
status: resolved
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261201_a_features_deviation_reaches_every_joint_on_its_body.md
strategy: dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md
handoff: docs/sessions/HANDOFF_20261202_each_stop_is_a_contact_between_two_faces.md
resolution: triaged 2026-12-02 (triage): feature-layer design, an input to night 2 of docs/SCOPE_end_stop_feature_solver.md, which strategy stages from dispatch/docs/strategy/HANDOFF_20261201_2_strategy.md after Jeff's review; not staged by triage so it does not race that chain | burndown #7 2026-12-02 (strategy): Routed: option (a), item 2 of `each_stop_is_a_contact_between_two_faces`. Two study rows hit it now that Jeff has bound the piston body's faces (`piston_body_flange_to_top`, `piston_body_shoulder_to_top`). -- triage 2026-12-04: resolved by hand -- each_stop_is_a_contact_between_two_faces completed (merged 2026-12-04); its addendum records the two study rows now stop as unreached, the residual tracked in ISSUE_20261123_the_v2_blade_pitch_study_leaves_out_edges_that_need_a_ruling_before_they_carry_values item 5
---

# A deviated feature that is how its own part is held is a gap the propagation does not resolve

> **Burndown #7, 2026-12-02 (strategy).** Routed: option (a), item 2 of `each_stop_is_a_contact_between_two_faces`. Two study rows hit it now that Jeff has bound the piston body's faces (`piston_body_flange_to_top`, `piston_body_shoulder_to_top`).

`tolerance_stack/body_propagation.py` moves what the moving end of an edge
dominates, and a part reached from both the moved and the still side through a
recognised seat, pilot and pattern by the projection onto its moved members.
One shape it refuses, with the gap `held_by_the_feature`: the deviation reaches
the body's **root part** through a joint member. That happens when the bounded
feature is itself how its part is held toward the root -- a mount's pilot bore
positioned from its own face A, with the hub's boss in that bore. The physics is
the inverse: the part (all of it but that feature) moves relative to the root
through the member, projected onto that member's freedoms, and everything it
carries moves with it.

No edge of the end-stop study hits it on 2026-12-02 (`sensitivities.json`: zero
`held_by_the_feature` gaps), so it was left as a named gap, not built. The first
study edge that bounds an entry feature (a pilot bore's position, a seat face
read from another face of the same part) will need it.

**Options.** (a) Flip the moving end to the part's other features: every node of
the part not dominated by the feature, by the inverse twist projected onto the
member's freedoms at the joint's origin. (b) Re-root the body at the far side for
that edge and rely on the rigid-motion check, which holds for the pitch plate
but not for the base or the blade (the measure is referenced to both). **(a) is
the recommendation**: it keeps the roots fixed, and the synthetic lever in
`tests/test_body_propagation.py` extends to it by swapping which part holds the
pilot bore.

## Addendum 2026-12-03 (handoff each_stop_is_a_contact_between_two_faces)

- **Option (a) is built.** `_feature_holds_its_part` (added by
  `a_shaft_held_at_two_places_takes_its_axis_from_both` for the clocking holes)
  moves the part by the inverse in the member's freedoms. This handoff made it
  carry every part that part holds, wholly or through one member of several,
  through their own holdings. The case that needed it: the lower head's
  flatness row, where the upper head seats on the lower and is piloted on the
  body. Pinned by `test_a_head_held_by_the_bounded_face_carries_the_head_seated_on_it`.
- **The two study rows were not this case.** `piston_body_flange_to_top` and
  `piston_body_shoulder_to_top` are v1 edges that v2 does not carry, so they
  are propagated in v1's graph. In that graph the piston body has no interface
  with the plate at all: 28 of the plate body's 35 nodes are unreached from its
  root. The old reading moved everything unreached, and that reached the
  plate's own nodes. Both rows now stop as `unreached`, naming the nodes. They
  wait on v2 carrying its own feather-stop chain (item 5 of
  `ISSUE_20261123_the_v2_blade_pitch_study_leaves_out_edges_that_need_a_ruling_before_they_carry_values.md`).
