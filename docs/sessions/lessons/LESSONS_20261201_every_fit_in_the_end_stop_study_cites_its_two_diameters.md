# Lessons — every_fit_in_the_end_stop_study_cites_its_two_diameters (2026-12-01/02)

Scope row S11 (`docs/SCOPE_end_stop_feature_solver.md`). The fit rule (S5)
reads a fit's clearance as bore max minus pin min off its two ends. This
handoff puts those two diameters on the model, cited, or names why one is
missing. The rows that wait on Jeff are in
`RULINGS_20261202_end_stop_values.md`.

## The decision that shaped everything: where a feature's own size lives

Nothing in the topology held a feature's own size. A structural edge joins
two *different* nodes (`Edge.__post_init__` refuses from == to), and
`Node.from_dict` silently drops keys it does not know. `tolerance_stack/` and
`apps/` were both fenced from this handoff. I asked Jeff in-session and he
chose the **node `size` field**:

- A node a fit ends on carries `size`. It is Dimension-shaped (`id`
  `<node>_diameter`, `nominal`/`min`/`max`, `source_ref`), plus
  `library: {subject, field}` when a spec-library value is the source.
- Otherwise the node carries `size_gap`, the reason no size is cited.
- The topology's last note says the same.

The cost, accepted: the loader, the projection and the grid do not see these
keys yet. The 29 cited diameters open no crop on the page, and the grid's
count moved only by the one edge I also valued. Filed as
`docs/issues/ISSUE_20261201_a_features_own_size_is_on_the_node_and_no_loader_carries_it.md`
(high). The test reads the raw file.

## The 35 rows, before and after

"Before" is the model at `023ce104`, "after" is this branch. The v2 study's
own row texts are static in `kinematic_study_*.json` (fenced), so four rows
the model already valued still print a gap in the study.

| row | interface or part | before | after | source (document, page or sheet) |
|---|---|---|---|---|
| `pitch_link_lower_outer_race_od_to_centre` | structural | open (sheet prints D only) | same, ruling 6 | RBC p21 |
| `pitch_link_lower_outer_race_press_fit` | press_fit | gap | 2/2 diameters cited, swage note | RBC p21; 213861-002 sh1; 213862-002-A note 2 |
| `pitch_link_upper_outer_race_press_fit` | press_fit | gap | 2/2 diameters cited, swage note | RBC p21; 213861-002 sh1; 213862-002-A note 2 |
| `pitch_link_upper_outer_race_od_to_centre` | structural | open | same, ruling 6 | RBC p21 |
| `blade_root_boss_in_pitch_arm_bore` | pin_in_bore | gap | 1/2 cited, boss a gap (ruling 1) | 215071-C sh2 |
| `pitch_arm_bore_to_clocking_holes` | structural | valued | valued (left, as told) | 215071-C sh2 |
| `pitch_arm_clocking_fastener_clearance` | fastener_pattern | gap | both holes cited; fasteners not a node | 216332 sh4; 215071-C sh2 |
| `pitch_arm_bolt_in_link_bore` | pin_in_bore | gap | 1/2 cited, shank a gap (NAS8703) | 215071-C sh2 |
| `pitch_arm_bolt_shank_link_bore_to_race` | structural | gap | gap (NAS8703) | — |
| `pitch_link_lower_inner_race_on_bolt` | pin_in_bore | gap | 1/2 cited, shank a gap (NAS8703) | RBC p21 |
| `pitch_link_lower_inner_race_bore_to_ball` | structural | open | same, ruling 6 | RBC p21 |
| `pitch_link_lower_ball_joint` | spherical | gap | cited absence: no radial play | RBC p21, event 0012 |
| `pitch_link_flanged_bushing_press_fit` | press_fit | gap | 2/2 cited; 215177-A note 3 (ruling 4) | JB_NAS77 p1; 215735-A sh2 |
| `pitch_link_flanged_bushing_wall` | structural | open | cited absence `od_to_bore_concentricity` (ruling 7) | JB_NAS77 p1 |
| `pitch_link_bolt_in_flanged_bushing` | pin_in_bore | gap | **2/2 cited** | NAS6403 Rev 4 sh1; JB_NAS77 p1 |
| `pitch_link_upper_inner_race_on_bolt` | pin_in_bore | gap | **2/2 cited** | NAS6403 Rev 4 sh1; RBC p21 |
| `pitch_link_upper_ball_joint` | spherical | gap | cited absence | RBC p21 |
| `tan_link_lower_outer_race_od_to_centre` | structural | open | same, ruling 6 | RBC p21 |
| `tan_link_lower_outer_race_press_fit` | press_fit | gap | 2/2 cited, swage note | RBC p21; 213863-004-A sh1; 212956-005-A note 2 |
| `tan_link_upper_outer_race_press_fit` | press_fit | gap | 2/2 cited, swage note | RBC p22; 213863-004-A sh1; 212956-005-A note 2 |
| `tan_link_upper_outer_race_od_to_centre` | structural | open | same, ruling 6 | RBC p22 |
| `tan_link_mount_sealed_bushing_press_fit` | press_fit | gap | **2/2 cited, interference 0.005 to 0.055**; 215175-A note 3 | 214723-002 sh1; 215198-A sh2 |
| `tan_link_mount_sealed_bushing_wall` | structural | valued | valued | 214723-002 sh1 |
| `tan_link_lower_inner_race_on_mount` | pin_in_bore | gap | both bores cited; the screw is not modelled (ruling 2) | 214723-002 sh1; RBC p21 |
| `tan_link_lower_inner_race_bore_to_ball` | structural | open | same, ruling 6 | RBC p21 |
| `tan_link_lower_ball_joint` | spherical | gap | cited absence | RBC p21 |
| `tan_link_flanged_bushing_press_fit` | press_fit | gap | 2/2 cited; 215177-A note 3 (ruling 4) | JB_NAS77 p1; 215735-A sh2 |
| `tan_link_flanged_bushing_wall` | structural | open | cited absence (ruling 7) | JB_NAS77 p1 |
| `tan_link_bolt_in_flanged_bushing` | pin_in_bore | gap | **2/2 cited** | NAS6403 Rev 4 sh1; JB_NAS77 p1 |
| `tan_link_upper_inner_race_on_bolt` | pin_in_bore | gap | **2/2 cited** | NAS6403 Rev 4 sh1; RBC p22 |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | structural | valued (a squareness, as an offset) | valued, left as what it is | 215735-A sh2 |
| `tan_link_flanged_bushing_flange_thickness` | structural | valued | valued | JB_NAS77 p1 |
| `tan_link_upper_inner_race_face_to_ball` | structural | open | same, ruling 6 | RBC p22 |
| `tan_link_upper_ball_joint` | spherical | gap | cited absence | RBC p22 |
| `pitch_plate_slide_bushings_to_piston_body` | cylindrical_slide | open | untouched (its own high issue) | Trelleborg |

