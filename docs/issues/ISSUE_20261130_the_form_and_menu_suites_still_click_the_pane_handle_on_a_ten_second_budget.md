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
