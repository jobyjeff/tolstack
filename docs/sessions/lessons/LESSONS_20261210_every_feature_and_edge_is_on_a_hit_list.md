# LESSONS 2026-12-10 — every_feature_and_edge_is_on_a_hit_list

The hit-list: one line per node and per edge of every model, a sign-off per
line as an immutable event, a Checklist on the page, and the study header's
count of signed lines. Plan of record: `docs/PLAN_many_streams.md`, decision 2
and acceptance line A2.

## The stream's schema

One file per sign-off, `data/inbox/model-review/<NNNN>_<line>_review.json`,
schema `joby.tolerance_stack/model-review/v0` (`tolerance_stack/model_review.py`
owns every word below; the page reads them generated, `REVIEW_*` in
`apps/viewer/vocab.gen.js`):

| field | what |
|---|---|
| `event_id`, `seq`, `created_at` | identity and order (the fold sorts by `seq`, then log order) |
| `recorded_by` | `agent:<handoff-slug>` (the script) or `viewer:<reviewer>` (the page) |
| `topology_id`, `line` | the model, and `feature:<node>` or `edge:<edge>` |
| `answers` | every question in `QUESTIONS`, each `yes`, `no` or `does_not_apply`; a question not asked of the line's kind is always `does_not_apply` |
| `verdict` | `checked`, `corrected`, `wrong`, `needs_jeff` |
| `what` | required on `wrong` and `corrected` |
| `question` | required on `needs_jeff` |
| `evidence` | a non-empty list of objects over `document, revision, sheet, view, zone, run, crop, file, note` |
| `snapshot`, `fingerprint` | the line's `value`, `citation`, `binding` (the faces, per part) and `ends` as signed, and its sha256 |
| `supersedes` | the sign-off it replaces on that line, if any |

The fold: a sign-off counts only while its fingerprint is the line's. When the
value, the citation (the read part, not the export runs), the bound faces or an
edge's ends move, the line reads `not_checked` and `changed` names what moved.
Among the sign-offs that count, a person's wins over an agent's, and the latest
wins within each. Refusals: `checked` with a `no`, `wrong` with none, a missing
`what` or `question`, no evidence, an unanswered question, a person's actor on
the script.

Served: `data/projections/viewer/model-review/checklist.json` (the lines,
stamped and gated; `scripts/build_model_review_projection.py`, on the rebuild
rail as step "model review") and `.../log.json` (a copy of the inbox, no stamp,
rewritten by the script, the builder and the page). The page folds the log
against the lines itself. A sign-off shows without a rebuild. A line's binding
and crop are as of the last build.

## The script, to copy

From a worktree, the inbox is the main checkout's:

```
C:\workspace\tolstack\venv-win\Scripts\python.exe scripts/review_model.py --data-root C:\workspace\tolstack\data list --topology vpa_end_stop_v2 --state not_checked --body base
C:\workspace\tolstack\venv-win\Scripts\python.exe scripts/review_model.py --data-root C:\workspace\tolstack\data show --topology vpa_end_stop_v2 --line edge:piston_cover_flange_to_end_stop
C:\workspace\tolstack\venv-win\Scripts\python.exe scripts/review_model.py --data-root C:\workspace\tolstack\data sign --actor agent:<slug> --topology vpa_end_stop_v2 --line edge:<edge> --verdict checked --answer value_is_the_callout=yes --answer callout_is_this_feature=yes --answer crop_shows_the_callout=yes --answer edge_joins_its_features=yes --evidence document=<dwg> --evidence sheet=<n> --evidence run=<run_id> --evidence "note=<what was read>" --dry-run
C:\workspace\tolstack\venv-win\Scripts\python.exe scripts/review_model.py --data-root C:\workspace\tolstack\data sign --actor agent:<slug> --from-report signoffs.json --dry-run
```

A report is `{"signoffs": [{"topology", "line", "verdict", "answers": {...},
"evidence": [{...}], "what"?, "question"?}]}`. Either every row is written or
none is. Repeated `--evidence key=value` flags make ONE evidence entry. Use a
report for several entries.

## Lines per body (model v2, 2026-12-10)

263 lines (112 features, 151 edges). The counts are re-measured from
`checklist.json`; do not pin them.

| body | features | edges | cited | own crop | bound (features) | under the end-stop study |
|---|---:|---:|---:|---:|---:|---:|
| base (ground) | 40 | 54 | 49 | 46 | 30 | 54 |
| pitch_plate | 42 | 58 | 46 | 38 | 23 | 44 |
| blade | 18 | 27 | 24 | 20 | 10 | 27 |
| pitch_link | 6 | 5 | 7 | 5 | 3 | 10 |
| tan_link | 6 | 5 | 7 | 5 | 2 | 10 |
| across bodies | 0 | 2 | 2 | 1 | 0 | 2 |

