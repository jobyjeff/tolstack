# LESSONS 2026-12-13 — batch_3_is_walked_counted_and_the_next_is_staged

The review page is `docs/sessions/reviews/REVIEW_20261213_batch_3.md`; its
shots are in `docs/sessions/reviews/shots_20261213_batch_3/` (123 files after
the blank and duplicated ones were dropped, with `shots_manifest.tsv` beside
them: name, bytes, digest, written by the driver at each shot). The count went
8 → 12 (10 open rows, 0 lines unsigned on either model, A1 and A8 failing); it
rose because batch 3 entered five rows as named gaps and closed none, as it was
told to. **Batch 4 is not staged: the plan's third stop rule fired** (batch 4
would be the fourth batch since Jeff answered on 2026-12-10), and the stop
issue with the live test is
`docs/issues/ISSUE_20261213_batch_4_waits_on_jeff_the_third_stop_rule_fired.md`.
Nothing was written to the main checkout's tracked tree; its `data/scratch/b3walk/`
holds the root, the tools and the logs.

> **Correction (reviewer, 2026-12-13):** the shots folder holds **129** files,
> not 123 — the second commit (the tick re-test, `20d4fb3f`) added
> `offc_90_*` to `offc_93_*` (six shots) after this paragraph was written; the
> manifest has 129 rows and no `DUP` row. `offc_92_sign_block_in_flight.png`
> is uncited and shows the Sign block at rest, not in flight.

## What the ten minutes off the list found that no acceptance line would have

- **A form that arms in silence, 25 s after the double-click.** The 3D pane's
  form on either of the hub's proposed bearing shoulders (`high` proposals
  standing unchecked since 12-12) opens with an empty Faces box and a greyed
  tick, and nothing says it is waiting for the pane; two of my probes pressed
  inside that window, saw nothing, and I wrote "the form never arms" before a
  third probe watched the button and saw it arm at 24 and 26 s, after which the
  tick wrote one `bound` event in a second. The lesson for the walk is in
  Gotchas; the lesson for the page is that a control that is not ready looks
  exactly like one that is broken. A2 reads the grid's VERIFIED column; A7 reads
  the form's view controls; neither presses the tick.
- **A "your tick" that no tick can close.** The far-tab span's bolt has no mesh;
  the row still says "waits on your tick · its surface is not bound", the header
  counts it among the three, and the sheet prints it under "wait on a surface
  being bound". A1's words ("names the document or ruling it waits on") are met
  by a sentence that is false.
- **A question about a picture that is not there.** A rate edge's Sign block asks
  whether the picture shows the table cell; the Preview above it shows no
  picture. A3 passes because "there is none" is allowed.
- **New internal names written by this batch's own scripts** into the evidence
  the page prints (an edge id, two event file names, a crop path, a library
  event number). The fold the unmerged page-words handoff built would hide them;
  the scripts keep writing them, so the fold is a treadmill unless the writers
  change too.
- **The same eight batch 2 findings, because a handoff was force-completed
  unmerged.** The page-words handoff came back with REQUEST CHANGES at 05:05 and
  the board moved it to `completed/` at 15:17 with `(forced)`. The walk found
  every one of its rows still on the page; the count's "acceptance failing"
  column cannot see any of them. The board's `completed/` and the tree's
  content disagree, and a reviewer who trusted the board would have reported
  nine fixes that are not there.

The lines let through: A2 passes with 5 need-Jeff lines and 5 `wrong` lines
inside "signed"; A4 passes with 87 of 133 values read by hand, and this batch
added 13 hand readings and no link (batch 1 and 2 said so too).

## One change I would make to the acceptance list (for the strategy session; not made)

Add a line that presses a write and reads the log: "Every control that writes
(Sign, a tick on a standing proposal, a view save) says when it is not ready,
says it is writing, writes one event, and the page shows the write within a few
seconds; the walk counts the inbox's files before and after each press." Batch 2
proposed its middle; this walk's own misreading (a form that looked dead for 25 s) is exactly what a
line that presses and waits would have settled on the first try.
Second choice stays A4 re-worded to the share on a direct link, which fell from
46 of 120 to 46 of 133 this batch while the line kept passing.

## The stop rules, checked

