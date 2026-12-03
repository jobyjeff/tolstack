# A shaft held at two places takes its axis from both (2026-12-02)

Handoff `a_shaft_held_at_two_places_takes_its_axis_from_both`, from Jeff's forge
note `20261202T173820_lb9fv7`. Scope rows S5, S6 and S7.

Everything was measured on scratch roots under `data/scratch/shaft1202/`. They
were copied from the main checkout with Jeff's binding log as it is tonight
(events through 0180). The four feature steps were rebuilt into each root:
first from this branch's base, `4d95c56b` (`sens.before.json`), then from this
branch. Jeff's own `data/` was read and never written.

- `data/`: tonight's log, untouched.
- `data_far/`: the same, plus the plate's two far lug walls bound. That is two
  scratch events, 0182 and 0183, in the scratch root only.
- `data_slide/`: `data_far` plus the guide-ring grooves bound (the open
  agent proposal 0181's faces, scratch event 0184). The slide's two diameters are
  authored as fixtures in a scratch copy of the topologies (`topo_slide/`):
  `assumed`/`untraced`, the issue's numbers, never a citation.

The roots themselves were removed at the end of the session. Each one's
`frames.json` and `sensitivities.json` are kept beside them, as
`frames.<root>.json` and `sens.<root>.json`, with `sens.before.json`, the
re-solve inputs and outputs (`resolve/`, `resolve_slide/`) and the run logs.

## Deliverable 1: which joints are two-support, from the model and the meshes

Every candidate the handoff named was measured, plus the mount end. Positions
are along the shaft's axis. `s` is where the joint sits on the line, 0 at the
first support and 1 at the second.

| shaft | support a | support b | middles apart | joint, `s` | reading |
|---|---|---|---:|---|---|
| NAS8703DU8 bolt in the pitch arm's tabs | 215071-001 faces 275/276, Ø4.826, 2.2 long | faces 78/79, Ø4.826, 2.0 long | 9.24 | `pitch_link.point_b`, 0.51 | **two-support**: one node, `pitch_arm_link_bore`, two pieces (gap 7.14) |
| NAS6403U11D bolt in the pitch-link lug | the flanged bushing's bore (in the Ø7.95 wall, faces 1385/1386, 3.26) | the straight bushing in the **Ø8.52 wall, faces 1380/1381, 2.2 long** | 12.93 (plate walls); 12.01 (the line drawn, flanged bore to far wall) | `pitch_link.point_a`, 0.56 (0.52 on the drawn line) | **two-support: the mesh has both walls** (shot 02) |
| NAS6403U14D bolt in the tangential-link lug | the flanged bushing's bore (Ø7.95 wall, faces 1375/1376, 3.26) | **Ø8.52 wall, faces 1370/1371, 2.7 long** | 17.41 (walls); 16.49 (drawn) | `tan_link.point_b`, 0.53 | **two-support**, both walls (shot 03) |
| the pitch arm on its two clocking bolts | 215071-001 faces 266/267, Ø6.35, 3.09 | faces 271/272, Ø6.35, 3.09 | 66.81 | the pitch axis, 0.50; `pitch_link.point_b` through the arm's turn | **two-support**: two coaxial holes, now one cylinder in two pieces (shot 04) |
| the piston body in the gas-spring mount's two guide rings | 213668-002 faces 53/610, Ø50.77 groove | faces 109/628 | 28.06 | `plate_slide.point_b`, −6.32 (overhung, 191 mm below mid-span) | **two-support**, a fit between two bodies; today only face 53 is bound and the diameters are not cited (shot 05) |
| the tangential link's mount-end screw | 215175 mount bore, Ø4.83 (faces 1569–1572, 1597/1598) | a coaxial Ø9.0 hole 12.4 to 14.8 beyond it (faces 706/707) | ≈ 13 | `tan_link.point_a`, between them | **a clevis, but not in the model**: the screw (NAS1153E14D) and the far cheek's countersunk bushing (214936-002) are being authored by `the_december_2_rulings_are_entered` (`ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`, Q1). With them, it is the plate lugs' shape and the rule reaches it with no change (shot 06) |
| the blade root on two bearings | the hub's bound Ø82.55 bore (faces 2356/2358) | a coaxial Ø76.05 or Ø79.55 bore 44 to 63 inboard | ≈ 50 | the blade's hinge | **not in the model**: one node. Filed (below; shot 07) |

**The plate's lugs, measured explicitly** (the handoff's question). 215735-A's
`5X Ø 7.950` bores are each one wall, 3.26 long, and the proposal read the
ball's centre as 7.17 mm off that bore's middle. But the plate mesh carries a
second coaxial wall beyond the race at each lug. It is Ø8.52 (`5X Ø 8.520 ±0.008
⌖ Ø0.03Ⓜ GⓂ`), with its middle 12.93 mm (pitch link) or 17.41 mm (tangential
link) from the Ø7.95 bore's middle. Jeff's reading is right: each lug is
double shear. Neither lug keeps its tilt. Shots 02 and 03 are sections through
the axis, with the two walls lit and the ball marked between them.

