# REVIEW 2026-12-01 — the_annotate_browser_check_is_green_and_a_tier_runs_it

**Verdict: APPROVE.** Branch `handoff/the_annotate_browser_check_is_green_and_a_tier_runs_it` (one commit, `dfc8ca1f`), merged into `review/<slug>` as a fast-forward (not previously contained in `integration`). No conflicts, no inline fixes.

## What was checked

- Deliverable 2: each stale check was read against the app. The stale checks moved (gate line via `AA.sweepGateWords`, Display panel count via `SWEEP_LAYERS.length + 2` and `BOUND_FACES_SETTING_LABEL`, anchors-message shape derived from the layer's state). Retired checks (help prose, "Pick an element", proposal row/Reject) name surfaces absent from `apps/`; no `apps/` change in the diff. The Reject/Dismiss writes keep coverage in `testFeatureForm` / `testContextMenus`. The weakened bound-node check ("c is the only `bound`") is a narrowing the lesson justifies (model_layer owns the anchoring rule).
- Deliverable 3: `premiseFirstBinding` / `servePremiseLog` serve the form and map suites a log cut back to first binding; node-side premise reads come from the same call.
- Deliverable 4: wrapper suite spawns the file, requires exit 0, an `n/n passed` line with n>0 and no `FAIL` line; no summary line is a fail, not a skip. `CLAUDE.md` table, annotate README, REVIEW_AGENT overlay updated.

## Tests run

Pre-merge risky subset: the diff is runner/check/docs only, so the post-merge run below is the subset (nothing run on the pre-work tree).

Post-merge, in the review worktree (node_modules junction armed):
- `node apps/viewer/run_tests.cjs`: 521/521 (node-fs tier skips: no projection in a worktree, as CLAUDE.md documents).
- `node apps/annotate/run_tests.cjs`: 335/335.
- `pytest -q --deselect tests/test_viewer_js_suite.py` (venv from main checkout): 2730 passed, 1 skipped, 5 deselected, 528 s. Contention header lines are not printed by this repo's suite.
- Whole browser tier, worktree (1749 s): 49/50, 22 `[real]` sub-checks skipped (no data in a worktree). The one red, `annotate rail filter + face deselect`, was a `page.goto` 30 s timeout (994 s in that run, load-bound); re-run `--only` green 32/32 in 10 s. The new suite: `79/79`, **390 s** added to the tier, matching the lesson's ~340 s claim.
- Armed `[real]` suites, `--repo C:/workspace/tolstack` (this tree's code, main's data): `a feature's form` 14/14 (199 s), `the map` 32/32 (119 s).
- Witness: `--only browser__the-annotate-pane-s-mock-browser-check-passes-in-full-ev__43e290e5` WITNESSED, 12m42s. The census pin moved with it (pytest green).

## Notes

- The tactical ran one baseline run, not the handoff's three; the lesson says why, and the post-fix mock passes ran three times green (79/79). Accepted.
- Unspecified/unverified: the lesson's note that Row 3 of the sweep-gaps issue may be moot was not verified live; it is carried by `ISSUE_20261201_rows_one_to_three_…` (frontmatter valid). The `testContextMenus` inline route duplicate is filed as an issue. Both fenced-away items have issues.
- Residual: the wrapper suite adds ~6.5 min to the whole browser tier (merge-only), and a load-bound `goto` flake can still redden an unrelated annotate suite on a busy box.
