# LESSONS 2026-12-11 — batch_1_is_walked_counted_and_the_next_is_staged

The review page is `docs/sessions/reviews/REVIEW_20261211_batch_1.md`; its 107 shots
are in `docs/sessions/reviews/shots_20261211_batch_1/` (18 MB). The count went
291 → 192. Batch 2 is eight handoffs (seven plus its reviewer) at **this branch's**
`docs/sessions/` root: the handoff asked for the main checkout's root, `cp` got
there, and `git add` was refused by the main-checkout edit guard; the copies were
removed, the main checkout is clean, and the refusal is filed with the options
(`ISSUE_20261211_a_batch_reviewer_cannot_stage_the_next_batch_in_the_main_checkout.md`).
Every frontmatter parses (`dispatch.lifecycle.parse_frontmatter`, printed in the
report) and every `depends_on` names a slug of batch 2 or a completed handoff.

## What the ten minutes off the list found that no acceptance line would have

Nine things (`ISSUE_20261211_small_findings_of_the_batch_1_walk.md`). None is on
the acceptance list, and the list could not have caught them:

- **A page that is right once loaded and untrue for two seconds** (the sheet's
  "No topology projection" while its fetch is in flight). Every acceptance line
  reads the page at rest.
- **A window size.** At 1366 × 768 the −7 verdict is below the fold. The list
  names no width; the walk used Jeff's 1900 × 1150 and a laptop's.
- **A note on a stack page** saying a drawing is missing that arrived two days
  ago. The acceptance lines all look at the topology pages and the study; the
  seven legacy stacks are on the same page one select away.
- **What a click does when the design says "nothing"**: a part's Preview is
  empty by decision and reads as broken; the Unchecked filter folds what it
  finds; a right-click while the pane loads opens nothing and says nothing.
- **The address bar.** The deep links exist for reading and are never written
  for a selection, so Reload and a copied link lose the state.

The lines also let two things through by their wording: A4 passes because
every unlinked value is a *named* hand reading, while the number the plan
watches (13 of 107 on a direct link) is what the 12-10 column measured; and A1
counts the header's 19 while the grid shows 5 of them, so a reader of the
grid alone sees a smaller problem than there is.

## One change I would make to the acceptance list (for the strategy session; not made)

Split A4 in two, or re-word it to the number: "Every value cited to a drawing
is linked to a parsed element" with the share printed beside it, and a separate
line "every unlinked value is a named hand reading". As written, A4 passed today
with 87% of the values still read by hand, which is the opposite of what the
line is for.

Second choice, if only one change is allowed: add to A1 "and the grid lists
every open row", since 14 of the 19 open rows are on the sheet and the header
but on no grid row (`ISSUE_20261209_the_kinematic_grid_shows_no_row_for_the_edges_beside_the_hub_chain.md`).

## How the tree was served (for the next reviewer)

- **Scratch root** `C:/workspace/tolstack/data/scratch/b1walk/` (gitignored; safe
  to delete after the review). `data/inbox`, `data/meshes`, `data/projections`
  copied from the main checkout with robocopy (Bash's robocopy returned 16 on
  the forward-slash paths; PowerShell's worked). Every builder ran from this
  worktree with `--data-root` (`tools/build.sh`, 20 minutes, 19 of them the
  contact suggestions). The model-review builder is on the rail since 12-10:
  `build_model_review_projection.py` after the contacts, before the
  sensitivities.
- **Driver** `tools/drive.mjs`, the 12-10 walk's retargeted (worktree path,
  root, port 8898, shots under `docs/sessions/reviews/shots_20261211_batch_1/`),
  with two edits: writes allowed under the scratch root's
  `data/inbox/feature-views` and `data/inbox/model-review` as well as
  `feature-identity`, and the fake folder picker installed in the viewer frame
  too, so a Checklist sign-off from the page lands in the scratch log. Without
  the second edit the sign-off threw the browser's picker exception, which is
  also what the page shows a reader whose pick is cancelled (finding 4).
- **Walk scripts** `tools/a1.py` … `a8.py`, `a6b.py`, `a6c.py`, `off1.py` …
  `off5.py` over `tools/walk.py` (goto, eval, shot, click, mouse, key). The
  pane is reached with `frame: "pane"`; its `AA` namespace is module-scoped,
  so drive it through `window.AnnotateApp.exec([...])` and `window.__scene`.
  The viewer's `VA` is module-scoped too; read the DOM, not the namespace.
- **Count** `tools/count.py <failing>`: the composed study's `gap` rows at the
  −7 stop (`kinematic_studies.json` → `composed.stops[0].rows`), the Checklist
  builder's `counts` (`model-review/checklist.json`: the lines carry no state;
  the fold is the builder's and the page's), plus the failing lines you give it.

