---
type: review
handoff: docs/sessions/active/HANDOFF_20261212_v1_is_worked_down_the_hit_list.md
reviewer: agent
date: 2026-12-13
verdict: APPROVE
blockers: 0
---

# Review — v1_is_worked_down_the_hit_list

The branch `handoff/v1_is_worked_down_the_hit_list` (7 commits, `351ed61d`..`35cb9569`)
was cut from `integration` at `655fde18`, which had not moved. The merge into
`review/v1_is_worked_down_the_hit_list` was a fast-forward. Nothing was merged
before this review: containment was false at the start.

**Verdict: APPROVE, 0 blockers.** Every count the deliverable rests on
reproduces: the 178 sign-offs, the 11 sizes, the 4 zones, the one re-cited
callout, and "no figure moved". The findings are two miscounts in the lesson,
fixed inline with a correction blockquote, and one borderline zone in an
immutable event.

## What was verified

**The sign-offs (DoD 1, 3).** The main checkout's `data/inbox/model-review/`
events 0283–0460 are 178 events. Each has `topology_id: vpa_pitch_linkage`,
`recorded_by: agent:v1_is_worked_down_the_hit_list`, and one distinct line, with
no line signed twice. The verdicts are 153 `checked`, 23 `corrected`, 1 `wrong`
and 1 `needs_jeff`, which matches the lesson. After the merge,
`review_model.py list --topology vpa_pitch_linkage --state not_checked` prints
only `178 lines, 178 signed, 1 wrong, 1 need Jeff`, and v2 prints
`271 lines, 271 signed, 0 wrong, 4 need Jeff`.

I ran the fingerprint check from the overlay: `list` against an export of
`integration`'s topologies and against the merged ones. v2's rows are
identical (0 diff lines), so no correction un-signed a v2 line. On v1, 17 rows
differ: they read `not_checked` against the base tree, because the correction
is not there yet, and signed against the merged tree.

**The topology diff, field by field** (`docs/topologies/topology_vpa_pitch_linkage.json`;
v2's file is untouched).

- Node and edge sets are unchanged: 79 nodes and 99 edges.
- **No edge value changed.** On every changed edge, the only differences are
  `note`s, four `zone`s, and `piston_head_lower_face_flatness`'s `callout` and
  `name`.
- **11 node sizes.** Each one is equal to v2's node of the same id (or the
  same MS14101/MS14103 library row) once `id`, `source_ref.note`,
  `element_id` and `run_id` are stripped: 11 of 11 exact. v2's readings were
  reviewed on 12-10, 12-11 and 12-12. `gas_spring_mount_bushing_bore` stays
  `inferred`, a groove less two walls, as on v2.
- `min <= nominal <= max` holds on all 11 (check 5). The bushing bore's
  nominal equals its min, as v2's does.
- Every established export's sha256 re-hashes to the recorded value. That is
  seven drawing PDFs and the RBC spec.
- The notes' "now in the inbox" claims check out. 212966-006-A, 213862-002-A,
  214700-002-A, 215071-C and 215198-A are all in drawing-checker's inbox.
- **Every zone the diff writes** was recomputed with
  `build_viewer_crops.page_native_grid` at the cited bbox. All of these match:
  B11, C4, B9 (the 5X Ø 7.950), B6 (∥ 0.05 A), C11/B11 (215198), C5/D8
  (214700), H9, D8 (215735) and E10.
  - G6 on `gas_spring_mount_position` is the ⌖ Ø0.2 A B frame's zone.
  - The 220.37 digits alone centre in G7. Finding 3 covers this.
- `tests/test_kinematic.py`: `piston_head_lower_face_flatness` is back in
  `TEN_COPIED`, and `TEN_COPIED_THEN_RECITED` is now `()`.
  - The emptied tuple's loop is now vacuous, which is correct while nothing
    is re-cited.
  - `test_real_the_ten_copied_edges_carry_v1s_dimension_exactly` is green, so
    v1's dimension now equals v2's apart from the link fields.

