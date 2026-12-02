---
type: bug
priority: med
status: resolved
area: annotate/scene
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d.md
handoff: docs/sessions/HANDOFF_20261201_the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them.md
class: pane_state_lost_across_a_reader_gesture
resolution: triage 2026-12-01: staged the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them -- handoff completed 2026-12-01 -- closed automatically by dispatch when handoff `the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them` moved to completed/; not independently verified.
---

# `isolate off` drops the page's part scope, and the page never re-posts it

`restoreIsolation()` in `apps/annotate/app.js` (the `isolate off` / `ghost off`
path) sets `state.partScope = null` along with the isolation it undoes. The
part scope is not the isolation's: the viewer posts it (`isolate parts …`)
for the study or model on screen, and re-posts it only when it changes. So
after any isolate is undone, the pane has no scope until the reader moves to
another study or model, and the parts the scope kept in or out are drawn by
whatever the next action leaves behind.

Measured by the tactical session of the handoff named above (its lesson,
"Surprises"): a browser check that ran `isolate pitch_link` then `isolate off`
mid-suite turned four later look checks red and hid every part after the sweep
left. That handoff moved its own isolate check to the end of the suite and did
not change the product. The same `isolate off` is what the parts row's
isolate toggle sends when it is pressed a second time
(`AA.planIsolateToggle` → `[verb, AA.ON_OFF[1]]`), so a reader can reach it.

Fix shape: `restoreIsolation` puts back the scope it found rather than
clearing it (snapshot `state.partScope` with the isolation, as
`isolation.restore` already does for visibility), or the pane asks the page
to re-post its scope after an isolate ends. A browser check: isolate a part,
isolate off, then assert the scope's parts and looks are what they were
before the isolate.
