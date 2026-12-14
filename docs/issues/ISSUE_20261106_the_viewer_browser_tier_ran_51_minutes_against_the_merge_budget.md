---
type: chore
priority: med
status: deferred
area: tests
reporter: agent
class: suite_over_budget
found_by: docs/sessions/active/HANDOFF_20261105_the_rail_reads_as_a_tree_of_bodies_joints_and_faces.md
defer_until: 2026-12-22
resolution: woke 2026-11-21 -- date trigger passed; re-triaged (triage 2026-11-21): med beyond tolstack's budget of 3 (spent this sweep); deferred to 2026-12-05 | deferred 2026-11-06 (triage) -- med beyond tolstack's budget of 3 (two highs and one class-scoped handoff staged); 14 days | woke 2026-12-08 -- date trigger passed; re-triaged (triage 2026-12-08): med beyond tolstack's budget of 3 (spent: tree_holds_still, clocking bolts, fixture drift); deferred to 2026-12-22
---

# The viewer browser TRUTH tier ran 50 m 54 s, recorded against the merge budget

Measured 2026-11-06 from the worktree of
`the_rail_reads_as_a_tree_of_bodies_joints_and_faces`:

    node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack

took 3054 s by the shell's clock (42 suites, 39 green on that run). The run
went straight after `node apps/annotate/run_browser_check.mjs`, which took
2337 s itself. `dispatch suite-time record tolstack --tier merge` answered
`OVER BUDGET by 20m54s`.

**What the figure includes.** It is wall time from the command's start, so any
time spent queued for the machine's one browser slot is in it. The run's
`waiting for browser slot` lines were filtered out of the captured output, so
this record cannot split queueing from running. The same caveat is in
`ISSUE_20261029_a_witness_gate_recorded_over_budget_counts_its_browser_slot_queue.md`
for the witness gate.

**What would settle it.** The runner prints when it gets the slot. Recording
the time from that line to the summary line would give the tier's own length.
If that is still past the budget, the next question is which suites dominate.
This session did not time suites one by one.

**Sighting, 2026-11-09** (handoff
`the_scene_draws_the_model_alone_and_every_node_it_places_has_a_leader`):
`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack` from
a worktree ran 30m51s wall, slot queue included, with 44 suites (one added by
that handoff). That's over the 30-minute budget by 0m51s.

## Measurement 2026-11-09 (the_dag_and_grid_nest_coloured_bodies_and_compact_means_denser_rows)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/nested_bodies/repo`,
from that handoff's worktree, browser slot uncontended: **31m46s (1906 s)** against
the 30-minute merge budget, so 1m46s over. 42/43 suites passed; the one red is
`annotate rail holds still`, already red on integration
(`ISSUE_20261108_the_rail_holds_still_browser_check_is_red_on_integration.md`).
That handoff added 4 checks to "the DAG zoom, Fit and the grid header", each
toggling density and Groups on both models, which is about 40 s of the total.

## Measurement 2026-11-09, review merge (the_dag_and_grid_nest_coloured_bodies_and_compact_means_denser_rows)

Same spelling and scratch root, run from the review worktree on the merged tree
(integration `e34401a0` + this handoff): **32m54s (1974 s)**, 2m54s over. 40/43
suites passed. The reds were the file:// rail-hover pair (209/209 alone; my
concurrent pytest subset was loading the box), `annotate rail holds still`
(already filed), and `the model drawn alone and led`, which is red on plain
integration too
(`ISSUE_20261109_the_model_drawn_alone_and_led_check_is_red_on_integration_against_integration_built_projections.md`).

## Measurement 2026-11-09, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261109_triage_sweep.md)

`node scripts/run_viewer_browser_tests.mjs` took **33m05s (1985 s)**, 3m05s
over the 30-minute merge budget. It ran in the main checkout on master
`31c9118c` (fast-forwarded from `5e868bc3`) after a fresh
`scripts/rebuild_projections.ps1`, with nothing else holding the browser
slot. The witness gate ran after it, not beside it. **42/44** suites passed.
The two reds are `annotate rail holds still` and `the model drawn alone and
led`, both already filed and now routed to
`HANDOFF_20261109_the_two_red_browser_suites_on_trunk_go_green_against_a_fresh_projection`.
The suite count grew from 43 to 44 with this merge. The runner prints no
per-suite timing, so this measurement has no pareto.

## Measurement 2026-11-09 (the_two_red_browser_suites_on_trunk_go_green_against_a_fresh_projection)

| | |
| --- | --- |
| Command | `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, run from that handoff's worktree |
| Projections | the main checkout's, rebuilt from `3d04f5cd` |
| Result | **44/44**, exit 0 |
| Wall time | **1822 s** (30m22s), against the 30-minute merge budget: over by 22 s |
| Slot | taken by this run alone; the six `--only` witness runs before it had finished |

It is the first all-green full run since the two reds were fixed. The runner
still prints no per-suite timing, so this measurement has no pareto either.

## Measurement 2026-11-09 (the_demo_path_reads_cleanly_on_a_projector)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, from a
worktree with `node_modules` junctioned to the main checkout: **1896 s (31m36s)**
against the 30-minute merge budget, 40/44 suites. The default pytest tier ran in
the same window, so this measurement includes CPU contention from it. One
`file://` suite timed out on `page.goto` during that overlap, and passed when
re-run alone.

## Measurement 2026-11-09 (review of the_demo_path_reads_cleanly_on_a_projector)

| | |
| --- | --- |
| Command | `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, from the review worktree (merged tree, `node_modules` junctioned) |
| Projections | the main checkout's |
| Result | **42/44**, exit 1 (see that review report for the two reds) |
| Wall time | **1830 s** (30m30s), against the 30-minute merge budget: over by 30 s (`dispatch suite-time record`) |
| Slot | taken by this run alone; the full pytest run had finished before it started |

The two uncontended worktree runs today landed 22 s and 30 s over
(1822 s, 1830 s). That points to the tier's own size, not to
contention.

## Measurement 2026-11-10 (review of the_model_is_derived_once_and_the_left_column_is_its_tree)

| | |
| --- | --- |
| Command | `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, from the review worktree (merged tree, `node_modules` junctioned) |
| Projections | the main checkout's, stamped from the branch at `670aba5d` |
| Result | **44/44**, exit 0 |
| Wall time | **1873 s** (31m13s), against the 30-minute merge budget: over by 1m13s (`dispatch suite-time record`) |
| Slot | taken by this run alone; the full pytest run (418 s) had finished before it started, and nothing else of this review ran beside it |

Fourth uncontended worktree run in two days over the budget (1822, 1830,
1896-contended, 1873 s). The tier gained a 44th suite on 2026-11-09 and this
handoff rewrote the nav suites' walks (the body-hover sub-check alone polls
for up to 20 s). Still no per-suite timing from the runner, so still no pareto.

## Measurement 2026-11-10, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261110_triage_sweep.md)

| | |
| --- | --- |
| Command | `node scripts/run_viewer_browser_tests.mjs`, main checkout |
| Tree | master `46ed0380` (fast-forwarded from `382ff99e`), right after a fresh `scripts/rebuild_projections.ps1` |
| Result | **44/44**, exit 0 |
| Wall time | **1937 s** (32m17s), against the 30-minute merge budget: `suite-time record` printed **OVER BUDGET by 2m17s** |
| Slot | nothing else held it; the witness gate ran after this, not beside it |

Fifth uncontended run over the budget in two days (1822, 1830, 1873, 1985,
1937 s). The runner still prints no per-suite timing, so still no pareto.

## Measurement 2026-11-10 (the_browser_tier_says_where_its_half_hour_goes)

Full run 2,723 s (slot wait 1 s), 44 suites. Slowest: topology file:// 394, topology
http 378, kinematic study page 275 (aborted), DAG zoom 238, 3D pane follows the
selection 105, no nav click wedges 101, topology respine 90, leaders across the seam
86, height budget 78, face suggestions 69. Fixed sleeps in the whole file total 42 s.
The runner now prints this table itself and appends it to the suite-time ledger.

## Measurement 2026-11-12 (review of one_selection_one_hover_and_leaders_off)

