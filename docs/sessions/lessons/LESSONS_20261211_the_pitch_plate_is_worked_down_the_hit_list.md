# LESSONS 2026-12-11 — the_pitch_plate_is_worked_down_the_hit_list

The pitch plate's 100 lines of `vpa_end_stop_v2`, each read against its
source and signed through `scripts/review_model.py`, with the corrections
made in the model the same session. Plan of record:
`docs/PLAN_many_streams.md`, decision 2 and A2. The base body's lesson
(`LESSONS_20261210_the_first_body_is_worked_down_the_hit_list.md`) set the
procedure and the rate this one is measured against.

## The rate

| | lines |
|---|---:|
| signed `checked` | 84 |
| signed `corrected` | 16 |
| signed `wrong` | 0 |
| signed `needs_jeff` | 0 |
| **the pitch plate, all signed** | **100** |
| v2's list, signed or with Jeff | 194 of 264 (192 signed, 2 need Jeff) |
| v2's list still unsigned | 70: blade 45, pitch link 11, tangential link 11, base 1, unbodied 2 |

- **The whole body fit the session, and in about half the base body's
  time.** The list was printed at 18:54:52 and the last sign-off written at
  19:12:24: 17.5 minutes of session clock for 100 lines, against 33 for the
  base body's 94. No picture job was needed: every bound face's fit settled
  its question (below).
- **Minutes per line: median 0.12, mean 0.20.** Measured as the base body
  did it: a `date` stamp as each reading pass began, a pass's minutes split
  evenly over the lines it served, the exceptions' extra minutes on top. The
  allocation sums to about 20 minutes against 17.5 on the clock, because the
  baseline build ran while I wrote the correction script.

  > **Correction (review, 2026-12-11):** Re-derived from this lesson's own
  > per-line table, the median is **0.11**, not 0.12. The mean (0.20) and the
  > sum (20.0 minutes over 100 lines) are right.

  | pass | from | min | lines served | min/line |
  |---|---|---:|---:|---:|
  | list and dump every line's `show` | 18:54:52 | 0.9 | 100 | 0.01 |
  | 215735-A, both sheets, and their 15 crops | 18:56:17 | 1.6 | 15 | 0.11 |
  | 214700-002, both sheets, crops, two missing crops traced | 18:57:55 | 2.1 | 16 | 0.13 |
  | 214699-002 and 214698-002, with the model's notes on them | 18:59:16 | 1.1 | 13 | 0.08 |
  | 214820-002, NAS77, RBC p.21-22, NAS6403, the forge ruling | 19:00:21 | 2.7 | 56 | 0.05 |
  | every bound face against `fits.json` | 19:03 | 0.7 | 23 | 0.03 |
  | the shank spans: the per-inch rule, its precedent, the library | 19:03 | 2.0 | 4 | 0.50 |
  | corrections: edit script, baseline and after builds, figure diff, new crops | 19:04 | 6.0 | 16 | 0.38 |
  | the sign-off report, dry run, write | 19:10 | 3.0 | 100 | 0.03 |

