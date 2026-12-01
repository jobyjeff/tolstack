---
type: chore
priority: low
status: deferred
area: topology/v1
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets.md
defer_until: 2026-12-31
class: stale_doc_after_refactor
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# v1 still says no Slydring datasheet is in the pile

The 2026-11-30 handoff fenced v1's topology off ("Do NOT touch: v1's
topology"), so three v1 texts still say what stopped being true when the
Trelleborg catalogue was read for GR04WB328AT11 (spec event 0010):

| file | where | says |
|---|---|---|
| `docs/topologies/topology_vpa_pitch_linkage.json` | edge `pitch_plate_slide_bushings_to_piston_body`, `note` | "a GR04WB328AT11 datasheet; none in data/inbox/specs/" |
| `docs/topologies/topology_vpa_pitch_linkage.json` | node `gas_spring_mount_bushing_bore`, `note` | names the ring and its grooves; fine, but its edge's note above is stale |
| `docs/topologies/kinematic_study_vpa_pitch_linkage_blade_pitch_at_the_stops.json` | both checks' `excluded_terms`, the bushing-tipping entry | "neither the bushing's radial clearance nor the bushing length ... is cited anywhere yet" |

v2's slide edge now opens "Open. trelleborg_aerospace_gb_en.pdf ..." and says
what the catalogue gives (the wall, reference only; no bore). The fix is
v1's copy of that wording, or a pointer to v2's row. Any band ruling goes to
`ISSUE_20261201_the_bushing_tipping_band_needs_a_ruling_on_the_rings_spacing_and_the_reference_only_wall.md`.
