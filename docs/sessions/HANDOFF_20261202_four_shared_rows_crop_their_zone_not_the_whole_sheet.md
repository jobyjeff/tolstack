---
priority: med
depends_on: [a_features_size_is_a_field_the_loader_reads_and_the_projection_carries]
model: sonnet
hitl: false
---

# HANDOFF 2026-12-02 — four_shared_rows_crop_their_zone_not_the_whole_sheet: the four v1/v2 rows that crop a whole sheet cite their zone

Source: `docs/issues/ISSUE_20261202_four_v2_rows_shared_with_v1_crop_the_whole_sheet.md`
(med), and Jeff's note `20261201T180553_55uobx`: "In many cases the 'crops'
that are provided are not actually crops but rather screenshots of entire
drawing sheets." Baseline: trunk `151443f7`, plus
`a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`. That
handoff changes `scripts/build_viewer_crops.py`, so run this one behind it
(that is the `depends_on`). Scope: the four edges' `source_ref` in
`docs/topologies/topology_vpa_end_stop_v2.json` and in the v1 topology that
shares them (`V2_TAKEN_FROM_V1`), plus the tests that pin those rows. Do NOT
touch `scripts/build_viewer_crops.py`, any `tolerance_stack/` module, or the
spec-sheet crops (JB_NAS77, RBC). Those are declared regions, which is a
separate design.

## Deliverables

1. **Cite the printed zone on all four rows, in v1 and v2 at once.** On the
   2026-12-01 `crops.json` (`by_topology.vpa_end_stop_v2`), each of these was
   `located_by: sheet_full` ("whole sheet -- no zone cited and the callout
   text matches zero or many places"):

   | edge | document, page |
   |---|---|
   | `tan_link_mount_overall_height` | 215198-A p1 |
   | `gas_spring_mount_datum_a_to_end_stop` | 213668-002 A.1 p1 |
   | `piston_head_lower_face_flatness` | 214699-002-A p1 |
   | `piston_head_upper_thickness` | 214698-002-A p1 |

   All four are in `V2_TAKEN_FROM_V1`: their dimension is v1's edge of the same
   id, value for value. So add `zone` to the `source_ref` in **both** files, or
   the pairing test splits them. Read each callout's zone off its sheet's
   border in the drawing PDF under `C:\workspace\tolstack\data\inbox\drawings\`.
   The fifth row, `tan_link_mount_sealed_bushing_flange_thickness`, was fixed
   the same way on 2026-12-02 (zone H11). Copy that edit's shape.
2. **Rebuild and check.** Rebuild the crops into a scratch data root
   (`C:\workspace\tolstack\data\scratch\<slug>\`), never the shared
   `data/projections/`. Each of the four must come out `zone_cell` with
   `callout_text_in_zone: true`. Look at each crop image and keep it in the
   lesson's shots folder. Watch
   `ISSUE_20261201_the_crop_zone_grid_averages_a_title_block_digit_into_a_border_label.md`:
   on a sheet whose title block prints a border label, the zone grid can
   shift. If one of the four hits it, say so in the lesson and cite a bbox in
   that row's note instead.
3. **Census the rest.** After the rebuild, list every remaining
   `sheet_full` drawing row in v2 (not spec sheets), with its edge and page,
   in the lesson, so the next sweep can see how many are left.

## Definition of done

- The four rows are `zone_cell`, with the callout text in the zone, in a
  scratch rebuild. A shot of each crop is in
  `docs/sessions/lessons/shots/four_shared_rows_crop_their_zone_not_the_whole_sheet/`.
- v1/v2 pairing tests and the default tier are green, and so are both fast
  node tiers.
- Lesson: the four zones as read, any title-block-label shift, and the
  remaining `sheet_full` census.