Not two-support: the four outer races (pressed, one bore each, carrying a
ball), and the seat + pilot + pattern joints (the mounts, the piston heads).
In those a seat holds the tilts, so the pilot is already a `disk`.

## Deliverable 2: the rule, and where it lives

- `feature_dof.AxisTwoPoints` (`axis_two_points`) is the line through two
  points, each within its own disk across the axis. Its support is
  `radius_b ||g_d + g_phi|| / 2 + radius_a ||g_d - g_phi|| / 2`: the sum over
  the two points of the radius times that point's gradient. RSS is the worst
  case, the repo's convention for a disk.
  - Pinned against a brute force (both points swept round their circles, one
    held where its radius is 0) at four radius pairs, and by 3000 rays.
  - With equal radii it is `AxisTube` over the span, to 1e-12.
  - Jeff's two hand cases are in `tests/test_feature_dof.py`. A ball midway
    between two Ø0.2 tabs gives 0.1 × the shift gradient, with no tilt term. A
    joint overhung half a span past the second support gives 1.5 × 0.1 +
    0.5 × 0.1 = 0.2.
- **One part, two pieces** (rule `two_supports`). A position or a fit on a
  bore measured in two pieces is `axis_two_points`. Its radii are half the
  callout, or half the clearance, at each piece. Its span runs between the
  pieces' middles.
- **Two parts** (shape `two_supports`, rule `support_shift`).
  - A part that is the pin of two pilots on two parts is held at two places.
  - The bore at each support, and every bore that carries it, is marked a
    support: a pressed or fitted bushing's bore, outward.
  - A position on such a bore, or the fit there, is a `disk` of its shift
    alone, and its own tilt is not used. A composite's lower segment and an
    orientation on it are `no_zone`, and say why.
  - The propagation draws the line. Each support's point moves by its own
    member's motion across the axis (still where that member did not move),
    and the shaft turns by the difference over the span.
- A support with no frame stops the row as `unframed_support`, naming what is
  not bound.
- **Each edge is its own row**, on the points it moves. A position zone is one
  row and the fit's clearance at the same support another, and `fold()` sums
  them. So the handoff's "half the position zone plus half the clearance" per
  point is what the fold gives in worst case, never a sum taken inside a zone.

## Deliverable 3: the middle against the edges

The build reads each support at its middle (`zone_rules.SUPPORT_POINT`), and
`zone_rules.two_support_points` reads all three points. The rows the rule
touches, rebuilt at each (`data_far`):

