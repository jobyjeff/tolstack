---
type: bug
priority: low
status: deferred
area: tests/browser
class: flaky_browser_suite
reporter: agent
found_by: docs/sessions/HANDOFF_20261125_the_pane_opening_browser_suites_are_green_every_run.md
defer_until: 2026-12-31
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# The form and menu suites still click the pane's handle on a swallowed 10s budget

Handoff `the_pane_opening_browser_suites_are_green_every_run` found why the
pane-opening suites went red on some runs. The click on `#pane-handle` waits for
Playwright's actionability checks, and those wait on the page's frames. On this box,
on the kinematic page, handle-to-open measured **1.3–8.9 s** across ten `--only`
runs. A profile showed JavaScript idle and the renderer's own time ("(program)") in
the frames, which ran up to 300–533 ms. Under heavier load a short, swallowed click
budget runs out with nothing printed, and every check after it fails. That handoff
moved the four suites it owned, plus "the Preview from the scene" and "the tree
holds still", onto `openPaneReported` / `openPaneByHandle` in
`scripts/run_viewer_browser_tests.mjs`. Those helpers use a 15 s `noWaitAfter`
click, print the lapse and print the click-to-open time.

Three sites were left, because their suites were fenced to other handoffs
(`the_real_browser_checks_hold_their_premise_by_construction` owns the
`testContextMenus` suite, and `a_write_from_the_form_or_the_menu_never_vanishes_without_a_word`
owns the form):

| suite (function) | site |
|---|---|
| a feature's form (`testFeatureForm`) | `page.locator("#pane-handle").click({ timeout: 10000 }).catch(() => {})`, twice |
| the right-click menus (`testContextMenus`) | the same, once |

**Fix:** replace each with `await openPaneReported(page, label);` once those
handoffs have landed.

## Sighting 2026-12-11 — view_defaults_sit_outside_the_binding_menu_and_overrides_inside, review rounds 2 and 3

"a feature's form" went red in the whole tier twice on this branch's merged
trees: `c7c65b23` in round 2, `c397946c` in round 3. Both times it was 0/2 in
619 s, with `pilot form (pencils 0, opened false)` and the page error
`TypeError: Cannot read properties of null (reading 'length')`. Run alone with
`--only`, it was 14/14 on the round-2 merge and on its `integration`
baseline. For the round-3 run alone, see that review's report. Earlier
reviews logged the same whole-tier-only red:
`REVIEW_20261210_every_feature_and_edge_is_on_a_hit_list.md` and
`REVIEW_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md`,
plus `LESSONS_20261202_the_december_2_rulings_are_entered.md`. It now reddens
nearly every whole-tier run, so `low` and a deferral to 2026-12-31 may be
too gentle.
(found_by for this entry: docs/sessions/active/HANDOFF_20261210_view_defaults_sit_outside_the_binding_menu_and_overrides_inside.md)
