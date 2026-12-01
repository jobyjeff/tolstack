---
type: bug
priority: low
status: deferred
area: apps/viewer + apps/annotate, reading surfaces
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page.md
defer_until: 2026-12-31
class: walk_small_findings
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# Small findings of the 2026-12-01 walk (v2 grid and the pane)

Each was seen on the merged page served from `integration` at `9291b6fe`
(projections rebuilt into `data/scratch/walk1201`). Shots are in
`docs/sessions/lessons/shots/the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page/`.
None changes a number. The review page is
`docs/sessions/lessons/REVIEW_20261130_values_on_v2.md`.

| # | Finding | Shot |
|---|---|---|
| F1 | **The sweep readout's label/value pairs wrap out of step.** At a 1110 px pane the readout is three pairs to a line, and each pair's value wraps onto the next line beside the next label. So "blade pitch difference" reads beside "28866.720 deg", which is the motor angle; the difference itself (0.001 deg) sits under "blade pitch (solved)". | `61_unanswered_tick_line`, `60_unanswered_grant_playing_2560` |
| F2 | **A crop's highlight lands on the neighbouring number, not the one the band reads.** `piston_body_head_boss_to_fasteners` (band ±0.05 from ⌖ Ø0.1Ⓜ CⓂ) highlights the size tolerance "±0.100". Both 216332 bearing-land rows (band ±0.04 from ⌖ Ø0.08 A B) highlight the cylindricity "0.03" below the frame. Several others highlight the size (Ø 4.826, Ø 6.350, Ø 41.072) beside the frame. The callout is in every crop; the highlight points a reader at the wrong figure. | `20_06_…`, `20_15_…`, `20_16_…`, `20_13_…`, `20_17_…`, `20_04_…` |
| F3 | **The hub's rows name one sheet in the header and show another.** "a dimension of 214373-002 propeller hub · 214373-003 (different dash number) rev A" heads a crop of 212966-006 rev A. Both are true (the dash matched is the run's; the sheet read is the hub detail), but the line reads as if the crop were 214373-003's. | `20_18_hub_spindle_to_tan_link_mount_face`, `30_01_hub_blade_axis_offset` |
| F4 | **Map pin labels overlap at the sealed bushing.** Between 214723-002 and 215175-001 the resting labels print over each other ("flange u…" over "outer cylinder", "flange u…" over "attachment bore"), and the two "bushing-side" / "bore" labels on the race side touch. | `42_map_mount_column_zoomed` |
| F5 | **The flange thickness row names two different far ends.** Its title is "flange underside to flange outer face"; its line under the title says "flange underside → bushing-side face" (the shared node's name, which is the race's face). | `20_20_tan_link_mount_sealed_bushing_flange_thickness` |
| F6 | **An open "drawing read" row shows nothing of the sheet its note cites.** `tan_link_mount_fasteners_to_bore` says "215198-A places the 10X Ø 5.80 holes … (sheet 2, zone G12)" and the Preview's "Drawing crop" says only "A study computes it from the dimensions on either side." The zone is named and there is no crop to look at. Same on every open row read so far. | `30_00_tan_link_mount_fasteners_to_bore` |
| F7 | **The flange thickness crop is the whole sheet.** "1.58" cannot be read at the Preview's size without the lightbox. (The citation is a general note, so there is no callout box to crop to.) | `20_20_…` |
