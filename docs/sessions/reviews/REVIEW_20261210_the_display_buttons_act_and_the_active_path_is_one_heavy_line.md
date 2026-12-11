---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_the_display_buttons_act_and_the_active_path_is_one_heavy_line.md
reviewer: agent
date: 2026-12-11
verdict: APPROVE
blockers: 0
---

# Review: the_display_buttons_act_and_the_active_path_is_one_heavy_line

The handoff branch (`6596cd96..4b73b470`, four commits) was not already in
`integration` (containment checked). It fast-forwarded onto the review branch,
so the merged tree, `1e34e349`, is the handoff's own tree, and the tactical
scratch root `data/scratch/db1210` is paired with it (the viewer fast tier
printed "projection paired with this tree" for all four projections).
Pre-merge and post-merge are the same tree, so the post-merge runs below are
also the risky subset.

This is not a tolerance stack. Mandatory checks 1 to 7 do not apply: no
element, value, band or `source_ref` changed, and no Python changed.

## What I verified

- **Deliverable 2, the cause (continuity).** `VA.mapRouteKeys` now closes the
  route over every interface whose ends are all lit features. This is the
  map's twin of `VA.closeLitSet`. A shared topology node is one node in the
  walk, but the map draws it as a feature on each part plus an interface
  between them, so the route came out in islands. One pass is enough: a
  closed interface's `own` set is itself plus its ends, and the ends are
  already lit. The whole-tier run printed, for v2's four studies, **73 / 4 /
  8 / 8 lit edges, each in 1 piece**. 73 + 103 = 176 edges, as the lesson
  says.
- **Deliverable 3, two levels.** Measured in the browser: lit strength 1,
  unlit strength 0.22 on edges, pins, boxes and names, lit width 9 against an
  unlit maximum of 4. The numbers live in `style.css`'s `:root`
  (`--map-route-width`, `--map-unlit`). `map__quiet` is gone, and a chain
  study now dims too (before, it passed `null`).
- **Deliverable 1, the toolbar.** Under Unused: hidden the unlit part gets
  `visibility: hidden` and no pointer, so nothing moves; the suite compares
  the lit edges' rects. Collapse and Expand all are drawn only where
  `VA.gridAssemblyFolds` says they act: on the whole model the rows go
  151 → 119 → 151, and on v2's four studies neither button is drawn. Fit is
  hidden in place while the map sits at its fit, and it is now last on the
  bar.
- **The DoD's "Collapse changes the rows on each of v2's four studies".** No
  study can satisfy this. The three chains run through no assembly row, and a
  kinematic stack folds no assembly by design. The agent applied deliverable
  1's rule and does not draw the button there. I accept that. The lesson says
  so, and `ISSUE_20261114_assembly_folding_left_out_of_three_surfaces.md`
  carries a dated addendum.
- **Every other `#dag-fit` click, now that Fit can be hidden.** The
  served-mode suite and three map-suite clicks were changed to DOM clicks.
  Both remaining `locator("#dag-fit").click()` calls in the runner come after
  a zoom, so Fit is visible at that point (see nit 2 for the debug scripts).
- **Lesson audit.** Commit attributions checked: `49a01088` (2026-10-26, the
  Unused toggle born on the rails), `68050619` (2026-11-17, rails retired),
  `f75fb5e3` (2026-11-23, `map__quiet`, confirmed by `git log -S`) and
  `54b4cb1a` (2026-11-14, `gridPlan`). "All 28 studies" re-derived from the
  projection: v2 has 3 chains + 1 kinematic, v1 has 23 + 1. Rows 151 → 119
  match my run.
- **Guards.** One fast and eight browser checks were added, the pins were
  raised (+1 fast, +9 browser with the one `(skipped …)` push unenrollable),
  and every check has a spec. The tactical witnessed all 9 with `--only`. My
  capped gate witnessed the fast spec and the Fit browser spec; the cap left
  the other seven to the sweep.
- **Design.** I read the after stills at full window and at half. The route
  reads at a glance in both kinds. One design finding is filed (below).
