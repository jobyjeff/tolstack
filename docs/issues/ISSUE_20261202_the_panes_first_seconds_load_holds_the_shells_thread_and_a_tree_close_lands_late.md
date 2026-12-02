---
type: bug
priority: low
status: deferred
area: annotate/load
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261201_the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows.md
class: long_task_on_shell_thread
defer_until: 2027-01-01
resolution: deferred 2026-12-02 (triage) -- low, deferred by default; the class has no un-landed program, so a date
---

# The pane's first-seconds load holds the shell's thread, and a tree close lands late

The 3D pane is a same-origin iframe, so it runs on the shell page's main
thread. For the first seconds after the pane opens, its load runs in long
tasks of up to ~3.5 s each: mesh normals, face classification, and
`AA.faceSubGeometry` for the bound marks. While one of those tasks runs,
nothing in the shell moves either, including the structure tree's 140 ms
close ease (`easeShut`, driven by animation frames).

This was measured by the fix round of the handoff above (its lesson, "The fix
round (2026-12-02): the tree's held press"). A twisty press always landed:
`aria-expanded` flipped at once. But in the runs that hit a long task, the rows
went 0.5–1.6 s after the expected 450 ms. Both
`23649275` and the branch showed the same two ~3.5 s tasks, so this is not a
regression. The browser check "the tree holds still" now waits up to 6 s for
the close instead of reading it at 450 ms.

So for a reader in the pane's first seconds, a fold of the tree answers late,
and so does anything else in the shell that animates or repaints. The sibling
issue `ISSUE_20261119_a_hover_waits_behind_the_pane_opening_its_model_before_the_scene_lights_it.md`
covers the pane's command queue delaying the *scene's* answer. This one is about
the pane's CPU work delaying the *shell*.

Repro: open v2 with the 3D pane, and within the first ~10 s press a part's
twisty twice. Now and then the close draws a second or so late. A
`PerformanceObserver({ type: "longtask" })` on the shell page shows the tasks.

Fix shapes, for whoever takes it: split the load into tasks of a few
milliseconds each (yield between parts or faces), or move geometry
classification into a worker.
