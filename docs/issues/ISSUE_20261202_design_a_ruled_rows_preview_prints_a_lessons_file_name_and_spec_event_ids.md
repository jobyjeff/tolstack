---
type: chore
priority: med
status: deferred
area: design
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
class: internals_on_a_user_surface
defer_until: 2026-12-18
resolution: triage 2026-12-04: design call (fold vs shorter notes) for strategy; med beyond budget of 3, deferred 14d; class has no program, so a date
audience: strategy
---

# Design: a ruled row's Preview prints a lessons file name and spec-event ids

Seen in the review of `the_december_2_rulings_are_entered` (2026-12-02), on
that handoff's own shot
`docs/sessions/lessons/shots/the_december_2_rulings_are_entered/02_ruled_ball_joint.png`
(`pitch_link_lower_ball_joint` selected on the v2 topology page).

The Preview renders the edge's `note` and its citation's `note` in full, as
always-visible prose. For the 18 ruled edges the handoff authored, those notes
carry internal names a reader cannot act on:

- `RULINGS_20261202_end_stop_values.md row 5`, a lessons file name;
- `event 20261201-rbc-aerospace-plain-bearings-2008-agentmanual-v0-play-and-torque`,
  a spec-library event id;
- `spec library absence radial_play`, a field name.

Together that is about 900 characters of always-visible text under one row.
Two named rules apply: no internal file or module name in user-facing copy,
and an always-visible block of at most one line, with provenance folded behind
one collapsed line. Jeff's own words ("yes, model with zero play") and the
sheet's name are what the reader needs. The ids belong behind the fold.

This is the same class as
`ISSUE_20261117_design_a_joints_preview_prints_a_handoff_name_and_a_raw_kind_word.md`
(the joint preview), on the edge preview. The notes are authored data, so the
fix is either a fold on the Preview's note blocks or shorter notes, which is
for whoever takes it to choose. Non-blocking.

## Strategy disposition, 2026-12-11 (burndown #8)

Routed to batch 3's page handoff (named in the batch 2 reviewer's handoff): Jeff's copy rule already decides it, no internal names on a page.
