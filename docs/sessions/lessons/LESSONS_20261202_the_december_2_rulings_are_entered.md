# Lessons — the_december_2_rulings_are_entered (2026-12-02)

Jeff's forge note `20261202T173820_lb9fv7` answered
`RULINGS_20261202_end_stop_values.md` and three rulings already on his list.
Scope row S11 (`docs/SCOPE_end_stop_feature_solver.md`). This handoff entered
them into `topology_vpa_end_stop_v2.json` and the v2 study, read three
fastener standards into the spec library and brought in the blade root's two
fitting drawings.

## The 45 rows, before and after

"Before" is `integration` at the branch point; "after" is this branch. A fit
row counts as valued when both its ends carry a cited diameter; any other row
when its edge carries a band. Rows marked *new* are route rows added for the
parts this handoff authored.

| row | before | after | what it holds now |
|---|---|---|---|
| `pitch_link_length` | untraced | untraced | v1's workbook B31 (not this handoff's) |
| `pitch_link_lower_outer_race_od_to_centre` | gap | **ruled** | zero, ruling 6 |
| `pitch_link_lower_outer_race_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 3 recorded on the note |
| `pitch_link_upper_outer_race_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 3 recorded |
| `pitch_link_upper_outer_race_od_to_centre` | gap | **ruled** | zero, ruling 6 |
| `pitch_arm_bore_to_link_bore` | traced | traced | — |
| `blade_root_boss_in_pitch_arm_bore` | fit, 1/2 | **fit, 2/2** | boss: 211395-007-A Ø 64.000 −0.025/−0.051 |
| `pitch_arm_bore_to_clocking_holes` | traced | traced | — |
| `pitch_arm_clocking_fastener_clearance` | holes to holes, no pin | **fit, 2/2** | NAS6304U10D shank (event 0014) in the arm's 2X Ø 6.35 |
| `pitch_arm_clocking_bolt_shank_root_to_arm` *new* | — | gap | NAS6304's straightness is a per-inch rate |
| `blade_root_clocking_fastener_clearance` *new* | — | **fit, 2/2** | the same shank in 216332's Ø 6.350 |
| `pitch_arm_bolt_in_link_bore` | fit, 1/2 | **fit, 2/2** | NAS8703DU8 shank (event 0013) |
| `pitch_arm_bolt_shank_link_bore_to_race` | gap | gap | NAS8703's straightness is a per-inch rate (note /6/, Z .0040) |
| `pitch_link_lower_inner_race_on_bolt` | fit, 1/2 | **fit, 2/2** | NAS8703DU8 shank |
| `pitch_link_lower_inner_race_bore_to_ball` | gap | **ruled** | zero, ruling 6 |
| `pitch_link_lower_ball_joint` | gap (absence) | **ruled** | zero play, ruling 5 |
| `pitch_plate_link_flanged_bushing_height` | traced | traced | — |
| `pitch_link_flanged_bushing_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 4 recorded (the 0.013 loose is a 215735 drawing error) |
| `pitch_link_flanged_bushing_wall` | gap (absence) | **ruled** | zero, ruling 7 |
| `pitch_link_bolt_in_flanged_bushing` | fit, 2/2 | fit, 2/2 | — |
| `pitch_link_upper_inner_race_on_bolt` | fit, 2/2 | fit, 2/2 | — |
| `pitch_link_upper_ball_joint` | gap (absence) | **ruled** | zero play, ruling 5 |
| `tan_link_length` | traced | traced | — |
| `tan_link_lower_outer_race_od_to_centre` | gap | **ruled** | zero, ruling 6 |
| `tan_link_lower_outer_race_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 3 recorded |
| `tan_link_upper_outer_race_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 3 recorded |
| `tan_link_upper_outer_race_od_to_centre` | gap | **ruled** | zero, ruling 6 |
| `tan_link_mount_height` | traced | traced | — |
| `tan_link_mount_sealed_bushing_press_fit` | press fit, 2/2 | press fit, 2/2 | — |
| `tan_link_mount_sealed_bushing_wall` | traced | traced | — |
| `tan_link_mount_screw_in_sealed_bushing` *new* | — | **fit, 2/2** | NAS1153E14D shank (event 0015) in 214723-002's Ø 4.830 |
| `tan_link_mount_screw_shank_sealed_to_race` *new* | — | gap | NAS1153's straightness is a per-inch rate |
| `tan_link_lower_inner_race_on_mount` | bore to bore, no pin | **fit, 2/2** | re-pointed: the screw's shank in the race's bore |
| `tan_link_lower_inner_race_bore_to_ball` | gap | **ruled** | zero, ruling 6 |
| `tan_link_lower_ball_joint` | gap (absence) | **ruled** | zero play, ruling 5 |
| `pitch_plate_tan_link_flanged_bushing_radius` | traced | traced | — |
| `tan_link_flanged_bushing_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 4 recorded |
| `tan_link_flanged_bushing_wall` | gap (absence) | **ruled** | zero, ruling 7 |
| `tan_link_bolt_in_flanged_bushing` | fit, 2/2 | fit, 2/2 | — |
| `tan_link_upper_inner_race_on_bolt` | fit, 2/2 | fit, 2/2 | — |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | inferred | inferred | — |
| `tan_link_flanged_bushing_flange_thickness` | traced | traced | — |
| `tan_link_upper_inner_race_face_to_ball` | gap | **ruled** | zero, ruling 6 |
| `tan_link_upper_ball_joint` | gap (absence) | **ruled** | zero play, ruling 5 |
| `pitch_plate_slide_bushings_to_piston_body` | fit, 0/2 | **fit, 2/2** + spacing | rings' bore (inferred), body Ø 47.574, spacing 28.06 ±0.5 |