- **The slowest five:**

  | min | line | why |
  |---:|---|---|
  | 0.96 | `edge:pitch_link_bolt_shank_straight_to_race` (and its three siblings, the same) | open with a rationale the 2026-12-09 per-inch rule had overtaken; found the precedent (NAS6304's span), the library's BB cells for both bolts, and how the base signed its own per-length span |
  | 0.55 | `edge:piston_body_id_datum_to_fasteners` | cited, with no crop: the edge was re-read today by `four_open_rows_close_on_what_is_already_in_hand`, so the main checkout's crops predate it. Its crop exists after the scratch build |
  | 0.55 | `edge:piston_body_id_datum_to_head_boss` | the same |
  | 0.54 | `feature:gas_spring_piston_body_od` | the citation names SECTION A-A; the callout is in the side view the A-A cut is drawn on |
  | 0.51 | `feature:piston_head_lower_pilot_bore` | a missing size, and which of the head's two faces is datum A (the ⏥ and ∥ leaders) before the open edge beside it could be called right |

- **Corrections per hundred lines: 16**, against the base body's 5. Fifteen
  of the sixteen are one shape: a size or a rate the sheet prints that the
  model did not carry. They clustered on parts added late
  (the straight bushings and the bolts' third place, 2026-11-19 onwards) and
  on features the model only needed as gap ends.
- **Sizing the next batch.** The reading cost per line fell to 0.05 to 0.13
  minutes a pass, because a body built from standard parts reads a table row
  once for many lines. The cost is in the corrections, about 0.4 minutes
  each once batched through one script and one build. The blade (45 lines)
  is the next body by count; the pitch link and tangential link (11 each)
  could share one session with it.

<details><summary>Every line: minutes and verdict</summary>

| line | min | verdict |
|---|---:|---|
| `feature:endstop_feather_contact` | 0.12 | checked |
| `feature:pitch_link_upper_inner_race_bore` | 0.09 | checked |
| `feature:pitch_link_upper_ball_centre` | 0.06 | checked |
| `feature:pitch_plate_spindle_bore_axis` | 0.15 | checked |
| `feature:pitch_plate_link_flanged_bushing_bore` | 0.18 | checked |
| `feature:pitch_plate_link_straight_bushing_bore` | 0.56 | corrected |
| `feature:pitch_link_flanged_bushing_od` | 0.09 | checked |
| `feature:pitch_link_flanged_bushing_bore` | 0.09 | checked |
| `feature:pitch_link_straight_bushing_od` | 0.47 | corrected |
| `feature:pitch_link_straight_bushing_bore` | 0.50 | corrected |
| `feature:pitch_link_bolt_shank_at_straight` | 0.47 | corrected |
| `feature:pitch_link_bolt_shank_at_race` | 0.09 | checked |
| `feature:pitch_link_bolt_shank_at_flanged` | 0.09 | checked |
| `feature:pitch_link_flanged_bushing_plate_seat` | 0.06 | checked |
| `feature:pitch_link_upper_inner_race_flange_seat` | 0.06 | checked |
| `feature:pitch_link_upper_inner_race_clamp_seat` | 0.06 | checked |
| `feature:pitch_plate_tan_link_flanged_bushing_bore` | 0.18 | checked |
| `feature:pitch_plate_tan_link_straight_bushing_bore` | 0.56 | corrected |
| `feature:tan_link_flanged_bushing_od` | 0.09 | checked |
| `feature:tan_link_flanged_bushing_bore` | 0.09 | checked |
| `feature:tan_link_straight_bushing_od` | 0.47 | corrected |
| `feature:tan_link_straight_bushing_bore` | 0.50 | corrected |
| `feature:tan_link_bolt_shank_at_straight` | 0.47 | corrected |
| `feature:tan_link_bolt_shank_at_race` | 0.06 | checked |
| `feature:tan_link_bolt_shank_at_flanged` | 0.06 | checked |
| `feature:tan_link_flanged_bushing_plate_seat` | 0.09 | checked |
| `feature:tan_link_upper_inner_race_flange_seat` | 0.09 | checked |
| `feature:tan_link_upper_inner_race_clamp_seat` | 0.06 | checked |
| `feature:pitch_plate_pilot_in_piston_id` | 0.16 | checked |
| `feature:piston_body_plate_flange_seat` | 0.19 | checked |
| `feature:gas_spring_piston_fastener_clocking` | 0.16 | checked |
| `feature:gas_spring_piston_body_od` | 0.54 | corrected |
| `feature:piston_body_head_seat` | 0.19 | checked |
| `feature:piston_body_top_face` | 0.19 | checked |
| `feature:piston_body_head_locating_boss` | 0.54 | corrected |
| `feature:piston_head_lower_pilot_bore` | 0.51 | corrected |
| `feature:piston_heads_seat` | 0.14 | checked |
| `feature:piston_head_upper_pilot_bore` | 0.51 | corrected |
| `feature:piston_head_upper_fastener_clocking` | 0.11 | checked |
| `feature:piston_head_upper_step_face` | 0.14 | checked |
| `feature:tan_link_upper_inner_race_bore` | 0.09 | checked |
| `feature:tan_link_upper_ball_centre` | 0.06 | checked |
| `edge:pitch_plate_pilot_to_piston_flange` | 0.15 | checked |
| `edge:pitch_plate_pilot_to_piston_fasteners` | 0.15 | checked |
| `edge:pitch_plate_pilot_in_piston` | 0.28 | checked |
| `edge:piston_body_id_datum_to_od` | 0.16 | checked |
| `edge:piston_body_id_datum_to_flange` | 0.16 | checked |
| `edge:piston_body_flange_seat_to_top` | 0.25 | checked |
| `edge:piston_body_shoulder_to_top` | 0.16 | checked |
| `edge:piston_body_id_datum_to_fasteners` | 0.55 | checked |
| `edge:piston_body_id_datum_to_head_boss` | 0.55 | checked |
| `edge:piston_body_head_boss_to_fasteners` | 0.16 | checked |
| `edge:piston_body_boss_in_lower_head_pilot` | 0.16 | checked |
| `edge:piston_body_boss_in_upper_head_pilot` | 0.16 | checked |
| `edge:piston_head_lower_face_flatness` | 0.11 | checked |
| `edge:piston_head_lower_thickness` | 0.11 | checked |
| `edge:piston_head_lower_pilot_to_feather_stop` | 0.21 | checked |
| `edge:piston_head_upper_thickness` | 0.11 | checked |
| `edge:piston_head_upper_pilot_to_step_face` | 0.11 | checked |
| `edge:piston_head_upper_fasteners_to_step_face` | 0.11 | checked |
| `edge:pitch_link_upper_ball_joint` | 0.06 | checked |
| `edge:pitch_link_upper_inner_race_bore_to_ball` | 0.06 | checked |
| `edge:tan_link_upper_ball_joint` | 0.06 | checked |
| `edge:tan_link_upper_inner_race_bore_to_ball` | 0.06 | checked |
| `edge:travel_between_end_stops` | 0.11 | checked |
| `edge:pitch_link_flanged_bushing_press_fit` | 0.20 | checked |
| `edge:pitch_link_straight_bushing_transition_fit` | 0.06 | checked |
| `edge:pitch_plate_link_bushing_bores_position` | 0.15 | checked |
| `edge:pitch_link_flanged_bushing_wall` | 0.06 | checked |
| `edge:pitch_link_straight_bushing_wall` | 0.06 | checked |
| `edge:pitch_plate_link_flanged_bushing_radius` | 0.15 | checked |
| `edge:pitch_plate_link_flanged_bushing_height` | 0.15 | checked |
| `edge:pitch_plate_link_flanged_bushing_bore_to_seat` | 0.15 | checked |
| `edge:pitch_link_flanged_bushing_bore_to_flange` | 0.06 | checked |
| `edge:pitch_link_flanged_bushing_flange_thickness` | 0.06 | checked |
| `edge:pitch_link_bolt_in_flanged_bushing` | 0.06 | checked |
| `edge:pitch_link_upper_inner_race_on_bolt` | 0.06 | checked |
| `edge:pitch_link_upper_inner_race_width` | 0.06 | checked |
| `edge:pitch_link_upper_inner_race_face_to_ball` | 0.06 | checked |
| `edge:pitch_link_bolt_in_straight_bushing` | 0.06 | checked |
| `edge:pitch_link_bolt_shank_straight_to_race` | 0.96 | corrected |
| `edge:pitch_link_bolt_shank_race_to_flanged` | 0.96 | corrected |
| `edge:pitch_link_straight_bushing_bore_to_end` | 0.06 | checked |
| `edge:tan_link_flanged_bushing_press_fit` | 0.20 | checked |
| `edge:tan_link_straight_bushing_transition_fit` | 0.06 | checked |
| `edge:pitch_plate_tan_link_bushing_bores_position` | 0.15 | checked |
| `edge:tan_link_flanged_bushing_wall` | 0.06 | checked |
| `edge:tan_link_straight_bushing_wall` | 0.06 | checked |
| `edge:pitch_plate_tan_link_flanged_bushing_radius` | 0.15 | checked |
| `edge:pitch_plate_tan_link_flanged_bushing_bore_to_seat` | 0.15 | checked |
| `edge:tan_link_flanged_bushing_bore_to_flange` | 0.06 | checked |
| `edge:tan_link_flanged_bushing_flange_thickness` | 0.06 | checked |
| `edge:tan_link_bolt_in_flanged_bushing` | 0.06 | checked |
| `edge:tan_link_upper_inner_race_on_bolt` | 0.06 | checked |
| `edge:tan_link_upper_inner_race_width` | 0.06 | checked |
| `edge:tan_link_upper_inner_race_face_to_ball` | 0.06 | checked |
| `edge:tan_link_bolt_in_straight_bushing` | 0.06 | checked |
| `edge:tan_link_bolt_shank_straight_to_race` | 0.96 | corrected |
| `edge:tan_link_bolt_shank_race_to_flanged` | 0.96 | corrected |
| `edge:tan_link_straight_bushing_bore_to_end` | 0.06 | checked |

</details>

## Corrections — each with its sheet and zone

Each is signed `corrected` with before and after in its `what`. The
pictures are the lines' own crops, built from this branch into the scratch
root; before each correction the line had no crop at all (a line with no
size has nothing to crop), so there is no "before" picture to show.

1. **`pitch_plate_link_straight_bushing_bore`: Ø 8.520 ±0.008** (215735-A
   sheet 2, B9, SECTION A-A; ⌖ Ø0.03Ⓜ GⓂ 5X individually). The feature's
   own note quoted the callout; the size was not entered.
   ![](shots/the_pitch_plate_is_worked_down_the_hit_list/after_pitch_plate_link_straight_bushing_bore.png)
2. **`pitch_plate_tan_link_straight_bushing_bore`: Ø 8.520 ±0.008**
   (215735-A sheet 2, D4, SECTION A-A; ⌖ Ø0.03Ⓜ FⓂ 3X individually).
   ![](shots/the_pitch_plate_is_worked_down_the_hit_list/after_pitch_plate_tan_link_straight_bushing_bore.png)
3. and 4. **`pitch_link_straight_bushing_od` and `tan_link_straight_bushing_od`:
   Ø 8.506 ±0.016**, datum A (214820-002 A.1 sheet 1, C7, front view). One
   part number serves both links.
   ![](shots/the_pitch_plate_is_worked_down_the_hit_list/after_pitch_link_straight_bushing_od.png)
5. and 6. **`pitch_link_straight_bushing_bore` and `tan_link_straight_bushing_bore`:
   Ø 4.826 +0.038/0.000** (214820-002 A.1 sheet 1, D7, front view).
   ![](shots/the_pitch_plate_is_worked_down_the_hit_list/after_pitch_link_straight_bushing_bore.png)
7. and 8. **`pitch_link_bolt_shank_at_straight` and `tan_link_bolt_shank_at_straight`:
   .1895/.1890 in** (NAS6403-NAS6420 Rev 4 sheet 1, row NAS6403, column D
   unplated), the size the shank's other two places already carried. The
   crop is the same table page as theirs.
9. **`piston_body_head_locating_boss`: Ø 40.000 0.000/-0.016** (214700-002
   sheet 2, F5, SECTION A-A; ⌖ Ø0.025Ⓜ A B, datum C). Its position edge
   already cited this callout.
   ![](shots/the_pitch_plate_is_worked_down_the_hit_list/after_piston_body_head_locating_boss.png)
10. **`piston_head_lower_pilot_bore`: Ø 40.000 +0.025/0.000** (214699-002
    sheet 1, F6, the plan view; ⊥ Ø0.2 A, datum B).
    ![](shots/the_pitch_plate_is_worked_down_the_hit_list/after_piston_head_lower_pilot_bore.png)
11. **`piston_head_upper_pilot_bore`: Ø 40.000 +0.025/0.000** (214698-002
    sheet 1, B6, SECTION A-A; ⌖ Ø0.02Ⓜ A B).
    ![](shots/the_pitch_plate_is_worked_down_the_hit_list/after_piston_head_upper_pilot_bore.png)
12. **`gas_spring_piston_body_od`: the citation's view.** It read SECTION
    A-A; the Ø 47.574 callout is in the side view the A-A cut is drawn on
    (214700-002 sheet 2, C5, drawing-checker's "Side View"). The crop was
    already right, because it resolves by the callout's place, not the view.
    ![](shots/the_pitch_plate_is_worked_down_the_hit_list/after_gas_spring_piston_body_od.png)
13. to 16. **The four NAS6403 shank spans** (`pitch_link_bolt_shank_straight_to_race`,
    `pitch_link_bolt_shank_race_to_flanged` and the tangential link's two):
    `per_length` straightness, .0040 TIR per inch, read on an indicator, no
    overall (NAS6403-NAS6420 Rev 4 sheet 1, second table, row NAS6403,
    column BB; sheet 2 note (e)). They were open with a note saying the
    sheet does not say over which length. That was true until 2026-12-09,
    when the per-inch rule made the length the two places span, and
    NAS6304's span (the same "BB values TIR per inch" note) took it. The
    base body's correction 5 was the NAS1153 case of the same thing.
    ![](shots/the_pitch_plate_is_worked_down_the_hit_list/nas6403_bb_column.png)

Notes refreshed, outside the fingerprint: the two `bolt_in_straight_bushing`
gaps (one said NAS6403 was "not read into the spec library yet"; it has
been since 2026-11-22), the two transition fits ("not yet entered on this
edge's end") and the two spigot-in-pilot gaps now name both ends' sizes.
Every gap note keeps "Value to come".

<details><summary>The arithmetic on the gaps the corrections complete</summary>

- Straight bushing in the plate: 8.512 - 8.522 = 0.010 tight to
  8.528 - 8.490 = 0.038 loose. A transition fit, as the kind says.
- Bolt in the straight bushing: 4.826 - 4.8133 = 0.0127 to
  4.864 - 4.8006 = 0.0634 loose.
- Spigot in either head's pilot: 40.000 - 40.000 = 0 to
  40.025 - 39.984 = 0.041 loose.
- Every bound diameter in the corrections: fits.json gives the printed
  nominal (Ø 8.520 for both plate bores, Ø 4.826 for both bushing bores).

</details>

## Needs Jeff: none

No line needed his click or a fact only he has. Two lines read close and
were answered from his earlier rulings (forge note 20261202T173820_lb9fv7):

- **The flanged bushings' press fit.** The bands run 0.015 tight to 0.013
  loose. He ruled it a drawing error on 215735, modelled as a press fit; the
  zone rule prints the bands' clearance beside the kind.
- **The plate's pilot in the piston body.** Ø 41.040 ±0.025 in Ø 41.072
  ±0.025 runs 0.018 tight to 0.082 loose. The edge is a pin in a bore and
  the fit rule reads the largest clearance, as the edge's note says. Not a
  question for Jeff, but a reader expecting a clearance should know it can
  close.

## Study rows whose figure moved: none

The projections were built twice into a scratch root
(`data/scratch/pp1211/`): once from `HEAD`'s topologies before any edit
(`b211f301`), once after. Every number in `kinematic_studies.json` (28,061),
`results.json` (2,325) and `sensitivities.json` (4,448) is identical, and
`frames.json` is identical outright. The −7 and +72 totals did not move. No
corrected line stands under a study row: the sizes sit on gap ends no study
reads yet, and the per-length spans are on shanks outside the end-stop chain.
The one non-numeric change in the topology projection is the callout-link
count of hand readings, 78 to 87: the nine new drawing sizes are hand
readings (`element_id` null).

## Sites this reaches, and those it does not

- **Reaches:** the v2 model (eleven sizes, one view, four rates, six gap
  notes); the Checklist's 100 pitch-plate lines and the nine new crops; the
  end-stop model's signed count (192, with 2 for Jeff); the one-page sheet
  and the Preview of each corrected feature.
- **Does not reach:** v1 (fenced; none of the eleven sized nodes is a v1 id,
  and v1's `gas_spring_piston_body_od` carries no size of its own already);
  no study row; the main checkout's projections, which are master's until
  this branch lands (`rebuild_projections.ps1` refuses a worktree); Jeff's
  bindings (all 23 bound features were right, see below).

## The bound faces

All 23 bound features were read off `fits.json` (matched on the node: the
piston-body and head features sit under v1's topology id there). Every
cylinder's fitted diameter is the printed nominal, and every pair of planes
that make a seat face each other at the same height or within 0.04 along
the axis. Two things a reader may stop on:

- **`endstop_feather_contact` and `piston_body_head_seat` bind the same face
  of the lower head** (face 7). That is right: the head is a ring whose
  lower face sits on the body's shoulder inside Ø 47.5 and meets the
  gas-spring mount's end stop outside it.
- **The pitch link's flanged bushing and the tangential link's show the same
  first occurrence** in the fit, because they are one NAS77 mesh. A binding
  is part-local, so both are right.

## What the list's questions left unclear or missing

1. **Still no question asks "does the sheet print a size this feature
   lacks?"** Twelve of the sixteen corrections were exactly that, as four of
   the base body's five were. All were found by reading around the feature.

   > **Correction (review, 2026-12-11):** **eleven**, not twelve. The
   > missing-size corrections are the eleven new `size` blocks; the sixteen
   > also include four rates and one view. The "fifteen of the sixteen" above
   > (eleven sizes plus four rates) is right. Filed with items 2–5 as
   > `ISSUE_20261211_the_hit_list_questions_miss_the_same_four_cases_two_bodies_running.md`,
   > and item 2 as
   > `ISSUE_20261211_a_per_length_rate_is_outside_the_sign_off_fingerprint.md`.
2. **A `per_length` span is invisible to the line.** Its snapshot carries no
   value and no citation, so `value_is_the_callout` and `crop_shows_the_callout`
   can only be `does_not_apply`, and a wrong rate would un-sign nothing.
   The base body hit the same thing on its NAS1153 span.
3. **A gap end's size is the only check on a gap line.** A gap edge has
   nothing to answer but `edge_joins_its_features`; whether both ends carry
   sizes, so that the fit rule can run, is asked nowhere.
4. **A citation's view is not asked.** `callout_is_this_feature` passed on
   the piston body's outer cylinder because the crop was right; the view
   name was wrong anyway.
5. **"Open" edges again needed `does_not_apply` with the absence stated in
   the evidence** (nine of them here). The question set still has no word
   for "nothing on the sheet relates these two".

   > **Correction (review, 2026-12-11):** **seven**, not nine. The topology
   > notes seven plate edges "Open": three on the piston heads (lower pilot
   > to feather stop, upper pilot and upper fasteners to step face) and the
   > four bushing bore-to-flange/end edges. The other value-less edges are 14 gaps and the 4 per-length spans.

## Gotchas

- **The main checkout's projections were master's, not this branch's
  baseline.** The `four_open_rows` handoff merged into this branch's base
  re-read two piston-body edges today, so their crops did not exist in the
  main checkout. Building a scratch root from `HEAD` first (two minutes with
  the eight builders, skipping contact suggestions) gave both a baseline for
  the figure diff and the missing crops.
- **Pass `--topologies-dir` an exported copy for the baseline build** (`git
  archive HEAD docs/topologies`), so the topology can be edited while it
  runs.
- **A bash heredoc holding Python with quotes failed** ("unexpected EOF");
  the report rows went into a file written with the Write tool.
- **The NAS6403 table crop is 1 MB** (a scanned page); the lesson keeps a
  render of the BB column instead.

## Decisions not in the handoff

- **No pictures were taken.** Every bound face's fit settled its question,
  so `bind_list_pictures.mjs` was not run.
- **D4, not D3, for the tangential straight bore's size.** The 3X Ø 8.520
  callout's digits sit in column 4; its position edge cites D3, where the
  frame's "3X INDIVIDUALLY" ends. Both crops show the callout, and the edge
  was left as it is.
- **The Checklist browser suite's issue** (`ISSUE_20261210_the_checklist_browser_suite_needs_an_unsigned_feature_the_plan_signs_them_all.md`)
  was triaged into this handoff, but its fix is in `scripts/`, which this
  handoff fences out, and the DoD runs the suite only if the fixture was
  touched; it was not. After this session 30 unsigned features with four
  questions remain, so the suite keeps its premise for now. The issue is
  set back to `open` with that count, so this handoff's Complete does not
  resolve it unfixed.

## The Checklist on a page served from the scratch root

`?topology=vpa_end_stop_v2`, Checklist, scrolled to the pitch plate: 100
rows under its body heading, 84 `checked` and 16 `corrected`, none
`not_checked`; the head reads 264 lines, 192 signed, 0 wrong, 2 need Jeff.
No page errors. The page was served from this worktree's `apps/` over
`data/scratch/pp1211/data`, built from `09952531`; its "data is older than
the code" banner is the test-pin commit that followed the build.
![](shots/the_pitch_plate_is_worked_down_the_hit_list/checklist_pitch_plate_1.png)
![](shots/the_pitch_plate_is_worked_down_the_hit_list/checklist_pitch_plate_2.png)
![](shots/the_pitch_plate_is_worked_down_the_hit_list/checklist_pitch_plate_3.png)
![](shots/the_pitch_plate_is_worked_down_the_hit_list/checklist_pitch_plate_4.png)

## Verified

- **Default tier, once, in this worktree, at `09952531`:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
  6 failed, 3285 passed, 25 skipped, 5 deselected, 725 s. Two failures are
  the documented worktree JS-suite wrappers (`test_viewer_js_suite`,
  `test_annotate_js_suite`); four were pins the corrections moved: the
  sized-node count (57 to 68, in `test_topology.py` and
  `test_topology_projection.py`, whose library-sized count goes 23 to 25),
  the per-length edge count (4 to 8, `test_spec_library.py`) and the four
  NAS6403 spans moving from the left-open set to `V2_STRAIGHTNESS_PER_INCH`.
  After the pin commit (`c20eb2ac`) those three files plus
  `test_kinematic.py` and `test_model_review.py`: 492 passed, 95 s. The
  whole tier was not run a second time. Over budget by 2m05s: ledger row
  recorded and the measurement appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/pp1211`:
  645/645, the `[real]` tier armed. (The first run was 640/645: five
  worksheet checks read `docs/tolerance_stacks/` under the root, which a
  scratch root lacks until the tracked docs are exported into it.)
- `node apps/annotate/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/pp1211`: 344/344.
- **Browser tier and witnesses: not run.** No suite, fixture, guard or
  app file changed; the Checklist browser suite's fixture is untouched.
- **Projections:** built into `data/scratch/pp1211/` (eight builders,
  `--allow-older-tree`, without part names, feature identity and contact
  suggestions, which were copied from the main checkout and read nothing
  this branch changed). The main checkout's projections are not rebuilt;
  they stay master's until the batch merge.
- Study figures: 34,834 numbers compared before and after, none moved
  (above).

## Found on arrival

Nothing: the worktree was clean, and this session wrote nothing tracked in
the main checkout. The sign-off events (0096 to 0195) are in the main
checkout's gitignored `data/inbox/model-review/`, as the handoff says.
