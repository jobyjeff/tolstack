---
priority: high
depends_on: []
model: opus
hitl: false
---

# HANDOFF 2026-12-10 — a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form: the form never opens empty over a standing set, and never rejects what it hid

Source: the 2026-12-10 triage sweep. Three live issues share one shape: the feature form arms one
mesh of the part (the alias mesh, which the page draws), so a proposal whose faces are on
**another** mesh of the same part is invisible in it.

- `docs/issues/ISSUE_20261210_an_unchecked_feature_whose_faces_are_on_another_mesh_opens_with_an_empty_set.md`
  (**high**). Walking the Unchecked run with Next on a scratch copy (`data/scratch/view1210`),
  `blade_root@blade_root_pitch_arm_shoulder` (proposal 0194) and
  `blade_root@blade_root_outboard_bearing_seat` (0189) opened with Faces empty. The tick read the
  empty set as a let-go and wrote `rejected` (scratch events 0211, 0212). `openEdit` keeps only
  `known.faces.filter((f) => f.source_step_sha256 === sha)`.
- `docs/issues/ISSUE_20261210_a_feature_standing_on_blade_1s_mesh_opens_an_empty_form.md` (med):
  the same two features from the other direction. They stand only on an agent proposal on blade
  1's mesh (`a8845282…`), while the form and the scene use the design blade (`bb3745d2…`).
- `docs/issues/ISSUE_20261209_a_correction_on_another_mesh_of_the_part_never_reaches_the_form.md`
  (med): five real corrections on blade 1's instrumented meshes. These are proposals 0195, 0196,
  0197, 0198 and 0190. `editSuggestions` (`apps/annotate/app.js`) filters them out by `e.sha256`,
  so Jeff is asked to tick something he cannot see.

Baseline: master after the 2026-12-10 batch merge (`ec3e3f8e` or later), which carries
`a_suggestion_opens_on_its_own_view` (its Next guard no longer writes on an empty set over a held
feature) and `the_same_faces_on_another_mesh_are_not_a_correction` (the restating rule
`feature_identity.restating_proposal` and `VA.drawnFaces`). Read both of their lessons first.
Scope: `apps/annotate/` (form, suggestions, tick), and whatever `apps/viewer/` helper the pairing
needs. Do NOT change which mesh the scene draws at the posed occurrence. Arming blade 1's mesh in
the scene is what that handoff's review reverted (round 1, blocker 1), because it broke the
pitch link's framing.

## Deliverables

1. **The tick never rejects a set the form did not show.** When the form's set is empty because
   the standing faces are on another mesh, ✓ must not write `rejected` for the standing proposal.
   This is the high and it lands first, on its own if needed. Name every path that writes a
   let-go from an empty set: the tick, Next, and keyboard shortcuts.
2. **A standing proposal on another mesh is shown, not hidden.**
   **Decision (triage, recorded so review can check it):** take option (a) of both med issues
   together.
   - Show the standing proposal's faces on the drawn mesh through the fingerprint pairing the
     restating rule already uses (area and centroid, twin per face).
   - Where no face pairs, list the proposal as a line of the form that names its mesh in plain
     words. Taking that line re-arms the form on that mesh with the proposal's faces as the set.
   **Rejected alternatives:** having the agent propose only on the alias mesh
   (`propose_bindings.py`) does not cover the five real corrections, which genuinely name other
   surfaces. Drawing blade 1's mesh in place of the alias has already been reverted once.
   Name every surface the fact reaches: the form's set line, the suggestions list, Next's
   Unchecked walk, and the per-suggestion view from `a_suggestion_opens_on_its_own_view`. Say
   which you deliberately leave alone.
3. **Walk it.** On a scratch copy of the main checkout's data (never the live log), Next through
   the Unchecked run. 0189 and 0194 open with their faces shown. Each of 0195–0198 and 0190 shows a
   line that can be taken. Taking one and ticking writes the expected event. Shots go in the
   lesson's shots folder.

## Definition of done

- The walk above, with shots and the scratch event ids it wrote.
- Tests per CLAUDE.md's tier table for a tactical session: the default pytest tier once, the two
  fast node tiers, the browser runner `--only` for each suite you added or changed (this includes
  `--only "the annotate pane's browser check"` for scene wiring), and the witness runner once with
  `--only` for every spec you added or changed.
- All three issues carry `status: resolved` with a one-line resolution, or a dated addendum
  saying what remains.
- Lesson (`docs/sessions/lessons/LESSONS_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md`):
  how the pairing chose twins (and the rows that did not pair), and what the form now says on
  each path.
