---
type: chore
priority: med
status: resolved
area: viewer crops, topology citations
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261201_every_fit_in_the_end_stop_study_cites_its_two_diameters.md
handoff: docs/sessions/HANDOFF_20261202_four_shared_rows_crop_their_zone_not_the_whole_sheet.md
resolution: triaged 2026-12-02 (triage): staged; Jeff's 12-01 note names whole-sheet crops -- handoff completed 2026-12-02 -- closed automatically by dispatch when handoff `four_shared_rows_crop_their_zone_not_the_whole_sheet` moved to completed/; not independently verified.
---

# Four v2 rows shared with v1 crop the whole sheet

Jeff, note `20261201T180553_55uobx`: "In many cases the 'crops' that are
provided are not actually crops but rather screenshots of entire drawing
sheets." Measured on the 2026-12-01 `crops.json` (`by_topology.vpa_end_stop_v2`):
five v2 rows were `located_by: sheet_full`, with the note "whole sheet -- no
zone cited and the callout text matches zero or many places". Each cropped
100% of its page.

| edge | document, page |
|---|---|
| `tan_link_mount_overall_height` | 215198-A p1 |
| `gas_spring_mount_datum_a_to_end_stop` | 213668-002 A.1 p1 |
| `piston_head_lower_face_flatness` | 214699-002-A p1 |
| `piston_head_upper_thickness` | 214698-002-A p1 |
| ~~`tan_link_mount_sealed_bushing_flange_thickness`~~ | 214723-002-A p1, **fixed** 2026-12-02 (zone H11 added) |

The fifth was fixed in handoff
`every_fit_in_the_end_stop_study_cites_its_two_diameters` by citing the zone
of its 1.58. It is v2's own edge, and F7 of
`ISSUE_20261201_small_findings_of_the_v2_grid_and_pane_walk.md` had found it.
The other four are in `V2_TAKEN_FROM_V1`: their dimension is v1's edge of the
same id, value for value. Adding a zone to v2 alone splits the two, and v1's
topology was fenced from that handoff. The fix is the same mechanism in both
files at once: read each callout's printed zone off its sheet's border, add
`zone` to the `source_ref` in v1 and v2, then rebuild the crops and check
that each one is `zone_cell` with `callout_text_in_zone: true`. Watch
`ISSUE_20261201_the_crop_zone_grid_averages_a_title_block_digit_into_a_border_label.md`:
it can move a zone's grid on a sheet whose title block prints a border
label.

The spec-sheet crops are not on this list. JB_NAS77 is 63% of its page and
the RBC rows are 36 to 38%. They are declared regions shown inside a page
context, which is a separate design.
