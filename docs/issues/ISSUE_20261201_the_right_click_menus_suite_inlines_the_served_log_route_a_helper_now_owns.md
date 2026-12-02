---
type: chore
priority: low
status: deferred
area: tests/browser
reporter: agent
found_by: docs/sessions/lessons/LESSONS_20261201_the_annotate_browser_check_is_green_and_a_tier_runs_it.md
class: test_helper_restated_inline
defer_until: 2027-01-01
resolution: deferred 2026-12-02 (triage) -- low, deferred by default; the class has no un-landed program, so a date
---

# `testContextMenus` writes out the served-log route that `servePremiseLog` now is

`scripts/run_viewer_browser_tests.mjs` gained `servePremiseLog(page, premise)`
(handoff `the_annotate_browser_check_is_green_and_a_tier_runs_it`): the
`page.route` over `**/data/projections/viewer/feature-identity/log.json` that
serves `premise(events)` to the shell and the pane. `testFeatureForm` and
`testTheMap` use it. `testContextMenus` still carries the same ten lines inline,
with `premiseLog` as its premise. That handoff fenced `testContextMenus` out
(its scope named two suites), so the copy stays.

Fix: replace the inline route in `testContextMenus` with
`await servePremiseLog(page, premiseLog);` and re-run that suite
(`--only "the right-click menus"`) and its witnesses. No behaviour changes.