Whole tier, review worktree, `--repo C:/workspace/tolstack`, under the slot
with nothing else holding it: the runner's own table says **1914.0 s / 1176
checks TOTAL running** (31m54s), against the 30-minute merge budget -- over
by 1m54s, the smallest overrun recorded here so far. Top of the table:
annotate flyout 59.3 s, annotate rail suggestion 50.6 s, annotate sweep rail
50.5 s, annotate rail and scene 45.7 s, the scene pane over HTTP 44.5 s, the
model drawn alone 30.1 s. The two slow outliers the 2026-11-06 measurement
named are not in this run's top six.

## Measurement 2026-11-11, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261111_triage_sweep.md)

| | |
| --- | --- |
| Command | `node scripts/run_viewer_browser_tests.mjs`, main checkout |
| Tree | master `6a165ddc` (fast-forwarded from `ccfd1783`) plus a docs-only issue commit, right after a fresh `scripts/rebuild_projections.ps1` |
| Result | **44/44** (1176 checks), exit 0 |
| Wall time | **1874 s** (31m14s), against the 30-minute merge budget: `suite-time record` printed **OVER BUDGET by 1m14s** |
| Slot | nothing else held it; the default tier had finished on the candidate before it started, and the witness gate ran after it |

Sixth uncontended run over the budget (1822, 1830, 1873, 1985, 1937, 1874 s).
The runner's own per-suite table (top 8 of 44): topology file:// 209.2 s,
topology http 200.2 s, the DAG zoom/Fit/grid header 168.7 s, 3D pane follows
the selection 101.1 s, no nav click wedges the page 99.2 s, topology file://
respine 93.8 s, leaders across the seam 91.9 s, kinematic study page 79.9 s.
The two topology suites alone are 409 s, 22% of the tier.

## Measurement 2026-11-12 (review of the_pane_follows_the_one_selection_both_ways)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, from the review
worktree on the merged tree (integration `9a17df0f` + the handoff, a fast-forward to
`3a90d2be`). **44/44, 1134 checks, exit 0, 1885 s**: the runner's own ledger row says
over by 85 s. The default pytest tier ran in parallel for its first 7 minutes, and one
short reviewer probe ran during the run, so this run was not uncontended. Top of the
runner's table: topology http 206.8 s, the DAG zoom/Fit/grid header 179.1 s, topology
file:// 159.1 s, 3D pane follows the selection 106.0 s, no nav click wedges the page
105.0 s, topology file:// respine 94.5 s, leaders across the seam 93.0 s, kinematic study
page 80.7 s.