| row | support point | span | −7 | +72 |
|---|---|---:|---:|---:|
| `pitch_arm_bore_to_clocking_holes` | **middle** | 66.81 | 0.02573 | 0.02573 |
| | near edges | 63.72 | 0.02698 | 0.02698 |
| | far edges | 69.90 | 0.02459 | 0.02459 |
| `pitch_link_bolt_in_flanged_bushing` (far wall bound in scratch) | **middle** | 12.01 | 0.02671 | 0.02617 |
| | near edges | 8.98 | 0.02961 | 0.02901 |
| | far edges | 15.04 | 0.02498 | 0.02447 |
| `tan_link_bolt_in_flanged_bushing` (the same) | **middle** | 16.49 | 0.00821 | 0.01287 |
| | near edges | 13.21 | 0.00925 | 0.01450 |
| | far edges | 19.77 | 0.00752 | 0.01179 |

The near edges give 5 to 13 % more than the middles, and the far edges 4 to
8 % less. Two rows do not depend on the choice:

- `pitch_arm_bore_to_link_bore` (0.1023 / 0.1002 at all three): the bolt's head
  seat holds its tilt, so only the shift reaches the race.
- The lug position rows (0.1574 / 0.1542): the far wall follows the near one's
  shift.

Building at the far edges is what `AxisTube` over a bore's whole length always
did.

## Deliverable 4: the plate's slide

The rulings handoff has not landed: the two diameters are uncited, and the
second groove is an agent's proposal (0181) Jeff has not accepted. So the row waits.
Today it is `no_diameter`, as before.

On a fixture with the issue's inputs (the rings' middles 28.06 apart, up to
0.178 diametral):

- **The zone.** It is `axis_two_points(0.089, 0.089, 28.06)`, and the tilt is
  ±0.178 / 28.06 = **±0.00634 rad**: the issue's ±0.00635. Pinned in
  `tests/test_zone_rules.py`. At P2's sensitivities to the slide's axis
  (144.7 and 106.9 deg/rad) that is 0.918 and 0.678, the issue's ±0.919 and
  ±0.679.
- **The scratch pipeline** (`data_slide`). The grooves' real middles are
  28.060 apart off the mesh. The row derives at **0.9724 / 0.7342**. The
  difference from the issue's 0.919 / 0.679 is where the tilt pivots. Here the
  plate tilts about the rings' mid-span, through the joint's own parameters on
  the plate (`plate_slide.point_b`, `u_b`, `w_b`). The first cut tilts
  `axis_a` about `point_a`, which the issue already said is not between the
  rings.
- **The re-solve.** `linkage.resolve` agrees within **1.24 %** at −7 and
  0.01 % at +72. The row is flagged `past_first_order`: the joint's point
  sits 191 mm below the rings, so the tilt moves it 1.21 mm. The re-solve
  says the flag is about right at −7 and pessimistic at +72.

To get there, two fixes were needed, both in this change:

- `moving_end` used to "move" the fit's end that is not on the body, so
  nothing on the body moved.
- A fit between two bodies is the joint itself. Its deviation moves that
  joint's parameters on the feature's body and nothing else. Read as a part,
  the piston would stop on its own holding.

## Deliverable 5: re-solved through `linkage.resolve`

Linkage master `64aa201`, run `vpa-pitch-p2-20261105-204957`. The cases are
the projection's own joint moves, carried into each body's frame, at 1×, 2×
and 4× (`data/scratch/shaft1202/resolve*/`).

