---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_the_grid_is_the_checklist.md
reviewer: agent
date: 2026-12-12
verdict: APPROVE
blockers: 0
---

# Review: the_grid_is_the_checklist

I reviewed `handoff/the_grid_is_the_checklist` at `63627a17`, on top of `00342327`. It changes 75 files, +1661/−553. `integration` was at `00342327`, so the merge was a fast-forward. The post-merge tiers therefore ran on the branch's own tree, `e37ad995`. There was no earlier attempt on this review branch, and `integration` did not move during the review: `git log HEAD..integration` was empty before landing.

## What I verified

All probes ran on a scratch data root built from the merged tree: the inbox, meshes and base projections were copied, ten builders were run with `--data-root` and `--allow-older-tree` (all exit 0), and Chrome was driven under the browser runner's helper. Each probe ran at 1900×1150 and at 1366×768, and neither size raised a page error.

- **The model's grid is its hit-list.**
  - v2 has 261 rows carrying 261 distinct lines. Its counts strip reads 261 lines, 261 signed, 0 wrong and 5 need Jeff, which matches `checklist.json` and the lesson.
  - v1 has 178 rows: 178 lines, 0 signed, 0 wrong, 0 need Jeff.
- **The three facts on v2.**
  - 2D sourcing words: 46 linked, 52 hand reading, 2 link waits on Jeff, 35 spec, 19 assumed, 107 not cited. That sums to 261.
  - 3D words over the 111 feature rows: 51 bound, 21 unchecked, 39 none.
- **A count is its filter.**
  - Signed shows 261 rows, wrong 0 and need Jeff 5. Each writes its `?review=` param, and choosing "lines" again clears it.
  - The deep link `?topology=vpa_end_stop_v2&review=needs_jeff` opens on the same 5 rows.
- **The kinematic study, "Blade pitch at the end stops".**
  - The header reads "149 of 149 lines signed · 4 need Jeff".
  - With every sub-stack open, the grid has 154 rows and 149 distinct lines. Every one of the 149 lines `checklist.json` stands for the study is present, and there are none extra.
  - 16 rows are `beside` rows, matching the lesson. Every edge of the composed stop-0 rows is in the grid.
- **A chain study.** The first one on v2 shows 9 rows, 5 of them features.
- **The Preview's sign-off block.**
  - I read `renderReviewBlock` and `signForm`: draft persistence through `reviewDraft`, and `reviewSigning` in `previewKey`.
  - The fast and browser suites cover the write path through `storage/review_writer.js`.
  - I signed nothing on the real data.
- **Inboxes untouched.** Before and after the whole chain, `data/inbox/model-review` was 268 files `38c976ff3e0c965e` and `data/inbox/feature-identity` was 212 files `f1fa0b301585efd7`. The before values equal the lesson's.
- **The lesson's arithmetic.**
  - 28 witness specs: 14 added, 13 modified, 1 renamed.
  - Fast guards: +7, plus 1 rename. That gives 652 declared and 652 enrollable, names hash `57f1e6b89596`.
  - Browser guards: +7 / −6. That gives 862 declared and 835 enrollable, names hash `f561bcbcc46f`.
  - All of these re-derive from the tree.
- **The old `VA.renderChecklist` table is gone**, and nothing reads it. `sheet.js` never printed it, so the print path loses nothing. I added a dated note to the lesson saying so.
- **The three issues the handoff closes** already carry `handoff:` pointing here with `status: triaged`, so dispatch resolves them at Complete.

Shots are in `C:\workspace\tolstack\data\scratch\rv_grid1212\shots\` (gitignored): `v2_model_*`, `v2_needs_jeff_*`, `kinematic_*`, `v1_*`, `chain_*`. I looked at each one.

## Tests

- **Risky subset, pre-landing**: `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider tests/test_js_python_vocabulary.py tests/test_viewer_readme_doc_facts.py tests/test_viewer_deep_link_contract.py tests/test_js_vocabulary_is_generated.py tests/test_model_review.py`: **120 passed**.
- **Viewer fast tier**, `node apps/viewer/run_tests.cjs --repo <scratch root>`: **652/652**.
- **Annotate fast tier**: **346/346**.
  - Against the main checkout's projections it read 344/344 with 2 `[real]` SKIPs, because the main checkout's `topologies.json` was built from an older tree.
  - I armed it with the scratch root's `topologies.json`, copied into the worktree's `data/projections/viewer/` for the run and removed afterwards; `git status` was clean.

## Post-merge tiers

- **Whole browser tier**, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_grid1212/a`:
  - **56/56 suites, 1043 checks, exit 0**, on tree `e37ad995`.
  - The runner reported a TOTAL of 3918 s and recorded its own ledger row.
  - The new suite, "the grid is the checklist", is 17/17. The known whole-tier flakes (right-click menus, annotate scene anchors, 3D pane framing) were all green this run.
