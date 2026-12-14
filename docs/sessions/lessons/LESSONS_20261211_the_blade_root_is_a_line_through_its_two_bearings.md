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

| row | −7 before | −7 after | +72 before | +72 after |
|---|---:|---:|---:|---:|
| `blade_root_boss_in_pitch_arm_bore` | `held_by_the_feature` | 0.087339 | `held_by_the_feature` | 0.085569 |
| `pitch_arm_clocking_bolt_shank_root_to_arm` | `locates_no_joint` | 0.031863 | `locates_no_joint` | 0.031863 |
| `blade_root_clocking_fastener_clearance` | `unresolved_loop` | 0.042421 | `unresolved_loop` | 0.042421 |
| `hub_main_bearing_seat_face_to_blade1_outboard_bearing_bore` | `locates_no_joint` | 0.025561 | `locates_no_joint` | 0.023055 |
| `hub_main_bearing_seat_face_to_top_bearing_flange` | `locates_no_joint` | 0.196328 | `locates_no_joint` | 0.191068 |
| `hub_top_flange_to_top_deck` | `locates_no_joint` | 0.077773 | `locates_no_joint` | 0.074466 |
| `hub_tan_link_mount_seat_to_top_deck` | `locates_no_joint` | 0.116660 | `locates_no_joint` | 0.111698 |
| `blade_root_outboard_seat_in_bearing_bore` | `no_pin` | 0.011581 | `no_pin` | 0.010655 |
| `blade_outboard_bearing_od_to_bore` | `locates_no_joint` | 0.028108 | `locates_no_joint` | 0.025861 |
| `blade_root_inboard_race_on_outer_raceway` | `no_pin` | 0.000000 (held) | `no_pin` | 0.000000 (held) |
| `hub_main_bearing_seat_face_to_blade1_inboard_bearing_bore` | `locates_no_joint` | 0.103334 | `locates_no_joint` | 0.097521 |
| `hub_main_bearing_bore_to_blade1_outboard_bearing_bore` | `locates_no_joint` | 0.002987 | `locates_no_joint` | 0.005394 |
| `hub_main_bearing_bore_to_blade1_inboard_bearing_bore` | `locates_no_joint` | 0.014923 | `locates_no_joint` | 0.025334 |
| `hub_blade_axis_offset` | `no_value` | not a row | `no_value` | not a row |
| `hub_spindle_to_tan_link_mount_face` | 0.022108 | 0.007135 | 0.021097 | 0.005713 |
| `hub_boss_in_tan_link_mount_pilot` | `no_pin` | 0.015694 | `no_pin` | 0.025989 |
| `hub_main_bearing_bore_to_tan_link_mount_fasteners` | `locates_no_joint` | 0.000000 (zero) | `locates_no_joint` | 0.000000 (zero) |
| `blade_root_boss_to_outboard_bearing_seat` | not a row | 0.020588 | not a row | 0.018942 |
| `blade_root_shoulder_to_pitch_arm_boss` | not a row | 0.013285 | not a row | 0.011730 |
| `hub_boss_to_tan_link_mount_fasteners` | not a row | `no_value` | not a row | `no_value` |

`hub_blade_axis_offset`'s `no_value` is not lost: its statement now sits on
`hub_boss_to_tan_link_mount_fasteners`, which the study names in its place.
`hub_main_bearing_bore_to_tan_link_mount_fasteners` derives as zero, because
the holes' shifts and tilts are held by the mount's pilot and seat (see
Decisions below).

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
- The page: the header reads "5 open: 1 a drawing · 4 being built" at
  each stop, ±2.135 and ±3.661 against the first cut's ±1.242 and ±2.937.
  The banner "data is older than the code" is there because tests, fixtures
  and docs were committed after the build; no projection input moved since.
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/page_kinematic_header_tall.png)
  Four rows, each opened to its Preview (its derived total, its shift and
  tilt parts, and "first cut: none"). The outboard seat's Preview is in
  blade 1's district of the map.
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/row_outboard_seat_fit.png)
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/row_hub_103_35.png)
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/row_boss_in_arm_bore.png)
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/row_root_clocking_clearance.png)
- The drawings read for which inboard bore it is:
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/sheet_212966_006_detail_f_and_g.png)
  ![](shots/the_blade_root_is_a_line_through_its_two_bearings/sheet_214373_003_section_a_a.png)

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
- **`apps/` beyond test pins.** It was fenced to two page handoffs, and nothing
  the pages draw changed. Five pins moved with the model, each the smallest
  edit, and each may conflict textually with those handoffs:
  - the end-stop resolver's `[real]` check in `apps/viewer/tests.js`, which
    named the retired node, edge and joint. It was renamed, so its spec and
    the census pin moved with it;
  - `tests.js`'s embedded two-body projection, which gains the builder's new
    `fit_role` key;
  - `topology_fixtures.js`, which gains `fit_role: null` on its six nodes;
  - the live node total, 191 → 190, in `apps/viewer/README.md` and its
    comment copy in `views/topology.js`.
- **The main checkout's projections.** They are master's until the batch
  merge.

## Test record