| row | stop | travel mm | linear | re-solved | gap |
|---|---|---:|---:|---:|---:|
| `pitch_link_bolt_in_flanged_bushing` (two supports, scratch far wall) | −7 | 0.017 | 0.026708 | 0.026700 | 0.03 % |
| | +72 | 0.017 | 0.026169 | 0.026173 | 0.01 % |
| `pitch_arm_bore_to_clocking_holes` (one axis in two pieces) | −7 | 0.022 | 0.025729 | 0.025734 | 0.02 % |
| | +72 | 0.022 | 0.025729 | 0.025723 | 0.02 % |
| `pitch_plate_link_flanged_bushing_height` (the support's shift) | −7 | 0.100 | 0.157368 | 0.157101 | 0.17 % |
| | +72 | 0.100 | 0.154195 | 0.154323 | 0.08 % |
| … ×4 | −7 | 0.400 | 0.629474 | 0.625249 | 0.68 % |
| `pitch_plate_slide_bushings_to_piston_body` (fixture) | −7 | 1.214 | 0.97244 | 0.96057 | 1.24 % |
| | +72 | 1.214 | 0.73415 | 0.73406 | 0.01 % |

Every case converged (status `ok`) at both stops.

## Deliverable 6: the clocking holes, and question 5

- `fit_face_set` reads whole holes on one axis, spaced along it, as one
  cylinder in pieces (`feature_geometry.COAXIAL_TOLERANCES`). The binding is
  not split.

  > **Review correction, 2026-12-03.** The constant's comment says the
  > per-pair measurement behind its thresholds (49 meshes, six coaxial pairs)
  > "is in" this lesson. This lesson has no such table. Only the one-line
  > summary in the resolved clocking-holes issue exists:
  > `ISSUE_20261203_the_coaxial_hole_thresholds_cite_a_measurement_table_nobody_recorded.md`.
- `pitch_arm_bore_to_clocking_holes` (⌖ Ø0.03 Ⓛ A B) is `two_supports` over
  the holes' 66.81 span: each hole's middle within 0.015.
- The holes are the arm's pattern member on the blade root, so the dimension
  to them turns the arm by the inverse, about the seat's normal at the pilot's
  crossing. That point is (92.95, 0, 0), on the pitch axis. This is a new
  branch: a feature that holds its own part moves the part.
- Gradient: **−57.2958 deg/rad at both stops, through `pitch_link.point_b`
  alone. One degree of pitch per degree of arm turn**, what a rigid arm on the
  blade must give. The row is 0.02573 deg.
- The fastener clearance (`pitch_arm_clocking_fastener_clearance`) waits on
  the NAS6304U10D bolts. It is still `no_pin`.
- The clocking-holes issue is resolved, and question 5 of the five-questions
  issue has an addendum.

## The study's 50 edges, before and after (scratch)

| | before (`4d95c56b`) | after | after, far walls bound (scratch) |
|---|---:|---:|---:|
| derived | 21 | 22 | 24 |
| … held | 7 | 7 | 7 |
| … locates no joint | 6 | 6 | 6 |
| … past first order | 2 | 1 | 1 |
| … first order | 6 | 8 | 10 |
| gap | 29 | 28 | 26 |

| gap reason | before | after |
|---|---:|---:|
| `no_value` | 10 | 10 |
| `no_diameter` | 4 | 4 |
| `no_play` | 4 | 4 |
| `no_pin` | 2 | 2 |
| `second_pilot` | 2 | 0 |
| `unframed_support` (new) | – | 2 |
| `held_by_the_feature` | 2 | 2 |
| `no_frame` | 1 | 0 |
| `no_length`, `class_mismatch`, `faces_disagree`, `no_footprint` | 1 each | 1 each |

## Every row the rule changed: single bore, two supports, first cut

| row | single bore (before) | two supports (after) | first cut (contribution) |
|---|---|---|---|
| `pitch_plate_link_flanged_bushing_height` | 0.4250 / 0.4165 (`axis_tube_and_orientation` over 3.26) | **0.1574 / 0.1542** (`support_shift`, the shift alone) | 0.1556 / 0.1489 |
| `pitch_plate_tan_link_flanged_bushing_radius` | 0.1735 / 0.2724, past first order (`axis_tube` over 3.26) | **0.0309 / 0.0485**, first order | 0.0311 / 0.0487 |
| `pitch_arm_bore_to_link_bore` | 0.1023 / 0.1002 (`axis_tube` over 11.34) | 0.1023 / 0.1002 (`two_supports` over 9.24: the head seat holds the tilt) | 0.1023 / 0.1002 |
| `pitch_arm_bore_to_clocking_holes` | `no_frame` | **0.0257 / 0.0257** | a gap (no band attached) |
| `pitch_link_bolt_in_flanged_bushing` | `second_pilot` | `unframed_support`; 0.0267 / 0.0262 with the far wall bound (scratch) | a gap |
| `tan_link_bolt_in_flanged_bushing` | `second_pilot` | `unframed_support`; 0.0082 / 0.0129 with the far wall bound (scratch) | a gap |
| `pitch_plate_slide_bushings_to_piston_body` | `no_diameter` | `no_diameter` (waits); 0.972 / 0.734 on the fixture | a gap (coefficient 144.7 / 106.9) |

Jeff's suspicion holds. The lug's 0.425 came from its own bore tipping over
3.26 mm, carried 7 mm out to the ball. Without that tilt the two lug rows
agree with the first cut's hand-attached translation rows to within 4 %.

## Decisions taken without Jeff (each reversible)

1. **The far lug wall follows the near one's shift.** 215735-A positions the
   Ø8.52 wall to datum G, the Ø7.95 bore (⌖ Ø0.03 Ⓜ G Ⓜ), and the model's
   graph says so: the far wall is reached only through the near one. So the
   lug's position row moves the whole bolt across, not the line about the far
   support. The test `test_a_far_bore_located_from_the_near_one_moves_with_its_shift`
   pins that, and the synthetic lug located from the datum pins the other
   case. If Jeff reads G's tilt as carried to the far wall, that is a third
   reading, and not the one his note asks for.
2. **A support's point is the middle of the first framed bore that carries
   it**: the fit's own hole, else the bore the bushing sits in. At the
   flanged lug that is the bushing's bore (3.86 long, its flange included),
   0.9 mm off the plate wall's middle.
3. **A clamped race reads its bolt midway between its two faces.** Before,
   it read the bolt where the bolt crossed the first face. Nothing changed for
   a bolt that only translates; for one that turns, the first face was the
   wrong lever. Every derived row's number is unchanged on the scratch rebuild.
4. **A pilot in a seat + pilot joint stays a `disk`** even where its bore is
   in two pieces (the NAS8703 bolt in the arm's tabs): the seat holds the
   tilts, which is tighter than two points.
5. **`TWO_SUPPORT_TOLERANCES["axis_deg"]` is 1.0**, the pattern's parallel
   angle. The angle check also bounds the far point's offset, to the span
   times the angle's tangent.

## What the model would need for the blade root's two bearings

Filed as
`ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md`
(`audience: strategy`). It needs a node per bearing seat on each side, two
fits, and a reading for two fits between the same two bodies at a body's
root. The recommendation there is the slide's reading, once per bearing. The
hub-chain handoff authors the nodes.

## Sites this change reaches, and those it does not

- **Reaches:** every edge that `zone_rules.edge_zones` reads with the
  propagation's `supports` map: the study's builder, and any caller that goes
  through `body_propagation.edge_results`.
- **Does not reach** `zone_rules.edge_zones` called without that map. Its
  only other caller is the zone tests. There the bores are not marked, so
  `support_shift` never applies.
- **The browser.** The annotator's hole reader (`AA.holePattern`) has no
  coaxial twin. A set Jeff binds on the page reads as before in the browser
  and as one cylinder in pieces in `fits.json`. Nothing on the page renders a
  zone, so nothing a user can reach disagrees.

## Filed

- `ISSUE_20261202_the_plate_lugs_far_walls_are_unbound_so_both_lug_bolts_stop_as_unframed_supports.md`:
  a proposal for faces 1380/1381 and 1370/1371 would close both rows.
- `ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md`.
- Addenda:
  - `ISSUE_20261123_the_v2_blade_pitch_study_leaves_out_edges_that_need_a_ruling_before_they_carry_values.md`:
    row 2's two-support question now has a rule.
  - `ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`:
    question 5, 1:1.
- Resolved: `ISSUE_20261201_the_pitch_arms_clocking_holes_are_two_coaxial_holes_no_fit_reads.md`.

## Gotchas

- From a worktree, the witness runner's python tier needs `--repo
  C:/workspace/tolstack`: the interpreter lives there, and the shadow tree is
  still this branch. Without it every python spec is "the tier's process could
  not be started". It also leaves `tmp/mutation-witness-*` behind, so remove
  it.
- `fit_face_set` returns `geometry["pieces_of"] == "coaxial_holes"` for the
  new reading. A consumer that reads `surface == "cylindrical"` sees one
  cylinder, and its `axial_span` has a piece per hole.
- The frames records carry `ends`, `piece_lengths` and `piece_gaps` but not
  `piece_ends`. `zone_rules.piece_spans` rebuilds the pieces from the first
  three.

## Verification

- **Default tier, in the worktree, on the final committed tree:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider --deselect tests/test_viewer_js_suite.py --deselect tests/test_annotate_js_suite.py -rs`.
  Result: **2924 passed, 19 skipped, 6 deselected in 543 s**, recorded on the
  suite-time ledger (inside budget).
  - The two JS-suite wrappers are deselected. They are red in any worktree by
    design, because their [real] tiers need projections built from this tree.
  - All 19 skips are [real] readers of the main checkout's projections, which
    master built (`151443f7`): 8 contact-suggestion checks (stale), 10
    frames / first-cut / sensitivities checks (not built from this tree, 3 of
    them new tonight), and one mesh that is not installed.
  - A run earlier in the session, before the last tidy commits, was
    2924 / 16 / 6 in 518 s.
- **The [real] sensitivity checks of `tests/test_body_propagation.py`**,
  called on this branch's scratch projections: all pass on both `data/`
  (tonight's log) and `data_far/`. These are the lug value by value, the mount
  bore, every edge a word, the link lengths, the clocking holes at a degree per
  degree, and the two lug bolts.
- `node apps/viewer/run_tests.cjs`: 522/522, its [real] tier skipped (worktree).
  `node apps/annotate/run_tests.cjs`: 333/333. Nothing under `apps/` changed,
  and no browser suite was added or changed.
- **The witness runner** with `--repo C:/workspace/tolstack`, every new python
  spec `--only`: **13/13 witnessed** in 2 m 23 s, then the fourteenth (the
  fit between two bodies) 1/1 in 10 s.
- **Not run here:** the default tier in the main checkout after
  `scripts/rebuild_projections.ps1`. The main checkout is on master, so a
  rebuild there would build master's code and change what Jeff's page serves.
  That run is the review's, after the merge. The rebuilt projection will show
  the lug at 0.1574 / 0.1542, the tangential lug at 0.0309 / 0.0485, the
  clocking holes derived, and both lug bolts `unframed_support`.

## Re-run 2026-12-03

A relaunch. The branch already carried every deliverable and its verification
record, so nothing was redone. The only thing this run checked is that the
last code commit (`1b226b96`, which changed `body_propagation.py`) is covered.

- **The witness gate:** `node scripts/run_mutation_witness_tests.mjs
  --changed-since integration --repo C:/workspace/tolstack --budget-min 15`.
  Result: **20/20 witnessed, 20/20 reached in 4 m 07 s, 0 left to the sweep**,
  exit 0. Five entries in the three touched modules anchor more than 30 lines
  from every hunk, and the runner left those to the scheduled sweep. No new
  `tmp/mutation-witness-*` directory was left behind. The three already in the
  main checkout date from 2026-10-01, 11-21 and 12-02 14:03, all before this
  branch's runs, and were not touched.
- **The touched modules' tests**, in the worktree:
  `tests/test_body_propagation.py`, `test_zone_rules.py`, `test_feature_dof.py`
  and `test_feature_geometry.py`. Result: **186 passed, 10 skipped** (the
  `[real]` readers, as above).
- **`integration`** has moved 7 commits since the base: the bind-mode pencil
  witness handoff, in `scripts/run_viewer_browser_tests.mjs` and its
  docs/sessions files. `git merge-tree` merges it with this branch cleanly.
- **Still the review's:** the default tier in the main checkout after
  `scripts/rebuild_projections.ps1`, for the reason given above.