- **Witness gate**, `node scripts/run_mutation_witness_tests.mjs --repo …/rv_grid1212/a --changed-since 00342327 --budget-min 10`:
  - **28/28 witnessed, 28 of 82 reached in 9m51s, exit 0.** The other 54 are left to the sweep, one of them for budget (`browser__mock-a-repaint-puts-each-region-back-where-the-reader-le__e2ef3213`). A capped run whose reached entries are all witnessed passes.
  - Enrollment: viewer 293 enrolled of 652 enrollable (652 declared); annotate 212 of 346 (346); browser 461 of 835 (862).
- **Default tier**, `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`, in the worktree, run alone after the two tiers above:
  - **773 s**, 2 failed, 3296 passed, 26 skipped, 5 deselected.
  - The 2 failures are the worktree-only wrappers `test_viewer_js_suite_is_green` and `test_annotate_js_suite_is_green`, both red because `data/` is absent or stale here. Both suites are green when armed (above).
  - The total of 3324 equals the tactical's 3307 + 17. The extra skips are `[real]` checks refusing the main checkout's older projections.
  - Recorded with `suite-time record … --role review`: OVER BUDGET by 2m53s. The measurement is appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.

## Findings

### Blocker

None.

### Should-fix (filed, not fixed)

None. Both findings below are design or low-priority and were filed rather than fixed inline.

### Nits (filed)

- **`ISSUE_20261212_the_grids_count_filters_hand_copy_the_verdict_words.md`** (chore, low)
  - `VA.REVIEW_FILTERS` hand-keys `wrong` and `needs_jeff`, and `reviewFilterKeeps` compares a line's state to the key itself. Nothing pairs those keys with `REVIEW_VERDICTS`, although the page has that list generated.
  - The same diff routes `REVIEW_SOURCE_KINDS` through `VOCAB.table`. This is the overlay's existing "one vocabulary-keyed table and one hand-keyed table in the same diff" entry, a second sighting. I did not need a new overlay entry.
- **`ISSUE_20261212_the_review_filter_stays_in_the_address_after_the_reader_leaves_the_models_page.md`** (bug, low)
  - With "need Jeff" chosen, opening the kinematic study (or the other model) leaves `?topology=vpa_end_stop_v2&review=needs_jeff` in the address. A reload therefore lands on the filtered model, not on the page the reader was on.
  - `writeReviewUrl` is called only from `onReviewFilter`.
- **Already filed by the tactical:** `ISSUE_20261212_the_grids_three_facts_are_past_the_default_column_at_1900.md` (med, `audience: strategy`). I confirmed it at both 1366 and 1900: the three facts sit past the default column. It is a design question, not a defect of this diff.
- **Lesson shots:**
  - Some shots (e.g. 02) still show a run path or file path that `9f2d776f` later removed from the page.
  - The "Data is older than the latest code" banner also appears on my scratch root, so it is an environment artifact, not a page defect.
  - I appended a review-note blockquote to the lesson rather than editing its text.

## Checklist maintenance

`docs/prompts/REVIEW_AGENT.md`: no edit. The one design finding is a second sighting of an existing entry, and the other is a plain bug. The probe recipe needed `channel: "chrome"` for `launchBrowser`, the same as the runner; that is environment knowledge, so it is kept in agent memory rather than in the checklist.

## Found on arrival

None. The worktree was clean on `review/the_grid_is_the_checklist` at `00342327`.

## Verdict

**APPROVE**, 0 blockers.

The grid now carries every line of the model's hit-list, with its sourcing, surface and verified facts. The counts are filters with addresses, the sign-off moved into the Preview, and the kinematic study's grid shows exactly the lines that stand for it. Every number the handoff and lesson claim re-measured the same on a root built from the merge. All three post-merge tiers are green apart from the two documented worktree wrappers.

## Note for the next reviewer

- The kinematic study's grid has 154 rows but 149 lines: five lines appear on more than one row. Count distinct `data-review-line` values, not rows.
- A scratch-root probe that launches Chrome needs `{ channel: "chrome" }`. Without it Playwright looks for `chromium_headless_shell`, which is not installed.

## Landing

`integration` was fast-forwarded locally with `git fetch . review/the_grid_is_the_checklist:integration`: first `00342327..abf12772` (the review commit, holding this report, the two issues, the lesson note and the budget measurement), then again to the commit that records this section. It contains `handoff/the_grid_is_the_checklist`, checked with `git merge-base --is-ancestor`. `git push origin integration` succeeded (`b211f301..abf12772`).

### Blocked actions

- `git branch -d handoff/the_grid_is_the_checklist` was refused because the branch is checked out by the tactical worktree at `C:/workspace/tolstack-worktrees/the_grid_is_the_checklist`. It is left for dispatch to clean up at Complete.
