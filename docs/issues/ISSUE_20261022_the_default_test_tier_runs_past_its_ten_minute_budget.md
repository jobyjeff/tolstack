---
type: chore
priority: med
status: deferred
area: tests
reporter: agent
class: suite_over_budget
found_by: dispatch/docs/sessions/lessons/LESSONS_20261022_triage_sweep.md
resolution: woke 2026-11-21 -- date trigger passed; re-triaged (triage 2026-11-21): med beyond tolstack's budget of 3 (spent this sweep); deferred to 2026-12-05 | triage 2026-10-22 (second sweep): med beyond this sweep's BUDGET=3 for tolstack (3 staged); deferred 14 days (the class has no program) | woke 2026-11-05 -- date trigger passed; re-triage | resolved 2026-11-05 (triage): the 11-05 batch-merge candidate ran the default tier in 503 s (1724 passed), recorded inside the 10-min budget; reopen on the next over-budget record | deferred 2026-11-06 (triage) -- med beyond tolstack's budget of 3 (two highs and one class-scoped handoff staged); 14 days | woke 2026-12-08 -- date trigger passed; re-triaged (triage 2026-12-08): med beyond tolstack's budget of 3 (spent: tree_holds_still, clocking bolts, fixture drift); deferred to 2026-12-22
defer_until: 2026-12-22
---

# The default pytest tier runs 12 minutes against a 10-minute budget

Measured at the 2026-10-22 second-sweep batch merge, on the merge candidate
(trunk after merge `ceac363`). Recorded with `suite-time record`: **729 s, OVER
BUDGET by 2m09s**. Result: 3 failed (load-only browser-runner cases, routed
to `the_kill_witness_fix_is_ported_from_drawing_checker`), 1559 passed, 1
skipped. drawing-checker's candidate was loading the workstation during part of
the run.

```
C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q --durations=15 -p no:cacheprovider
```

Top of `--durations=15` (as reported):

| s | test |
|---:|---|
| 201 | `tests/test_mutation_witness_shadow_concurrency.py::test_two_concurrent_runs…` |
| 153 | `tests/test_feature_geometry.py::test_real_both_readers_classify…` |
| 39 / 28 / 22 | `tests/test_browser_runner.py` throw / exit / signal cases |
| 34 | `tests/test_mutation_witness_shadow_concurrency.py::test_two_different_repo_roots…` |
| 31 | `tests/test_mutation_witnesses.py` (setup) |
| 26 | `tests/test_annotate_js_suite.py` |
| 20 | `tests/test_topology_projection.py::test_installing_a_mesh…` |

The two shadow-concurrency tests (235 s together) are the obvious first
candidates for a merge-only tier.

## Measurement 2026-10-23 (an_export_lists_every_run_that_consumed_it)

941 s (15m41s) serial, `venv-win/Scripts/python.exe -m pytest -q` in a worktree (no xdist in the venv; the box was loaded). Top of `--durations`: test_browser_runner[throw-True] 231 s, test_mutation_witness_shadow_concurrency two-concurrent-runs 118 s, test_browser_runner[exit-False] 111 s, test_feature_geometry real-readers 107 s, test_annotate_js_suite 57 s, test_mutation_witnesses setup 39 s, test_browser_runner[signal-True] 37 s, shadow_concurrency two-roots 28 s.

## Measurement 2026-10-27 (the_model_is_drawn_in_the_scene, review)

968 s (16m08s) serial, `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rfs` in the review worktree, post-merge: `1 failed, 1592 passed, 1 skipped, 2 deselected` (the failure is the documented worktree-only `test_viewer_js_suite`). Over by 6m08s. The same command on the same tree took 366 s in the tactical's run that morning, so most of the spread is box load (a mutation-witness run had just released the browser slot). Neither run had xdist (still absent from the venv), so neither is at the `-n 16` the budget is defined against. `--durations` was not captured.

## Measurement 2026-10-28 (triage batch merge)

615 s (10m15s), `PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` in the batch-merge candidate worktree (`28c6f783`, inputs bridged, projections rebuilt in the candidate): `1 failed, 1590 passed, 1 skipped, 2 deselected`. `suite-time record`: OVER BUDGET by 0m15s. Run without `--durations`; the pareto above still stands. The one failure is not a worktree artifact. See `ISSUE_20261028_the_default_tier_is_red_on_every_fresh_projection_because_a_named_real_skip_trips_the_skip_guard.md`.

## Measurement 2026-10-28 (review, the_scene_pane_is_one_flyout_that_reads_over_http)

669 s (11m09s), serial, `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`, in the review worktree after the merge: `1 failed, 1593 passed, 1 skipped, 2 deselected`. The one failure is the worktree-only `test_viewer_js_suite`; its tier passed 598/598 through `--repo`. `suite-time record`: OVER BUDGET by 1m09s. The run overlapped a `--changed-since` mutation-witness run that held the browser slot, so the `browser_slot` tests queued behind it. The tactical's run of the same branch alone took 307 s. Still no xdist in the venv, and `--durations` was not captured.

## Measurement 2026-10-29 (triage batch merge)

616 s (10m16s) wall, 614.97 s pytest, serial, `PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q --durations=15 -p no:cacheprovider` in the batch-merge candidate worktree (`8a2ae880`, inputs bridged, projections rebuilt in the candidate): `1 failed, 1654 passed, 1 skipped, 2 deselected`. `suite-time record`: OVER BUDGET by 0m16s. The failure is `ISSUE_20261029_a_data_conditional_pair_of_real_guards_reads_as_declared_but_not_run.md`, not a timing matter. Top of `--durations`: test_browser_runner[signal-False] setup 128 s (browser-slot queue) + call 24 s, test_feature_geometry real-readers 83 s, test_annotate_js_suite 51 s, shadow_concurrency corrupt-lock 45 s, test_mutation_witnesses setup 41 s, shadow_concurrency stale-lock 41 s, test_browser_runner[exit-False] 12 s, closing-the-concatenation-seam 11 s, test_viewer_js_suite 11 s, test_browser_runner[throw-True] 9 s, passing-over-the-skip-arm 8 s, topology column order 8 s.

## Measurement 2026-10-29 (the_wheel_the_column_and_fit_behave)

`venv-win/Scripts/python.exe -m pytest -q` (no -n; the pytest.ini here rejects it) took 19m10s in a worktree while a witness run shared the box; an earlier uncontended run took 8m37s and a later one 5m17s. Contention, not growth.

## Measurement 2026-10-29 (tactical, a_face_is_picked_the_way_cad_picks_it)

602 s (10m02s) pytest, serial, `PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` in the handoff worktree: `2 failed, 1682 passed, 1 skipped, 2 deselected`. `suite-time record`: OVER BUDGET by 0m02s. The failures are the worktree-only `test_viewer_js_suite` (its `[real]` tier has no projection here) and `test_browser_runner[throw-True]`, which passed on a rerun (`ISSUE_20261022_the_browser_runner_kill_witness_reddens_under_load_here_as_it_did_in_drawing_checker.md`). `-n 16 --dist loadfile` is not available (no xdist in the venv); `--durations` was not captured.

## Measurement 2026-10-29 (review, viewer_browser_checks_wait_on_settled_state)

900 s, but concurrent with an 8 min witness run and the browser slot (tactical measured 473 s alone). Contended, not a regression.

## Measurement 2026-10-29 (review, a_face_is_picked_the_way_cad_picks_it)

334 s pytest, serial, `PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider --durations=15` in the review worktree on the merged tree: `1 failed, 1685 passed, 1 skipped, 2 deselected` (the worktree-only `test_viewer_js_suite` skip). `suite-time record`: inside budget.

## Addendum 2026-11-02 (the_all_topology_leader_test_counts_its_views_by_kind)

Measured 601 s (budget 600 s, over by 1 s) for plain `pytest -q` in a worktree, single-process: this venv has no xdist, so `-n 16 --dist loadfile` is rejected as an unrecognised argument.

## Addendum 2026-11-03 (coaxial_ends_share_one_3d_node)

