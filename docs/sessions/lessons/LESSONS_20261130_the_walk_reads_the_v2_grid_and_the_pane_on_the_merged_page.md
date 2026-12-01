# LESSONS 2026-11-30 — the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page

The run was on 2026-12-01. The review page is `REVIEW_20261130_values_on_v2.md`.
- **Jeff's report:** 7 rows with a verdict (4 does it, 3 partly).
- **His 11-30 answers:** 8 rows.
- **Also on the page:** the grid by part, the study beside 11-23, the
  unanswered-grant table, the drag table and the flip list.

There are 44 PNGs and one probe JSON in
`shots/the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page/`. Each was
read before a row cited it. Two shots that showed nothing new were deleted.

## How the tree was served

- **The walked tree:** `integration` at `9291b6fe`, this branch's base, with
  all five links merged (`docs/sessions/completed/`). This branch changes
  only `docs/`.
- **The scratch root:** `C:/workspace/tolstack/data/scratch/walk1201`.
  - `data/inbox`, `data/meshes` and `data/projections` were copied fresh
    from the main checkout. A prior walk's root was not reused: it would have
    lacked the 11-30 drawing-checker runs and meshes.
  - This tree's `docs/` was copied in.
  - `walk1201/pristine_fi` is an untouched copy of Jeff's log.
- **The rebuild:** the eight builders ran from this worktree with
  `--data-root` (`data/scratch/walk1201_tools/build.sh`, log
  `data/scratch/walk1201.build.log`).
  - All eight exited 0, and every rebuilt projection is stamped
    `9291b6fe4b6f`.
  - It took 19 min. Contacts took 18 of them; kinematic took seconds.
  - Two files under `projections/` carry other stamps: `spec_library/library.json`
    and `topology/kinematic/kinematic_studies.json`. No builder in the list
    writes either. They are copies from the main checkout, and the viewer
    reads neither.
- **The driver:** a scratch copy of `tests/debug_walk_merged_page_20261114.mjs`
  at `data/scratch/walk1201_tools/drive.mjs`, on port 8891. It adds two
  modes:
  - **`--unanswered`, and op `reset{unanswered,w,h}`:** a fresh browser
    context whose private folder is saved as both apps' grant, with every
    frame's permission calls never settling. This is the browser suite's
    `saveOriginFolderAsGrant` + `silencePermissionChecks`, inlined.
  - **`--no-browser`:** serves the mount only, so `scripts/filmstrip.mjs` can
    take the browser slot.

  It was driven by `c.py` / `e.py` / `flips.py` in the same folder. The tracked
  driver was not edited.
- **The filmstrip:** `node scripts/filmstrip.mjs --scenario
  data/scratch/walk1201_tools/film_unanswered.mjs --real-time --frames 12
  --interval 2500 …`, against the `--no-browser` server on 8892. The scenario's
  `trigger` does the `goto` and the pane handle's click. It is not awaited in
  real-time mode, so the frames run during the load.
- **8000 was not served, rebuilt from or Rebuilt.** The driver proxies
  unmounted GETs to it read-only.

## Jeff's log

`C:\workspace\tolstack\data\inbox\feature-identity\` had **116 files before
and after**. `sha256sum * | sha256sum` gave
`e3e9fd53dce27e63e19ece7e8084e064047b118d2f8cd8b4e1309310d358808d` both
times. That is the same recipe and the same digits as the five chain lessons,
so they compare. The scratch copy also stayed at 116. The one tick that
wrote went into the browser context's private folder (`0001_…_bound.json`),
which was thrown away with the context.

## What the walk could not check, and why

- **Real Chrome's prompt on an unanswered handle after a restart.** Headless
  shows none, as the pane link's lesson says. The measured tick covers both
  of the code's outcomes (20 s and the no-grant line; or answered and
  written).
- **Which 5 parts are stick figures.** The "parts placed" list prints the
  body and the reason, not the part's name, in its text. The count and the
  reasons are on the page; the names were not traced.
- **The 3D camera's intended framing.** Two framings were measured, and which
  one is right is the open framing issue's question.
- **The whole browser tier and the witness gate.** They are the review's.
  This diff touches only `docs/`.

## Traps for the next walk

- **`?view=3d` does nothing until the pane is open.** In a fresh context,
  click `#pane-handle` after the `goto`. In a context that has opened it, the
  pane reopens by itself on reload.
