---
priority: high
depends_on: [the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore]
model: opus   # a rule about whose word a binding is, in two folds, plus the form; checked with vision
hitl: false
---

# HANDOFF 2026-12-09 — the_same_faces_on_another_mesh_are_not_a_correction: Jeff was asked to tick a change the form cannot show him

Source: Jeff, 2026-12-09. The strategy session asked him to tick proposal
0192 on the pitch arm locating boss, to close the study row
`blade_root_boss_in_pitch_arm_bore` (`other_occurrence`). He opened
`http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_locating_boss&pane=1`
and saw (his screenshot):

| on the form | text |
|---|---|
| header | pitch arm locating boss · **checked** ✓ · Next |
| Faces | round · r 32.0000 mm · 4 segments |
| Suggested | round · r 32.0000 mm · 2 segments — coaxial with pitch arm, Ø64.00 vs Ø64.03 |
| Suggested | round · r 32.1920 mm · 4 segments — coaxial with pitch arm, Ø64.38 vs Ø64.03 |

"I clicked the checkmark because the other suggestions looked incorrect."
"The second (pitch arm locating boss) appeared correct, the two other
suggestions were weird sliver surfaces, though ... it's hard to tell exactly
which surfaces are selected because the blade itself has multiple concentric
layers ... buried inside of a transparent assembly." His tick wrote no event,
rightly: the set had not changed. The row is still open.

What he was being asked for, measured 2026-12-09 in
`C:\workspace\tolstack\data\inbox\feature-identity\`:

| event | mesh | faces | areas | centroids |
|---|---|---|---|---|
| 0162, his accept (2026-12-03) | design blade `bb3745d2…` | 1060, 1061, 6439, 6440 | 1704.00, 1704.00, 1662.24, 1662.24 | (85.53, ∓20.37, 0), (85.58, ∓20.17, ∓0.16) |
| 0192, agent, high (2026-12-04) | blade 1's own `a8845282…` | 1060, 1061, 8742, 8743 | the same four | the same four |

The same four surfaces, on the mesh file the study poses. Nothing in the
scene or the form differs between them, and 0192 is not among the form's
suggestion lines. Under the 2026-12-02 rule a high proposal on a feature Jeff
bound is a "suggested correction" and waits for his tick; here there is no
judgement of his to correct.

Decided by the strategy session 2026-12-09 (Jeff's to overrule; the walk
prints it): **a proposal that names the same surfaces as the standing
binding, on another mesh of the same part, is not a correction. It stands on
that mesh without a tick**, and the feature stays checked, because the
surface Jeff checked is the surface used.

Baseline: `integration` with the handoff in `depends_on` merged. Scope:
`tolerance_stack/feature_identity.py` and the frames builder's read of it,
`apps/annotate/` (the fold in `binding_state.js`, the form, the suggestions),
their tests, `docs/ANNOTATION_SURFACE.md` ("A high proposal stands until Jeff
says otherwise"). In `tolerance_stack/` nothing else: `feature_dof.py`,
`body_propagation.py`, `kinematic.py` and the topology files belong to
tonight's other handoffs. Not `apps/viewer/views/kinematic.js` or the sheet's
files. Never write to Jeff's live log; reproduce on a scratch copy of the data
on a spare port, never 8000.

## Deliverables

1. **The rule, in both folds** (Python and the browser's): a `high` proposal
   whose faces match the standing binding's one for one (same count, each
   face's area and centroid in the part's own frame within the mesh's
   tolerance) on another mesh of the same part stands as that feature's
   binding on that mesh. Jeff's event is untouched and still says what he
   bound; the feature reads checked. State the match tolerance from measured
   pairs, not a guess, and say what happens when only some faces match (it is
   then a correction, as today).
2. **Every waiting correction, sorted by the rule**: 0180, 0181's kind, 0191,
   0192, 0195 to 0198, 0209 and any other high proposal on a feature Jeff
   bound. A table: same surfaces on another mesh (stands now) or different
   surfaces (still his tick), with the evidence. The strategy session expects
   0191, 0192 and 0195 to 0198 to be the first kind ("your bindings, redone
   on blade 1's own meshes"); check each, do not trust that.
3. **A real correction shows what differs.** Where the suggested set differs
   from the bound one, the form says so in a few everyday words and the scene
   lights the faces that would be added and dropped. A tick on a set that has
   not changed is not offered as if it would do something.
4. **The two suggestions Jeff found wrong.** Say what "r 32.0000 · 2
   segments" and "r 32.1920 · 4 segments" are and which rule offered them. A
   suggestion that is a subset of the faces already bound is not offered. For
   the other, if no honest rule separates it from a good suggestion, say so
   and leave the ranking alone; any threshold is measured over every
   feature's suggestions in the live log, before and after counts in the
   lesson.
5. **Which solid a face is on is readable in the form**: each line of the set
   names its solid in plain words where the mesh carries a name, else by
   number, and hovering a line lights that face alone. The larger answer, a
   view per suggestion, is `a_suggestion_opens_on_its_own_view`; do not build
   it here.

## Definition of done

- On a scratch rebuild, with no new event from Jeff:
  `blade_root_boss_in_pitch_arm_bore` is no longer `other_occurrence`; its
  kind and figure at both stops are in the lesson, with the table of
  deliverable 2.
- On the merged tree over the scratch copy, looked at with vision: the boss's
  form (checked, no pending correction), and one real correction showing what
  differs. Shots in
  `docs/sessions/lessons/shots/the_same_faces_on_another_mesh_are_not_a_correction/`.
- Jeff's live log untouched: its digest before and after.
- Default tier, both fast node tiers, the browser runner with `--only` for
  each suite you changed; value-level tests of the rule on 0162/0192 and on a
  pair that must stay a correction (0179 against 0180).
- Lesson (`docs/sessions/lessons/LESSONS_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md`):
  the match tolerance and where it came from; which corrections still wait
  for Jeff, each with its link.