Measured 1192 s against a 600 s budget, so 9m52s over. Command: plain
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`, run in a
worktree, single-process (still no xdist). Result: `1 failed, 1687 passed,
1 skipped, 2 deselected`, and the one failure is the worktree-only
`test_viewer_js_suite`. The box was not idle: this session's own browser runs
had just finished, and other agents were live. So treat the doubling over
11-02 as contention until a quiet re-measure says otherwise. I took no
`--durations` this run.

## Addendum 2026-11-03 (review of the_slide_joint_is_the_mounts_bushings_against_the_piston_body)

Measured 1289 s (budget 600 s, over by 11m29s) for
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`
in the review worktree on the merged tree, single-process (no xdist). Result:
`2 failed, 1699 passed, 1 skipped, 2 deselected`. Both reds are checkout-dependent:
`test_viewer_js_suite` and the contact-suggestions `[real]` pairing. The tactical
run of the same tree, a few hours earlier, took 6 m 14 s. That suggests contention
on the box rather than suite growth: about 14 python processes were live
when it finished. Run without `--durations`, so this addendum has no pareto.

## 2026-11-03 measurement (the_dag_holds_still_and_the_filter_bar_stays_put)

`venv-win/Scripts/python.exe -m pytest -q` in a worktree, single process (this
venv has no xdist, so `-n 16` was unrecognised): 1477 s, 1685 passed, 3 failed,
1 skipped, 2 deselected -- over budget by 14m37s. The 3 reds were this branch's
own (inventory rows, two re-anchored specs; fixed after) plus
`test_viewer_js_suite` red in a worktree by design.

## Addendum 2026-11-04 (review of the_dag_holds_still_and_the_filter_bar_stays_put)

Measured 761 s (budget 600 s, over by 2m41s) for
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider --durations=10`
in the review worktree on the merged tree, single-process (no xdist), sharing the
box with other reviews' browser runs. Result: `2 failed, 1699 passed, 1 skipped,
2 deselected` (the two checkout-dependent reds). Slowest call 10.6 s, so no
single test is the pareto; the time is the count.

## Addendum 2026-11-03 (a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there)

Measured 784 s (budget 600 s, over by 3m04s), serial, `PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rfs -p no:cacheprovider` in the handoff worktree, while two other agents held the browser slot and ran their own tiers on the box: `2 failed, 1686 passed, 1 skipped, 2 deselected` (the worktree-only `test_viewer_js_suite` red, and one witness anchor since re-anchored). No `--durations` was taken on this run. This handoff added no Python test.

## Addendum 2026-11-03 (review of a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there)

Measured 3963 s (budget 600 s, over by 56m03s), serial (no xdist), with
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rf`
in the review worktree on the merged tree. Result: `2 failed, 1699 passed, 1 skipped, 2 deselected`.
Both reds depend on the checkout: `test_viewer_js_suite`, and the contact-suggestions
`[real]` pairing. This run shared the box with this review's own browser tier
and its mutation-witness gate, both of them under the browser slot, so most
of the hour is contention and not suite growth. The suite prints no
contention header lines. No `--durations` was taken.

## Addendum 2026-11-05 (stack_wording_drops_filler_and_the_hover_says_the_same_thing)

Default tier, worktree, plain `pytest -q` (the venv has no xdist, so `-n 16` is not available there): 737 s (12m17s), 1728 passed, 2 failed (provenance row, fixed; viewer JS suite red by design in a worktree), over budget by 2m17s.

## Reopened 2026-11-05 (the_grid_fits_the_screen_and_its_brackets_say_what_nests_in_what)

One record over budget: **4033 s (67 min)** against 10 min, `OVER BUDGET by
57m13s`. Command:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`,
run single-process in the worktree (`-n 16 --dist loadfile` is refused here:
no xdist). Result: 1721 passed, 7 failed, 1 skipped.

This is almost certainly queueing, not test cost. The output sat at 23 dots
for most of the hour while four agents' browser runs, mine among them, held
the machine's one browser slot. The pytest tests that start Chrome ask for
the `browser_slot` fixture and wait their turn, and the wall clock counts the
wait. The same morning's batch-merge candidate measured 503 s. I did not pass
`--durations=15`, so I have no per-test pareto for this run. The class matches
`ISSUE_20261029_a_witness_gate_recorded_over_budget_counts_its_browser_slot_queue.md`
(the witness gate): a recorded wall time that includes the slot queue cannot
tell a slow suite from a busy machine.


Same branch, re-run 2026-11-06 with the browser slot free: 407 s,
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`
in the handoff worktree: `1 failed, 1727 passed, 1 skipped, 2 deselected`.
`suite-time record`: inside budget. The failure is the worktree-only
`test_viewer_js_suite` (its tier passed 637/637 through `--repo`). So the 4033 s
above was the slot queue, not the suite.

## Addendum 2026-11-06 (triage sweep batch merge, `found_by: dispatch/docs/sessions/lessons/LESSONS_20261106_triage_sweep.md`)

Merge candidate at `405bad81` (integration tip, fast-forward of master
`66159c33`), run in the throwaway worktree `C:\workspace\tolstack-batchmerge`
with bridged inputs and a freshly rebuilt candidate projection:

- **Measured:** 638 s (10m38s) against the 10-min default budget,
  `suite-time record`: `OVER BUDGET by 0m38s`. pytest's own figure: 636.95 s.
- **Command:** `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q --durations=15`
  (cwd = candidate worktree; single process, venv has no xdist).
- **Result:** 1738 passed, 1 skipped, 2 deselected. The one skip is
  `tests/test_fit_bound_features.py:424` (the 2026-10-01 pitch-link bearing
  re-extraction is not installed), a data-state skip.
- **Contention:** for its first ~60 s the viewer and annotate node tiers
  (`node apps/viewer/run_tests.cjs`, `node apps/annotate/run_tests.cjs`) ran
  beside it in the same worktree. No browser runner of this sweep was
  running, but other agents' sessions may have been. Compared with 11-05's
  503 s for 1724 tests, the suite gained 14 tests and about 135 s.
- **Top 15 (`--durations=15`):**

  | s | phase | test |
  | ---: | --- | --- |
  | 119.96 | call | tests/test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same |
  | 75.08 | call | tests/test_mutation_witness_shadow_concurrency.py::test_a_stale_lock_pid_dead_is_cleared_with_a_message |
  | 71.13 | setup | tests/test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist |
  | 61.92 | call | tests/test_mutation_witness_shadow_concurrency.py::test_a_corrupt_lock_file_is_cleared_and_reported_as_corrupt_not_as_stale |
  | 33.08 | call | tests/test_annotate_js_suite.py::test_annotate_js_suite_is_green |
  | 28.76 | call | tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green |
  | 21.67 | call | tests/test_mutation_witnesses.py::test_closing_the_concatenation_seam_is_load_bearing |
  | 16.31 | call | tests/test_mutation_witnesses.py::test_passing_over_the_skip_arm_is_load_bearing |
  | 10.32 | call | tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[signal-False] |
  | 10.17 | call | tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[exit-False] |
  | 7.51 | call | tests/test_topology_projection.py::test_the_column_order_never_makes_a_topology_cross_itself_more |
  | 7.39 | setup | tests/test_topology_projection.py::test_the_l1_topology_is_a_ring_and_draws_as_two_rails |
  | 7.12 | call | tests/test_topology_projection.py::test_a_topology_with_no_bodies_walks_exactly_as_before |
  | 6.99 | call | tests/test_topology_projection.py::test_the_rotor_fasteners_close_links_are_not_a_column_order_problem |
  | 6.06 | call | tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[throw-True] |

  The top four tests (feature-geometry real-mesh classification and the two
  mutation-witness lock-recovery tests) take about 328 s, roughly half the
  tier.

Two later issues in the same class are still open and measure the same tier:
`ISSUE_20261105_the_default_test_tier_ran_18_minutes_on_a_worktree.md` and
`ISSUE_20261105_the_default_tier_ran_12_minutes_beside_the_browser_tier.md`.
Triage should fold them into this one, per the one-issue-per-repo-per-tier rule.

