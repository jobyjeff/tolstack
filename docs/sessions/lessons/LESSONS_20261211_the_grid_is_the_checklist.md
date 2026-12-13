# LESSONS 2026-12-11 (run 2026-12-12) — the_grid_is_the_checklist

Handoff: `docs/sessions/HANDOFF_20261211_the_grid_is_the_checklist.md`. The
hit-list's second table is gone; the grid is the hit-list.

## What the handoff asked me to decide, and what I decided

- **The nav's Checklist row became nothing.** The model's own row opens its
  grid, which now lists every line (features and edges) with the counts over
  it; a second row opening the same page would be two names for one place.
  `VA.NAV_WORDS.checklist`, `onNavChecklist`, `state.checklist` and
  `state.reviewOpen` are gone. The kinematic header's "n of N lines signed"
  stays, as a plain line (it opened the table; there is no table).
- **The sign control landed in the Preview, above the drawing crop.** Not the
  row's own detail: every grid row is exactly `rowHeight` tall and the
  brackets are row counts (`VA.braceGeometry`), so a row that opens in place
  would move every bracket and seam under it. The Preview already shows the
  row's value, citation and crop -- the things the questions are about -- so
  the block (verdict, who and when, what moved, answers, evidence, Sign) sits
  between the values and the crop. Two things make it usable there: while
  Sign is open the Preview stays on its row whatever the pointer crosses
  (`reviewSigning` in `previewKey`), and the half-filled answers live in a
  draft (`reviewDraft`) so a Preview repaint -- the crop image arriving --
  redraws them as left. A new selection or a written sign-off drops both.
