---
priority: high
depends_on: [a_features_size_is_a_field_the_loader_reads_and_the_projection_carries]
model: opus   # model authoring under cite-or-gap; a wrong citation ships as a number
hitl: false
---

# HANDOFF 2026-12-02 — the_december_2_rulings_are_entered: Jeff's rulings of 2026-12-02 become citations, parts and fits in the end-stop model

Source: Jeff's forge note `20261202T173820_lb9fv7` (2026-12-02), answering
`docs/sessions/lessons/RULINGS_20261202_end_stop_values.md` and the three
rulings already on his list. Scope rows S11 of
`docs/SCOPE_end_stop_feature_solver.md`. Baseline: `integration` with
`a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`
merged. Scope: `docs/topologies/topology_vpa_end_stop_v2.json` (and v1's file
only where an id is shared), the v2 kinematic study file's citations, the spec
library's events, `data/inbox/drawings` by the repo's own import path. Do NOT
touch `tolerance_stack/body_propagation.py`, `zone_rules.py`, `feature_dof.py`
(three handoffs run in them tonight) or anything under `apps/`.

**Jeff's words are a pointer; the sheet is the citation.** For every number
below, find the callout on the sheet and cite that. Where the sheet disagrees
with his number, cite the sheet and say so in the lesson. Where the callout is
not on the sheet, record a gap. Nothing is entered from this file alone.

## The rulings

| # | Jeff ruled (2026-12-02) | Rows | What to do |
|---|---|---|---|
| NAS8703 | "NAS8702-8716.pdf dropped in specs folder" — `C:\workspace\tolstack\data\inbox\specs\NAS8702-8716.pdf` | `pitch_arm_bolt_in_link_bore`, `pitch_link_lower_inner_race_on_bolt`, `pitch_arm_bolt_shank_link_bore_to_race` | Read NAS8703 into the spec library (the DU8 shank diameter and its band, the grip). Cite it on the three rows. Resolve `ISSUE_20261201_the_nas8703_bolt_standard_is_not_in_the_specs_inbox.md`. |
| clocking fasteners | "Yes NAS6304U10D are the clocking fasteners" | `pitch_arm_clocking_fastener_clearance` | Author the two NAS6304U10D bolts as parts (the way the plate's lug bolts were), shank from `NAS6303-NAS6320 Rev 4.pdf` in the specs inbox. Questions 2, 4 and 5 of `ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md` are not ruled: leave them. |
| guide rings | "yes fine to use your suggestion A (measure from CAD with global surface profile). Also fine to use the +0/-.002\" reference dimension for the bushing thickness." | `pitch_plate_slide_bushings_to_piston_body` | Option A of `ISSUE_20261201_the_bushing_tipping_band_needs_a_ruling_on_the_rings_spacing_and_the_reference_only_wall.md`: the rings' spacing from the model, centre to centre, banded by 213668-002's general profile note; the ring wall's reference tolerance as printed. Author the inputs (spacing, groove, wall ×2, body's outer cylinder) on the edge's ends so the two-support handoff can form the tilt; **do not** fold the tilt band by hand here. The issue's scratch figures (spacing ≈ 28.06 mm, clearance −0.004 to +0.178 diametral) are the check. |
| 1 | The blade root is an assembly (216332). Outboard fitting **213399-016**: 82.515 ±0.01, the outer bearing seat. Inboard root fitting **211395-007**: 64.984 ±0.01 is the integral race and "doesn't enter into the stack, because the individual rolling element balls are slot loaded in, and roll up onto the large fillet radius, creating an angular contact bearing with zero clearance. The fillet itself has surface profile .04 relative to B (the pitch arm mount boss/seat), .05 relative to B A (A is the flange). The .04 can be used to derive a radial tolerance (eccentricity)... probably safe to treat it as a pure radial contact." **The pitch arm seat is 64 −0.025/−0.051.** | `blade_root_boss_in_pitch_arm_bore`; the blade root's two bearing seats (used by the hub-chain handoff) | Both PDFs are in drawing-checker's inbox: `C:\workspace\drawing-checker\data\inbox\drawings\211395-007-A.pdf` and `213399-016-A.pdf`. Bring them in the way 215071-C and 215735-A arrived (`scripts/snapshot_drawing_checker.py`, `scripts/sync_export_runs.py`); if drawing-checker has not extracted them, read the PDF at that path and say so. Cite the boss's size on `blade_root_pitch_arm_locating_boss` (the arm's bore is already cited: 215071-C, Ø 64.030 +0.030/0.000). Author the two bearing seats' callouts on the blade root's nodes: the outboard seat's diameter band, and the inboard fillet's profile 0.04 to B as a radial band of the race's centre (state the derivation on the row: a profile zone of 0.04 is ±0.02 normal to the surface; radial contact, by Jeff's ruling). Do not author the 64.984 as a stack term; note why on the node. |
| 2 | "NAS1153E14D is correct. I'm not sure why it is missing from your model, it should have been in the full propulsion assy step file." | `tan_link_lower_inner_race_on_mount` | Option (a): add the screw as a part with two pin-in-bore fits (screw in the sealed bushing, screw in the race). Read NAS1153 from `NAS1151- NAS1158.PDF` in the specs inbox. Find out why it has no mesh: the 217755-001 A.1 STEP's collector P7-213456-001 holds it. If the mesh export dropped it, say what dropped it and file it; do not hand-build a mesh. |
| 3 | A swaged outer race is a press fit: "its behavior is nearly identical. Two force member should be very insensitive to axial alignment." | the four `*_outer_race_press_fit` | Keep `press_fit`; record the ruling on the fits (who, when). |
| 4 | The plate's flanged bushings: "this is a drawing error on the pitch plate. Fine to model as press fit for now." | `pitch_link_flanged_bushing_press_fit`, `tan_link_flanged_bushing_press_fit` | Press fit, no play, ruling recorded; the note says the bands allow 0.013 loose and Jeff calls that a drawing error on 215735. |
| 5 | Bearing radial play: "yes, model with zero play" | the four `*_ball_joint` | Zero play by ruling, printed as a ruling, not as a citation. |
| 6 | Race ball centre: "without numbers we should assume zero eccentricity" | the seven rows of ruling 6 | Option (b): zero-width identities, ruling recorded. |
| 7 | Flanged bushing wall: "model as zero" | `pitch_link_flanged_bushing_wall`, `tan_link_flanged_bushing_wall` | Zero band by ruling. |