## Addendum 2026-11-08 (review of model_v2_is_the_end_stop_linkage_in_five_bodies_and_the_nav_switches_models)
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs` (serial), review worktree with candidate inputs bridged and projections rebuilt from the merge sha: **2161 s (36m01s)**, 1869 passed, 1 skipped, recorded `OVER BUDGET by 26m01s`. **Contended, so this is not a clean measurement:** `run_mutation_witness_tests.mjs --changed-since integration` (29m44s, browser entries under the slot) ran beside it the whole time. The same tree ran 553 s alone on the tactical branch (its lesson's rework record). No `--durations` taken; evidence for "contention, not suite growth".

## Measurement 2026-11-11, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261111_triage_sweep.md)

`PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q --durations=15` (serial), cwd = the merge-candidate worktree at `6a165ddc` (inputs bridged, projections rebuilt there first), nothing else running: **1928 passed, 1 skipped, 2 deselected in 605.28 s; wall 606 s**, recorded `OVER BUDGET by 0m06s`. Uncontended. The 11-10 sweep measured 588 s on the same tier, so it sits right at the line. Top of `--durations=15`:

```
118.51s call  tests/test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same
 75.33s call  tests/test_mutation_witness_shadow_concurrency.py::test_a_stale_lock_pid_dead_is_cleared_with_a_message
 67.06s call  tests/test_mutation_witness_shadow_concurrency.py::test_a_corrupt_lock_file_is_cleared_and_reported_as_corrupt_not_as_stale
 61.38s setup tests/test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist
 41.74s call  tests/test_annotate_js_suite.py::test_annotate_js_suite_is_green
 22.63s call  tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green
 19.98s call  tests/test_mutation_witnesses.py::test_closing_the_concatenation_seam_is_load_bearing
 16.61s call  tests/test_mutation_witnesses.py::test_passing_over_the_skip_arm_is_load_bearing
 11.71s call  tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[signal-False]
 11.58s call  tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[exit-False]
```

## Measurement 2026-11-15, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261115_triage_sweep.md)

`PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider --durations=15` (serial), cwd = the merge-candidate worktree at `a80afedd` (inputs bridged, projections rebuilt there first), nothing else running: **1987 passed, 1 skipped, 2 deselected in 633.67 s; wall 635 s**, recorded `OVER BUDGET by 0m35s`. Uncontended. Up from 606 s on 11-11 (+59 tests). The same tree's tactical/review runs on 11-15 recorded 463 s / 480 s, so the merge-candidate figure runs ~150 s above a branch's. Top of `--durations=15`:

```
108.97s call  tests/test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same
 74.59s call  tests/test_mutation_witness_shadow_concurrency.py::test_a_stale_lock_pid_dead_is_cleared_with_a_message
 73.90s call  tests/test_mutation_witness_shadow_concurrency.py::test_a_corrupt_lock_file_is_cleared_and_reported_as_corrupt_not_as_stale
 68.84s setup tests/test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist
 41.44s call  tests/test_annotate_js_suite.py::test_annotate_js_suite_is_green
 24.40s call  tests/test_mutation_witnesses.py::test_closing_the_concatenation_seam_is_load_bearing
 20.10s call  tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green
 17.72s call  tests/test_mutation_witnesses.py::test_passing_over_the_skip_arm_is_load_bearing
 12.28s call  tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[signal-False]
 10.96s call  tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[exit-False]
  7.11s call  tests/test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[throw-True]
  6.66s call  tests/test_topology_projection.py::test_the_column_order_never_makes_a_topology_cross_itself_more
  6.44s call  tests/test_topology_projection.py::test_the_rotor_fasteners_close_links_are_not_a_column_order_problem
  6.31s call  tests/test_topology_projection.py::test_a_topology_with_no_bodies_walks_exactly_as_before
  5.94s setup tests/test_topology_projection.py::test_the_l1_topology_is_a_ring_and_draws_as_two_rails
```

## 2026-11-19 measurement (tactical, the_map_pin_hover_lights_its_bound_face_in_the_scene)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`, from a worktree,
single process (the venv has no pytest-xdist, so `-n 16 --dist loadfile` is refused):
653.7 s (`1 failed, 2372 passed, 1 skipped, 4 deselected`, the one failure being the
worktree-only `test_viewer_js_suite`), recorded `OVER BUDGET by 0m54s`. Run without
`--durations`, so it has no pareto. The 10-22 top 15 above is still the nearest one.
The box was busy with other agents during the run: the same session's browser
loads swung from 1 s to 25 s per mesh.

## Measurement, 2026-11-21 (triage batch merge, `dispatch/docs/sessions/lessons/LESSONS_20261121_triage_sweep.md`)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`, merge candidate
`6564fa00` (cwd the candidate worktree, every declared input bridged,
projections rebuilt), single process: **1046 s** (`4 failed, 2583 passed, 1
skipped, 4 deselected in 1044.52s`); `suite-time record` answered `OVER BUDGET by
7m26s` against 600 s. An earlier run of the same command was 859 s. At least
3 x 180 s of it is three tests waiting out their subprocess timeout on
`node apps/viewer/run_tests.cjs` (278 s on this tree vs 19 s before the merge):
`ISSUE_20261121_the_viewer_node_suite_runs_278_seconds_and_the_default_tier_times_it_out_at_180.md`.
No `--durations=15` was taken; the pareto after that fix is the next measurement
to take. The box was shared with other sweep workers' suites.

