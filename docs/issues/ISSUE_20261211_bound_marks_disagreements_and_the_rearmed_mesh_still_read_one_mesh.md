---
type: bug
priority: low
status: deferred
area: annotate/form
reporter: agent
audience: strategy
class: form_arms_one_mesh
found_by: docs/sessions/HANDOFF_20261211_an_accepted_twin_stays_on_the_design_mesh.md
defer_until: 2027-01-13
---

# Bound marks, disagreements and the re-armed mesh still read one mesh

Rows 2–4 of `ISSUE_20261210_what_a_set_on_another_mesh_of_the_part_still_does_not_reach.md`,
filed again on their own: that issue closes with handoff
`an_accepted_twin_stays_on_the_design_mesh`, which fixed only its row 1 (an
accept whose faces all twin the bound mesh now stays there, and answers the
old same-mesh proposals the set holds).

| site | what happens now | the decision it needs |
|---|---|---|
| The scene's bound marks (`AA.planBoundMarks`) | a feature bound only on blade 1's mesh (546293-002) draws no mark on the design blade, the mesh the page draws | marks read `VA.drawnFaces`, which pairs only a restated feature; twinning there means a pairing in the mark planner and the light resolver |
| A disagreement whose sets are on another mesh | each disagreeing set is filtered to the armed mesh (`editSuggestions`, `W.disagree`) and can read empty | no live case; the shape would follow the proposal path (`AA.twinFaces`) |
| The re-armed mesh's place in the scene | taking an "on <mesh>" line opens that mesh where the assembly records it; blade 1's instrumented link is drawn away from the posed pitch link, and the camera stays put unless Frame the part being bound is on | the 2026-12-01 camera rule; framing on take is a small reversible call to make with Jeff's view on it |

Since 2026-12-11 the first row is rarer: an accept on a feature bound on the
design mesh no longer moves it, so a feature lands on blade 1's mesh only when
it was bound nowhere (or there) when accepted.

Recommendation: the bound marks first — it is the only one with a live case
(a feature bound only on 546293-002 is invisible on the drawn blade).

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13; class form_arms_one_mesh's program landed 12-10, so a date.
