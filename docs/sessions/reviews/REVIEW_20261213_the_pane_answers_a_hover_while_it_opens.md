---
type: review
handoff: docs/sessions/active/HANDOFF_20261212_the_pane_answers_a_hover_while_it_opens.md
reviewer: agent
date: 2026-12-13
verdict: APPROVE
blockers: 0
---

# Review 2026-12-13 — the_pane_answers_a_hover_while_it_opens

**Verdict: APPROVE, 0 blockers.** One inline fix to the lesson (a correction
blockquote, below), one overlay entry extended, one issue filed for two reds
that are integration's, not this branch's. The handoff's sub-1 s hover target
is not met. The lesson reports that plainly and files the remainder as its own
issue, which is what the handoff asked for when the target is missed.

The branch is the first run of this handoff: 11 commits on
`handoff/the_pane_answers_a_hover_while_it_opens` (`3e7535c8` … `f33887cc`),
none already in `integration`. Review branch commits: `fd99020c` (merge of
the handoff), `6026f6f3` (inline fix and overlay), `5bd94ff6` (merge of
integration, which had moved to `59d43c76`), then this report.

## What was verified

**Deliverable 1 — `isolate parts` answers when its named parts are open.**

- `scopeToParts` (`apps/annotate/app.js`) loads the named parts first, lit
  ones ahead (`AA.nextToLoad` and `AA.litShas` in `commands.js`). A cold
  scope is framed on its first part, then over all of them unless the reader
  moved.
- The context then loads outside the queue in `loadScopeContext`: batches
  of `AA.CONTEXT_BATCH`, and `givePageATurn` (the queue's new `whenIdle`,
  then `requestIdleCallback` capped by `AA.CONTEXT_IDLE_TIMEOUT_MS`)
  between batches. Progress is on `window.__sceneContext`.
- `light` is in `AA.UNQUEUED_VERBS`. The message listener runs it at the
  gate, ahead of the queue.
- `scene._loadPart(sha, {quiet})` runs `_syncHover` when a part lands.
  `onPartLoaded` re-applies the light, and it fires from `loadPart`'s
  wrapper, so quiet context parts get it too. A light naming a part still
  loading is applied when it lands, and nothing throws on a part not yet
  open.
- `ExecQueue`'s `_pending` and `_idle` counters are balanced on both the
  resolve and the reject path.

**Deliverable 2 — the table.** It re-derives from the run JSONs under
`data/scratch/pane1212/runs/`. Two of the "after" runs predate the final
code, so the columns mix code states. That is the inline fix below. On the
final code the hover-to-lit time went from 39.8 s to 8.8 s (end stop) and
from 19.1 s to 13.9 / 9.4 s (kinematic). It is not under 1 s. The boot
issue (`ISSUE_20261212_a_hover_in_the_panes_first_seconds_waits_for_its_boot_and_its_first_part.md`,
`audience: strategy`, frontmatter checked) carries the remainder with
options.

**Deliverable 3 — the row menu while the pane loads.**
`VA.rowMenuPlan` takes `loading`:

- A feature row gets the one disabled line "3D pane still loading"
  (`aria-disabled`).
- Part and body rows keep show/hide through `canView: paneUp`.
- `reopenRowMenu` re-plans an open menu when the iframe loads. It is a
  no-op once the reader has closed the menu, because `menu` is nulled on
  close.
- The 2 s and 10 s shots are in the shots folder.

**Deliverable 4 — the flaky suites wait on state.** The "3D pane follows
the selection" check now confirms the chain row and the page's selection
before it waits on the pane. The scene suite waits for the anchors message.
The light check polls. Nothing was loosened: the asserted end states are
unchanged.

**Deliverable 5 — the cold read.** It was 4.69 s, so option 1 was built.

- `feature_identity.served_log(..., files=)` and `AA.servedLogDoc(...,
  files)` agree on `SERVED_LOG_FILES_FIELD`. `tests/test_identity_fold_is_paired.py`
  pairs them, and no fold reads the field.
- `write_served_log` loads `(name, event)` pairs equivalently to
  `load_events`.
- `FsaAdapter._primeFromServedLog` takes as read only the names the served
  log maps to an event it actually has, and never overwrites an event
  already read. A missing or unreadable served log leaves every file to be
  opened, as before.