## Measurement 2026-11-22 -- a_body_row_in_the_nav_takes_a_resting_hover_every_time

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`, worktree,
single process (`-n` is not installed in this venv: `unrecognized arguments:
-n --dist`): **602 s** (pytest's own 599.71 s), budget 600 s, `suite-time
record` said `OVER BUDGET by 0m02s`. 2585 passed, 2 failed (the worktree's
`test_viewer_js_suite` and the already-filed export run-log red), 1 skipped.
No `--durations` on this run. The pareto is in the earlier measurements here.

## Measurement 2026-11-30 -- the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`,
worktree, single process (still no `-n` in this venv): **643 s** (pytest's
own 643.23 s), budget 600 s, `suite-time record` said `OVER BUDGET by 0m43s`.
2621 passed, 1 failed (the worktree's `test_viewer_js_suite`), 1 skipped. An
earlier run on this branch the same afternoon took 606 s. That run overlapped
a mutation-witness batch holding the browser slot, and so did this one; the
box was shared. No `--durations` on this run.

## Measurement 2026-12-01 -- triage batch merge (candidate 306607a3)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`,
batch-merge candidate worktree with declared inputs bridged and projections
rebuilt, single process: **618 s** (pytest's own 616.69 s), budget 600 s,
`suite-time record` said `OVER BUDGET by 0m18s`. 2721 passed, 1 skipped, 4
deselected. `node apps/annotate/run_tests.cjs` ran beside it for 60 s of that
window; the box was shared with other sweep workers. No `--durations` on this
run.

## Measurement 2026-12-01 (tactical, the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran)

`venv-win/Scripts/python.exe -m pytest -q --durations=5` from the handoff worktree: 886 s (14m46s),
2730 passed, 1 skipped, 1 failed (`test_viewer_js_suite_is_green`, the documented worktree-only red:
no projection). Run beside this session's own witness run and other agents' browser runs, so the slot
queue is part of it. Top: 216 s `test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same`,
45 s `test_mutation_witnesses.py` setup, 44 s `test_annotate_js_suite_is_green`, 31 s
`test_topology_projection.py::test_installing_a_mesh_flips_exactly_that_parts_fact`, 23 s
`test_mutation_witnesses.py::test_closing_the_concatenation_seam_is_load_bearing`.
One earlier `-x` run (concurrent with the witness run) failed `test_a_runner_that_ends_leaves_no_chrome[throw-True]`;
alone it passed 3/3, so a load flake in a test this change did not touch.

## Addendum 2026-12-01 (tactical, the_answered_folder_suite_sets_its_own_fetch_order)

Default tier in the worktree, serial (`pytest -n` is refused here): 1042 s
(17m22s), 2720 passed / 1 failed / 1 skipped; the one red is the documented
worktree-only `test_viewer_js_suite` (no projections). Over budget by 7m22s.
Not a `--durations` run; no new pareto.

## Addendum 2026-12-03 (review, the_december_2_rulings_are_entered)

Default tier, serial, in a detached scratch checkout of the merge (`c8125bfc`)
with projections rebuilt from it: 701 s (11m41s), 3029 passed / 1 failed / 11
skipped / 4 deselected. `dispatch suite-time record` said OVER BUDGET by 1m41s.
Spelling: `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`.
The one red is the viewer JS suite's fixture drift, already filed. There is no
`--durations` pareto from this run. The session's own browser tier was not yet
running, but other agents may have held the box.

## Addendum 2026-12-03 (review round 2, the_december_2_rulings_are_entered)

675 s, serial, `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`, in the scratch checkout of the round-2 review merge `f456eded`: `1 failed, 3048 passed, 12 skipped, 4 deselected`. `suite-time record` said OVER BUDGET by 1m15s. The one failure is the viewer fixture drift (`test_viewer_js_suite`), which is already filed. No `--durations` was captured. The browser slot was free during the run.

> **Measurement 2026-12-03 (handoff `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`).**
> 633 s against the 600 s budget, OVER by 33 s:
> `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfEs --no-header`
> in the worktree, single process (xdist is not installed), 3104 passed, 2 failed (the two JS
> wrappers' worktree `[real]` skips), 20 skipped. A scratch projection rebuild (the
> contact-suggestions leg) ran on the same box for most of it, so the number is high by an
> unmeasured amount. `--durations` was not collected on this run.

> **Measurement 2026-12-03, review round 2 of the same handoff.** 725 s, OVER by 2m05s, the
> same command at `bd32d1a3`: 3116 passed, 2 failed (the same two worktree `[real]` skips), 20
> skipped. Nothing else of mine was running; other sessions' load on the box is unknown.

> **Measurement 2026-12-03, review round 3 of the same handoff.** 776 s, OVER by 2m56s, the
> same command at `027358c9`: 3117 passed, 2 failed (the two worktree `[real]` skips), 20 skipped.
> Nothing else of mine was running.

> **Measurement 2026-12-03, the review's post-merge run of the same handoff (round 3).** 679 s, OVER
> by 1m19s, the same command at the merged tree `6ca52e67`: 3117 passed, 2 failed (the two worktree
> `[real]` skips), 20 skipped, 4 deselected. The scratch-root build ran beside it.

> **Measurement 2026-12-04, review round 4 of the same handoff.** 690 s, OVER by 1m30s, the
> same command at `6aa369aa`: 3117 passed, 2 failed (the two worktree `[real]` skips), 20 skipped.

> **Measurement 2026-12-04, the review's post-merge run of the same handoff (round 4).** 643 s, OVER
> by 0m43s, the same command at the merged tree `45f2fe75`: 3117 passed, 2 failed (the two worktree
> `[real]` skips), 20 skipped, 4 deselected. The whole browser tier ran beside it.
>
> **Measurement 2026-12-04, review round 5 of the same handoff.** 655 s, OVER by 0m55s,
> `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` at `6e6b9887`: 3117 passed,
> 2 failed (the two worktree `[real]` skips), 20 skipped. Nothing else of mine was running.
>
> **Measurement 2026-12-04, the review's post-merge run of the same handoff (round 5).** 613 s, OVER
> by 0m13s, the same command at the merged tree `fb81fb99`: 3117 passed, 2 failed (the two worktree
> `[real]` skips), 20 skipped, 4 deselected. The root's rebuild ran beside it.

> **Measurement 2026-12-04, review of `the_study_is_composed_from_features_and_a_row_opens`.** 712 s,
> OVER by 1m52s, `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rs`
> in the review worktree at `ba4f2647` (tree `27ebe83f`): 3126 passed, 2 failed (the two worktree JS-suite
> wrappers, `[real]` sub-tiers refusing master-built projections), 20 skipped, 4 deselected. The tactical
> run of the same tree was 585 s; this one ran beside other agents' work. The repo's conftest prints no
> contention header lines.
>
>
> **Measurement 2026-12-04, `the_study_is_composed_from_features_and_a_row_opens` review round 1 rework (tactical).** 658 s, OVER
> by 0m58s: `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider --deselect tests/test_viewer_js_suite.py --deselect tests/test_annotate_js_suite.py -rs`
> in the worktree at `befa5738`: 3126 passed, 21 skipped, 6 deselected. The same command took 585 s on
> this branch three hours earlier; the difference is load, not tests (one `[real]` test added, skipped here). A browser walk ran for two minutes beside it.
>
> **Measurement 2026-12-04, review round 2 of `the_study_is_composed_from_features_and_a_row_opens`.** 695 s,
> OVER by 1m35s, `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rs`
> in the review worktree at the merged tree `e49a6809`: 3126 passed, 2 failed (the two worktree JS-suite
> wrappers), 21 skipped, 4 deselected. Nothing else of mine ran beside it.

## Measurement 2026-12-04 (the walk of the composed study)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`,
single process, in the worktree on `integration` `3194db7b` (docs-only
branch): **2 failed, 3126 passed, 21 skipped, 4 deselected in 658.57 s**,
OVER BUDGET by 0m59s on the ledger. The two failures are the JS-suite
wrappers, red in a worktree by design. Ran while a scratch contact-suggestions
build was finishing on the same box, so some of the minute is contention.

## Measurement 2026-12-04 (review of the walk of the composed study)

Same spelling, single process, in the review worktree at merged tree
`21808e88` (docs-only fast-forward of `3194db7b`): **2 failed, 3126 passed,
21 skipped, 4 deselected in 658.99 s**, OVER BUDGET by 0m59s on the ledger
(`--role review`). The same figure as the tactical's run an hour earlier, so
the minute is the suite rather than contention.

## Measurement 2026-12-04 (triage batch merge, contended)

`PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs --durations=15`,
single process, on the bridged merge candidate `93a6ea28` (projections rebuilt into
it first): **1 failed, 3135 passed, 13 skipped, 4 deselected in 713.15 s** (714 s wall),
OVER BUDGET by 1m54s on the ledger (`--role triage`). **Contended**: five other repos'
merge workers were running at the same time. The one failure is the viewer fixture drift
(`ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`),
not time. Top of `--durations=15`: `test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same`
127.0 s; `test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist`
(setup) 59.9 s; `test_annotate_js_suite_is_green` 42.8 s; `test_closing_the_concatenation_seam_is_load_bearing`
26.2 s; `test_passing_over_the_skip_arm_is_load_bearing` 18.9 s; `test_viewer_js_suite_is_green`
18.7 s; `test_hole_pattern.py::test_real_the_hub_fastener_hole_offers_ten_holes_and_both_readers_agree`
18.7 s. The single face-classification test is now 18% of the tier.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261204_triage_sweep.md)

## Measurement 2026-12-08 (review of a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes)

818 s (13m38s) against the 10-min budget, serial, review worktree:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs --durations=15`
→ 3 failed, 3130 passed, 22 skipped, 4 deselected (two expected worktree JS
reds, one kill-witness timeout, `ISSUE_20261115_the_kill_witness_throw_case_reddens_again_after_its_fix.md`).
The tactical run of the same branch took 600 s. Top of `--durations`: the
timed-out kill witness `[throw-True]` 157 s (its timeout, not its work);
`test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same`
104 s; `test_annotate_js_suite_is_green` 59 s; the
`test_mutation_witnesses.py` scan setup 39 s; the other two kill-witness
cases 26 s and 20 s. Other agents were running on the box.

## Measurement 2026-12-08 (triage batch merge, contended)

`PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs --durations=15`,
single process, on the bridged merge candidate `7920f715` (projections rebuilt into it
first): **3141 passed, 14 skipped, 4 deselected in 640.87 s** (642 s wall), OVER BUDGET
by 0m42s on the ledger (`--role triage`). **Contended**: merge workers for
drawing-checker and forge/wiki/cadbom were running at the same time. Top of
`--durations=15`: `test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same`
114.2 s; `test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist`
(setup) 57.3 s; `test_annotate_js_suite_is_green` 38.9 s;
`test_closing_the_concatenation_seam_is_load_bearing` 23.8 s;
`test_passing_over_the_skip_arm_is_load_bearing` 17.4 s;
`test_hole_pattern.py::test_real_the_hub_fastener_hole_offers_ten_holes_and_both_readers_agree`
17.3 s; `test_viewer_js_suite_is_green` 17.0 s;
`test_topology_projection.py::test_installing_a_mesh_flips_exactly_that_parts_fact` 15.7 s.
The face-classification test is still ~18% of the tier.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261208_triage_sweep.md)

**2026-12-09** (tactical, `the_page_counts_what_the_features_leave_open`):
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`, single process, in the
handoff worktree with its inputs bridged and its projections rebuilt from the branch:
**3148 passed, 15 skipped, 4 deselected in 688.06 s** (690 s wall), OVER BUDGET by 1m30s
on the ledger. **Contended**: the mutation-witness runner (`--only` x4, 2m38s, four fast
suite runs in shadow trees) ran beside it for its first few minutes. Not run with
`--durations`, so no new pareto; the 2026-12-08 entry's is the latest.
(found_by for this entry: docs/sessions/HANDOFF_20261209_the_page_counts_what_the_features_leave_open.md)

## Measurement 2026-12-10 (review of `the_same_faces_on_another_mesh_are_not_a_correction`)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`, review worktree, single process: **730 s** (over by 2m10s), `2 failed, 3161 passed, 23 skipped, 4 deselected`. The two reds are the worktree `[real]` class. It ran **beside the whole browser tier** in the same minutes, so this is a contended figure, not a clean one. The tactical run of the same tree, uncontended, was 498 s. No contention header lines: this repo's conftest does not print them.

## Measurement 2026-12-10 (round 2 of `the_same_faces_on_another_mesh_are_not_a_correction`)

The same spelling, tactical worktree, single process, with no browser run beside it: **618 s**, over by 0m18s. Result: `2 failed, 3161 passed, 23 skipped, 4 deselected`; the two reds are the worktree `[real]` class. The tree now carries integration @ `c67d305d`, 16 tests more than the 498 s run on 12-09. It was not run with `--durations`, so this entry has no pareto.

## Measurement 2026-12-10 (round 3 of `the_same_faces_on_another_mesh_are_not_a_correction`)

Same spelling, tactical worktree, single process, uncontended: **628 s** (over by 0m28s). Result: `2 failed, 3175 passed, 23 skipped, 4 deselected`; the two reds are the worktree `[real]` class. The tree carries integration @ `0c6f1ec0`.

## Measurement 2026-12-10 (review, round 3 of `the_same_faces_on_another_mesh_are_not_a_correction`)

Same spelling, review worktree, single process, with no browser run beside it (the chain ran it before the browser tier): **620 s** (over by 0m20s). Result: `2 failed, 3175 passed, 23 skipped, 4 deselected`; the two reds are the worktree `[real]` class, and both fast tiers were green against the scratch root (633/633, 337/337). The review's figure agrees with the tactical 628 s within 8 s, so the earlier 730 s was contention.

**2026-12-10 measurement** (handoff `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`,
worktree, at `84d40f0c`): `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rs --no-header`,
**2 failed (the JS-suite wrappers, by design in a worktree), 3190 passed, 23 skipped, 4 deselected in
600.01 s** (601 s wall), OVER BUDGET by 0m01s on the ledger. Serial, no other runner beside it. Not run
with `--durations`; the 2026-12-08 entry's pareto is the latest.

**2026-12-10 measurement** (review of `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`,
review worktree, merged tree `5491ba8f`): same spelling, **2 failed (the JS-suite wrappers, by design in a
worktree), 3191 passed, 23 skipped, 4 deselected in 606.09 s** (607 s wall), OVER BUDGET by 0m07s on the
ledger. The whole browser tier ran beside it under the slot for its whole length, so this is a contended
figure. Not run with `--durations`; the 2026-12-08 entry's pareto is the latest.

**2026-12-10 measurement** (handoff `the_walk_reads_the_closing_study`, worktree, at `d4cba3a8`):
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`,
**2 failed (the JS-suite wrappers, by design in a worktree), 3202 passed, 23 skipped, 4 deselected in
616.21 s** (617 s wall), OVER BUDGET by 0m16s on the ledger. Both fast node tiers ran beside it for
their first minute. Not run with `--durations`; the 2026-12-08 entry's pareto is the latest.

## Measurement 2026-12-10 (triage batch merge)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs --durations=15`,
single process, on the bridged merge candidate `2a061be1` (projections rebuilt into it
first): **3212 passed, 15 skipped, 4 deselected in 636.25 s** (638 s wall), OVER BUDGET
by 0m38s on the ledger (`--role triage`). Budget 10m00s. Top of `--durations=15`:
`test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same`
103.6 s; `test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist`
(setup) 56.2 s; `test_annotate_js_suite_is_green` 37.2 s;
`test_closing_the_concatenation_seam_is_load_bearing` 24.3 s;
`test_passing_over_the_skip_arm_is_load_bearing` 18.0 s; `test_viewer_js_suite_is_green` 17.4 s;
`test_hole_pattern.py::test_real_the_hub_fastener_hole_offers_ten_holes_and_both_readers_agree` 16.9 s;
`test_feature_frames.py::test_real_a_record_names_its_body_only_where_the_model_says_which_occurrence` 13.2 s;
`test_feature_frames.py::test_real_every_bound_end_of_the_study_has_a_bound_frame` 12.8 s;
`test_topology_projection.py::test_installing_a_mesh_flips_exactly_that_parts_fact` 12.3 s;
`test_topology_projection.py::test_the_column_order_never_makes_a_topology_cross_itself_more` 9.6 s;
`test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[exit-False]` 8.2 s;
`[signal-False]` 8.1 s; `test_the_rotor_fasteners_close_links_are_not_a_column_order_problem` 6.4 s;
`test_the_l1_topology_is_a_ring_and_draws_as_two_rails` (setup) 6.4 s. The suite has grown
from 3141 to 3212 tests since 2026-12-08 at about the same wall time.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261210_triage_sweep.md)

