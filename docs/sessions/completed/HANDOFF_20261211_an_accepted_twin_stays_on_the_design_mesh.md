---
priority: med
depends_on: []
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — an_accepted_twin_stays_on_the_design_mesh: accepting a correction whose faces twin the bound mesh keeps the feature where Jeff bound it

Source: two issues of class `form_arms_one_mesh`, whose program
(`a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`) landed on master
2026-12-11:

- `docs/issues/ISSUE_20261210_accepting_a_twinned_pitch_link_correction_moves_the_feature_onto_the_instrumented_mesh.md` (med);
- `docs/issues/ISSUE_20261210_what_a_set_on_another_mesh_of_the_part_still_does_not_reach.md` (low; row 1 only).

Read both in full. Baseline: master at the 2026-12-11 batch merge. Scope:
`apps/annotate/app.js` (`editPlanFaces` and the accept path), the Python
ratification check (`_answers`) and the fold, their tests. Do NOT touch
`apps/viewer/` (owned today by `the_grid_is_the_checklist`) or the scene's bound
marks, and do not write to Jeff's live feature-identity log — test on a scratch
log.

## The call triage made (check it, don't just obey it)

The 2026-10-01 ruling (`ISSUE_20260930_blade_1s_pitch_link_is_the_instrumented_546293_002.md`)
already decides which mesh a feature belongs on: the design part (213862-002,
`b221f534`), not blade 1's instrumented `546293-002` (`99d065c9`), "long term the
design geometry is wanted". Today, accepting proposals 0195/0196 (faces on
`99d065c9` that twin faces on the design mesh exactly) **moves** a feature Jeff
bound on the design mesh onto the instrumented one, because a `ratifies` must bind
the proposal's own `(sha, face)` keys and an event is on one mesh.

**Decision:** when every face of an accepted set twins a face on the feature's
currently bound mesh, the accept keeps the feature on the bound mesh. The
ratification records the proposal as answered (it names the proposal id and the
twin pairing it was matched through), and the fold applies the twinned faces on
the bound mesh. When the faces do not all twin, behaviour is unchanged (the set
goes where the proposal's faces are).

**Rejected alternative:** keep writing the proposal's own keys and add a second
event that moves the feature back. Two events for one click, and a window where
the fold reads the wrong mesh. Also rejected: deciding per click in the UI — the
ruling already answered the question.

If `_answers`' refusal turns out to guard something this breaks (read why it was
added first), stop, write what it guards in the lesson, and leave the change
unmerged for review rather than weakening it.

## Deliverables

1. The accept path above, in both the page and the Python check, with the
   proposal still counted as answered (so BIND lists stop counting it).
2. **Row 1 of the second issue:** the old same-mesh proposals (0010, 0013, face
   140 on 213862-002) are answered by the same accept when their faces all twin
   faces of the accepted set, so they don't read "takes out 1" afterwards. The
   issue recommends answering them `rejected`; if the decision above keeps the
   set on the design mesh, they may instead read as agreeing — pick, and record
   which and why.
3. Rows 2–4 of that issue stay out of scope. That issue is back-linked to this
   handoff and closes when it completes, so file rows 2–4 as one new issue
   (`audience: strategy`, class `form_arms_one_mesh`) before you finish, and say
   so in the old one's addendum.

## Definition of done

- On a scratch copy of the log, accepting 0196 leaves
  `pitch_link_lower_race_bore` on `b221f534` (quote the fold before and after),
  and 0010/0013 no longer count as open.
- Tests for the twin-all, twin-some and no-twin cases; default tier and the
  annotate fast tier green.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_an_accepted_twin_stays_on_the_design_mesh.md`):
  what `_answers` guards and how the change keeps it.
