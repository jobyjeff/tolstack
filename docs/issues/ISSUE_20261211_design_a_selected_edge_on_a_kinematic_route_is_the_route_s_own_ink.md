---
type: chore
priority: low
status: deferred
area: design
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_display_buttons_act_and_the_active_path_is_one_heavy_line.md
class: unreviewed_design_debt
defer_until: 2027-01-10
resolution: deferred 2026-12-11 (triage): low by default
---

# Design: a selected edge on a kinematic study's route is drawn in the route's own ink

Since `the_display_buttons_act_and_the_active_path_is_one_heavy_line`
(2026-12-10) a study's route on the map is a heavy line in its kind's colour:
`--group-chain` for a chain study, `--group-kinematic` for a kinematic page
(`apps/viewer/map.css`, "a study's route: two levels"). `--group-kinematic` is
`var(--accent)` (`apps/viewer/topology.css`), and the map's selection is also
drawn in `--accent` (`.map__connector--selected .map__connectorline`). On the
route the selection is `--map-route-width + 2` against the route's
`--map-route-width`, so a selected edge on a kinematic route differs from its
neighbours only by 2 of 11 world units of width, in the same colour. At the
map's fit zoom on v2 (about 0.15) that is under half a pixel.

A chain study's route is purple, so the accent selection reads there. The
question is only the kinematic page: give the route or the selection a second
cue (a halo, a different ink, the selection's own outline) so the one thing the
reader clicked stands out from the route it sits on.

Non-blocking; found in review, filed per the design-check rule.
