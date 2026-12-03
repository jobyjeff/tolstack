---
type: bug
priority: med
status: resolved
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261201_a_features_deviation_reaches_every_joint_on_its_body.md
strategy: dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md
handoff: docs/sessions/HANDOFF_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md
resolution: triaged 2026-12-02 (triage): feature-layer design, an input to night 2 of docs/SCOPE_end_stop_feature_solver.md, which strategy stages from dispatch/docs/strategy/HANDOFF_20261201_2_strategy.md after Jeff's review; not staged by triage so it does not race that chain | burndown #7 2026-12-02 (strategy): Routed: option (a), a qualifier field on each derived row (item 5 of `a_part_held_by_several_resolves_and_two_zones_intersect`), and past first order flagged by how far the joint moves (item 4). The composed study reads the field the same night. | resolved 2026-12-02 (a_part_held_by_several_resolves_and_two_zones_intersect): every derived row carries a qualifier from body_propagation.DERIVED_QUALIFIERS (held, locates_no_joint, past_first_order, first_order), counted in the summary; past first order is the joint travel over FIRST_ORDER_TRAVEL 0.3 mm, read off linkage.resolve, and the note prints the tilt magnitude
---

# Seven of the eleven `derived` sensitivity rows are zeros, and one more is past first order; the status does not say so

> **Burndown #7, 2026-12-02 (strategy).** Routed: option (a), a qualifier field on each derived row (item 5 of `a_part_held_by_several_resolves_and_two_zones_intersect`), and past first order flagged by how far the joint moves (item 4). The composed study reads the field the same night.

Found in the review of `a_features_deviation_reaches_every_joint_on_its_body`
(`docs/sessions/reviews/REVIEW_20261202_a_features_deviation_reaches_every_joint_on_its_body.md`).

`data/projections/feature-geometry/sensitivities.json` reports
`summary.by_status = {derived: 11, gap: 39}`. Of the 11 `derived` edges:

- **4 are press fits** whose zone is `none` (`_held_result`): worst case 0 by
  construction, never propagated.
- **3 are stop faces** (`gas_spring_mount_datum_a_to_end_stop`,
  `gas_spring_mount_flange_to_end_stop`, `piston_cover_flange_to_end_stop`)
  whose feature "locates no joint on its body", so the gradient is 0. The first
  cut gives them **0.173 / 0.125 deg** each, through `actuator.value` (the
  stop's position, S9). The derived 0 is the right answer to "what does this
  do to the joints", and the wrong answer to "what does this edge contribute".
- **1 is past first order**: `tan_link_mount_height`, worst 1.496 / 2.344 deg
  against the first cut's 0.017 / 0.024. Its worst tilt is 0.579 rad on a
  0.30 mm frame that is the wrong bore
  (`ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`).

All of this is in each row's `notes`, in prose. Nothing a machine reads tells a
consumer which `derived` rows are usable as a contribution. The next link (S8,
composing the study from S1–S7) reads this projection. If it takes `derived` +
`worst_case` at face value, it folds three zeros where the first cut has
0.17 deg, and 1.5 deg from a frame nobody believes.

**The risk is at the reader.** Nothing reads the file yet ("No page reads it
yet", `scripts/rebuild_projections.ps1`, step 10).

**Options.** (a) A machine-readable qualifier on a derived row, from a
module-level vocabulary: `held` (a `none` zone), `locates_no_joint`,
`past_first_order`. `summary.by_status` would then count by it. (b) Make
`locates_no_joint` and `past_first_order` gaps. That is simpler, but a
derived zero is a true statement about the joints, and S9 will want it beside
the stop's contact row. **(a) is the recommendation.** S8 should take it before
it reads the rows.

## Addendum 2026-12-02 (walk `the_walk_works_one_joint_by_hand_and_prints_the_scope`): what linkage's re-solve says about "past first order"

I re-solved each zone's worst deviation through `linkage.resolve` (linkage
`integration` `64aa201`, run `vpa-pitch-p2-20261105-204957`), with the joint
moved by the deviation's shift plus `tilt × arm`.

| row | worst tilt | joint moves | linear | re-solved | gap |
|---|---:|---:|---:|---:|---:|
| `tan_link_mount_height`, −7 | 0.666 rad | 4.80 mm | 1.4958 | 1.2431 | 16.9% |
| `tan_link_mount_height`, +72 | 0.666 rad | 4.80 mm | 2.3439 | 1.9940 | 14.9% |
| the lug's tube (proposal accepted, scratch only), −7 | 0.0613 rad | 0.440 mm | 0.6927 | 0.6876 | 0.74% |
| the lug's tube, +72 | 0.0613 rad | 0.440 mm | 0.6787 | 0.6812 | 0.37% |

The 0.01 rad flag (`FIRST_ORDER_TILT`) says "past first order" on both, and
it is right only on the first. What breaks the linear answer is how far the
joint moves, not how far the feature tilts. linkage's own lesson puts the 1%
line at about 0.25 to 0.47 mm of joint travel for these joints. A flag on
the joint's displacement (|tilt × arm| plus the shift), against linkage's
measured threshold, would say "past first order" where it is true. The
mount bore's row is wrong for another reason anyway (its 0.30 mm frame,
`ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`).

## Addendum 2026-12-02 (review of `the_walk_works_one_joint_by_hand_and_prints_the_scope`): the flag reads one tilt component, not the tilt

`_first_order_notes` (`tolerance_stack/body_propagation.py`) takes the
largest `abs(v)` over the worst deviation's *rotation freedoms one at a
time*. For a round zone that understates the tilt by up to √2. On
`tan_link_mount_height` (merged tree, scratch rebuild `walk1202`) the worst
deviation is (tilt₁, tilt₂) = (−0.3694, −0.5537) at −7 and (0.3289, −0.5787)
at +72; the note prints 0.579 rad, while the tilt's magnitude is 0.6656 at
both stops (= t/L, 0.2 / 0.30047). A zone whose components each sit under
`FIRST_ORDER_TILT` but whose magnitude is over it would get no note. If the
flag is kept (the walk's addendum above argues for joint travel instead),
measure the magnitude, `hypot` over the rotation freedoms.

## Resolved 2026-12-02 (`a_part_held_by_several_resolves_and_two_zones_intersect`)

Every derived row carries a qualifier from body_propagation.DERIVED_QUALIFIERS (held, locates_no_joint, past_first_order, first_order), counted in the summary; past first order is the joint travel over FIRST_ORDER_TRAVEL 0.3 mm, read off linkage.resolve, and the note prints the tilt magnitude. The measurement is in
`docs/sessions/lessons/LESSONS_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md`.