**Counts.** Before: 41 rows, 20 valued (the tool counts 22, but two of those are
the hole-to-hole and bore-to-bore stand-ins, which had no pin). After: 45 rows,
**41 valued**: the 20, plus 13 by ruling, 7 more fits with both ends cited
(two of them new rows), and the slide with its inputs. 4 are still gaps.

**The four still gaps, and why.** `pitch_link_length` is v1's workbook band
(untraced, not a ruling's row). The three shank-to-shank rows
(`pitch_arm_bolt_shank_link_bore_to_race` and the two new fasteners') read a
standard that prints straightness as a rate per inch of length; the class stays
open as the standard-part brief decided.

**What the study's fold does with them.** The 13 ruled rows now read their
edge's band (`dimension_ref`) and enter as terms of zero width; the worst case
and RSS at both stops and over the range are unchanged
(`tests/test_kinematic.py` pins both, and now pins the 13 zero terms). The
fits stay gap rows: their zones are the fit rule's, and this first cut folds
bands only.

## Where Jeff's number and the sheet differed

Nowhere. Every number he gave is the sheet's:

| Jeff | the sheet |
|---|---|
| pitch arm seat 64 −0.025/−0.051 | 211395-007-A FRONT, `Ø 64.000 -0.025/-0.051`, ⊥ Ø0.01 A, datum B (zone H8) |
| 64.984 ±0.01 integral race | `CC Ø 64.984 ±0.010` (zone E11) |
| fillet profile .04 to B, .05 to B A | DETAIL B (zone E6), CC: `⌓ 0.05 B A` over `⌓ 0.04 B` over `⌓ 0.03 J↔K` |
| outboard seat 82.515 ±0.01 | 213399-016-A SECTION A-A, `Ø 82.515 ±0.010` CF, ⊥ Ø0.025 A, datum B (zone D6) |
| NAS1153E14D | 217755-001 find 48 and the STEP; the standard's row NAS1153 |
| NAS6304U10D the clocking fasteners | the STEP's two blade root fastener collectors |

What did differ, none of it his:

- The STEP describes NAS8703DU8 as "CADMIUM PLATED"; the part number's `U` is
  passivated (NAS8702-8716 sheet 3, CODE). The unplated ØD (.1895/.1890) is
  cited; the plated column's minimum is .1885.
- Spec event 0004 recorded NAS1151-1158's title as a pan head; the sheet is
  "SCREW, TENSION, MACHINE, FLAT 100° FLUSH HEAD …". Event 0015 has the
  sheet's title.
- 213668-002 dimensions one guide-ring groove (Ø 50.77, at datum B) and not
  the other. The mesh makes both r 25.387, and v2 reads both rings' bore off
  the one callout. Filed as row 2 of
  `ISSUE_20261202_small_findings_of_the_december_2_rulings.md`. The Ø 51.99 at
  the bore's far end is not a ring groove.

## Why NAS1153E14D had no mesh

It is in the STEP. Every `assembly_extract_*` run in
`C:\workspace\rotorkit\data\runs\` lists it among the file's 1509 products:
three instances, named `NAS1153E13D.2`, one in each mount's collector. But a
run tessellates only the products in its `requested` list, and no run has
requested NAS1153E14D. The same goes for NAS6304U10D and NAS8703DU8. Nothing
dropped them, and no mesh was hand-built. Filed as
`ISSUE_20261202_three_fasteners_jeff_named_have_no_mesh_because_no_extraction_run_asked_for_them.md`,
with the occurrence of each to pick.

## For the hub-chain handoff: the two blade-root sheets

**211395-007-A** (ROOT FITTING, INBOARD, BLADE, PROPELLER; one sheet, A2,
released 28/MAY/2025, stamped PRELIMINARY 05/28/2025, CRITICAL PART; run
`20261202_164248_211395-007-A`). Units mm. Title block: X ±1, X.X ±0.25,
X.XX ±0.10, X.XXX ±0.050.

- **Datum A:** the face carrying `▱ 0.025` (FRONT view, under the Ø 73.98).
- **Datum B:** the pitch arm seat, `Ø 64.000 -0.025/-0.051` with `⊥ Ø0.01 A`.
- FRONT: `21.500 ±0.035`, `19.750 ±0.035`, `Ra 0.8` on B, `Ø 61.784 ±0.075`,
  `CC Ø 64.984 ±0.010`, `Ø 73.98 ±0.10` with `⌖ Ø0.10Ⓜ B`.
- SECTION A-A: `Ø 57.000 ±0.075 CC` with `⌖ Ø0.10Ⓜ B`.
- **DETAIL B (8:1), the fillet, verbatim:** `CC ⌓ 0.05 | B | A`, `⌓ 0.04 | B`,
  `CC ⌓ 0.03 | J↔K`, `Ra 0.2`, `(R 5.31)`, `R 2.50 ±0.15`. Also on the
  profile: `⌓ 0.2 A B L↔M`, `⌓ 0.2 A B K↔L`, `⌓ 0.3 A B M↔N`, and a `9.00` in
  blue between K and J.
- Note 6: "ALL VIEWS CONTAINING UNSPECIFIED FEATURES SHALL BE CONTROLLED BY
  ASSOCIATED 3D DEFINITION 211395-007." It has no general profile note.

**213399-016-A** (OUTBOARD FITTING, BLADE, PROPELLER; one sheet, A3, released
12/JUN/2025; run `20261202_164338_213399-016-A`). Same title-block tolerances.

- **Datum B:** the bearing seat, `Ø 82.515 ±0.010` CF with `⊥ Ø0.025 A`,
  `0.8` finish.
- **Datum A:** the fitting's end face (DETAIL B).
- DETAIL B: `15.73 ±0.20`, `29.20 ±0.07`, `4.80 ±0.15`, `10.80 ±0.03`,
  `1.791 ±0.063`, `2X R 0.25 MAX`, `Ø 77.60 ±0.05` with `⌖ Ø0.10Ⓜ B`,
  `Ø 80.01 ±0.15` with `⌖ Ø0.10Ⓛ B`; the M↔N span carries the DLC notes 8 and 9.
  SECTION A-A: `(40)`.
- Note 5 makes model 213399-016 the definition. **Note 7 is `⌓0.25 UNLESS
  OTHERWISE SPECIFIED`.**

**What is in the model for the hub chain.** `blade_root_inboard_bearing_race`
is located by `blade_root_boss_to_inboard_bearing_race`: ±0.02 radial about
zero, inferred from the ⌓ 0.04 B. The derivation is on the row. The 64.984 is
on the node's note and is not a term, as Jeff said.
`blade_root_outboard_bearing_seat` carries Ø 82.515 ±0.010, and its edge to
the boss is **open on purpose**. 216332's ⌖ Ø0.08 A B on that land is already
cited from `hub_blade1_root_bearing_bore` (`blade_root_bearing_to_pitch_arm_boss`),
and citing it twice would count it twice. Which edge keeps it is yours to say
when you split that node into the two supports
(`ISSUE_20261202_small_findings_of_the_december_2_rulings.md`, row 1). Neither
seat is bound.

## Decisions not in the handoff (each reversible)

- **The ruling's citation.** A ruled value is `kind: "assumed"`,
  `confidence: "ruled"`. `document` is the forge note. `callout` is null,
  because it means the text as it reads on a sheet. Jeff's words lead the
  `note`. `no_drawing_governs` is off: all eighteen sit on standard parts,
  which have no `drawing`, and `tests/test_general_note_band.py` holds that
  field to drawn parts. The first try put
  his words in `callout`. Then `tests/test_zone_rules.py`'s real-callout pin
  needed three entries the reader cannot read, so I moved them. `assumed`
  rather than a new kind: his own words are "we should assume". The topology's
  `assumed` refusal already demands a `no_drawing_governs`, and a new kind
  would have been a second vocabulary change for one fact.
- **`ruled` ranks between `inferred` and `untraced`.** It is added to
  `CONFIDENCES`, ranked in `CONFIDENCE_ORDER`, generated into
  `vocab.gen.js`, and given an SOP row and section ("A ruling", Step 5c). The
  topology gap list no longer calls a ruled zero "no tolerance recorded".
- **Two lines under `apps/`, which was fenced.** `VA.CONFIDENCE_LABEL` gains
  `ruled: "ruled"` and `VA.CONFIDENCE_WORDS` gains its legend words. Both
  tables are keyed by the generated vocabulary and throw on load without the
  word, so the handoff's "add it as the generated vocabulary" required them. There is no CSS for `.conf--ruled`, so the chip takes the plain
  chip style.
- **Ruling 6 on the whole class.** The handoff named seven rows. Jeff's words
  ("without numbers we should assume zero eccentricity") are about every race,
  so the five other rows of the same three shapes got it too (12 in all). The
  pitch link's upper races and the face rows the study does not read are
  among them.
- **The two clocking bolts are one part,** `clocking_bolts_nas6304u10d`. The
  holes they pass through are one 2X node on each side, and the fit rule's
  `fastener_pattern` fits a pattern of pins to a pattern of holes. Two parts
  would have needed four fits and a pattern node no part owns. As a result,
  the arm meets the blade root by seat and pilot (a shape the reduction knows),
  and the pattern runs through the bolts. `tests/test_zone_rules.py` now says so.
- **The ruled rows enter the study as zero-width terms.** The handoff did not
  say. The study's own note is "a band cited on any of them enters as its own
  term", and a ruled zero is a band.
- **Four route rows added** for the screw and the clocking bolts, which now
  stand on two routes: 41 to 45 contributors.
- **The 214936-002's fit is `pin_in_bore`.** It is a plain bushing at the top
  assembly, and neither 215198-A nor 215175-A has a press-fit note for it. Its
  drawing would settle it (`ISSUE_20261202_the_214936_002_countersunk_bushings_drawing_is_in_neither_inbox.md`).
- **The other cheek's bore** is 215198-A's `Ø 9.000 +0.015/0.000 ⌖ Ø0.03 C`
  (DETAIL B, zone C8). C is the sealed bushing's Ø 12.290 bore, so
  `tan_link_mount_bore_to_far_cheek_bore` is ±0.015.
- **The two drawings are cited where they sit,** in drawing-checker's inbox,
  with that day's eager runs, as 215071-C and 216332 are. They were not copied
  into `data/inbox/drawings/`.

## Surprises

- `fitz.Matrix(z)` with one number is a **rotation** of z degrees, not a zoom.
  The spec library README's recipe says `Matrix(2.2)`. Use `Matrix(z, z)`. My
  first renders were 1:1 and turned by a degree or two.
- NAS8702-8716.pdf is born-digital (Accuris, printed 12/03/2026 00:01 UTC), so
  its text layer is the drawing's. The other two standards are photocopies.
- 211395-007's dimensions come out of the text layer letter-spaced
  ("6 4 . 0 0 0 - 0 . 0 2 5"), as 213668-002's do.

## Page check

`tests/debug_december_2_rulings_20261202.mjs` (hand-run, takes the browser
slot) serves this tree's `apps/` over a scratch data root,
`C:\workspace\tolstack\data\scratch\dec2\data`, which every builder rebuilt from
this branch. The shared projection was not rebuilt. Shots are in
`docs/sessions/lessons/shots/the_december_2_rulings_are_entered/`.

## Verification record

(filled in below when the runs finish)
