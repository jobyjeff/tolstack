---
type: bug
priority: low
status: resolved
area: annotate/form
reporter: agent
audience: strategy
class: form_arms_one_mesh
found_by: docs/sessions/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md
handoff: docs/sessions/HANDOFF_20261211_an_accepted_twin_stays_on_the_design_mesh.md
resolution: handoff completed 2026-12-11 -- closed automatically by dispatch when handoff `an_accepted_twin_stays_on_the_design_mesh` moved to completed/; not independently verified.
---

# What a set on another mesh of the part still does not reach

Handoff `a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form` (2026-12-10)
shows a standing or proposed set on another mesh of the part in the feature's
form, on its twins (fingerprint pairing) or as a line naming the mesh. Four sites
it deliberately left alone, each needing a decision of its own:

| site | what happens now | why left |
|---|---|---|
| Old same-mesh proposals on a feature whose accepted correction moved the set to another mesh | Accepting 0196 writes faces 62/63 on 546293-002; 0010 and 0013 (face 140 on 213862-002, the same surface) stay open, and will read as a correction "takes out 1" against the new set | a ratification must bind the proposal's own (sha, face) keys, so one event cannot answer both meshes; whether to answer them as `rejected`, or to let the restating rule close them, is a fold decision |
| The scene's bound marks (`AA.planBoundMarks`) | a feature bound only on blade 1's mesh draws no mark on the design blade (the drawn mesh) | marks read `VA.drawnFaces`, which pairs only for a restated feature; twinning there means a pairing in the mark planner and the light resolver |
| A disagreement whose sets are on another mesh | each disagreeing set is still filtered to the armed mesh (`editSuggestions`, `W.disagree`) and can read empty | no live case; the shape would follow the proposal path |
| The re-armed mesh's place in the scene | taking an "on <mesh>" line opens that mesh where the assembly records it; blade 1's instrumented link (546293-002) is drawn away from the posed pitch link, and the camera stays put unless Frame the part being bound is on | the 2026-12-01 camera rule; framing it on take is a small, reversible call a strategy session should make with Jeff's view on it |

Recommendation: the first row matters most, since BIND lists count open
proposals. The simplest rule is for an accept on another mesh to answer, with
`rejected`, every open proposal whose faces all twin faces of the new set.

## Addendum 2026-12-11 (handoff an_accepted_twin_stays_on_the_design_mesh)

Row 1 is fixed: accepting 0196 on the design link writes faces 140/141 on
213862-002 (the twins), and the same tick accepts 0010 and 0013 (face 140,
inside the new set). They read as **agreeing**, not `rejected`: once the set
stays on the design mesh their face is in it, and a `rejected` would also bar
face 140 from ever being proposed for that feature again. Measured on a scratch
copy of the log: `pitch_link_upper_sphere_centre` folds bound on `b221f534`
140/141 with no open proposal (accepted 2, 10, 13, 196); the 0195 sibling
likewise (104/105; accepted 1, 8, 12, 195).

Rows 2–4 are out of that handoff's scope and are filed again as
`ISSUE_20261211_bound_marks_disagreements_and_the_rearmed_mesh_still_read_one_mesh.md`.
