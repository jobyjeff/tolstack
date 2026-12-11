---
type: bug
priority: low
status: deferred
area: viewer/layout
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_display_buttons_act_and_the_active_path_is_one_heavy_line.md
class: viewer_narrow_window
defer_until: 2027-01-10
resolution: deferred 2026-12-11 (triage): low by default
---

# At half of Jeff's window the map region is a strip about 120 px wide

Handoff `the_display_buttons_act_and_the_active_path_is_one_heavy_line` asked
that a study's lit route read in a still picture at Jeff's window (1900 × 1150)
and at half of it (950 × 575). At 950 × 575 the topology page gives the map
(the DAG region, `#topopane`) a strip about 120 px wide between the nav rail
and the right-hand column: the whole model is fitted into it at a zoom where no
box, pin or name is legible, lit or not. It was the same before that handoff
(`docs/sessions/lessons/shots/the_display_buttons_act_and_the_active_path_is_one_heavy_line/before_*_half.png`
against `after_*_half.png`), so it is the page's column widths at a narrow
window, not the route's drawing.

At 950 wide the nav rail keeps ~300 px and the right-hand column (toolbar,
grid, results, Preview) ~530 px; the map gets what is left. Nothing gives way
to it.

Repro: open `apps/viewer/topology.html?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops`
in a 950 × 575 window, the 3D pane closed.

Open question for whoever takes it: which column yields at a narrow window --
the nav rail collapsing to its icons, the right-hand column taking a share
rather than a width, or the map taking the middle alone with the grid under it.
