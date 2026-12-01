---
type: bug
priority: low
status: open
area: apps/annotate scene, view switch
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder.md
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