## Addendum 2026-12-10 (a_ruled_band_waits_on_a_rule_not_a_drawing)

Default tier in a worktree, bare `venv-win/Scripts/python.exe -m pytest -q` (pytest-xdist not installed here, `-n` refused): 13m03s, 3202 passed, 23 skipped, 2 failed (the documented worktree-only js-suite tests). Over the 10-minute budget.

## 2026-12-10 — a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form

675 s against the 600 s budget (over by 1m15s), from the worktree:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
— 1 failed (the worktree node-fs skip wrapper), 3225 passed, 1 skipped. Ledger row recorded.
This branch adds no Python test; two browser suites and the witness runner were
sharing the box for part of the window. (found_by for this entry:
docs/sessions/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md)

## 2026-12-10 — review of a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form

653 s against the 600 s budget (over by 0m53s), post-merge in the review worktree:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
— 2 failed (the two worktree-only js-suite wrappers), 3202 passed, 23 skipped. Ledger row recorded.
The whole browser tier was starting under the slot for part of the window. (found_by for this entry:
docs/sessions/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md)

## 2026-12-10 — every_feature_and_edge_is_on_a_hit_list

630 s against the 600 s budget (over by 0m30s), in the handoff's worktree:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
— 2 failed (the worktree-only viewer js-suite wrapper, and a spec file name of this branch's, renamed and
green since), 3227 passed, 23 skipped. Ledger row recorded. This branch adds `tests/test_model_review.py`
(18 tests, about 2 s). The witness runner and a browser walk held the slot for part of the window.
(found_by for this entry: docs/sessions/HANDOFF_20261210_every_feature_and_edge_is_on_a_hit_list.md)

## 2026-12-10 — every_feature_and_edge_is_on_a_hit_list, review round 2

652 s against the 600 s budget (over by 0m52s), in the handoff's worktree:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
Result: 2 failed, 3228 passed, 23 skipped. Ledger row recorded.
- Both failures are the JS-suite wrappers. The viewer one is the worktree-only
  skip.
- The annotate one is its `[real]` check refusing a projection stamped before
  this round's commit. Rebuilt, `node apps/annotate/run_tests.cjs` read 343/343.

(found_by for this entry: docs/sessions/HANDOFF_20261210_every_feature_and_edge_is_on_a_hit_list.md)

## 2026-12-10 — every_feature_and_edge_is_on_a_hit_list, review (post-merge)

1668 s against the 600 s budget (OVER BUDGET by 17m48s, ledger row recorded),
in the review worktree on merged tree `1c0f73d4`:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
Result: 1 failed, 3225 passed, 23 skipped, 4 errors. **This is not a clean
measurement.** It ran alongside the reviewer's scratch-root build of all eleven
projections, and contact suggestions alone takes about 18 minutes. The 4 errors
are `tests/test_mutation_witnesses.py` setup, where `guard_enumeration.mjs
--executed` hit its 600 s subprocess timeout. Run alone afterwards, that file was
49 passed in 93 s. The failure is the worktree-only viewer JS wrapper. Read the
tactical's 652 s above as this tree's figure.
(found_by for this entry: docs/sessions/HANDOFF_20261210_every_feature_and_edge_is_on_a_hit_list.md)

## 2026-12-10 — a_feature_shows_its_own_citation_or_none (tactical)

