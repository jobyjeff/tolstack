# LESSONS 2026-12-12 — batch_2_is_walked_counted_and_the_next_is_staged

The review page is `docs/sessions/reviews/REVIEW_20261212_batch_2.md`; its
shots are in `docs/sessions/reviews/shots_20261212_batch_2/` (127 files,
15 MB; the page and the two walk issues cite 44 of them). The count went
192 → 8 (5 open rows, 0 v2 lines unsigned, A1, A2 and A8 failing). Batch 3
is ten handoffs (nine plus its reviewer), committed **in the main checkout's
sessions root** (`master` `af3f822c`, "stage batch 3: ten handoffs from the
batch 2 walk") through the guard's carve-out, exactly in the handoff's form:
one `git -C C:\workspace\tolstack add <ten paths>` and one
`git -C C:\workspace\tolstack commit -m "<one line>"`, from the PowerShell
tool (Bash mangled the `C:\workspace\tolstack` backslashes into
`C:workspacetolstack`). Nothing of batch 3 is on this branch. Every
frontmatter parses (`dispatch.lifecycle.parse_frontmatter`, printed in the
report) and every `depends_on` names a file in the sessions tree.

## What the ten minutes off the list found that no acceptance line would have

- **A write that lies about having happened.** The grid's Sign button changes
  nothing on press and lands its event 45 s to two minutes later; presses in
  that window each write an event with the same `seq`; an unanswered press
  writes the answers clicked afterwards. Every acceptance line reads the
  page's state, none presses a control that writes and waits for the write.
  Batch 1's walk pressed Sign once and saw it land; it did not press twice.
- **A page that is correct once drawn and blank for eleven seconds.** The
  shell is hidden until the first read answers (batch 2's fix for the untrue
  loading page), and the first read is eight megabytes. The list reads the
  page at rest.
- **A disclosure with nothing behind it** ("The joint" → "no joint block"), a
  **hover that draws a verdict** the plan says not to draw ("this joint needs
  selection at assembly"), and **internal names in authored evidence prose**
  (a script path, an event number, a bbox). The acceptance lines check what
  is shown, not what the words say.
- **A window size, again**: ELEMENT itself is past the column's edge at 1366
  on the model grid, and the kinematic page's open-count table is below the
  fold at 768.

The lines let through: A2 passes on v2 and fails on v1, and the count's
convention (v2 only) makes v1's 178 lines invisible to the number Jeff
watches; A4 passes with 74 of 120 values read by hand, as batch 1 said.

## One change I would make to the acceptance list (for the strategy session; not made)

Add a line that presses: "Every control that writes (Sign, a bind, a view
save) says it is writing, writes once, and the page shows the write within a
few seconds of it landing." A6 ("every button changes what is shown") is
satisfied by a button that changes a chip; the two batch walks' worst
findings were both writes (batch 1: the picker's exception; batch 2: twin
events). Second choice, as batch 1 said: re-word A4 to the share on a direct
link.

## The stop rules, checked

None fired: the list does not pass (A1, A2, A8), the count fell (192 → 8),
and batch 3 is the third batch since Jeff answered on 2026-12-10. Batch 3's
reviewer is told, in its handoff, that batch 4 would be the fourth and that
the third rule fires for it unless Jeff has answered something by then.

## How the tree was served (for the next reviewer)

- **Scratch root** `C:/workspace/tolstack/data/scratch/b2walk/` (gitignored;
  safe to delete after the review). `inbox`, `meshes`, `projections` copied
  from the main checkout with robocopy from PowerShell; every builder run
  from this worktree with `--data-root` by `tools/build.sh` (batch 1's,
  retargeted): 19.5 minutes, 17.7 of them the contact suggestions. The
  page then shows "Data is older than the latest code" because
  `integration` is 29 commits behind `master` (`behind_trunk` in the stamp),
  not because anything is stale; after the batch merge 8000 will not show it.
- **Driver** `tools/drive.mjs` (batch 1's, retargeted: this worktree, port
  8899, shots under `docs/sessions/reviews/shots_20261212_batch_2/`). The fake
  folder picker writes under the scratch root's `data/inbox/model-review`,
  `feature-identity` and `feature-views` only; Jeff's logs were 212 and 268
  files before and after, the binding log's digest unchanged.
- **Walk scripts** `tools/a1.py` … `a8.py`, `a6b.py`, `a6c.py` (batch 1's,
  re-pointed), `a2n.py` (A2 on the grid, since the Checklist row is gone),
  `off1.py` (batch 1's), `offb1.py` … `offb7.py` (this walk's), `q1.py`,
  `offq.py`; `tools/count.py <failing>` for the count.
- **Rate** came from a subagent reading the nine lessons and reviews, the
  board commits on `master` and `C:\workspace\dispatch\data\suite_times.jsonl`
  (field names: `ts`, `repo`, `tier`, `seconds`, `handoff`, `role`, `sha`,
  `tree`, `slot_wait_s`); its arithmetic is in the review page.

## Gotchas

- **The grid IS the hit list.** `data-nav-kind="checklist"` rows are gone;
  the counts are `.ck__count button.ck__stat[data-review-count]`, a row's
  state is `td.tvcell--verified[data-review-state]`, the Sign block is a
  `details` in `#detail` whose button is `button.ck__go` and whose verdict is
  a `select.ck__verdict` (default `checked`), not buttons.
- **A sub-stack header scrolled out of view does not unfold on a mouse
  click at its page coordinates** (the click lands on nothing). Scroll it
  into view first; it unfolds. I nearly filed "the hub sub-stack does not
  open".
- **A Sign press lands long after the press.** A row that turned "1 s after
  the press" in one script was the previous script's press landing. Count
  the inbox's files, not the page, and give each press its own minutes.
- **The page's first paint is 11 to 12 s on this served root.** A script that
  reads the grid after a 6 s wait reads nothing; the batch 1 scripts' waits
  were 5 to 7 s and had to grow to 9 to 12.
- **Filenames over about 90 characters in the scratchpad fail to open**
  (`FileNotFoundError` on a name a glob just returned, and
  `parse_frontmatter` returns `{}`): the scratchpad path plus the slug passes
  MAX_PATH. The same files parse in `C:\workspace\tolstack\docs\sessions\`.
  Check frontmatter where the file will live, not in the scratchpad.
- **`Rows: labelled` reads as "nothing" by a first-row signature** on the
  model page too (its first row is a node row with no label to drop); read
  an edge row.
- **The 3D word in the grid opens the pane and nothing else for a while**:
  the form on the feature arrives once the pane has its parts.

## Decisions taken without the handoff saying

- **The count's "lines not signed" counts v2 only**, as both earlier rows
  did; the page says what it would be with v1 (186). Batch 3's reviewer is
  told to print both.
- **A2 is recorded as failing on v1** (0 of 178) though every v2 line is
  signed; the line's words are "every line of the hit-list", and the grid
  draws v1's 178.
- **Jeff's two 12-10 asks are not staged, for the second batch running.**
  The handoff staged them only "if the above is small", and the above is
  nine handoffs. The review page says so in its first paragraph of "Not
  looked at", and batch 3's reviewer is told to stage them unless its
  findings fill batch 4 too.
- **The slide row and the lug seat are not staged**: the slide waits on the
  215256 drawing (Jeff's list) and on F1; the lug seat's reading is a
  strategy call the 12-11 burndown kept. The two profile rows and the
  piston body's tilt are staged (Jeff's ruling and the burndown's option
  (b) exist); the mount's clocking row is staged to become a gap, which will
  raise the open count by one, said in the handoff and the reviewer's.
- **F4 and F11 of the fresh read are staged as one model handoff** (the one
  that touches `topology_vpa_end_stop_v2.json`); F1 and F2 are not (F1 needs
  the drawing on Jeff's list; F2 is a question for him).
- **v1 is worked down the hit-list in batch 3**, since A2 fails on it and
  the grid draws it; its handoff fences the ten copied edges and v1's
  frozen values.
- **The sign-off writer's defect got its own handoff at the head of lane
  B**, before the page-words handoff, because it writes Jeff's log.
- **One sign-off attempt per row**, eight events in the scratch copy, none
  in Jeff's log; the scratch copy's log now holds twin seqs on purpose, as
  the evidence (`0269`..`0276`).

## Test record

All in this worktree at `bf96371a` plus this branch's docs. The diff touches
nothing outside `docs/`.

- `node apps/viewer/run_tests.cjs`: **549/549**, one tier skipped (`[real]`,
  no projection in a worktree — not run, not passed).
- `node apps/annotate/run_tests.cjs`: **344/344**.
- Default tier: `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`
  — **2 failed, 3296 passed, 26 skipped, 5 deselected in 710 s**, single
  process, run after the walk's build and driver had finished. The two
  failures are `test_viewer_js_suite_is_green` and
  `test_annotate_js_suite_is_green`, the worktree's documented reds (no
  projection here; the main checkout's is trunk's build); both tiers ran green
  directly, above. The 26 skips are `[real]` checks that refuse the main
  checkout's projections, built from `64acd2a37048`: 12 in
  `test_body_propagation`, 3 in `test_zone_rules`, 8 contact-suggestion
  checks, the callout-link log (main-checkout only), one mesh re-extraction
  not installed. Over the 10-minute budget by 1m50s: ledger row recorded,
  measurement appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- No browser suite or guard changed, so neither the browser runner nor the
  witness runner was run beyond the walk's own driver (one browser-slot
  run). The whole browser tier and the witness gate are the review's.

## Found on arrival

Nothing: the worktree was clean at `bf96371a`; the main checkout was clean on
`master` at `ee35deb9`. It now carries `af3f822c` (batch 3's ten handoffs)
and nothing else.

## Blocked actions

None.
