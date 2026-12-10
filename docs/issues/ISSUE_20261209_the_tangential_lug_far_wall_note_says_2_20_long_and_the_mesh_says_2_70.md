---
type: chore
priority: low
status: deferred
area: topology/v2 notes
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261209_the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore.md
class: topology_note_drift
defer_until: 2027-01-09
resolution: deferred (triage 2026-12-10): low by default, 30 days
---

# The tangential link lug's far-wall note says 2.20 long; the mesh says 2.70

`docs/topologies/topology_vpa_end_stop_v2.json`, node
`pitch_plate_tan_link_straight_bushing_bore`: "faces 1370 and 1371, diameter
8.520, 2.20 long". On the 215735-001 mesh (`0d6f23ee…`) the two faces fit as
one Ø8.520 cylinder **2.700** long (`feature_geometry.feature_size`). The
pitch link node's 2.20 for 1380/1381 is right. The note was probably copied
from the pitch link node. Bound since 2026-12-09 (proposal 0203), the frame
carries 2.70, so only the prose is wrong. A note is a measurement of a mesh and no
test reads it, so nothing flags this: fix the word.