604 s against the 600 s budget (over by 0m04s), in the worktree:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`
— 3 failed (the two worktree-only js-suite wrappers, and the enrollment census on a
browser pin this branch updated after the run started), 3201 passed, 23 skipped.
Ledger row recorded. Three `--only` browser suites ran under the slot for most of the
window. This branch adds no Python test. (found_by for this entry:
docs/sessions/active/HANDOFF_20261210_a_feature_shows_its_own_citation_or_none.md)

## 2026-12-10 — a_slice_of_the_model_reads_its_values_from_the_parsed_drawing

675 s against the 600 s budget (over by 1m15s), single process, in the tactical
worktree: `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rf`
— 4 failed (the two worktree-only JS-suite wrappers, plus two this branch then
fixed: a re-pointed witness anchor and three PROVENANCE rows), 3227 passed,
24 skipped. An earlier full run the same session took 709 s. This branch adds
`tests/test_callout_links.py` (~20 s, of which most is five whole-projection
builds over the real topologies). Ledger row recorded.
(found_by for this entry: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md)

## 2026-12-10 (later) — a_slice_of_the_model_reads_its_values_from_the_parsed_drawing, review round 1

666 s against the 600 s budget (over by 1m06s), same spelling, tactical worktree,
nothing else running: 3 failed (the two worktree-only JS-suite wrappers and one
witness anchor this round moved, re-pointed and witnessed after), 3229 passed,
24 skipped. Ledger row recorded.
(found_by for this entry: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md)

## Addendum 2026-12-11 (review of the_display_buttons_act_and_the_active_path_is_one_heavy_line)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`,
review worktree, post-merge: 616 s, over the 10-min budget by 16 s -- 2 failed (the two
worktree-only JS-suite wrappers), 3202 passed, 23 skipped. The whole viewer browser tier
ran under the slot for the entire window. The tactical run of the same tree, alone-ish,
was 595 s. No `--durations` taken. This branch adds no Python test.
## Measurement 2026-12-10 (the_first_body_is_worked_down_the_hit_list)

618 s (over by 18 s), single process, in the worktree at `d8fd4f18`:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`,
1 failed (the documented worktree skip of the node-fs tier), 3229 passed,
23 skipped. An earlier run of the same session, at `9a33a955`, took 616 s.

## Measurement 2026-12-10 (review of the_first_body_is_worked_down_the_hit_list)

625 s (over by 25 s), single process, in the review worktree at `ec9316de`
(post-merge, a fast-forward of the branch above):
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`,
1 failed (the documented worktree skip of the node-fs tier), 3229 passed,
23 skipped, 4 deselected. Nothing else ran alongside it. Ledger row recorded.
(found_by for this entry:
docs/sessions/active/HANDOFF_20261210_the_first_body_is_worked_down_the_hit_list.md)

## Measurement 2026-12-10 -- handoff `view_defaults_sit_outside_the_binding_menu_and_overrides_inside`

