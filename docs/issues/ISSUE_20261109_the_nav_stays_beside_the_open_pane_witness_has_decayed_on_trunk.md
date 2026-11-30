---
type: bug
priority: med
status: resolved
area: tests/mutation-witness
reporter: agent
class: decayed_witness
found_by: docs/sessions/HANDOFF_20261109_the_demo_path_reads_cleanly_on_a_projector.md
resolution: resolved 2026-11-30 by handoff the_pane_opening_browser_suites_are_green_every_run (de922ea6, 879d3fd1) -- the check is measured the moment the pane opens, before any nav-driven step; node scripts/run_mutation_witness_tests.mjs --only on the branch: WITNESSED in 7m16s | deferred 2026-11-10 (triage) -- med beyond BUDGET=3; viewer selection/layout files are the strategy thread's F1b/F1c sequence (dispatch/docs/strategy/HANDOFF_20261109_strategy.md) | woke 2026-11-25 -- date trigger passed; re-triage
handoff: docs/sessions/HANDOFF_20261125_the_pane_opening_browser_suites_are_green_every_run.md
---

# The "nav stays beside the open pane" witness no longer reddens its own check, on trunk too

`scripts/mutation_witnesses/browser__real-the-nav-stays-beside-the-open-pane-it-is-what-drive__25decf2b.json`
hides `#navtree` while the pane is open. Its declared check is `[real] the nav
stays beside the open pane -- it is what drives it` in "3D pane follows the
selection (sweep, bind, reload, hover)".

- `--changed-since master` on handoff/the_demo_path_reads_cleanly_on_a_projector
  (2026-11-09): NOT WITNESSED. Seventeen other checks in the suite went red, but
  not the declared one.
- `--only "[real] the nav stays beside the open pane -- it is what drives it"` in
  the main checkout on trunk `3d04f5cd`: NOT WITNESSED as well, so the decay
  predates that handoff.

The check is `page.locator("#navtree").isVisible()`. With the nav hidden, the
nav-driven steps before it fail first. The likeliest reading is that the push
is never reached, or is reached on a page where the nav came back. The same spec
was in the 2026-10-26 decayed list
(`ISSUE_20261026_a_full_witness_run_on_integration_left_36_mutations_unwitnessed.md`,
"the witness cannot see the difference"), which was resolved; it has decayed
again since.

Fix shape: measure the nav's visibility right after the pane opens, before any
step that drives the pane through the nav, or retire the spec and say why.
