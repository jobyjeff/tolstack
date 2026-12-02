# LESSONS 2026-12-01: a_features_deviation_reaches_every_joint_on_its_body

Row S7 and the first half of S13 of `docs/SCOPE_end_stop_feature_solver.md`.
Delivered `tolerance_stack/body_propagation.py`,
`scripts/build_feature_sensitivities.py` (rail step 10, through the provenance
gate) writing `data/projections/feature-geometry/sensitivities.json`,
`tests/test_body_propagation.py`, the walk's printer
`tests/debug_body_propagation.py`, the `ARCHITECTURE.md` rows and
`docs/DAG_TOPOLOGY.md` (the fence, "The fence moved", and the section "A
deviation reaches every joint on its body"). `kinematic.py`, both kinematic
studies, the topologies and `apps/` are untouched.

## The 50 edges, counted

Built from the main checkout's data (frames.json built 2026-12-02 10:22 UTC,
sweep `vpa-pitch-p2-20261105-204957`, first cut from `kinematic_studies.json`)
into a scratch directory, and by the rail's step from this branch for the
handback (see "Projection" below).

| | edges |
|---|---:|
| derived | 11 |
| gap | 39 |

Gaps by reason (an edge's first gap; every one is a zone's own gap from the rule
table -- the propagation itself refused none tonight):

| reason | edges |
|---|---:|
| `no_frame` | 17 |
| `no_value` | 10 |
| `no_diameter` | 4 |
| `no_play` | 4 |
| `no_pin` | 2 |
| `no_length` | 1 |
| `class_mismatch` | 1 |

The 11 derived, at −7 / +72 (worst case, deg):

