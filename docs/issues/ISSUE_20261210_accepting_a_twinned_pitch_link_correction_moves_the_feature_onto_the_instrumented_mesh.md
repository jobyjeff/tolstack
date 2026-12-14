---
type: bug
priority: med
status: resolved
area: annotate/form
reporter: agent
audience: strategy
class: form_arms_one_mesh
found_by: docs/sessions/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md
handoff: docs/sessions/HANDOFF_20261211_an_accepted_twin_stays_on_the_design_mesh.md
resolution: handoff completed 2026-12-11 -- closed automatically by dispatch when handoff `an_accepted_twin_stays_on_the_design_mesh` moved to completed/; not independently verified.
---

# Accepting a twinned pitch-link correction moves the feature onto the instrumented mesh

Found in review of `a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`
(2026-12-10). When every face of a set twins a face on another mesh of the
part, the tick writes **the faces they twin** (`editPlanFaces`,
`apps/annotate/app.js`). It has to: Python's `_answers` refuses a `ratifies`
that does not bind the proposal's own `(sha, face)` keys, and an event is on
one mesh. The lesson records this as a decision ("The accept goes on the
proposal's mesh, not the drawn one").

The consequence on the pitch link: proposals 0195 and 0196 name faces on
`99d065c9` (blade 1's instrumented link, 546293-002). Accepting either moves a
feature Jeff bound on the design mesh (213862-002, `b221f534`) onto the
instrumented one. On the tactical scratch log the fold reads
`pitch_link_upper_sphere_centre` on `99d065c9` 62/63 after 0217, and
`pitch_link_lower_race_bore` on `99d065c9` 80/81 after 0214.

That runs against the 2026-10-01 ruling recorded in
`ISSUE_20260930_blade_1s_pitch_link_is_the_instrumented_546293_002.md`: a
topology part names the design part, "the instrumented `546293-002` has a
proving ring built in, so it is not the geometry to show", and "long term the
design geometry is wanted". Where the faces twin exactly (0195, 0196), the
surfaces are the same in the part frame, so the move gains nothing and changes
what reads the binding:

- the scene's bound marks stop drawing on the design mesh (row 2 of
  `ISSUE_20261210_what_a_set_on_another_mesh_of_the_part_still_does_not_reach.md`);
- `scripts/fit_bound_features.py` fits per assembly occurrence of the bound
  mesh, so a feature moved to `99d065c9` is fitted at that mesh's occurrences,
  not the design mesh's. Not measured here.

Options for a strategy session:

- (a) For a twinned set, write the drawn mesh's twins as the binding, and
  answer the proposal by a rule that reads twins. This extends the restating
  rule (`feature_identity.restating_proposal`) from "the same surfaces Jeff
  bound" to "the same surfaces Jeff now ticks".
- (b) Keep the current write, and have `propose_bindings.py` refuse a
  pitch-link proposal on `99d065c9` whose faces twin the design mesh. The
  handoff already rejected "propose only on the alias mesh" for the
  non-pairing 0197/0198, but it may hold for the twinned case.
- (c) Accept the move, and update the ruling's note to say so.

Recommendation: (a). It keeps every binding Jeff makes on the mesh the page
draws, which is what the 2026-10-01 ruling asks for. It also closes the first
row of the sibling issue (the old same-mesh proposals 0010 and 0013 left open),
because the accept would then sit on their mesh.

## Addendum 2026-12-11 (handoff an_accepted_twin_stays_on_the_design_mesh)

Option (a), implemented. Where the feature is bound on the mesh the page draws
and every face of the set twins, the tick writes the drawn faces
(`AA.twinPlan`) and the accept names the pairs it was matched through
(`twins`: proposed face token -> bound face token). Python's ratification
check (`_answered_proposals`, via `_twinned`) counts a paired face as proposed
only when the two fingerprint alike (`face_matches`), so it still refuses a
human "agreeing" to a face nobody proposed. On a scratch copy of the log,
accepting 0196 leaves `pitch_link_upper_sphere_centre` on `b221f534` (140/141),
and 0195 leaves `pitch_link_lower_sphere_centre` there (104/105). A feature
bound nowhere, or bound on the other mesh, is unchanged: the set goes where the
proposal's faces are.
