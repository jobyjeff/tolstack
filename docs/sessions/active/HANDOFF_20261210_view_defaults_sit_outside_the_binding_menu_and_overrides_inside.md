---
priority: med
depends_on: [the_display_buttons_act_and_the_active_path_is_one_heavy_line, a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-10 — view_defaults_sit_outside_the_binding_menu_and_overrides_inside: the binding view controls, laid out as Jeff designed them

Source: Jeff's forge note `20261210T143025_hu14bf` (2026-12-10): "the new
'suggested view' features are a bit clunky ... when you first enter the face
binding context menu, there's only a button that says 'same view', which does
nothing other than make a second button visible, which goes to suggested view.
There's a second set of controls under the play controls. My intent was that the
settings outside the context menu would control what happens by default when you
enter the context menu (snap to view, other parts display, section etc), and then
within the context menu, a second set of controls that are only active with that
context menu. Hence you can adjust the default behavior, plus make adjustments
for individual cases where the suggested/default settings don't work well for a
particular binding." Plan of record: `docs/PLAN_many_streams.md`, acceptance line
A7. Baseline: `a_suggestion_opens_on_its_own_view` (on trunk since the
2026-12-10 batch merge) plus the two handoffs in `depends_on` (they edit the same
apps; this one waits on them only to avoid colliding). Scope: `apps/annotate/`
(the form, the right-click menu, `feature_view.js`, `commands.js`), the pane's
Display controls, `docs/ANNOTATION_SURFACE.md` ("A feature's view"), their tests.
Do NOT touch the map, the grid, the topology files or the solver.

## What exists (read it before designing)

- `AA.VIEW_SNAP_SETTING_LABEL` "Snap to the suggested view" (`apps/annotate/feature_view.js`)
  and `AA.BIND_FRAMING_SETTING_LABEL` "Frame the part being bound"
  (`apps/annotate/commands.js`) are pane settings. Snap is off by default.
- The 2026-12-10 review of that handoff listed what of Jeff's design was not
  built (`docs/issues/ISSUE_20261210_what_of_the_curated_view_design_is_not_built.md`):
  the view settings are in Display, not in the right-click menu; no agent writes
  a view yet; a saved view records the hidden parts, not each part's look; views
  do not roll; snap is off by default.

## Deliverables

1. **Two layers, one vocabulary.** Outside the menu: the defaults that apply
   every time a feature's form opens. Inside the menu (and the form): the same
   controls, acting on this one binding only, starting from the defaults. The
   controls, in Jeff's words: snap to the view, how the other parts are drawn,
   the section. Use the same words and the same order in both places.
2. **No button that only reveals another button.** "Same view" goes. Entering
   the menu shows the controls for this binding at once, each showing its
   current state. Every control changes the scene when pressed.
3. **An override is remembered for that binding** and shown as an override (a
   mark on the control, and a way back to the default). A changed default never
   rewrites a binding's override. Saving the view (the existing event stream,
   `C:\workspace\tolstack\data\inbox\feature-views\`) is how an override
   persists; say in the lesson whether the event's shape had to grow.
4. **Each part's look is part of a view**: shown, hidden, transparent, sectioned,
   per part, not only the hidden set.
5. **Camera moves stay eased, never a jump** (Jeff, 2026-12-09), including the
   move when a default is switched while a form is open.
6. **One place for the controls under the play controls.** Jeff found a second
   set there. Either they are the defaults (and are labelled and laid out as
   the same controls) or they go. No third set.
7. `docs/ANNOTATION_SURFACE.md`, "A feature's view", states the two layers in
   one table. That table is the only statement of the controls.

Left for later, named so nobody builds it here: a picture of each bound face in
the preview pane (wanted by Jeff, staged by the handoff that ends this batch);
an agent writing a view; views that roll.

## Definition of done

- On the served page after merge: open the form on a bound feature and on a
  suggested one. The menu shows the controls at once; each changes the scene;
  an override on one binding is still there after a reload and does not appear
  on the next binding; switching a default changes the next form opened and
  leaves the overridden one alone.
- Tests for the two layers and the override's persistence; default tier, the
  two fast node tiers, the browser runner `--only "the annotate pane's browser check"`,
  the witness runner once for guards added or changed.
- Click-around first, on the real projection; a filmstrip of entering the menu
  and of an override, under
  `docs/sessions/lessons/shots/view_defaults_sit_outside_the_binding_menu_and_overrides_inside/`.
- Lesson: the control table, what "same view" was for, and which of the five
  not-built items remain.
