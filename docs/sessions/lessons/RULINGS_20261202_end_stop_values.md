# Rulings the end-stop study's values wait on (2026-12-02)

From handoff `every_fit_in_the_end_stop_study_cites_its_two_diameters`, scope row S11
(`docs/SCOPE_end_stop_feature_solver.md`). Every row below has its sheet in
hand or names the one that is missing. Each one needs a decision, not a
reading. A row an agent could close with a sheet in the inbox was closed and
is not here. The lesson
(`LESSONS_20261201_every_fit_in_the_end_stop_study_cites_its_two_diameters.md`)
has the full 35-row table.

Already on Jeff's list and not repeated: the NAS8703 sheet
(`ISSUE_20261201_the_nas8703_bolt_standard_is_not_in_the_specs_inbox.md`, three
rows wait on it: `pitch_arm_bolt_in_link_bore`,
`pitch_link_lower_inner_race_on_bolt`, `pitch_arm_bolt_shank_link_bore_to_race`).
Also already filed: whether NAS6304U10D are the clocking fasteners
(`ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`, for
`pitch_arm_clocking_fastener_clearance`), and the guide rings' tipping band
(`ISSUE_20261201_the_bushing_tipping_band_needs_a_ruling_on_the_rings_spacing_and_the_reference_only_wall.md`,
for `pitch_plate_slide_bushings_to_piston_body`).

## 1. The blade root's locating boss has no size on its drawing

- **Row:** `blade_root_boss_in_pitch_arm_bore` (the boss end,
  `blade_root_pitch_arm_locating_boss`).
- **What the sheet says:** 216332 sheet 4, DETAIL A, draws the boss as datum
  **B** and prints no size on it. Sheet 2 note 1: "FOR COMPLETE
  PRODUCT DEFINITION THIS DRAWING SHALL BE USED WITH MODEL 216332-001 (CW) AND
  216332-002 (CCW)." The bore on the arm is cited: 215071-C, Ø 64.030
  +0.030/0.000.
- **Options:** (a) the model's diameter with the 216332 title block's general
  tolerance for its decimal places. (b) The metal root fitting's own detail
  drawing, if one exists, since 216332 is the bonded assembly. (c) Leave it a
  gap.
- **I would take:** (b) if that drawing exists, otherwise (a). The fit is the
  arm's radial location on the blade, so the zone is worth having.

## 2. The tangential link's mount end has no pin in the model

- **Row:** `tan_link_lower_inner_race_on_mount`.
- **What the sheets say:** both ends are bores, both cited:
  214723-002's sealed bushing bore Ø 4.830 ±0.015, and MS14101-3's B,
  4.813/4.826. The pin between them is a screw. The 217755-001 A.1 STEP's
  collector P7-213456-001, "TAN LINK TO MOUNT FASTENERS", holds a NAS1153E14D
  flush-head screw (".1900-32 X .875 grip"). 215175-A does not show it, and
  data/meshes/ has no mesh for it.
- **Options:** (a) Add the screw as a part, with two pin-in-bore fits (screw
  in bushing, screw in race). Its shank would need NAS1153 read into the spec
  library: `NAS1151- NAS1158.PDF` is in the inbox, and today the library has
  only NAS1154 from it. (b) Keep one fit between the two bores and size it
  from them. That is not a pin in a bore. (c) Leave it a gap.
- **I would take:** (a), once you confirm NAS1153E14D is the screw.

## 3. A swaged outer race: is "press fit" the word?

- **Rows:** the four `*_outer_race_press_fit`.
- **What the sheets say:**
  - 213862-002-A note 2: "INSTALL ITEM 2 (SPHERICAL BEARING) AND PROOF LOAD
    PER JPS00078 (INSTALLATION OF BEARINGS AND BUSHINGS), METHOD 100 (ANVIL
    SWAGING) OR METHOD 200 (ROLLER SWAGING)."
  - 212956-005-A note 2 says the same of both of its bearings.
  - The two diameters on each fit run from 0.006 mm tight to 0.019 mm loose
    (0.005 to 0.020 for MS14103-3). That is RBC's own recommended housing fit
    for a self-lubricating bearing (catalogue page 17): "0.005mm tight to
    0.020mm loose".