The third fired. Looked for an answer of Jeff's since 12-10 in: the plan and
the scope doc; the forge notes (`C:\workspace\forge\data\inbox\atomic-notes\`,
newest `20261210T144711`); both event logs by `recorded_by` and `created_at`
(no `annotate-app:jeff` event after `0210` of 12-09, no `viewer:jeff` event at
all); the drawing inboxes (no 215256); the `needs: jeff` issues filed 12-10 or
later (all open); dispatch's `data/` (no todo store to read). The 12-11 issues
that say a question "was put to Jeff" are questions. Batch 4's handoffs were
therefore not written; the review page lists what they would hold so the
strategy session can stage them after his answer, and says his two 12-10 asks
would sit third batch running behind the page fixes and the open rows.

## How the tree was served (for the next reviewer)

- **Scratch root** `C:/workspace/tolstack/data/scratch/b3walk/` (gitignored):
  `data/inbox`, `data/meshes`, `data/projections` copied from the main checkout
  with robocopy (3 s), `docs/tolerance_stacks` copied from this worktree for the
  node tier's worksheet checks; then the rail's one line,
  `scripts\rebuild_projections.ps1 -RepoRoot C:\workspace\tolstack -DataRoot
  <root>\data -Tree <worktree> -AllowOlderTree`, run as a harness background
  job: 19 min 45 s, every stamp `24b1f79b` `dirty=False`, `behind_trunk=52`.
  That last number is why every shot carries "Data is older than the latest
  code — needs a rebuild" with a Rebuild button: integration is behind master,
  not stale. The rail regenerated `apps/viewer/vocab.gen.js` byte-identical.
- **Driver** `tools/drive.mjs` (batch 2's, retargeted: this worktree, port 8898,
  shots under `docs/sessions/reviews/shots_20261213_batch_3/`), plus a dozen
  lines that write `shots_manifest.tsv` (name, bytes, 16-hex digest, "DUP of
  <name>") at every shot, which `ISSUE_20261212_a_walks_cited_picture_can_be_blank…`
  asked for. It caught 3 blank PREVIEW crops (2,569 bytes) and 13 byte copies
  before any was cited; all 16 were deleted and the manifest trimmed.
- **Walk scripts** `tools/a1.py` … `a8.py`, `a2n.py`, `a6b.py`, `a6c.py` (batch
  2's, re-pointed; `a3.py` with the batch's new nodes and edges added),
  `offc1.py` … `offc9.py` (this walk's; `offc9.py` is the tick re-test), `count.py`.
- **Rate** came from a subagent reading the nine lessons and reviews, the board
  commits on `master`, the main checkout's `data/inbox/model-review/` by
  `recorded_by`, and `C:\workspace\dispatch\data\suite_times.jsonl`; its sums
  are in the review page's collapsed block.

## Gotchas

- **`Bash` `timeout` caps at 600 s even when asked for more**; a longer walk
  moves itself to the background and you read its task file. Pipe long walks
  into a log file and background them from the start.
- **A `grep -v` pipeline into a file prints nothing until the run ends** (the
  pipe buffers), so a log of 0 bytes mid-run means nothing.
- **The model select's option values are `topology:<id>` and `stack:<id>`**, not
  the bare id; `s.value = "vpa_pitch_linkage"` silently does nothing.
- **A click on a sub-stack header toggles it**; "Linkage at this pose" is open
  at rest and "Stop position" folded, and the fold state is remembered across
  loads in the same context. Find the `▸` ones before clicking, or you close the
  open one and count fewer open rows than the header.
- **The grid's `Collapse assemblies` becomes `Expand all`** and the collapsed
  state persists; a `find` by the first label returns `undefined` on the next
  page and the `.click()` throws inside `evaluate`.
- **`__scene.lightState()` is a list of lights**, each with `overlays`; there is
  no `.lit`. A hover is drawn when some light has `overlays > 0`.
- **A `#detail` element screenshot shows the Preview's top**, not the Sign
  block lower down; two "in flight" shots were byte copies of the feature's
  Preview at rest. Screenshot the Sign `details` element itself.
- **The form's tick is `button[data-form-act="ok"]`** and is `disabled` while
  the form is `data-form-waiting` for the pane's edit; a JS `.click()` on it
  does nothing and reports nothing. Wait for the attribute to clear before a
  press, and read it when a press "did nothing".
- **A Sign press's file took 22 s through the HTTP grant on a loaded box**;
  the row and counts turned after the served log's rewrite, later still. Give
  each press its minute and count the inbox's files, as batch 2 said.
- **The pane's hover-while-opening needs the pointer to move onto the pin**
  (two moves); a single `move` straight to the point did not raise the page's
  hover.

## Decisions taken without the handoff saying

- **A2 is recorded as passing** with 5 need-Jeff and 5 `wrong` lines inside the
  signed count, as the line's words say ("signed off") and as batch 2 counted
  "signed". The page says both figures.
- **The count's "lines not signed" is printed both ways** (v2 alone, and with
  v1): 0 either way.
- **The eight batch 2 findings still on the page are listed again** (items 1 to
  7) rather than passed over, so the record says the tree they were found on is
  the tree they are still on; they are not re-filed (the unmerged handoff's
  issue rows own them).
- **The blank and duplicated shots were deleted** rather than left for the
  reviewer to find; the manifest says what was taken.
- **The rate agent's "lines signed 208"** counts the fingerprint's 16 re-signs
  and the blades' 2 re-signs; the net new lines (190) are given beside it.

## Test record

All in this worktree at `24b1f79b` plus this branch's docs. The diff touches
nothing outside `docs/`.

- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/b3walk`:
  **659/659**, the `[real]` tier armed against the scratch root (24 s).
- `node apps/annotate/run_tests.cjs`: **346/346** (43 s).
- Default tier: `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs --durations=15`
  in the worktree — **2 failed, 3375 passed, 28 skipped, 5 deselected in 764 s**, single
  process, run alone after the driver had quit. The two failures are
  `test_viewer_js_suite_is_green` and `test_annotate_js_suite_is_green`, the
  worktree's documented reds (no projection here; the main checkout's is
  trunk's build); both tiers ran green directly, above. The 28 skips are
  `[real]` checks that refuse the main checkout's projections, built from
  `64acd2a37048`: 12 in `test_body_propagation`, 4 in `test_zone_rules`, 8
  contact-suggestion checks, the callout-link log (main-checkout only), one
  mesh re-extraction not installed. Over the 10-minute budget by 2m44s:
  ledger row recorded, measurement appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- No browser suite or guard changed, so neither the browser runner nor the
  witness runner was run beyond the walk's own driver (one browser-slot run,
  taken and released by `drive.mjs`). The whole browser tier and the witness
  gate are the review's.

## Found on arrival

Nothing: the worktree was clean at `24b1f79b`; the main checkout was clean on
`master` at `a8e5f774`. Nothing was committed there this session (no batch to
stage).

## Blocked actions

None.
