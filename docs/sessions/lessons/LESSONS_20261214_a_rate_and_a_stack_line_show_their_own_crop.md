# Lessons — a_rate_and_a_stack_line_show_their_own_crop (2026-12-14)

A shank-straightness rate and a stack-referenced edge now show the callout they cite. Shots:
`docs/sessions/lessons/shots/a_rate_and_a_stack_line_show_their_own_crop/`
(`rate_far_tab*`, `rate_pitch_link*`, `stack_ref_u2h*`, each a page served from a scratch root built from this branch).

## The regions recorded, and why each match string wins

All through `scripts/record_spec_crop_region.py` (`--preview` of each rect first, 2026-12-14). A citation's text is
`cell | view | callout` (`spec_crop_regions.where_ref_text`), and the longest declared `match` found in it wins.

| Region (sheet) | `match` | Why it wins |
|---|---|---|
| NAS6403 shank straightness (BB) cell of the sheet-1 second table | `row NAS6403, column BB` (22 chars) | The first table's region matches `row NAS6403` (11 chars), which is also in this text; the longer one beats it. The first table's own citations (`row NAS6403, column D Dia / Unplated`) do not contain it. |
| NAS6304/NAS6305 shank straightness (BB) merged cell, NAS6303 sheet 1 | `rows NAS6304 and NAS6305 (one merged cell), column BB` | The sheet has no text layer; with no region it was the whole sheet. |
| NAS8703 shank straightness (Z) cell of TABLE I (continued), NAS8702 sheet 2 | `row NAS8703, column Z` | `.0040` is printed on NAS8702's and NAS8703's Z cells, so only the row picks the cell. |
| NAS1153 shank straightness (Z) cell of TABLE II, NAS1151 sheet 2 | `row NAS1153, column Z` | Same: NAS1151, 1152 and 1153 all print `.0040`. |

Three things that were not in the handoff and were needed:

1. **The old crop lit the wrong cell, not just a cell too many.** The NAS1151 "unique match for `.0040`" was the
   NAS1152 Z cell (y 173-185 pt), because the other two `.0040`s have no text layer. Its sign-off `yes` was right
   only because the whole TABLE II was in view.
2. **A sheet's only region answers every citation on it** (the registry's sole-region rule). NAS6303 sheet 1 had no
   region; the BB cell would have become the crop of the two v2 spans that cite its *first* table
   (`row NAS6304, column D Dia / Unplated`). So that cell is declared too (`NAS6304 unplated D Dia cell of the sheet-1
   first table`), and `tests/test_spec_crop_regions.py` pins it. A new region on a sheet that had none is a decision
   for every citation of that sheet: scan them first.