629 s (budget 600 s, over by 29 s), serial (the venv has no xdist), in the
worktree, nothing else of this session running:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
-> 1 failed (the worktree's known `test_viewer_js_suite` skip-is-red), 3229
passed, 23 skipped, 4 deselected. Recorded with `dispatch suite-time record`.
No `--durations` pareto was taken on this run.

## Measurement 2026-12-11 -- the same handoff's review round

637 s (over by 37 s), the same spelling, serial, in the worktree: 1 failed (the
worktree's `test_viewer_js_suite`), 3229 passed, 23 skipped, 4 deselected.

## Measurement 2026-12-11 -- the same handoff's review, round 2, post-merge

637 s (over by 37 s), the same spelling, serial, in the review worktree:
1 failed (the worktree's `test_viewer_js_suite`), 3229 passed, 23 skipped,
4 deselected. Ledger row recorded.

## 2026-12-10 (night) — a_slice_of_the_model_reads_its_values_from_the_parsed_drawing, review round 2

650 s against the 600 s budget (over by 50 s), single process, in the review
worktree at `b5521e01` (post-merge of the round-2 branch and integration):
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rf`
— 2 failed (the two worktree-only JS-suite wrappers), 3256 passed, 24 skipped,
4 deselected. Nothing else ran alongside it. Ledger row recorded.
(found_by for this entry: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md)

## 2026-12-11 — view_defaults_sit_outside_the_binding_menu_and_overrides_inside, review round 3

669 s against the 600 s budget (over by 69 s), single process, in the review
worktree at `ddf78067` (tree `c397946c`, the round-3 branch merged with
integration `25bc8580`):
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
Result: 2 failed (the two worktree-only JS-suite wrappers), 3256 passed,
24 skipped, 4 deselected. Nothing else ran alongside it. Ledger row recorded.
(found_by for this entry: docs/sessions/active/HANDOFF_20261210_view_defaults_sit_outside_the_binding_menu_and_overrides_inside.md)

## 2026-12-11 14:14 UTC: 689 s (over by 1m29s)

The batch 1 reviewer, `batch_1_is_walked_counted_and_the_next_is_staged`, in its
worktree at `aea1aff6` plus a docs-only diff:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`.
Result: 2 failed (the two worktree-only JS-suite wrappers), 3256 passed,
24 skipped, 4 deselected in 689.24 s. Nothing else ran alongside it. Ledger row
recorded.
(found_by for this entry: docs/sessions/active/HANDOFF_20261210_batch_1_is_walked_counted_and_the_next_is_staged.md)

## 2026-12-11 20:06 UTC: the batch-merge candidate, 721 s (over by 2m00s)

Run in the batch-merge candidate worktree (integration `14f7d36a` with master
merged; already up to date), bridged and rebuilt first:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfE`
with `PYTHONIOENCODING=utf-8`. Result: 3267 passed, 15 skipped, 4 deselected
in 719 s (721 s wall). The two fast node tiers ran alongside it for its first
minute. Ledger row recorded at 720 s.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261211_triage_sweep.md)

## 2026-12-11 measurement — a_projection_reads_stale_when_a_linked_drawing_is_re_exported

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`, worktree:
635.7 s (10m36), 3265 passed / 24 skipped / 2 failed (the two worktree-only JS-suite
reds). Over the 600 s budget by 36 s; the box was shared. No `--durations` taken.

## Measurement 2026-12-11 (handoff an_accepted_twin_stays_on_the_design_mesh)

989 s (16m29s) against the 10-minute budget, OVER BUDGET by 6m29s, for
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`,
single process, in a worktree. The run was inflated: for about 7.5 minutes it
overlapped a mutation-witness `--only` run (three annotate mutations) on the
same machine. No `--durations` was taken in this run.

## Measurement 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`, tactical)

The default tier took 1161 s (19m20s), against a 10-minute budget. The command was
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`, run
single-process in the worktree, with no other heavy run on the box.

An earlier run of the same tier that day took 1534 s; the witness runner and a projection build
were running beside it. Neither run passed `--durations`, so there is no top-15 to give.

## Measurement 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`, review round 2, post-merge)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`,
review worktree at `a8744fb2`: 674 s (11m14), 3276 passed / 24 skipped / 2 failed (the two
worktree-only JS-suite wrappers). Over the 600 s budget by 74 s. Run alone, after the scratch build
and before the browser tier; no `--durations` taken. Ledger row recorded.

## 2026-12-11 23:55 UTC: 683 s (over by 1m23s)

`the_small_findings_of_the_batch_1_walk_are_fixed`, in its worktree at `12eb72b1`:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
Result: 5 failed (the worktree-only JS-suite wrapper, plus four reds of this
branch's own, fixed and re-run in the next commit), 3275 passed, 2 skipped,
4 deselected in 683.42 s. Nothing else ran alongside it. Ledger row recorded.
(found_by for this entry: docs/sessions/active/HANDOFF_20261211_the_small_findings_of_the_batch_1_walk_are_fixed.md)
Re-run at `cd99afa2`, the same spelling: 1 failed (the worktree-only JS-suite
wrapper), 3279 passed, 2 skipped, 4 deselected in 638.25 s (over by 38 s).
Ledger row recorded.

## Measurement 2026-12-12 (`the_small_findings_of_the_batch_1_walk_are_fixed`, review, post-merge)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider tests/`,
review worktree at the merge `6ce73469`: 661 s (11m01), 3276 passed / 24 skipped / 4 deselected /
2 failed (the two worktree-only JS-suite wrappers). Over the 600 s budget by 61 s. Its first ~2 min
overlapped a scratch projection build; no `--durations` taken. Ledger row recorded.
(found_by for this entry: docs/sessions/active/HANDOFF_20261211_the_small_findings_of_the_batch_1_walk_are_fixed.md)
## Measurement 2026-12-11 (review of an_accepted_twin_stays_on_the_design_mesh, post-merge)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`, review
worktree at `2e34bcf9`: 677 s (11m17s), 3274 passed / 24 skipped / 4 deselected / 2 failed (the two
worktree-only JS-suite wrappers). OVER BUDGET by 1m17s. Run alone, after the scratch build and
before the browser tier; no `--durations` taken. Ledger row recorded (`--role review`).

## Measurement 2026-12-11 (`four_open_rows_close_on_what_is_already_in_hand`, tactical)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`, run in the
worktree at `fd921153`: 674 s (11m14s), against the 600 s budget, over by 74 s. Result: 3279 passed,
25 skipped, 3 failed (the two worktree-only JS-suite wrappers, plus one note fixed afterwards). It
ran alone: no scratch build or witness run beside it. No `--durations` taken. Ledger row recorded.

## Measurement 2026-12-12 (review of four_open_rows_close_on_what_is_already_in_hand, post-merge)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs`, review
worktree at `92ce30df`: 719 s (11m59s), 3289 passed / 25 skipped / 5 deselected / 2 failed (the two
worktree-only JS-suite wrappers). OVER BUDGET by 1m59s. Run alone, after the scratch build and before
the browser tier; no `--durations` taken. Ledger row recorded (`--role review`).

## Measurement 2026-12-11 (the_pitch_plate_is_worked_down_the_hit_list, tactical)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`, run in the
worktree at `09952531`: 725 s (12m05s), 3285 passed / 25 skipped / 5 deselected / 6 failed (the two
worktree-only JS-suite wrappers, and four pins this branch moved and then updated). OVER BUDGET by
2m05s. Run alone, after the scratch build; no `--durations` taken. Ledger row recorded.

## Measurement 2026-12-11 (the_pitch_plate_is_worked_down_the_hit_list, review)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`, run in the
review worktree at the merge `e85da33f`: 725 s (12m05s), 3289 passed / 25 skipped / 5 deselected /
2 failed (the two worktree-only JS-suite wrappers). OVER BUDGET by 2m05s. Run alone; no
`--durations` taken. Ledger row recorded (`--role review`).

## Measurement 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings, tactical)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`, run in the
worktree at `81b1b380`: 700 s (11m40s), 3293 passed / 26 skipped / 5 deselected / 3 failed (the two
worktree-only JS-suite wrappers, and `test_the_fast_tiers_two_body_projection_is_the_builders_own`,
fixed after the run). OVER BUDGET by 1m40s. An earlier whole run on this branch, at `ff4c7d0d`,
took 707 s. No `--durations` taken; the box was shared with other agents. Ledger row recorded
(`--role tactical`).

## Measurement 2026-12-12 (the_blade_root_is_a_line_through_its_two_bearings, review)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rs`, review
worktree at the merge plus one issue commit (tree `423b2d54`): 736 s (12m16s), 3294 passed /
26 skipped / 5 deselected / 2 failed (the two worktree-only JS-suite wrappers; both suites green
when armed, 645/645 and 346/346). OVER BUDGET by 2m16s. Run alone, after the scratch build ended.
No `--durations` taken. Ledger row recorded (`--role review`).

## 2026-12-12 — the_last_three_bodies_are_worked_down_the_hit_list (tactical)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`
in the worktree at `e16208c1`: **704 s** (11m44s), over the 10-minute budget by
1m44s. 2 failed (the documented worktree JS-suite wrappers), 3295 passed, 26
skipped, 5 deselected. That is about level with the blade root's 700 s
the day before. The diff added one test.

## 2026-12-12 — the_last_three_bodies_are_worked_down_the_hit_list (review)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -rs -p no:cacheprovider`
in the review worktree after the merge (`9bb3db57`): **720 s** (11m58s
reported by pytest), OVER BUDGET by 2m00s. 2 failed (the two worktree-only
JS-suite wrappers; both suites green when armed, 645/645 and 346/346),
3295 passed, 26 skipped, 5 deselected. Ran alone, after the browser tier and
witness gate. No `--durations` taken. Ledger row recorded (`--role review`).

## Measurement 2026-12-12 (four_more_drawings_are_linked_to_their_parsed_callouts)

706 s (11m46s) single process, worktree, over by 1m46s:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -p repoint_log -rfs`
(the plugin re-points one `[real]` log path; `pytest -n` is refused here).
3 failed, 3295 passed, 25 skipped. No `--durations` run; the shape matches the
earlier measurements in this file.

## Measurement 2026-12-12 (the_grid_is_the_checklist, tactical)

780 s (13m00s) single process, worktree, over by 3m00s:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs --durations=15`.
3307 passed, 17 skipped (16 `[real]` frames tests reading the main checkout's
master-built frames, 1 mesh not installed). An identical run just before it took
744 s. Top of `--durations=15`:

| s | test |
|---:|---|
| 129.89 | test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same |
| 60.15 | test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist (setup) |
| 42.03 | test_annotate_js_suite.py::test_annotate_js_suite_is_green |
| 26.65 | test_mutation_witnesses.py::test_closing_the_concatenation_seam_is_load_bearing |
| 21.06 | test_viewer_js_suite.py::test_viewer_js_suite_is_green |
| 20.19 | test_mutation_witnesses.py::test_passing_over_the_skip_arm_is_load_bearing |
| 16.80 | test_hole_pattern.py::test_real_the_hub_fastener_hole_offers_ten_holes_and_both_readers_agree |
| 15.26 | test_feature_frames.py::test_real_a_record_names_its_body_only_where_the_model_says_which_occurrence |
| 14.77 | test_feature_frames.py::test_real_every_bound_end_of_the_study_has_a_bound_frame |
| 13.96 | test_topology_projection.py::test_installing_a_mesh_flips_exactly_that_parts_fact |
| 11.16 | test_callout_links.py::test_a_new_export_changes_the_model_and_lists_what_changed |
| 10.26 | test_topology_projection.py::test_the_column_order_never_makes_a_topology_cross_itself_more |
| 9.60 | test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[exit-False] |
| 9.43 | test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[signal-False] |
| 6.99 | test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[throw-True] |

## Measurement 2026-12-12 (the_grid_is_the_checklist, review)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`
in the review worktree after the merge (`63627a17`): **773 s** (12m52s; pytest
reported 771.95 s), OVER BUDGET by 2m53s. 2 failed (the two worktree-only
JS-suite wrappers; both suites green when armed against a scratch root built
from this tree, 652/652 and 346/346), 3296 passed, 26 skipped, 5 deselected --
the same 3324 tests as the tactical's 3307 + 17, the extra skips being `[real]`
checks refusing the main checkout's projections built from an older tree. Ran
alone, after the browser tier and witness gate. No `--durations` taken. Ledger
row recorded (`--role review`).

## Measurement 2026-12-12 (batch_2_is_walked_counted_and_the_next_is_staged, tactical)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`
in the worktree at `bf96371a` plus docs: 2 failed (the worktree JS-suite
wrappers), 3296 passed, 26 skipped, 5 deselected in **710 s**, single process,
run alone after the walk's build and browser driver had ended. Over budget by
1m50s. No `--durations` taken. Ledger row recorded (`--role tactical`).

## Measurement 2026-12-12 (the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered)

676 s (11m16s) against 600 s, serial, in the worktree at `91a256b0`:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`.
5 failed (the two documented worktree JS-suite reds and three pins this
handoff then moved), 3326 passed, 26 skipped. Ledger row recorded, OVER BUDGET
by 1m16s. No `--durations` run was taken; the pareto from the earlier
measurements here stands.

## Measurement 2026-12-12 (the_pane_answers_a_hover_while_it_opens, tactical)

The run:

- Command: `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs`,
  in the worktree at `a124b7e8`.
- The scratch root's `projections/viewer` and `projections/feature-identity`
  were junctioned in, so both JS-suite wrappers ran in full.
- Result: 3298 passed, 26 skipped, 5 deselected, **0 failed**, in **761 s**,
  single process. Over budget by 2m41s.
- It ran alone, after the witness run had ended.
- No `--durations` taken. Ledger row recorded (`--role tactical`).

## Measurement 2026-12-12 (a_sign_press_is_one_event_and_says_so_while_it_writes, tactical)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` in the
worktree: 2 failed (the worktree JS-suite wrappers), 3297 passed, 26 skipped,
5 deselected in **701 s** (699.6 s by pytest), single process, run alone.
Over budget by 1m41s. No `--durations` taken. Ledger row recorded
(`--role tactical`).

## Measurement 2026-12-12 (a_sign_press_is_one_event_and_says_so_while_it_writes, review, post-merge)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` in the
review worktree on the merged tree: 2 failed (the worktree JS-suite
wrappers), 3302 passed, 26 skipped, 5 deselected in **694 s**, single
process, run alone. Over budget by 1m34s. No `--durations` taken. Ledger row
recorded (`--role review`).

## Measurement 2026-12-13 (the_pane_answers_a_hover_while_it_opens, review, post-merge)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs`
in the review worktree on the merged tree `5bd94ff6`, with a scratch root's
`projections/viewer` and `projections/feature-identity` junctioned in: 3337
passed, 0 failed, 26 skipped, 5 deselected in **716 s**, single process, run
alone. Over budget by 1m56s. No `--durations` taken. Ledger row recorded
(`--role review`).

## Measurement 2026-12-12 (two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap)

723 s (12m03s) against 600 s, serial, in the worktree at `e3b2c04f`:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`.
2 failed (the two documented worktree JS-suite reds), 3351 passed, 28 skipped.
Ledger row recorded, OVER BUDGET by 2m03s. No `--durations` run was taken. This
branch added about 1.5 s of tests: the round slab-and-orientation brute force
was cut from 19.7 s to 1.3 s before it landed.

## Measurement 2026-12-13 (two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap, review, post-merge)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rs`
in the review worktree on the merged tree `ff0c460a` (branch + integration
`59d43c76`): 3 failed (the two worktree JS-suite wrappers, and
`test_the_issue_each_mutation_cites_is_in_the_tree` on a 264-character path,
MAX_PATH), 3351 passed, 28 skipped, 5 deselected in **697 s** (696.07 s by
pytest), single process, run alone. Over budget by 1m37s. No `--durations`
taken. Ledger row recorded (`--role review`).

## 2026-12-13 measurement (`v1_is_worked_down_the_hit_list`)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rfs -p no:cacheprovider`
in the worktree: 681 s (2 failed, 3352 passed, 28 skipped, 5 deselected; the two
fails are the documented worktree JS-suite reds). Over budget by 1m21s. The
earlier run on the same branch took 693 s.

## 2026-12-13 review measurement (`v1_is_worked_down_the_hit_list`)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -rfs -p no:cacheprovider`
in the review worktree on the merged tree (`f0fb38f2`), run alone: 697 s (2 failed,
3352 passed, 28 skipped, 5 deselected; the two fails are the documented worktree
JS-suite reds). Over budget by 1m37s. No `--durations` taken. Ledger row recorded
(`--role review`).

## 2026-12-13 measurement (`a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` in the worktree,
run alone: 719 s (4 failed, 3354 passed, 28 skipped, 5 deselected). Two fails are
the documented worktree JS-suite reds; the other two were this branch's own (the
race-rows literal, and specs citing a lesson not yet written), fixed and re-run
green. Over budget by 1m59s. No `--durations` taken. Ledger row recorded
(`--role tactical`).

