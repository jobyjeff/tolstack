# Lessons 2026-12-11: the_small_findings_of_the_batch_1_walk_are_fixed

Handoff: `docs/sessions/active/HANDOFF_20261211_the_small_findings_of_the_batch_1_walk_are_fixed.md`.
The issue's rows are marked done or left in a dated addendum on
`docs/issues/ISSUE_20261211_small_findings_of_the_batch_1_walk.md`.
Shots are in `shots/the_small_findings_of_the_batch_1_walk_are_fixed/`.

## Each row

| # | Taken or left | What changed |
|---|---|---|
| 1 | taken | `VA.isWaiting(state)`: true while nothing is read yet and a read is under way (boot, or any `load()` in flight). The banner draws nothing, the topology region draws nothing, and `html.page-waiting` hides the shell. The class is set statically in `topology.html` and lifted by `markWaiting()` at every paint, or by a crash. A `?sheet=1` address keeps the shell hidden too. A reload with data on the page never blanks it. |
| 2 | taken | The verdict figures wrap whole, at `VA.VERDICT_FIGURE_SEPARATOR`, before a stop's name (14em cap). The margin column's narrowest is its widest figure, so it never runs into the limit. **Also:** `.kmresults` keeps `min-height: min(12em, 60%)` in the split pane (see "Decisions"). |
| 3 | taken, element moved | `bushing_214820` cites 214820-002 rev A sheet 1 SECTION A-A. The export is established (sha256 `2d6fdedd…`), with its one eager run `20261130_161352_…` and the `ts` from that run's `run_meta.json`. Confidence is now `traced` and gap 3 is closed. The crop resolves (`resolved_by: source_ref_export`, `sha256_verified: true`; picture `06_stack_pitch_link.png`). |
| 4 | taken | `VA.folderAskWords(err, writing)`: the browser's declined-grant names and the adapters' "not granted / declined" sentences read "No folder was granted, so nothing was written." under Sign, or "No folder was granted." on Connect folder or Re-grant. The pane's `AA.BIND_FAILURE_WORDS.noGrant` now says the same, and the viewer's node tier loads the pane's adapter to pair the two. |
| 5 | taken, as a deliberate second row | The bar is two groups, `VA.TOOLBAR_GROUPS` (`rows`, `drawing`), each one flex line. At 1900 and 1700 px with the pane open the column is 616 and 536 px of content. Both groups together need about 790, the drawing group alone about 519, so the second group drops whole to a second row at the left edge (`09_`, `10_`). One line at those widths would mean renaming controls. |
| 6 | left | A part's Preview needs a part record shape that `VA.elementRecord` does not have. Left open on the issue. |
| 7 | left | Selection in the URL touches every selection writer, and the deep link's precedence over the stored model. Left open on the issue. |
| 8 | taken | Under any filter but All, every fold it leaves starts open; a fold the reader set still wins (`views/nav.js`, `planItem`; `11_`). |
| 9 | left | The row menu's items need the loaded pane. Saying so needs a new menu word, or items that do not depend on the pane. Left open on the issue. |

**Counts** (row 3) — the pitch-link stack was 4 traced / 1 inferred / 3 untraced of 8 and is now 5 / 1 / 2. Every stack together was 30 traced / 16 inferred / 15 untraced of 61 and is now 31 / 16 / 14. The seeded ratio (5 of 26) does not move, because this is not a seeded stack. The pins that hold these moved in the same commit: `tests/test_tolerance_stack.py` (four tests), `tests/test_viewer_projection.py` (three) and `tests/test_export_stack_tabular.py`. `WORKSHEET_pitch_link_to_pitch_plate.md` carries a 2026-12-11 amendment and gap row 3 struck through.

**Sites.**
- Row 1 reaches the model page, the study page and the sheet, served or from a granted folder. It does not reach a FSA page with no grant, which is meant to show Connect folder at once.
- Row 2 reaches both models' kinematic headers and the chain studies' strip, which use the same `VA.verdictStrip`. The results-box floor applies to `.kmresults` (kinematic pages) only.
- Row 3 reaches the stack page, the worksheet and `results.json`'s counts. `hardware_entries.json`'s 214820-002 entry is still the workbook transcription, as before.
- Row 4 reaches Sign, Connect folder, Re-grant and the pane's binds.
- Row 5 reaches every page that draws the toolbar.

## Decisions not in the handoff

