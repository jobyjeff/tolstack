---
type: bug
priority: low
status: resolved
area: apps/annotate scene, view switch
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder.md
handoff: docs/sessions/HANDOFF_20261201_the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them.md
class: pane_state_lost_across_a_reader_gesture
resolution: triage 2026-12-01: staged the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them, which takes the refit call (refit on width change unless the reader moved the camera) -- handoff completed 2026-12-01 -- closed automatically by dispatch when handoff `the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them` moved to completed/; not independently verified.
---

# Switching to the 3D view keeps the side-by-side framing, so the model sits small at the left

Seen on the click-around for the handoff above (shots in
`docs/sessions/lessons/shots/the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder/`,
`2560_3d_before.png` and `2560_3d_hover.png` against `2560_both_before.png`):
at a 2560x1300 window the pane is about 430 px wide side by side, framing the
hub close up. Pressing **3D** widens the pane to about 1000 px, and the model
is drawn small in the left third with the rest of the pane empty, the
propeller blade running off to the right. At 1440x900 the same switch looks
fine, because the pane changes width much less.

Not in that handoff's scope (it changed only the grid's divider in the 3D
view). Whether the camera should refit when the view changes, or keep the
reader's framing, is open. The pane keeps its camera on purpose when the view
is DAG-only ("its scene, camera and loaded meshes stay"), but that rule is
about hiding the pane. Growing the pane is a different case.

## Addendum 2026-12-01 (the v2 grid and pane walk): a drag of the handle re-frames the model

On `integration` at `9291b6fe`, 2560 x 1300, the 3D view. On load the pane's
camera is at (647, −2605, 215): the whole model, small, at the left
(`docs/sessions/lessons/shots/the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page/50_3d_only_2560_before.png`).
**Dragging the grid's handle 300 px left, or 300 px back right, moves the
camera to (0, −663, 245)**: a close view of the hub, with the blade off the
pane (`52_3d_only_2560_after_drag`, `54_3d_only_2560_dragged_back`). A reload
puts it back at the far framing (`53_…`). So the framing a reader sees depends
on whether they have touched the handle, not on the pane's width. The same
close framing is what side by side shows. Whichever framing is right, a width
change should not switch between two of them. Review page row J7.