- **Default tier, whole, in this worktree, at `81b1b380`:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`.
  3 failed, 3293 passed, 26 skipped, 5 deselected, in 700 s. That is over the
  10-minute budget by 1m40s; the ledger row is recorded and the measurement is
  appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - Two failures are the documented worktree reds, `test_viewer_js_suite_is_green`
    and `test_annotate_js_suite_is_green`.
  - The third was mine: `test_the_fast_tiers_two_body_projection_is_the_builders_own`.
    The viewer's embedded projection lacked the new `fit_role` key. Fixed after
    the run; `tests/test_topology_map.py` then gave 19 passed. The whole tier
    was not run a third time.
  - An earlier whole run, at `ff4c7d0d`, gave 12 failed in 707 s, every one a
    pin this change moved: model-view counts, notes with history, the
    projection's node keys, and a spec citing the not-yet-written lesson.
    After the fixes, the ten touched files gave **1913 passed, 15 skipped**.
- **The skips (26)** are `[real]` checks that refuse the main checkout's
  projections, which were not built from this tree:
  - body_propagation and zone_rules;
  - contact suggestions;
  - the callout-link log;
  - one fixture that is not installed.
- **The `[real]` propagation and zone-rule tests, re-pointed** at
  `data/scratch/blade1211/a/data` (built from `68bbfc4b`) with a scratchpad
  plugin: `tests/test_body_propagation.py tests/test_zone_rules.py` gave
  **183 passed, 0 skipped**, then 184 with the new
  `test_real_the_blade_hinge_is_the_line_through_its_two_bearings`.
- **Fast node tiers:**
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/blade1211/a`:
    **645/645**, the `[real]` tier armed.
  - `node apps/annotate/run_tests.cjs`: **344/344**. Its two `[real]` checks
    read the main checkout's projection and skipped: it takes no `--repo`.
- **Witness**, run once with fifteen `--only` flags (thirteen new python specs,
  the pairing spec's second mutation, the renamed viewer spec), `--repo` the
  scratch root: **16/16 witnessed**, 1m08s. The new `[real]` hinge test has no
  spec: a shadow tree cannot arm its projection.
- **Not run here (the review's):** the whole browser tier and the witness gate
  `--changed-since`. No browser suite was added or changed.
- **Projections:** the main checkout's are not rebuilt; they stay master's.
  Contact suggestions in the scratch root were copied, not rebuilt.

## Gotchas

- **Bash heredocs holding Python with backslashes or nested quotes failed or
  silently mismatched**, twice. Edit scripts written with the Write tool to
  the scratchpad worked every time.
- **A projection literal or a fixture in `apps/viewer/` pairs against the
  builder.** A new `Node` field reaches three places there: `project_node`,
  `topology_fixtures.js`, and the embedded `RACE_ROWS_PROJECTION`.
- **`dominated()` returned unreachable nodes as moved** before this handoff. It
  never mattered, because no body had an unreachable node until a datum's
  placing edges were removed from the graph.

## Found on arrival

Nothing: the worktree was clean. The only writes outside the worktree went to
the scratch root `data/scratch/blade1211/`. The propose_bindings dry run wrote
nothing.

## Review round 1 (2026-12-12)

The review (`REVIEW_20261212_the_blade_root_is_a_line_through_its_two_bearings.md`)
found one blocker. The test record's "No browser suite was added or changed"
was true of the diff and false of its effect. Two `[real]` checks in the map's
browser suite read `hub_blade1_root_bearing_bore`, the node this change retired.
The whole tier went red there, at 30/32. I had grepped `apps/viewer/` for the
retired ids and not `scripts/run_viewer_browser_tests.mjs`.

- **The rotary-joint check is renamed and re-pointed.** "the hub to blade
  joint is the model's rotary joint" is now "the blade's hinge is its two
  bearing fits". It checks four things:
  - no interface joins the hub to the blade root;
  - each of `blade_root_outboard_seat_in_bearing_bore` and
    `blade_root_inboard_race_on_outer_raceway` joins the blade body to the base;
  - each wears the boss-in-bore symbol and its hover says "a boss in a bore";
  - each reads "pin in bore" in the tree's joint row.
- **Its spec moved with it.** It has two mutations:
  - an edge's stated kind drawn bare;
  - the tree's joint row printing the stored word.

  The old spec's first mutation, a shared node drawn as a seat, cannot reach
  edge-stated fits. The old tree mutation, underscores spaced, prints
  "pin in bore" unchanged. So neither carried over.
- **The browser names digest moved** to `0d59ecba6c58`. The count stays at 861.
- **The hub-row hover check keeps its name.** It now expects the hub's two
  shrink fits, `blade_outboard_bearing_shrink_fit` and
  `blade_inboard_bearing_outer_race_shrink_fit`, to light as touching, where
  the retired node used to. Its spec is unchanged.
- **Whether the map should draw the hinge itself** is a page question,
  outside this handoff's fence. It is filed as
  `ISSUE_20261212_the_map_draws_no_hinge_between_the_hub_and_the_blade.md`.
- **Checked:**
  - `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rvbl1211/a --only "the map (the counts on both models"`
    gave **32/32** in 150 s, with slot wait 0 s.
  - `tests/test_mutation_witnesses.py` gave 49 passed.
  - The witness run, `--only` for both guards, gave **3/3 witnessed** in 9m47s (the hover spec, and both of the hinge spec's mutations).
- **Gotcha:** a browser runner run from a worktree needs `node_modules`. I made
  a temporary junction to the main checkout's and removed it afterwards.
- **The two review nits are left as filed:**
  - only four of the thirteen rows were shot open to their evidence;
  - `ruled_zero` applies only when an end's diameter is missing.
