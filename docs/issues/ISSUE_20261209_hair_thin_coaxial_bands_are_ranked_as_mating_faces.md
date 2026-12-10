---
type: feature
priority: low
status: deferred
area: annotate/suggestions
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md
defer_until: 2027-01-09
class: feature_model_gap
resolution: deferred (triage 2026-12-10): low by default, 30 days
---

# Hair-thin coaxial bands are ranked as mating faces

Jeff, 2026-12-09, on the pitch arm locating boss: two of the form's
suggestions "were weird sliver surfaces". Measured on both blade meshes:

| line | faces (design blade / blade 1) | solid | area each | length along the axis | where |
|---|---|---|---|---|---|
| r 32.0000 · 2 segments | 6666, 6667 / 8969, 8970 | 19 / 31 | 3.03 mm² | about 0.03 mm | x 110.5, 25 mm past the boss |
| r 32.1920 · 4 segments | 1016, 1018, 6407, 6408 / 1016, 1018, 8710, 8711 | 2 and 17 / 2 and 29 | 2.68 mm² | about 0.03 mm | x 110.4 |

The boss itself is 1060/1061 and 6439/6440 (8742/8743 on blade 1): 1704 and
1662 mm², about 17 mm long. Both lines come from the mating rank
(`AA.rankMatingFaces`, reason "coaxial with pitch arm, Ø64.00 vs Ø64.03"):
each is a real CAD face, coaxial with the pitch arm's bound bore and within
its diameter tolerance. Neither is a subset of the bound set; the form already
leaves a suggestion out when the set holds all its faces.

Handoff `the_same_faces_on_another_mesh_are_not_a_correction` left the ranking
alone, as its deliverable 4 allows: a separating rule was not measured over
every feature's suggestions in the live log, and a threshold without that
count is a guess. Since that handoff each line names its solid first, so the
two read "solid 31 · round · r 32.0000 mm · 2 segments" and "solids 2, 29 ·
round · r 32.1920 mm · 4 segments" beside the bound "solids 2, 29 · round ·
r 32.0000 mm · 4 segments".

**A candidate rule:** a cylinder whose extent along its axis is below the
mesh's linear deflection (0.1 mm on these meshes, `provenance.json`'s
`linear_deflection_mm`) is an edge band, not a seat, and is not ranked as a
mate. Before adopting it, run the mating rank for every feature of both
models over the live log and count the rows it removes and the bound faces it
would have hidden (a bound face this short would be its own finding).
