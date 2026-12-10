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

# A feature standing only on an agent's proposal on blade 1's mesh opens an empty form

Two blade-root features stand on high proposals whose faces are on blade 1's own
mesh (`a8845282…`), with no human event behind them:
`blade_root_outboard_bearing_seat` and `blade_root_pitch_arm_shoulder`. The form
arms the mesh the part's alias names, which is the design blade (`bb3745d2…`),
and the page draws only that mesh. So each form opens with an **empty set** and
lists nothing on the design blade. Emptying a set turns the standing proposal
down, so a tick there would reject a surface Jeff never saw. This was true
before handoff `the_same_faces_on_another_mesh_are_not_a_correction`. Its first
run armed blade 1's mesh instead, but the review reverted that (round 1,
blocker 1): it broke the pitch link's framing, because blade 1's mesh is not
the one the scene draws at the posed occurrence.

The restated features (0191, 0192, 0209) do not have this problem. There
`VA.drawnFaces` shows Jeff's own binding on the design blade. These two
features have no human binding to show.

**Options.**

- (a) Show the faces of a standing proposal on another installed mesh of the
  part through the fingerprint pairing the restating rule already uses: find
  each face's twin on the drawn mesh by area and centroid.
- (b) Have the agent propose on the alias mesh in the first place
  (`propose_bindings.py`), restating onto blade 1's mesh only where a value
  needs that occurrence.
- (c) Draw blade 1's mesh at its occurrence in place of the alias.

Recommendation: (a). It is display only, it reuses a measured rule, and it
needs no new event.

## Resolution 2026-12-10

Resolved by handoff `a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`, option (a): both features open on the design blade with their faces shown through the fingerprint pairing (4033/4034, 1079), and the tick writes the accept on blade 1's mesh. See `docs/sessions/lessons/LESSONS_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md`.