- **Data.** Nothing under the main checkout's `data/` was written by these
  runs. New `data/inbox/model-review/` events from the same window are
  `recorded_by: agent:the_first_body_is_worked_down_the_hit_list`, another
  session. The main checkout's `git status` is clean.

## Tests

Run in the review worktree, `node_modules` junctioned, `[real]` against
`data/scratch/db1210`, paired with this tree:

- `node apps/viewer/run_tests.cjs --repo <db1210>`: **637/637**.
  `node apps/annotate/run_tests.cjs`: **341/341**, with 2 `SKIP` lines
  (annotate is untouched by the diff).
- Default tier, post-merge:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`
  gave **2 failed, 3202 passed, 23 skipped in 616 s**. The two failures are
  the worktree's deliberate red: `test_viewer_js_suite_is_green` and
  `test_annotate_js_suite_is_green` refuse the main checkout's projections,
  and both tiers are green through the paired root above. This conftest
  prints no contention header lines. The whole browser tier held the box for
  the entire window. The run is 16 s over budget; a dated measurement is
  appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`
  (deferred).
- Whole browser tier, `node scripts/run_viewer_browser_tests.mjs --repo <db1210>`:
  **54/55 suites, 3449 s**. The runner wrote its own ledger row. The one red
  was "the right-click menus", which aborted mid-run on a null
  `getBoundingClientRect`. Re-run alone on the same tree it passed **13/13**
  (272 s, `partial` row). It is an annotate suite this diff does not touch,
  so it is a mid-run flake, not a regression. The new suite passed **8/8**.
  The tier was over its 30-min budget; a measurement with the top 15 is
  appended to `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`
  (deferred).
- Witness gate, `node scripts/run_mutation_witness_tests.mjs --repo <db1210> --changed-since integration --budget-min 10`:
  **16/17 witnessed**, 17 of 45 reached in 9m36s, 28 left to the sweep. The
  one not witnessed is `fast__the-mount-without-a-launcher…__df8f9095`. It
  was selected because a toolbar hunk landed within 30 lines of its anchor,
  but its mutation sits inside the `studyHasMesh` block, which the diff did
  not touch. It is already filed as
  `ISSUE_20261105_the_mount_without_a_launcher_witness_stays_green.md`
  (deferred), and I appended a dated sighting there.
- Prose subset for my overlay edit (`test_tolerance_stack`, `test_provenance`,
  `test_thermal_exception_list`, `test_claims_registry`): **222 passed**.

## Findings

No blockers, no should-fix.

**Nits** (not filed):

1. `VA.gridAssemblyFolds` decides `collapse` by comparing row **counts**. A
   fold that turns one visible part row into one rollup row changes the grid
   without changing the count, so Collapse would be hidden although it would
   act. No v1 or v2 model has that shape today.
2. Three hand-run debug scripts still click Fit through a Playwright locator:
   `tests/debug_dag_colour_shots.mjs:183`,
   `tests/debug_map_shots_20261116.mjs:195` and
   `tests/debug_classic_retired_20261117.mjs:226`. With the map at its fit,
   Fit is now hidden, so those clicks wait out their timeout. These are
   inspection tools, never run by pytest.

**Design** (filed, non-blocking):
`ISSUE_20261211_design_a_selected_edge_on_a_kinematic_route_is_the_route_s_own_ink.md`.
On a kinematic page the route and the selection are both `--accent`, and they
differ by 2 world units of width.

**Already filed** (by the tactical): the 120 px map strip at half of Jeff's
window, `ISSUE_20261210_at_half_of_jeffs_window_the_map_region_is_a_strip_120px_wide.md`.

## Why the tests did not notice (the DoD's question)

