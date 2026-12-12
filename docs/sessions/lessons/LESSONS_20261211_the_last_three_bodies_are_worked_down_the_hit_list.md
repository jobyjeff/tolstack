# LESSONS 2026-12-11 — the_last_three_bodies_are_worked_down_the_hit_list

The last 71 unsigned lines of `vpa_end_stop_v2`, each read against its source and
signed through `scripts/review_model.py`. They are the blade (44), the pitch link
(11), the tangential link (11), the two edges across bodies, and three base
lines left unsigned by later handoffs. The corrections were made in the model in
the same session. Plan of record: `docs/PLAN_many_streams.md`, decision 2 and
A2. The base body's lesson set the procedure.

**v2 is all signed: 261 of 261 lines, 0 wrong, 5 with Jeff.** No line is
`not_checked`. Every correction was made before its line was signed, so none
un-signed anything.

## The count, against the handoff's

The handoff counted 69 from batch 1. Measured at this branch's base
(`d2aa9ce5`, with the blade root merged), there were 71:

- the blade has 44, not 45: the blade root removed
  `blade_root_bearing_to_pitch_arm_boss` and `..._shoulder`, and added
  `blade_root_shoulder_to_pitch_arm_boss`;
- the pitch link 11, the tangential link 11, across bodies 2;
- **three base lines**. None of them was in the handoff's count:
  - `gas_spring_mount_bushing_bore_to_boss` (new with the fresh read's F9);
  - `tan_link_mount_countersunk_bushing_fit` (its end moved to the far cheek
    bore, so its base sign-off went stale);
  - `blade_outboard_bearing_od_to_bore` (its value became MS27642's ruled band).

**Deliverable 2's first question no longer exists.** `hub_blade1_root_bearing_bore`
left v2 with the blade root handoff. So there is no line to sign `wrong`
against F3, and that issue is `triaged` into the handoff that removed the node.

## The rate

| | lines |
|---|---:|
| signed `checked` | 64 |
| signed `corrected` | 4 |
| signed `wrong` | 0 |
| signed `needs_jeff` | 3 |
| **these 71, all signed** | **71** |
| v2, signed | 261 of 261 (5 need Jeff: the base body's 2 and these 3) |

- **21.2 minutes of session clock for 71 lines.** The list was printed at
  00:53:48 and the last sign-off written at 01:14:58. Two scratch builds ran in
  the background.
- **Minutes per line: median 0.19, mean 0.32.** They were measured as the two
  earlier bodies did it. I took a `date` stamp as each pass began, split a
  pass's minutes evenly over the lines it served, and put the exceptions' extra
  minutes on top. The allocation sums to 22.7 minutes against 21.2 on the clock,
  because the report was written while a build ran.

| pass | from | min | lines served | min/line |
|---|---|---:|---:|---:|
| list and dump every line's show and topology record | 00:53:48 | 2.3 | 71 | 0.03 |
| 215071-C, 216332, 211395-007, 213399-016 at the cited bboxes | 00:56:54 | 1.0 | 26 | 0.04 |
| 213861, 213863, 213862, 212956, 213668, 215198 bboxes, two renders | 00:57:40 | 1.5 | 14 | 0.11 |
| spec library events and pages: RBC, NAS8702, NAS6303, MS27642; the forge ruling | 00:59:10 | 1.8 | 31 | 0.06 |
| every crop's locator, four contact sheets | 01:00:00 | 2.3 | 35 | 0.07 |
| the zones behind zone-less citations | 01:02:20 | 0.7 | 6 | 0.12 |
| every bound face against fits.json | 01:03:00 | 0.5 | 21 | 0.02 |
| corrections: edit script, the test pin, after build, new crops | 01:06:00 | 5.0 | 4 | 1.25 |
| the sign-off report, dry run, write | 01:07:14 | 3.5 | 71 | 0.05 |

- **The slowest five:**

  | min | line | why |
  |---:|---|---|
  | 2.96 | `edge:pitch_arm_bolt_head_to_shank` | a stale note ('no NAS8703 sheet'): the family's note /5/ found in the library event, located on sheet 3, the FIM halved |
  | 1.65 | `feature:pitch_link_lower_race_bore` | a correction, batched |
  | 1.65 | `feature:pitch_link_upper_race_bore` | a correction, batched |
  | 1.64 | `feature:pitch_arm_datum_a` | the bound face read off the mesh: face 187 a step facing away, face 250 the ring on the shoulder; its event history; proposal 0211 |
  | 1.58 | `feature:pitch_arm_blade_root_bore` | a correction, batched |

<details><summary>Every line: minutes and verdict</summary>

| line | min | verdict |
|---|---:|---|
| `feature:pitch_arm_datum_a` | 1.64 | needs_jeff |
| `feature:blade_root_pitch_arm_shoulder` | 0.14 | checked |
| `feature:pitch_arm_blade_root_bore` | 1.58 | corrected |
| `feature:blade_root_pitch_arm_locating_boss` | 0.21 | checked |
| `feature:blade_root_inboard_bearing_race` | 0.44 | needs_jeff |
| `feature:blade_root_outboard_bearing_seat` | 0.21 | checked |
| `feature:pitch_arm_clocking_holes` | 0.21 | checked |
| `feature:pitch_arm_clocking_bolt_shanks_at_root` | 0.21 | checked |
| `feature:pitch_arm_clocking_bolt_shanks_at_arm` | 0.21 | checked |
| `feature:blade_root_pitch_arm_clocking_holes` | 0.21 | checked |
| `feature:pitch_arm_link_bore` | 0.21 | checked |
| `feature:pitch_arm_bolt_head_seat` | 0.12 | checked |
| `feature:pitch_arm_bolt_shank_at_link_bore` | 0.51 | needs_jeff |
| `feature:pitch_arm_bolt_shank_at_race` | 0.21 | checked |
| `feature:pitch_link_lower_inner_race_near_tab_seat` | 0.14 | checked |
| `feature:pitch_link_lower_inner_race_far_tab_seat` | 0.14 | checked |
| `feature:pitch_link_lower_inner_race_bore` | 0.23 | checked |
| `feature:pitch_link_lower_ball_centre` | 0.14 | checked |
| `edge:pitch_arm_on_blade_root_shoulder` | 0.12 | checked |
| `edge:pitch_arm_bore_to_link_bore` | 0.19 | checked |
| `edge:pitch_arm_bore_to_datum_a` | 0.19 | checked |
| `edge:pitch_arm_bore_to_clocking_holes` | 0.19 | checked |
| `edge:pitch_arm_clocking_fastener_clearance` | 0.12 | checked |
| `edge:blade_root_clocking_fastener_clearance` | 0.12 | checked |
| `edge:pitch_arm_clocking_bolt_shank_root_to_arm` | 0.14 | checked |
| `edge:pitch_arm_clocking_holes_on_blade_root` | 0.12 | checked |
| `edge:blade_root_shoulder_to_pitch_arm_boss` | 0.19 | checked |
| `edge:blade_root_boss_to_clocking` | 0.19 | checked |
| `edge:blade_root_boss_to_inboard_bearing_race` | 0.19 | checked |
| `edge:blade_root_boss_to_outboard_bearing_seat` | 0.30 | checked |
| `edge:blade_root_boss_in_pitch_arm_bore` | 0.12 | checked |
| `edge:pitch_link_lower_ball_joint` | 0.14 | checked |
| `edge:pitch_link_lower_inner_race_bore_to_ball` | 0.14 | checked |
| `edge:pitch_arm_bolt_in_link_bore` | 0.14 | checked |
| `edge:pitch_link_lower_inner_race_on_bolt` | 0.14 | checked |
| `edge:pitch_arm_bolt_shank_link_bore_to_race` | 0.14 | checked |
| `edge:pitch_arm_bolt_head_to_shank` | 2.96 | corrected |
| `edge:pitch_arm_link_bore_to_countersink` | 0.12 | checked |
| `edge:pitch_arm_tab_slot_width` | 0.19 | checked |
| `edge:pitch_arm_datum_a_to_tab_slot` | 0.12 | checked |
| `edge:pitch_link_lower_inner_race_width` | 0.21 | checked |
| `edge:pitch_link_lower_inner_race_face_to_ball` | 0.14 | checked |
| `edge:blade_root_outboard_seat_in_bearing_bore` | 0.12 | checked |
| `edge:blade_root_inboard_race_on_outer_raceway` | 0.14 | checked |
| `feature:pitch_link_lower_race_bore` | 1.65 | corrected |
| `feature:pitch_link_lower_outer_race_od` | 0.21 | checked |
| `feature:pitch_link_lower_sphere_centre` | 0.16 | checked |
| `edge:pitch_link_lower_outer_race_press_fit` | 0.19 | checked |
| `edge:pitch_link_lower_outer_race_od_to_centre` | 0.14 | checked |
| `feature:pitch_link_upper_race_bore` | 1.65 | corrected |
| `feature:pitch_link_upper_outer_race_od` | 0.23 | checked |
| `feature:pitch_link_upper_sphere_centre` | 0.16 | checked |
| `edge:pitch_link_upper_outer_race_press_fit` | 0.19 | checked |
| `edge:pitch_link_upper_outer_race_od_to_centre` | 0.14 | checked |
| `edge:pitch_link_race_bores` | 0.25 | checked |
| `edge:pitch_link_length` | 0.28 | checked |
| `feature:tan_link_lower_race_bore` | 0.37 | checked |
| `feature:tan_link_upper_race_bore` | 0.25 | checked |
| `feature:tan_link_lower_outer_race_od` | 0.23 | checked |
| `feature:tan_link_upper_outer_race_od` | 0.23 | checked |
| `feature:tan_link_lower_sphere_centre` | 0.16 | checked |
| `edge:tan_link_lower_outer_race_press_fit` | 0.19 | checked |
| `edge:tan_link_lower_outer_race_od_to_centre` | 0.14 | checked |
| `feature:tan_link_upper_sphere_centre` | 0.16 | checked |
| `edge:tan_link_upper_outer_race_press_fit` | 0.19 | checked |
| `edge:tan_link_upper_outer_race_od_to_centre` | 0.14 | checked |
| `edge:tan_link_race_bores` | 0.25 | checked |
| `edge:tan_link_length` | 0.90 | checked |
| `edge:gas_spring_mount_bushing_bore_to_boss` | 0.25 | checked |
| `edge:tan_link_mount_countersunk_bushing_fit` | 0.19 | checked |
| `edge:blade_outboard_bearing_od_to_bore` | 0.21 | checked |

</details>

## Three bodies side by side

| | base (12-10) | pitch plate (12-11) | these (12-12) |
|---|---:|---:|---:|
| lines | 94 | 100 | 71 |
| session clock, list to last sign-off | 33 min | 17.5 min | 21.2 min |
| lines per minute of clock | 2.8 | 5.7 | 3.3 |
| minutes per line, median / mean | 0.23 / 0.41 | 0.11 / 0.20 | 0.19 / 0.32 |
| corrections per hundred lines | 5.3 | 16 | 5.6 |
| `needs_jeff` lines | 2 | 0 | 3 |
| exceptions' share of the minutes | 40% | 55% | 50% |

"Exceptions" are the lines signed other than `checked`, plus the `checked`
lines that needed an investigation of their own:

- base: the mount screw's two test sets, and the datum-A note that was reverted
  under the v1-copy rule;
- plate: the two piston-body edges with no crop;
- here: `tan_link_length`, whose prose is pinned to v1.

Each body's share is those lines' allocated minutes over its total.

- **The reading is cheap and nearly flat across bodies.** A drawing or spec pass
  costs 0.02 to 0.12 minutes a line. It was cheapest here because the text layer
  can be read at the citation's own bbox (`words` in a rectangle). That confirms
  a callout in seconds without a render, except where the page is a scan
  (NAS6303) or a callout's digits come out one glyph at a time (213668's frame).
- **The cost is the exceptions, at about half the minutes in every body.** A
  correction costs 1.2 to 1.6 minutes here, against 0.4 on the plate. The plate
  batched eleven alike sizes through one script and one build; here four unlike
  corrections shared that overhead, one of them a test pin.
- **A body built from standard parts reads fastest per line.** The plate was
  that, and the links here nearly so. A body with a binding to doubt or a stale
  note costs a minute or two more per such line, whatever its size.

## Corrections — each with its sheet, and its crop after

Each is signed `corrected`, with before and after in its `what`. The pictures
are the lines' own crops, built from this branch into the scratch root.

1. **`pitch_arm_blade_root_bore`: zone F8** (215071-C sheet 2). The citation
   named no zone, so its crop was the whole sheet. F8 holds the callout's bbox
   (the crop builder's own grid), and it is the cell the bore's ⊥ edge already
   cites for the same callout.
   ![](shots/the_last_three_bodies_are_worked_down_the_hit_list/after_pitch_arm_blade_root_bore.png)
2. and 3. **`pitch_link_lower_race_bore` and `pitch_link_upper_race_bore`: zone
   E7** (213861-002 sheet 1). Each cropped the whole sheet before. Both bores print
   Ø 14.288 ±0.006: the one carrying ⌖ Ø0.15 B is in E7, datum B's in C7. The
   sheet does not say which bore is which end of the link. So both cite E7, the
   instance the two length edges cite, and the note names C7.
   ![](shots/the_last_three_bodies_are_worked_down_the_hit_list/after_pitch_link_race_bore.png)
4. **`pitch_arm_bolt_head_to_shank`: ±0.0381 across the axis, inferred.** The
   source is NAS8702-8716.pdf, sheet 3, note /5/: "CONCENTRICITY: CONICAL
   SURFACE OF HEAD TO "ØD" WITHIN .003 FIM". The edge's note said "no NAS8703
   sheet is in data/inbox/specs/". The sheet has been there since 2026-12-02, and
   the spec library already held the note as the family's `concentricity_rule`.
   Half the FIM is the offset between the axes, as
   `blade_outboard_bearing_od_to_bore` reads MIL-B-7949E. No study row stands on
   this edge. `tests/test_topology.py` adds it to the valued v2 edges
   (`V2_READ_OFF_THE_HIT_LIST`) and pins it by value.
   ![](shots/the_last_three_bodies_are_worked_down_the_hit_list/after_pitch_arm_bolt_head_to_shank.png)

One binding doubted, and proposed rather than changed:

- **`pitch_arm_datum_a`.** Jeff's binding (event 0118) is face 187, a 47 mm² step
  at x 92.95 that faces away from the shoulder. Face 250 is the ring at x 96.475
  facing +x, 0.025 from the blade root's shoulder (x 96.5). The node's own note
  already named face 250. Proposal **0211** (`medium`) names face 250; the line
  is `needs_jeff`.
  ![](shots/the_last_three_bodies_are_worked_down_the_hit_list/face_a_187_against_250.png)

## Needs Jeff (3), each with its issue

| line | question | issue |
|---|---|---|
| `feature:pitch_arm_datum_a` | keep face 187, or take the ring (face 250) on the shoulder? | `ISSUE_20261212_the_pitch_arms_face_a_is_bound_on_a_step_not_the_face_on_the_shoulder.md` (new, `needs: jeff`) |
| `feature:blade_root_inboard_bearing_race` | take the suggested race land (faces 1072/1073), or keep the binding on the outboard seat? | `ISSUE_20261211_blade_1s_inboard_race_is_bound_on_the_outboard_seats_faces.md` (`needs: jeff`, proposal 0190) |
| `feature:pitch_arm_bolt_shank_at_link_bore` | split the station into near-tab and far-tab, and which slot edge places the far tab? | `ISSUE_20261210_the_pitch_arm_bolt_has_one_station_for_two_tabs.md` (F11) |

**F11 is reopened.** Its `handoff:` named this handoff, which would have marked
it resolved at Complete, unfixed. The back-link is removed, the status is
`open`, and an addendum says why.

**No line is signed `wrong`.** F3's line is gone (above). The inboard race's
binding is wrong, but its correction waits on Jeff's click, so it is
`needs_jeff`, as the base body signed its own `tan_link_mount_bore`.

## Study figures that moved: none

Both roots are under `C:/workspace/tolstack/data/scratch/lt1212/`:

- `before/` was built from the base's topologies (`d2aa9ce5`);
- `after/` was built from this branch (`abdee784`).

38,987 numbers were compared, and every one is identical:

| projection | numbers |
|---|---:|
| `kinematic_studies.json` | 28,282 |
| `results.json` | 2,325 |
| `sensitivities.json` | 6,035 |
| `frames.json` | 2,345 |

The two zones move crops only. The new band is on an edge no study reads.

## The Checklist, served from the scratch root

`?topology=vpa_end_stop_v2`, Checklist: 261 rows, every one signed, 5 with Jeff.
The blade, both links and the two across-bodies rows are shown below.

![](shots/the_last_three_bodies_are_worked_down_the_hit_list/checklist_head.png)
![](shots/the_last_three_bodies_are_worked_down_the_hit_list/checklist_blade.png)
![](shots/the_last_three_bodies_are_worked_down_the_hit_list/checklist_blade_2.png)
![](shots/the_last_three_bodies_are_worked_down_the_hit_list/checklist_links.png)
![](shots/the_last_three_bodies_are_worked_down_the_hit_list/checklist_tan_link_and_across.png)

The study's header, `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops`: **149 of 149 lines signed · 4 need Jeff**. Face A stands under no row, so the fifth is not counted here.
![](shots/the_last_three_bodies_are_worked_down_the_hit_list/study_header.png)

The page was served from this worktree's `apps/` over `data/scratch/lt1212/after/data`, built from `abdee784`. Its "data is older than the code" banner is there because later commits touched only docs and issues.

## What the questions left unclear or missing

The base and plate lessons' list holds
(`ISSUE_20261211_the_hit_list_questions_miss_the_same_four_cases_two_bodies_running.md`).
New here:

1. **A citation with no zone passes `crop_shows_the_callout` only if someone
   looks at the crop.** Three citations cropped the whole sheet. The crop
   projection already says so (`located_by: sheet_full`). The question could be
   answered from that field.
2. **A note that says a source is missing is never re-checked.**
   `pitch_arm_bolt_head_to_shank` claimed the NAS8703 sheet was absent for ten
   days after it arrived. A grep of v2's notes for "not in data/inbox" against
   the inbox would catch the class.
3. **A two-part mating node is one line, and only one side can be bound.**
   `pitch_arm_bolt_head_seat` is the bolt's head in the arm's countersink. The
   bolt has no mesh, so `surface_is_this_feature` is `does_not_apply` even though
   the arm's countersink (faces 70/71) is unbound and could be.
4. **"Bound: no" hides a v1 binding of the same node on another part.** The four
   sphere centres are bound on v1's link-assembly meshes, which fit them 105.991
   and 61.4 apart. v2's line shows "bound: no", because v2 puts the node on the
   race part. I answered `does_not_apply` and put the v1 fit in the evidence.

## Gotchas

- **I wrote an evidence zone from memory, and it was wrong.** Two sign-offs
  (`pitch_arm_datum_a`, `pitch_arm_on_blade_root_shoulder`) cited 215071-C's
  side-view ⏥ 0.02 at "C2". The crop builder's grid puts its bbox in **E11**. Both
  were re-signed with E11 (events 0267 and 0268, each superseding its first;
  the 71 are 0196 to 0266). Every other zone in the evidence is either the
  line's own cited zone or one computed from a bbox with the builder's
  `page_native_grid` and `zone_cell`. That is the one way to state a zone.

- **`review_model.py show` crashes on a callout with a GD&T glyph** under the
  default cp1252 console (`UnicodeEncodeError` at `print(f"  callout ...")`). Use
  the granted `PYTHONIOENCODING=utf-8` prefix, or dump the lines from
  `tolerance_stack.model_review` in a script, as I did.
- **pytest here has no xdist** (`-n` is refused), as the memory says.
- **A `git add` with one mistyped path stages nothing at all.** The first commit
  of the suite fix carried only the new issue; a second commit holds the two
  files its message names.
- **Signing the last features breaks the Checklist browser suite** (below).
  Every agent session that signs lines changes the served log the browser tier
  reads in the main checkout.

## Decisions not in the handoff

- **The three base lines were signed, and none was edited.** The handoff fences
  a base line out of corrections, and none needed one. The DoD asks for no
  `not_checked` line left on v2, and leaving three unsigned would have failed it
  for lines this handoff did not cause.
- **The `scripts/` fence was crossed in one test harness function.** `testTheChecklist`
  in `scripts/run_viewer_browser_tests.mjs` picked "the first four-question
  feature the served log does not name". With every v2 feature signed there is
  none: `boss` would be `undefined`, and the suite would time out on a selector,
  failing because the work succeeded
  (`ISSUE_20261210_the_checklist_browser_suite_needs_an_unsigned_feature_the_plan_signs_them_all.md`
  predicted exactly this). It now picks an unsigned one if there is one. Otherwise
  it picks the first four-question feature other than the pilot bore, and serves
  this page a copy of the log without that line's events. This is the issue's
  recommended fix. No app code changed. That issue is resolved by this change
  (below).
- **The 213861 bores both cite E7.** The alternative was to guess which end
  holds datum B from the mesh's frame. The band is one size, so the zone only
  chooses the crop. The note says where the other instance is.
- **The four sphere centres are signed `checked` with `surface_is_this_feature`
  `does_not_apply`.** The line says unbound. The evidence carries the v1
  binding's fit.
- **`tan_link_length` is signed `checked`.** Its citation note still names v1's
  `*_ball_centre_offset` edges, which v2 states as ruled edges. The edge is one
  of those pinned to equal v1 field for field (`TEN_COPIED` in
  `tests/test_kinematic.py`), and v1 is fenced. Filed as an addendum to
  `ISSUE_20261210_v1s_tan_link_mount_bore_carries_no_size.md`, which already
  holds the other note v2 cannot fix alone.
- **No pictures job was run.** Every bound face's question was settled by
  `fits.json` plus, for face A, the mesh's own faces read directly
  (area, normal, x, radius per face id).

## Sites this reaches, and those it does not

- **Reaches:**
  - the v2 model: two zones on three features, and one edge's band and note;
  - the Checklist's 71 lines, and the crops of the four corrected lines;
  - the end-stop study's header count (149 lines stand under it, all signed);
  - the Checklist browser suite's page sign-off;
  - Jeff's annotator, where face A shows proposal 0211 as a suggested
    correction.
- **Does not reach:**
  - v1 (fenced; 178 lines unsigned, not this handoff's);
  - any study figure;
  - the main checkout's projections, which stay master's until the batch merge.
    The served sign-off log there **was** rewritten by `review_model.py sign`, as
    every signing session's is.

## Verified

- **Default tier, once, in this worktree, at `e16208c1`:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`.
  The result was 2 failed, 3295 passed, 26 skipped, 5 deselected, in 704 s.
  - The two failures are the documented worktree reds,
    `test_viewer_js_suite_is_green` and `test_annotate_js_suite_is_green`.
  - The 26 skips are `[real]` checks that refuse the main checkout's
    projections, which master built: body_propagation, zone_rules, contact
    suggestions, the callout-link log, and one fixture that is not installed.
    These are the same skips the blade root recorded.
  - The run was over budget by 1m44s. The ledger row is recorded, and the
    measurement is appended to
    `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - An earlier targeted run, at the topology edit, found the one pin the new
    band moved (the valued-edge set in `test_topology.py`). After the fix,
    `tests/test_topology.py tests/test_mutation_witnesses.py` gave 253 passed.
- **After the lesson was committed,** the 15 test files that read lessons or
  issues gave 1670 passed and 1 failed. The failure is
  `test_mutation_witness_shadow_concurrency.py::test_two_different_repo_roots_both_still_succeed`,
  which is deselected by default and fails on MAX_PATH only when named
  explicitly. Every path it lists is an older lesson's; none is this session's.
  It is already filed as
  `ISSUE_20261104_a_lesson_screenshot_name_overflows_max_path_in_the_shadow_concurrency_test.md`.
- **Fast node tiers, against the scratch root:**
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/lt1212/after`
    gave **645/645**, with the `[real]` tier armed.
  - `node apps/annotate/run_tests.cjs` gave **344/344**.
- **Browser, `--only "the model's Checklist"`,** `--repo` the scratch root with
  all 261 lines signed: **16/16** in 33 s. The page signed
  `feature:hub_spindle_bore_axis` from the filtered served copy.
- **Witness,** run once with four `--only` flags for the guards next to the
  suite edit, `--repo` the scratch root: **4/4 witnessed** in 2m57s. The four
  guards were:
  - every line the served log does not name reads not checked;
  - a sign-off on the page writes one event;
  - the served copy is rewritten;
  - the signed row turns.
- **Not run here (the review's):** the whole browser tier and the witness gate
  `--changed-since`.
- **Projections:** built into `data/scratch/lt1212/{before,after}` with eight
  builders and `--allow-older-tree`. Part names and contact suggestions were
  copied from the blade root's scratch root, and read nothing this branch
  changed. The main checkout's projections are not rebuilt.
- **Study figures:** 38,987 numbers compared before and after, and none moved.
- `review_model.py list --topology vpa_end_stop_v2 --state not_checked`
  prints nothing but its count line: `261 lines, 261 signed, 0 wrong, 5 need Jeff`.

## Found on arrival

Nothing. The worktree was clean, and this session wrote nothing tracked in the
main checkout. It made these writes to the main checkout's gitignored data:

- the sign-off events 0196 to 0268 in `data/inbox/model-review/`, with the
  served log rewritten by the script;
- proposal 0211 in `data/inbox/feature-identity/`;
- the scratch roots under `data/scratch/lt1212/`.
