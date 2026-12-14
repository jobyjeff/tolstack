---
type: feature
priority: low
status: resolved
area: cross-repo/drawing-checker
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md
handoff: docs/sessions/HANDOFF_20261211_four_more_drawings_are_linked_to_their_parsed_callouts.md
resolution: handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `four_more_drawings_are_linked_to_their_parsed_callouts` moved to completed/; not independently verified.
---

# What drawing-checker's callout index lacks for linking (work for drawing-checker)

Found linking 212966-006 and dry-running the rest of the models
(`tolerance_stack/callout_links.py`). Filed here because the work is another
repo's; each item is a drawing-checker change.

1. **No parse per export.** `history[]` keeps each export's `text`, `bbox` and
   `view`, but `parsed` is the newest export's only. To say what a value was at
   the export a link was made on, tolstack records the parse in its own link
   event, and with no event falls back to comparing `text`. A `parsed` per
   history entry would make "what changed since that export" a read, not a
   reconstruction.
2. **Views the parser leaves unnamed.** 39 of the 50 values a dry run sends for
   a look fail only on the view: the citation names `DETAIL AA (SCALE 4:1)`, the
   index names the region `VIEW-3` (212966-006's 12.05 is the worked case; the
   agent's look found the callout inside DETAIL AA). Reading the view's own
   caption into `view` would turn most of those into sure links.
3. **A diameter read without ⌀.** 14 values fail on form, most of them a
   dimension the citation prints with Ø that the parse has `diameter: false`
   (215198's 215.95, 12.29, 9.00; 215071's 64.03, 4.826).
4. **Frames not read.** 10 values have no parsed callout at all on the cited
   sheet (213668-002 ×4, 214700-002 ×3, 214698-002 ×2, 214820-002 ×1).

Ask (strategy): weigh these against drawing-checker's queue; item 2 buys the most
links per hour.

## Addendum 2026-12-12 — the values with no candidate, per drawing, and what each needs

From `four_more_drawings_are_linked_to_their_parsed_callouts`: a `propose --dry-run`
over every cited drawing of both models now finds **9** values with no candidate,
not 10 (214820-002's one gained a candidate since 2026-12-10). Item 4's "frames
not read" was the wrong diagnosis for most of them: no frame is missing. They
fall in three groups.

| drawing | model | value | cited as | what the parser would need |
|---|---|---|---|---|
| 213668-002 | v2 | `gas_spring_mount_ring_groove_spacing` | note 12, ⌓ 1 UNLESS OTHERWISE SPECIFIED | a general note read as a callout (a profile zone that applies where no other tolerance does) |
| 213668-002 | v2 | `gas_spring_mount_flange_to_end_stop` | note 12, ⌓ 1 UOS | the same |
| 213668-002 | v1 | `gas_spring_mount_flange_to_end_stop` | note 12, ⌓ 1 UOS | the same |
| 214698-002 | v2 | `piston_head_upper_thickness` | note 6, ⌓0.5 UOS | the same (note 6) |
| 214698-002 | v1 | `piston_head_upper_thickness` | note 6, ⌓0.5 UOS | the same |
| 214700-002 | v2 | `piston_body_flange_seat_to_top` | 113.67 printed with no tolerance, sheet 1's block X.XX = ±0.10 | the general-tolerance block read, and applied to an untoleranced dimension (the index has `113.67` with no band) |
| 214700-002 | v1 | `piston_body_flange_to_top` | the same 113.67 | the same |
| 214700-002 | v1 | `piston_length` | the block on sheet 1, applied to sheet 2's 113.67 | the same; the citation names sheet 1 (the block), where the index holds only a ⌓ 0.8 |
| 213668-002 | v1 | `gas_spring_body_height` | 76.86 ±0.10, read as 0 ±0.1 | **nothing from drawing-checker**: the callout is parsed and is the value; tolstack has no reading that takes a size's band about zero (see below) |

The general notes are in drawing-checker's run text already (run
`20260819_150314_213668-002_A.1_...` extracted note 12); they are not in the
callout identity index. Five of the nine wait on that one change, three on the
general-tolerance block.

The last row and 215198's `tan_link_mount_overall_height` (79.00 ±0.10, the model
reading it as 0 ±0.1) are one tolstack gap, not a drawing-checker one: filed as
`ISSUE_20261212_a_size_read_as_a_deviation_about_zero_has_no_link_reading.md`.

One more parse defect the looks found, on a value that does have candidates:
214700-002 sheet 2, VIEW C-C, the composite frame `⌖ Ø0.2Ⓜ A B` over `Ø0.1Ⓜ A`
under `5X Ø 4.900 +0.100/0.000` is in the index as `co_03deeba10664`, text `⌖`
and no zone. v2's `piston_body_id_datum_to_fasteners` reads that frame's upper
segment, so it stays a hand reading (its best candidate is the 5X Ø4.900 size,
which is not the value) until the frame's segments are parsed.
