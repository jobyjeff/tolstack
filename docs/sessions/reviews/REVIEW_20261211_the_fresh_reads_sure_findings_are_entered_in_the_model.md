---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_the_fresh_reads_sure_findings_are_entered_in_the_model.md
reviewer: agent
date: 2026-12-11
verdict: APPROVE (round 2)
blockers: 0
---

# Review: the_fresh_reads_sure_findings_are_entered_in_the_model

Branch under review: `handoff/the_fresh_reads_sure_findings_are_entered_in_the_model`
(`feb140bc`..`4d61811f`). It is not on `integration`: the containment check said
not merged. I merged it into `review/…` as `92179ae1`. `integration` had moved
past the branch's base, and the merge conflicted in six issue files (see "Merge
conflicts"). **I have not landed it on `integration`.** The verdict is REQUEST
CHANGES.

## The blocker

**B1. A `[real]` body-propagation test is red on the merged tree, and the
tactical run could not see it because the test skipped there.**
`tests/test_body_propagation.py::test_real_each_stop_row_moves_its_stops_contact_by_the_first_cuts_number`
fails with `('piston_head_lower_face_flatness', 'minus7')`: the derived worst
case is 0.0431186 and the first cut is 0.0431973.

- **Cause.** Row 8 of F14 re-cited `piston_head_lower_face_flatness` from `⏥0.05`
  to `∥0.05 A`. That change is correct: I re-read the bbox on `214699-002-A.pdf`,
  and it holds `∥0.05 A`. But `zone_rules` reads the symbol. The edge's rule
  went from `flatness` (a normal shift, or slab) to `face_orientation` (a tilt
  across a round footprint of outer radius 27.442).
  - At −7 the contact ring is at radius 27.392, which is inside that footprint.
    So the tilt reaches 0.025 × 27.392 / 27.442 = 0.024954, and 0.024954 × k
    1.7279 = 0.043119.
  - At +72 the ring is at 27.442, the footprint's own radius, so +72 still
    equals the first cut.
- **What is wrong is the test, not the feature layer.** The geometry is sound, and
  the lesson reports the move (composed −7 term 0.0432 → 0.0431). But the edge is
  still in `STOP_ROWS`, the test's list of edges whose derived value equals the
  first cut exactly. The docstring gives the reason that no longer holds: "every
  face is at least as wide as the ring it meets, so a slab's shift reaches
  further than its tilt". This edge is no longer a slab.
- **Why the tactical run missed it.** The two piston-body rows below in the same
  test show the established shape for a tilt row (`tilt_part`, first cut ×
  radius / reach), but their branch asserts `radius > reach`. This row has
  `radius ≤ reach` at both stops, so it cannot just be moved there. The
  tactical record lists "10 skipped in body_propagation (frames)". Those skips
  are this test and its neighbours. They read the main checkout's frames, which
  were built from another tree.
- **Fix, for the author.** Take `piston_head_lower_face_flatness` out of the slab
  expectation and pin what the tilt rule gives it: `tilt_part`, and worst case =
  first cut × min(radius, footprint half) / footprint half at each stop. Say so
  in the docstring. Then run the file re-pointed at a scratch root built from
  the branch. Recipe: a pytest plugin that sets `DATA`/`FRAMES`/`SWEEP` in
  `test_body_propagation` and `FRAMES` in `test_zone_rules`; mine is described
  in this repo's review overlay. Re-pointed, the rest of the two files is green:
  165 passed, 1 failed.
- **Why I did not fix it inline.** The fix is new test logic: a branch for a
  tilt row whose ring is inside its face. It is not a few lines, and it decides
  what the feature layer is claimed to do. That fails prongs 2 and 3.
- **Not product code.** Once the main checkout's projections are rebuilt,
  trunk's default tier will run this test and be red.

## What I verified

### Provenance (mandatory check 1)

I re-read every callout this diff adds or changes off the PDF's text layer at
its cited bbox, with drawing-checker's PyMuPDF:

| edge / note | cited | text at the bbox |
|---|---|---|
| `gas_spring_mount_bushing_bore_to_boss` (new, traced) | 213668-002 sh 2 [817.6, 174.3, 859.6, 185.5] | `CF 220.37 0.00 -0.08 ⌖ 0.2 A B` |
| `piston_body_id_datum_to_fasteners` (traced) | 214700-002 sh 2, three bboxes | `4.900 +0.100 0.000`, `⌖⌀0.2ⓂA B`, `⌀0.1ⓂA` |
| `piston_body_id_datum_to_head_boss` (traced) | 214700-002 sh 2, two bboxes | `40.000 0.000 -0.016`, `⌖⌀0.025ⓂA B` |
| `piston_head_lower_face_flatness` (inferred) | 214699-002 sh 1 [347.0, 637.6, …] | `∥0.05 A`; the old bbox reads `⏥0.05` |
| inboard ball (note) | 216231 B.1 sh 1 | `WB13/32SN2-1G5 BALL BEARING, GRADE 5, 13/32", SILICON NITRIDE` |
| straight-bushing fits (note) | 214820-002 A.1 sh 1 | `8.506 ±0.016` |

