---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_a_features_deviation_reaches_every_joint_on_its_body.md
reviewer: agent
date: 2026-12-02
verdict: APPROVE
blockers: 0
---

# Review: a_features_deviation_reaches_every_joint_on_its_body

Branch `handoff/a_features_deviation_reaches_every_joint_on_its_body` (`2ae764d8`,
`faf1bbed`), reviewed on `review/a_features_deviation_reaches_every_joint_on_its_body`.
The branch was cut from the current `integration` tip (`6f6cabdf`), so the merge
was a **fast-forward** with no conflict. It was not already merged
(`merge-base --is-ancestor` false before the merge). First attempt: no prior
review commits on this branch.

## What was verified

**Scope fence.** `git diff --name-status integration...handoff/…` touches no
`tolerance_stack/kinematic.py`, no `kinematic_study_*.json`, no
`docs/topologies/topology_*.json` and nothing under `apps/`. Every lesson and
issue file is `A`. The two existing issues are `M`, by appended dated addenda only.

**The DoD, item by item.**

- *The projection builds; 50 edges, each derived or a gap with a reason; counts
  in the lesson.* Re-read off the main checkout's `sensitivities.json` (stamped
  `faf1bbed`, clean) and again off a scratch build from this tree: 50 edges,
  11 derived, 39 gap. Gap reasons are `no_frame` 17, `no_value` 10,
  `no_diameter` 4, `no_play` 4, `no_pin` 2, `no_length` 1, `class_mismatch` 1.
  That is exactly the lesson's table. Every gap is a zone's own word from the
  rule table, and the propagation refused none.
- *One joint by hand.* The lug (`pitch_plate_link_flanged_bushing_height`) has
  no frame: its bore is proposal event 0128, not accepted. The lesson does
  `tan_link_mount_height` instead, as the DoD allows, and says why. I
  re-derived these by hand:
  - the arm (−7.2311, −0.2020, 0.0269);
  - `g_shift_1` = s·first = 0.25842;
  - the worst cases 0.05 × (14.6478 + 15.2691) = 1.49584 and
    0.05 × (22.9523 + 23.9259) = 2.34391;
  - the shifts-alone 0.031066;
  - the first cut 0.017242, and the ratio of 1.8.

  The projection's `worst_deviation` gives the worst tilt as 0.579 rad, as the
  note says. The handoff's figure for the lug, 0.156 deg at −7, is the first
  cut's 1.5555 × 0.1 = 0.1555, reproduced by the walk.
- *Tests.* All four kinds are present:
  - the rigid-motion check per body at both stops;
  - a synthetic lever (seat alone, and seat + pilot + pattern);
  - a link's length from its two ends, plus a ball's play;
  - `[real]` value-by-value checks on the hand case.

  The link-length rows equal the first cut's coefficients to 1e-12, which is
  an independent cross-check of the sign and the stop indices.
- *Rigid-motion residuals.* Re-derived from the projection. Shifts are
  ≤ 9.8e-13 on every body. `turn_y` and `turn_z` are ≤ 1.5e-12. `turn_x` is
  +57.2958 on the base, −57.2958 on the blade and ≤ 7.0e-13 on the pitch
  plate. That matches the lesson's table. Body-map residuals are ≤ 7.6e-14.
  The explanation (the measure is `rotation_about_axis` of the blade against
  `ref_world` in the base) is the right one, and it is what makes the root a
  real decision on exactly those two bodies.
- *The fence moves, in writing.* `docs/DAG_TOPOLOGY.md` gains "The fence moved".
  It keeps "never solves or differentiates a mechanism" and the one-fold rule.
  The new section's gap vocabulary is paired against
  `PROPAGATION_GAP_REASONS` by `test_the_doc_spells_the_propagation_gap_reasons`.
- *The walk prints the side-by-side table.* `tests/debug_body_propagation.py`
  ran and printed it.

**Guards observed failing** (scratch mutations, restored; `git status` clean
after each):

- Reversing the lever arm in `Twist.at` turns 4 tests red: both lever variants,
  the pilot test and the `[real]` hand case.
- Dropping the inverse's sign in `moving_end` turns 2 red: the synthetic
  inverse test and `[real]` `pitch_link_length`, whose root is on the feature's
  side.

**One-fold rule.** `test_body_propagation_combines_no_element_values_outside_fold`
runs the `thermal.py` walker over the module, with a planted site that it finds.
The module docstring declares `one_fold_rule` / `workbook_corner`. The sums in
`gradient()` are the chain rule for **one** zone across the joints it moves, not
a fold of two contributors.

## The seven mandatory checks

This is not a stack, so most of the checks have nothing new to bite on. Each one
was still applied:

1. **Every tolerance traces.** No element value, band or `source_ref` was added
   or changed: no file under `docs/tolerance_stacks/` or `docs/topologies/` is
   in the diff. Every number the module consumes comes from one of four places:
   - a zone the rule table already cites (`citation`/`confidence` are carried
     onto each row);
   - a frame from `frames.json`;
   - the cited linkage sweep;
   - the first-cut projection.

   Nothing is typed in apart from `BODY_ROOTS`. Those are decisions, printed on
   the projection and tested to be nodes of their bodies. **Pass.**