Counts. Of the 16 clearance and press fits, 13 have both diameters cited and
3 have one cited and one gap. The four ball joints are cited absences.
Rows the handoff asked about fall in three groups:

- Valued: 4 rows, unchanged.
- Cited absence or open, each with what its sheet gives: 7 ball-centre or
  face rows, 2 walls, 4 ball joints and the slide.
- Gaps: the NAS8703 shank and the blade-root boss.

## The counts the DoD asks for

- The **v2 study's valued rows**: 6 of 41 before, **6 of 41 after**. This is
  read off the rebuilt `kinematic_studies.json` (`contributor_count` 41,
  35 edge gap rows). It was expected not to move.
- The **model grid's valued dimensions**: 44 of 88 before, **45 of 88
  after**. The one is `pitch_link_lower_inner_race_width`, MS14101-3's W.
  213862-002-A's parts list now names the part (item 2, MS14101-3, qty 2,
  both eyes). The 29 diameters on nodes are not grid rows; see the decision
  above.

## What each sheet did not print

- **RBC catalogue, pp. 21 and 22:** no radial play, clearance or looseness
  for MS14101/MS14103. It prints a no-load breakaway torque (.25-5 in.-lbs.
  standard) instead. Page 22's "K" cell reads "0.05" where page 21 reads
  "0-0.5". Spec event 0012 records both torques and the absence.
- **216332 sheet 4, DETAIL A:** no size on the blade-root boss (datum B).
- **NAS77 (JB_NAS77.pdf):** no concentricity between B and D. This was
  already in event 0008.
- **215177-A:** a press-fit note, but no interference. NAS77A3-015A's D in
  215735-A's bore runs from 0.015 tight to 0.013 loose.
- **213862-002-A / 212956-005-A:** no fit band for the swaged races. Their
  bands run 0.006 tight to 0.019 loose, which is RBC p17's recommended
  self-lubricating housing fit (0.005 tight to 0.020 loose mm).
- **215175-A:** no dimension on the screw through the mount end. The
  NAS1153E14D comes from the STEP collector only.
- NAS8703 and AS81820 are not in the inbox.

## Whole-sheet crops on the end-stop model's other rows

From the rebuilt `crops.json`, `located_by: sheet_full`:

| edge | document | disposition |
|---|---|---|
| `tan_link_mount_sealed_bushing_flange_thickness` | 214723-002-A p1 | **fixed**: `zone: H11` added; the crop is now the flange, 6% of the page (shot `02`). This was F7 of `ISSUE_20261201_small_findings_of_the_v2_grid_and_pane_walk.md` |
| `tan_link_mount_overall_height` | 215198-A p1 | filed |
| `gas_spring_mount_datum_a_to_end_stop` | 213668-002 A.1 p1 | filed |
| `piston_head_lower_face_flatness` | 214699-002-A p1 | filed |
| `piston_head_upper_thickness` | 214698-002-A p1 | filed |

The four filed rows are the same mechanism (no zone, and the callout text
is not unique). They are `V2_TAKEN_FROM_V1`, though, so the fix has to land
in v1 too, and v1 was fenced. They are in one issue,
`ISSUE_20261202_four_v2_rows_shared_with_v1_crop_the_whole_sheet.md`. The
spec rows' declared regions (36 to 63% of a catalogue page) are a separate
design and were left alone.

## Surprises

- **The handoff's "not yet read" was stale.** NAS6403 (events 0001 and
  0007), NAS77 (0008) and RBC (0006 and 0009) were all already in the spec
  library, and so were the bore, OD and shank values. Every edge note that
  said "not read into the spec library yet" was rewritten.
- **213862-002-A closes the repo's "loudest placeholder".** It shows MS14101-3
  in both pitch-link eyes. `hardware_entries.json` is updated (with its
  PROVENANCE row). v1 and the worksheet still say "placeholder":
  `ISSUE_20261202_213862_002_a_names_the_pitch_link_bearing_and_v1_and_the_worksheet_still_call_it_a_placeholder.md`.
- **Adding names to a document already read.** A `full` event restates the
  whole document and drops 0009's displaced H and W from the fold. Event 0012
  is therefore a `correction` that only adds names, and its `reason` says so.
  If the spec library grows an `addition` mode, 0012 is the first case.
- The 214723-002 OD in the mount bore is Ø 12.320 ±0.015, datum B. The
  Ø 12.25 above it is the groove. I confirmed this on a render.
- `tests/test_topology.py`'s v2 loop requires every unvalued edge's note to
  contain "Value to come" or open with "Open. " (with the edge in a named
  set). Press fits now open "Press fit: " and have their own set.

## Deferred work, filed

- `ISSUE_20261201_a_features_own_size_is_on_the_node_and_no_loader_carries_it.md`
  (loader, projection, grid and crops for `size`).
- `ISSUE_20261202_ten_v2_fits_outside_the_blade_pitch_study_have_no_sizes_on_their_ends.md`.
- `ISSUE_20261202_four_v2_rows_shared_with_v1_crop_the_whole_sheet.md`.
- `ISSUE_20261202_213862_002_a_names_the_pitch_link_bearing_and_v1_and_the_worksheet_still_call_it_a_placeholder.md`.
- Already filed, not refiled: NAS8703 acquisition; the five pitch-arm
  questions (NAS6304U10D identity); the bushing tipping band.

## Page check

`tests/debug_fit_diameters_20261202.mjs` (hand-run, takes the browser slot)
was run against the rebuilt projection, on the v2 model's grid at 1536 wide:

- `01_lower_race_width.png`: the row opens to RBC p21's table with the -03
  row boxed.
- `02_sealed_bushing_flange.png`: the row opens to zone H11 with the 1.58.
- `03_bolt_in_flanged_bushing_fit.png`: a fit row's Preview reads its new
  note, with no crop (a gap row has none).

The page's "data is older than the code" banner is the feature-identity
projection. A sibling handoff
(`a_bound_feature_has_a_frame_a_footprint_and_a_length`) built it from a tree
this one does not contain, the builder refused to overwrite it, and I left
it, since this branch changes no binding.

## Verification record

| what | where | result |
|---|---|---|
| default pytest (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`) | worktree, at `4bee2828` | **2732 passed, 1 failed, 1 skipped, 4 deselected**, 544 s, inside budget, ledger row recorded. The failure is `test_viewer_js_suite_is_green`, the known worktree red; that tier ran below instead. The skip is `test_fit_bound_features.py:433` (the re-extraction is not installed). The first full run, before two fixes, also failed `test_the_v2_edges_read_off_their_sheets_carry_the_printed_callout_by_value` (the zone H11 pin) and `test_this_branch_amended_the_row_of_every_imported_file_it_changed` (PROVENANCE row 74). Both are fixed |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | worktree, against this branch's projection | 622/622 |
| `node apps/annotate/run_tests.cjs --repo C:/workspace/tolstack` | same | 335/335 |
| projections | from this worktree, `--data-root C:/workspace/tolstack/data` | rebuilt: topology, results, part names, crops and kinematic (2 of 2 studies). Feature identity was **refused** (a sibling's newer tree) and fits and contact suggestions were not rerun; this branch changes neither's inputs |
| browser tier and witness | not run | this branch adds no browser suite and no guard; the probe above is hand-run |
