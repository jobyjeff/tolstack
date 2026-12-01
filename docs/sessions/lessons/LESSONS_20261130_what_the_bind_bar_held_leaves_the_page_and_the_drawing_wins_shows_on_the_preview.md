# LESSONS 2026-11-30 — what the bind bar held leaves the page, and the drawing wins shows on the Preview

## Deliverable 2 — what orientation reads now

Nothing read a Flip to know which way a bound face points, before or after.
Flip changed **which end** of a dimension a binding sits at (since v1 events:
which feature holds the faces). It never touched a face's direction.

- **The fitted plane's normal** is the face's own area-weighted facet normal.
  Both callers of `fit_plane` in `tolerance_stack/feature_geometry.py` (lines
  ~1208 and ~1755) pass it. The covariance fallback, whose sign is arbitrary,
  is only for a point set with no facets, and no binding reaches it.
  `scripts/fit_bound_features.py` reads no `direction`.
  > **Correction (review, 2026-12-01):** it does read it, but only to copy it: `fit_bound_features.py:369`
  > copies an old edge-end event's `direction` onto its output row (`base["direction"] = first.direction`).
  > Nothing orients a face by it, so the conclusion stands.
- **Mating ranking** (`AA.rankMatingFaces` → `facesParallel`) treats opposite
  normals as parallel ("a flip counts as parallel" in
  `apps/annotate/run_tests.cjs`). Sign is not read.
- **`direction`** in `apps/annotate/sweep.js` / `app.js` only picks the node
  (`edge.from` / `edge.to`) an end is at, for rows, marks and the arm.

So Jeff's expectation holds: orientation is the surface's normal. Nothing still
needs a Flip.

## Anything that still reads a retired field

- `AA.buildFeatureSetEvent` / `buildCorrectionEvent` still **carry over**
  `composition_note`, `owner_part`, `owner_path`, `gdt_modifier`,
  `general_tol_regime` and `note` from the binding a tick supersedes. This is
  deliberate and kept: nothing is lost on a tick. Nothing renders them.
- The fold (`apps/viewer/identity_fold.js`, `tolerance_stack/feature_identity.py`)
  still lists `owner_not_in_set`. `VA.identityRecordState` and
  `AA.railMark` still give it a state and a mark. No event in Jeff's log has
  one, so nothing on screen shows it.
- `cmdFlip`, the `flip` verb, `AA.WRITE_FAILURE_VERBS.flip` and
  `AA.BODY_VERB_WORDS.flipped` stay. These are console verbs, per the handoff's
  fence.
- `apps/annotate/run_browser_check.mjs` (no gate runs it) drove the bar's Flip
  button in `correctionPass`. That pass is deleted, and the accept branch's
  wait on `.an__bound-flip` now waits for the proposal row to go. The rest of
  that file is stale in the same way (it drives `.bind-form__bind` and
  `.an__bound-row`, both gone since 2026-11-23). This handoff did not touch
  that; it is outside the three gestures.
  > **Correction (review, 2026-12-01):** after this diff `.bind-form__bind` appears nowhere in that
  > file, because it lived only in the deleted `correctionPass`. What stays stale is `.an__bound-text`
  > (`:1056`, in the proposal pass) and one negative count of `.an__bound-row` (`:1098`).
- `tests/debug_feature_bound_once_20261113.mjs` still clicks `.an__bound-flip`.
  It is a dated, hand-run debug script, so it was left as history.

## Decisions not in the handoff

- **Which citation is "the drawing's".** The line needs three things: a
  `source_ref.kind === "drawing"`, a confidence outside
  `VA.UNVERIFIED_CONFIDENCES`, and a standing binding at either end. On the
  real data that means 6 edges on v1 and 19 on v2. A spec or workbook value is
  not the drawing's, so it gets no line. An untraced drawing citation backs no
  number, so it gets no line either. `parts_list` was left out: the doc's rule
  says "a real drawing citation".
- **Words.** "Bound in 3D; the value is the drawing's." It is short, says no
  negation and wears no chip. It is styled `.detail__drawingwins` (muted) and
  sits directly under the citation, before the export block.
- **A pane write refreshes the Preview.** `onPaneIdentity` used to call only
  `renderNav()`. It now also rebuilds `preview.records` and repaints, so a tick
  shows the line at once. The record memo keys on the identity. No browser
  check covers the refresh:
  `docs/issues/ISSUE_20261130_the_previews_drawing_wins_line_after_a_tick_has_no_browser_check.md`.
- **The browser check rides in the right-click menus suite.** That suite
  already opens the menus and two forms on the real data. The new check
  collects every menu it reads (14 menus, 9 item-sets) and reads a bound and a
  proposed feature's form plus the pane's buttons, summaries and labels. It
  looks for the retired words (`flip`, `move to`, `owner`, `not in this set`,
  `composition`, `modifier`, `regime`, `(optional)`), the retired controls'
  selectors, and any input or select in the form.

## Gotchas

- My memo-key edit moved the anchor of
  `fast__the-records-are-built-once-per-page-state-and-a-hover-re__4b817336.json`.
  `pytest -q` caught it (`test_every_anchor_resolves_to_exactly_one_place`),
  and the spec is now re-anchored. A spec anchored on a multi-line `if`
  condition breaks when a clause is added to that condition.
- The witness runner exits 1 even when every entry is WITNESSED if the guard
  census pin has not moved. It prints the exact lines to paste into
  `scripts/guard_enumeration.mjs`.
- `--repo C:/workspace/tolstack` was fine for the fast witness entries this
  time: the clean run was green. The memory note about "red before the
  mutation" did not reproduce, probably because this branch changes no
  projection builder.
- The walk driver's `shot` op appends `.png` itself. Pass a bare name.
- Writing a regex with `\b` through a Python heredoc turned it into a literal
  backspace (0x08). `node --check` passed and the run went green anyway, because
  `flip` matched without the boundary. Check the bytes of any regex written that
  way, or use `chr(92)`.

## Shots (`shots/what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview/`)

These come from a copy-based scratch root (no folder grant, so no write was
possible), deleted afterwards. The page reported no errors.

| shot | shows |
|---|---|
| `01_preview_drawing_wins_1920.png` | v1 `tan_link_length` (traced drawing citation, bound): the line, muted, under the citation note and above "Read from 213863-004-A.pdf" |
| `02_page_1920.png` | the same, whole page |
| `03_preview_drawing_wins_1280.png` / `04_page_1280.png` | the same at 1280×800; the line fits on one row (528 px, no clipping) |
| `05_row_menu_1280.png` / `07_row_menu_1920.png` | a bound feature's row menu on v2: Edit faces and Unbind only |
| `06_form_1280.png` | the tangential link mount base face's form: ✓ Next ✕, part, mates with, Faces, Unbind, History. None of the three |
| `08_form_1920.png` | the pilot bore's form, with a Suggested line. None of the three |

## Test record

- `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`,
  run in the worktree: 3 failed, 2718 passed, 1 skipped, 497 s. Two of the
  failures were mine: the anchor and the census pin. Both are fixed, and
  `tests/test_mutation_witnesses.py` then went 49 passed. The third is
  `test_viewer_js_suite_is_green`, the documented red in a worktree (no
  `data/`). `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`
  covers it at 622/622, `[real]` included.
- `node apps/annotate/run_tests.cjs`: 335/335.
- Browser `--only "the right-click menus"` 12/12 (248 s). Browser
  `--only "suite file://"` 506/506.
- Witness, run once with the three new specs: all WITNESSED (fast 45 s and 18 s,
  browser 8 m 25 s).