**Figures (DoD 5).** I built my own scratch root from the merged tree
(`data/scratch/rv_v1hl`, `-Skip contacts`, every stamp `f0fb38f2`
`dirty=False`). I compared it number by number with the tactical session's
`before/` root using its own `cmpnum.py`. The results:

| projection | numbers moved |
|---|---|
| `kinematic_studies.json`, `results.json`, `sensitivities.json`, `frames.json`, `fits.json` | 0 |
| `topologies.json` | 1: v1's hand-reading count, 20 → 27 |

`topologies.json` also has 109 new numbers, the sizes. This matches the lesson
exactly. `sensitivities.json` is v2's study only
(`vpa_end_stop_v2_blade_pitch_at_the_stops`), so v1's ⏥ → ∥ cannot reach
`zone_rules`. To confirm, `tests/test_body_propagation.py` and
`tests/test_zone_rules.py` were re-pointed at the scratch root with a pytest
plugin: **195 passed, 0 skipped**.

**Mandatory checks.**

1. **Trace.** Covered above: every new value cites a document that exists,
   has the recorded hash, and sits at the stated zone.
2. **Signs.** No path term changed.
3. **LMC/MMC.** No `lmc`/`mmc` was touched.
4. **RSS.** No folded number moved.
5. **Nominal inside its band.** Holds for all 11 new sizes.
6. **Cotter hardware.** Not in scope; the diff adds no joint.
7. **Ratio.** No stack element changed, so the stack ratio is unchanged.
   v1's drawing-cited hand readings went from 20 to 27. The plan's link-4
   row still says 20. It is dated prose, so it was correctly left alone.

**Issues the session filed.** Both new issues carry valid frontmatter, and
neither has a twin on HEAD or `integration`:
`ISSUE_20261213_v1_keeps_values_…` (`audience: strategy`) and
`ISSUE_20261213_a_hit_list_line_on_a_dimension_ref_edge_shows_no_crop.md`. The
second one's claim reads true against `model_review._crop`, which reads only
`by_topology`/`by_topology_node`. The four addenda went to the right files.
The `needs_jeff` line was appended to the open `needs: jeff` issue as a
one-click Accept/Reject, which is a real ask.

**Shots.** None of the 26 is byte-identical to another, and none is under
8 KB. I opened `checklist_head.png` and `after_zones_and_parallelism.png`.
The counts strip reads 178 · 178 signed · 1 wrong · 1 need Jeff, and the four
corrected crops show their callouts. One of them is the ⏥ 0.05 over datum A
with the ∥ 0.05 A on the lower face.

## Tests

- **The tactical record** is complete. It names the command, the worktree and
  the counts (2 failed, the documented worktree JS reds, 3352 passed, 28
  skipped, 681 s), the two fast tiers, and the Checklist suite
  (`--only "the grid is the checklist"`, 20/20). The handoff's name for that
  suite, "the model's Checklist", matches no suite. The tactical session said
  so and ran the right one. The benefit of the doubt stands.
- **Pre-merge risky subset** (on the fast-forwarded tree):
  `pytest tests/test_tolerance_stack.py tests/test_topology.py
  tests/test_topology_projection.py tests/test_viewer_projection.py
  tests/test_kinematic.py tests/test_model_review.py
  tests/test_topology_prose_for_a_reader.py tests/test_claims_registry.py`.
  Result: **1959 passed** in 112 s.
- **Post-merge default tier** in the review worktree:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -rfs -p no:cacheprovider`.
  - Result: **2 failed, 3352 passed, 28 skipped, 5 deselected in 697 s**, run
    alone.
  - The two failures are `test_viewer_js_suite_is_green` and
    `test_annotate_js_suite_is_green`, the documented worktree reds. Both
    tiers are green below.
  - The 28 skips are `[real]` checks that refuse the main checkout's stale
    projections: body_propagation and zone_rules (both re-run green, above),
    contact suggestions, and the callout-link log. One more is a fixture that
    is not installed.
  - This repo's conftest prints no contention header lines.
  - Over budget by 1m37s. The ledger row is recorded, and the measurement is
    appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- **Fast tiers.**
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/rv_v1hl`:
    **655/655**, with the projection paired at `f0fb38f2`.
  - `node apps/annotate/run_tests.cjs`: 344/344 with 2 SKIP lines. Armed with
    the scratch `topologies.json` copied in, it is **346/346**. The copy was
    removed afterwards.