- After the change the cold read is 0.17 s and the press reaches disk in
  1.8 s (23 folder calls, against 447).

**Bookkeeping.**

- **Issues.** Resolved, each with its measurement: the hover issue, the
  first-write issue, the 3D pane flake, the chain-study step. The anchors
  issue stays open, waiting for a whole tier. The batch 1 walk's row 9 has
  its addendum.
- **Witness specs.** Two were added and two changed. `--unenrolled` lists
  none of this branch's guards. The annotate pin was raised to 348/348 with
  the names hash `a5e27f404b5d`, in `scripts/guard_enumeration.mjs`.
- **Docs.** `docs/ANNOTATION_SURFACE.md` states the new answer point.

**Mandatory checklist items.** This is not a stack and not a topology data
change, so the traced-ratio, `source_ref` and vocabulary-pairing items are
N/A. The one new field name is a module constant on both sides, paired by a
test. No `claim` fence was added. No projection builder changed.

## Tests

| Run | Tree | Result |
|---|---|---|
| Risky subset (pytest: identity fold, served log, js vocabulary, guard enumeration, docs pairings) | `fd99020c` | 254 passed |
| Viewer fast tier / annotate fast tier | `fd99020c` | 652/652, 348/348 |
| Viewer fast tier / annotate fast tier | `5bd94ff6` | 655/655, 348/348 |
| Default tier (scratch-root `[real]` armed) | `5bd94ff6` | 3337 passed, 0 failed, 26 skipped, 716 s |
| Whole browser tier | `fd99020c` (before integration moved) | 53/56, 4054 s |
| Whole browser tier | `5bd94ff6` | 53/56, 4039 s (runner's own ledger row) |
| Witness gate `--changed-since integration --budget-min 10` | `5bd94ff6` | 14/14 witnessed, 14 of 33 selected reached in 13m42s, 19 left to the sweep (budget); exit 0 |

No contention header lines were printed by any runner in this repo, so there
is nothing to quote from them.

The default tier's 716 s is over the ten-minute budget. It is appended as a
2026-12-13 measurement to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`
(`status: deferred`, unchanged).

**Every red in the whole tier was baselined with `--only` on both trees.**
The baseline is a detached worktree at integration `59d43c76` with its own
scratch root, `pane1212base`. The merge is `5bd94ff6` on `pane1212rev2`.

| Suite | Whole tier | `--only` base `59d43c76` | `--only` merge `5bd94ff6` | Disposition |
|---|---|---|---|---|
| the map (the counts on both models …) | red on both runs | 31/32 FAIL | 31/32 FAIL | integration's: filed |
| the study's one sheet (one landscape letter page …) | red on both runs | 10/11 FAIL | 10/11 FAIL | integration's: filed |
| the tree holds still | red at `fd99020c` only; green at `5bd94ff6` | 5/5 | 5/5 | timing flake under the whole tier |
| the grid is the checklist | red at `5bd94ff6` only | 20/20 | 20/20 | the check's weak wait: filed |

- **Map and sheet.** Filed as
  `ISSUE_20261213_two_real_browser_checks_red_on_integration_since_the_blades_axial_chain_landed.md`.
  Both are red on integration alone. The map's layout notes that
  `pitch_link_bolt_in_straight_bushing` and
  `pitch_link_straight_bushing_transition_fit` cross, and the sheet no
  longer fits one letter page. Both trace to the blade-chain handoff's v2
  topology change (`632ffcaa` / `9cb57a52`).
- **The tree holds still.** At `fd99020c` its DIAG read `features []` and
  `selectedMs 20409`: the selection took 20 s to arrive under the whole
  tier's load. ISSUE_20261208 closed this shape as check timing under load,
  and it passed in the second whole tier and in every `--only` run. One
  caution for the next reviewer: this branch lengthens the kinematic page's
  context loading (last load at 88–102 s against 53 s, the lesson's own
  number). That load sits under any suite that runs beside it. If this suite
  reds again in a whole tier, start from that.
- **The grid is the checklist.** The red sub-check is "a cancelled folder
  pick says no folder was granted and nothing was written". It read
  `"Signing…"`, the press's in-flight words, because the check's wait takes
  any non-empty text in `.ck__said` and the refusal had not landed yet. The
  press writes a model-review event, which goes through the review writer,
  not `FsaAdapter._readEventFiles`. This branch's `fsa.js` change is
  therefore not on that path, and nothing else in the diff touches the
  Checklist. Alone, it is 20/20 on both trees, each printing the refusal's words. Filed as
  `ISSUE_20261213_the_cancelled_folder_pick_check_reads_signing_under_load.md`
  (fix shape: wait for words other than `VA.REVIEW_SIGNING_WORDS`).

## Findings

- **Nit (not filed): `reopenRowMenu` and the feature-row loading line have
  no browser coverage.** `rowMenuPlan`'s `loading` cases are covered in
  `apps/viewer/tests.js`. The menu re-planning in place when the iframe
  loads is covered only by the lesson's 2 s and 10 s shots. It is cheap to
  add the next time the right-click suite is touched.
- **Note (not filed): `files` has two shapes under one name.** The
  feature-identity served log's `files` is `{file name: event id}`. The
  model-review served log's `files` (from `a_sign_press_is_one_event…`) is
  an array, index for index with `events`. Each is paired within its own
  stream and nothing reads one with the other's code, so this is not a
  defect. A reader moving between the two should know.
- No should-fix remains unfixed, so no further issue is due from findings.

## Inline edits (review artifacts only)

- **The lesson's after columns.** A correction blockquote was added before
  "Under 1 s was the target". `after_k1` (21:39) and `after_e3` (21:43)
  predate `1d62e2d7` (21:40) and `cf3e1c4d` (21:48). The final code's rows
  are `final_after_e`, `final_after_k` and `after_k2`. The table itself is
  left as written.
- **Overlay `docs/prompts/REVIEW_AGENT.md`.** The entry "'A part is open'
  is not 'the pane is settled'" gains a note:
  - `isolate parts` now answers early, so a check waits on
    `window.__sceneContext.loading === false`.
  - `light` jumps the queue.
  - A verb added to `UNQUEUED_VERBS` runs ahead of `isolate`, `goto` and
    `model`.

## Merge conflicts, both sides

- **`fd99020c`, the handoff into the review branch.**
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`
  had two appended 2026-12-12 measurements, one from each side. Both were
  kept in date order.
- **`5bd94ff6`, integration into the review branch.**
  - The same ISSUE_20261022 had appended sections on both sides. All were
    kept.
  - `ISSUE_20261119_the_first_write_of_a_page_still_opens_every_event_file_to_find_the_next_seq.md`
    had this handoff's "Resolved 2026-12-12" on one side and integration's
    a_sign_press addendum on the other. Both were kept, and
    `status: resolved` stands.
  - Seven files were touched by both sides; only these two conflicted. The
    fast tiers, the default tier and the whole browser tier all ran after
    this merge.

## Found on arrival

Nothing: the review worktree was clean and the review branch had no prior
commits.

The witness gate's selection covered this branch's new and changed specs:
the `whenIdle` and opening-loads guards, the served-log shape, the
first-write guard and the right-click menu's loading line. Every one it
reached was witnessed. The 19 it did not reach are browser entries, and they
are the sweep's under the review cap.

## Landing

Fast-forward `integration` to the review branch with
`git fetch . review/the_pane_answers_a_hover_while_it_opens:integration`,
then `git push origin integration`. Trunk (`master`) is not touched.

### Integration moved before the landing (2026-12-13)

Integration had moved to `655fde18`, which added the reviewed
`two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap`:
`zone_rules`, `body_propagation`, `feature_dof`, their tests, docs, six
witness specs and an overlay entry. Merged as `174199f9`. The only conflict
was ISSUE_20261022, where both sides appended measurement sections; all were
kept. `docs/prompts/REVIEW_AGENT.md` auto-merged.

That change and this branch share no code file, so the merged tree was
re-checked with a pytest subset rather than every tier: the three changed
test modules plus the claims, architecture, identity-fold, JS-vocabulary,
SOP, viewer-README and mutation-witness pairings gave 454 passed and 18
skipped in 215 s. The browser tier and witness gate above stand for this
branch's code, which the merge did not change. The other side's review ran
its own tiers.