- **Export hashes.** I re-hashed the export files: 213668-002 (`dea285f5…`),
  214700-002 (`795b557e…`), 213861-002 (`9d5c6e7b…`) and 214699-002
  (`3960b56f…`). Each matches its `source_ref`.
- **Runs.** The new edge's `runs` list is copied from `gas_spring_mount_boss_to_seat`
  for the same sha, and its note says so.
- **Position bands.** Reading a Ø zone as ±radius is labelled `traced`, the same
  convention `pitch_link_race_bores` and `tan_link_race_bores` already use.
- **MMC bonus.** The Ⓜ bonus is left out explicitly and points at the open
  `ISSUE_20261123_a_position_band_read_from_a_frame_with_a_material_modifier…`.
- **F5.** `pitch_link_length` is now 213861-002's callout about zero, the same
  callout `pitch_link_race_bores` carries about 106.0. The author explains why a
  `dimension_ref` cannot express this in this tree. That is right: a topology
  `dimension_ref` names a stack element, and a kinematic contributor sits about
  0. The new `test_each_links_length_and_its_race_bores_state_one_callout`
  pairs the two edges for both links.
- **F14.** All twelve rows match the issue's "what the sheet says" column.
- **F6 and F13.** Both match the handoff.
- **Rules held.** Nothing was written into drawing-checker, and `data/inbox/specs/`
  is untouched.

### The other mandatory checks

- **Check 2, signs.** Two edges reversed direction:
  - `tan_link_race_bores` now runs from datum B, the plate bore.
  - `piston_body_id_datum_to_flange` now starts at A.

  Both bands are symmetric, and the subset shows no fold moved from either
  reversal. The only figure change comes from F5's band.
- **Check 3, LMC/MMC.** No `lmc`/`mmc` was added, and `fold()` was not touched.
- **Check 4, RSS.** The study still reports nominal, worst case and RSS.
- **Arithmetic re-derived.** The totals move only by the `pitch_link_length` row:
  - −7: 0.1181 − 0.0472 = 0.0709 ≈ 2.937 − 2.866.
  - +72: 0.1157 − 0.0463 = 0.0694 ≈ 1.242 − 1.173.
  - The term ratio is 2.5 = 0.075 / 0.03.
- **Check 5, nominal inside band.** All new dimensions have nominal 0 inside a
  symmetric band.
- **Check 6, quantised constraints.** No grip verdict is added. The NAS1153's
  cotter hardware is still unauthored, as before.
- **Check 7, ratio.** No stack file changed, so the stack traced ratio is
  unchanged. On v2's topology: one edge went untraced → traced
  (`pitch_link_length`); two open edges and one new edge carry traced bands;
  one inferred edge was re-cited and stays inferred.
- **Lesson.** I re-derived the "264 lines, 93 signed" figure from my own build:
  the builder printed `vpa_end_stop_v2: 264 lines, 93 signed`.

## Tests run

- **Pre-merge risky subset, on the merged tree.** Command: `pytest -q`
  test_tolerance_stack, test_topology, test_topology_projection,
  test_viewer_projection, test_kinematic, test_model_view, test_body_propagation,
  test_zone_rules, test_architecture_inventory, test_provenance,
  test_thermal_exception_list, test_claims_registry, test_topology_map,
  test_feature_identity. Result: **941 passed, 14 skipped**. Every skip is a
  `[real]` frames-staleness skip.
- **Scratch build.** All builders except contact suggestions were rebuilt from
  `92179ae1` into `data/scratch/fresh1211/data`, the tactical root, which I reused.
- **Viewer fast tier** (`--repo` scratch): **643/643**, with every projection
  paired at `92179ae18a07`.
- **Annotate fast tier**, with the scratch `topologies.json` copied in and
  removed afterwards: **345/345**, no SKIP.
- **Re-pointed `[real]` run** of test_body_propagation + test_zone_rules: **1
  failed, 165 passed**. The failure is B1.
- **Feature-layer files**: test_feature_frames, test_feature_dof,
  test_fit_bound_features, test_feature_geometry and test_model_review gave
  132 passed, 1 skipped. The skip is a mesh not installed, unrelated.
- **Not run this round.** I did not run the post-merge default tier, the whole
  browser tier or the witness gate, because the verdict does not land the work.
  They are owed on the rework round. The tactical record is fine on its own
  terms (2 failed, the documented worktree JS reds), but its 24 skips are the
  very tier B1 sits in.

## Merge conflicts (review branch only)

`integration` had set the six issues this handoff closes to `status: triaged`.
The handoff branch set them to `status: resolved` with a `resolution:` line.

- **Five issue files.** I took the handoff's side: the work under review resolves
  them, and the `handoff:` back-link is the same on both sides.
