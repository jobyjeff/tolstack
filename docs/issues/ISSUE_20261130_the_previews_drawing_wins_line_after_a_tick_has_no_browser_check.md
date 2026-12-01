---
type: chore
priority: low
status: deferred
area: viewer/preview
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview.md
defer_until: 2026-12-31
class: second_write_path_unchecked
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# The Preview's "the value is the drawing's" line, after a tick, has no browser check

Handoff `what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview`
added one line to the Preview ("Bound in 3D; the value is the drawing's.") for a
dimension with a drawing citation and a standing binding. It reaches the Preview
by two paths:

1. the page's first read of the log (`state.identity` → the Preview's ctx →
   `VA.elementRecords(..., { identity })`) — pinned by the fast tier
   (`apps/viewer/tests.js`, the two "drawing's" tests) and seen on the real
   page;
2. the pane posting a fresher record after a write (`onPaneIdentity` in
   `apps/viewer/topology_app.js` rebuilds `preview.records` and repaints). **No
   check reaches this one.** The look-around could not drive it either: the
   copied scratch root had no folder grant, so no tick could write.

Repro of the gap: delete the `if (preview) { ... }` block in `onPaneIdentity`;
every tier stays green, and a dimension bound in the form shows the line only
after the next full render (a study switch, a reload).

Fix shape: in the right-click menus suite (it already binds the upper piston
head's step face through "Bind the suggested faces"), select a drawing-cited
edge ending at that feature (or at any feature the suite binds; whether the
step face's edges cite a drawing was not checked) before and after the write and read
`.detail__drawingwins`; enrol it with a spec that drops the block above.
