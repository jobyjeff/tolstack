---
type: bug
priority: med
status: resolved
area: tests/browser
reporter: agent
class: premise_won_from_a_race
found_by: docs/sessions/HANDOFF_20261130_the_mount_carries_its_sealed_bushing_pressed_into_its_bore.md
handoff: docs/sessions/HANDOFF_20261201_the_answered_folder_suite_sets_its_own_fetch_order.md
resolution: fixed 2026-12-01 by the_answered_folder_suite_sets_its_own_fetch_order -- the suite holds the browser answer until the served log has been fetched; whole-tier run (ledger 2026-12-02T00:50:05Z, tree 548d8cb6) had this suite 2/2, and five --only runs were 2/2 each
---

# "The inbox replaces the served log" loses its premise race in a whole-tier run

The browser suite `a saved folder the browser answers about at once (the inbox
replaces the served log)` landed on 2026-11-30, from handoff
`the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder`.
It was red in a whole-tier run and green when run on its own, on the same tree.

- **Whole tier** (`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`,
  review worktree, merged tree `af11e1d5`, ledger row `2026-12-01T07:44:34Z`):
  1 of 2 sub-checks passed. `FAIL sub-check: [real] premise: a served page with
  a saved folder the browser answers granted for, the served copy of the log
  read first`. Its log line was `saved true, the folder's own answer "granted",
  served page true, served log fetched false, inbox event folded true`.
- **Alone** (`--only` with the suite's name, same tree, ledger row
  `2026-12-01T07:54:12Z`): 2/2, with `served log fetched true`.

The behaviour the suite pins, the inbox event folding, held both times. What
failed is its premise: the page read the inbox before the served copy of the
log had been fetched. The suite does not set that order up. It waits for it to
happen. That review measured the order at 5/5 when the suite ran alone, and under
whole-tier load it lost.

This is the class that the staged handoff
`the_real_browser_checks_hold_their_premise_by_construction` (2026-11-25)
exists to fix. That handoff was written before this suite existed, so it may
not list it. Whoever runs it should add this suite. The fix is for the check to
make the served log's fetch come first, by holding back the grant's answer until
the served fetch has resolved, instead of waiting for that fetch to win.

Until then, a reviewer who sees this one sub-check red should rerun the suite
`--only` before calling it a regression.

## Addendum 2026-12-01 — another sighting (review of `what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview`)

Whole browser tier on merged tree `28518d60` (2383 s): 48/49, and this suite was 1/2 with
`served log fetched false, inbox event folded true`. The same tree's `--only "a saved folder the
browser answers"` run straight afterwards was 2/2 (`served log fetched true`). The diff under
review touches nothing on the annotator's load path.

## Addendum 2026-12-01 — third sighting (triage batch merge `d4671de1` → `306607a3`)

Whole browser tier (`node scripts/run_viewer_browser_tests.mjs`, main checkout
at `4e208b8d`, tree `f8cfdb47`, ledger row `2026-12-01T23:12:42Z`, 2382 s):
48/49. This suite was 1/2 with `served log fetched false, inbox event folded
true`. `--only "a saved folder the browser answers"` straight afterwards was
2/2. Triaged: the fix handoff named under `handoff:` is staged. The
2026-11-25 premise handoff this issue pointed at had already completed before
the suite existed, so this suite had no owner.
