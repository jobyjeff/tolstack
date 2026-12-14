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

## 2026-12-14 a_rate_and_a_stack_line_show_their_own_crop

The count this issue's column-span design needs, read off a crops build of that handoff's tree: of the 70 spec-cited crops on the two models (edges, `dimension_ref` edges through their stack, node sizes), **49 light a whole row band** (v1 25, v2 24), 11 light a cell (all v2, all recorded by that handoff: the nine shank-straightness rates on four cells, and the two NAS6303 first-table spans on the NAS6304 D Dia cell), 6 are a unique text hit, and 4 are still the whole sheet (all v2). Those cells were recorded one at a time with `scripts/record_spec_crop_region.py`, which is the cost the column-span design would remove for the other 49.