## Decided by the strategy session's burndown, 2026-12-02 (each reversible, each named in your lesson)

- **The mount end's other cheek.** `ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`,
  question 1, option A: the NAS1153E14D screw runs through three bores, not
  two: the sealed bushing 214723-002, the race, and the 214936-002
  countersunk bushing in the mount's other cheek (mesh
  `asm217755_214936_002`). Author the 214936-002 in the mount's other bore and
  the race's other face against it, the way the plate ends' bolt stacks were
  authored. Skip the nut, the cotter pin and the grip length. Question 2 of
  that issue: the mount is not split (option A). Question 3: Jeff re-bound
  0112 on 2026-12-02; 0106 is his to re-pick and is on his list, so leave
  `tan_link_mount_bore` as it is.
- **Pitch arm questions 2 and 4**
  (`ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`),
  taken on their recommendations: the stop's blade pitch is read with the
  shoulder gap open, the CAD pose the sweep was solved on; the tabs' flex onto
  the race is never a stack term. Record each on its node's note with the
  date. Question 5 needs no linkage column: the two-support handoff carries
  the arm's turn on the blade root through the feature layer.
- **`ISSUE_20261201_v2s_standard_part_rows_wait_on_rulings_the_sheets_cannot_give.md`**:
  the ball-centre and bushing-wall classes are rulings 6 and 7 above. Cite
  `pitch_link_lower_inner_race_width` from MS14101-3's W, as the plate-end
  race of the same part number already does. The bolt-straightness rows and
  the two pitch-arm rows (`pitch_arm_link_bore_to_countersink`,
  `pitch_arm_datum_a_to_tab_slot`) stay open: no study row reads them.

**When you finish, set `status: resolved` with a one-line `resolution:`** on
the tipping-band issue and the NAS8703 issue's remainder, and add a dated
line to the mount-end, pitch-arm and standard-part issues saying what landed
and what is still open in each.

A ruled value is its own confidence word if the SOP has none for it: check
`docs/SOP_TOLERANCE_STACK.md` first, and if a ruling needs a new word, add it
as the constant, the generated vocabulary and the SOP row in this change. It
is never `traced` and never `untraced`.

## Definition of done

- `venv-win/Scripts/python.exe -m pytest -q` green in the main checkout after
  `scripts/rebuild_projections.ps1`; the two fast node tiers green.
- The v2 study's count of rows with both ends valued, before and after, in the
  lesson as a table: which of the 35 rows that were empty on 2026-12-01 now
  hold a citation, which a ruling, which are still gaps and why.
- `http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2`
  is not rebuilt by you. Serve the branch on a spare port with a scratch data
  root and put one shot of the grid in the lesson's shots folder showing the
  rows that changed.
- Lesson: every place Jeff's number and the sheet differed; why NAS1153E14D
  had no mesh; anything on the two blade-root sheets the hub-chain handoff
  will need (datums, the fillet's callout text verbatim).
