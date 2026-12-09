---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-08 — the_clocking_bolts_carry_both_clearances_into_the_propagation: a part held by two fastener patterns on two parts is a shape the propagation knows

Source: `docs/issues/ISSUE_20261204_the_clocking_bolts_held_by_two_patterns_stop_the_arms_clocking_row_in_the_propagation.md`
(med, `class: unresolved_loop`). Triage sweep 2026-12-08. Baseline: tolstack `master` at
`f8e62243` or later, which carries `a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes`
(the zone on `pitch_arm_clocking_fastener_clearance`: `two_supports`, `axis_two_points`, 0.0177 at
each clocking hole, span 66.81). Scope: `body_propagation.py` (its holding table) and its tests,
plus the authored records only if the new shape needs a field it lacks. Do not touch `zone_rules`
or the blade-root clocking frame (`ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`
is its own issue).

## The call, made here (triage, 2026-12-08)

The issue went to `audience: strategy` with two options. Triage takes **option 1**, because it is
already authored: the note on `pitch_arm_clocking_holes_on_blade_root` says "the joint's play is the
bolts' two clearances". So a part held by one `pattern` fit on each of two parts is a holding shape:
the bolts move with whichever side holds them, and each clearance row adds its own turn to the
arm-about-root rotation. Option 2 (a press fit on one side) needs a ruling Jeff has not made and is
not taken. Until the blade-root row's frame is fixed, only the arm-side clearance carries a zone;
the shape must still be the two-sided one, with the root side contributing nothing until it has one.

## Deliverables

1. **The holding shape.** Teach `body_propagation`'s holding table a part held by two `pattern`
   fits on two different parts (the clocking bolts: `clocking_bolts_nas6304u10d`, held by
   `blade_root` and `pitch_arm`). The deviation reaching the bolts passes through; each side's
   clearance row is a term of the joint's turn. A part held by two patterns where one side is a
   press/ruled fit is not this shape — leave it refused, with its current reason.
2. **The arm's clocking row reaches the stack.** With the shape in place, the
   `unresolved_loop` refusal for `clocking_bolts_nas6304u10d` is gone and
   `pitch_arm_clocking_fastener_clearance` contributes to the pitch stack at both stops.

## Definition of done

- The row's size matches the hand figure in the issue: **±0.0304 deg** of pitch at each stop
  (0.0354 / 66.81 rad × 57.2958), within rounding. Quote the derived number and the stack total
  before and after.
- A value-level test for the two-pattern shape (both sides contributing, and one side without a
  zone contributing nothing), and a test that the press/ruled one-side case is still refused.
- Full suite green: `PYTHONIOENCODING=utf-8 venv-win/Scripts/python.exe -m pytest -q`. Note:
  `tests/test_zone_rules.py` and `tests/test_body_propagation.py` read the main checkout's
  `data/` frames, so their `[real]` checks skip or read stale data in a worktree — say which you
  ran where.
- Resolve the source issue with a `resolution:` naming the derived number.
- Lesson (`docs/sessions/lessons/LESSONS_20261208_the_clocking_bolts_carry_both_clearances_into_the_propagation.md`):
  the shape's rule as written, the numbers, and any other part the new shape now resolves (list the
  refusals that went away).
