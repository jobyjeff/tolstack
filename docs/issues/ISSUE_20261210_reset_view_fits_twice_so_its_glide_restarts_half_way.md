---
type: bug
priority: low
status: deferred
area: annotate/scene
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261209_a_suggestion_opens_on_its_own_view.md
defer_until: 2027-01-09
class: camera_glide
resolution: deferred (triage 2026-12-10): low by default, 30 days
---

# Reset view fits twice, so its glide slows to a stop half way and starts again

Filmed 2026-12-10 (`docs/sessions/lessons/shots/a_suggestion_opens_on_its_own_view/11_reset_view_filmstrip.png`
and its `.json`): between 240 and 300 ms the camera barely moves, then a second
eased move carries it the rest of the way. `camera reset` (app.js's `fitScope`)
reaches the scene's fit twice, the second from where the first had got to; with
every fit eased since this handoff, the restart shows. No jump, but a stutter.
Fix: fit once, or let `_moveCamera` retarget a move in flight keeping its
speed.
