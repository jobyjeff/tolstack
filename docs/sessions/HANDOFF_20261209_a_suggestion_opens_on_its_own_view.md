---
priority: high
depends_on: [a_tick_on_a_suggested_correction_writes_and_a_sliver_is_not_offered]
model: opus   # design-sensitive 3D interaction; every step looked at with vision
hitl: false
---

# HANDOFF 2026-12-09 — a_suggestion_opens_on_its_own_view: each binding and suggestion carries the view that shows it, and Next steps through them

Source: Jeff, 2026-12-09. Checking a suggestion on the blade root he could
not tell which surfaces were selected: "the blade itself has multiple
concentric layers (metallic root, composite etc) and it's all buried inside
of a transparent assembly." His design, in his words:

> a couple sessions ago an agent made a .md file that had nice screenshots of
> every suggested bound surface, plus links into tolstack which pre-selected
> the feature in the structure menu. How about if we integrated this basic
> format directly into the app: basically the agent would provide a view
> setting (... to control camera position/orientation/zoom) along with the
> binding suggestion. In the binding context menu there would be a few
> settings, to enable/disable 'snap to suggested view', and another one that
> controls the view filter (show only the active part, show other parts as
> transparent, wireframe, etc). Then I could basically use the existing 'next'
> button to step through all the suggestions with a curated view for each.
> Also controls to save/update the curated view (so I could make adjustments
> and resave the view). This would also be very convenient for reviewing all
> the bindings for finished models (or after parts are swapped out etc)

And, the same day: "please add smooth animations when switching between
camera presets, it can be pretty jarring when the view suddenly jumps."

This pulls a binding feature in from scope row O7
(`docs/SCOPE_end_stop_feature_solver.md`); only Jeff does that, and he has.
Add it to the scope file as a new In row, dated, in his words.

Three additions by the strategy session, each for Jeff to overrule:

- **Every feature has a view from day one, derived from its faces**: only the
  solids its faces are on drawn solid, the camera looking at the faces from
  the side they are open to, framed on them. A saved view replaces the derived
  one. Otherwise the 200-odd bindings already in the log would have no view
  until someone authored each, and a hand-saved camera goes stale when a part
  is swapped while a derived one does not.
- **A view holds what is drawn as well as the camera**: which parts and solids
  are solid, transparent or hidden, and an optional cut plane. For a bore
  through bonded layers the camera alone cannot show the selection.
- **A saved view is its own immutable event, latest wins**, keyed by the
  feature, beside the binding events and never inside one, so re-binding a
  feature keeps its view and saving a view never rewrites a binding.

Baseline: `integration` with the handoff in `depends_on` merged. Scope:
`apps/annotate/`, `scripts/propose_bindings.py` (a proposal may carry a
view), the script that makes a BIND list's pictures,
`docs/ANNOTATION_SURFACE.md`, the scope file's new row, tests. In
`apps/viewer/` only what the shell needs to pass a message to the pane; never
`views/kinematic.js` or the sheet's files. Do NOT touch `tolerance_stack/` or
any existing event in `C:\workspace\tolstack\data\inbox\feature-identity\`.
Work on a scratch copy of the data on a spare port, never 8000.

## Deliverables

1. **The view record.** Camera (position, target, up, zoom) and what is drawn
   (per part or solid: solid, transparent, wireframe, hidden; an optional cut
   plane). Decide the frame it is stored in so it survives the assembly being
   re-posed in sweep mode, and say why in the lesson. One writer, one fold,
   the format in `docs/ANNOTATION_SURFACE.md`.
2. **The derived view**, for a feature with no saved one, from its bound or
   suggested faces. Look at it on at least: a bore inside the blade root's
   layers, a face on the pitch plate, a ball in its bearing, a hole pattern,
   the hub's bearing seat. Where the derived view does not show the faces,
   fix the rule, not the case.
3. **In the form**: opening a feature or a suggestion goes to its view when
   **Snap to the suggested view** is on. The setting sits in the binding
   context menu beside "Frame the part being bound" (say in the lesson
   whether the two are now one setting). A second setting there chooses how
   the other parts are drawn: only this part, others transparent, others
   wireframe. **Save view** writes the current camera and what is drawn as
   this feature's view; a saved view can be put back to the derived one.
4. **Every camera move the app makes is a short eased move, never a jump**:
   between camera presets, on Snap, on Next, on Frame. It stops at once when
   the reader takes the camera, and it never delays a click. Film it
   (`node scripts/filmstrip.mjs`).
5. **Next steps through them.** The existing Next, with the tree's filter on
   Unchecked, visits each suggestion on its own view; with a filter for every
   bound feature it walks a finished model's bindings the same way. The form
   says where in the run the reader is ("3 of 14").
6. **An agent's proposal can carry a view**, through
   `scripts/propose_bindings.py`, and a BIND list's pictures are taken from
   the same views the app opens, so the list and the app cannot disagree.
   Regenerate one existing list's pictures that way to prove it.
7. **Jeff's UI rules bind**: no sentence explaining a control, everyday words,
   nothing about the page itself.

## Definition of done

- On the merged tree over a scratch copy of the data, at 3840 × 2160, looked
  at with vision: the five features of deliverable 2 on their derived views;
  one saved, changed and re-saved; a filmstrip of Next across three
  suggestions and of one preset change. Shots in
  `docs/sessions/lessons/shots/a_suggestion_opens_on_its_own_view/`.
- The blade root's locating boss
  (`topology=vpa_end_stop_v2&node=blade_root_pitch_arm_locating_boss`): its
  view shows which layer the selected faces are on without touching the
  camera. One shot.
- The exploratory click-around `CLAUDE.md` asks for, before the checks.
- Jeff's live log untouched: its digest before and after.
- Default tier, both fast node tiers, the browser runner with `--only` for
  each suite you added or changed, the witness runner once for your new
  guards.
- Lesson (`docs/sessions/lessons/LESSONS_20261209_a_suggestion_opens_on_its_own_view.md`):
  the view format, where the derived view was poor and what you did, and what
  of Jeff's design you did not build.