| edge | zone | derived | first cut (coefficient on, contribution) |
|---|---|---|---|
| `pitch_link_length` | band ±0.03 along the line | 0.04722 / 0.04626 | 1.574 on `pitch_link.length`, 0.04722 / 0.04626 |
| `tan_link_length` | band ±0.05 along the line | 0.01553 / 0.02434 | 0.3107 on `tan_link.length`, 0.01553 / 0.02434 |
| `tan_link_mount_height` | tube Ø0.2 over **0.30** | 1.496 / 2.344, **past first order** | 0.1724 on `tan_link.point_a[2]`, 0.01724 / 0.02405 |
| `tan_link_mount_overall_height` | slab ±0.1, rectangle 128.1 × 123.1 | 0.1189 / 0.0888, all tilt | 1.728 on `actuator.value` (the stop's position), 0.1728 / 0.1249 |
| the four press fits | none | 0 / 0 | gap rows |
| `gas_spring_mount_datum_a_to_end_stop`, `gas_spring_mount_flange_to_end_stop`, `piston_cover_flange_to_end_stop` | slabs on the stop faces | 0 / 0: they locate no joint | `actuator.value` (stop position) |

> **Review correction, 2026-12-02.** `128.1 × 123.1` are the footprint's
> **half**-extents (`zone.footprint.half_1/half_2`; the projection's `needed`
> says "(half-extents)"). The rectangle is 256.2 × 246.2. Also: 7 of the 11
> derived rows are 0 by construction (four `none` press fits, three that locate
> no joint). Only their `notes` say so, and `ISSUE_20261202_eight_of_the_eleven_derived_sensitivity_rows_are_zeros_or_past_first_order_and_the_status_does_not_say_so.md`
> carries that to S8.

(That is four press fits: the two outer races of the tangential link, the pitch
link's lower outer race, and the sealed bushing in the mount -- 2 + 1 + 4 + 1 + 3
= 11 rows.) The three stop faces and `tan_link_mount_overall_height` reach the
study through the stops' axial stacks in the first cut -- where the plate
stops -- which is S9, tomorrow's. Their derived rows here are the other effect
of the same deviation: what it does to the joints. The two are not the same
number and are not meant to be.

## One joint by hand

**The plate's link lug has no frame.** `pitch_plate_link_flanged_bushing_bore`
is proposed (binding log event 0128) and not accepted, so
`pitch_plate_link_flanged_bushing_height` is a `no_frame` gap; the first cut
prints ±0.1 on `pitch_link.point_a[2]` alone, 1.5555 × 0.1 = **0.1555 deg at
−7** (0.1489 at +72). Per the DoD, the hand case is the nearest edge that has a
frame and the same shape: **`tan_link_mount_height`**, 215198-A sheet 2,
`Ø 12.290 ±0.010 with ⌖ Ø0.2 A B, datum C, INDIVIDUALLY`, a position zone on
the bore that carries the tangential link's mount-end ball, whose axis is not
square to the base frame (1.93 deg off X). Accepting event 0128 reddens
`test_real_the_lug_waits_on_its_binding`; that is the cue to redo this section on
the lug.

**The bore's frame** (frames.json, `bound`, occurrence `only`):

- origin (86.6592, 62.6319, 110.0000), direction (0.99943, 0.033757, −0.000002)
- first (0.033757, −0.99943, 0), second = direction × first = (−0.000002, 0, −1)
- length **0.3005**, radius 2.415. Wrong, and already filed: the fit is the
  sealed bushing's Ø4.83 bore, not the mount's Ø12.290
  (`ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`).

**The zone**: `axis_tube`, t = 0.2, L = 0.3005 (rule `position`), freedoms
shift_1, shift_2, tilt_1, tilt_2 about the frame's origin.

**The lever arm**: the joint is `tan_link.point_a`, the sweep's value
(79.4281, 62.4299, 110.0269), on `base` (the map is the identity there).
Arm = joint − origin = **(−7.2311, −0.2020, 0.0269)**. The bore dominates the
sealed bushing, the inner race and the ball centre (`tan_link_lower_ball_centre`,
the `spherical` fit's far end from the sphere centre linkage names), so the
ball takes the bore's whole twist; the two press-plus-seat loops on the way lie
entirely beyond the bore and need no resolving.

**The sweep's sensitivities** to `tan_link.point_a[0..2]`, deg/mm:

- −7 (point 0, −6.9917): s = (0.006473, −0.258349, 0.172423)
- +72 (point 79, 72.0006): s = (0.012438, −0.423045, −0.240509)

**The arithmetic** (g in deg per mm or per rad):

| | −7 | +72 |
|---|---:|---:|
| g_shift_1 = s · first | 0.25842 | 0.423224 |
| g_shift_2 = s · second | −0.172423 | 0.240509 |
| g_tilt_1 = s · (first × arm) | −1.247215 | 1.739842 |
| g_tilt_2 = s · (second × arm) | −1.869453 | −3.061594 |
| g_phi = (2/L)(g_tilt_2, −g_tilt_1) | (−12.4434, 8.3017) | (−20.3784, −11.5806) |
| ‖g_d + g_phi‖, ‖g_d − g_phi‖ | 14.6478, 15.2691 | 22.9523, 23.9259 |
| worst = (t/4)(sum) | **1.495842** | **2.34391** |
| the shifts alone, (t/2)‖g_d‖ | 0.031066 | 0.048679 |

**The code printed** the same four gradients and both worst cases to every
digit above (pinned to 1e-6 in `test_real_the_mount_bore_reaches_the_tangential_links_ball_value_by_value`),
with the note that the zone's worst tilt (0.579 rad) is past first order.

**The first cut printed** 0.17242 × 0.1 = **0.01724 deg at −7** (0.02405 at +72),
on `tan_link.point_a[2]` alone. Its coefficient is exactly −g_shift_2: the
frame's second direction is −Z within 2e-6, so the first cut is this zone's
shift along one of its two across-axis directions. Read as a disk on both shifts
it is 0.0311 / 0.0487, 1.8 times the first cut, because the bore's shift along
first (≈ −Y) moves the ball along the link's line. The tube's tilt is what
blows it up: a 0.30 mm bore lets Ø0.2 tilt it 0.67 rad. On the real Ø12.290
bore, length unknown, the tilt term would be small; that is the filed issue's
to settle, and the row says "past first order" until it is.

## The rigid-motion check, per body

Moving every joint of one body by one rigid motion (unit shift along, or unit
turn about, each axis of the body's own frame), residual in deg per mm / per
rad, at −7 and at +72:

| body | shifts | turn_x | turn_y, turn_z |
|---|---|---:|---|
| pitch_plate | ≤ 9.8e-13 | ≤ 7.0e-13 | ≤ 1.5e-12 |
| base | ≤ 9.7e-13 | **+57.2958** | ≤ 1.5e-12 |
| blade | ≤ 4.0e-15 | **−57.2958** | ≤ 1.2e-12 |

It fails for the base and the blade in one motion each, and that is the measure,
not a bug: blade pitch is `rotation_about_axis` of the blade about world X,
read against `ref_local` (0, 1, 0) fixed in the blade and `ref_world` fixed in
the base (`C:\workspace\linkage\data\runs\vpa-pitch-p2-20261105-204957\mechanism.json`,
`measures`). Turning every base joint about X turns the whole mechanism with it
(+1 deg per deg); turning every blade joint turns the blade back (−1). 180/π
exactly. So the root matters for those two bodies, and only in that turn.

## Decisions that change a number (each reversible, each printed on the projection)

1. **The roots** (`build_feature_sensitivities.BODY_ROOTS`): base =
   `hub_spindle_bore_axis` (the assembly frame, which the measure's `ref_world`
   is fixed in), blade = `hub_blade1_root_bearing_bore` (the blade's own frame,
   `ref_local`), pitch plate = `pitch_plate_spindle_bore_axis` (immaterial: the
   check says so). A link's root is its sweep joint's `point_a` centre. No
   derived row tonight depends on the blade's root; the base's root decides
   that `tan_link_mount_overall_height` moves the gas-spring mount and not the
   hub side (sign −1, printed).
2. **The moving end** is the end farther from the root, counted with the edge
   removed; a tie moves the zone's feature. Where the root is on the bounded
   feature's side, the other end moves by the inverse (printed as `sign`).
3. **What moves is what the moving end dominates.** A part reached from both
   the moved and the still side moves by its attachment to the still side: a
   recognised seat + pilot + pattern projects the twist onto the moved members'
   freedoms at the point where the pilot's axis crosses the seat's plane
   (`tan_link_mount_overall_height`: the gas-spring mount is held by a moved
   seat and a still pilot and pattern, so it keeps shift_n and the two tilts at
   (0, 0, 134)). Anything else is `unresolved_loop`.
4. **A held fit is zero without propagating** (`none` zones: the press fits).
   Propagating them first put the link press fits into `unresolved_loop`, an
   artefact of the link's length edge running parallel to its race chain;
   the worst case is zero whatever they reach, so the row says so.
5. **An axial stack's v1 edge is propagated in v2's graph** where v2 carries the
   same edge between the same nodes (`tan_link_mount_overall_height`,
   `gas_spring_mount_datum_a_to_end_stop`, `piston_head_lower_face_flatness`).
   In v1's own graph the gas-spring mount seats on the hub as well as on the
   mount, a loop v1 never modelled as a joint, and the edge was
   `unresolved_loop`. The zone is still read from the edge's own model.
6. **The body maps are read off the sweep**, never typed: base and plate come
   out as the identity, the blade as a turn about X by 72.0006 deg (the pitch at
   the point where its pose is the identity), residual ≤ 7.6e-14 mm.
7. **First order is flagged**: a zone whose worst tilt exceeds
   `FIRST_ORDER_TILT` = 0.01 rad says so on its row.
8. **A ball's play** enters along the link's line through the length
   sensitivity, as the handoff says; the perpendicular part of the play is not
   carried (a two-force member takes its play up along its line). All four ball
   joints are `no_play` gaps tonight, so no number depends on it.
9. **Rigid-body frames must be the swept occurrence** (`only` / `declared`); a
   sibling blade's frame is `other_occurrence`. A link may use any one
   occurrence as long as its centres and the feature are on the same one (a link
   is its own shape).

## Unresolved loops

None among the 50 tonight. Before decisions 4 and 5 there were five (the four
press fits on the links and the sealed bushing, and v1's overall height); each
is listed above with what removed it.

## Filed, or appended

- New: `docs/issues/ISSUE_20261202_a_deviated_feature_that_holds_its_own_part_is_a_gap_the_propagation_does_not_resolve.md`
  (strategy): the `held_by_the_feature` gap, unbuilt because no study edge hits it.
- Appended: `ISSUE_20261023_bind_the_pitch_plate_link_hole_in_the_annotator.md`
  (the lug's binding is all that stands between it and a derived row) and
  `ISSUE_20261201_the_sweeps_blade_points_are_at_zero_pitch_and_blade_1s_features_are_framed_on_sibling_blades.md`
  (trap 1 handled, trap 2 refused).
- Already filed, not refiled: the 0.30 mm frame on the mount bore
  (`ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`).

## Gotchas

- **The sweep's base has two joint points at the origin** (the slide's and the
  actuator's `point_a`): a frame map built from point differences divides by
  zero unless coincident points are dropped first.
- **A link's length edge is a graph edge too**, parallel to the races and the
  link's bores; dominance through a link therefore sees loops that are not
  physical. Harmless for every rule but the press fits, which decision 4 takes
  out of the graph.
- **A part held across a moved fit has none of its own nodes in the moved
  set** (a boss in a moved pilot bore). The first cut of the loop looked only
  at parts with moved nodes and silently moved nothing; the synthetic
  seat-pilot-pattern lever caught it.
- `pytest.approx` refuses nested tuples; compare a 3x3 matrix row by row.

## Verification record

- Default tier, in this worktree, on `2ae764d8` plus the uncommitted lesson and issues:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider --durations=15`
  gave **1 failed, 2875 passed, 1 skipped, 4 deselected in 542.8 s** (545 s wall, recorded:
  inside budget). The one failure is `tests/test_viewer_js_suite.py`, red by design in a
  worktree (the viewer's `[real]` tier has no projection here). The `[real]` tests in
  `tests/test_body_propagation.py` (23 tests) ran against the main checkout's `data/` by
  absolute path.
- `node apps/viewer/run_tests.cjs`: 521/521, `[real]` tier skipped (worktree).
  `node apps/annotate/run_tests.cjs`: 335/335.
- Not run, nothing to run: no browser suite and no mutation spec was added or changed
  (`apps/` untouched; the new tests are pytest, which the witness census does not cover).
- Projection: `scripts/build_feature_sensitivities.py --data-root C:/workspace/tolstack/data`
  wrote `data/projections/feature-geometry/sensitivities.json` in the main checkout (a new
  file; rebuilt from the final commit). The review's rail run, after the merge, rebuilds it.
