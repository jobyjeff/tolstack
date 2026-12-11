---
type: bug
priority: med
status: open
area: topology/v2 pitch plate
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
audience: strategy
resolution: triage 2026-12-11: ask demoted -- its answer is a modelling decision an agent then acts on, and the 12-10 strategy session already holds it as F2 (strategy, filed); routed to the strategy backlog
---

# The VPA's bolt at the plate centre may hold the plate sideways

**Fix in one line:** if the VPA rod end is held on the axis, add it to v2 as
a fourth lateral support of the plate. If it floats, say so on the plate's
slide edge.

217755 A.1 sheet 5, DETAIL AG: bolt 27 (NAS6404U13D), with bushing 28
(214943-002, flag 8), washer 29, nut 25 and cotter 26, pins the plate's
centre clevis (215735 datum B, the broken Ø 41.040 boss, in its NAS77A4
bushing) to item 1, the VPA. The VPA rod runs up through the spindle
(sheet 3, SECTION E-E).

v2 leaves the VPA out on purpose (its top-level notes). That is right only
if the rod end leaves the plate free sideways. If the rod is guided on the
axis, the plate has a lateral support that is neither the Slydrings nor the
slide ring
(`ISSUE_20261210_the_slide_ring_on_the_piston_heads_is_a_third_guide_v2_leaves_out.md`).

This is Jeff's fact about the actuator, and no sheet in either inbox states it.

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f02_vpa_clevis_on_plate.png`.