3. **Page contexts.** A region alone crops a cell with no headers (Jeff's 2026-09-15 complaint), so NAS6303 sheet 1,
   NAS8702 sheet 2 and NAS1151 sheet 2 each got a context (their tables with headers). NAS6403 sheet 1 already had
   one, which stops above the second table; a region outside its context was boxed off the edge of the crop. Rather
   than widen that context (it would reframe the crops of the first table's own six v2 citations) `build_viewer_crops.locate` now widens
   the frame to context + region + 30 pt under it when the region is not inside. Pinned
   (`test_a_region_below_its_context_widens_the_frame_to_take_it_in`); the shipped-registry test that said every
   region is inside its context now says every region is inside its *crop*.

Before and after, the nine spans' `located_by` / region:

```
pitch_arm_clocking_bolt_shank_root_to_arm   sheet_full      -> declared_region NAS6304/NAS6305 ... merged cell
pitch_arm_bolt_shank_near_tab_to_race       sheet_full      -> declared_region NAS8703 ... (Z) cell
pitch_arm_bolt_shank_race_to_far_tab        sheet_full      -> declared_region NAS8703 ... (Z) cell
tan_link_mount_screw_shank_sealed_to_race   callout_text    -> declared_region NAS1153 ... (Z) cell
tan_link_mount_screw_shank_race_to_countersunk callout_text -> declared_region NAS1153 ... (Z) cell
pitch_link_bolt_shank_straight_to_race      declared_region (first table row) -> declared_region NAS6403 ... (BB) cell
pitch_link_bolt_shank_race_to_flanged       same            -> same
tan_link_bolt_shank_straight_to_race        same            -> same
tan_link_bolt_shank_race_to_flanged         same            -> same
```

## The rate edge and the dimension_ref line

- The projection never carried `per_length`. `project_edge` now writes `rate` (the hit list's own `rate_of`, renamed from
  `_rate`), and `crop_key` gives a rate edge `{topology, edge}` when the rate's `source_ref` is croppable. The builder
  already cropped it into `by_topology`; only the key was missing, so the Preview read `noCropReason`.
- The Preview's source chip reads **a rate per length** (hover: the rate, `VA.reviewRateText`) instead of "open — no
  value on record yet". `VA.RATE_SOURCE_LABEL` is one constant in `topology.js`; no vocabulary row (the six value
  sources are Python's and generated).
- `model_review._stack_crop` follows `dimension_ref` to `by_stack[<stack id from the file>][element]` (the stack's own
  `id`, as `crop_key` does). The topology's own crop wins where both exist.
- **v1 lines with a crop: 28 → 54. `dimension_ref` edges: 0 → 26 of 31** (the handoff said 25).

## Re-signed lines (actor `agent:a_rate_and_a_stack_line_show_their_own_crop`; inbox 476 → 506 files, the binding log's digest unchanged)

v2, 0477-0480, `checked` (the lit BB `.0040` of NAS6403, read on the served page): `pitch_link_bolt_shank_straight_to_race`,
`pitch_link_bolt_shank_race_to_flanged`, `tan_link_bolt_shank_straight_to_race`, `tan_link_bolt_shank_race_to_flanged`.
**v2 `wrong`: 4 → 0.** The other five rate lines were signed `yes` "by eye" earlier; I read their new crops (the
NAS6303 merged BB cell, NAS8703's Z, NAS1153's Z), they hold, and a crop is not in a snapshot so they stand.

v1, 0481-0506, all 26 answered `crop_shows_the_callout` (previously `does_not_apply`), other answers carried:

- `yes`, verdict as before (23): `bushing_214820` (the `4.76` boxed), `pitch_link_eye` (kept `corrected`; row -03, W), `flange_bushing_flange_pitch_link`
  and `flange_bushing_flange_tan_link` (NAS77A3 row, F), `pitch_plate_flange` and `pitch_flange_thickness` (`±0.10` of `5X 4.06`),
  `fastener_grip_pitch_link`, `fastener_grip_u2h`…`u10h` (nine, the grip row), `bolt_length_11`, `fastener_grip_13`, `fastener_grip_vpa_out`
  (the grip row through the cited column), `cotter_hole_from_point` (NAS6403 row, M), `spherical_bearing_tan_link` (row -03, W),
  `washer_ms21299c3` and `under_head_chamfer_washer` (balloon 60 / 29 with the parts-list companion row: `.063` = 1.6002 mm).
- **`wrong` (3), reasons in the events and in `ISSUE_20261214_three_jb_nas77_lines_light_the_wrong_row_or_no_note.md`**:
  `flange_bushing_L`, `bushing_chamfer`, `bushing_flange_thickness`. JB_NAS77 sheet 1 declares one region (the NAS77A3 row),
  so every citation on it lights that row; these three cite a figure callout, a note and the NAS77A4 row. v1 `wrong`: 1 → 4.
- Jeff's `needs_jeff` lines (v2: 4, v1: 1) untouched.
- Note: 23 + 3 = 26. Most of the 23 are row-level crops (the cited cell is inside a lit row, not boxed): that is the deferred column-span issue's territory, and I signed them `yes` on that reading.

## How many spec-cited values still crop a row, not a cell

Of 70 spec-cited crops across both models, **49 light a whole row band** (v1 25, v2 24), 11 light a cell (all v2, all this
handoff's), 6 are a unique text hit, **4 are still the whole sheet** (v2). Appended to
`ISSUE_20261210_a_spec_crop_lights_the_whole_row_because_no_cell_region_is_declared.md`.

## Sites

Reached: the edge Preview (model page and kinematic page: one renderer), the hit-list line and its Sign block (crop, via
`_crop`), v2's nine rate spans, v1's 26 stack-ref lines, `crops.json` for four sheets, the two fixtures that mirror the
projection's edge shape (`topology_fixtures.js` and the two-body literal in `tests.js`; a test pairs each against the builder).
**Not reached, filed:** the gap list ("What's missing") and a grid row's sourcing mark still say "no value" for a rate edge
(`ISSUE_20261214_a_rate_edge_reads_no_value_on_the_gap_list_and_the_grid_row.md`, `audience: strategy`: whether a rate is a gap
is a design call); the three JB_NAS77 lines. Absent-input branch: an edge with no `per_length` keeps `rate: null`, and a
rate with an uncroppable citation keeps `crop_key: null` (tested). Externally authored text: the chip's hover is the
rate's words, set as text, not HTML.

## Tools and gotchas

- **Scratch root recipe that worked in ~3 min** (instead of copying 380 MB): `robocopy` `data/projections` into
  `data/scratch/ar/data`, `mklink /J` `inbox` and `meshes` (read-only for the builders; a sign-off written with that
  `--data-root` lands in the main inbox, which is what this handoff needed), a junction `docs` → the worktree's for the
  worksheet `[real]` checks, and `rebuild_projections.ps1 -Skip identity,fits,frames,contacts,sensitivities` (comma list works only when
  the script is run directly in PowerShell, not through `powershell -File`). Don't redirect it with `2>&1`: its stderr
  `note:` lines become a terminating error. A tier then needs the projections whose *inputs* changed rebuilt (here
  topology, crops, model review, kinematic), and nothing else.
- `pytest -n` is refused here (no xdist); the default tier is bare `-q`.
- The handoff's `--only "the model's Checklist"` matches no suite; the one that exists is `the grid is the checklist …`.
- `venv-win` python, not drawing-checker's, runs `review_model.py`; fitz (drawing-checker's venv) renders the sheets. A contact
  sheet of every crop with its highlight boxes drawn on (fitz, 4 per page) is how 26 crops were read in 7 images.

## Left to do

Nothing owned here. Filed: the two issues above, plus an addendum to the default-tier over-budget issue (14m40s).