## Gotchas

- **A feature row's `data-nav-id` is `<part>@<node>`**, not the node id. Find it
  with `endsWith('@' + node)`. A node deep link (`?node=`) expands the tree to it;
  the Unchecked filter does not unfold parts.
- **Clicking a part row selects it; it does not fold or unfold.** My first
  attempt to reach features under the Unchecked filter clicked 13 parts and
  exposed none.
- **The tree's right-click menu needs the pane loaded** (`openRowMenu`:
  `canView` and `canEdit` want `flyoutLoaded`). Three probes at 12 to 15 parts
  loaded got nothing; the fourth at 17 got the menu. Wait for the parts, or you
  will file a defect that is a loading state.
- **Export points is a disclosure, not an action.** Its panel opens below the
  header in the results pane; a signature of the first 200 characters of the
  pane misses it.
- **The one-page summary loads in about two seconds.** A shot taken sooner
  shows the untrue loading page (finding 1), which is a finding, but not the
  one you think if you stop there.
- **`page.mouse.click` on a hidden toolbar button does nothing** and reads as
  "button does nothing" (Fit at rest is hidden by design). Read the button's
  computed display before judging it dead.
- **`rowH` and the first grid row are not enough to see "Rows: labelled" act on
  the kinematic page**: its first row is a sub-stack header. Read an edge row.
- The driver's `shot` with a selector waits for visibility: `#totals` is not on
  the kinematic page and the shot times out after 120 s.

## Decisions taken without the handoff saying

- **A4 is recorded as "passes as written"** with the direct-link share beside
  it, and the plan's status cell says both. The 12-10 cell measured links; the
  line's words allow a named hand reading. I did not pick one reading for it.
- **The count's "lines not signed" counts v2 only**, as the 12-10 row did
  (v1's 178 are named in the row and not added). Adding them would have put
  the count at 370 and made the fall unreadable against 291.
- **Batch 2's lane A is five handoffs in series** because every one of them
  writes `topology_vpa_end_stop_v2.json` (the template's rule for a shared
  file), with the two that move values first so the hit-list slices sign the
  corrected lines once. Lanes B (the two apps) and C (the rebuild rail) run
  beside it.
- **Jeff's two 12-10 asks** (edges coloured by contribution and animated;
  bound-face pictures in the Preview) are not staged: the batch is already
  eight handoffs and the plan puts them after the hit-list and the open rows.
- **The fresh read's strategy findings** (F1 slide ring, F2 VPA bolt, F3 root
  bearing's third spelling, F4 axial place, F10 play in ground, F11 two tabs)
  are not staged; their issues carry `audience: strategy` and the handoffs
  that touch the model are told to leave them.
- **A sign-off from the page was made once**, as `viewer:jeff`, into the
  scratch copy of the log (file 0096 there). The main checkout's log is 95
  files before and after, and the binding log's digest is unchanged.

## Test record

All in this worktree at `aea1aff6` plus this branch's docs. The diff touches
nothing outside `docs/`.

- `node apps/viewer/run_tests.cjs`: **540/540**, one tier skipped (`[real]`,
  no projection in a worktree — not run, not passed).
- `node apps/annotate/run_tests.cjs`: **343/343**.
- Default tier: `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`
  — **2 failed, 3256 passed, 24 skipped, 4 deselected in 689.24 s**, single
  process, run alone. The two failures are `test_viewer_js_suite` and
  `test_annotate_js_suite`, the worktree's documented reds (the first has no
  projection here, the second refuses the main checkout's projection as built
  from trunk `3799d3be`); both tiers ran green directly, above. The 24 skips:
  12 `[real]` frames readers in `test_body_propagation`, 2 in `test_zone_rules`
  and 8 contact-suggestion checks, all because the main checkout's projections
  are trunk's build; the callout-link log check (the log is main-checkout
  only); one mesh re-extraction not installed. Over the 10-minute budget by
  1m29s: ledger row recorded, measurement appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- No browser suite or guard changed, so neither the browser runner nor the
  witness runner was run. The whole browser tier and the witness gate are the
  review's.

## Found on arrival

Nothing: the worktree was clean at `aea1aff6`; the main checkout was clean on
`master` at `b50ab523`.

## Blocked actions

None.

> **Correction (review, 2026-12-11):** the shots folder holds **109** files
> (17.9 MiB), not 107; `git ls-tree -r -l HEAD docs/sessions/reviews/shots_20261211_batch_1/`
> counts them. The report cites 34 of them. The drawing-cited total the plan
> watched as 103 on 2026-12-10 is 107 on this tree because the base body's
> hit-list pass added four sizes the sheets print; the two staged handoffs that
> restated 103 were corrected inline to 107.
