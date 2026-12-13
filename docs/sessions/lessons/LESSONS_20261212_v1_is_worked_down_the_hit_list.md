# LESSONS 2026-12-13 — v1_is_worked_down_the_hit_list

All 178 lines of `vpa_pitch_linkage` (v1) were read against their sources and
signed through `scripts/review_model.py`, with the corrections v1 admits made in
the model in the same session. Plan of record: `docs/PLAN_many_streams.md`,
decision 2 and A2. The procedure was the three v2 bodies' lessons'.

**v1 is all signed: 178 of 178, 1 wrong, 1 with Jeff.** `review_model.py list
--topology vpa_pitch_linkage --state not_checked` prints only its count line:
`178 lines, 178 signed, 1 wrong, 1 need Jeff`. v2 is still fully signed
(271 of 271, 4 need Jeff).

## The rate

| | lines |
|---|---:|
| signed `checked` | 153 |
| signed `corrected` | 23 |
| signed `wrong` | 1 |
| signed `needs_jeff` | 1 (its size was corrected too) |
| **v1, all signed** | **178** |

- **27 minutes of session clock for 178 lines, 6.6 lines a minute.** The list
  was printed at 02:01:00 and the sign-offs were written at 02:28:00. The whole
  model fit the session.
- **Minutes per line: median 0.13, mean 0.17.** They were measured as the v2
  bodies did it. I took a `date` stamp as each pass began and split each pass's
  minutes evenly over the lines it served. The exceptions' extra minutes go on
  top. The allocation sums to 29.6 minutes against 27 on the clock, because the
  before-build ran in the background under the report pass.

| pass | from | min | lines served | min/line |
|---|---|---:|---:|---:|
| list, dump every line, compare with v2's same ids | 02:01:00 | 2.7 | 178 | 0.02 |
| every bound face against fits.json; four faces fitted by hand | 02:03:40 | 2.2 | 37 | 0.06 |
| drawings at their bboxes (text layer), zones by the crop grid | 02:05:50 | 2.2 | 27 | 0.08 |
| NAS6403 rendered, NAS77, RBC, 217755 parts lists, both workbooks | 02:08:00 | 3.0 | 40 | 0.07 |
| notes that say a source is missing, against both inboxes | 02:11:00 | 2.0 | 12 | 0.17 |
| corrections: one script, a span-preserving writer, the pin, 600 tests | 02:13:00 | 5.5 | 24 | 0.23 |
| the sign-off report | 02:18:30 | 6.5 | 178 | 0.04 |
| the corrected crops in the scratch build, dry run, write | 02:25:00 | 3.0 | 178 | 0.02 |

- **The slowest five:**

  | min | line | why |
  |---:|---|---|
  | 1.13 | `feature:pitch_plate_link_attach_bore` | the fit projection refuses its binding ("2 faces disagree"), so its four faces were fitted one by one with `fit_face`: Ø 8.520 and Ø 4.826 on one axis |
  | 1.04 | `edge:pitch_link_length` | three stale "unacquired" sentences; 213861-002's ⌖ Ø0.15 B read and placed beside the workbook's band, which stays |
  | 0.94 | `feature:tan_link_mount_bore` | a size entered, and the binding is the bushing's bore: proposal 0180 is already on v1's feature key |
  | 0.74 | `edge:hub_spindle_to_gas_spring_mount_face` | the only `wrong`: the mount it reaches does not touch the hub |
  | 0.61 | `feature:gas_spring_piston_body_od` | a size and a note saying its drawing is not in the inbox |

- **Corrections: 23 lines signed `corrected`, plus the `needs_jeff` line's size
  (24, 13.5 per hundred lines).**

## Four models' bodies side by side

| | v2 base (12-10) | v2 plate (12-11) | v2 last three (12-12) | v1 (12-13) |
|---|---:|---:|---:|---:|
| lines | 94 | 100 | 71 | 178 |
| session clock, list to last sign-off | 33 min | 17.5 min | 21.2 min | 27 min |
| lines per minute of clock | 2.8 | 5.7 | 3.3 | 6.6 |
| minutes per line, median / mean | 0.23 / 0.41 | 0.11 / 0.20 | 0.19 / 0.32 | 0.13 / 0.17 |
| corrections per hundred lines | 5.3 | 16 | 5.6 | 13.5 |
| `needs_jeff` lines | 2 | 0 | 3 | 1 |