147 lines stand under "Blade pitch at the end stops". One is signed: the pilot
bore, `wrong`, by this session (below). That line is in no study row.

## What I noticed about the model while listing it

- **The pilot bore (`piston_cover_pilot_bore`) is signed `wrong`.** The event is
  `data/inbox/model-review/0001_feature_piston_cover_pilot_bore_review.json`.
  The page showed the crop of `piston_cover_flange_to_end_stop`, 82.154 ±0.020
  on 214958-002 sheet 3 SECTION CUT A-A (run `20261020_134315_214958-002-A`).
  That is the end-stop length, not a size of this bore, and the bore has no
  size citation of its own. Its binding is right: Jeff's faces 92 and 93 fit
  one cylinder, Ø58.572, on the part's axis (`fits.json`). The line survived
  the projection rebuild: the builder printed `1 signed, 1 wrong`.
- **Two edges belong to no body.** `pitch_link_length` and `tan_link_length`
  are drawn on the link assemblies, whose parts ride with two bodies
  (`Topology.body_of` answers `None`). They are grouped under "Across bodies".
- **69 of the 151 edges carry no value** (`value_source: derived`). Some are
  gap edges, whose zone comes from their two ends' sizes. Others are
  structural edges still waiting on their part's drawing (the topology
  projection's `drawing_status`). On those lines, `value_is_the_callout` is
  `does_not_apply` or `no`: there is nothing to compare yet.
- **20 cited lines have no crop of their own.** A checker answers
  `crop_shows_the_callout` from the drawing itself there, and says so in the
  evidence.
- The picture problem (A3) is the Preview's, not the Checklist's: the
  Checklist shows a line's own crop or none. The Preview still falls back to
  the part's first crop. That page fix is owned by the staged page handoffs.

## Decisions not in the handoff

- **Where the table sits.** The Checklist takes the results column, above the
  Preview, and the map and grid stay. That way a row selects its element on
  both, as deliverable 4 asks. The nav entry is the first row under Studies.
- **What un-signs a line.** The snapshot holds only the faces. Who bound them,
  and whether Jeff ticked them, are left out, so a tick does not un-sign a
  line. Export run lists are also left out of the citation, so a re-synced run
  list does not un-sign one either.
- **Jeff signs through a folder grant** (`apps/viewer/storage/review_writer.js`).
  It is the viewer's first write. It tries the annotator's saved handle on the
  same origin first, so he is asked at most once per browser.
- **The question words are in two places on purpose.** The page's
  `VA.REVIEW_QUESTIONS` words are for a reader. The script's `QUESTION_PROMPTS`
  are for an agent. The keys are generated, so they cannot drift.

## Gotchas

- `selectTopology`'s `state.studyId = null; state.detailImage = null; // The
  tree's folds` is a witness anchor
  (`browser__real-switching-topology-keeps-the-density-and-the-value__d6e10c46.json`).
  Insert nothing between those lines.
- A browser guard whose name is a template literal can never be enrolled. Name
  each guard with a fixed string and print the numbers with `console.log`.
- A heredoc edit script mangled `\v` in a PowerShell path (memory note
  `tolstack-bash-heredocs-and-background-runner-kills`). Write edit scripts
  with the Write tool.

## Sites this reaches, and those it does not

- **Reaches:** the Checklist row in the nav, the table, an open row and Jeff's
  sign-off from it; the map and grid selection a row makes; the line's own crop
  card; the header of every kinematic study (any study whose rows stand on
  lines, not only the end-stop study); both models, v2 and v1. v1 also gets a
  Checklist, 178 lines.
- **Does not reach:** the Preview's fallback to a part's first crop (A3). That
  is the staged handoff `a_feature_shows_its_own_citation_or_none`. Chain
  studies have no count in their header; only kinematic studies do. There is
  no deep link to the Checklist, and the pane is short:
  `docs/issues/ISSUE_20261210_the_checklist_sits_in_the_short_results_pane_and_has_no_address.md`.
- **Absent input:** with no `checklist.json` built, the nav offers no
  Checklist and the study header shows no count. A line with no citation, crop
  or binding reads "none" or "no" in its open row.

## Verified

