# Lessons — four_shared_rows_crop_their_zone_not_the_whole_sheet (2026-12-02)

## The four zones as read (v1 and v2 edited together)

| edge | sheet | zone | scratch rebuild |
|---|---|---|---|
| `tan_link_mount_overall_height` | 215198-A p1 | B7 | `zone_cell`, `callout_text_in_zone: false` |
| `gas_spring_mount_datum_a_to_end_stop` | 213668-002 A.1 p1 | B12 | `zone_cell`, `callout_text_in_zone: false` |
| `piston_head_lower_face_flatness` | 214699-002-A p1 | B6 | `zone_cell`, `true` |
| `piston_head_upper_thickness` | 214698-002-A p1 | C4 (note 6) | `zone_cell`, `true` |

Zones were read with the builder's own grid (`page_native_grid` + `zone_cell`)
against the callout's glyph bboxes, then checked against the rendered border.

- **Two rows do not reach `callout_text_in_zone: true`** (DoD asked for it): the
  dimensions are letter-spaced in the text layer, so the builder's text search
  cannot see them. Zone and crop are right (shots show the dimension). Cited the
  callout bbox in each row's note instead; builder fenced, so filed
  `ISSUE_20261202_a_letter_spaced_dimension_never_corroborates_its_zone.md`.
- `213668-002`'s `76.86 ±0.10` straddles B11/B12 (the `±` is the first glyph in
  B12); B12 chosen by midpoint, and the one-cell pad covers B11 either way.
- `214698-002` cites note 6, so its zone is the note's (C4), not the step's: the
  crop shows the note, as the 214723 flange row does. Its text sits within a
  few points of the C/D row line; the builder agrees on C4.
- **No title-block label shift** on any of the four: every sheet's grid reads as
  its printed 12x8 / 8x6 labels.

## Remaining `sheet_full` census

Zero drawing rows in `vpa_end_stop_v2` are `sheet_full` after the rebuild
(33 `zone_cell`, 6 `callout_text`, 6 unresolved). The six unresolved are spec
rows (RBC / JB_NAS77 / NAS6403) whose PDFs are not under the scratch root's
`data/inbox/specs` — environmental, not drawings.

## Gotchas

- PyMuPDF is only in `C:/workspace/drawing-checker/venv-win`; use it for the
  builder and ad-hoc probes. `pytest -n` is unavailable (no xdist) so the default
  tier ran serially: 8m45s.
- Scratch root used: `C:\workspace\tolstack\data\scratch\four_shared_rows\`
  (an `inbox` junction to the real inbox); shots are in
  `shots/four_shared_rows_crop_their_zone_not_the_whole_sheet/`.

## Verification record

- `venv-win/Scripts/python.exe -X utf8 -m pytest -q`, worktree: 2881 passed,
  1 skipped, 1 failed (`test_viewer_js_suite_is_green`, the documented
  worktree-red: no projection in a worktree), 526 s.
- `node apps/annotate/run_tests.cjs --repo C:/workspace/tolstack`: 335/335.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`: 522/523 with
  the node-fs `[real]` tier SKIPPED: the main checkout's projection was built
  from a different tree than this one. Not run, not passed; rebuilding the
  shared projection is not this handoff's.
- Browser and witness tiers not run (no guard or app change).
