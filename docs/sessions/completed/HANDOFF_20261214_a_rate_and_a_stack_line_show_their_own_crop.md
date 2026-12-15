---
priority: med
depends_on: []   # independent of the_blade_chains_new_v2_rows_turn_three_real_checks_red: that one edits the contact pin, the map layout and the study sheet; this one edits the crop regions, model_review._crop and the edge Preview's picture
model: sonnet
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-14 — a_rate_and_a_stack_line_show_their_own_crop: a shank-straightness rate and a stack-referenced edge show the callout they cite

Source: the 2026-12-14 triage sweep (`dispatch/docs/sessions/lessons/LESSONS_20261214_triage_sweep.md`),
from two open issues:
`docs/issues/ISSUE_20261213_a_rate_cell_crops_the_wrong_table_or_the_whole_sheet.md` (med) and
`docs/issues/ISSUE_20261213_a_hit_list_line_on_a_dimension_ref_edge_shows_no_crop.md` (low). Row 2
of `docs/issues/ISSUE_20261213_small_findings_of_the_batch_3_walk.md` is the reader's view of the
first one, and item 4 of "What batch 4 would hold" in `docs/sessions/reviews/REVIEW_20261213_batch_3.md`
names this work. Baseline: trunk at or after `7bf03f1b` (batch 3 merged; every hit-list line of
both models signed, v2 271/271 with 4 `wrong`, v1 178/178). Scope: `docs/spec_library/crop_regions.json`
(through `scripts/record_spec_crop_region.py` only, never hand-edited), `tolerance_stack/model_review.py`
(`_crop`), the edge Preview's picture for a `per_length` edge (`apps/viewer/topology.js` and whatever
builder attaches an edge's crop, `scripts/build_topology_projection.py`'s `crop_key` or
`scripts/build_viewer_crops.py`), their tests and witness specs, and sign-off events through
`scripts/review_model.py` into `C:\workspace\tolstack\data\inbox\model-review\`. Do NOT touch a
topology file, `zone_rules.py`, `body_propagation.py`, the kinematic page or its one-page sheet
(staged handoff `the_blade_chains_new_v2_rows_turn_three_real_checks_red` owns the sheet's fit and
the map layout), any binding or view event, or the drawing-checker repo. The general "declare a
column span on every table" design (`ISSUE_20261210_a_spec_crop_lights_the_whole_row_because_no_cell_region_is_declared.md`,
deferred) is out of scope: record the cells below as regions; do not add a column schema.

## Deliverables

1. **The rate cells are recorded as regions.** Of v2's nine shank-straightness spans, four crop
   the wrong table and three crop the whole sheet:

   | Spans | Cited cell | Crop today |
   |---|---|---|
   | `pitch_link_bolt_shank_{straight_to_race,race_to_flanged}`, `tan_link_bolt_shank_{straight_to_race,race_to_flanged}` | NAS6403-NAS6420 Rev 4 sheet 1, **second** table, row NAS6403, column BB (`.0040`) | the declared region "NAS6403 row of the sheet-1 dimension table", which is the **first** table (C to TD); BB is below it, outside the crop. Signed `wrong` (events 0466-0469) |
   | `pitch_arm_clocking_bolt_shank_root_to_arm` | NAS6303-NAS6320 Rev 4 sheet 1, column BB, rows NAS6304/NAS6305 merged (`.0030`) | whole sheet: no text layer, no region |
   | `pitch_arm_bolt_shank_{near_tab_to_race,race_to_far_tab}` | NAS8702-8716 sheet 2, row NAS8703, column Z (`.0040`) | whole sheet: `.0040` matches in many places, no region |
   | `tan_link_mount_screw_shank_*` (2) | NAS1151-NAS1158 sheet 2, row NAS1153, column Z | "unique match" on `.0040`, but the NAS1151/1152/1153 Z cells all print `.0040`; the crop shows all of TABLE II |

   With `scripts/record_spec_crop_region.py` (run it from drawing-checker's venv, `--data-root
   C:\workspace\tolstack\data`, `--preview` first and look at each render), record one region per
   cited cell. The longest `--match` wins (`tolerance_stack/spec_crop_regions.py`), so a region
   matching the citation's full cell text (for example `row NAS6403, column BB`) beats the first
   table's `row NAS6403`. Rebuild the crops and print, for all nine spans, the crop's
   `located_by` and its region label before and after.
2. **A rate edge's Preview shows its rate's crop.** Today the Preview of a `per_length` edge shows
   no picture and reads "open — no value on record yet", while its Sign block asks "The picture
   shows that table cell". The topology projection attaches only a `dimension` edge's crop, and
   the Preview reads the edge's value, not its rate. Attach the rate citation's crop to the edge
   and show it where a dimension's crop would be; the state words say the edge carries a rate
   (`VA.reviewRateText` already words one), not that it has no value. Sites: the edge Preview on
   the model page and on the kinematic study page (same Preview), the Sign block's question
   (unchanged words, now with a picture under it). Fixture:
   `?topology=vpa_end_stop_v2&edge=pitch_arm_bolt_shank_race_to_far_tab` and
   `&edge=pitch_link_bolt_shank_straight_to_race`.
3. **A `dimension_ref` line reads its stack's crop.** `model_review._crop` reads only
   `crops.json`'s `by_topology` / `by_topology_node`, but `scripts/build_viewer_crops.py` files a
   `dimension_ref` edge's crop under `by_stack/<stack>/<element>`. v1 has 31 such edges; 25 have
   a resolved stack crop. Make `_crop` follow `dimension_ref` to the stack's crop, the way
   `scripts/build_topology_projection.py`'s `crop_key` already does. Reproduce first:
   `python scripts/review_model.py show --topology vpa_pitch_linkage --line edge:fastener_grip_u2h`
   prints no crop, while `crops.json` has `by_stack.rotor_fastener_length.fastener_grip_u2h`
   resolved (`declared_region`).
4. **Re-sign what the new crops answer.** The four NAS6403 spans signed `wrong` on
   `crop_shows_the_callout` alone: re-read each against the new crop and sign it again with
   `--actor agent:a_rate_and_a_stack_line_show_their_own_crop` (a crop is not in a line's
   snapshot, so the new crop does not un-sign them on its own). The 31 v1 `dimension_ref` lines
   answered `does_not_apply` on the crop question: re-answer the 25 that now have a picture.
   Jeff's `needs_jeff` lines stay his; a line whose crop still does not show its callout is
   signed `wrong` with the reason, not re-signed `checked`.

## Definition of done

- Crops rebuilt into a scratch data root built from your tree
  (`scripts/rebuild_projections.ps1 -Tree <worktree> -DataRoot <scratch>`, per CLAUDE.md). The
  table of item 1 printed before and after, every one of the nine spans on its own cell's region.
- On a page served from that scratch root: the two fixture edges above open a Preview with the
  rate's cell lit (shots in `docs/sessions/lessons/shots/a_rate_and_a_stack_line_show_their_own_crop/`);
  `?topology=vpa_pitch_linkage&edge=fastener_grip_u2h` shows its stack crop.
- `review_model.py show` prints a crop for `edge:fastener_grip_u2h`; the count of v1 lines with a
  crop before and after is printed. v2's `wrong` count before (4) and after is printed with the
  lines it names.
- Tests: `_crop` follows a `dimension_ref` (fixture); a rate edge's projection carries its crop;
  the Preview shows it. Default pytest tier green apart from known worktree-only reds; both fast
  node tiers; `node scripts/run_viewer_browser_tests.mjs --only "the model's Checklist"` and
  `--only "the grid is the checklist"`; the witness runner `--only` for any guard you add.
- `C:\workspace\tolstack\data\inbox\model-review\` gains only this handoff's events (file count
  before and after); the binding log is untouched (digest before and after).
- Close the two source issues with a `resolution:` naming the commit; add a dated line to the
  batch 3 walk issue saying its row 2 is done.
- Lesson (`docs/sessions/lessons/LESSONS_20261214_a_rate_and_a_stack_line_show_their_own_crop.md`):
  the regions recorded and why each match string wins; each re-signed line's verdict; how many
  spec-cited values on both models still crop a whole row rather than a cell (the count the
  deferred column-span issue needs).