- **The view buttons move when the grid's width changes.** Look them up
  again after a drag (`views.js`) before clicking by coordinates.
- **A grid width dragged at 2560 is remembered.** Shrinking the window then
  shows the overrun this walk filed. Use `reset` (a fresh context) for any
  measurement that must start from the default width.
- **`.tv__gridscroll` is the grid's scroller.** Setting `#topogrid`'s style
  does nothing. For a whole-grid shot, use a tall viewport and step
  `scrollTop`. An element shot of an inner node is clipped by its parent.
- **The driver holds the browser slot until `quit`.** `filmstrip.mjs` waits
  on it, so quit the driver before filming, and serve with `--no-browser`.
- **`c.py` inline JSON cannot carry a JS regex backslash.** Put the JS in a
  file and run it with `e.py` (11-23's trap, again).
- **The flip script clicks a row at its centre** after `scrollIntoView`,
  waits 2.5 s, then shoots `#detail` at a 2600 px tall viewport. At 1300 px
  the crop is cut by the Preview's own scroller.

## Issues

- **New:**
  - `ISSUE_20261201_a_grid_width_remembered_from_a_wider_window_runs_past_a_narrower_one` (bug, med);
  - `ISSUE_20261201_small_findings_of_the_v2_grid_and_pane_walk` (bug, low: F1–F7);
  - `ISSUE_20261201_v2s_standard_part_rows_wait_on_rulings_the_sheets_cannot_give`
    (feature, `audience: strategy`). It holds the 20 standard-part rows and
    the 2 pitch-arm rows that had no holder, and the one row an agent can
    cite now.
- **Addendum:** `ISSUE_20261130_the_3d_view_keeps_the_side_by_side_framing_so_the_model_sits_in_a_corner`.
  A drag of the handle switches the camera between two framings.
- **Cited, not refiled:**
  - "Saved · 1 faces" (F1 of `ISSUE_20261124_small_findings_of_the_binding_through_the_form_walk`);
  - "DERIVED" on open rows (`ISSUE_20260930_a_valueless_structural_edge_is_invisible_to_the_gap_list`);
  - the star-shaped edges, the lower head's datum A, NAS8703, the arm's five
    questions, the route-row sensitivity, the Ⓜ/Ⓛ bonus and the mount
    bushing's three questions. Each is named on the page.
- **No new `needs: jeff`.** The only sheet he must add (NAS8703) is already
  on his list.

## Test record

Every run was in this worktree. The diff is docs only: this lesson, the
review page, 45 shot files, 3 issues and 1 addendum. No suite, guard or spec
changed, so neither the browser runner nor the witness runner was run.

- **`node apps/annotate/run_tests.cjs`:** 331/331.
- **`node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/walk1201`:**
  618/618, with `[real]` armed against this tree's projection.
- **`node apps/viewer/run_tests.cjs`:** 517/517. The node-fs tier is skipped,
  as it always is in a worktree, and the armed run above covers it.
- **Default tier:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`
  gave **1 failed, 2716 passed, 1 skipped, 4 deselected in 511.94 s**,
  single process. It is recorded on the ledger (`suite-time record --tier
  default --seconds 513`), inside budget. It started on the base tree while
  this walk's issues and lesson were still being written. Those paths
  (`docs/issues/`, `docs/sessions/`) are outside the claims corpus.
  - The failure is `tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green`,
    the documented worktree red (no projection here). Its tier was run armed
    (above): 618/618.
  - The skip is `test_fit_bound_features.py:433`, the re-extraction that is
    not installed.

## Found on arrival

Nothing. The worktree was clean at `9291b6fe`, and the main checkout's
`git status` was clean. The main checkout was not written: every write went
under `data/scratch/walk1201*` (gitignored). That root, its `_tools`, and its
`.build.log`, `.driver*.log`, `.server.log` and `.pytest*` files are safe to
delete after the review.

## Blocked actions

None.
