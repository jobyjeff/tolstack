---
type: feature
priority: med
status: deferred
area: viewer/stack-page
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20260922_stack_page_check_card_balance_sheet.md
class: layout_measurement_awaits_human_decision
todo: 20261007T161822_5nv2iw
resolution: class trigger `class:layout_measurement_awaits_human_decision` moved to 2026-11-20 -- class has no program (HANDOFF_20261016_class_triggers_resolve_through_a_program_registry, 2026-10-21) ; 2026-10-22 triage: ask failed the two-part task test (a design choice an agent must act on) -- needs/ask dropped, folded into BRIEF_20260916_topology_page_number_reach as an addendum; forge todo 20261007T161822_5nv2iw to be withdrawn; triage 2026-10-30: brief BRIEF_20260916_topology_page_number_reach consumed 2026-10-29 without curing this (the redesign did not touch the loose-stack page, so both questions about its results table stand; still a design choice for a strategy session, not a task for Jeff); reopened for re-triage; triage 2026-10-30: med beyond the per-repo budget, deferred 14 days to a date | woke 2026-11-15 -- date trigger passed; re-triage | re-deferred 2026-11-15 (triage) -- med beyond budget (tolstack's 3 went to two highs and the fits.json rail) | woke 2026-12-01: still live, both questions unanswered; med beyond budget (3/3), deferred 14 days
defer_until: 2026-12-15
---

# Two layout questions on the stack page's results table need Jeff's reading of the live page

`HANDOFF_20260922_stack_page_check_card_balance_sheet.md` carried an
interactive exception: the study pane's version of this restructure was
decided against Jeff's reading of a live page on 2026-09-16 and 2026-09-21,
and this one should be too — *build it, ship it behind the tests, and put the
open questions where his answer can land as a follow-up rather than as a
blocked session*. The session is over, so the questions need an owner that
outlives it. This is that owner.

Both are about the live `hub_bearing_thermal_fit_m1` page (sixteen checks) and
`tan_link_to_pitch_plate` (six checks over three paths, the widest live
example of a stack with both kinds of row — **five** of the seven live stacks
have both and therefore render group rows: `pitch_link_to_pitch_plate` 2/3,
`rotor_fastener_length` 9/1, `tan_link_to_pitch_plate` 6/3,
`tan_link_to_pitch_plate_take2` 1/1, `vpa_output_to_pitch_plate` 1/1. Only the
two thermal fits have checks and no paths. Corrected in review 2026-09-23;
the filing said "the only live stack with both", which matters here because
question 1 settles the shape of **five** pages, not one). Screenshots of
exactly what is being asked about are
in `docs/sessions/lessons/LESSONS_20260922_stack_page_check_card_balance_sheet*.png`.

## 1. One table, or two?

Checks and paths now share one table, because they are the same fold over the
same elements and printed the same five numbers under the same column names —
two tables would have been "two tables that look like the same thing and are
not", which is what the source issue ruled out. The single difference is that
a check was folded against a criterion and a path was not, and that is carried
by two columns a path leaves at `—` plus a group row saying why, once.

**If a path reads as "a check that forgot its verdict" rather than "a measured
span",** the group row is not carrying enough, and the answer is two tables
with deliberately *different* column sets rather than the two the page had
before. `tan_link_to_pitch_plate` is the page to read it on.

## 2. Is the corner belt on the row worth the two lines it costs?

Every M1 row is a clamped one-line label over up to four corner chips
(`chain lower_seat`, `stage hub_to_sleeve`, `temperature cold (-20 °C)`,
`k 0.8`). They are there because, within a seat, the generated label's first
forty characters are identical and the part that differs is at the
tail, which is exactly what a one-line clamp takes off — so without the chips
the sixteen rows are indistinguishable at a glance.

They are also the only reason a row is ~58 px rather than ~32 px: the sixteen
rows are 923 px of table with them and roughly 510 px without, so folding them
takes the page from 4,825 px to about 4,410 px. They are also the biggest
single contributor to the name column's 460 px, which is most of
`ISSUE_20260923_the_stack_pages_results_table_is_1240px_in_a_702px_scrollport.md`.

The session's read is that the chips are worth the 400 px. It is not the
session's call.

## Strategy disposition, 2026-12-11 (burndown #8)

Kept: loose-stack page, parked by scope O7; carries the results table's width too.
