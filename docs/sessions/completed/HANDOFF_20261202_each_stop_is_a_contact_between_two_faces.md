---
priority: high
depends_on: [a_shaft_held_at_two_places_takes_its_axis_from_both]
model: opus   # the stops carry most of the −7 band; the contact rule sets it
hitl: false
---

# HANDOFF 2026-12-02 — each_stop_is_a_contact_between_two_faces: a stop's position and tilt come from its two faces, not from a hand-attached axial chain

Source: scope row S9 of `docs/SCOPE_end_stop_feature_solver.md` ("Each stop is
a contact between two faces: axial position plus tilt over the contact's
radius"; status 2026-12-02: first cut, axial chain only). Baseline:
`integration` with `a_shaft_held_at_two_places_takes_its_axis_from_both`
merged. Scope: `tolerance_stack/body_propagation.py`, `zone_rules.py`,
`feature_dof.py`, `scripts/build_feature_sensitivities.py`, tests. Do NOT
touch the topology or study JSON, `apps/`, or the binding log.

What is true today (review `REVIEW_20261202_one_joint_by_hand.md`, table 5):
rows 5 to 7 (`gas_spring_mount_datum_a_to_end_stop`,
`gas_spring_mount_flange_to_end_stop`, `piston_cover_flange_to_end_stop`)
derive 0 because a stop face locates no joint, and rows 13 to 17 (the piston
body's and the heads' faces) now have frames from Jeff's accepts of
2026-12-02. The first cut carries all of them through two axial stacks, which
are ±2.065 of the −7 stop's ±2.434 worst case. The +72 stop is the travel
datum (Jeff, 2026-10-29): the plate's position there is where the feather
contact puts it, and the −7 stop is that contact moved by the travel between
the stops.

## Deliverables

1. **A stop is a joint.** Each stop of the v2 study
   (`docs/topologies/kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json`,
   `stops`) is a contact between two bound faces. A face's deviation in its
   three freedoms reaches the contact: the shift along the normal moves the
   plate along its slide; a tilt moves it by the tilt times the contact's
   radius on the side that closes first (state the rule you take for which
   point of the contact governs, and check it by brute force over the contact
   ring). What the sweep is sensitive to is `actuator.value` (and the slide's
   axis, if the tilt turns it): read the parameters from the sweep run
   `vpa-pitch-p2-20261105-204957`, never a number from this file.
2. **A deviated feature that holds its own part.**
   `ISSUE_20261202_a_deviated_feature_that_holds_its_own_part_is_a_gap_the_propagation_does_not_resolve.md`:
   `piston_body_flange_to_top` and `piston_body_shoulder_to_top` stop as
   `held_by_the_feature`. Build what the issue proposes.
3. **The chain between the faces is still dimensions.** A thickness between
   two parallel faces of one part is a shift of one face against the other
   plus their relative tilt over the footprint, by the rules that exist. The
   stop's row is composed from those; nothing is attached by hand.
4. **Side by side with the first cut**, per stop: every edge of its axial
   stack, the first cut's degrees, the feature layer's shift part and tilt
   part. Where they differ by more than the tilt term, find out why before
   writing the lesson.
5. **`ISSUE_20261201_the_lower_heads_flatness_edge_cites_datum_a_which_is_its_upper_face.md`**:
   read it; if the edge's ends are the wrong way round for the contact, file
   what the model must change (the rulings handoff is in the model tonight).

## Definition of done

- Rows 5 to 7 and 13 to 17 of the review's table 5 print a number or a named
  reason on a scratch rebuild; a table of them, before and after, in the
  lesson.
- One stop worked by hand in the lesson, with its inputs printed and a shot of
  the two faces lit, so a person with a calculator can follow it.
- One stop row re-solved through `python -m linkage.resolve`
  (`C:\workspace\linkage`, master): linear against re-solved.
- Default pytest green in the main checkout after
  `scripts/rebuild_projections.ps1`; mutation specs for new guards.
- Lesson: the rule for which point of a tilted contact governs and what it was
  checked against; what the hub's chain (authored tonight in the model by
  `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`) must supply
  for both stops to be anchored to the blade bores.