- **v1 read fastest because 100 of its 178 lines carry no value.** On every one
  of those 100 lines, all three value questions are `does_not_apply`, and the
  evidence states why: a plane, a centre, a placeholder, a derived gap, or no
  drawing in hand. The 78 valued lines cost about what v2's did.
- **The corrections were batched, as the plate's were.** There was one script
  for 24 objects and one test pin. Its cost was the file's hand formatting
  (below), not the edits themselves.

> **Correction, 2026-12-13 (review).** Two counts here, re-derived from the
> topology diff and events 0283–0460. **111** lines, not 100, answer all three
> value questions `does_not_apply`. The 100 carry no value. The other 11 carry
> an `assumed`, `untraced` placeholder band (for example
> `hub_ring_gear_seat_position`, `pitch_arm_link_joint`), so "a placeholder"
> in the list above belongs to those 11, not to the 100. The script changed
> **25** objects (12 nodes, 13 edges), not 24. The 25th is the note on
> `hub_spindle_to_gas_spring_mount_face`, the line signed `wrong`. Neither count
> changes a verdict or the rate table.

## Corrections, each with its sheet and zone

Every zone below comes from the crop builder's `page_native_grid` and
`zone_cell`, at the bbox read off the text layer. None was written from memory.
The pictures are the lines' own crops, built from this branch into the scratch
root.

**Sizes the sheet prints that the node lacked (11).** Each is copied from v2's
same reading and re-read here. The callout link (`element_id`, `run_id`) is
stripped, so each stays a hand reading on v1.

| node | sheet, zone | size |
|---|---|---|
| `hub_spindle_bore_axis` | 212966-006-A sh 3, H9 | Ø 215.900 0.000/-0.050 |
| `pitch_arm_link_bore` | 215071-C sh 2, E10 | Ø 4.826 ±0.010 |
| `pitch_plate_spindle_bore_axis` | 215735-A sh 1, D8 | Ø 41.040 ±0.025 |
| `gas_spring_mount_bushing_bore` | 213668-002 sh 2, F12 | the rings' bore, Ø 50.77 groove less two walls (inferred) |
| `gas_spring_piston_body_od` | 214700-002-A sh 2, C5 | Ø 47.574 0.000/-0.051 (and its "not in the inbox" note) |
| `pitch_plate_pilot_in_piston_id` | 214700-002-A sh 2, D8 | Ø 41.072 ±0.025 |
| `tan_link_mount_bore` | 215198-A sh 2, C11 | Ø 12.290 ±0.010 |
| `pitch_link_bearing_seat` | RBC p.21, MS14101-3 D | .5625 +.0000/-.0005 in |
| `pitch_link_bearing_bore_axis` | RBC p.21, MS14101-3 B | .1900 +.0000/-.0005 in |
| `tan_link_ms14101_seat` | RBC p.21, MS14101-3 D | .5625 +.0000/-.0005 in |
| `tan_link_ms14103_seat` | RBC p.22, MS14103-3 D | .6250 +.0000/-.0005 in |

![](shots/v1_is_worked_down_the_hit_list/after_sizes_1.png)
![](shots/v1_is_worked_down_the_hit_list/after_sizes_2_and_seat_zone.png)

**Zones (4).** Each citation named no zone (or "B9/C4"), so its crop was the
whole sheet:

- `hub_blade_root_seat_position`: B11 (212966-006-A sheet 4);
- `pitch_plate_tan_link_attach_radius`: C4 (215735-A sheet 2);
- `pitch_plate_flange_to_link_hole`: B9, where it read "B9/C4" (C4 holds the 3X
  callout);
- `gas_spring_mount_position`: G6 (213668-002 sheet 2).

