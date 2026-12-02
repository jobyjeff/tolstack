---
priority: high
depends_on: []
model: opus   # tolstack apps/ work, judged by looking at the page
hitl: false
---

# HANDOFF 2026-12-01 — the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows: three defects Jeff hit while binding

Source: Jeff's note `20261201T180553_55uobx`, spot checks of the binding form
on the merged page. Binding is on the critical path of the feature solver
(`docs/SCOPE_end_stop_feature_solver.md`, row S12): Jeff has a list of
surfaces to accept or pick tomorrow, and these three slow every one. Baseline:
trunk. Scope: `apps/annotate/`, the shell code in `apps/viewer/` that owns the
divider between the left column and the pane, their suites. Do NOT touch:
`tolerance_stack/`, `scripts/` other than test runners, `docs/topologies/`,
the binding log `C:\workspace\tolstack\data\inbox\feature-identity\` (the
browser suites use their own private folder).

**Nothing else.** No new control, no restyle, no rearrangement. Scope row O7.

## Deliverables

1. **The form's resize bar works, and the form and the structure view each
   keep their own width.** Jeff: "The resize bar is broken (fixes the menu too
   narrow). Once you return to the structure view the element gets very wide,
   implying my dragging operations were being applied behind the scenes to the
   structure view while the select menu was active." Reproduce first: open a
   feature's form, drag the bar, tick or X back to the structure view. Then: a
   drag while the form is open resizes the form, live; the structure view's
   width is what it was before the form opened; the form's own width is
   remembered for the next form. State where each width is stored.
2. **The 3D view does not move when a feature's form opens.** Jeff: "The way
   the 3d canvas repositions (attempts to reframe the component you're
   binding?) is very jarring and not helpful. Give an option to disable
   (disable by default for now, maybe we'll revisit it later)." Off by
   default: opening a form, picking a face, ticking or cancelling leaves the
   camera exactly where the reader put it. One option turns the reframing back
   on, where the pane's other view options are; it is remembered. Name every
   path that moved the camera during binding and what each does now.
3. **The preview glow lights one instance.** Jeff: "The select preview glow
   still hilights the same face on all instances of the given part you're
   selecting." Hovering a face lights that face on the instance under the
   pointer only. What is written is unchanged: a binding is still the part's
   face, shared by every instance, and the bound state still shows on all of
   them. If the glow on every instance was deliberate somewhere (a handoff or
   a test says so), quote it in the lesson and keep that behaviour for the
   bound state only.

## Definition of done

- Each of the three reproduced on the merged page before the change and shown
  fixed after it, at 3840 × 2160 and 2560 × 1300, with shots in
  `docs/sessions/lessons/shots/the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows/`.
  Item 2 is a filmstrip (`node scripts/filmstrip.mjs`), since it is about
  movement. Read every shot before citing it.
- The exploratory click-around `CLAUDE.md` asks for, on the real projection:
  open and close five different features' forms, drag the bar in each state,
  orbit between picks.
- Tests: a browser check per item (the widths after a drag in each state; the
  camera matrix before and after opening a form with the option off and on;
  the count of lit instances on hover of a part used more than once). Each
  guard has its mutation spec. The two fast node tiers, the browser runner
  with `--only` for the suites you changed, default pytest.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows.md`):
  the cause of each, in one line; where the widths and the option are stored.