> **Measurement, 2026-11-16 (review of `the_map_draws_the_end_stop_model`).**
> The whole tier on the merged tree `2ad6e521`, from a review worktree against
> a scratch root, 47 suites, 1118 checks: **1829 s wall, slot wait 0 s, over the
> 1800 s merge budget by 29 s** (the runner's own ledger row, `over: true`).
> The new map suite is 76.6 s of it (27 checks). Slowest first: topology http
> 154.0 s (181 checks), the DAG zoom / Fit / grid header 150.1 s, topology
> file:// 98.8 s, 3D pane follows the selection 95.7 s, no nav click wedges the
> page 92.6 s, annotate rail holds still 91.7 s, a suggestion names its face
> 86.3 s, leaders across the seam 82.3 s, topology file:// respine 78.9 s, the
> map 76.6 s, the model drawn alone and led 73.7 s, kinematic study page
> 73.7 s. The previous whole-tier row (tree `3f5ae923`, 2026-11-16T12:01Z) was
> 1737 s; the tier gained one suite and 92 s and crossed the line.

> **Measurement, 2026-11-16, round 2 of the same review.** The whole tier on
> the rework's merged tree `8bbef3ea`, same scratch root, 47 suites, 1120
> checks: **1835 s wall, over the 1800 s budget by 35 s** (the runner's own
> row). Two checks more than round 1 and six seconds slower; the shape of the
> timing table is unchanged.

> **Measurement, 2026-11-16, round 2b (the handoff tip `40162c99`, merged tree
> `1aa735fe`).** 47 suites, 1120 checks, **1853 s wall, over by 53 s**
> (the runner's own row). Three whole-tier runs on this handoff's trees in one
> day: 1829 → 1835 → 1853 s, the drift being slot-free wall time on a shared
> box rather than new checks (two were added between the first and second).

## Measurement 2026-11-16, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261116_triage_sweep.md)

| | |
| --- | --- |
| Command | `node scripts/run_viewer_browser_tests.mjs`, main checkout |
| Tree | master `4ad98772` (fast-forwarded from `a0e1ac5a`, 72 commits), right after a fresh `scripts/rebuild_projections.ps1` |
| Result | **46/47** suites (1120 checks), exit 1 — the one red is the known `the model drawn alone and led` 22/23 (`ISSUE_20261115_the_model_drawn_alone_and_led_two_hover_lighting_checks_red_on_integration.md`) |
| Wall time | **1822 s** (runner's own TOTAL 1819.0 s), against the 30-minute merge budget: `suite-time record` printed **OVER BUDGET by 0m22s** (the runner's self-recorded row also reads `over: true`) |
| Slot | uncontended (`slot_wait_s: 0`); the default tier had finished on the candidate before it started |

Runner's per-suite table, top 8 of 47: the DAG zoom, Fit and the grid header
154.6 s, topology http 153.3 s, topology file:// 100.6 s, annotate rail holds
still 94.8 s, 3D pane follows the selection 94.2 s, no nav click wedges the
page 90.7 s, a suggestion names its face and the mate ranks the other side
89.2 s, topology file:// respine 81.3 s. Three suites more than 11-11 (44 → 47).

## Measurement 2026-11-16, review of the_model_drawn_alone_and_led_hub_hover_check_goes_green (found_by: docs/sessions/active/HANDOFF_20261116_the_model_drawn_alone_and_led_hub_hover_check_goes_green.md)

| | |
| --- | --- |
| Command | `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, review worktree (merged tree; runner's row sha `caeb4a2c`) |
| Result | **46/47** suites (1120 checks), exit 1. The one red is `3D pane follows the selection` 30/31 (`...and leaving it takes the light down`), 31/31 alone right after it, so it is the deferred load flake (`ISSUE_20261105_a_nav_scene_row_rebuilt_under_a_resting_pointer_drops_the_scenes_hover_light.md`). `the model drawn alone and led` is now 23/23 |
| Wall time | **1867 s** (runner TOTAL 1866.7 s), so the runner's self-recorded row reads `over: true`, **over by 1m07s** |
| Slot | `slot_wait_s: 0`. The default pytest tier was running beside it for its first ~5 minutes |

Top 8 of 47: topology http 159.1 s, the DAG zoom, Fit and the grid header 149.3 s,
topology file:// 102.9 s, 3D pane follows the selection 102.6 s, no nav click
wedges the page 95.5 s, annotate rail holds still 91.8 s, leaders across the
seam 84.0 s, a suggestion names its face 82.2 s. This is the fourth over-budget
merge row today (1853 s, 1819 s, 1822 s, 1867 s), so the overrun is steady and
not a one-off.

## Measurement 2026-11-16 (second triage batch merge; found_by: dispatch/docs/sessions/lessons/LESSONS_20261116_triage_sweep.md)

`node scripts/run_viewer_browser_tests.mjs`, main checkout at master `5584fbfe` (fast-forwarded from `68290d5a`, 20 commits, three handoffs), run alone with the slot free (`slot_wait_s: 1`): **48/48** suites passed, exit 0. That includes `the model drawn alone and led` 23/23 and the new `a window resize re-clamps the pane and the map` 3/3. Wall **1892 s** (runner row 1888 s), `suite-time record` printed **OVER BUDGET by 1m28s**. Top 8 of 48: the DAG zoom, Fit and the grid header 153.6 s, topology http 148.2 s, topology file:// 104.1 s, annotate rail holds still 96.8 s, 3D pane follows the selection 96.3 s, no nav click wedges the page 91.8 s, a suggestion names its face 91.2 s, leaders across the seam 89.5 s. Each new suite adds to an overrun that was already steady.

## Measurement 2026-11-17 (review of the_window_resize_reclamp_holds_on_a_cold_run; found_by: docs/sessions/active/HANDOFF_20261116_the_window_resize_reclamp_holds_on_a_cold_run.md)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, review worktree (merged tree, runner row sha `157ca1c6`, tree `0a583bac`), `slot_wait_s: 0`, nothing else of mine running beside it: **46/48** suites (1123 checks), exit 1. The two reds were `popover mechanics` 21/22 and `3D pane follows the selection` 30/31, both flakes. The second is green alone (31/31) and filed as `ISSUE_20261105_a_nav_scene_row_rebuilt_under_a_resting_pointer_drops_the_scenes_hover_light.md`. The first also flakes alone, on integration too, and is now `ISSUE_20261117_the_popover_hover_intent_corridor_checks_flake_alone_on_integration.md`. Wall **2104 s**, and the runner's row reads `over: true`, **over by 5m04s**. Top 4: topology file:// 213.1 s, the DAG zoom, Fit and the grid header 197.2 s, topology http 189.8 s, 3D pane follows the selection 104.4 s. The first two ran about 100 s and 45 s longer than in the 11-16 rows, so the box was slower this run. The overrun is still steady.

## Measurement 2026-11-17 (review of the_map_is_portrait_as_jeff_drew_it; found_by: docs/sessions/active/HANDOFF_20261117_the_map_is_portrait_as_jeff_drew_it.md)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/portrait_20261117`, review worktree (merged tree, runner row sha `129c0330`, tree `ed593878`), **48/48, 1127 checks, 1871 s** -- OVER BUDGET by 1m12s against the 30-minute merge tier. The default pytest tier ran beside it for its first ~8 minutes. The map suite is 89.8 s of it (33 checks, +4 this handoff).

## Measurement 2026-11-17 (review of a_joint_says_what_kind_it_is)

Whole tier, review worktree, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/jk_review`, tree `b16290de`: **2177 s** (36m17s) against 1800 s, slot wait 1 s, 1128 checks, 46/48 suites. Both reds are flakes: the baseline/merge pairs are in `REVIEW_20261117_a_joint_says_what_kind_it_is.md`. The red "a suggestion names its face" run spent about 250 s in timed-out waits, which is most of the overrun (`ISSUE_20261117_the_suggestion_names_its_face_suite_flakes_with_the_mount_line_never_appearing.md`). Slowest 15:

```
    372.2s    5 checks  a suggestion names its face and the mate ranks the other side (hover, Take, armed mates, nothing opposite)
    159.3s   47 checks  the DAG zoom, Fit and the grid header
    156.9s  181 checks  topology http
    102.1s  135 checks  topology file://
     98.6s   31 checks  3D pane follows the selection (sweep, bind, reload, hover)
     93.6s   17 checks  annotate rail holds still (bodies under Bodies, joint words, framing, the second face)
     91.8s   16 checks  no nav click wedges the page
     91.3s   34 checks  the map (Map . Classic, the counts, the one selection on four surfaces, the view)
     86.6s   25 checks  leaders across the seam (synthetic anchors, the lit set, the selection triple, P2)
     80.1s   44 checks  topology file:// respine
     74.0s   23 checks  the model drawn alone and led (the end-stop model's parts only, a leader per placed node)
     71.3s   27 checks  kinematic study page (deep link, chart hover, contributors, no projection)
     70.4s   41 checks  annotate flyout (repo-root mount + file:// degradation)
     63.9s   11 checks  every study opens in 3D showing only its parts
     55.5s   22 checks  annotate model in the scene (anchors, lines, the sweep, the anchors message)
```

## Measurement 2026-11-17 (review round 2, the_base_stack_joints_are_seat_boss_and_pattern)

`node scripts/run_viewer_browser_tests.mjs --repo <scratch root>` on merge `65339f5d`: **1906 s** against the 1800 s merge budget (self-recorded `merge` row, `over: true`), slot wait 0 s, 46/48 (two flakes, each filed). Round 1 on `b5588d69` was 2217 s. Top 15 suites:

```
    154.2s   47 checks  the DAG zoom, Fit and the grid header
    150.8s  181 checks  topology http
    147.4s   17 checks  annotate rail holds still (bodies under Bodies, joint words, framing, the second face)
     98.7s  135 checks  topology file://
     97.3s   16 checks  no nav click wedges the page
     95.6s   31 checks  3D pane follows the selection (sweep, bind, reload, hover)
     89.6s    5 checks  a suggestion names its face and the mate ranks the other side (hover, Take, armed mates, nothing opposite)
     85.9s   25 checks  leaders across the seam (synthetic anchors, the lit set, the selection triple, P2)
     83.2s   34 checks  the map (Map . Classic, the counts, the one selection on four surfaces, the view)
     83.1s   44 checks  topology file:// respine
     74.2s   27 checks  kinematic study page (deep link, chart hover, contributors, no projection)
     73.9s   23 checks  the model drawn alone and led (the end-stop model's parts only, a leader per placed node)
     63.4s   11 checks  every study opens in 3D showing only its parts
     57.4s   22 checks  annotate model in the scene (anchors, lines, the sweep, the anchors message)
     55.7s   41 checks  annotate flyout (repo-root mount + file:// degradation)
```

## Measurement, 2026-11-17 (review of `the_blade_and_piston_joints_are_authored_as_what_the_parts_show`)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rvbpj`,
whole tier, merged tree `6026532151d5`: **1903 s** against the 1800 s
budget (the runner's own ledger row, `over: true`); 47/48 suites, the one red
the deferred kinematic-reload flake (27/27 on `--only`). The four slowest
suites: the DAG zoom, Fit and the grid header 162.2 s; topology http 157.7 s;
topology file:// 103.0 s; 3D pane follows the selection 100.9 s. v2 grew 40 → 56
edges in this diff.

## Measurement, 2026-11-19 (triage batch merge, `dispatch/docs/sessions/lessons/LESSONS_20261119_triage_sweep.md`)

`node scripts/run_viewer_browser_tests.mjs`, whole tier, main checkout at
merged trunk `f510260e637d`: **1809 s** by the shell's clock (runner TOTAL
1806.2 s) against the 1800 s budget; `suite-time record` answered `OVER BUDGET
by 0m09s`. 45/46 suites, the one red the filed map pin-hover check
(`ISSUE_20261118_the_map_pin_hover_real_check_is_red_on_integration.md`). The
four slowest suites: the model drawn alone 194.1 s; topology http 149.5 s;
topology file:// 128.0 s; annotate rail holds still 98.4 s. The 11-19 review
runs of `the_pitch_plate_is_an_assembly_with_its_bushings` were 1829 s and
1823 s, so the tier now sits at or just over the cap on every whole run.

## 2026-11-19 measurement (review, the_map_pin_hover_lights_its_bound_face_in_the_scene)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, review
worktree at `c43c42a3` (tree `e85d36c8`): 46/46, 1850 s on the runner's own ledger
row (`2026-11-19T22:19:34Z`), over the 1800 s budget by 50 s. Top suites: 3D pane
follows the selection 237.5 s; every study opens in 3D 191.2 s; the model drawn
alone 185.1 s; topology http 120.1 s; topology file:// 105.7 s.

## Measurement 2026-11-19 (review of `a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_it_waits`)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, in the review
worktree at merge `b61ac17f` (tree `ab84e0bf`), with no slot wait: **1835 s**, 47 suites and
966 checks, against the 1800 s merge budget, so `OVER BUDGET` by 35 s. The runner
recorded the row itself. The top 15 suites, in seconds: the model drawn alone 192.8,
topology http 164.1, topology file:// 112.8, 3D pane follows the selection 99.2, the map
98.5, annotate rail holds still 98.4, a suggestion names its face 97.5, no nav click wedges
the page 73.8, annotate flyout 70.6, the DAG zoom 66.4, every study opens in 3D 64.2, a
pattern is bound as its like faces 64.1, annotate model in the scene 57.5, kinematic study
page 54.0, annotate sweep rail 52.9. The suite this handoff added took 13.7 s.

## Measurement 2026-11-20 (review of `the_groups_switches_reach_the_map_and_the_grid_brackets_an_assembly_in_two_bodies`)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_groups_1120`,
in the review worktree at `bae3e64f` (tree `f3db140c`), with no slot wait: **2365 s**,
49 suites, against the 1800 s merge budget. That is `OVER BUDGET` by 9 m 25 s, and the
runner recorded the row itself. The reviewer's own two short probes, which drive one
headless Chrome each, ran during part of the tier, so some of the excess may be
contention. The top 15 suites, in seconds: topology http 252.6, topology file:// 217.3,
the model drawn alone 201.6, no nav click wedges the page 141.0, 3D pane follows the
selection 118.1, the map 116.3, annotate rail holds still 109.7, the DAG zoom 105.3, a
suggestion names its face 105.2, kinematic study page 84.3, every study opens in 3D
73.0, a pattern is bound as its like faces 66.2, annotate flyout 64.3, annotate model
in the scene 62.3, the scene pane reads over HTTP 57.1. The suite this handoff added
(the Groups switches) took 28.5 s.

## Measurement 2026-11-20, round 2 (same review)

Same spelling, at merge `98168d83`, slot wait 1 s, and no other browser work of mine
during it: **2374 s**, 49 suites and 981 checks. That is `OVER BUDGET` by 9 m 34 s, and the
runner recorded the row. It matches round 1's 2365 s, so the contention suspected there did
not explain the excess. The top 15, in seconds: topology http 255.9, topology file:// 215.5, the model
drawn alone 201.4, no nav click wedges the page 141.9, 3D pane follows the selection 118.2,
annotate rail holds still 113.2, the map 112.3, the DAG zoom 104.9, a suggestion names its
face 102.4, kinematic study page 84.3, every study opens in 3D 73.8, a pattern is bound as
its like faces 67.4, annotate model in the scene 59.7, annotate flyout 57.6, the scene pane
reads over HTTP 55.8. The Groups switches suite took 45.8 s.

## Measurement 2026-11-20 -- review of a_link_is_a_machined_part_and_two_bearings_each_two_races

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/lnk`
on the merged tree `f7b119dd`: 2413 s recorded (budget 1800 s, OVER by 10m13s),
49 suites, slot wait 1 s, so the time is the suites' own. Slowest: `topology http`
257 s, `topology file://` 216 s, `the model drawn alone` 210 s, `no nav click
wedges the page` 136 s, `the map` 121 s, `3D pane follows the selection` 121 s,
`the DAG zoom, Fit and the grid header` 114 s, `annotate rail holds still` 113 s,
`a suggestion names its face` 104 s, `kinematic study page` 84 s.

## Measurement 2026-11-21 (review of `an_open_dimension_says_where_its_drawing_stands`)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_odd_1120`,
whole tier: 49/49 suites, 981 checks, **2398 s** against the 1800 s merge budget
(ledger row 2026-11-21T06:24:42Z, tree `ee9550e2`). Slot wait 0 s. The machine
was otherwise quiet: nothing else of mine ran beside it. Slowest: `topology http`
256 s, `the model drawn alone` 207 s, `topology file://` 204 s, `no nav click
wedges the page` 147 s, `the map` 124 s, `3D pane follows the selection` 122 s,
`annotate rail holds still` 112 s, `the DAG zoom, Fit and the grid header`
109 s, `a suggestion names its face` 104 s, `kinematic study page` 83 s. This is
the same pareto as the line above. The diff under review added no browser suite.

## Measurement, 2026-11-21 (triage batch merge, `dispatch/docs/sessions/lessons/LESSONS_20261121_triage_sweep.md`)

`node scripts/run_viewer_browser_tests.mjs`, whole tier, main checkout at
merged trunk `53271c6c`, projections rebuilt first: **2458 s** by the shell's
clock (runner TOTAL 2454.7 s, 981 checks) against the 1800 s budget;
`suite-time record` answered `OVER BUDGET by 10m58s`. 48/49 suites, the one
red the nav body-row hover check
(`ISSUE_20261105_a_nav_scene_row_rebuilt_under_a_resting_pointer_drops_the_scenes_hover_light.md`).
The 11-20/11-21 review runs were 2413-2438 s, so the tier now sits ~10 minutes
over the cap on every whole run. Slowest 15 suites:

```
    265.1s  152 checks  topology http
    200.9s   22 checks  the model drawn alone (the end-stop model's parts only, one light on the tree, the grid, the map and the scene)
    198.9s  106 checks  topology file://
    151.8s   16 checks  no nav click wedges the page
    126.8s   31 checks  3D pane follows the selection (sweep, bind, reload, hover)
    123.0s   32 checks  the map (the counts on both models, the one selection on four surfaces, the view)
    115.6s   17 checks  annotate rail holds still (bodies under Bodies, joint words, framing, the second face)
    109.9s   35 checks  the DAG zoom, Fit and the grid header
    101.4s    5 checks  a suggestion names its face and the mate ranks the other side (hover, Take, armed mates, nothing opposite)
    86.7s   22 checks  kinematic study page (deep link, chart hover, contributors, no projection)
    78.1s   11 checks  every study opens in 3D showing only its parts
    66.7s   22 checks  annotate model in the scene (anchors, lines, the sweep, the anchors message)
    64.1s   11 checks  a pattern is bound as its like faces and a face can be added (the offer, Take all, the fit, Add a face, Shift-click, the filter)
    62.0s   37 checks  annotate flyout (repo-root mount + file:// degradation)
    58.7s   10 checks  the scene pane reads over HTTP (drawing-checker's mounts, no grant)
```

## Measurement 2026-11-22 (review, the_viewer_node_suite_runs_inside_its_default_tier_timeout)

`node scripts/run_viewer_browser_tests.mjs --repo <scratch root>` on the merged
tree `94f72834` (tree `e0cecc7f`): **3025 s** against the 1800 s merge budget,
recorded on the ledger as over. One suite carries most of it: "a pattern is
bound as its like faces …" took **1063.2 s** for 11 checks and went red at 2/11.
That is the whole-tier-only red in
`ISSUE_20261120_the_pattern_suites_parts_filter_count_is_red_in_the_whole_browser_tier_and_green_alone.md`.
The next slowest were the model drawn alone at 208.9 s, the suggestion suite at
187.8 s (also red, `ISSUE_20261117_…mount_line_never_appearing`), topology
http at 144.5 s and topology file:// at 118.6 s. Without the pattern suite's
stall the tier is about 1960 s. The map-layout memo in this handoff brought
topology http back from 258 s to 144.5 s.

## Measurement 2026-11-23 (review of the_blade_pitch_study_folds_on_v2_and_names_what_v2_adds)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_blade_v2`,
merge sha `584e432d`, tree `64160e1d`: **3121 s** against 1800 s, 956 checks, 45/49
suites. The pattern suite again takes most of it: 1071.7 s, red, and red on
`integration` too (`ISSUE_20261122_two_annotate_browser_suites_assume_live_features_are_still_unbound.md`).
Next: the model drawn alone 210.1 s, the suggestion suite 189.0 s (also red on
`integration`), topology http 157.9 s, topology file:// 119.4 s, 3D pane follows
the selection 116.4 s. Without the pattern suite the tier is about 2050 s.

## Measurement 2026-11-23 (review of v2_reads_the_pitch_plate_the_pitch_arm_and_the_tangential_link_sheets)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/v2_sheets`,
review worktree, tree `6c802ac4`: **2488.8 s** against 1800 s, 46/49, slot wait 0.
Top: pattern suite 432.2 s (red, the open 11-22 issue), the model drawn alone 209.6 s,
suggestion suite 188.3 s (red, same issue), topology http 149.6 s, topology file://
114.7 s, 3D pane follows the selection 112.9 s, annotate rail holds still 112.8 s,
the map 109.8 s.

## Measurement 2026-11-23 (review of the_lug_stacks_line_up_and_each_link_is_a_row_on_the_map)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_lug_1123`,
review worktree, sha `3b7c68fe`, tree `6441710d`: **2089.5 s** against 1800 s, 983 checks,
49/49 suites green, slot wait 0. The runner recorded its own ledger row (`over: true`).
Top: the model drawn alone 213.6 s, topology http 155.0 s, topology file:// 124.9 s,
the map 119.2 s, 3D pane follows the selection 116.8 s, the suggestion suite 110.6 s,
annotate rail holds still 88.7 s, the DAG zoom 85.9 s. With the pattern and suggestion
suites green this time, the tier is still about 290 s over: no single suite carries it.

## Measurement 2026-11-23 -- review of the_tree_sits_beside_the_3d_canvas_and_holds_still

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/tree1123`
on tree `4d2fe745` (merge sha `2ae97443`): **2206 s against 1800 s**, 48/50 suites (the two
reds are the live-data ones in `ISSUE_20261122_two_annotate_browser_suites_assume_live_features_are_still_unbound.md`),
984 checks, slot wait 0, ledger row self-recorded (`over: true`). Top: the model drawn alone
216.1 s, the suggestion suite 187.9 s (red), topology http 148.9 s, 3D pane follows 121.2 s,
annotate rail holds still 116.8 s, topology file:// 116.5 s, the map 102.6 s, the DAG zoom
84.9 s, no nav click wedges 84.1 s, the pattern suite 81.9 s (red), every study opens in 3D
72.2 s, kinematic study page 71.8 s. The new "the tree holds still" suite adds 63.0 s, most of
it the two-second quiet wait after the pane loads, run three times.

## Measurement 2026-11-24 -- review of editing_a_feature_opens_its_form_where_the_tree_was

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_form_1124`
on tree `a9f6e1d7` (sha `95cc7096`): **1994 s against 1800 s**, 45/45 suites green, 953 checks,
slot wait 0, ledger row self-recorded (`over: true`). Down from 2206 s on 11-23: the change
retired six feature-body suites and added one. Top: the model drawn alone 215.6 s, the new
"a feature's form" suite 172.3 s, topology http 149.3 s, topology file:// 119.4 s, 3D pane
follows 117.4 s, the map 98.2 s, the DAG zoom 83.7 s, no nav click wedges 81.7 s, annotate
rail holds still 74.8 s, every study opens in 3D 71.8 s, kinematic study page 71.7 s.

## Measurement 2026-11-24 (review of right_click_offers_what_the_form_does_and_the_bar_over_the_canvas_only_plays)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rc1124`
on tree `03799c96`: **2206 s (36m46s) against the 30-minute budget**, 958 checks
in 46 suites, slot wait 0 s. The default pytest tier was running beside it for
its first ~8 minutes. The new suite, `the right-click menus`, added 211 s by
itself, the second-largest in the tier.

Top suites (runner's own timing): the model drawn alone 212.6 s; the right-click
menus 211.2 s; a feature's form 172.7 s; topology http 148.4 s; 3D pane follows
the selection 114.5 s; topology file:// 110.5 s; the map 96.8 s; DAG zoom/Fit/grid
header 87.1 s; no nav click wedges the page 82.0 s; every study opens in 3D 75.9 s;
annotate rail holds still 72.4 s; kinematic study page 71.2 s; annotate flyout
67.2 s; annotate model in the scene 65.1 s.

## Measurement 2026-11-24, round 2 (same review)

The same command on tree `0d763413`, run alone this time (pytest had finished
first): **2214 s**, 46/46. Running pytest beside it was not what put round 1
over budget.

## Measurement 2026-11-30 (tactical, the_pane_opening_browser_suites_are_green_every_run)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack` from the
handoff worktree at `879d3fd1`: **2164 s**, 46/46, 958 checks, slot wait 1 s
(the runner's own ledger row). Still over the 30-minute budget, and by about the
same amount as on 2026-11-24. The top five: the model drawn alone 215.6 s; the
right-click menus 201.9 s; a feature's form 161.3 s; topology http 152.2 s;
topology file:// 118.7 s. The branch adds one printed line per pane open and
nothing measurable: the four suites it changed ran 59–112 s here, against
58–106 s on the trunk baseline.

## Measurement 2026-11-30 (review, the_pane_opening_browser_suites_are_green_every_run)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack` from the
review worktree on the merged tree `45f96a01` (tree `7691b3dc`): **2188 s**, 46/46,
slot wait 0 s, with a serial default pytest running beside it for its first nine
minutes (the runner's own ledger row, `2026-11-30T23:59:29Z`). Still over the
30-minute budget, by about what the tactical run measured (2164 s). The top five:
the model drawn alone 217.4 s; the right-click menus 210.1 s; a feature's form
164.5 s; topology http 152.6 s; topology file:// 115.6 s.

## Measurement 2026-11-30 -- review of the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, review
worktree, merged tree `d11198c8` (sha `6f329d05`): **2538 s** (42m18s), budget
1800 s, ledger row `2026-12-01T03:14:57Z` (`over: true`). 49/49 suites, 967
checks green. A default pytest ran beside it for the first ~10 minutes. The two
new suites this handoff adds cost 79 s together. Top of the runner's own table:
`topology http` 311.8 s, `the model drawn alone` 215.7 s, `the right-click menus`
207.3 s, `a feature's form` 169.7 s, `no nav click wedges the page` 128.0 s,
`topology file://` 117.6 s, `3D pane follows the selection` 111.6 s, `the map`
102.2 s, `the DAG zoom, Fit and the grid header` 84.2 s, `annotate sweep rail`
76.0 s, `a saved folder the browser never answers about` 74.9 s, `every study
opens in 3D` 72.6 s, `annotate rail holds still` 70.7 s, `kinematic study page`
65.4 s, `annotate flyout` 65.2 s.

## Measurement 2026-12-01 (review of `the_mount_carries_its_sealed_bushing_pressed_into_its_bore`)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, review
worktree, merged tree `af11e1d5` (sha `a5b99354`): **2469 s** (41m09s), budget
1800 s, ledger row `2026-12-01T07:44:34Z` (`over: true`). 48/49 suites, 971
checks. The one red was a premise race that passed alone (filed separately). A
default pytest ran beside it for its first ~9 minutes, and another session's
`--only` browser runs queued on the slot. Top of the runner's own table: `the
right-click menus` 235.0 s, `the model drawn alone` 222.3 s, `a feature's form`
174.6 s, `topology http` 159.4 s, `3D pane follows the selection` 155.6 s,
`topology file://` 118.7 s, `the map` 115.6 s, `the DAG zoom, Fit and the grid
header` 84.9 s, `no nav click wedges the page` 83.7 s, `a saved folder the
browser never answers about` 82.6 s, `annotate rail holds still` 75.4 s, `every
study opens in 3D` 73.7 s, `kinematic study page` 72.3 s, `the tree holds still`
66.8 s, `annotate model in the scene` 64.4 s.

## Measurement 2026-12-01 (review of `the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs`)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`, review
worktree, merged tree `9b06a15c` (sha `40e3c18e`): **2545 s** (42m25s), budget
1800 s, ledger row `2026-12-01T11:12:42Z` (`over: true`). 49/49 suites, 971
checks, slot wait 0 s. A default pytest ran beside it for its first ~9 minutes.
Top of the runner's own table: `the right-click menus` 247.1 s, `the model drawn
alone` 222.8 s, `a feature's form` 178.6 s, `topology http` 160.6 s, `3D pane
follows the selection` 158.5 s, `topology file://` 125.9 s, `the map` 116.9 s,
`the DAG zoom, Fit and the grid header` 90.0 s, `no nav click wedges the page`
88.8 s, `a saved folder the browser never answers about` 82.5 s, `kinematic
study page` 76.5 s, `every study opens in 3D` 76.1 s.

## Measurement 2026-12-01 (review of an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack` from the review worktree, merged tree `3558c2fd`: 2506 s against the 1800 s budget, 49/49 suites green, slot wait 0 s. The default pytest tier ran alongside it for its first ~8 min. The runner wrote its own ledger row (16:53:21Z). Top 15:

```
    244.1s   11 checks  the right-click menus (a row's, a face's: in and out of the set, Bind to, isolate and show, Esc, a right-drag, the tree's accept against the form's tick)
    221.0s   25 checks  the model drawn alone (the end-stop model's parts only, one light on the tree, the grid, the map and the scene)
    172.6s   14 checks  a feature's form (two shoulders, a pattern from one hole, a face out, X, an unchanged tick, Next, sibling proposals)
    157.5s  154 checks  topology http
    156.2s   32 checks  3D pane follows the selection (sweep, bind, reload, hover)
    118.7s  106 checks  topology file://
    104.4s   32 checks  the map (the counts on both models, the one selection on four surfaces, the view)
     90.6s   35 checks  the DAG zoom, Fit and the grid header
     89.2s   16 checks  no nav click wedges the page
     78.4s   11 checks  every study opens in 3D showing only its parts
     76.6s    4 checks  a saved folder the browser never answers about (the pane draws, a tick ends)
     74.7s   22 checks  kinematic study page (deep link, chart hover, contributors, no projection)
     72.4s    9 checks  annotate rail holds still (bodies under Bodies, joint words, framing, the second face)
     71.4s   37 checks  annotate flyout (repo-root mount + file:// degradation)
     68.0s   22 checks  annotate model in the scene (anchors, lines, the sweep, the anchors message)
```

## Measurement 2026-12-01 (review of `what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview`)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack` on merged tree `28518d60`: **2383 s** wall against the 1800 s budget, so 9m43s over, with 975 checks and no slot wait. The ledger row is the runner's own (`2026-12-01T18:54:15Z`). The handoff added one check to the right-click menus suite, which ran 238 s here (the tactical's `--only` run took 248 s). Top 15:

```
   2380.1s  975 checks  TOTAL running
    238.1s   12 checks  the right-click menus (a row's, a face's: in and out of the set, Bind to, isolate and show, Esc, a right-drag, the tree's accept against the form's tick)
    219.9s   25 checks  the model drawn alone (the end-stop model's parts only, one light on the tree, the grid, the map and the scene)
    172.7s   14 checks  a feature's form (two shoulders, a pattern from one hole, a face out, X, an unchanged tick, Next, sibling proposals)
    148.3s  154 checks  topology http
    146.6s   32 checks  3D pane follows the selection (sweep, bind, reload, hover)
    118.3s  106 checks  topology file://
    105.0s   32 checks  the map (the counts on both models, the one selection on four surfaces, the view)
     84.4s   35 checks  the DAG zoom, Fit and the grid header
     84.4s   16 checks  no nav click wedges the page
     74.8s    4 checks  a saved folder the browser never answers about (the pane draws, a tick ends)
     71.7s   22 checks  kinematic study page (deep link, chart hover, contributors, no projection)
     70.7s   11 checks  every study opens in 3D showing only its parts
     68.4s    9 checks  annotate rail holds still (bodies under Bodies, joint words, framing, the second face)
     66.9s   22 checks  annotate model in the scene (anchors, lines, the sweep, the anchors message)
     66.3s    5 checks  the tree holds still (open, close, select, a write, a pane update, a scene pick, the pane closed and reopened)
```

## Measurement 2026-12-01 (triage batch merge `d4671de1` → `306607a3`)

`node scripts/run_viewer_browser_tests.mjs`, main checkout at `4e208b8d` (tree `f8cfdb47`): **2382 s** wall (runner ledger row `2026-12-01T23:12:42Z`) against the 1800 s budget, 9m42s over. 48/49 suites, the one red being the known premise race (`ISSUE_20261201_the_inbox_replaces_the_served_log_suite_loses_its_premise_race_in_a_whole_tier_run.md`). Ran after the 28m47s witness gate on the same slot. Top 15 by the runner's own timing:

```
    229.3s   12 checks  the right-click menus (a row's, a face's: in and out of the set, Bind to, isolate and show, Esc, a right-drag, the tree's accept against the form's tick)
    219.1s   25 checks  the model drawn alone (the end-stop model's parts only, one light on the tree, the grid, the map and the scene)
    167.9s   14 checks  a feature's form (two shoulders, a pattern from one hole, a face out, X, an unchanged tick, Next, sibling proposals)
    146.4s  154 checks  topology http
    144.2s   32 checks  3D pane follows the selection (sweep, bind, reload, hover)
    111.8s  106 checks  topology file://
    109.2s   32 checks  the map (the counts on both models, the one selection on four surfaces, the view)
     87.1s   35 checks  the DAG zoom, Fit and the grid header
     73.6s   16 checks  no nav click wedges the page
     72.4s    4 checks  a saved folder the browser never answers about (the pane draws, a tick ends)
     71.3s   11 checks  every study opens in 3D showing only its parts
     70.2s   22 checks  kinematic study page (deep link, chart hover, contributors, no projection)
     70.0s   37 checks  annotate flyout (repo-root mount + file:// degradation)
     65.7s   22 checks  annotate model in the scene (anchors, lines, the sweep, the anchors message)
     64.7s    9 checks  annotate rail holds still (bodies under Bodies, joint words, framing, the second face)
     64.6s    5 checks  the tree holds still (open, close, select, a write, a pane update, a scene pick, the pane closed and reopened)
```

## Measurement 2026-12-01 (review of the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack` on the
review merge `ce50aca1` (tree `5e48d116`): **3784 s** against the 1800 s merge
budget, 982 checks, 48/50 suites (the two reds were this handoff's
regressions). Ledger row 2026-12-02T02:48:13Z. Top suites from the runner's own
table: the scene pane reads over HTTP 1078.8 s (10 checks, green, and it printed
no lapsed wait, so the time is not attributed); the right-click menus 248.9 s;
3D pane follows the selection 227.4 s; the model drawn alone 222.2 s; a
feature's form 176.8 s; topology http 166.3 s; topology file:// 124.2 s. The
HTTP-mount suite alone is now over half the budget.

Round 2 of the same review, merge tree `37ad73f6` (`350b66f8`): **3148 s**, 983 checks, 50/51 (ledger row by the runner).

## Measurement 2026-12-02 (review of a_bound_feature_has_a_frame_a_footprint_and_a_length)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_frames_1202`
on the review merge `89695b4d` (tree `4df6c9fb`): **3075 s** against the
1800 s merge budget, 983 checks, 51/51 suites green (ledger row by the runner,
2026-12-02T09:41:33Z). The diff touched no `apps/` file. Top suites: the annotate
pane's browser check 359.0 s; the right-click menus 248.7 s; the model drawn
alone 234.6 s; a feature's form 187.0 s; 3D pane follows the selection 167.3 s;
topology http 158.9 s; topology file:// 129.6 s. The scene pane over HTTP was
64.8 s this time. Possibly contended: the ledger holds a sibling review's
`partial` browser row (ended 09:22:10Z, 2767 s) that overlaps this run, both
with `slot_wait_s: 0`.

## Measurement 2026-12-02 (review of a_callout_or_a_fit_is_a_zone_on_a_features_freedoms)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_zr1202`,
whole tier, **3153 s** (budget 1800), 983 checks, ledger row `2026-12-02T11:07:44Z`
(sha `922b9edc`, moved_to `55e18143`). Slowest: the annotate pane's browser check
366.1 s; the right-click menus 323.0 s (it failed once on "a refused unbind from
the row", the flake `ISSUE_20261130_the_right_click_menus_refused_unbind_check_flaked_once.md`
already carries, and passed 12/12 alone in 266 s); the model drawn alone 225.1 s;
a feature's form 188.1 s; topology http 165.1 s. No other pytest or build ran
in this session while it ran.

## Measurement 2026-12-02 (triage batch merge `49fb731d` → `151443f7`; contended, parallel batch merge)

`node scripts/run_viewer_browser_tests.mjs`, whole tier, main checkout at
`151443f7` after the actuator rebuild, **4071 s** wall (runner total 4068 s;
budget 1800), 968 checks, 49/52 suites. Contended: several merge workers ran
suites in parallel on this box (the 12-01 lesson measured that at about 3x). Of
those seconds, **1073 s** went to "every study opens in 3D showing only its parts".
It aborted with 0 checks (`page errors: TypeError: Cannot read properties of
undefined (reading 'viewer')`) and was 11/11 in 84 s when run alone straight
after. The other two reds ("3D pane follows the selection", which aborted on a
30 s `div.kmverdict` wait, and the transport sub-check of "annotate rail holds
still") were also green alone: 32/32 in 154 s and 9/9 in 80 s. The tracked tree
outside `docs/` is byte-identical to `32779ece`, where review round 2 of
`the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows`
measured 52/52 in 3222 s. No new over-budget issue was filed from this
contended reading.

## Measurement 2026-12-03 (review, the_december_2_rulings_are_entered)

3303 s (55m03s) for the whole tier, `node scripts/run_viewer_browser_tests.mjs`, in a scratch checkout of the review merge `c8125bfc` (tree `4817cf35`). Ledger row 2026-12-03T21:46:56Z, slot wait 0 s, budget 1800: over by 25m03s. Result: 990 checks, 51/52 suites. The slowest suites were "the right-click menus" at 373.5 s (it was the red one), the annotate pane's browser check at 360.9 s, "the model drawn alone" at 236.4 s, "a feature's form" at 197.5 s and "the binding form keeps its width" at 173.1 s. This branch's diff outside `docs/` adds one confidence word (`ruled`) to the viewer's vocabulary and new v2 topology rows. No suite was added, so this is the tier's existing size, not new weight from the branch.

## Measurement 2026-12-03 (review each_stop_is_a_contact_between_two_faces)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_stop1203`,
tree `6ab10364`: 51/52 suites, 990 checks, **3242 s** against the 1800 s
budget. The runner recorded its own ledger row (2026-12-03T22:21:29Z). That is
the same order as `32779ece`'s 3222 s, so the tier is flat and over budget. Top
suites: the annotate pane's browser check 399 s, the right-click menus 369 s,
the model drawn alone 223 s, a feature's form 191 s. The one red is
`ISSUE_20261203_the_right_click_menus_tree_accept_check_is_red_on_the_live_log_the_premise_keeps_a_high_proposal.md`.

## Measurement 2026-12-04 (triage batch merge, contended)

`node scripts/run_viewer_browser_tests.mjs`, main checkout at trunk `93a6ea28` right
after the fast-forward merge and the actuator rebuild: **50/52 suites, 3843 s** wall
(the runner's own row: 3841 s) against the 1800 s budget. **Contended**: other repos'
merge workers were running at the same time. Top suites: a feature's form 618.9 s
(0/2 under load, the page threw `TypeError: Cannot read properties of null (reading 'length')`;
re-run alone straight afterwards it was **14/14**, so it was a load artifact, not a red), the annotate pane's browser check 390.5 s,
the right-click menus 373.1 s (11/12, the known premise red), the model drawn alone
245.8 s, topology http 165.1 s, the binding form keeps its width 160.3 s, 3D pane
follows the selection 155.7 s, topology file:// 147.8 s, the map 135.4 s.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261204_triage_sweep.md)

## Measurement 2026-12-08 (triage batch merge, contended)

`node scripts/run_viewer_browser_tests.mjs`, whole tier, main checkout at `815efeeb` after a clean
projection rebuild: **51/52 passed, 991 checks, 3284.7 s (54m45s)** against the 30-min merge
budget, OVER by 24m45s on the runner's own ledger row (`tier: merge`). **Contended**:
drawing-checker and forge/wiki/cadbom merge workers were running at the same time. Slowest
suites: the annotate pane's browser check 362.5 s; the right-click menus 251.3 s; the model
drawn alone 233.5 s; the binding form keeps its width 182.1 s; a feature's form 180.9 s; 3D
pane follows the selection 155.4 s. The one failure was "the tree holds still"
(`ISSUE_20261208_the_tree_holds_still_browser_check_goes_red_intermittently_in_the_main_checkout_under_load.md`).
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261208_triage_sweep.md)

## Measurement 2026-12-10 (review a_suggestion_opens_on_its_own_view)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_sugview`,
whole tier, review merge `d1e2aea5` (tree `6994c14d`), root built from that tree:
**52/54 passed, 993 checks, 3316.9 s (55m17s)**, OVER the 30-min merge budget on the runner's own
ledger row. Contended: the default pytest tier ran beside it for its first 10 minutes. This
handoff added one suite, "a feature opens on its own view", 86 s. Slowest: the annotate pane's
browser check 368 s; the model drawn alone 233; the binding form keeps its width 186; a feature's
form 179; topology http 156; 3D pane follows the selection 150; the right-click menus 150; the map
132; the 3D pane keeps its framing 118; topology file:// 114; the DAG zoom 96; no nav click wedges
the page 91; annotate flyout 89; a feature opens on its own view 86; every study opens in 3D 81.
The two reds (the rail's pane-play check, the right-click menus' early page error) were each green
run alone on the same tree (9/9, 13/13).

## Measurement 2026-12-10 (triage batch merge)

`node scripts/run_viewer_browser_tests.mjs`, main checkout at trunk `3799d3be` (merged `ec3e3f8e`
plus one docs-only issue commit; moved_to `f2350be0`, docs-only), projections rebuilt first:
**54/54 browser checks passed** (1005 sub-checks), runner's row 3480 s, OVER BUDGET by 28m00s
against the 30m00s merge budget; wall 3482 s. Run because the merged tree differs from the last
review's whole-tier tree `6994c14d` outside docs/sessions and docs/issues (by
`docs/SCOPE_end_stop_feature_solver.md` and `docs/prompts/REVIEW_AGENT.md` only). Top 15 suites (s):
the annotate pane's browser check 380; the right-click menus 276; the model drawn alone 243;
the binding form keeps its width 189; a feature's form 187; topology http 153; 3D pane follows
the selection 150; the map 142; topology file:// 118; the 3D pane keeps its framing 116;
the DAG zoom 96; a feature opens on its own view 93; no nav click wedges the page 93;
a saved folder the browser never answers about 90; every study opens in 3D 87.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261210_triage_sweep.md)

## 2026-12-10 — review of a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form

Whole tier, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv1210m`
(merged tree `e623ee5f`): 54/54 green, 3399 s on the runner's own ledger row against the 1800 s budget.
The default pytest tier shared the box for its first ~8 minutes. (found_by for this entry:
docs/sessions/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md)

## 2026-12-10 — a_feature_shows_its_own_citation_or_none (review, post-merge)

3448 s against the 1800 s merge budget (the runner's own ledger row, sha `e2e7b3c1`,
tree `8053d1bb`), from the review worktree:
`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/own1210`
— 50/54 suites; the four red were annotate-pane suites (the scene pane over HTTP's
chevron check, a saved folder the browser never answers about, the right-click menus,
the tree holds still), each re-run alone in the review report. (found_by for this entry:
docs/sessions/active/HANDOFF_20261210_a_feature_shows_its_own_citation_or_none.md)

## Addendum 2026-12-11 (review of the_display_buttons_act_and_the_active_path_is_one_heavy_line)

`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/db1210`, review worktree, tree `1e34e349`: 3449 s (57m29s) of run alone (`slot_wait_s` 0), over the 30-min merge budget by 27m29s; 54/55 suites (the right-click menus aborted mid-run on a null `getBoundingClientRect` and were 13/13 alone in 272 s). The default pytest tier ran concurrently for the first ~10 min. This handoff adds one suite (97 s). The runner's top 15:

```
   3448.8s 1001 checks  TOTAL running
    353.8s    1 checks  the annotate pane's browser check (the mock passes of apps/annotate/run_browser_check.mjs)
    241.6s   25 checks  the model drawn alone (the end-stop model's parts only, one light on the tree, the grid, the map and the scene)
    191.8s    7 checks  the binding form keeps its width, the view stays put and one instance glows (a drag in each state, the camera with the option off and on, the lit occurrences on hover)
    186.0s   14 checks  a feature's form (two shoulders, a pattern from one hole, a face out, X, an unchanged tick, Next, sibling proposals)
    160.5s  158 checks  topology http
    157.9s   32 checks  3D pane follows the selection (sweep, bind, reload, hover)
    149.6s    1 checks  the right-click menus (a row's, a face's: in and out of the set, Bind to, isolate and show, Esc, a right-drag, the tree's accept against the form's tick)
    139.0s   32 checks  the map (the counts on both models, the one selection on four surfaces, the view)
    116.9s    7 checks  the 3D pane keeps its framing, scope and width (a middle-click orbit point, the reset, a width change, isolate off, the grid in the window)
    115.9s   16 checks  no nav click wedges the page
    111.8s  106 checks  topology file://
     97.3s    8 checks  a study's route and the toolbar's buttons (v2's studies: one heavy path, one dim level, Unused, the assembly shortcuts, Fit and the rest of the bar)
     95.4s   35 checks  the DAG zoom, Fit and the grid header
     94.3s    4 checks  a feature opens on its own view (Snap, Save view and Suggested view, the eased move and a press stopping it, Next under Bound)
     86.2s   11 checks  every study opens in 3D showing only its parts
```
## 2026-12-10 — every_feature_and_edge_is_on_a_hit_list, review (post-merge)

4025 s against the 1800 s merge budget. The runner wrote its own ledger row
(tree `5a63628a`). Command: `node scripts/run_viewer_browser_tests.mjs --repo
C:/workspace/tolstack/data/scratch/hl1210`. Result: 53/55. The reds are "a
feature's form" (0/2, 618 s; 14/14 when run alone) and "annotate rail holds
still" (aborted; the deferred pause/play timing class). Slowest suites:
- 618 s: a feature's form (a stall, red)
- 347 s: the annotate pane's browser check
- 265 s: the right-click menus
- 237 s: the model drawn alone
- 210 s: topology file://
- 193 s: the binding form keeps its width
- 179 s: topology http
- 142 s: 3D pane follows the selection

This handoff's own suite took 20 s.
(found_by for this entry: docs/sessions/HANDOFF_20261210_every_feature_and_edge_is_on_a_hit_list.md)

## Measurement 2026-12-11 -- review round 2 of `view_defaults_sit_outside_the_binding_menu_and_overrides_inside`

4209 s for the whole tier (budget 1800 s), tree `c7c65b23`, 54/56 suites,
`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`.
The runner wrote its own ledger row. Two `--only` baselines from this review
queued on the slot during the last part of the run. The slowest suites:
- 619 s: a feature's form. It timed out waiting for 19 pencils that never
  drew, then failed. Run alone it took 194 s.
- 358 s: the annotate pane's browser check
- 269 s: the right-click menus
- 237 s: the model drawn alone
- 197 s: the binding form keeps its width
(found_by for this entry: docs/sessions/active/HANDOFF_20261210_view_defaults_sit_outside_the_binding_menu_and_overrides_inside.md)

## 2026-12-11 — view_defaults_sit_outside_the_binding_menu_and_overrides_inside, review round 3

4189 s for the whole tier (budget 1800 s), tree `c397946c`, 55/56 suites,
`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv1211`
(a scratch root built from this tree). The runner wrote its own ledger row,
with a slot wait of 0 s. The slowest suites:
- 619 s: a feature's form. It was red again (0/2, 0 pencils, `TypeError
  … reading 'length'`), the same whole-tier-only failure seen in earlier
  reviews.
- 359 s: the annotate pane's browser check
- 271 s: the right-click menus
- 240 s: the model drawn alone
- 194 s: the binding form keeps its width
(found_by for this entry: docs/sessions/active/HANDOFF_20261210_view_defaults_sit_outside_the_binding_menu_and_overrides_inside.md)

## 2026-12-11 22:31 UTC: the batch merge, 5453 s, 50/56 (red only under load)

Run in the main checkout after the batch merge (`1ded5813` -> `2d4d22f8`) and
the actuator rebuild: `node scripts/run_viewer_browser_tests.mjs`. 5453 s
against an 1800 s budget, tree `0a3bcfb9` at sha `44de27c6` (trunk moved
during the run, docs only, to `791d8bb7`). The slot wait was 1 s, but the box
was busy: tactical sessions the chain had just launched were running at the
same time, and suites ran 2-3x their usual time (topology http 547 s against
about 167 s, 3D pane follows the selection 416 s against about 160 s).

The run ended **50/56**. Every failure was a timeout or an ordering miss, and
every failed suite passed when re-run alone right afterwards with
`--only`:
- suite file:// (`page.goto` 30 s timeout): 1/1 alone
- served mode (`waitForSelector` 15 s timeout, aborted): 15/15 alone, 39 s
- annotate flyout (`waitForSelector` 20 s timeout, aborted at 29): 37/37 alone, 102 s
- 3D pane follows the selection (29/32, three [real] sweep-to-bind checks): 32/32 alone, 160 s
- the map (`waitForSelector` 20 s timeout, aborted at 0): 32/32 alone, 141 s
- the tree holds still (1/5): 5/5 alone, 78 s

"a feature's form", which was red in the last two review runs, passed this
time. The whole-tier red is the load-sensitivity class this issue already
records, not a defect in the merged code.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261211_triage_sweep.md)

## Measurement 2026-12-11 (review of an_accepted_twin_stays_on_the_design_mesh)

Whole tier, `node scripts/run_viewer_browser_tests.mjs --repo <scratch root>` on tree `138f1526`
(`2e34bcf9`): 3528 s for 56 suites / 1022 checks, 55/56 (the right-click menus, a page error;
13/13 alone). Over the 30-minute budget by about 29 minutes. Run alone; the runner's own ledger row.
(found_by for this entry: docs/sessions/active/HANDOFF_20261211_an_accepted_twin_stays_on_the_design_mesh.md)

## Measurement 2026-12-12 (review of four_open_rows_close_on_what_is_already_in_hand)

Whole tier, `node scripts/run_viewer_browser_tests.mjs --repo <scratch root>` on tree `dd87707a`
(`92ce30df`): 3801 s for 56 suites / 1034 checks, 55/56. The red suite was "3D pane follows the
selection", 29/32; it passed 32/32 `--only` later on the same tree (filed as
`ISSUE_20261212_selecting_the_chain_study_in_the_nav_stays_in_sweep_mode_twice_then_passes.md`).
Over the 30-minute budget by about 33 minutes. Slot wait 0 s; the runner's own ledger row.
(found_by for this entry: docs/sessions/active/HANDOFF_20261211_four_open_rows_close_on_what_is_already_in_hand.md)

## Measurement 2026-12-11 (the_pitch_plate_is_worked_down_the_hit_list, review)

Whole tier, `node scripts/run_viewer_browser_tests.mjs --repo <scratch root>` at `c1332141`
(tree `06986205`): 3760 s for 56 suites / 1042 checks, 56/56. Over the 30-minute budget by about
33 minutes. Slot wait 0 s; the runner's own ledger row. The slowest suites are in that row's
`suites` field.
(found_by for this entry: docs/sessions/active/HANDOFF_20261211_the_pitch_plate_is_worked_down_the_hit_list.md)

## 2026-12-12 — the_last_three_bodies_are_worked_down_the_hit_list (review)

Whole tier, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/lt1212/after`
at `cc52fb9c` (tree `ccb612cf`): 3837 s, 55/56 (the known "3D pane follows the
selection" flake, 32/32 alone right after). About 34 minutes over the
30-minute budget. Slot wait 1 s. The runner wrote its own ledger row. Slowest:
the annotate pane's browser check 365 s, the right-click menus 259 s, the model
drawn alone 233 s, 3D pane follows the selection 210 s, the binding form 194 s.

## 2026-12-13 — v1_is_worked_down_the_hit_list (review)

Whole tier, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_v1hl`
at `f0fb38f2` (tree `c705d654`): 3944 s, 54/56 (the two reds are integration's,
`ISSUE_20261213_two_real_browser_checks_red_on_integration_since_the_blades_axial_chain_landed.md`).
About 36 minutes over the 30-minute budget. Slot wait 0 s. The runner wrote its own
ledger row. Slowest: the annotate pane's browser check 349 s, the right-click menus
281 s, the model drawn alone 253 s, the binding form 206 s, a feature opens on its own
view 191 s.

## 2026-12-13 review measurement (`a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`)

Whole tier, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/gapv`,
merged tree `d23e6ad3` (tree `1a503671`): 4132 s, 54/56 (the two known integration
reds), slot wait 0. The runner wrote its own `merge` ledger row.

## 2026-12-14: the batch merge, 4154 s, 54/56 (the two known blade-chain reds)

Run in the main checkout after the batch merge (`88ceea99` -> `338cf1d3`, then `80590bf5`) and a
clean actuator rebuild (every stamp `dirty=False behind_trunk=0`):
`node scripts/run_viewer_browser_tests.mjs`, sha `80590bf5`. 4151 s for 56 suites / 1046 checks,
against the 1800 s budget: over by about 39 minutes. Run alone after the witness gate. The two reds
are `ISSUE_20261213_two_real_browser_checks_red_on_integration_since_the_blades_axial_chain_landed.md`'s
(the map 31/32, the study's one sheet 10/11), now on trunk and staged for a fix as
`the_blade_chains_new_v2_rows_turn_three_real_checks_red`. No load-timeout reds this time. The
runner wrote its own ledger row.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261214_triage_sweep.md)