**A wrong callout (1).** `piston_head_lower_face_flatness` cited ⏥0.05, which
214699 puts on datum A, the upper face (the fresh read's F14 row 8). It now
cites the lower face's own ∥0.05 A (B6), with the same band.

![](shots/v1_is_worked_down_the_hit_list/after_zones_and_parallelism.png)

**Notes (9 lines).** None of these has a picture: the sheet facts they name are
in the crops above, or the fact is a file in an inbox.

- `gas_spring_piston_body_od`: said 214700-002 is not in the inbox.
- `pitch_link_length`: three "unacquired" sentences (213861, 213862, 213863).
- `pitch_arm_radius`: 215071-001 "not acquired"; 215071-C E10's basic 50.00 is
  now named.
- `pitch_link_eye`: "awaiting the 213862-002 drawing".
- `gas_spring_mount_position`: 215198 "unacquired".
- `hub_blade_axis_offset`, `hub_spindle_to_gas_spring_mount_face` and
  `hub_spindle_to_tan_link_mount_face`: they pointed at 214373-002, the hub
  assembly, which is in neither inbox. The machined hub's 212966-006-A is in
  hand, and the hub mesh fits its Ø 215.900.
- `tan_link_mount_height`: pointed at sheet 1's 79.00, which is the overall
  height. Sheet 2 B11's ⌖ Ø0.2 A B is the right callout.
- `piston_body_id_datum_to_od`: now names D8's ⌖ Ø0.2 A B.
- `pitch_link_bearing_bore_axis`: said "a node carries no value".
- `gas_spring_mount_hub_face`: said 213668 bolts to the hub. Jeff ruled
  2026-11-10 that it seats on 215175.

## Copied edges

`piston_head_lower_face_flatness` is now v2's dimension exactly, unlinked, so it
moved from `TEN_COPIED_THEN_RECITED` back into `TEN_COPIED`
(`tests/test_kinematic.py`; the tuple it left is now empty). No value or band
changed on any copied edge, so no v2 line was un-signed. The `tan_link_length`
note finding stays as filed: on v1 it is true.

## Needs Jeff (1), and the one wrong

| line | question | issue |
|---|---|---|
| `feature:tan_link_mount_bore` | accept proposal 0180 (Ø 12.29, faces 768/769) or keep the bushing-bore faces? | addendum to `ISSUE_20261210_two_base_body_bindings_wait_on_jeff.md`: 0180 is keyed on v1's feature, so one click answers both models |

`edge:hub_spindle_to_gas_spring_mount_face` is signed `wrong`
(`edge_joins_its_features: no`). It is a structural edge on the hub that ends on
a face of 213668, and 213668 does not touch the hub. Re-ending it is a structure
change, so it is filed with the strategy question below.

## Values v1 keeps although the sheet in hand differs — filed, not changed

v1's numbers are the baseline v2 is compared to (`V2_DIFFERS_FROM_V1` and the
`REAL` pins). So this session changed no edge value and named each one in its
note:

- `pitch_link_length` (±0.03 against the sheet's ±0.075);
- `tan_link_mount_height`;
- `hub_spindle_to_tan_link_mount_face`;
- `piston_body_id_datum_to_od`;
- `pitch_arm_radius`.

They are filed in `ISSUE_20261213_v1_keeps_values_the_sheets_now_in_hand_print_differently.md`
(`audience: strategy`, with a recommendation to keep v1 frozen).

## Figures that moved: none

Both roots are under `C:/workspace/tolstack/data/scratch/v1hl/`. `before/` was
built from the base export (`655fde18`) and `after/` from this branch. Every
number was compared by path:

| projection | numbers | moved |
|---|---:|---:|
| `viewer/kinematic/kinematic_studies.json` | 28,525 | 0 |
| `viewer/results.json` | 2,325 | 0 |
| `feature-geometry/sensitivities.json` | 5,848 | 0 |
| `feature-geometry/frames.json` | 2,390 | 0 |
| `feature-geometry/fits.json` | 16,160 | 0 |
| `viewer/topologies.json` | 8,515 | 1 (v1's hand-reading count 20 → 27), plus 109 new (the sizes) |

The plan's link-4 row ("v1: 0, 20") now reads 0 of 27 drawing-cited values
linked. That row is dated prose, so it was not edited.

The two v1 study pages agree, before and after. Blade pitch at the end stops:
+72 margin +1.217, RSS +1.718; −7 margin −0.363, RSS +0.958. Low-pitch end
stop: margin −0.591241. Each header went from "0 of 39 lines signed" to "39 of
39 lines signed · 1 need Jeff".

![](shots/v1_is_worked_down_the_hit_list/studies_before_after.png)

## The Checklist, served from the scratch root

The counts strip on `?topology=vpa_pitch_linkage` reads **178 lines · 178 signed
· 1 wrong · 1 need Jeff**. The grid's verified column holds 153 checked, 23
corrected, 1 wrong and 1 needs Jeff. There is one shot per body, scrolled to its
first row; v1's grid has no body heading rows.

![](shots/v1_is_worked_down_the_hit_list/checklist_head.png)
`checklist_body_01_base.png` … `checklist_body_13_piston_cover_214958_002.png`
are in the same folder.

## What the questions left unclear

These are appended to
`ISSUE_20261211_the_hit_list_questions_miss_the_same_four_cases_two_bodies_running.md`
rather than filed again:

- an axis bound by two coaxial diameters;
- a node whose bore is two diameters on the sheet;
- 31 `dimension_ref` lines with no crop, filed separately as
  `ISSUE_20261213_a_hit_list_line_on_a_dimension_ref_edge_shows_no_crop.md`;
- a workbook band that the drawing now in hand refutes.

## Gotchas

- **v1's JSON is hand formatted.** Some objects are on one line, so `json.dumps`
  will not round-trip it. I wrote a span writer (scratchpad `spans.py`). It
  re-dumps only the changed node and edge objects, and keeps any dict or list the
  object already wrote on one line. All 178 objects round-trip byte for byte.
- **A size copied from v2 must drop `run_id` as well as `element_id`.** If it
  keeps either one, the loader refuses ("element_id must be ... got None").
- **An unquoted heredoc ate a backticked id** (`` `tan_link_mount_gas_spring_seat` ``
  became empty). It was caught in the diff and fixed with Edit. Quote the
  heredoc (`<<'EOF'`) or use the Write tool.
- **NAS6403 is a scan with no text layer.** Render the grip table; the declared
  crop regions give the rects.
- **No openpyxl in either venv.** A stdlib zip+XML reader dumped the workbook
  cells and formulas.

## Decisions not in the handoff

- **Edge values were not changed**, only named. This is above, and filed.
- **`pitch_plate_link_attach_bore` is `checked`, not `needs_jeff`.** Jeff kept
  both diameters five times, and the axis is right. A question asking him to
  choose a diameter would be a design question, not a click.
- **`under_head_chamfer_washer`'s band is `checked`.** It comes from the
  workbook, as its note and gap 3 say. The SOP calls a parts-list nominal with a
  band from elsewhere `inferred`.

## Verified

- **Default tier, in this worktree, on the final tree (`f0ba9925`):**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rfs -p no:cacheprovider`.
  - The result was 2 failed, 3352 passed, 28 skipped, 5 deselected, in 681 s.
  - The two failures are the documented worktree reds,
    `test_viewer_js_suite_is_green` and `test_annotate_js_suite_is_green`.
  - The 28 skips are `[real]` checks that refuse the main checkout's older
    projections: body_propagation, zone_rules, contact suggestions, the
    callout-link log, and one fixture that is not installed.
  - The run was over budget by 1m21s. Its ledger row is recorded, and the
    measurement is appended to the budget issue.
- **The first full run (693 s) had two more reds, and both were mine.** Two
  notes I wrote carried ISO dates, which
  `tests/test_topology_prose_for_a_reader.py::test_a_rendered_string_carries_no_history`
  bans: a Preview note says what the feature is. Both were fixed, and the file
  then gave 1612 passed together with `test_kinematic` and `test_topology`.
- **The two fast node tiers:**
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/v1hl/after`
    gave **655/655**, with the `[real]` tier armed.
  - `node apps/annotate/run_tests.cjs` gave **344/344**.
- **The Checklist browser suite,** `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/v1hl/after --only "the grid is the checklist"`,
  gave **20/20** in 35 s.
  - The handoff's suite name, "the model's Checklist", matches no suite now.
    The runner lists the suites and runs nothing.
  - The suite reads v2. It signed `feature:hub_spindle_bore_axis` from a
    filtered copy of the served log.
- **Not run (the review's):** the whole browser tier and the witness gate. No
  guard or spec changed.

## Found on arrival

Nothing. The worktree was clean. This session wrote these to the main
checkout's gitignored data:

- sign-off events 0283 to 0460 in `data/inbox/model-review/`, with the served
  log rewritten;
- the scratch roots under `data/scratch/v1hl/`.
