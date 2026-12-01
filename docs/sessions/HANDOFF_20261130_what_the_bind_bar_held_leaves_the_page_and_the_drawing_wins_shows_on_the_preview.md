---
priority: low
depends_on: [an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d]   # one tolstack handoff at a time on the browser runner
model: opus   # tolstack apps/ work; the done check is a look at the merged page
hitl: false
---

# HANDOFF 2026-11-30 — what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview: Flip, a binding's optional fields and owner-not-in-set stay in the schema and the docs with no control on the page, and the Preview says when a drawing wins over a binding

Source: Jeff, 2026-11-30, answering
`docs/strategy/BRIEF_20261125_what_the_retired_bind_bar_held_needs_a_home_or_a_retirement.md`
(read it: the four gestures and their options). Asked "retire Flip, the
binding's optional fields and owner-not-in-set from the page, keeping them in
the schema and the docs, and show 'the drawing wins' on the Preview?", he
said: "ok I think. Orientation should be obvious from the normal vector." It
closes three issues:
`docs/issues/ISSUE_20261123_flip_has_no_place_in_the_features_form.md`,
`docs/issues/ISSUE_20261124_no_surface_writes_a_bindings_note_modifier_or_owner_part_since_the_bind_bar_retired.md`,
`docs/issues/ISSUE_20261124_owner_not_in_set_and_the_drawing_wins_note_have_no_surface_since_the_bar_went.md`.
Measured the same day: none of the three gestures appears in any of the 116
events of his log. Baseline: trunk plus the 11-30 chain. Scope:
`docs/ANNOTATION_SURFACE.md`, the Preview in `apps/viewer/`, any leftover
control or dead call site for the three gestures in `apps/annotate/`, their
tests, the brief's marker. Do NOT touch: the event schema, the fold, the
console verbs (`cmdFlip` and the writers stay, an agent script can still use
them), Jeff's binding log.

## Deliverables

1. **No control on the page for the three gestures**, and no leftover that
   half-offers one. What the page cannot do is not mentioned on the page.
2. **Orientation comes from the surface.** Where anything read a Flip to know
   which way a bound face points, say in the lesson what it reads now. Jeff's
   expectation is the face's own normal. If something still needs a Flip to
   be right, that is a finding for the lesson, not a control to bring back.
3. **`docs/ANNOTATION_SURFACE.md` lists each of the three once**: what it
   records, that the page does not write it, and how it can still be written.
4. **The Preview says when the drawing wins.** For a dimension that has both
   a citation and a binding, one short line in the Preview's own words that
   the value is the drawing's. No new chip anywhere else.
5. **The brief is marked consumed** (a blockquote directly under its H1
   beginning exactly `**CONSUMED 2026-11-30 — `), and the three issues are
   set `resolved`.

## Definition of done

- Fast tests for the Preview line; a browser check that the form and the row
  menus offer none of the three; each new check with its mutation spec.
- The merged page looked at, at two widths: the form, a row menu, and the
  Preview of a dimension with a citation and a binding. Shots in
  `docs/sessions/lessons/shots/<slug>/`.
- Lesson (`docs/sessions/lessons/LESSONS_20261130_what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview.md`):
  deliverable 2's answer; anything that still reads a retired field.