- **The laundering guard learned one exemption, by name.** `test_a_from_scratch_stack_takes_no_band_from_a_workbook_sourced_entry` keys on the hardware entry's `values_source`, which is still `workbook` for 214820-002. A `traced` bushing tripped it. The exemption is `RETRACED_TO_A_DRAWING` (curated, like the tables around it): it allows `traced` only when the element cites that part's own drawing at an established export with a sha256.
- **The results box gets a floor on short windows.** At 1366 × 768 the strip's natural widths sum to about 629 px in a 528 px column, so a stop cannot sit on one line. Two lines per stop (84 px) does not fit the about 68 px the Preview's 55% leaves. `.detail--split > .kmresults { min-height: min(12em, 60%) }` lets the study's head stay in view: the Preview drops to about 40% at 768 tall and keeps its usual share on taller windows. A strategy session may prefer something else (shorter words in the strip, or a fixed head over a scrolling body). This is the smallest reversible change.
- **The route-and-toolbar suite's first page wait is 60 s, not 30.** On this box a served v2 page took 17 to 30 s to draw its map, on this branch and on its base (`7d013b5d`, measured with the same probe). The suite aborted at 30 s before reaching any check, my two included.

## Gotchas

- **The HTTP transport's probe reads `topologies.json` itself**, so on a served page the whole "waiting" span is the probe plus the read. The walk's "Connect folder" in the right column was the banner's DISCONNECTED state while the probe was in flight, not a fetch that failed.
- **`.num` is `white-space: nowrap`** (style.css). A figure span inside a `.num` cell wraps only once the cell is set to `normal`. The first pass looked fine in a vertical-only check and overlapped the limit column in the picture. The 1366 check now also asserts that no two cells overlap sideways.
- **Centred toolbar items have different tops.** A "one line" test must compare height bands, not tops.
- **The held-read checks wait on what each page draws** (the verdict strip, the map), not on the nav's model `<select>`. The select did not appear within 30 s in one of three runs after the read was released.
- **A data-only scratch root fails five `[real]` worksheet checks** in `node apps/viewer/run_tests.cjs --repo <root>`, because the worksheets are read from `<root>/docs`. Run `git archive HEAD docs | tar -x -C <root>` first.
- **An interpolated check name cannot be enrolled** (`--unenrolled` prints `NOT ENROLLABLE`). Unroll a loop of pushes into literal names before writing specs.
- The pictures show "Data is older than the latest code" because the scratch projection was built at `f62bf7ad` and later commits moved only JS, CSS and docs. The fast tier still pairs it (`projection paired with this tree`).

## Verified (the record)

All runs were in this worktree, with `node_modules` junctioned from the main checkout. `[real]` data came from the scratch root `C:\workspace\tolstack\data\scratch\sf1211`, a copy of the main checkout's `data/` rebuilt by every builder from this branch at `f62bf7ad`. Later commits moved no projection input, and the fast tier reports it paired.

- **Default pytest tier**: `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`, run at `cd99afa2`.
  - Result: 1 failed, 3279 passed, 2 skipped, 4 deselected, in 638 s (over the 10-minute budget by 38 s; appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`).
  - The one failure is `tests/test_viewer_js_suite.py`: in a worktree it is red by design, because there is no projection.
  - An earlier full run (683 s) had four reds of this branch's own: spec shape, one rotted anchor, the PROVENANCE row. They were fixed in `12eb72b1`..`cd99afa2`.
- **Viewer fast tier**: `node apps/viewer/run_tests.cjs --repo <scratch root>`: 645/645, projection paired. The plain worktree run gives 645 passed and the node-fs tier skipped (no `data/`).
- **Annotate fast tier**: `node apps/annotate/run_tests.cjs`: 345/345.
- **Browser runner**, `--only` with `--repo <scratch root>`, one suite per run (a repeated `--only` runs only the first):
  - the study's one sheet: 11/11
  - the model's Checklist: 16/16
  - a study's route and the toolbar's buttons: 10/10
  - kinematic study page: 22/22
  - render crash shows the banner: 4/4
  - served mode: 15/15
  - hosted origin with nothing published: 7/7
- **Witness runner**, `--repo <scratch root>`, one batch with an `--only` for each of the 10 new guards: 14 of 16 mutations witnessed on the first pass.
  - The two misses were the region's quiet branch, removed in the browser specs: its words sit inside the hidden shell, so the browser cannot see them. Those mutations were replaced with the hidden-shell rule's removal, and both specs re-ran WITNESSED. The fast spec still carries the region's branch.
  - The re-pointed tree-fold spec: 4/4 witnessed.
- **Not run, by the table**: the whole browser tier, and the witness `--changed-since` gate. Both are the review's.