- **Options:** (a) Keep `press_fit`. The swage holds the race and the zone is
  none. (b) A new interface word, `swaged`, with the same zone. (c) Read it as
  a clearance fit, 0.019 mm of play, until swaged.
- **I would take:** (a). The swage fixes the race whatever the bands are, and
  the note says so.

## 4. The plate's flanged bushings: the note says press fit, the bands allow a clearance

- **Rows:** `pitch_link_flanged_bushing_press_fit`,
  `tan_link_flanged_bushing_press_fit`.
- **What the sheets say:** 215177-A note 3: "PRESS FIT ITEMS 2 AND 3
  (BUSHINGS) INTO ITEMS 1 AND 4 (PITCH PLATE) AT INDICATED LOCATIONS PER
  JPS00078". The parts list reads "BUSHING, FLANGED, PRESS FIT". The bands:
  NAS77A3-015A's D, 7.952/7.965, in 215735-A's Ø 7.950 +0.015/0.000. That runs
  from 0.015 tight to 0.013 loose. A text search of JPS00078 for interference,
  press fit, tight and loose finds process steps and no fit band. It is not
  read into the spec library.
- **Options:** (a) The note governs: a press fit, no play. (b) The bands
  govern: a transition fit, up to 0.013 of diametral play in the worst case.
  (c) (a) on the study, with (b) printed beside it as the band's worst case.
- **I would take:** (a). A bushing installed as a press fit that came out
  loose would be rejected, not used.

## 5. The bearings print no radial play

- **Rows:** the four `*_ball_joint`.
- **What the sheet says:** RBC_Aerospace_Plain_Bearings_Web.pdf, pages 21 and
  22, LOAD RATINGS. "No Load Rotational Breakaway Torque" is .25-5 in.-lbs.
  Standard, and the tables have no play column. Page 17 speaks of a
  self-lubricating bearing becoming "radialy pre-loaded" in a tight housing,
  with no number. Recorded as the absence `radial_play`, spec library event
  0012.
- **Options:** (a) AS81820, the standard both pages cite, if you can get it.
  It is not in the inbox. (b) Zero play, ruled. A lined bearing with a
  breakaway torque is pre-loaded, not loose. (c) Leave the four joints as
  gaps.
- **I would take:** (b), printed on the verdict as a ruling, with (a) if
  AS81820 is easy to get.

## 6. Where a race's ball centre is (seven dimension rows)

- **Rows:** `pitch_link_lower_outer_race_od_to_centre`,
  `pitch_link_upper_outer_race_od_to_centre`,
  `tan_link_lower_outer_race_od_to_centre`,
  `tan_link_upper_outer_race_od_to_centre`;
  `pitch_link_lower_inner_race_bore_to_ball`,
  `tan_link_lower_inner_race_bore_to_ball`;
  `tan_link_upper_inner_race_face_to_ball`.
- **What the sheets say:** RBC prints D (14.288 or 15.875, +.000/-.013), B
  (4.826, +.000/-.013) and W (.437 in, +.000/-.002). It prints no offset of
  the ball's centre from D or B, and no position of the centre from a face.
- **Options**, as
  `ISSUE_20261201_v2s_standard_part_rows_wait_on_rulings_the_sheets_cannot_give.md`
  lays them out: (a) the centre on the axis of D and of B with a zero band,
  and at W/2 with W's band halved; (b) re-author these as zero-width
  identities, with the play on the fit (row 5); (c) leave them open.
- **I would take:** (b). The bearing is made concentric, and what it can
  move is the play, which row 5 rules.

## 7. A flanged bushing's wall

- **Rows:** `pitch_link_flanged_bushing_wall`,
  `tan_link_flanged_bushing_wall`.
- **What the sheet says:** JB_NAS77.pdf bands B and D each on its own and
  prints no concentricity. The library has it as the absence
  `od_to_bore_concentricity`.
- **Options:** (a) A wall from the two diameters, a subtraction the SOP
  forbids today. (b) Concentric by ruling, zero band, the same as row 6. (c)
  Leave them open.
- **I would take:** (b), as for row 6. Both diameters are now on the
  bushing's ends for the two fits either side of it.
