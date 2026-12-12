# LESSONS 2026-12-11 — the_blade_root_is_a_line_through_its_two_bearings

**The headline: 13 of 13 rows have a value.** The open count went from 20 to 5
at each stop. The handoff's thirteen rows are 8 `locates_no_joint` hub datum
rows, 3 `no_pin`, 1 `held_by_the_feature` and 1 `unresolved_loop`. Every one
now derives. So do the two rows that joined the same missing path on 12-11:
the outboard bearing's band, and the clocking bolts' straightness.

The five still open are none of the thirteen:

- the slide, `contact_no_closed_form`;
- 2 profile callouts, `no_rule` (filed below);
- the boss's place, `no_value`, which neither 212966 sheet gives;
- the lug seat, `unresolved_loop` (filed 12-11 by four_open_rows).

## The totals, before and after

Both roots are under `C:/workspace/tolstack/data/scratch/blade1211/`.
`before/` was built from this branch's base, `b8b84e67` (integration with all
three dependencies merged). `a/data` was built from this branch.

| stop | composed WC | composed RSS | open |
|---|---:|---:|---:|
| −7 before | ±2.887743 | ±1.064413 | 20 |
| −7 after | **±3.661216** | **±1.099303** | 5 |
| +72 before | ±1.369120 | ±0.373487 | 20 |
| +72 after | **±2.135303** | **±0.459203** | 5 |

The handoff's "before" figures differ from these:

- the handoff's: −7 ±2.817 / ±1.059, +72 ±1.300 / ±0.358;
- measured here: the figures above.

The handoff's are `REVIEW_20261211_batch_1.md`'s, measured before
`the_fresh_reads_sure_findings_are_entered_in_the_model` and
`four_open_rows_close_on_what_is_already_in_hand` merged. The baseline above
is this branch's base, with both merged. The totals rose, by design: every row
that was a gap is now a term. Neither figure is a verdict (Jeff, 2026-12-10).

Open rows by reason:

| reason | before | after |
|---|---:|---:|
| `locates_no_joint` | 10 | 0 |
| `no_pin` | 3 | 0 |
| `held_by_the_feature` | 1 | 0 |
| `unresolved_loop` | 2 | 1 |
| `no_rule` | 2 | 2 |
| `contact_no_closed_form` | 1 | 1 |
| `no_value` | 1 | 1 |

## Which inboard bore it is, and the sheet that says so

**Neither Ø 76.05 nor Ø 79.55 seats the inboard bearing.**

The inboard bearing's outer race, 212475-003, seats in the hub's Ø 92.030
bore. That is 212966-006 sheet 4, DETAIL F, zone C5: `Ø 92.030 +0.000/-0.022`
with `⌖ Ø0.10Ⓛ A B C`, datum D, 5X INDIVIDUALLY. Its shoulder is DETAIL G
(8:1): the step from Ø 92.030 down to a Ø 79.985 +0.000/-0.025 lip, 2.40
+0.05/-0.25 deep, with `↗ 0.05 D-E`. 214373-003's note 6 ("fully seated ... 50
micron max") is flagged on sheet 2's SECTION A-A, at balloons 1 and 2. The
model already said this: the race's outside is
`blade_inboard_bearing_outer_race_od`, shrunk into `hub_blade1_inboard_bearing_bore`
(datum D).

The two coaxial bores are on **solid 50** of the hub assembly's mesh. Faces
2463/2464 (Ø 79.55) and 2468/2469 (Ø 76.05) sit at x 121 to 124. That solid is
its own part, between the outboard bearing (solid 47) and the inboard race
(solid 49). On 214373-003's parts list and SECTION A-A that place is item 3,
214508-003 BEARING SEAL RING, INBOARD BLADE. Its drawing is not in either
inbox, and no PDF in hand prints 76.05 or 79.55. They are a seal ring's
diameters, not a seat, so no gap was entered for them.

A subagent read the sheets; renders of Q1 and Q2 are in the shots folder:

- `sheet_212966_006_detail_f_and_g.png`;
- `sheet_214373_003_section_a_a.png`.

## What was built

