---
priority: high
depends_on: [the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore]
model: opus   # four closed-form solver rules, each pinned against brute force
hitl: false
---

# HANDOFF 2026-12-09 — four_rules_derive_the_rows_that_wait_on_no_one: six study rows have every input and no rule

Source: strategy session 2026-12-09, night 3 of the feature solver (scope of
record: `docs/SCOPE_end_stop_feature_solver.md`). Of the 16 rows the composed
study leaves open on trunk (study `vpa_end_stop_v2_blade_pitch_at_the_stops`,
`composed.stops[].rows`, built 2026-12-09T03:54Z), six wait on neither Jeff
nor a drawing. Each needs a rule. The four decisions below were taken by the
strategy session on the issues' own recommendations; each is reversible and
the walk prints them for Jeff to overrule.

| row | reason today | first cut, −7 / +72 |
|---|---|---|
| `tan_link_flanged_bushing_flange_thickness` | `faces_disagree` | none |
| `tan_link_mount_overall_height` | `no_footprint` | 0.1728 / 0.1249 |
| `pitch_arm_bolt_shank_link_bore_to_race` | `no_value` | none |
| `pitch_arm_clocking_bolt_shank_root_to_arm` | `no_value` | none |
| `tan_link_mount_screw_shank_sealed_to_race` | `no_value` | none |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | `class_mismatch` | none |

Baseline: `integration` with the handoff in `depends_on` merged. Scope:
`tolerance_stack/` (the zone rules, `feature_dof.py`, `body_propagation.py`,
`feature_geometry.plane_footprint`), their tests, the spec-library entries the
three straightness rows cite, `docs/DAG_TOPOLOGY.md` where a rule is stated.
Do NOT touch `apps/`, Jeff's binding log, or the topology's parts and joints
(owned by `the_piston_body_is_held_in_the_end_stop_model`).

## Deliverables

1. **A clamp with one floating face.** A race clamped between two faces is
   held by them (Jeff's rule). When a deviation moves one face and not the
   other, the face held along the bolt by something other than the race wins
   and the far face follows the race. Here the flange is a press fit in the
   plate, and the 214820-002 straight bushing is held only by its transition
   fit and the bolt, so it slides. One more held shape; it also says what the
   straight bushing then does. Detail and the measured stop:
   `ISSUE_20261202_a_clamped_race_whose_flange_moves_stops_because_its_far_face_floats.md`,
   option 1.
2. **A ring with cut-outs is round at its smallest reach.** A face whose hull
   lies on one circle with gaps takes the inscribed radius of the hull about
   the rim's centre as its footprint (R 117.4 on the gas-spring mount's base
   face, against R 128.0 outer; the tilt is overstated by at most 9%, always
   on the safe side, and equal to the outer radius on a true ring).
   `ISSUE_20261202_a_ring_seat_with_cut_outs_has_no_footprint_under_the_points_it_reaches_rule.md`,
   option 2. Re-measure every bound planar face: say which others change class.
3. **A straightness per inch is a band over the length it spans.** NAS6304
   (U10D), NAS8703 (DU8, note /6/, Z .0040) and NAS1153 (E14D) print shank
   straightness as a rate per inch of length. The row's band is the rate times
   the shank length between the two places the edge names, in the edge's own
   frame, read from the model's frames. Cite the sheet and the note for each
   rate (`C:\workspace\tolstack\data\inbox\specs\`: `NAS6303-NAS6320 Rev 4.pdf`,
   `NAS8702-8716.pdf`, `NAS1151- NAS1158.PDF`); a rate you cannot find quoted
   on its sheet stays a named gap, never a recalled number.
4. **An edge from a bore to a face square to it takes the squareness, as
   tilt.** 215735-A gives the flanged bushing's seat a squareness to the bore
   and no place along the bolt on this edge (the `3X 4.06 ±0.08` is the ear's
   width, another feature). The edge's zone is the squareness over the seat's
   footprint: two tilts, no shift. If the chain then has no edge that places
   the seat along the bolt, say which callout should carry it and leave that
   as one named gap; do not move the ±0.08 onto this edge.
5. **Each rule is pinned** against a brute-force sample of its zone, like the
   existing closed forms, and against the six rows' own numbers. Rebuild into
   a scratch data root (never 8000) and print the six rows before and after
   at both stops, with shift, tilt and total.

## Definition of done

- The six rows' before/after table. `tan_link_mount_overall_height` is
  compared with its first cut (0.1728 / 0.1249) and the 2026-12-01 figure
  (0.1189 / 0.0888 on the bounding rectangle), and the difference explained in
  one line.
- One row of the six redone by hand in the lesson, inputs printed.
- Default tier green; no existing composed row changes its total by more than
  rounding unless the lesson names it and says why.
- The two issues `resolved` with a `resolution:` line.
- Lesson (`docs/sessions/lessons/LESSONS_20261209_four_rules_derive_the_rows_that_wait_on_no_one.md`):
  the four rules in one line each as they were built, and any place the
  decision above did not fit the part.
