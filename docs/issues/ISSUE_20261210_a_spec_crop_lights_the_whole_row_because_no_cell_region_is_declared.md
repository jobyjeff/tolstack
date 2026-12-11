---
type: feature
priority: med
status: deferred
area: viewer crops / spec_crop_regions
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261210_a_feature_shows_its_own_citation_or_none.md
class: spec_crop_cells
defer_until: 2026-12-25
resolution: deferred 2026-12-11 (triage): med beyond budget; tolstack has ten handoffs in flight from today's chain
---

# A spec crop lights the whole row because no cell region is declared

Handoff `a_feature_shows_its_own_citation_or_none` (deliverable 3) asked that a
spec citation naming a cell light that cell. Every spec citation in the two live
models names one (`cell: "MS14103-3 row, column W"`), but the crops builder can
only light what `docs/spec_library/crop_regions.json` declares, and every region
there is a **row** (or a page context). So the highlight on, for example,
`tan_link_upper_inner_race_width` and `tan_link_upper_inner_race_bore` is the
whole `MS14103-3 row`, and the reader cannot tell which of its numbers is the one
cited.

What that handoff did, inside its viewer-only scope: the Preview and the stack
pane now print, under a spec crop placed by a declared region,
`row lit: MS14103-3 row · cited cell: MS14103-3 row, column W`
(`VA.cropRowCaption`, `apps/viewer/views/crop.js`). No cell box is invented.

What would light the cell, for whoever takes it:

- **Declare columns.** Add a column span (x0, x1 in PDF points) per header on
  each declared table context, recorded the way rows are
  (`scripts/record_spec_crop_region.py`, a human looking at the render), and have
  `tolerance_stack/spec_crop_regions.py` resolve a citation's `cell` to the
  intersection of its row and its column. The crop entry would then carry a
  second highlight (a cell) beside the row, and `VA.cropRowCaption` would say
  "cell lit" instead.
- Matching the column word out of `cell` is citation text against declared
  configuration, the registry's existing rule, so no search of the page is
  needed.

Sites: 28 spec-cited edges and 25 spec-cited feature sizes across the two models
(count from the 2026-12-10 projection), plus the spec rows of the committed
stacks (`by_stack`).
