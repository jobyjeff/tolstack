---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-10 — the_chevron_check_says_why_it_is_red: the scene-pane chevron sub-check is red on master, and its waits swallow the reason

Source: the 2026-12-10 triage sweep, from
`docs/issues/ISSUE_20261210_the_scene_pane_over_http_chevron_check_is_red_on_integration.md` (med).
That red is now on master, since the 2026-12-10 batch merge carried `integration` in. The low
`docs/issues/ISSUE_20261209_browser_runner_waits_that_swallow_their_timeout_and_read_the_state_anyway.md`
is folded in for the suites this touches, because the red is unreadable for exactly the reason
that issue names. Baseline: master after the batch merge. Scope:
`scripts/run_viewer_browser_tests.mjs`, plus `apps/viewer/topology_app.js`, `topology.html` and
`topology.css` only where the cause turns out to be there. Do NOT touch `apps/annotate/`, which
the staged `a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form` owns.

## Deliverables

1. **Make the chevron check say which half failed.** `testScenePaneOverHttp`'s
   `[real] the divider's chevron closes the pane and the seam's handle returns` clicks
   `#flyout-collapse` with a 5 s timeout and `.catch(() => {})`. It then waits for `flyout-open`
   to clear, also swallowed. Replace both with bounded waits that throw naming what they waited
   for, the shape `testTreeHoldsStill`'s close already uses (see
   `docs/sessions/lessons/LESSONS_20261209_the_tree_holds_still_check_is_red_only_under_load.md`).
2. **Find and fix the cause.** Measured 9/10, unloaded and run alone, on `integration` `798cf0bc`
   and on `5491ba8f`, 2026-12-10. The suspect is `the_study_prints_as_one_sheet` (landed
   2026-12-10). It changed the page holding the chevron (`#flyout-collapse`) and the handle
   (`#pane-handle`): does the sheet's new markup cover the divider, or did it move the chevron?
   Fix the page if the page is wrong. Fix the check if the check is stale. Say which in the lesson,
   with the evidence.
3. **The other swallowed waits in the suites this touches.** For each `.catch(() => {})` wait in
   `testScenePaneOverHttp` and `testTheTopologyPage` whose next line reads the waited-for state,
   use the same bounded, named wait. Leave setup waits whose result fails loudly downstream. The
   issue's per-suite census covers the rest of the runner, and those suites stay out of scope here.

## Definition of done

- `node scripts/run_viewer_browser_tests.mjs --only "the scene pane reads over HTTP"` 10/10 in the
  main checkout, plus `--only` for any other suite you changed.
- The default pytest tier, the two fast node tiers, and the witness runner once with `--only` for
  any spec you touched, per CLAUDE.md's table.
- The chevron issue resolved. The swallowed-waits issue gets an addendum naming the sites you
  converted, and stays open for the rest.
- Lesson (`docs/sessions/lessons/LESSONS_20261210_the_chevron_check_says_why_it_is_red.md`): what
  the named wait printed on the red, and the cause.
