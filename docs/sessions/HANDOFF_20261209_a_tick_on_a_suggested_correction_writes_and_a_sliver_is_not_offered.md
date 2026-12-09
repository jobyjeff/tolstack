---
priority: high
depends_on: [the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore]
model: opus   # the diagnosis is the work; binding form and scene, checked with vision
hitl: false
---

# HANDOFF 2026-12-09 — a_tick_on_a_suggested_correction_writes_and_a_sliver_is_not_offered: Jeff ticked the locating boss and nothing was recorded

Source: Jeff, 2026-12-09, after ticking two surfaces the strategy session
asked for: "ticked both ... the second (pitch arm locating boss) appeared
correct, the two other suggestions were weird sliver surfaces, though I
should also note it's hard to tell exactly which surfaces are selected
because the blade itself has multiple concentric layers (metallic root,
composite etc) and it's all buried inside of a transparent assembly."

Measured 2026-12-09 14:40 in `C:\workspace\tolstack\data\inbox\feature-identity\`:

| what Jeff did | what the log holds |
|---|---|
| ticked the gas-spring mount's ring grooves (`vpa_pitch_linkage`, `gas_spring_mount_bushing_bore`) | `0201_gas_spring_mount_bushing_bore_bound.json`, 22:19:38Z, `annotate-app:jeff` |
| ticked the locating boss at `http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_locating_boss&pane=1` | **nothing**. The feature's events are still 0131 (proposed), 0162 (his accept, on another blade's mesh) and 0192 (proposed, high, blade 1's own mesh `a8845282…`, "Solid 2 and its duplicate, solid 29") |

So the study row `blade_root_boss_in_pitch_arm_bore` still stops as
`other_occurrence`, and Jeff believes he closed it.

Baseline: `integration` with the handoff in `depends_on` merged. Scope:
`apps/annotate/` (the form, the suggestions, their tests),
`docs/ANNOTATION_SURFACE.md`. Do NOT touch `apps/viewer/views/kinematic.js`
or the sheet's files (owned tonight by `the_page_counts_what_the_features_leave_open`
and `the_study_prints_as_one_sheet`), `tolerance_stack/`, or Jeff's live log:
reproduce on a scratch copy of the data served on a spare port, never 8000.

## Deliverables

1. **Reproduce the tick that wrote nothing.** On a scratch copy of the log,
   open that address, do what a reader would do to take the suggestion that
   looks right, and tick. Find which of these it is and say so with a
   filmstrip: the press wrote no event; it wrote one the fold then dropped;
   the form showed the suggestion as already bound so no tick was offered; the
   tick was on a different control than the one that writes. Then fix it so
   that taking a suggested correction and ticking writes one event holding the
   whole set, and the form says at once that it wrote
   (`docs/ANNOTATION_SURFACE.md`, "A press that writes says so at once").
2. **The same check on every suggested correction now waiting** (a high
   proposal on a feature Jeff bound: 0180, 0181's kind, 0191, 0192, 0195 to
   0198, 0209 if it is one): each can be taken and ticked on the scratch
   copy, and each writes.
3. **The two sliver suggestions on the boss.** Say what the two faces were,
   which rule offered them (a proposal, a contact row, a mating rank) and why
   they ranked beside the real boss. A face that is a sliver of the feature it
   is offered for is not offered above a face that fits it. Any threshold is
   measured over every feature's suggestions in the live log (before and
   after counts in the lesson); if no honest rule separates them, say so and
   leave the ranking alone.
4. **Which solid a face is on is readable in the form.** Jeff could not tell
   which of the blade root's concentric layers a selected face belonged to.
   Each face in the form's set names its solid in plain words where the mesh
   carries a name, else by number, and hovering a line lights that face alone.
   The larger answer, a view per suggestion, is
   `a_suggestion_opens_on_its_own_view`; do not build it here.

## Definition of done

- The cause of the unrecorded tick, in one sentence, with the filmstrip
  (`node scripts/filmstrip.mjs`) before and after the fix, looked at.
- On the merged tree over a scratch copy of the data: the boss's correction
  taken and ticked, the new event's file name and verdict printed, and the
  study row `blade_root_boss_in_pitch_arm_bore` after a scratch rebuild.
- Jeff's live log untouched: its digest before and after.
- Default tier, both fast node tiers, the browser runner with `--only` for
  each suite you changed; a browser check that fails on the old behaviour.
- Lesson (`docs/sessions/lessons/LESSONS_20261209_a_tick_on_a_suggested_correction_writes_and_a_sliver_is_not_offered.md`):
  the one line Jeff needs to redo his tick on 8000, if the fix means he must.
