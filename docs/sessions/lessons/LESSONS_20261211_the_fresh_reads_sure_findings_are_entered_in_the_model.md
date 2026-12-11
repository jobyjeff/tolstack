# LESSONS 2026-12-11 — the_fresh_reads_sure_findings_are_entered_in_the_model

The six sure findings of the 2026-12-10 fresh read (F5, F6, F7, F9, F13, F14)
are now in `topology_vpa_end_stop_v2.json`. v1 changed on two edges only: F13,
and F14's row 7.

## The study's totals, before and after

Both were built from this branch into `data/scratch/fresh1211/data` (before:
`35ae60f5`, after: `feb140bc`). Figures are in degrees.

| stop | first cut WC / RSS / margin | composed WC / RSS / margin |
|---|---|---|
| −7 before | ±2.866 / ±1.064 / −0.874 | ±2.817 / ±1.059 / −0.825 |
| −7 after  | ±2.937 / ±1.069 / −0.945 | ±2.888 / ±1.064 / −0.896 |
| +72 before | ±1.173 / ±0.342 / +0.828 | ±1.300 / ±0.358 / +0.701 |
| +72 after  | ±1.242 / ±0.358 / +0.758 | ±1.369 / ±0.373 / +0.632 |

The range between the stops moved from 1.956 / 0.988 to 1.957 / 0.988. v1's
numbers did not move.

## Rows whose figure or kind moved

- **`pitch_link_length`**: the band went from ±0.03 (untraced, workbook B31) to
  ±0.075 (traced, 213861-002). The first-cut and composed term went
  0.0472 → 0.1181 at −7 and 0.0463 → 0.1157 at +72. This one row is the whole
  change in the totals.
- **`piston_head_lower_face_flatness`** (row 8): the band is unchanged. The
  feature layer reads the callout, though. `⏥` gave rule `flatness`, a normal
  shift; `∥ … A` gives rule `face_orientation` from datum A, a tilt. The
  composed −7 term went 0.0432 → 0.0431, and +72 is unchanged at 0.0312.
  **A citation-only edit can move a composed number** when it changes the
  callout symbol.
- **`tan_link_mount_countersunk_bushing_fit`** (F6) is now `press_fit`. Four
  feature-layer results (`tan_link_lower_inner_race_on_mount`,
  `tan_link_mount_screw_in_sealed_bushing`, `…_shank_sealed_to_race`,
  `…_sealed_bushing_wall`) changed their `held_through` shape from
  `clamped_one_floating` to `clamped`: the countersunk bushing no longer
  floats along the bolt. No figure moved.
- The two straight-bushing fits keep `transition_fit` and are not study rows.

## The Checklist

v2 went from 263 lines and 94 signed to 264 lines and 93 signed. **One line
un-signed:** `edge:tan_link_mount_countersunk_bushing_fit`, which had been
checked by `agent:the_first_body_is_worked_down_the_hit_list`; its `ends`
field changed. Six more lines changed fingerprint, but none of them was
signed: `pitch_link_length`, `tan_link_race_bores`,
`piston_body_id_datum_to_flange`, `_to_fasteners`, `_to_head_boss` and
`piston_head_lower_face_flatness`. There is one new unsigned line,
`edge:gas_spring_mount_bushing_bore_to_boss`. `gas_spring_mount_boss_to_seat`
stays checked, because only its notes changed and notes are not in the
fingerprint.

## Issues

- Resolved: `ISSUE_20261210_note_8_makes_three_v2_bushings_press_fits.md`,
  `…_the_piston_bodys_re_root_on_its_own_datums_has_no_owner.md`,
  `…_213668s_boss_position_is_read_as_squareness_to_the_seat.md`,
  `…_v1_still_says_the_pitch_plate_rides_on_the_spindle.md`,
  `…_small_findings_of_the_fresh_model_read.md`, and
  `ISSUE_20261123_two_of_the_ten_v1_citations_v2_took_are_untraced_workbook_bands_not_drawings.md`
  (its strategy disposition said "close when F5 lands").