- **`ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.**
  Both sides appended a measurement for 2026-12-11. I kept both, integration's
  first.
- I checked the merge commit for leftover markers; there are none.

The rework branch will meet the same conflicts if it merges `integration`.
Resolve them the same way.

## Nits (no action needed)

- `piston_body_id_datum_to_fasteners` and `_to_head_boss` keep `id_datum` in
  their ids while they now start at datum B. The lesson says why: ids are join
  keys. That is fine.

## For the next reviewer

Re-run the re-pointed `[real]` pair first. Then run the full post-merge chain:
default tier, whole browser tier (unless the ledger already has the tree), and
the witness gate with `--changed-since integration --budget-min 10`. I added a
line to the overlay's topology-data row saying the callout text is a
feature-layer input.

## Re-run 2026-12-11 (round 2)

Round 1 was REQUEST CHANGES, with 1 blocker. It is closed below. Round 2's
verdict is **APPROVE**.

### Round-2 diff and B1's fix

Round 2 brings two commits on the handoff branch, `23557fdb` and `b574a1ee`:
a change to `tests/test_body_propagation.py` and a lesson re-run section.

**B1 is closed.**
- `piston_head_lower_face_flatness` moved out of `STOP_ROWS` into a new
  `STOP_TILT_ROWS`.
- The new list pins:
  - rule `face_orientation`;
  - a round footprint;
  - contact radius ≤ footprint (to within 1e-9);
  - worst case = `tilt_part`;
  - worst case = first cut × min(radius, footprint) / footprint, at both stops.
- The docstring now says why this row is a tilt and not a slab.

This is the geometry I measured in round 1. At −7, 0.025 × 27.392 / 27.442
gives 0.04312. At +72 the ring is at the footprint's own radius, so the row
equals the first cut. The piston-body tilt rows' `radius > reach` branch is
untouched.

### The lesson's re-run section

The new section matches what I measured. It names the cause plainly: a skip is
not a pass. It also reports 166 passed for the re-pointed pair, which matches my
own count.

### Merge

`handoff/…` at `b574a1ee` merged into `review/…` cleanly as `a8744fb2`. Merging
`integration` after it was a no-op.

### Post-merge chain, merged tree `a8744fb2`

The tree hash is `cb30ffe2…`. All runs were sequential, none overlapping.

- **Scratch rebuild.**
  - Nine builders rebuilt into `data/scratch/fresh1211/data`, every one at
    `exit 0`, all at `a8744fb2`.
  - The identity builder ran with `--allow-older-tree`.
  - The Checklist builder printed `vpa_end_stop_v2: 264 lines, 93 signed`.
- **Re-pointed `[real]` pair** (`test_body_propagation.py` + `test_zone_rules.py`,
  plugin re-pointing `DATA`/`FRAMES`/`SWEEP`): **166 passed, 0 skipped**.
- **Viewer fast tier** (`--repo` scratch): **643/643**. Every projection is
  paired at `a8744fb22f3b`.
- **Annotate fast tier** (scratch `topologies.json` copied in, then removed):
  **345/345**, no SKIP.
- **Default tier**, worktree.
  - Command: `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`.
  - Result: **2 failed, 3276 passed, 24 skipped, 4 deselected** in 674 s.
  - The 2 failed are the worktree-only `test_viewer_js_suite_is_green` and
    `test_annotate_js_suite_is_green`. Their tiers are the two green runs above.
  - The 24 skips are stale-projection skips of the worktree:
    - 12 in body_propagation and zone_rules. The re-pointed run above covers
      them.
    - 8 in contact_suggestions. The contacts were not rebuilt; they are display
      only, and this diff does not touch their inputs' meaning.
    - 1 in callout-links: there is no log in the worktree.
    - 1 is a mesh that is not installed.
  - This repo's conftest prints no contention header lines.
  - The run is **over budget by 1m14s**. The ledger row is recorded, and the
    measurement is appended to the open
    `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- **Whole browser tier** (`--repo` scratch): **56/56 suites passed**. The runner
  recorded its own merge row. It names `a8744fb2`, with `moved_to f322e6e1`:
  only the budget-issue commit landed mid-run.
- **Witness gate** (`--changed-since integration --budget-min 10`).
  - It reached 4 of 1158 entries.
  - The fast entry `[real] v2's blade-pitch study is listed under v2, …` was
    WITNESSED in 56 s.
  - The three python entries first came back NOT WITNESSED, because the tier's
    process could not start. My scratch root had no `venv-win` junction. That
    was a defect of the root, not of the guards.
  - With the junction added, all three came back **3/3 WITNESSED** under
    `--only`:
    - `test_a_dimension_from_the_face_its_part_is_held_by_moves_its_other_end`
    - `test_v2_holds_the_piston_body_on_its_flange_its_pilot_and_its_bolt_circle`
    - `test_every_established_export_lists_exactly_the_runs_the_log_records_for_its_sha`
- **Production data.** None of the runs wrote to the main checkout's `data/`.
  Every build went to the scratch root, and the worktree's copied projection was
  removed.

### Verdict

**APPROVE.** Every finding from round 1 is closed. No should-fix is left
unfixed, so there is no issue to file.
