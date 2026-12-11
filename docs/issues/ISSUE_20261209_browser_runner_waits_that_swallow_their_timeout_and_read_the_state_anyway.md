---
type: chore
priority: low
status: deferred
area: tests/browser
reporter: agent
found_by: docs/sessions/HANDOFF_20261208_the_tree_holds_still_check_is_red_only_under_load.md
class: browser_check_timing_under_load
defer_until: 2027-01-10
resolution: deferred (triage 2026-12-10): low; the_chevron_check_says_why_it_is_red converts this runner's waits in two suites, and its completion wakes this for the rest -- woke 2026-12-10 -- the_chevron_check_says_why_it_is_red completed; re-triage | deferred 2026-12-11 (triage): low by default
---

# The browser runner has ~46 waits that swallow their timeout

`scripts/run_viewer_browser_tests.mjs` has 46 single-line
`waitForSelector/waitForFunction(...).catch(() => {})` calls (multi-line ones
not counted). Where the code after one reads the state it waited for, a
slow-but-correct page and a wrong page look the same, which is how "the tree
holds still" went red intermittently (fixed for that suite; cause and numbers in
`docs/sessions/lessons/LESSONS_20261209_the_tree_holds_still_check_is_red_only_under_load.md`).

Single-line counts by suite: `testThreeDPane` 7, `testAnnotateRailSuggestion` 5,
`testAnnotateArmedPick` 4, `testPaneKeepsFramingScopeAndWidth` 3,
`testFeatureForm` 3, `testBindingFormWidthViewAndGlow` 3, `testWindowResizeReclamps`
2, `testTheMap` 2, `testKinematicStudyPage` 2, `testGridHandleInEveryView` 2,
`testContextMenus` 2, `testAnnotateRailAndScene` 2, one each in
`testTheTopologyPage`, `testScenePaneOverHttp`, `testRebuildAffordance`,
`testModelDrawnAloneAndLed`, `testAnnotateSweepRail`.

Each site wants a look: if the next read is the assertion's own state, wait on
that state with a bounded wait that throws naming what it waited for (the shape
in `testTreeHoldsStill`'s close). Setup waits whose result is used straight after
fail loudly downstream and can stay.

## Addendum 2026-12-10 (the_chevron_check_says_why_it_is_red)

Converted to the shared bounded, named wait (`namedWait` in
`scripts/run_viewer_browser_tests.mjs`): `testScenePaneOverHttp`'s chevron click,
the `flyout-open` clear and the handle's return (the three waits ahead of
`[real] the divider's chevron closes the pane and the seam's handle returns`).
`testTheTopologyPage`'s one site (the nav badge's `.hovercard--alerts` wait) was
left: its next read reports an empty card by name, so it fails loudly downstream.
Still open: the same click-then-`flyout-open` pair in `testThreeDPane` (~line
8010, the 1600-wide chain study) and the rest of the census above.