- **Which chip and which word were the same thing.** The grid's sourcing
  word (`VA.LINK_STATES`: linked / hand reading / link waits on Jeff) and the
  Checklist's citation "kind" were one fact; the sourcing column survives and
  is the 2D column. It now also says, for a value that is not a drawing's,
  its citation's kind (spec, workbook, assumed, parts list…) or "not cited"
  (`VA.REVIEW_SOURCE_KINDS`, keyed off the new generated `SOURCE_REF_KINDS`).
  The Checklist's state mark and its who-column were one fact too: the
  **verified** column says who and when for a plain check, the verdict and
  when otherwise, "changed" where the signed facts moved. The Checklist's
  KIND column went (the element's name carries it; the Preview says it).
- **Columns order.** The three facts sit right after ELEMENT, before the
  numbers (`seatFacts` re-appends each row's last three cells; the fast-tier
  DOM shim has no `insertBefore`). After CONTRIBUTION they were 1000+ px to
  the right, off any default column.

## Deliverables, where each landed

1. Feature rows: `VA.gridPlan`'s fifth argument (`{features, keep}`). A
   part's features lead its first run; a leader still binds to the edge after
   its seam (the fast test pins it); a feature of a folded assembly is one of
   the rows its rollup stands for. Rows come from the checklist's feature
   lines, so a page with no hit-list (the mock, an unbuilt root) draws the
   grid exactly as before -- which is also why the 19k-line fast suite needed
   no fixture churn.
2. The three facts: `views/topology.js` `sourcingCell(…, source)`,
   `surfaceCell`, `verifiedCell`; the 3D word is read live off the page's
   identity fold (`model.checkOf`, what the tree's Unchecked/Bound read), not
   off the checklist's snapshot, so a tick in the pane shows without a
   rebuild. The 2D word opens the row's own crop; the 3D word opens the 3D
   pane on the feature (where the pane is mounted).
3. Sign in the Preview (above).
4. Counts as filters, `?review=signed|wrong|needs_jeff` (README contract row,
   `VA.DEEP_LINK_PARAMS` eight). A filtered grid ignores the folded assemblies
   so it keeps its grouping open on what it found.
5. A study's grid: its edge rows carry the facts; its features are the
   chain's nodes (a chain study) or the lines whose rows name the study (a
   kinematic study). The kinematic stack gains `beside` term entries under
   their sub-stack (the hub chain), placed by `gridPlan`'s `flushHeaders`
   because they are no term of the walk's band. 16 rows beside the hub chain
   on this tree; the browser suite checks every one is under the chain's row.
6. v1 draws the same table: 178 rows, 178 lines, no special case.

The thermal-fit stacks are not topologies and are out of this handoff.

## The count (DoD: unchanged by this handoff)

From `checklist.json` folded against the served log, before and after the
walk, on the root built from this branch (`7429b731`):

- vpa_end_stop_v2: lines 261, signed 261, wrong 0, need Jeff 5
- vpa_pitch_linkage: lines 178, signed 0, wrong 0, need Jeff 0

(The main checkout's copy, built by master, says 263 lines for v2: master
is 25 commits past integration and its topology has two more nodes and edges.
Every v2 line is signed since 2026-12-12.)

Jeff's inboxes, digest before and after the walk and the browser suite:
`data/inbox/model-review` 268 files `38c976ff3e0c965e` → same;
`data/inbox/feature-identity` 212 files `f1fa0b301585efd7` → same. Every
sign-off on the page went into a folder faked in memory.

## What a checker of 263 rows would still find slow

- **The window.** At 1900 × 1150 with the Preview at its default 40 % the
  grid shows about a dozen rows; at 1366 × 768 about six. The filters help
  (need Jeff is five rows), and the Preview divider is remembered.
- **The column.** The default side column is 640 px at 1900 and 560 px at
  1366 (`MIDDLE_KEEPS`); PART..ELEMENT take 586, so the 3D and verified
  words need a sideways scroll or a drag. Filed:
  `docs/issues/ISSUE_20261212_the_grids_three_facts_are_past_the_default_column_at_1900.md`.
  The shots `00_*` (default) against `01_*` (widened) show both.
- **No "not signed" filter.** The four counts are the four the plan names;
  the useful fifth for a checker (the lines nobody signed) is "lines minus
  signed". On v2 today it is empty.
- **Next.** Signing is one row at a time: select, open Sign, answer, Sign,
  select the next. A Next in the Preview (as the feature form has) would save
  the trip back to the grid.

## Gotchas

- Feature rows appear wherever a hit-list is served, so a browser check that
  counts "the grid's lit rows" on the real v2 grew: `the model drawn alone`
  went 20/25 until its probes counted dimension rows only (`:not([data-row-
  kind="node"])`). The lighting itself is right -- a part's features are its
  own rows. The review's whole browser tier may find another such count;
  the suites I ran are listed in the report.
- After a sign-off the page swaps its served log for the granted folder's
  inbox (`signLine`), so in a harness with a fake, empty folder every other
  line reads unsigned. A check of the counts belongs before the sign-off
  (the suite's filter check moved there; it had passed vacuously, 0 = 0).
- `seatFacts` moved three spec anchors (`tbody.appendChild(row)`, the foot
  append, the sourcing column's title); re-anchored in the same change. A
  scan of every spec's `find` against the tree (each once) is cheap and
  caught all three before the witness run.
- The page's evidence line printed an agent's `file` path and `crop` path
  (carried from the old table); it now prints document, revision, sheet,
  view, zone and note only (`VA.REVIEW_EVIDENCE_SHOWN`).
- No transition was added (a filter is a plain repaint back to the top), so
  there is no filmstrip.

## The record

All in this worktree, against a data root copied from the main checkout and
rebuilt from this branch (`scripts/rebuild_projections.ps1 -RepoRoot <this
worktree>`, every stamp `7429b731`, none dirty); `venv-win` and
`node_modules` junctioned in for the runs.

- `node apps/viewer/run_tests.cjs`: 652/652, the `[real]` tier armed and
  paired with the tree.
- `node apps/annotate/run_tests.cjs`: 346/346.
- Browser, `--only`, each green: the grid is the checklist 17/17; topology
  http 158/158; real render path 12/12; served mode 15/15; kinematic study
  page 22/22; the model drawn alone 25/25 (after the probe fix above); the map
  32/32; a study's route 10/10; topology height budget 11/11; the DAG zoom
  35/35; deep links http 6/6; the grid's handle 3/3; 3D pane follows the
  selection 32/32; the Preview from the scene 8/8; app http 41/41; no nav
  click wedges 16/16; annotate flyout 37/37. Not the whole tier: the review's.
- Witness runner `--only`, every spec added or changed (28): 27 witnessed in
  two invocations; the totals guard was NOT WITNESSED on its old mutation and
  witnessed (4m27s) on its re-aimed one.
- Default pytest tier: 3307 passed, 17 skipped, 0 failed, 780 s (over the
  10-min budget; measurement appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`).
  The skips: 16 `[real]` frames tests that read the main checkout's
  master-built frames by fixed path, 1 mesh re-extraction not installed. The
  run before it was red on one test only -- the specs cite this lesson, which
  did not exist yet.

> **Review note, 2026-12-12 (review of `the_grid_is_the_checklist`).** Two
> things the handoff asked the lesson to say, said here. *The one-page
> summary*: `apps/viewer/views/sheet.js` never printed the old table (it has
> no hit-list reference before or after this branch), so it is unchanged.
> *The walk's shots*: several of them (e.g. `02_v2_feature_row_open_1900x1150.png`)
> show an evidence line with a run id and a file path, which `9f2d776f` took
> off the page after the shots were taken; the reviewer's probe on a root
> built from the merge (`63627a17`) re-measured every count above and found
> them unchanged (261 / 261 / 0 / 5 and 178 / 0 / 0 / 0; 149 of 149 standing
> lines in the kinematic grid, 16 beside the hub chain).
