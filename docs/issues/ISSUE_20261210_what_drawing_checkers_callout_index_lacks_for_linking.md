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
