---
priority: high
depends_on: []
model: opus   # closed forms and a rule per joint shape; a wrong one ships as a plausible number
hitl: false
---

# HANDOFF 2026-12-02 — a_part_held_by_several_resolves_and_two_zones_intersect: the propagation stops stopping on bolted stacks, and a feature with two zones gets their intersection

Source: `docs/sessions/lessons/REVIEW_20261202_one_joint_by_hand.md` (parts
3b, 6, 9) and Jeff's forge note `20261202T173820_lb9fv7`. Scope rows S5, S6,
S7 of `docs/SCOPE_end_stop_feature_solver.md`. Baseline: `integration` at or
after `151443f7`. Jeff accepted 27 of the 29 proposed surfaces on 2026-12-02
(binding log events 0145 to 0177 in
`C:\workspace\tolstack\data\inbox\feature-identity\`), so the 17 "surface not
bound" rows of the review's table 5 now have frames. Scope:
`tolerance_stack/body_propagation.py`, `tolerance_stack/zone_rules.py`,
`tolerance_stack/feature_dof.py`, `scripts/build_feature_sensitivities.py`,
their tests. Do NOT touch the topology or study JSON (the rulings handoff is
in them), `apps/`, or the binding log. The next handoff in this file set,
`a_shaft_held_at_two_places_takes_its_axis_from_both`, launches after you
merge; leave the two-support shape to it.

## Deliverables

1. **A part pressed into one part and clamped by another is held by the
   press.** `ISSUE_20261202_with_every_proposal_accepted_ten_of_the_seventeen_unframed_edges_still_stop_in_the_propagation.md`
   lists five `unresolved_loop` rows (`piston_head_lower_thickness`,
   `pitch_arm_bore_to_link_bore`, `pitch_link_bolt_in_flanged_bushing`,
   `pitch_link_upper_inner_race_on_bolt`,
   `tan_link_flanged_bushing_flange_thickness`). Jeff ruled 2026-12-02 that
   the plate's flanged bushings and the swaged races are press fits. Rule: a
   press fit holds its part in every freedom; a clamp or a seat on the same
   part adds none; a race clamped between two faces is held by them (its bolt
   is the pilot, a joint with another part). One rule per shape, beside
   `JOINT_SHAPES`, each with the model's joint that is that shape named in its
   test. Key the shapes on how many of each interface there are, not on the
   set (the addendum on
   `ISSUE_20261202_five_joints_of_the_end_stop_model_are_not_a_shape_the_compound_joint_reduction_knows.md`):
   a second pilot is flagged, never reduced as the first. A loop no rule
   covers still stops, and its row says which parts hold what.
2. **A pin framed from its mate takes its engaged length from the bore.** The
   three `no_length` rows (`pitch_arm_bore_to_clocking_holes`,
   `tan_link_bolt_in_flanged_bushing`, `tan_link_upper_inner_race_on_bolt`).
   The row says the length is the bore's.
3. **Two zones on one feature are intersected.** The plate's lug carries
   `⌖ Ø0.2 A B C` over `Ø0.1 A`. Tonight the code prints two rows and never
   forms what both allow at once. Reading to build (the strategy session's,
   printed as a decision for Jeff to overrule): the lower segment of a
   composite position holds no location to B and C, so on one bore it bounds
   the tilt alone, at 0.1 over the bore's length; the upper segment bounds
   both ends of the axis within Ø0.2. The worst case is the maximum of the
   linear form over the intersection. Hand value for the lug
   (`pitch_plate_link_flanged_bushing_height`, inputs in the review's part
   3b), recomputed independently by the strategy session on 2026-12-02:
   **0.425025 deg at −7, 0.416455 at +72** (tube alone 0.692681 / 0.678714,
   orientation alone 0.346341 / 0.339357). Closed form if there is one,
   otherwise a small exact search, pinned against a brute-force check in the
   test either way. Resolve the addendum on
   `ISSUE_20261201_feature_zones_leave_three_rules_to_the_next_link.md`.
4. **"Past first order" is flagged by how far the joint moves**, not by the
   feature's tilt (decision 11 of the review; the lug is 0.061 rad of tilt and
   re-solves within 0.74%, the mount bore moves the joint 4.8 mm and is 17%
   off). Pick the travel threshold from linkage's re-solve on these two rows
   and two more, state it and what it was measured on. The note prints the
   tilt's magnitude, not its largest component (the 0.579 against 0.666 of
   the review's correction).
5. **A derived row says what kind of answer it is, in a field.**
   `ISSUE_20261202_eight_of_the_eleven_derived_sensitivity_rows_are_zeros_or_past_first_order_and_the_status_does_not_say_so.md`,
   option (a): a qualifier on each derived row from one module-level
   vocabulary (held by a fit that allows nothing; locates no joint; past
   first order), counted in the projection's summary. The composed study
   reads it tonight, so a zero that means "this face locates no joint" is
   never folded as "this edge contributes nothing".
6. **A footprint is the points the face reaches.**
   `ISSUE_20261201_feature_zones_leave_three_rules_to_the_next_link.md`, rule
   2: a disk or a ring is `round` with its outer radius; a rectangle is
   emitted only for a face whose corners are on the face; anything else is a
   gap that says so. The gas-spring mount's base face is a ring and is framed
   today as a 256.2 × 246.2 rectangle (row 2 of the review's table 5). This
   one is in `scripts/build_feature_frames.py`, which is yours for this item.

**When you finish, set `status: resolved` with a one-line `resolution:`** on
the five-joints issue, the eight-of-eleven issue and the feature-zones issue
(rule 3 already landed: a frame's origin is its feature's middle), and add a
dated line to the with-every-proposal-accepted issue saying which of its ten
rows now derive.

## Definition of done

- On a scratch data root rebuilt from your branch with Jeff's log as it is
  now: the count of the study's 50 edges derived / gap, before and after, by
  reason, as one table in the lesson. Expected movement: the five loops and
  three `no_length` rows derive or stop for a named reason no rule covers.
- The lug's row prints one number for both zones and it is 0.4250 / 0.4165 to
  four places.
- One row of each new shape re-solved through
  `python -m linkage.resolve` (`C:\workspace\linkage`, on its master) with the
  linear answer beside it.
- Default pytest green in the main checkout after
  `scripts/rebuild_projections.ps1`; each new guard has its mutation spec;
  the witness runner once with `--only` for each.
- Lesson: each rule in one line with the joint it was tested on; every loop
  that still stops; any closed form that differs from what this file
  suggests.
