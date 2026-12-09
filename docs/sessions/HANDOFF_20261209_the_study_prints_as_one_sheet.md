---
priority: high
depends_on: [the_page_counts_what_the_features_leave_open]
model: opus   # a designed, printable page Jeff sends to other engineers
hitl: false
---

# HANDOFF 2026-12-09 — the_study_prints_as_one_sheet: the one sheet Jeff can send

Source: scope of record, `docs/SCOPE_end_stop_feature_solver.md`, row S14:
"On the page; one sheet you can send". The page half is built; "the sheet is
not started" (review, 2026-12-04). It is the last deliverable of the effort:
what Jeff hands another engineer to say whether blade pitch at the two end
stops meets S461-261. What it needs that the page lacks is listed in
`ISSUE_20261204_a_past_first_order_row_has_no_resolved_figure_on_the_rail_and_the_sheet_needs_three_things_the_page_lacks.md`,
section 2.

Decided by the strategy session 2026-12-09 (the review's question 2, which
Jeff has not answered; the walk prints it for him to overrule): **the sheet
shows the feature study alone.** The first cut appears once, as one line
under the result ("first cut, 2026-10-16: …"), not as a column.

Baseline: `integration` with the handoff in `depends_on` merged. Scope:
`apps/viewer/` (a print view of the kinematic study and its stylesheet, tests,
fixtures) and `docs/`. Do NOT touch `tolerance_stack/`, the topology files or
Jeff's binding log. The sheet reads the projection as it is; a key it lacks
is filed, not added (provenance is already there as `composed.built_from`).

## The sheet, one page, in this order

1. **Title and one line of provenance**: the study, the model, the sweep run,
   the tree the study was built from, the date.
2. **The result, as one table**: each stop, the requirement, nominal, worst
   case and RSS, pass or miss and by how much.
3. **What the result leaves out**, in everyday words and counted: rows still
   open, grouped as the page groups them (a tick, a drawing, being built),
   and the exclusions by name (temperature, deflection under the gas spring,
   bonus tolerance, a datum's own form error, Monte Carlo: scope O1 to O6).
   A study with open rows says so beside the result, in the same size type as
   the result; it is never a footnote.
4. **The largest rows of each stop** (five each, or as many as fit): part and
   feature in plain words, the callout with its drawing and sheet, the
   contribution. Each drawing number is a link.
5. **The rulings the result stands on**, one line each (the ball joints' zero
   play, the pressed and clamped bushings, the composite position's lower
   segment bounding tilt only), with the date.

It prints on one landscape letter page from the browser's print dialog with
no setup, and reads the same on screen. It is reached from the study's page
by one control and by its own address, which the lesson states.

## Definition of done

- On the merged tree over a scratch copy of the data (spare port, never
  8000): the sheet for `vpa_end_stop_v2_blade_pitch_at_the_stops`, printed to
  PDF by the browser, is one page; the PDF and a screenshot are in
  `docs/sessions/lessons/shots/the_study_prints_as_one_sheet/` and you have
  looked at both. Every number on it equals the projection's.
- Jeff's UI rules: no sentence about the sheet itself, no internal names, no
  paragraph longer than two lines.
- Default tier, the two fast node tiers, the browser runner `--only` for each
  suite you added or changed.
- Lesson (`docs/sessions/lessons/LESSONS_20261209_the_study_prints_as_one_sheet.md`):
  the sheet's address, what did not fit on one page and what you cut.