The lesson answers this, and I agree. The "kinematic study page" suite
asserted the Unused **label** and `VA.bandLayout`'s walk, which is a pure
function of the lit set, and never what the map drew. Collapse's tests called
`onclick` on a fixture and never compared rows on a study. I added this to
the overlay as a recurring-bug entry ("a control whose check asserts its own
label…"), and the map row of the risky-subset mapping now names the new
suite.

## Overlay

`docs/prompts/REVIEW_AGENT.md`: one new Recurring-bugs entry (above), and the
map row of "Choosing the risky subset" now adds
`--only "a study's route and the toolbar's buttons"`.

## After merging the moved `integration` (2026-12-11)

`integration` moved to `93355537` while I was reviewing: the hit-list work
(`every_feature_and_edge_is_on_a_hit_list`) landed, adding Python, a
model-review projection and a browser suite. The merge into the review branch
is `aae90438`. It conflicted in three files, and I resolved all three.

- **`scripts/guard_enumeration.mjs`.** Both sides raised the fast and browser
  pins from the same base: fast 636 → 637 on each side, browser 822/795 →
  831/804 (this handoff) and 838/811 (the hit-list). I kept both comments,
  summed the counts to fast 638/638 and browser 847/820, and re-measured the
  name digests with `census()`: fast `9c5299282aeb`, browser `61357a4c880a`.
  The census's own declared and enrollable counts equal the sums exactly.
- **`scripts/run_viewer_browser_tests.mjs`.** Both sides added a whole suite
  function at the same spot. I kept both functions, each with its own
  `finally`/`reportSuite` tail; both registry rows were already present.
  `node --check` passes.
- **`ISSUE_20261106_…browser_tier…`.** Both sides appended a dated addendum.
  I kept both.

Re-run on a scratch root built from the merged tree (`data/scratch/rv1211`,
every builder except contact suggestions re-run from this worktree; the
freshness line pairs every projection at `aae90438`):

- Viewer fast tier **638/638**. Annotate fast tier **343/343**, armed with no
  `SKIP` lines.
- `pytest -q tests/test_mutation_witnesses.py tests/test_js_vocabulary_is_generated.py tests/test_architecture_inventory.py tests/test_js_python_vocabulary.py tests/test_viewer_readme_doc_facts.py tests/test_app_type_scale.py tests/test_model_review.py`:
  **175 passed**. That includes the pin census.
- Browser `--only "a study's route and the toolbar's buttons"`: **8/8**.
- Browser `--only "the model's Checklist"`: **12/15 on the live inbox,
  13/13 on an empty one.** `integration`'s own tree on the same live root
  gives 14/15. The cause is in the hit-list suite, not this handoff. Tonight's
  real sign-offs already mark the hub row `checked`, so the suite's wait
  returns before the page's write, and the merge's extra toolbar repaint
  loses that race. A hand probe of the same flow on the merge found the write
  made. Filed `high`, because the batch merge will hit it on live data:
  `ISSUE_20261211_the_checklist_suite_reads_the_fake_folder_before_the_sign_off_is_written_when_the_live_log_already_signed_its_line.md`.

I did not re-run the whole browser tier and the default tier on `aae90438`.
The handoff's own surface was covered whole on `1e34e349` above, and on this
tree by its suite, the fast tiers and the conflict-touched suites. Verdict
unchanged: **APPROVE**.

## Re-run 2026-12-11: a second integration move (`42d93bcc`), merge `86cc7239`

`integration` moved again, bringing `9a33a955`, which fixes the Checklist
suite's three page-sign checks: they now sign a line the served log does not
name. Its cause, a sign-off superseding an event the fake folder does not
hold, replaces my "race" reading above. The issue I filed is now `resolved`
and carries a correction blockquote. The one conflict was
`ISSUE_20261022_…ten_minute_budget.md`, where both sides appended an
addendum; I kept both.

I rebuilt the scratch root from `86cc7239` on the live inbox (95 model-review
events); the freshness line pairs every projection at `86cc7239`.

- Viewer fast tier: **638/638**.
- Annotate fast tier: **343/343**.
- Browser `--only "the model's Checklist"`: **15/15**.
- Browser `--only "a study's route and the toolbar's buttons"`: **8/8**.
- `pytest -q tests/test_model_review.py tests/test_topology.py tests/test_topology_projection.py tests/test_spec_library.py tests/test_mutation_witnesses.py`:
  **421 passed**.

Verdict unchanged: **APPROVE**, 0 blockers.