- **Whole browser tier and witness gate:** see "Post-merge tiers" below.

## Findings

**Should-fix (fixed inline, a correction blockquote in the lesson).**

1. `LESSONS_20261212_v1_is_worked_down_the_hit_list.md`, "v1 read fastest…".
   It says 100 lines answer all three value questions `does_not_apply`, and
   counts placeholders among them. The true figure is 111. The 100 carry no
   value; the 11 others are `assumed`/`untraced` placeholder bands.
2. The same lesson says "one script for 24 objects". It changed 25 (12 nodes
   and 13 edges). The 25th is the note on the `wrong` line.

Neither count changes a verdict, and the blockquote is the established fix.

**Nit (no action).**

3. The evidence on event `0415` (`edge:gas_spring_mount_position`) says "both G6" for the
   size and the frame. On the grid, the 220.37 digits centre in G7 and the
   frame in G6. The zone cites the frame, which is where the band comes from,
   and the crop shows both. Events are immutable, so this does not justify a
   re-sign.
4. `checklist_head.png` shows the "Data is older than the latest code" banner.
   The shot was taken against a root built before the branch's last
   (prose-only) commit. The counts strip is what the DoD asked for, and it is
   right.

**Done by this review.**

- `ISSUE_20261201_the_lower_heads_flatness_edge_cites_datum_a_which_is_its_upper_face.md`
  was `deferred`, with "v1's half is what remains". That half is now entered,
  so the issue gets an addendum and `status: resolved`.
- An overlay entry, "A v1 hit-list correction 'copied from v2'…", in
  `docs/prompts/REVIEW_AGENT.md`.

## Note for the next reviewer

A "before" root built from a `git archive` export stamps the **main
checkout's** branch and sha (`v1hl/before.build.log` says `master @ d79c9cb5`
for a `655fde18` export). Read the export path in the build script, not the
stamp.

## Post-merge tiers

- **Whole browser tier**, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_v1hl`
  at `f0fb38f2` (tree `c705d654`). Result: **54/56** in 3944 s. The runner
  wrote its own ledger row, and the run was over budget. The measurement is
  appended to
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.
  The two reds are not this branch's:
  - "the study's one sheet" (`[real] the sheet prints on one landscape letter
    page`) and "the map" (`interfaces pitch_link_bolt_in_straight_bushing and
    pitch_link_straight_bushing_transition_fit cross`).
  - Both are v2 surfaces, and this diff does not touch v2's topology.
  - They are integration's, already filed as
    `ISSUE_20261213_two_real_browser_checks_red_on_integration_since_the_blades_axial_chain_landed.md`.
  - "the grid is the checklist" passed 20/20.
- **Witness gate**, `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_v1hl --changed-since 655fde18 --budget-min 10`.
  Result: `0 of 1216 entries can be reached by this diff`, exit 0. Two entries
  in the v1 topology anchor more than 30 lines from every hunk, so they are
  left to the sweep.

## Landing

`integration` moved while the review ran, from `655fde18` to `330e2752`. That
is the review of `the_pane_answers_a_hover_while_it_opens`: `apps/annotate/`,
`apps/viewer/` and issues. Merging it into this branch was clean, with no
conflict markers. Re-checked on the merged tree:

- the risky subset plus `tests/test_mutation_witnesses.py`: **2008 passed**;
- the annotate fast tier: **346/346**;
- the viewer fast tier through `--repo`: 552/553 fixture checks, with the
  `[real]` node-fs tier refused. This was expected: integration changed viewer
  projection inputs, so the scratch root no longer pairs.

The two sides touch disjoint files, and the other side's own review ran its
viewer tiers.

Landed as a fast-forward, `git fetch . review/v1_is_worked_down_the_hit_list:integration`.
`git push origin integration` was refused by the session's permission
classifier and is left to the operator.
