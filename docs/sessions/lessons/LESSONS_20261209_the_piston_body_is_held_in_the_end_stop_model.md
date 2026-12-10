# LESSONS 2026-12-09 — the_piston_body_is_held_in_the_end_stop_model

**Short answer.** Both rows are now terms at both stops, on v2's own faces.
Gaps per stop went from 7 to 5. Both rows come out tilt-led, at 1.44 × the first
cut: the top face the band sits on is narrower than the contact ring it tilts.
That reading is the rules' and errs high; it is filed (see "What is still open").

## What holds the piston body, with each citation

v2 already held the body as `seat_pilot_pattern` (`zone_rules.hold_part`). This
handoff gave the holding its citations and gave the body the sheet's own axial
chain.

| holds | node / edge | citation |
|---|---|---|
| seat on the plate (normal shift, both tilts) | `piston_body_plate_flange_seat` | body side: Jeff's binding 0158. Plate side: proposal 0127, `high`, so it stands. Plate side placed by `pitch_plate_pilot_to_piston_flange`, 215735-A ⊥ Ø0.1 A on the Ø 41.040 boss (unchanged) |
| pilot across the axis (two shifts) | `pitch_plate_pilot_in_piston` | **new:** a size on each end. Boss Ø 41.040 ±0.025 (215735-A sh 1, D8, datum B); bore Ø 41.072 ±0.025 (214700-002 sh 2, SECTION A-A). Both re-read off the text layers today. Bore max less boss min is 0.082; at the other extremes it is a 0.018 interference |
| clocking (turn) | `gas_spring_piston_fastener_clocking` | plate side 215735-A ⌖ Ø0.3Ⓜ A B C (unchanged). Body side `piston_body_id_datum_to_fasteners` is still open |
| top face | `piston_body_top_face` (**new** in v2) | v1's id on the same part, so it is keyed to v1. That makes Jeff's binding 0152 (face 1) its binding, and no proposal was needed. Frame: z 215.835, a disk of reach 19.0 |
| flange → top | `piston_body_flange_seat_to_top` (**new**) | 214700-002 A SECTION A-A 113.67, general tolerance X.XX ±0.10 (`inferred`, v1's citation) |
| shoulder → top | `piston_body_shoulder_to_top` (**new** in v2, v1's id and ends) | 214700-002 A SECTION A-A 5.00 ±0.05 (`traced`, v1's citation) |

I rendered SECTION A-A myself (`214700-002-A.pdf` p2) before choosing the
reading.

- **113.67 runs from the flange face (datum A) to the top end face.** The 5.00
  ±0.05 runs from the shoulder to that same top face.
- **Both the top face and the shoulder carry ∥ 0.05 A.** The issue's option (b),
  carrying the top face and its two dimensions, is therefore the sheet's own
  dimensioning. Option (a), going through the bore datum, would have been a
  derivation.
- **The open `piston_body_id_datum_to_head_seat` edge is removed.** It claimed the
  bore places the shoulder ("joining them is a derivation"). Left in, it tied the
  distance rule and moved the top face instead of the shoulder.

**Why the flange edge has a new id.** A shared id must keep v1's ends
(`check_shared_ids`). v1's flange node, `piston_body_plate_flange`, is on the body
alone, while v2's flange is the seat both parts share. So v2's edge is
`piston_body_flange_seat_to_top`, with the same citation. The tests carry the
rename as `V1_TO_V2_STACK_EDGES`.

**The feather chain moved to v2.** It is now
`study_vpa_end_stop_v2_feather_stop_axial_position.json`: v1's five bands on v2's
edges. `test_real_each_v2_stop_stack_folds_to_its_v1_twin` computes both and they
agree. Both stops' axial stacks read it, so no stop chain borrows from v1 any
more.

## The two rows, before and after

Study `vpa_end_stop_v2_blade_pitch_at_the_stops`, `composed.stops[].rows`.

- **Roots:** scratch copies of the main checkout's data under
  `C:/workspace/tolstack/data/scratch/pbh1209/` (gitignored). `before/` was built
  from this branch's base, `a5b34c73`; `after/` from `91f05c42`. Later commits
  touch only tests, docs and comments.
- **Recipe and tools:** `tools/build.sh`. `tools/table.py` prints this table,
  `tools/diff.py` diffs every composed row, and `tools/alldiff.py` diffs every
  edge of the sensitivities projection.
- **Not touched:** nothing was built or served on 8000, and Jeff's `data/` was
  only read.

Cells are shift + tilt = total, in degrees of blade pitch.

| row | before (both stops) | after −7 | after +72 | first cut −7 / +72 |
|---|---|---|---|---|
| flange to top (113.67 ±0.1) | gap `unreached` (v1's `piston_body_flange_to_top`) | 0 + 0.249108 = **0.249108** | 0 + 0.180367 = **0.180367** | 0.1728 / 0.1249 |
| `piston_body_shoulder_to_top` (5.00 ±0.05) | gap `unreached` | 0 + 0.124554 = **0.124554** | 0 + 0.090183 = **0.090183** | 0.0864 / 0.0624 |

**Over 5%, in one line:** the band is a slab on the top face (reach 19.0). The
shoulder carries its tilt to the lower head, whose contact ring (27.39 / 27.44)
is wider, so the tilt reaches 27.4 / 19.0 = 1.44 × the shift. Check:
0.1 / 19 × 27.392 × 1.72789 = 0.24911.

Stop totals (worst-case half / RSS half):

- −7: 2.4212 / 1.0214 → 2.7949 / 1.0587.
- +72: 1.0081 / 0.2952 → 1.2786 / 0.3575.

The composed checks:

- −7 margin −0.430 → −0.803, still `marginal`.
- +72 margin 0.993 → 0.722, still `pass`.

The first cut is unchanged at both stops (same bands). Every other edge of the
54 is unchanged. `alldiff` shows ten keys, all of them these two rows plus the
three feather rows re-keyed from v1 to v2 at identical values.

**This reading errs high.** On the sheet, ∥ 0.05 A holds the shoulder's tilt to
about 0.0011 rad, against the slab's 0.0053, and no edge carries it. Filed:
`ISSUE_20261209_the_piston_body_rows_read_their_tilt_off_the_top_face_and_the_sheets_parallelisms_are_carried_by_no_edge.md`
(audience strategy, recommendation: the face slab-and-orientation intersection).

## The solver fix the rows could not derive without (`body_propagation.py`)

The handoff fenced the solver rules except "a fix the two rows cannot derive
without". Two were needed. Each was measured by turning it off.

1. **`held_downstream`: of a dimension's own part, a path through a part it holds
   does not count.**
   - **The problem.** The heads sit on the shoulder and pilot on the boss. So the
     shoulder was reachable round the top face: boss → head pilot → the head's
     open internal edge → its lower face → the shoulder. `dominated(top)` was
     `{top}`, and the 113.67 moved a face that touches nothing (`locates_no_joint`).
   - **The rule.** It applies to the dimension's own part's nodes only. Other
     parts keep the plain rule.
   - **Why narrowed.** A first version applied it to every node.
     `test_real_the_lug_reaches_the_pitch_links_ball_value_by_value` then failed
     (lever arm 0.68 against the hand value 7.17), because the plate's bushings
     stopped moving as one with their bore.
2. **`held_face_moving_end`: a dimension measured from a face its part is held by
   moves its other end.** It is the structural twin of `fit_moving_end`.
   - **Why it was needed.** Removing the open edge changed graph distances, and
     `piston_head_upper_thickness` flipped its moving end to the seat. It went
     `unresolved_loop`, and −7 lost its 0.4320.
   - **The result.** With the rule, that row is identical to before.
   - **The measurement.** I re-ran the build with the rule patched out: that row,
     and only that row, goes red.

The flange edge was first authored the other way, top → flange seat, so that the
existing "feature holds its own part" rule would carry it. It derived 0.4076 /
0.3048. That reading inverts the whole body about its seat and tilts its outer
cylinder in the guide rings (plate slide levers, 102 mm arm). It books the OD's
`⊥ Ø0.1 A` tilt onto the 113.67 row, so I rejected it for the sheet's direction
plus rule 1.

## Where the decisions did not fit the part

- **The pilot fit reads `no_pin`.** `zone_rules._role` takes the pin from the node
  id. The boss keeps v1's id `pitch_plate_spindle_bore_axis` ("bore"), and the
  body's bore id has no mark. Neither id can be renamed (shared). No row reads the
  fit, so no number is wrong. Filed:
  `ISSUE_20261209_a_fits_pin_is_read_off_its_node_id_and_the_plates_pilot_boss_keeps_v1s_id_which_names_a_bore.md`.
- **Not cited, so still named gaps.**
  - The body's bolt circle from its own side (`piston_body_id_datum_to_fasteners`,
    open: the sheet places the 5X Ø 4.900 from datum B, the OD).
  - The screws themselves: no screw part for this joint is in v2.
  - The shoulder's and top's ∥ 0.05 A (above).
- **No proposal was written.** Every surface the two rows need is bound by Jeff:
  0152 for the top, 0148/0150 for the shoulder, 0158 for the body side of the
  flange seat. The plate side stands on proposal 0127.
- **Three files under `apps/` changed, none of it code that runs.**
  - `apps/viewer/README.md` and a comment in `apps/viewer/views/topology.js`:
    the live node total 190 → 191, which a `[real]` pairing reads.
  - One assertion in `apps/viewer/tests.js`: "a v1 chain's leaf is borrowed" is
    now "a v2 chain's leaf reads v2's own edge", because no chain is borrowed.

## Issues touched

- **Filed:** the two above.
- **Addendum** on `ISSUE_20261123_..._before_they_carry_values.md`: item 5 closed,
  option (b).
- **Addendum** on `ISSUE_20261202_ten_v2_fits_..._sizes_on_their_ends.md`: the
  pilot has its sizes; 9 rows left.
- **Already filed, not refiled:** the pin labels crowding at the body's top and
  bottom pins on the map. That is F1 of
  `ISSUE_20261117_small_findings_of_the_portrait_map_and_joints_walk.md`.

## The map

- **Shots:** `shots/the_piston_body_is_held_in_the_end_stop_model/0_map_full.png`
  (the end-stop model, no page errors) and `1_piston_body_box_and_pins.png`.
- **The piston body's box:** the new top face is drawn inside it. One line runs
  up to the lower-head seat pin and one down to the flange-seat pin on the plate,
  beside the bolt-circle and pilot pins.
- **Banner:** "Data is older than the latest code" because the tree was dirty
  when the shot was taken.
- **Driver:** the 12-03 walk driver, copied to `tools/drive.mjs`, on port 8893
  against the scratch root.

## Gotchas

- **`scripts/build_viewer_crops.py` is part of the viewer tier's stamp.** A
  scratch root without it fails "built from this tree" even when every other
  builder ran. It runs under drawing-checker's venv.
- **Re-point the `[real]` propagation tests at a scratch root** with
  `stop1203/run_real.py`, copied to `tools/run_real.py`. `tools/run_real_nodown.py`
  is the same with `held_downstream` patched out.

## Test record

- **Default tier, twice, in this worktree:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rs`.
  - At `91f05c42`: 4 failed, 3167 passed, 23 skipped, 553 s. Two of the failures
    were count pins this branch then fixed (`test_model_view.py`'s v2 counts,
    `test_topology_projection.py`'s 46 sizes). The other two were the JS-suite
    wrappers.
  - At `ef671ea5`: **2 failed, 3169 passed, 23 skipped**, 2050 s. The two failures
    are `test_viewer_js_suite_is_green` and `test_annotate_js_suite_is_green`,
    red in a worktree by design.
  - The 2050 s spanned Jeff's network switch. Both rows are on the ledger, and the
    over-budget one is filed as
    `ISSUE_20261209_default_tier_ran_34_minutes_once_across_a_network_switch.md`.
  - **Skips (23):** `[real]` frames/sensitivities readers in `test_body_propagation.py`
    and `test_zone_rules.py` (the main checkout's projection is master's,
    `815efeeb`); 8 contact-suggestion checks (same reason); one mesh not
    installed.
- **The skipped `[real]` propagation checks, against the scratch root** built
  from `91f05c42` (`tools/run_real.py`): **16 passed**. That includes the
  rewritten `test_real_each_stop_row_moves_its_stops_contact_by_the_first_cuts_number`
  and the lug's hand-value check.
- **Fast node tiers, in the worktree:** viewer 528/528 (its `[real]` tier skipped:
  worktree); annotate 333/333.
- **The viewer with `--repo` at the scratch root:** 625/630. The 5 failures are
  the worksheet checks, which read `docs/` worksheets the scratch root does not
  carry; the four-rules session saw the same five.
- **Witness runner, once,** with `--repo C:/workspace/tolstack` and three `--only`:
  **3/3 witnessed in 27 s**. No spec anchors on a line this branch changed in an
  older guard.
- **Not run here (the review's):** the whole browser tier, and the witness gate
  `--changed-since`. No browser suite was added or changed.
