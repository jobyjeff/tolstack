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
