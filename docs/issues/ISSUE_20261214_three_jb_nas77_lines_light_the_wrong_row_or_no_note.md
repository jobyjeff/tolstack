---
type: bug
priority: med
status: open
area: spec-library/crop-regions
reporter: agent
class: spec_crop_cells
found_by: docs/sessions/HANDOFF_20261214_a_rate_and_a_stack_line_show_their_own_crop.md
---

# Three v1 lines on JB_NAS77 sheet 1 light a row or a note they do not cite

When `model_review._crop` began following a `dimension_ref` to its stack's crop, three
v1 lines got a picture whose lit box is not what the line cites. They are signed `wrong`
on `crop_shows_the_callout` (events 0500, 0501 and 0505, `agent:a_rate_and_a_stack_line_show_their_own_crop`):

| Line | Cites | The crop lights |
|---|---|---|
| `edge:flange_bushing_L` | the figure's `L ±.005` and the footnote `xxx: Length in .010 increments` | the `NAS77A3` table row (B, D, F, H) |
| `edge:bushing_chamfer` | the figure note at the I.D. chamfer leader (`I.D. .025 — .035 x 45°`) | the `NAS77A3` table row |
| `edge:bushing_flange_thickness` | row `NAS77A4-xxx`, column F | the `NAS77A3` row (F prints .062 / 1.575 on both rows, so the value reads right and the picture does not) |

The only region declared on JB_NAS77 sheet 1 is the NAS77A3 row, so every citation on
that sheet gets it (the registry's sole-region rule: a page with one region uses it for
any citation that names no other). The fix is to record regions with
`scripts/record_spec_crop_region.py` (`--preview` first): the NAS77A4 row, the figure's
`L ±.005` with the footnote, and the I.D. chamfer note. Their match strings are the citations'
own `cell` text, so each beats the sole-region fallback. Re-sign the three lines after.
Declaring the second region also turns the sole-region fallback off for the sheet, so
look at every other JB_NAS77 citation (lines 3, 19 and the edges below them) once it is in.