## 2026-12-13 review measurement (`a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` in the review
worktree on the merged tree (`d23e6ad3`), run alone: 742 s (3 failed, 3355 passed,
28 skipped, 5 deselected). The three fails are the two documented worktree JS-suite
reds and the MAX_PATH red (`ISSUE_20261201_a_long_handoff_slug_...`). Over budget
by 2m22s. No `--durations` taken. Ledger row recorded (`--role review`).

## Measurement 2026-12-13 (tactical, the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider --durations=15` in the worktree, run alone, with the scratch root's projections junctioned under `data/projections/`: 776 s (1 failed, 3384 passed, 20 skipped, 5 deselected). Over budget by 2m56s. The one fail is filed as `ISSUE_20261213_v2s_contact_suggestions_rebuilt_from_todays_data_no_longer_match_the_pinned_empty_seats.md`. An earlier run of the same tier, without the junctions, took 782 s. Top of `--durations`: `test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same` 117.9 s; `test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist` setup 59.2 s; `test_annotate_js_suite` 41.2 s; `test_mutation_witnesses.py::test_closing_the_concatenation_seam_is_load_bearing` 28.1 s; `test_viewer_js_suite` 24.6 s; `test_mutation_witnesses.py::test_passing_over_the_skip_arm_is_load_bearing` 20.7 s; `test_hole_pattern.py::test_real_the_hub_fastener_hole_offers_ten_holes_and_both_readers_agree` 17.4 s; the rest under 14 s. Ledger row recorded.

## Measurement 2026-12-13 (batch_3_is_walked_counted_and_the_next_is_staged, tactical)

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs --durations=15`
in the worktree, single process, run after the walk's build and driver had
ended (the driver was quit; nothing else of this session running):
**2 failed, 3375 passed, 28 skipped, 5 deselected in 764 s** (12 m 44 s), over
budget by 2 m 44 s. The two failures are the worktree's JS-suite wrappers. Top
of `--durations=15`:

| s | test |
|---:|---|
| 119.7 | `test_feature_geometry.py::test_real_both_readers_classify_every_installed_face_the_same` |
| 42.8 | `test_annotate_js_suite.py::test_annotate_js_suite_is_green` |
| 40.8 | `test_mutation_witnesses.py::test_the_scan_and_the_run_agree_on_which_guards_exist` (setup) |
| 28.4 | `test_mutation_witnesses.py::test_closing_the_concatenation_seam_is_load_bearing` |
| 20.4 | `test_mutation_witnesses.py::test_passing_over_the_skip_arm_is_load_bearing` |
| 17.0 | `test_hole_pattern.py::test_real_the_hub_fastener_hole_offers_ten_holes_and_both_readers_agree` |
| 15.5 | `test_feature_frames.py::test_real_a_record_names_its_body_only_where_the_model_says_which_occurrence` |
| 14.5 | `test_feature_frames.py::test_real_every_bound_end_of_the_study_has_a_bound_frame` |
| 13.6 | `test_topology_projection.py::test_installing_a_mesh_flips_exactly_that_parts_fact` |
| 10.5 | `test_callout_links.py::test_a_new_export_changes_the_model_and_lists_what_changed` |

## 2026-12-14: the batch-merge candidate, 744 s and 786 s (over by 2m24s and 3m06s)

Run in the batch-merge candidate worktree (integration `208560fc` with master `88ceea99`
merged, `c19e16b9`), bridged and rebuilt first:
`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfE --durations=15`.
Run 1: 2 failed, 3384 passed, 19 skipped, 5 deselected in 742 s (744 s wall). One red was the
viewer JS wrapper refusing a projection made stale mid-run when drawing-checker's batch merge
re-exported its callout index. Run 2, after a second rebuild: 1 failed (the known contact red),
3385 passed, 19 skipped, 5 deselected in 786 s. Nothing else heavy ran beside either run. Slowest:
`test_real_both_readers_classify_every_installed_face_the_same` 114 s, the mutation-witness scan
setup 42 s, the annotate JS wrapper 39 s. Both ledger rows recorded.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261214_triage_sweep.md)

## Addendum 2026-12-14 (a_rate_and_a_stack_line_show_their_own_crop)

Default tier, worktree, bare `venv-win` pytest `-q -p no:cacheprovider` (no `-n`; this pytest.ini rejects it): 14m40s (880 s), over the 10 min budget by 4m40s; 3379 passed, 4 failed, 28 skipped, 5 deselected. Two of the four were the known worktree-only JS-suite reds (`test_viewer_js_suite_is_green`, `test_annotate_js_suite_is_green`: data/ projections built from master); the other two were this handoff's (a second fixture's `rate` field, a guard-census pin) and passed on rerun. The run was alone on the box except for this session's own idle shell. No `--durations` was collected, so the 2026-12-10 pareto stands. Ledger row recorded.

**2026-12-14 (tactical, the_blade_chains_new_v2_rows_turn_three_real_checks_red):** 715 s
(over by 1m55s), worktree, single-process,
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`:
2 failed (the two worktree-only JS-suite wrappers), 3383 passed, 20 skipped, 5 deselected.
Nothing else heavy ran beside it. Ledger row recorded.

**2026-12-14 (review, the_blade_chains_new_v2_rows_turn_three_real_checks_red):** 742 s
(over by 2m22s), review worktree on the merged tree `069e15da`, single-process,
`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`:
2 failed (the two worktree-only JS-suite wrappers), 3389 passed, 20 skipped, 5 deselected. It ran
alone, straight after the whole browser tier had released the slot. Ledger row recorded.