- Addendum, left open: `ISSUE_20261123_the_v2_blade_pitch_study_leaves_out_…`
  (item 1 is entered; items 3, 4 and the wall remain), and
  `ISSUE_20261201_the_lower_heads_flatness_edge_cites_datum_a_…` (v2 is
  entered; v1's half remains because v1 is frozen).

## Decisions the handoff did not make

- **F5 "make it a `dimension_ref`" is not possible in this tree.** A
  topology `dimension_ref` names a *stack file* element, not another edge
  (`load_topology`). A kinematic contributor's band must also sit about 0.0,
  and `pitch_link_race_bores` sits about 106.0. So `pitch_link_length` carries
  its own copy of the race bores' `source_ref` with the band about zero.
  `test_each_links_length_and_its_race_bores_state_one_callout` pairs the two
  statements for both links, by half-width, document, revision, sheet,
  confidence and export sha.
- **`tan_link_length` keeps v1's statement.** It is still in `TEN_COPIED`, so
  re-spelling it would mean editing v1. It gained an edge-level note naming
  `tan_link_race_bores`, and the pairing test covers it.
- **Row 8 went into v2 only.** The handoff froze v1 apart from F13 and row 7,
  so the edge left `TEN_COPIED` for `TEN_COPIED_THEN_RECITED`. That list pins
  the same edge, the same band and a different callout.
- **Row 9 is an edge-level note.** The dimension v1 shares is untouched.
- **Row 11 reverses `tan_link_race_bores`** to run from datum B, the plate-end
  bore (Ø 15.876). The band is symmetric, and nothing reads its direction.
- **F7 has a v1 constraint.** `piston_body_id_datum_to_od` is a v1-shared id,
  so its ends stay fixed. It already relates the bore to B with one callout.
  `_to_flange` now starts at A, and `_to_fasteners` and `_to_head_boss` start
  at B, each with its own cited band. The ids still say `id_datum`, because
  ids are join keys.
- **F13 is a note only.** The kind and the `cylindrical_slide` word stay, per
  `ISSUE_20261107`.
- **Siblings of the same class were fixed in the same change.** Four more v2
  notes still said a drawing was "in neither inbox" or "not in
  data/inbox/drawings/" after it had arrived: the 212475-003 part note, the
  inboard ball ruling's source note, and the two
  `*_bolt_in_straight_bushing` notes (214820-002). The
  `gas_spring_mount_bushing_bore` node note repeated row 6's "far groove
  undimensioned" and was fixed with it.
- The kinematic study's `pitch_link_length` contributor note was stale, and
  was updated in place.

## Surprises

- `212475-003-B.pdf` arrived on 2026-12-09 and is already cited on
  `blade_inboard_bearing_outer_race_od`. The fresh read's row 10 said only
  "the ball diameter is in hand", but the raceway is in hand as well.
- The viewer tier's `[real]` worksheet checks need `docs/` inside the
  `--repo` root. Without it, five checks are red with "worksheet must be
  readable". I copied the worktree's `docs/` into the scratch root.
- The shots show "Data is older than the latest code". The contact-suggestions
  projection was not rebuilt here: it takes about 20 minutes and is display
  only. Its copy came from the main checkout's master build.
- `apps/viewer/tests.js` pins v2's figures too ("v2's blade-pitch study is
  listed under v2…"). Its witness was re-run with `--only` and is WITNESSED.

## Shots

`shots/the_fresh_reads_sure_findings_are_entered_in_the_model/`:
`pitch_link_length.png` and `pitch_link_length_tall.png` (traced, the
213861-002 crop with ⌖ Ø0.15 B); `kinematic_totals_tall.png` (±1.242 /
±2.937 first cut, ±1.369 / ±2.888 composed); `countersunk_press_fit.png` (the
"press fit" chip and note 8 quoted).

## Scratch

`C:/workspace/tolstack/data/scratch/fresh1211/` (gitignored) holds `before/`,
`data/`, the copied `docs/`, `tools/build.sh` and `tools/shots.mjs`. It is safe
to delete after the review.

## Test record

- **Default tier**, worktree, at `05b8892c` plus the lesson commit:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`
  gave 2 failed, 3267 passed, 24 skipped, 4 deselected, in 1161 s. That is over
  the 10-minute budget, and the measurement is appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - The 2 failed are `test_viewer_js_suite_is_green` and
    `test_annotate_js_suite_is_green`, the worktree reds CLAUDE.md documents.
    The annotate wrapper's two `[real]` checks read the main checkout's
    topologies.json, which was built from another tree.
  - The 24 skipped are `[real]` checks that refuse the main checkout's
    projections, which were not built from this tree: 10 in
    body_propagation (frames), 8 in contact_suggestions, and callout-links
    (no log in the worktree), among others. They did not run here.
- **The first full run** found 8 reds that were mine and are fixed: three
  notes carried ISO dates, there were two model-view counts, two zone-rule
  callout pins, and one body-propagation expectation. After the fix, the
  affected files gave 1762 passed and 14 skipped.
- **Fast node tiers.** `node apps/viewer/run_tests.cjs --repo
  C:/workspace/tolstack/data/scratch/fresh1211` gave 643/643, against
  projections built from this branch. The root needs `docs/` copied in.
  `node apps/annotate/run_tests.cjs` gave 343/343.
- **Witness.** I ran `--only "[real] v2's blade-pitch study is listed under
  v2, …"` once (its guard body changed), and it was WITNESSED in 3m29s. No
  spec's anchor moved. No browser suite changed.

## Re-run 2026-12-11 (review round 1, B1)

- **The blocker.** `test_real_each_stop_row_moves_its_stops_contact_by_the_first_cuts_number`
  still listed `piston_head_lower_face_flatness` in `STOP_ROWS`. That list says a row's
  derived value equals the first cut exactly, because the row is a slab shift.
  After the row 8 re-cite (`∥0.05 A`), zone_rules reads the row as
  `face_orientation`: a tilt across a round footprint of radius 27.442.
  - At −7 the contact ring is at radius 27.392, inside the footprint, so the
    row is first cut × 27.392 / 27.442.
  - At +72 the ring is at the footprint's own radius, so it equals the first cut.
- **The fix.** The row moved to a new `STOP_TILT_ROWS`. It pins the rule, the
  round footprint, radius ≤ footprint, worst case = tilt part, and worst case =
  first cut × min(radius, footprint) / footprint. The docstring says why.
- **Why my first run missed it: a skip is not a pass.** The whole `[real]`
  propagation set skipped in my default-tier run (the "10 skipped in
  body_propagation"), because it reads the main checkout's frames, which were
  built from another tree. My lesson listed the skips but did not re-point
  them. Any change to a v2 callout's symbol can move the feature layer, so
  that run is owed whenever a callout changes.
- **The re-pointed run.** I rebuilt the scratch root from `23557fdb`: every
  builder except identity and contacts. The identity builder refused, exit 3,
  because the root's copy came from the review's newer tree; the binding log
  is not touched by this diff. Then
  `tests/test_body_propagation.py` and `tests/test_zone_rules.py` ran with a
  scratchpad pytest plugin that sets `DATA`/`FRAMES`/`SWEEP` (and `FRAMES` in
  zone_rules) to `data/scratch/fresh1211/data`. Result: **166 passed, 0 skipped**.
