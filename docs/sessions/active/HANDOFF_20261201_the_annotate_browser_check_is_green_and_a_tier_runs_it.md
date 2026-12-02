---
priority: med
depends_on: [the_answered_folder_suite_sets_its_own_fetch_order]
model: sonnet
hitl: false
---

# HANDOFF 2026-12-01 — the_annotate_browser_check_is_green_and_a_tier_runs_it: `apps/annotate/run_browser_check.mjs` stops failing on text the app has moved past, and stops going unrun

Source: triage sweep 2026-12-01, routing one class (a check nobody runs decays
until it is red on text the app retired weeks ago) across four issues:

- `docs/issues/ISSUE_20261130_the_annotate_run_browser_check_mock_passes_fail_on_text_the_app_has_moved_past_and_two_real_suites_still_read_live_log_state.md` (chore/med) — the inventory; read its addendum.
- `docs/issues/ISSUE_20261028_annotate_browser_check_mock_anchor_checks_are_red_on_integration.md` (bug/med) — two of the same reds, open since 10-28.
- `docs/issues/ISSUE_20261113_the_annotate_browser_checks_display_panel_list_predates_the_bound_faces_setting.md` (bug/med) — one more of them.
- `docs/issues/ISSUE_20261001_four_sweep_mode_gaps_the_handoff_left_and_nobody_owns.md`, row 4 only ("`run_browser_check.mjs` is run by no gate"). Rows 1 to 3 are not yours; say in the lesson whether any of them is now moot.

`depends_on` the staged `the_answered_folder_suite_sets_its_own_fetch_order`
because deliverable 3 edits `[real]` premises in the same runner
(`scripts/run_viewer_browser_tests.mjs`) whose premises that handoff's
deliverable 2 sweeps; landing second avoids two sessions rewriting the same
premise helpers. Baseline: trunk with that handoff merged. Scope:
`apps/annotate/run_browser_check.mjs`; in `scripts/run_viewer_browser_tests.mjs`
only `testFeatureForm` and `testTheMap`'s premises; their witness specs under
`scripts/mutation_witnesses/`; `CLAUDE.md`'s test table if the file joins a
tier. Do NOT change app behaviour under `apps/` to make a check pass: where the
app is right and the check is stale, the check moves; where the check is right,
stop and file it.

## Deliverables

1. **Split the reds into three piles, measured.** Run
   `node apps/annotate/run_browser_check.mjs` (and `--real <run>` as the file
   documents) three times in the main checkout and sort every red into:
   (a) deterministic text or selector mismatches against what the app now does
   (the issue lists seven, plus `correctionPass` and both `proposalPass`es,
   which wait for `.an__end[data-direction=from]` / `.an__proposal`, class
   names no longer in `apps/annotate/app.js`); (b) load-bound (the play/fps
   and `page.goto` timeouts); (c) anything else. Put the table in the lesson.
2. **Pile (a) goes green by reading the app, not by restating it.** For each
   check, decide whether its premise still exists in the pane. Where it does,
   read the expected value from the one place it is declared (the Display
   panel's list from the verb's parse table plus the settings the panel adds,
   as the 11-13 issue suggests) rather than a new copy of the list. Where the
   surface is gone (the retired bind bar, the retired end/proposal classes),
   retire the check and its witness spec together, and name each one in the
   lesson. For the two mock anchor checks (`"edges":{}`, nodes `b`/`d` null),
   find which side moved before choosing.
3. **The two `[real]` suites stop reading raw log history.** `testFeatureForm`
   reads the pilot bore's last raw `bound` event and the hub pattern "bound to
   one hole"; `testTheMap` reads a raw `bound` event on `MAP_BOUND_EDGE`.
   Jeff retracting or re-taking either binding reddens them. Give each the
   served-log route `testContextMenus` already uses (`premiseLog`), so the
   premise is set by the test.
4. **A tier runs it.** **Decision taken here (reversible):** the browser runner
   runs `run_browser_check.mjs`'s mock passes as one suite of the whole browser
   tier (merge-only, so it adds nothing to the default tier, which is already
   over its budget), and `--real` passes stay hand-run, named in `CLAUDE.md`'s
   table. The rejected alternative is a fifth node command in the table: the
   four existing ones are what every review already runs, and a fifth is the
   kind that gets skipped. If wiring it into the runner turns out to cost more
   than a wrapper suite that spawns the file and reads its exit code and
   summary line, do the wrapper. Record the added seconds in the lesson.

## Definition of done

- Three consecutive mock-pass runs with pile (a) at zero reds; pile (b) either
  fixed or named with its measured rate.
- `node scripts/run_viewer_browser_tests.mjs --only "<the new suite>"` green,
  and `--only` green for `testFeatureForm`'s and `testTheMap`'s suites.
- Witness specs for any check you changed re-run with `--only`; retired checks'
  specs removed and the census pin moved in the same commit.
- Default pytest and the two fast node tiers green in the main checkout.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_the_annotate_browser_check_is_green_and_a_tier_runs_it.md`):
  the three-pile table, every check retired and why, and the seconds the new
  suite adds to the whole tier.
