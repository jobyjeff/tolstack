# LESSONS 2026-12-09: the_walk_reads_the_closing_study

Run on 2026-12-10. The page is `REVIEW_20261210_the_closing_study.md`. Its shots are in
`shots/the_walk_reads_the_closing_study/`: 7 renders (`r0*`), 9 page shots (`t*`) and 2
filmstrips. I read every one after it was made. One duplicate page shot was deleted, and one
render was taken again after its first view showed the lit face edge-on.

## What did not close, and the shortest path

Of the 16 rows open on 2026-12-09, **11 closed and 5 did not**. The hub chain added 18 rows,
of which 15 are open. So each stop now has 20 open rows. **None waits on Jeff's tick.**

| open | shortest path | issue |
|---|---|---|
| the slide (`contact_no_closed_form`, since Jeff's 0201) | a stop-contact case for an `axis_two_points` zone; first a strategy call on whether the plate's tilt reaches the stop | `ISSUE_20261210_the_slide_row_has_both_ring_grooves_and_stops_on_a_contact_with_no_closed_form.md` (new) |
| the locating boss (`held_by_the_feature`) | a rule for a feature that is how its own part is held | `ISSUE_20261209_the_locating_boss_framed_on_blade_1_stops_as_held_by_the_feature.md` |
| clocking shanks, root to arm (`no_length`) | pair the shanks across the two pieced places | `ISSUE_20261209_the_clocking_bolts_straightness_row_cannot_pair_two_shanks_in_pieces.md` |
| clocking bolts in the root's holes (`unresolved_loop`) | strategy | `ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md` |
| tangential lug bore to seat (`no_footprint`) | a footprint for a rectangle with rounded corners (it misses by 2.06% against 2%) | `ISSUE_20261209_the_tangential_lug_seat_is_a_rectangle_with_rounded_corners_and_has_no_footprint.md` |
| hub: 8 datum rows (`locates_no_joint`) | carry the blade hinge's base side from its two bearings, not from the boss | strategy, from the hub lesson |
| hub: 3 `no_pin`, 2 `no_rule` (profile), the boss's place (212966-007 or a ruling), the bearing's ruled band | each its own rule; the band needs its kind read and its eccentricity defined (MIL-B-7949, Jeff's leave asked on the page) | hub lesson's issues; `ISSUE_20261210_a_ruled_band_with_no_callout_is_counted_as_waiting_on_a_drawing.md` (new) |

**The verdict moved the wrong way, and that is honest.** −7 went from missing by 0.129 to missing by
0.825, because every closed row adds its figure. The two largest new rows, the piston body's
flange-to-top and shoulder-to-top, read their tilt off a 19 mm top face against a 27.4 mm ring.
They err high while ∥ 0.05 A is carried by no edge (the piston lesson's issue). Carrying that
parallelism is the change most likely to pull −7 back.

## How the tree was served

- **Tree:** `integration` `076158ec`, this branch's base, with all eight handoffs merged. None is
  on trunk: `git log integration ^master` is 102 commits. So 8000 shows night 2.
- **Baseline:** the main checkout's projections were trunk's 2026-12-09T03:54Z build, exactly the
  one the strategy session measured. I copied them to `data/scratch/walk1210/base1209/` before
  anything else, and the 16 rows are listed off that copy (`tools/sixteen.py base1209 data`).
- **Scratch root** `C:/workspace/tolstack/data/scratch/walk1210/`. Inbox, meshes and projections
  were copied fresh from the main checkout, which holds Jeff's log through 0210. Every builder ran
  from this worktree with `--data-root` (`tools/build.sh`). The contact-suggestions step runs about
  20 minutes. I ran the sensitivities and kinematic steps by hand while it ran, because they do
  not read it, and the script reran them after. The pane I walked therefore read the main
  checkout's copy of the contact suggestions (display only, no number on the page).
- **Numbers:** `tools/table.py` (totals), `tools/sixteen.py` (the 16, the new rows, every gap),
  `tools/hand2.py` (part 3's hand case, never imports `tolerance_stack`), `tools/asks.py`.
- **Renders:** `tools/render.py` from the 12-04 walk under linkage's venv, with two changes. A
  feature framed from its mate (a shank with no mesh) draws the mate's bore. An optional
  `elev,azim` offset handles a face the default view shows edge-on.
- **Page:** the 12-04 driver retargeted (`tools/drive.mjs`, port 8897, 3840 × 2160), driven by
  small Python scripts (`w1.py` to `w8.py`). Typing JSON with JS inside into Bash quotes failed
  with a 500. I patched `c.py` to return the driver's error body, and after that a script file
  was the way to drive it.
- **Filmstrips:** `scripts/filmstrip.mjs` with the view handoff's `film_next.mjs` turned to the
  Unchecked filter. The start is set by editing the scenario file, since an env-prefixed command
  is not granted. **The driver holds the one browser slot until `quit`, so the filmstrip runner
  waits forever behind it.** Quit the driver first.

## Gotchas worth the next walk's time

- **The study's header is not at the top of the page.** `?kinematic=` opens the map and the grid.
  The header (`.kmhead__row`, `.kmreadouts`) sits under the grid in the right column, at y ≈ 1300 at
  3840 × 2160.
- **The pane takes about 20 s on the end-stop model.** A form opened before that shows an empty
  Faces box, even on a bound feature. Wait for `listOpenParts().length > 3` and then some more, or
  you will photograph a bug that is not there. I nearly filed the boss as "opens empty".
- **Next's run is not the tree's order.** The first Unchecked row in the tree opened as "5 of 21".
- **The grid shows 5 open rows; the header says 20.** The hub chain's rows are not in the grid
  (filed 12-09), so "one open row of each group" can only show "being built" in the grid. The
  "a drawing" group exists only on the header and the sheet.

## Decisions taken in the walk

- **No BIND file.** Nothing new needs Jeff's click: no study row waits on his tick, and the two
  answers left (0180, 0193) move no row.
- **Rows 1 and 3 of the 16 share one picture.** They are one face.
- **The straightness rows' pictures light the race bore,** because the shank has no mesh and
  takes its axis from the bore.
- **The scope ledger:** Status cells and the header date only. S12 moves from "built, in part"
  to "built": no end is left without a surface. Nothing is "on the page", because 8000 is trunk.
- **The questions are three.** Worst case or RSS for −7, leave to fetch MIL-B-7949, and whether
  the plate's tilt in its rings reaches the stop. Each one decides a next step.

## Issues

- **New:** `ISSUE_20261210_a_ruled_band_with_no_callout_is_counted_as_waiting_on_a_drawing.md`
  (bug, med: the sheet tells its reader a document is missing when it is in hand);
  `ISSUE_20261210_the_slide_row_has_both_ring_grooves_and_stops_on_a_contact_with_no_closed_form.md`
  (feature, med, strategy); `ISSUE_20261210_small_findings_of_the_closing_study_walk.md` (bug, low:
  Next's order, the empty Faces box while loading, a Next move that reads as a cut).
- **Cited, not refiled:** the blade-1-mesh features opening empty, the grid missing the hub rows,
  the piston rows' parallelism, the boss held by itself, the clocking pair and loop, the rounded
  seat, the bearing band's eccentricity, what of the view design is not built.

## Found on arrival

Nothing. The worktree was clean at `076158ec`. Every write outside this worktree is under
`data/scratch/walk1210/` (gitignored) and is safe to delete after the review.

## Blocked actions

None.

## Test record

Every run was in this worktree, on `d4cba3a8` plus this lesson. The diff touches only `docs/`.
No suite, guard or spec changed, so neither the browser runner nor the witness runner was run. The
whole browser tier and the witness gate are the review's, and no tier result is cited from
elsewhere.

- **`node apps/annotate/run_tests.cjs`:** 339/339.
- **`node apps/viewer/run_tests.cjs`:** 531/531, `[real]` tier skipped (worktree). With
  `--repo C:/workspace/tolstack/data/scratch/walk1210` (projections built from this tree, plus a
  copy of this tree's `docs/`): **634/634**.
- **Default tier:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`
  gave **2 failed, 3202 passed, 23 skipped, 4 deselected in 616.21 s**, single process. On the
  ledger: OVER BUDGET by 0m16s, appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - The two failures are `test_viewer_js_suite` and `test_annotate_js_suite`, the documented
    worktree reds. Both tiers were run armed (above).
  - The skips: 12 `[real]` frames readers (`test_body_propagation`, `test_zone_rules`) and 8
    contact-suggestion checks, all because the main checkout's projections are trunk's 12-09
    build. Also 1 mesh not installed, and 2 others.
- **Those `[real]` readers, re-pointed at the scratch root** (`tools/run_real.py`, a pytest plugin
  over the three modules, with the staleness check left on): **182 passed, 8 skipped.** The 8 are
  the contact-suggestion checks. Their skip is decided when the module is imported, before any
  collection hook can re-point them, so they were **not armed** tonight.