1. **No joint node.** `hub_blade1_root_bearing_bore` is out of v2, with the
   three edges that hung on it:
   - `hub_blade_axis_offset`;
   - `blade_root_bearing_to_pitch_arm_boss` (216332's ⌖ Ø0.08 A B);
   - `blade_root_bearing_to_pitch_arm_shoulder` (the same callout, inferred).

   Its bindings are v1's node, which v1 still draws, so nothing was
   retracted. Retiring a binding would have broken v1's hinge frame. The
   "superseding event" route the handoff names was not needed.
2. **The hinge is the line through the two bearings**
   (`body_propagation.joint_lines`, `JointLine`). A sweep joint between two
   bodies whose node the model does not draw is drawn this way when the model
   holds the bodies by exactly two radial fits. The line's points are:
   - outboard: the KP52BFS428 inner ring's bore, x 176.20;
   - inboard: the 212475-003 race's outside, x 105.37.

   The span is 70.83 mm. The race's raceway and the blade's race have no
   frame on blade 1's occurrence: the raceway is a torus the fitter does not
   read, and the race is bound on another blade's mesh (below). Each body's
   side moves as that line when its carriers move. Each carrier reads a
   position as the support's shift alone.
3. **Each blade bore moves per datum** (`datum_placed`, `datum_share`,
   `_datum_follow`). A places the bore along the hub's axis, B across it. A
   datum that moves carries the bores in its own share. B's spin about itself
   is dropped (a clocking is datum C's, which the model does not have).
4. **The declared fit role** (`topology.FIT_ROLES`, `Node.fit_role`,
   `zone_rules.fit_role`). It is declared on six v2 nodes. A fit Jeff ruled zero
   on the edge itself is `ruled_zero`, which is how the inboard race fit is
   held.
5. **216332's ⌖ Ø0.08 A B, cited once**, on
   `blade_root_boss_to_outboard_bearing_seat`, which was open until now.
   **211395-007's ⊥ Ø0.01 A** is `blade_root_shoulder_to_pitch_arm_boss`.
   Both are study rows (the study's `beside`). The blade's root is the boss
   (216332's datum B).
6. **The arm on the root's boss**: a fit that holds another part on the root's
   part moves that part, never the root.
7. **Bolts carry the clocking joint** (`carried_by_bolts`,
   `_bend_between_holders`). The bend is read at each bolt
   (`zone_rules._per_length` gives `two_supports` for two places in two pieces).

## The per-row table

Each row whose figure or reason moved, contribution in degrees:

PER_ROW_TABLE

**Hand checks** (each against the code's number):

- **The bolts' bend**: 0.031863 = 57.2958 × 2 × 0.01858 / 66.81. The radius is
  0.01858, the four_open_rows lesson's band share; 66.81 is the arm's two
  holes' middles apart; the arm's turn is read 1° of pitch per degree
  (gradient −180/π).
- **The outboard land**: 0.020588 = 0.011581 × 0.04 / 0.0225. It is the seat
  fit's row scaled by the radius ratio: both are support shifts of the same
  support.
- **The line's span** is 70.83, against the node note's "70.6 apart along the
  axis on the meshes". The note measured the faces; the line uses the KP52
  bore's middle and the race's outside middle.

## What the first cut folded that the composed study now folds differently

The first cut reads the hub's four axial leaves (A → bore, A → floor
103.35, floor → deck 18.00, F → deck 12.05) as the blade bore's axial place,
each through the stop's own coefficient. The composed study now reads each
through the hinge's base-side line:

| leaf | first cut −7 / +72 | composed −7 / +72 |
|---|---|---|
| A → outboard bore ±0.05 | 0.086395 / 0.062440 | 0.025561 / 0.023055 |
| A → floor 103.35 ±0.10 | 0.172789 / 0.124880 | 0.196328 / 0.191068 |
| floor → deck 18.00 ±0.05 | 0.086395 / 0.062440 | 0.077773 / 0.074466 |
| F → deck 12.05 ±0.05 | 0.086395 / 0.062440 | 0.116660 / 0.111698 |
| sum | 0.431974 / 0.312200 | 0.416322 / 0.400287 |

Three things differ:

- **A → bore is a quarter of what the first cut had.** As a support's shift,
  only the outboard point moves, and the line through the two points carries
  it to the joint at its fraction of the span. The first cut moves the whole
  axis.
- **The chain's own tilt is now read.** The 103.35 and 12.05 leaves move A
  (with its tilt over its footprint) and both bores together.
- **The +72 figures rise toward the −7 ones.** The hinge's sensitivity is
  nearly the same at both stops; the first cut's stop coefficient was not.

One row outside the thirteen moved because the hinge now hangs from the hub's
chain. `hub_spindle_to_tan_link_mount_face` (⊥ Ø0.05 F on the boss) went
0.022108 → 0.007135 at −7. Face F carries A and the bores with it, so the
mount's tilt and the blade axis's tilt now partly cancel. The tilt_1
gradient went 129.7 → 2.0.

## Pictures

- **The two bearing points and the line through them**: a section of the hub
  assembly's mesh and blade 1's mesh through the pitch axis (z = 0), with the
  carriers' faces coloured and the projection's own `joint_lines` drawn over
  it. ![](shots/the_blade_root_is_a_line_through_its_two_bearings/section_hub_and_blade_root.png)
- **Each row's contribution at −7, before and after** (and +72):
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/chart_minus7.png)
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/chart_plus72.png)
- The page: PAGE_SHOTS

## Decisions not in the handoff

- **The per-datum reading is switched on for the hinge's carriers only.**
  Switched on everywhere, it also caught three lugs and the mount's attachment
  bore. Each of those is one study row carrying the whole band on one of two
  per-datum edges, so the study would have silently lost the other datum's
  share. Measured, then scoped, then filed:
  `ISSUE_20261211_the_lugs_and_the_mounts_bore_carry_a_whole_position_band_on_one_of_two_per_datum_edges.md`.
- **A datum is never moved by the inverse of what it places.** The mount's
  fastener holes are ⌖ from B, and B hangs from the root only through those
  holes (the boss is tied to no datum). The distance rule moved B by the
  inverse of a hole's tube tilt, which swung the bores by 0.86 mm and read
  0.35°. The holes now move. Their shifts and tilts are held by the mount's
  pilot and seat, so the row reads **zero**. The pattern's clocking is datum
  C's, which v2 does not model; the row says zero, not a gap.
- **`dominated()` no longer reports nodes the root reaches no way at all.**
  Once B's placing edges are read per datum, B is reachable from nowhere.
  Before the fix every mount row stopped as `held_by_the_feature`, because the
  hub's unreachable B looked "moved".
- **The walk outward from a support follows press and transition fits only**
  (`CARRYING_FITS`). Declaring the plate's pilot boss a pin would otherwise have
  walked the lugs' support chains into the piston body.
- **`hub_blade_axis_offset`'s statement moved to
  `hub_boss_to_tan_link_mount_fasteners`.** The latter was already open and
  already said the boss is no datum. The study's `beside` now names it, so the
  boss's `no_value` row stays in the count rather than disappearing with the
  node.
- **No new proposal.** The handoff's "node per bearing seat on each side"
  already existed (from `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`),
  so no node was added and no binding was needed. The one wrong binding, below,
  already has its correction proposed (0190): the agent path refused a second
  proposal of the same faces.

## Still open, and what each waits on

- **Blade 1's inboard race is bound on the outboard seat's faces.** Jeff's 0210
  binding is faces 4033/4034 of the design blade, at x 176.3. It waits on his
  click on the suggested correction (0190):
  `ISSUE_20261211_blade_1s_inboard_race_is_bound_on_the_outboard_seats_faces.md`
  (`needs: jeff`). No number waits on it.
- **The two profile rows** wait on a rule for a race's profile to its axis.
  Jeff ruled it a radial band; then they wait on that binding:
  `ISSUE_20261211_a_races_profile_to_its_axis_has_no_rule_and_jeff_ruled_it_a_radial_band.md`.
- **The blade's axial place** through the inboard bearing did not fall out:
  `ISSUE_20261210_the_blades_axial_place_through_its_inboard_bearing_has_no_route.md`
  is reopened, its `handoff:` removed, with the DETAIL G facts added.
- **The sign-off fingerprint** does not see a `fit_role` or an `open`
  statement. That gap was added to
  `ISSUE_20261211_a_per_length_rate_is_outside_the_sign_off_fingerprint.md`.

## The hit list

v2 went from 264 to 261 lines, and from 192 signed to 190. Six lines' facts
moved:

- **gone with the joint node:** `feature:hub_blade1_root_bearing_bore`
  (signed), `edge:hub_blade_axis_offset` (signed),
  `edge:blade_root_bearing_to_pitch_arm_boss` and
  `edge:blade_root_bearing_to_pitch_arm_shoulder`;
- **new:** `edge:blade_root_shoulder_to_pitch_arm_boss`;
- **value and citation moved:** `edge:blade_root_boss_to_outboard_bearing_seat`,
  which was unsigned.

The count's fall is the two signed lines that are gone. No remaining signed
line's fingerprint moved. The four signed features that gained a `fit_role`
stay signed, because the snapshot does not see it (issue above).

## Sites this reaches, and those it does not

**Reaches:**

- the v2 model;
- the blade-pitch study's rows and totals at both stops;
- the sensitivities projection, which gains `joint_lines`;
- the hit list;
- `DAG_TOPOLOGY.md` and the scope ledger.

**Does not reach:**

- **v1.** Its joint node and bindings are unchanged, and no v1 study is
  propagated.
- **`apps/`**, which was fenced. One `[real]` viewer check names the retired
  node and edge ids; see the test record.
- **The main checkout's projections.** They are master's until the batch
  merge.

## Test record

TEST_RECORD

## Found on arrival

Nothing: the worktree was clean. The only writes outside the worktree went to
the scratch root `data/scratch/blade1211/`. The propose_bindings dry run wrote
nothing.
