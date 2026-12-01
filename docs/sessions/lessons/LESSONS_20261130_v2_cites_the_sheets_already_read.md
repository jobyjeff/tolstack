# LESSONS 2026-11-30 — v2_cites_the_sheets_already_read

I read 36 open v2 dimensions against the sheets in hand: the handoff's 32,
plus the sealed bushing's three dimensions and the mount's bore to the
bushing's seat. **17 now carry a value** with its callout and a crop. **19
stay open**, and each note opens `Open. <document>` and says what that sheet
gives instead. Every reading came from the PDF's text layer (PyMuPDF, from
drawing-checker's venv) and a render read by eye. No run's extraction was
used. Each export's sha256 was checked against its run's `run_meta.json`.
(The lesson file is dated 11-30, the handoff's date. The work ran 2026-12-01.)

## The edges, one row each

| edge | result | callout as printed | sheet, zone | confidence |
|---|---|---|---|---|
| `piston_body_id_datum_to_od` | **±0.1** | Ø 41.072 ±0.025, ⌖ Ø0.2 A B (M to N); B is the outer cylinder Ø 47.574 0/-0.051 | 214700-002 sh 2, D8 | traced |
| `piston_body_id_datum_to_head_seat` | open | seat face // 0.05 A; the bore ⌖ Ø0.2 A B: they meet only through A | sh 2, A5 | — |
| `piston_body_id_datum_to_flange` | **±0.1** | the same frame, A primary, read as squareness | sh 2, D8 | inferred |
| `piston_body_id_datum_to_fasteners` | open | 5X Ø 4.900 ⌖ Ø0.2Ⓜ A B / Ø0.1Ⓜ A, placed from B (the outer cylinder) | sh 2, D2 | — |
| `piston_body_id_datum_to_head_boss` | open | Ø 40.000 ⌖ Ø0.025Ⓜ A B, placed from B | sh 2, F5 | — |
| `piston_body_head_boss_to_fasteners` | **±0.05** | 3X Ø 5.300 ±0.100, ⌖ Ø0.1Ⓜ CⓂ (C = the Ø 40 boss) | sh 2, E1 | traced |
| `gas_spring_mount_boss_to_seat` | **±0.1** | Ø 220.37 0/-0.08 (CF), ⌖ Ø0.2 A B, A primary, read as squareness | 213668-002 sh 2, G7 | inferred |
| `gas_spring_mount_boss_to_fasteners` | open | 10X Ø 5.00 ⌖ Ø0.25Ⓜ A B and the boss's frame, each from B | sh 1 G8 / sh 2 G7 | — |
| `gas_spring_mount_seat_to_bushing_bore` | **±0.025** | Ø 50.77 +0.03/0 (CF), ⊥ Ø0.05 A, datum B | sh 2, F12 | inferred |
| `gas_spring_mount_cover_boss_to_flange` | open | Ø 58.458 ±0.013 (CF) with no frame; the general ⌓ 1 names no datum | sh 2, B5 | — |
| `gas_spring_mount_cover_boss_to_fasteners` | open | Ø 4.75 THRU ⌖ Ø0.40Ⓜ A B, from B, not from the boss | sh 2, D2 | — |
| `piston_head_upper_pilot_to_step_face` | open | Ø 40.000 ⌖ Ø0.02Ⓜ A B; the step face has no callout | 214698-002, B6 | — |
| `piston_head_upper_fasteners_to_step_face` | open | 3X Ø 5.200 ⌖ Ø0.1Ⓜ B; the step face has no callout | 214698-002, D8 | — |
| `piston_cover_pilot_to_end_stop` | open | Ø 58.572 ⌖ Ø0.05Ⓜ A B; the shoulder is 82.154 ±0.020 from A | 214958-002 sh 3, F7 / D5 | — |
| `piston_cover_fasteners_to_end_stop` | open | 5X Ø 5.00 ⌖ Ø0.3Ⓜ A B / Ø0.1Ⓜ A; the shoulder is reached through A | sh 2, D2 | — |
| `piston_head_lower_pilot_to_feather_stop` | open | Ø 40.000 ⊥ Ø0.2 A, and A is the **upper** face (below) | 214699-002 | — |
| `tan_link_mount_height` | **±0.1** | Ø 12.290 ±0.010, ⌖ Ø0.2 A B, datum C, INDIVIDUALLY: the zone along the axis from A | 215198-A sh 2, B11 | traced |
| `tan_link_mount_pilot_to_bore` | **±0.1** | the same frame: the zone across the axis from B (Ø 215.95) | sh 2, B11 | traced |
| `tan_link_mount_fasteners_to_bore` | open | 10X Ø 5.80 ⌖ Ø0.25Ⓜ A BⓂ and the bore's frame, each from A B | sh 2, G12 | — |
| `tan_link_mount_gas_spring_pilot_to_pilot` | **±0.1** | 2X Ø 220.42 +0.08/0, ⌖ Ø0.2 A B | sh 1, G5 | traced |
| `tan_link_mount_gas_spring_fasteners_to_fasteners` | open | two 10X rings, each ⌖ Ø0.25Ⓜ A BⓂ | sh 2, G2 / G12 | — |
| `pitch_link_race_bores` | **106.0 ±0.075** | 106.0 basic (boxed), ⌖ Ø0.15 B on Ø 14.288 ±0.006 | 213861-002, E7 | traced |
| `pitch_link_straight_bushing_wall` | **±0.01** | Ø 4.826 +0.038/0, ⌖ Ø0.02 A (A = Ø 8.506 ±0.016) | 214820-002, D7 | traced |
| `pitch_link_straight_bushing_bore_to_end` | open | 4.76 0/-0.13, no frame on the ends; ISO 2768-mK's table is not in the inbox | 214820-002, E6 | — |
| `tan_link_straight_bushing_wall` | **±0.01** | as the pitch link's (same part number) | 214820-002, D7 | traced |
| `tan_link_straight_bushing_bore_to_end` | open | as the pitch link's | 214820-002 | — |
| `blade_root_bearing_to_pitch_arm_shoulder` | **±0.04** | ⌖ Ø0.08 A B with ⌭ 0.03 (CC) on the bearing land, A primary, read as squareness | 216332 sh 4, B6 (in the note) | inferred |
| `blade_root_bearing_to_pitch_arm_boss` | **±0.04** | the same frame, from B (the boss) | 216332 sh 4, B6 (in the note) | traced |
| `blade_root_boss_to_clocking` | **±0.025** | Ø 6.350 +0.015/0 (CF, CC), ⌖ Ø0.05 A B, datum C | 216332 sh 4, D2 | traced |
| `hub_spindle_to_tan_link_mount_face` | **±0.025** | Ø 215.900 0/-0.050, ⊥ Ø0.05 F (F = the mount seat face) | 212966-006 sh 3, H9 | inferred |
| `hub_boss_to_tan_link_mount_fasteners` | open | 10X Ø 5.50 ⌖ Ø0.10Ⓜ A B C, from the bearing bore B; the boss is no datum | 212966-006 sh 6 | — |
| `hub_blade_axis_offset` | open | blade bores ⌓ 0.3 A B, from B; the boss is tied to B nowhere | 212966-006 sh 2, D9 | — |
| `tan_link_mount_bore_to_sealed_bushing_seat` | open | ⌓ 0.3 A B C on a clevis face that the plan view cannot identify | 215198-A sh 2, C8 | — |
| `tan_link_mount_sealed_bushing_wall` | **±0.015** | Ø 4.830 ±0.015 (CF), ⌖ Ø0.03 A B (B = Ø 12.320) | 214723-002, B8 | traced |
| `tan_link_mount_sealed_bushing_bore_to_flange` | open | the bore ⌖ Ø0.03 A B; the outer face is 1.58 from A with no frame | 214723-002 | — |
| `tan_link_mount_sealed_bushing_flange_thickness` | **1.58 ±0.25** | 1.58, untoleranced → note 4, ⌓ 0.5 UNLESS OTHERWISE SPECIFIED | 214723-002, note 4 | traced (general note) |

**How the 17 read, and why.** Position frames read as a radius about zero,
`traced`, as v2's other position frames are. An orientation zone, or the
squareness a position frame's primary datum implies, reads as an offset and is
`inferred`, as 215735-A's ⊥ was read. The two 215198-A mount edges are the
two directions of one Ø0.2 zone, the reading the plate's radius and height
edges already take. The flange thickness follows the SOP's general-note row:
the 1.58 is printed with no tolerance, so it falls to the sheet's note 4. Its
title block also names ISO 2768-mK, which would give ±0.1 for 1.58, but that
table is not in `data/inbox/specs/`. I took the note, as both v2 precedents do.

**Why 19 stay open.** Most of these edges join two features that the drawing
tolerances each to a third feature, its datum. A band between the two would
add two zones. The model was authored as a star from a feature the drawing
does not datum: the piston body's datum B is its outer cylinder, not the bore
the model calls "inner diameter datum". The hub's mount boss is squared to its
seat face and tied to the bearing axis by nothing. Filed with options and a
recommendation: `docs/issues/ISSUE_20261201_v2s_open_edges_start_at_a_feature_the_drawing_does_not_datum.md`
(`audience: strategy`).

**Hands and dashes.** 215198-A shows -001, with -002 opposite, and note 5
names both. 216332 is a base-number drawing: sheet 2 note 1 names
216332-001/-002. The hub reads 212966-006, the hub detail. Every hub citation's
export note says this is another dash of the modelled 214373-002's machined
part (214373-003's parts list names 212966-007), read on Jeff's word. The
214373-003 assembly carries no dimension these edges need. 215175-A carries
none but the (79.00) reference.

**Identity calls, each from a mesh or a binding, never a value:**
- 214699-002's datum A is the **upper** face. The bore's 1.0 relief is on the
  section's lower face. On the mesh the bore's faces stop 1.0 above the
  body's seat. So `piston_head_lower_face_flatness` (v1 and v2) cites the
  frame of the wrong face. The band is the same, because `// 0.05 A` on the
  lower face also bounds flatness. Filed:
  `ISSUE_20261201_the_lower_heads_flatness_edge_cites_datum_a_which_is_its_upper_face.md`.
- 216332's position-controlled land, flagged CC, is the bearing seat. Jeff's
  binding of `hub_blade1_root_bearing_bore` on the blade mesh fits a cylinder
  of radius 41.257 and about 14 mm long. That matches the land, 88.70 from A.
- 216332's datum A is the shoulder the arm's face A sits on, and B is the
  boss. The clocking hole is in SECTION B-B, 11.0 basic from A (sheet 3).
- 215198's datum A is the hub face. The lug bores sit about 22 mm from the
  side view's other face, and the ball centre is 24 mm below the mount's top.

## Ⓜ frames (the issue is still deferred, undecided)

These are cited as printed, the zone at maximum material, with the growth in
the note and not in the band, the way the three plate frames are:
`piston_body_head_boss_to_fasteners` (⌖ Ø0.1Ⓜ CⓂ: Ø0.3 at Ø 5.400, plus up
to 0.016 of datum shift). None of the other 16 citations carries a modifier.
## Deliverable 3: where v2 sits beside v1 for the same id

Four of the 36 ids exist in v1: `piston_body_id_datum_to_od`,
`tan_link_mount_height`, `hub_spindle_to_tan_link_mount_face` and
`hub_blade_axis_offset`. **v1 carries no value on any of them**, so there is no
difference to explain. v1 was not edited.

| id | v1 | v2 now |
|---|---|---|
| `piston_body_id_datum_to_od` | no value | ±0.1, 214700-002 |
| `tan_link_mount_height` | no value ("check the endpoints before copying" 79.00) | ±0.1, 215198-A DETAIL B (not the 79.00, which is between the two base faces) |
| `hub_spindle_to_tan_link_mount_face` | no value | ±0.025 (inferred), 212966-006 |
| `hub_blade_axis_offset` | no value | open |

## Deliverable 4: the pitch arm

None of the arm's edges was touched. `blade_root_bearing_to_pitch_arm_shoulder`
(the handoff's table names the retired `_seat` id) is now cited from 216332.
The arm handoff's open `pitch_arm_clocking_fastener_clearance` waited on
216332-001's root holes. 216332 places them: Ø 6.350 +0.015/0.000, ⌖ Ø0.05 A
B. That edge is a fit of two diameters, so it stays a gap; its other half
waits on NAS6304U10D's sheet, which is unread.

## Deliverable 5: the study

STUDY_NUMBERS_PLACEHOLDER

## Counts

v2 dimensions with a value: **27 of 88 → 44 of 88**. The handoff's "24 of
76" was measured on the 11-30 trunk, before the sealed bushing and the pitch
arm added edges. Confidence on v2's valued dimensions, from the projection:
COUNTS_PLACEHOLDER

## Jeff's binding log

`data/inbox/feature-identity/` (main checkout): 116 files before, and the
sha256 of `sha256sum * | sha256sum` was
`e3e9fd53dce27e63e19ece7e8084e064047b118d2f8cd8b4e1309310d358808d`.
LOG_AFTER_PLACEHOLDER

## Gotchas

- **Letter-spaced text.** On 213668-002, 215198-A and 214723-002 each
  character is its own word, so `search_for("50.77")` finds nothing. Join the
  `rawdict` characters and search that string, and the bbox is the span of the
  matched characters. The crops there are dashed (zone not corroborated),
  which is expected.
- **The crop grid reads the title block.** `page_native_grid` averages every
  edge-near label, and "SHEET 4 OF 6" pulls column 6 of 216332 sheet 4 three
  columns right. The two bearing-land citations therefore name zone B6 in
  their note, not in the field, and crop the whole sheet. Filed:
  `ISSUE_20261201_the_crop_zone_grid_averages_a_title_block_digit_into_a_border_label.md`.
  A citation zone is worth checking against the crop image, not just against
  `resolved`.
- **`sed -i` under Git Bash writes LF.** autocrlf is on, so git stores LF
  anyway. The warning is noise, but the working file's line endings change.

## Found on arrival

Nothing. The worktree was clean at `5c3dfaed`, and the main checkout's
`git status` was clean.

## The run record

RUN_RECORD_PLACEHOLDER