- Default tier, this worktree:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
  Result: 2 failed, 3227 passed, 23 skipped, in 630 s.
  - The first failure is `tests/test_viewer_js_suite.py`, the documented
    worktree-only skip of the node-fs tier.
  - The second was a spec file name of this branch's, renamed since.
    `tests/test_mutation_witnesses.py` is now 49 passed.
  - The run was over budget by 30 s. The ledger row is recorded, and the
    measurement is appended to
    `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- `tests/test_model_review.py`: 18 passed.
- `node apps/viewer/run_tests.cjs`: 531/531. One tier skipped: node-fs reads
  the worktree's absent `data/`.
- `node apps/annotate/run_tests.cjs`: 343/343, its `[real]` checks included.
  The topology projection was rebuilt from this tree first.
- `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack --only "the model's Checklist"`:
  14/14.
- `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack`,
  with a repeated `--only` for each of the 14 new guards: 14/14 witnessed, in
  10m13s.
- Projections rebuilt in the main checkout by hand, because
  `rebuild_projections.ps1` refuses a worktree: `build_topology_projection.py`,
  then `build_model_review_projection.py`. The builder printed
  `vpa_end_stop_v2: 263 lines, 1 signed, 1 wrong`.

## Re-run 2026-12-10 — review round 2

Review: `REVIEW_20261210_every_feature_and_edge_is_on_a_hit_list.md`, REQUEST
CHANGES with one blocker.

- **B1 fixed: the Checklist printed a rounded value with a band worked out in
  JavaScript.** 31 of 202 valued lines printed a number that was not the
  transcribed one, all of them inch-converted values. `VA.reviewValueText` now
  prints `nominal [min, max]` through `VA.fmt`, with no rounding and no
  computed band. On the real `checklist.json`:
  - `feature:gas_spring_mount_bushing_bore` `{47.5696, 47.5696, 47.7012}` prints
    `47.5696 [47.5696, 47.7012]`;
  - `edge:blade_outboard_bearing_od_to_bore` prints `0 [-0.09017, 0.09017]`.

  The new fast-tier test is "the Checklist prints a line's value and limits as
  transcribed, four decimals and all". I wrote round 1's formatter without
  reading the README's "The one rule: the viewer computes nothing". A new view
  should read that rule before it prints a number.
- **S1 fixed.** `apps/viewer/README.md` now names the one write and lists
  `review_writer.js` and `checklist` in the Layout. A new section, "The
  Checklist — the model's hit-list", describes the page.
- **Nits:**
  - N1: the pilot bore's own case is tested. Given a cited size in a scratch
    copy, its `wrong` line reads not checked, with `changed == ["value", "citation"]`.
  - N2: "opening a row selects its element in the grid" is asserted, on the
    end-stop edge.
  - N3: a row's day, and an open row's time, are on the reader's own calendar
    rather than UTC.
  - N4: both folds skip an event whose `seq` is not a whole number, a boolean
    included.
- **Witnesses.** The grid guard is witnessed by the runner (51 s). The
  fast-tier spec read "red before the mutation" with `--repo C:/workspace/tolstack`,
  because that projection is not paired with this tree. It was proved by hand
  instead: the spec's `find`/`replace` applied in the worktree took
  `node apps/viewer/run_tests.cjs` to 531/532, failing exactly that test, and
  reverting it restored 532/532.
- **The reviewer's note.** The main checkout's `topologies.json` and
  `model-review/checklist.json` are stamped from this handoff branch. I rebuilt
  them again at `439bc994` for the annotate `[real]` checks, which had skipped
  because `tolerance_stack/model_review.py` is in the topology projection's
  input closure. Until this lands on trunk, a trunk `rebuild_projections.ps1`
  refuses those projections loudly (the known class,
  `ISSUE_20260806_concurrent_worktrees_clobber_the_shared_viewer_projection`),
  and the gate clears at the batch merge.

**Round 2 verified:**
- Default tier, `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`,
  in the worktree: 2 failed, 3228 passed, 23 skipped, 652 s (over budget by
  52 s; the ledger row is recorded and the measurement appended to the open
  issue). Both failures are the JS-suite wrappers:
  - the viewer's is the worktree skip;
  - the annotator's refused a projection stamped before this round's commit,
    and was 343/343 after the rebuild.
- `tests/test_model_review.py`: 19 passed.
- `node apps/viewer/run_tests.cjs`: 532/532. One tier skipped: node-fs, in the
  worktree.
- `node apps/annotate/run_tests.cjs`: 343/343.
- Browser `--only "the model's Checklist"`: 15/15.
- Witnesses: the grid guard by the runner, the fast spec by hand (above).
