---
type: bug
priority: med
status: resolved
area: spec-library/crop-regions
reporter: agent
found_by: docs/sessions/HANDOFF_20261212_the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement.md
class: spec_crop_cells
handoff: docs/sessions/HANDOFF_20261214_a_rate_and_a_stack_line_show_their_own_crop.md
resolution: fixed in 3170dd66 on handoff/a_rate_and_a_stack_line_show_their_own_crop -- four cell regions and three page contexts recorded, a rate edge carries its rate and its crop to the Preview
---

# A shank-straightness rate's crop shows the wrong table, or the whole sheet

Since `the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement`,
an edge's `per_length` rate gets its citation cropped
(`scripts/build_viewer_crops.py`'s topology scan), and the hit list asks
`crop_shows_the_callout` of it. Of the nine v2 spans:

| Spans | Cited cell | Crop today | Answer |
|---|---|---|---|
| `pitch_link_bolt_shank_{straight_to_race,race_to_flanged}`, `tan_link_bolt_shank_{straight_to_race,race_to_flanged}` | NAS6403-NAS6420 Rev 4 sheet 1, second table, row NAS6403 column BB (`.0040`) | the declared region **"NAS6403 row of the sheet-1 dimension table"**: the *first* table (C to TD). It matches on `row NAS6403`; BB is in the second table below, outside the crop | `no`, signed `wrong` (events 0466-0469) |
| `pitch_arm_clocking_bolt_shank_root_to_arm` | NAS6303-NAS6320 Rev 4 sheet 1, BB, rows NAS6304/NAS6305 merged (`.0030`) | whole sheet: no text layer, no region declared | `yes`, found by eye |
| `pitch_arm_bolt_shank_{near_tab_to_race,race_to_far_tab}` | NAS8702-8716 sheet 2, row NAS8703 column Z (`.0040`) | whole sheet: `.0040` matches many places, no region declared | `yes`, found by eye |
| `tan_link_mount_screw_shank_*` (2) | NAS1151- NAS1158 sheet 2, row NAS1153 column Z | "unique match" for `.0040`, though the NAS1151, NAS1152 and NAS1153 Z cells all print `.0040`; the crop shows the whole TABLE II, so the cell is in view | `yes` |

**Fix shape:** record a region per cell with `scripts/record_spec_crop_region.py`
(`--preview` first). The longest match wins (`tolerance_stack/spec_crop_regions.py`),
so a region matching `row NAS6403, column BB` beats the first table's
`row NAS6403`. Do the same for `rows NAS6304 and NAS6305 (one merged cell), column BB`,
`row NAS8703, column Z /6/` and `row NAS1153, column Z`. Then rebuild the crops,
and re-sign the four `wrong` spans through `scripts/review_model.py`. A crop is
not in a line's snapshot, so a new crop does not un-sign them on its own.

**A sibling site:** a rate edge's own Preview still shows no picture and says
"open — no value on record yet". The topology projection attaches only a
`dimension` edge's crop, and the Preview reads the edge's value, not its rate.
The Sign block's Rate line is the only place the page states the rate. The
handoff fenced the Preview, so this was not changed there.

## 2026-12-14 triage sweep

Triaged into a_rate_and_a_stack_line_show_their_own_crop (med, sonnet), staged this sweep (items 1, 2 and 4).

## 2026-12-14 a_rate_and_a_stack_line_show_their_own_crop

Done, in 3170dd66 (with 7d889615 and b6262b6e). All nine v2 spans crop their own cell; the four NAS6403 spans are re-signed `checked` (0477-0480). The sibling site (the Preview) is fixed too. The lesson has the regions and why each match string wins.
