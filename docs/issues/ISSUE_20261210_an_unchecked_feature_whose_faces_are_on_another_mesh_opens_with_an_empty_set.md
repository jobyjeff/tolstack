---
type: bug
priority: high
status: resolved
area: annotate/form
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261209_a_suggestion_opens_on_its_own_view.md
class: form_arms_one_mesh
handoff: docs/sessions/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md
---

# An unchecked feature whose standing faces are on another mesh opens with an empty set, and its tick rejects the proposal

Walking the Unchecked run with Next on a scratch copy of the data (2026-12-10,
`data/scratch/view1210`), two features opened with **Faces** empty although
they read "unchecked" and offer Unbind: `blade_root@blade_root_pitch_arm_shoulder`
(proposal 0194) and `blade_root@blade_root_outboard_bearing_seat` (0189). The
form arms the part's mesh, and the standing proposal's faces are on another
mesh of the part (blade 1's own), so `openEdit` keeps none of them
(`known.faces.filter((f) => f.source_step_sha256 === sha)`). The tick then reads
the empty set as a let-go and wrote `rejected` for each proposal (scratch events
0211, 0212). Shot: `docs/sessions/lessons/shots/a_suggestion_opens_on_its_own_view/07_unchecked_next_1.png`.

The handoff guarded Next (it no longer writes on an empty set over a held
feature); the tick itself still lets the feature go, and the form still shows
the reader nothing of what stands.

**Fix shape**: arm the form on the mesh the standing faces are on (as the
restating rule already reads the same surfaces across meshes), or list the
standing faces as the set's line with their mesh named, so ✓ ratifies rather
than rejects. Related: `ISSUE_20261209_a_correction_on_another_mesh_of_the_part_never_reaches_the_form.md`
(the same mesh filter, on a correction).

## Resolution 2026-12-10

Resolved by handoff `a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`: the form holds the standing faces as their twins on the drawn mesh, and an emptied or untouched set over faces it could not show writes nothing (`AA.planEditCommit` `unshown`). On a scratch log, 0194 and 0189 opened with their faces and Next accepted them on blade 1's mesh. See `docs/sessions/lessons/LESSONS_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md`.
