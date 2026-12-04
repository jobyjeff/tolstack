# LESSONS 2026-12-02 — the_walk_reads_the_composed_study_and_prints_the_scope

Run on 2026-12-04. The page is `REVIEW_20261203_the_composed_study.md`, with
12 shots in `shots/the_walk_reads_the_composed_study_and_prints_the_scope/`
(7 renders `r_*`, 5 page shots `t*`). Every one was read after it was made;
three page shots I took and did not cite were deleted. The page also embeds or
links the seven section shots of the two-support lesson, all read tonight.

## How the tree was served

- **The walked tree:** `integration` `3194db7b`, this branch's base, with all
  eleven night-2 handoffs merged. **None is on trunk**: `git log integration
  ^master` is 167 commits and master's last `tolerance_stack/` change is
  night 1's S7. So 8000 shows night 1, and S8/S14 are `built`, not `on the page`.
- **The scratch root** `C:/workspace/tolstack/data/scratch/walk1203/`: inbox,
  meshes and projections copied fresh from the main checkout (Jeff's log
  through 0200), plus `pristine_fi`. Every builder ran from this worktree with
  `--data-root` (`tools/build.sh`, log `build.log`). The contact suggestions
  step takes ~20 minutes; sensitivities and kinematic were also run by hand
  while it ran (they do not read it), and rerun by the script after.
- **Numbers:** `tools/table.py` (totals, checks), `tools/rows.py` +
  `rows_plain.py` (part 6), `tools/asks.py` (what is left to bind),
  `tools/hand.py` (part 4's two hand cases; numpy only, never imports
  `tolerance_stack`). linkage's venv runs them (tolstack's has no numpy).
- **Renders:** `tools/render.py`, matplotlib over the mesh buffers placed by
  `fits.json`, the frame from `frames.json`, levers and contacts from
  `sensitivities.json`.
- **The page:** `tools/drive.mjs` (the composed lesson's driver retargeted) on
  port 8895 at 3840 × 2160, driven by `tools/c.py`; writes could only land in
  the scratch root. It took and released the browser slot itself.

## The binding log

201 files before and after, digest
`067899fe43feb3c99af6f40559eb32ad0ed75ce02045dcd33c9d43cb0f01da4d` both
times (same recipe as last night's page). Jeff's last events are 0174–0179
(2026-12-03); everything after is an agent's proposal.

## What was hard to show in a picture, and why

- **A stop row.** The feature is a face on one part; the "joint" is a contact
  ring 73 mm away, between two other parts; and the face moves the ring
  bodily along the axis, so the lever arm (the ring's radius) is drawn but does
  nothing. A 3D render of the big gas-spring mount makes the lit face a thin
  band. What carries the row is the arithmetic (0.5 × 1.7279), so it went in
  the collapsed block, and rows 1 and 3 share one picture because they are one
  face.
- **A shift-only bore row.** The lever arm is drawn because the handoff asks
  for it, but tonight every top-five row is all shift: the arm changes nothing.
  The picture's job became showing *why* (the far wall of a double-shear lug),
  which the two-support lesson's axis sections do better than a perspective
  render. I embedded those for part 5 instead of re-rendering.
- **The 3D pane.** On the end-stop model it was still blank 15 s after load
  (the hub assembly mesh is 360k triangles), as the hub lesson found, so the
  tree shots carry no scene.
- **The tree moves under an arriving pointer** (filed 12-04): my first twisty
  press selected the hub instead of opening it. Re-reading after the move and
  pressing the twisty's new place worked.
- **The grid scrolls when a group opens**, so a row's position must be read
  after the open; my first press on the stop row hit another row.

## Decisions taken in the walk

- **Rendered pictures, not page shots, for part 4.** The page's 3D pane shows
  no lever arm; matplotlib over the same mesh buffers does.
- **The asks are counted from `bindings.json`**, not re-listed: 14 surfaces on
  the two existing BIND lists. No new BIND or RULINGS file: the five surfaces
  with no proposal are an agent's to propose (filed / already filed), and no
  new ruling is needed.
- **The scope's Status header now reads 2026-12-04.** Only that header and the
  Status cells changed (S3's text is unchanged).
- **Part 6 prints an internal id only where the plain name repeats** ("shank
  in bore" is six rows).

## Issues

- **New:** `ISSUE_20261204_the_sealed_bushings_bore_has_no_proposal_and_its_faces_are_on_the_mount_bore.md`
  (chore, med); `ISSUE_20261204_the_clocking_bolts_clearance_rows_ask_for_a_pattern_the_holes_are_now_read_as_one_cylinder.md`
  (bug, med).
- **Addendum:** `ISSUE_20261202_zone_rules_reads_a_zero_by_ruling_as_an_edge_with_no_callout.md`:
  9 of the 25 "not derived" rows are these ruled zeros.
- **Cited, not refiled:** the far lug walls, the blade bearings' sheets, the
  214936-002 drawing, the tree moving under the pointer, the ring with
  cut-outs, the five-joint shapes.
- **Noticed, not chased:** the clocking row's drawing crop opens on the sheet's
  border digits (only the crop's top was seen); a deep link naming `topology`
  and `kinematic` together prints the page's "the kinematic study won" note,
  which is the designed behaviour.

## Found on arrival

Nothing. The worktree was clean at `3194db7b`; the main checkout's `git
status` was clean. Every write outside this worktree is under
`data/scratch/walk1203/` (gitignored) and is safe to delete after the review.

## Blocked actions

None.

## Test record

Every run was in this worktree, on `795656fe` plus this lesson (the diff is
`docs/` only). No suite, guard or spec changed, so neither the browser runner
nor the witness runner was run; the whole browser tier and the witness gate
are the review's, and no tier result is cited from elsewhere.

- **`node apps/annotate/run_tests.cjs`:** 333/333.
- **`node apps/viewer/run_tests.cjs`:** 526/526, `[real]` tier skipped (worktree).
  With `--repo C:/workspace/tolstack/data/scratch/walk1203` (projections built
  from this tree, plus a copy of this tree's `docs/` so the worksheet checks
  can read their sheets): **626/628**. The two reds are the fixture-shape
  drifts already open on integration
  (`ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_…` and
  `…_node_size_keys_…`), the same two the composed lesson recorded. Without
  `docs/` in the root, five worksheet checks also fail ("worksheet must be
  readable"): a scratch-root recipe gap, not a defect.
- **Default tier:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`
  gave **2 failed, 3126 passed, 21 skipped, 4 deselected in 658.57 s**,
  single process. On the ledger: OVER BUDGET by 0m59s, appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - The two failures are `test_viewer_js_suite` and `test_annotate_js_suite`,
    the documented worktree reds; both tiers were run armed (above).
  - The skips: 11 `[real]` frames/sensitivities readers and 8 contact-suggestion
    checks (main checkout's projections are master-built), 1 `[real]`
    composition check, 1 mesh not installed.
- **Those `[real]` Python readers, re-pointed at the scratch root** (a
  scratchpad pytest plugin over `tests/test_body_propagation.py` and
  `tests/test_zone_rules.py`): **130 passed, none skipped.**
