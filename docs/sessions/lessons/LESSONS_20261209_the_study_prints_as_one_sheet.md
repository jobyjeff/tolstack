# LESSONS 2026-12-09 — the_study_prints_as_one_sheet

The one sheet of a composed kinematic study (scope row S14). It is
viewer-only: `apps/viewer/views/sheet.js` holds the model and the drawing,
`apps/viewer/sheet.css` holds paper and print, `topology_app.js`'s
`paintSheet` wires it in, and `views/kinematic.js` adds the study page's link.

## The sheet's address

```
topology.html?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops&sheet=1
```

On drawing-checker's mount that is
`/tolstack/viewer/topology.html?kinematic=…&sheet=1`. The study's page reaches
it by one quiet link beside the title, **One-page summary**. The sheet's
**Back to the study** and **Print** controls are hidden in print. `sheet=1` is
**not** in `VA.DEEP_LINK_PARAMS`. Like `pane=1` and `pose=`, it is parsed on
its own (`VA.parseSheetParam`), so the deep-link contract drawing-checker pins
is unchanged. A study with no composed block (v1's, `composed.status:
absent`) has no link, and `&sheet=1` on it opens the study's page. The print
dialog's file name is the study's title (`document.title`).

## What did not fit on one page, and what I cut

The first layout ran to two pages: 1150 px of content against the 7.7 in
(about 739 px) a letter landscape page has inside 0.4 in margins. It had
each stop's five largest rows as two tables in a narrow right-hand column,
and the open rows as a one-column list.

- **The largest rows became one table across both stops.** It holds every
  stop's five largest terms, each listed once (7 rows on today's data),
  with its share at each stop. A row that is not a term at a stop shows
  what it is there: `0` (held) or `not derived`. That is the biggest saving:
  each row is one line at full width.
- **The open rows run in two columns** beside a narrow third column. That
  column holds the chain not authored and the method's exclusions.
- **The largest rows and the lists are set at the meta step**, and only the
  callout column wraps. The result table stays at the body step, its "left
  open" column in the same type as the result.
- **The exclusions are a list, one per line.** As a paragraph they ran to
  four lines in that column, past the two-line rule.

What fits now: 735 px on screen. Chrome's own print is one page, MediaBox
`0 0 792 612`. That leaves under an inch of slack. **A few more open rows, or
a third stop, would push it to two pages.** The browser suite's one-page
check is the alarm. The first thing to give back is the open rows' part
names, which are long for interface edges ("216332-001 blade bonded assembly
/ 215071-001 pitch arm: …").

Not on the sheet because the projection lacks the key. The handoff says a
missing key is filed, not added, so these four are in the addendum to
`ISSUE_20261204_a_past_first_order_row_has_no_resolved_figure_on_the_rail_and_the_sheet_needs_three_things_the_page_lacks.md`:

- **The first cut's date.** The first-cut line has no date.
- **The press-fit ruling's date.** That line reads "held by their fit · 7
  rows" with no date. The zeros and the ball joints carry a ruled
  `forge note 20261202T…` citation, and the date printed for them comes
  from that id.
- **The composite position's lower segment.** `composed.edges[].statements`
  carries only the upper segment, so no ruling line can name the lower one.
- **The exclusions.** The composed block names none. They are a page table,
  `VA.SHEET_EXCLUSIONS`, paired with the scope's O1 to O6 by
  `tests/test_sheet_exclusions_are_paired.py`. O7 is excluded on purpose:
  it fences the effort, not the result.

## Decisions not in the handoff

- **The rulings are read off the data, not written.** A ruling line is a
  zero row's feature-layer rule (`spherical`, `press_fit`, `ruled_zero`),
  counted, with the date its first-cut citation gives. Each rule's words
  are `VA.SHEET_RULINGS`. A rule with no entry there prints under its own
  name.
- **The open-group words for another engineer.** They are a `sheet` column
  on `VA.KINEMATIC_OPEN_GROUPS`: "a surface being bound", "a drawing", "a
  rule being built". The page's "your tick" is Jeff's word.
- **The paper is white on screen too.** It uses colours of its own
  (`--sheet-*`), since the app's dark palette would print black. Red, amber
  and green still mean state.
- **The provenance date is the date of `composed.built_from.built_at`
  (UTC).** It reads 2026-12-10 for a build made the evening of the 9th, local
  time.

## Gotchas

- **The mutation-witness shadow tree copies a fixed list of paths
  (`SHADOWED`).** A pytest that reads a doc outside it is red before its
  mutation, which shows as "NOT WITNESSED". `docs/SCOPE_end_stop_feature_solver.md`
  is now on the list.
- **Two `push()` calls with the same name** (one per branch of an `if`) move
  the browser census's *enrollable* count down by one. Compute the condition
  first, then push once.
- **`composed` is present on v1 with `status: absent`.** Test for
  `status === "ok"`, never for the key.
- **The rebuild stamps every projection `dirty=True` if anything in the
  tree is uncommitted while it runs, and the `[real]` tier then refuses
  them.** A walk's output file or an issue edit made mid-rebuild counts.
  Commit first, keep scratch output in the scratchpad, and touch nothing
  until it ends.
- **The fake DOM** supports no descendant or attribute selectors (the prior
  lesson says so too).

## What was run, and where

All of it ran in this worktree. The read-only inputs and the interpreter were
bridged from the main checkout (`dispatch bridge-test-inputs`, 7 linked), and
`node_modules` was junctioned to the main checkout's. The projections were
rebuilt into the worktree's own `data/` from the committed branch
(`scripts/rebuild_projections.ps1 -RepoRoot <worktree>`, exit 0, every stamp
`dirty=False`). Nothing was written to the main checkout's `data/` except
the scratch serving root `data/scratch/sheet1209/`, which has since been
removed.

- `node apps/viewer/run_tests.cjs`: **633/633**, `[real]` armed, nothing
  skipped. `node apps/annotate/run_tests.cjs`: **335/335**.
- `node scripts/run_viewer_browser_tests.mjs --only "the study's one sheet"
  --repo <worktree>`: **6/6**.
- `node scripts/run_mutation_witness_tests.mjs --repo <worktree>` with
  `--only` for the ten new specs: **9/10 witnessed**. The python spec was red
  before its mutation (the shadow gap above). After that fix, the python
  spec and the reworked bare-study browser check were re-run together:
  **2/2 witnessed**.
- `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs`: **3151 passed, 1 failed, 15 skipped, 4 deselected in 546 s** (547 s wall). The one failure was `test_the_issue_each_mutation_cites_is_in_the_tree`: the specs cite this lesson, which was not yet committed. It passes once this file is in. Of the skips, 13 are the `[real]` frame checks in `test_body_propagation.py` and `test_zone_rules.py`. They read the main checkout's `feature-geometry/frames.json` (built from 815efeeb), never this worktree's, so they did not run here. One is the pitch-link re-extraction not installed, in `test_fit_bound_features.py`. This branch touches no Python they cover.

Shots: `docs/sessions/lessons/shots/the_study_prints_as_one_sheet/`.
- `sheet.pdf` is Chrome's print of the sheet: one page, letter landscape.
- `sheet_screen.png` is the sheet on screen.
- `sheet_print_media.png` is the page under print media.
- `study_page_control.png` is the study page's head with the link.

They were taken on port 8919, from this tree's apps over a scratch copy of
the rebuilt data. Every number matches the projection: the browser suite
checks the result, the open rows and every share against
`kinematic_studies.json`.
