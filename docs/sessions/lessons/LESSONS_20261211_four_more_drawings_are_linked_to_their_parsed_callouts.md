# LESSONS 2026-12-11 — four more drawings are linked to their parsed callouts

Run on 2026-12-12. v2 (`vpa_end_stop_v2`) only, as the handoff scoped it.

## Per drawing

| drawing | sure (stood on the evidence) | linked after a look | left waiting | no candidate |
|---|---:|---:|---:|---:|
| 215735-A | 10 | 4 | 0 | 0 |
| 215198-A | 4 | 4 | 1 | 0 |
| 214700-002 | 6 | 2 | 1 | 1 |
| 214699-002 | 1 | 2 | 0 | 0 |
| **total** | **21** | **12** | **2** | **1** |

The handoff's counts (215735 9 / 7, 214700-002 4 / 4 / 3, 214699-002 4 sure)
were the dry run over **both** models; v2 alone gives the table above. The 21
sure links match the handoff's total.

The log gained 47 events, all `recorded_by` this slug: 35 proposals (21 high,
14 low) and 12 looks. `propose --dry-run` on the four drawings now writes
nothing (after the fix below).

### What each look saw (12)

| reason graded low | values | what the render showed |
|---|---:|---|
| the parser names another view (`VIEW-1`/`VIEW-2`/`VIEW-3`) | 6 | the callout box is the citation's own box, in the view the citation names |
| the form differs | 4 | 215198's ⌀ sits just left of the parsed box, so the parse has `diameter: false` (215.95, 12.29, 9.000, 2X 220.42) |
| its box is not where the citation read | 1 | 214700-002's 5.00 ±0.05: the citation records no box; the only 5.00 on the sheet, at the step in SECTION A-A |
| a rival | 1 | 214699-002: ∥ 0.05 A (the citation's box) against datum A's own ⏥ 0.05, which the citation names and sets aside |

**Minutes per look: about a quarter of a minute** by the event timestamps.
The looks ran from 11:23:23 to 11:25:10 UTC, after the proposals at 11:22:26.
That was 12 looks in under 3 minutes of wall clock, against the slice's 2
minutes for its one look. The difference is batching. A scratch helper printed
each waiting value's citation and its top four candidates, and rendered the
sheet around both boxes (cited boxes blue, callout red) with drawing-checker's
venv under `-I`. One batch covered each drawing, and the renders were read
together.

## The two left waiting — and why neither is a disagreement

The handoff expected four parse-against-hand disagreements. On v2's four
drawings there were two "value differs" rows, and on a look **neither is a
disagreement between two readings of the same number**:

| value | the drawing (parsed) | the model (hand) | why it cannot link |
|---|---|---|---|
| 215198 `tan_link_mount_overall_height` | 79.00 ±0.10, parsed exactly (`co_7939895b2702`), its box the citation's | 0 [-0.1 … 0.1] | the model holds the band about zero (the edge is a deviation); `size` reads 79 [78.9 … 79.1], and no reading takes a size's band about zero. Filed: `ISSUE_20261212_a_size_read_as_a_deviation_about_zero_has_no_link_reading.md` (v1's `gas_spring_body_height`, 76.86 ±0.10, is the same shape) |
| 214700-002 `piston_body_id_datum_to_fasteners` | best candidate is the 5X ⌀4.900 +0.100/0 size (`co_459c6e487488`), not the value; the frame itself is `co_03deeba10664`, text `⌖`, no zone | 0 [-0.1 … 0.1], the ⌖ Ø0.2Ⓜ A B segment | the composite frame is parsed as a bare ⌖. Appended to the drawing-checker issue |

`look` refuses both, as it should. They stay `link waits on Jeff` (a low
proposal in the log). Jeff has not ruled on either.

## No candidate

v2: one, 214700-002's `piston_body_flange_seat_to_top`. Its 113.67 is printed
untoleranced, and the band comes from the sheet 1 general-tolerance block.
Across both models, 9 remain, not the 10 that were filed. Each is listed with
what the parser would need in the dated addendum to
`ISSUE_20261210_what_drawing_checkers_callout_index_lacks_for_linking.md`:

- five wait on the general ⌓ UOS notes being read as callouts;
- three wait on the general-tolerance block;
- one is tolstack's reading gap above.

"Frames not read" was the wrong diagnosis for most of them.

## The model's share on a direct link

**46 of 120** drawing-cited values. v2 has 46 linked, 52 hand readings and 2
waiting on Jeff. v1 has 0 of 20. This session started at 13 of 120. The model
holds 120 drawing-cited values now, not the plan's 107, because the hit-list
sessions added citations. `docs/PLAN_many_streams.md` (link 4, A4) and the
ninety-values issue now say 46 of 120.

## A defect fixed on the way: `propose` undid a look

`same_proposal` compared the newest event's confidence with the new grade. A
look is recorded at `high`, and the evidence still grades the same callout
`low`. So any later `propose` wrote a fresh low proposal that, as the newest
event, put the looked value back to "link waits on Jeff". That would have
undone all 12 links, and it failed the DoD's "proposes nothing new". The fix is
one condition in `scripts/propose_callout_links.py`: a look on the same callout,
reading and segment counts as settled. The test extends
`test_an_agent_that_looked_links_at_high_but_never_a_disagreeing_value`. It is
the one code change in this branch. The handoff fenced `tolerance_stack/` and
`apps/`, not the script, and the DoD could not be met without the change.

The slice's hub look escaped this only because the hub's view evidence now
agrees. Its dry run proposes nothing either way.

## Deliverable 4 — the page, from a scratch root built from this branch

Root: `C:\workspace\tolstack\data\scratch\fm1212` (inbox, meshes and
projections copied from the main checkout). I rebuilt the four projections a
link reaches: topology, crops, kinematic and model review. The other
projections are main's, so the page shows "data is older than the code". That
banner belongs to the scratch root, not to this change.

- **Checklist fingerprints do not move:** 261 of 261 v2 lines signed, built
  once from integration's topology files and once from this branch's. All
  fingerprints are equal.
- **No value moved:** every study's result is equal before and after, and so
  is the kinematic projection (ignoring paths and timestamps). Only link
  fields changed. That is expected: a linked value equal to its hand reading
  is not rewritten.
- **Headers:** the feather-stop study's "from drawings" reads 2 linked · 2 hand
  reading · 1 link waits on Jeff (before: 0 linked). The end-stop kinematic
  header reads "From drawings: 11 linked · 10 hand reading · 1 link waits on
  Jeff" (before: 4 linked). The travel study has 1 linked of 4.
- **A 215735 row:** `pitch_plate_link_flanged_bushing_bore_to_seat` reads
  "linked" in the sourcing cell, and the Preview says "read from the parsed
  callout ⊥ 0.05 G on sheet 2 — linked by an agent, not yet ticked". Its crop
  is the callout's own box. The flanged-bushing radius (linked on the
  evidence) reads the same way with ⌖ ⌀0.2 A B. The link panel lists the two
  waiting values. No page errors.
- The feather-stop study has no 215735 row (its chain is 215175, 213668,
  214700-002 and 214699-002), so the 215735 rows were shot from the whole
  model's grid.

Shots: `shots/four_more_drawings_are_linked_to_their_parsed_callouts/fm_*.png`.
They were taken by a scratch copy of `tests/debug_callout_links_20261210.mjs`
with the new query strings. The script was not committed, because the slice's
script already has that shape.

## Gotchas

- `| tail -0` after a PyMuPDF render kills the render (SIGPIPE) with no
  error, so redirect to `/dev/null` instead.
- The `[real]` "topology is the fold of the log" check reads the worktree's
  `data/` and skips there. Run it against the main checkout's log with a
  pytest plugin that re-points `test_callout_links.REAL_LOG`. It passed: the
  topology file equals the fold of the log.
- A "before" build that points `--topologies-dir` at an export loses
  repo-relative inputs (v1's hardware gaps vanish). Compare results, not whole
  files.
- The model-review builder warns that integration is 20 commits behind
  master. That is for the batch merge to settle, not this branch.

## Found on arrival

Nothing: the worktree was clean.

## Also in this branch

- **SOP trap 4** said `element_id` / `run_id` "stay null". That contradicted
  the SOP's own `element_id` bullet, and an agent following it would have
  cleared these links. It now says never type them and never clear them, and
  names the one writer. That passage only.
- **A `[real]` check the links reddened:**
  `test_kinematic.py::test_real_the_ten_copied_edges_carry_v1s_dimension_exactly`
  compared v2's copied edges with v1's, `source_ref` included. v2's
  `piston_head_lower_thickness` is now linked and v1's is not. A link is each
  model's own judgement (the log keys it by topology), so the check now
  compares the dimension without the two link fields. **Any later handoff that
  links a copied edge in one model only would have hit this.** Linking v1's
  values is unscoped work; the ninety-values issue's addendum lists v1's
  candidates on these drawings.

## Suite record

- **Default tier**, worktree, single process (`pytest -n` is refused here),
  with a plugin that re-points `test_callout_links.REAL_LOG` at the main
  checkout's log, so the `[real]` log check ran instead of skipping:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -p repoint_log -rfs`
  (`PYTHONPATH=<scratchpad>/plug`). It ran at `9a418774`: **3 failed, 3295
  passed, 25 skipped, 5 deselected in 704.67 s**, 706 s wall time. That is
  over budget by 1m46s: recorded on the ledger and appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - The two worktree-only JS-suite wrappers (`test_viewer_js_suite`,
    `test_annotate_js_suite`) fail as expected.
  - `test_real_the_ten_copied_edges_carry_v1s_dimension_exactly` was this
    branch's failure. Fixed above, then that file, `test_callout_links.py`,
    `test_mutation_witnesses.py`, the claims, SOP and doc-fact files: 246
    passed.
  - Skips: 9+2 `[real]` frames checks and 8 contact-suggestion checks, all
    against projections built from another tree (`64acd2a37048`); one
    re-extraction mesh not installed. All are the usual worktree skips; none
    is this branch's.
- **Fast tiers:** `node apps/viewer/run_tests.cjs` passed 542/542, with its
  node-fs `[real]` tier skipped because the worktree has no projection. I did
  not run it with `--repo` against the scratch root, which is only partly
  rebuilt; this branch changes no projection shape. `node
  apps/annotate/run_tests.cjs` passed 344/344.
- **Browser tier / witness runner:** I added or changed no browser suite and
  no guard with a witness spec, so neither was run. The page was checked by
  the scratch shot script above (one browser-slot run, no page errors).
- The `[real]` callout-links check against the main checkout's log passed
  (topology file = fold of the log).
