---
type: feature
priority: med
status: resolved
area: topology/v2, citation rules
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261130_the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page.md
strategy: docs/strategy/BRIEF_20261201_what_v2_cites_where_its_sheets_state_a_size_not_the_number_the_edge_asks_for.md
handoff: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
resolution: triage 2026-12-01: brief BRIEF_20261201_what_v2_cites... (question 2) | burndown #7 2026-12-02 (strategy): Ruled by Jeff 2026-12-02: a race's ball centre has zero eccentricity and a flanged bushing's wall is zero (rulings 6 and 7), entered as zero-width identities by `the_december_2_rulings_are_entered`, which also cites `pitch_link_lower_inner_race_width`. Left open on purpose: the bolt-straightness rows and the two pitch-arm rows, which no study row reads. -- handoff completed 2026-12-03 -- closed automatically by dispatch when handoff `the_december_2_rulings_are_entered` moved to completed/; not independently verified.
---

# v2's standard-part rows, and two pitch-arm rows, wait on rulings the sheets cannot give

> **Burndown #7, 2026-12-02 (strategy).** Ruled by Jeff 2026-12-02: a race's ball centre has zero eccentricity and a flanged bushing's wall is zero (rulings 6 and 7), entered as zero-width identities by `the_december_2_rulings_are_entered`, which also cites `pitch_link_lower_inner_race_width`. Left open on purpose: the bolt-straightness rows and the two pitch-arm rows, which no study row reads.

The 2026-12-01 walk counted v2's grid (`docs/sessions/lessons/REVIEW_20261130_values_on_v2.md`,
"The grid, counted"). 44 of 88 dimensions carry a value. Of the 44 open, 23
are on standard parts. Two of those wait on a sheet that is not in the inbox
(NAS8703, `ISSUE_20261201_the_nas8703_bolt_standard_is_not_in_the_specs_inbox`),
and one an agent can cite now (below). **The other 20 each have their sheet
in hand, and the sheet states a size, not the number the edge asks for.** No
open issue holds the question for them. Nor does any issue hold the two
pitch-arm rows at the end.

| Class | Edges | What the sheet gives | The question |
|---|---|---|---|
| Ball centre from the race's outer cylinder | the four `*_outer_race_od_to_centre` | D (MS14101-3 14.288, MS14103-3 15.875, +.000/−.013) | Is the centre "on the axis of D" with zero band, or a gap? |
| Ball concentric to the inner race's bore | the four `*_inner_race_bore_to_ball` | B 4.826 +.000/−.013 | the same, for B |
| Ball centre from a race face | `pitch_link_lower_inner_race_face_to_ball`, `pitch_link_upper_inner_race_face_to_ball`, `tan_link_upper_inner_race_face_to_ball`, `tan_link_lower_inner_race_face_to_ball` | W (.281 in, or .437 in), +.000/−.002 | Is W/2 a reading (symmetry the sheet draws) or a derivation the SOP forbids? |
| Flanged bushing wall and flange squareness | `pitch_link_flanged_bushing_wall`, `…_bore_to_flange`, and the tan-link pair | B and D each banded alone; no concentricity, no squareness | Is a wall from two catalogue diameters a subtraction the SOP forbids, or the fit rule's job? |
| Bolt shank straightness over a span | `pitch_link_bolt_shank_straight_to_race`, `…_race_to_flanged`, and the tan-link pair | .0040 in TIR per inch of length (note (e)) | May a rate be applied over the modelled span's own length? |
| Pitch arm: no band, or a different feature | `pitch_arm_link_bore_to_countersink` (the ∨ Ø 7.74 x 100° carries no band), `pitch_arm_datum_a_to_tab_slot` (⌖ 0.2 A locates the slot's median plane, not a tab face) | 215071-C sheet 2 | Fall to the title block's general tolerance, or re-author the edge to the feature the sheet controls? |

**Options.**
1. Rule each class once in the SOP ("What a term cites when its drawing does
   not band it" already holds the general-note row), then cite the 20 rows
   in one handoff.
2. Leave them open until a study folds one of them. Today none of these 22
   edges is a term of the blade-pitch study: its six terms are all on
   machined parts.
3. Re-author the edges that ask for a number no sheet prints (the ball-centre
   rows especially) as zero-width identities with the band on the fit.

**Recommendation.** Option 2 for now, with option 1 for the ball-centre
classes when the study's route rows start to fold (the race rows sit on every
linkage contributor's route). That keeps the grid honest without a rule
written for numbers nobody reads yet.

**One an agent can do now.** `pitch_link_lower_inner_race_width` reads
MS14101-3's W, which the plate-end race of the same part number already cites
(`pitch_link_upper_inner_race_width`, 7.14 / 7.09 in the grid). The pitch-arm
handoff left it open as a judgement call. Citing it moves the count to 45.

## 2026-12-02 — what landed (handoff `the_december_2_rulings_are_entered`)

- **Ball centre, all twelve rows** (from D, from B and from a face, both links):
  zero by Jeff's ruling ("without numbers we should assume zero eccentricity"),
  `assumed` / `ruled`. The ruling's seven study rows and the five others of
  the same class.
- **Flanged bushing wall, both:** zero by ruling ("model as zero").
- **Four ball joints:** zero play by ruling ("yes, model with zero play").
- `pitch_link_lower_inner_race_width` was already cited (2026-12-01).
- **Still open:** the bushings' bore-to-flange squareness (two rows), the
  bolts' shank straightness (now eight rows with the two new fasteners, all a
  per-inch rate), `pitch_arm_link_bore_to_countersink` and
  `pitch_arm_datum_a_to_tab_slot`: no study row reads the squareness or the arm
  rows; the straightness rows on the study's routes are listed as gaps there.
