---
type: bug
priority: med
status: resolved
area: annotate/form
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md
class: form_arms_one_mesh
handoff: docs/sessions/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md
---

# A suggested correction on another mesh of the part never reaches the form

The feature form arms one mesh of the feature's part (the one the part's
alias names, which is the mesh the page draws) and lists only the proposals whose faces are
on that mesh (`editSuggestions` in `apps/annotate/app.js` filters by
`e.sha256`). A proposal on a feature Jeff bound, naming **different** surfaces
on **another** mesh of the part, is therefore in no line of the form: he is
asked to tick something he cannot see or take.

Measured on the live log, 2026-12-09 (all still open, all on blade 1's own
instrumented meshes, where his binding is on the design part's):

| proposal | feature | his binding | why it differs |
|---|---|---|---|
| 0195 (high) | `pitch_link_lower_sphere_centre` | 0059, face 104 on 213862-002 | adds the ball's other half: one face matches 104 exactly, the second is 5.47 mm away |
| 0196 (high) | `pitch_link_upper_sphere_centre` | 0056, face 140 on 213862-002 | the same, plate end |
| 0197 (high) | `pitch_link_lower_race_bore` | 0175, four faces on 213861-002 | a different link part (546293-002); no face matches |
| 0198 (high) | `pitch_link_upper_race_bore` | 0145, four faces on 213861-002 | the same, plate end |
| 0190 (medium) | `blade_root_inboard_bearing_race` | 0210, two faces on the design blade | different surfaces on blade 1's mesh |

The 2026-12-09 restating rule (`feature_identity.restating_proposal`) takes
the proposals that name his very surfaces off this list (0191, 0192, 0209
stand now); these five are real corrections and still need his word.

**Options.** (a) List such a proposal as a line that, taken, re-arms the form
on its mesh with the proposal's faces as the set (the line says which mesh in
everyday words); (b) show it on the other mesh in the scene beside the bound
set; (c) leave the form alone and let `a_suggestion_opens_on_its_own_view`'s
per-suggestion view carry the mesh. Recommendation: (a), since it is a form
change of one line kind and ends the trap today; (c) builds on it.

## Resolution 2026-12-10

Resolved by handoff `a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`, option (a): 0190, 0195 and 0196 pair and are ordinary correction lines on the drawn mesh; 0197 and 0198 do not, and read `on 546293-002 · 2 faces`, which re-arms the form there when taken. Option (c) builds on it as the issue said. See `docs/sessions/lessons/LESSONS_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md`.