2. **Signs.** The new sign sites are `moving_end`'s inverse (−1 when the root
   is on the feature's side), `ball_gradient`'s ±u per end, and the lever
   cross product. The mutations above show each one is pinned. The two rows
   with sign −1 were checked against the physics: `pitch_link_length`, rooted
   at A, matches the first cut to 1e-12. On `tan_link_mount_overall_height` the
   hub side is the root, so the gas-spring mount moves by the inverse. **Pass.**
3. **LMC/MMC.** Nothing reads `lmc`/`mmc`. **Pass (n/a).**
4. **RSS computed.** Every derived row carries `worst_case` and
   `rss_half_range`, computed from `feature_dof`'s closed forms. There is no
   verdict here. **Pass.**
5. **Nominal inside min/max.** No element was added. **N/a.**
6. **Quantised constraints.** No hardware entry was touched. The archetype's
   own caveat sits next to the numbers: first order only, flagged on the row at
   0.01 rad. **Pass.**
7. **Traced ratio.** `tests/debug_report_tolerance_stacks.py --ratio` gives
   *5 traced / 12 inferred / 9 untraced, out of 26 element instances*. That is
   unchanged, as it must be for a diff with no element in it.

## Tests run

- **Pre-merge risky subset** (the rows for Python under `tolerance_stack/`, a
  projection builder plus `rebuild_projections.ps1`, prose, and
  `ARCHITECTURE.md`): `tests/test_body_propagation.py`,
  `test_architecture_inventory`, `test_projection_provenance`,
  `test_rebuild_projections_script`, `test_rebuild_terminal_state_pairing`,
  `test_tolerance_stack`, `test_provenance`, `test_thermal_exception_list`,
  `test_claims_registry`, `test_ops_toml_serve_verb`, `test_zone_rules`,
  `test_feature_dof`. Result: **384 passed in 51.9 s**.

POST_MERGE_PLACEHOLDER

## Findings

### Should-fix (left unfixed; filed)

1. **Eight of the 11 `derived` edges are rows the next reader must not fold as
   they stand.** Location: `tolerance_stack/body_propagation.py`
   (`_held_result`, the "locates no joint" note in `_propagate_zone`) and
   `scripts/build_feature_sensitivities.py` (`summary.by_status`).
   - **Seven are zeros by construction.** Four are `none`-zone press fits.
     Three are stop faces that locate no joint, where the first cut gives
     0.173 / 0.125 deg through the stop position.
   - **One is past first order on a known-wrong frame**:
     `tan_link_mount_height`, 1.496 deg.

   Only the prose `notes` say so. Nothing reads the file yet, so this is S8's
   hazard rather than a defect today. Filed as
   `docs/issues/ISSUE_20261202_eight_of_the_eleven_derived_sensitivity_rows_are_zeros_or_past_first_order_and_the_status_does_not_say_so.md`
   (`audience: strategy`, a recommendation inside).

2. **`test_real_the_lug_waits_on_its_binding` is a tripwire on Jeff's
   annotator click.** Location: `tests/test_body_propagation.py:432`. It
   asserts `no_frame` on live data, and its documented purpose is to go red
   when binding event 0128 is accepted. The red lands on whichever unrelated
   branch runs the suite next. That is the canonical "test bound to a count
   live data can change" class. Changing it changes test behaviour, so it was
   not fixed inline. Filed as
   `docs/issues/ISSUE_20261202_a_real_test_turns_the_suite_red_when_jeff_accepts_the_lug_binding.md`.

### Nits (not filed)

- `stop_points` re-implements `kinematic.stop_index`'s nearest-by-value rule
  rather than calling it, because that function takes a `KinematicStudy`. The
  two are identical today, and no test pairs them.
- `no_body` is also the reason for "the body has no root" and "no freedoms for
  a `<class>`". The `detail` differs, but the word is wrong for both. No study
  row hits either tonight.
- `gradient()` takes `next(iter(twists.values()))`, which raises
  `StopIteration` on a zone with no freedoms. No such zone exists.

### Fixed inline

- The lesson: a dated correction blockquote under the derived table. It says
  that 128.1 × 123.1 are half-extents, and that 7 of the 11 derived rows are
  zeros, with a pointer to the issue. This is a review artifact edit, inside
  the boundary.

## Overlay

`docs/prompts/REVIEW_AGENT.md` has two additions:

- a risky-subset row for body propagation;
- a **Recurring bugs** entry: "A `derived` status whose number the next reader
  must not fold".

## Note for the next reviewer

Until should-fix 2 is taken: when Jeff accepts binding event 0128,
`test_real_the_lug_waits_on_its_binding` goes red by design. Expect that red in
whichever branch first runs after the acceptance. It is not that branch's
defect.
