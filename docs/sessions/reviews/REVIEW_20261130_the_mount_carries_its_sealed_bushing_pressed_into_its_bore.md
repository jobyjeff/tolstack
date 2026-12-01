---
type: review
handoff: docs/sessions/active/HANDOFF_20261130_the_mount_carries_its_sealed_bushing_pressed_into_its_bore.md
reviewer: agent
date: 2026-12-01
verdict: APPROVE
blockers: 0
---

# Review — the_mount_carries_its_sealed_bushing_pressed_into_its_bore

**Verdict: APPROVE.** 0 blockers, 1 should-fix (filed), 3 nits. I merged
`handoff/…` (`f011cd58`) into `review/…` as `a5b99354`, with no conflict.
`integration` was still at `bfaa14c7`, the branch's own base. The merged tree,
`af11e1d5`, is identical to the handoff tip's.

## What I verified

**Sources, against the documents themselves:**
- I read 215175-A's parts list from drawing-checker run
  `20260904_181347_215175-A`. Find 3 is `214723-002 BUSHING, SEALED,
  TANGENTIAL LINK, PROPELLER`, qty 3 in both hands. Finds 2 and 4 are AS3209
  O-rings. Flag note 3 reads "PRESS FIT OR SHRINK FIT SUBASSEMBLY AT INDICATED
  LOCATION PER JPS00078".
- Run `20260910_154245_214723-002-A` carries the 12.320, 4.830 and 1.58 the
  lesson cites.

**Meshes, re-measured with my own script (pure Python, no project code):**
- On the bushing mesh `fec3cf49…`: faces 38/39 are r 6.160 (Ø12.32). Faces 20–23
  and 48/49 are r 2.415 (Ø4.83). Faces 14/17 are r 3.795 (Ø7.59) and faces 8/11
  are r 4.750 (Ø9.50). Face 26 is a plane at t 3.555 and face 45 a plane at
  t 5.130, so the flange is 1.575 thick.
- On the 215175-001 mesh `9913d0cf…`: faces 768/769 are r ≈6.14 (Ø12.29).
  Face 810 is a plane ≈5.1 from the ball centre. Face 1569 is r ≈2.415, the
  bushing's bore in solid 8.
- Every figure the lesson and the node notes cite matches, to within the
  tessellation.

**Counts and the map:**
- The `DAG_TOPOLOGY.md` counts are 34 parts, 82 interfaces (+4 nodes), 111 edges
  (+6) and 30 gaps (+1). I re-derived them from the diff, and `_COUNTABLES` in
  `tests/test_topology.py` pins them.
- The README and `topology.js` hover-divergence counts, 114/161 and 88/26, are
  pinned by the viewer tier.

**Jeff's binding log:**
- 116 files, `e3e9fd53…808d`, the same as the lesson's before/after.
- I read it, and wrote nothing to it.

**Kinematic study:** the numbers in the lesson are unchanged. The fast tier's
`[real]` study checks are green against the projection built from `21c5c149`.

**Shots:** I read `pane_1536_bushing_mount_ghosted_pane_only.png` and
`map_3840_mount_region.png`. The bushing is drawn inside the ghosted mount with
the race on its flange. Its box sits between the race and the mount with four
pins.

## The seven mandatory checks

1. **Traces.** Pass. No new edge carries a value. Each new dimension's note
   names the document its value will come from. The four new dimensions on the
   bushing and the mount read "drawing read", and the race's face-to-ball reads
   "no drawing" (it is a standard part). Nothing is invented.
2. **Signs.** Pass, nothing to fold. The two study rows added to the
   kinematic study are `route_of` rows with no term.
3. **LMC/MMC.** Pass, nothing transcribed.
4. **RSS.** Pass. The study totals are unchanged, as the DoD requires.
5. **Nominal inside min/max.** Pass. No band was added.
6. **Quantised hardware.** Pass. The cotter pin and the slotted nut are not
   authored, and the issue names them.
7. **Traced ratio.** v2's open-dimension status table is in the lesson: read
   31 → 35, no drawing 18 → 19. Both deltas re-derive from the diff.

## Tests (post-merge, merged tree `af11e1d5`)

The main checkout's projection was already built from `21c5c149`. No
projection input changed between it and the merged tree: since then only
`apps/viewer` comments and tests, the browser runner and docs moved. So I did
not rebuild, and the fast tier's freshness check accepted the projection.

**Pre-merge risky subset: not run.** I merged before running anything, and
every tier below ran once, on the merged tree. That is a deviation from the
cadence, and nothing it would have caught is unexercised here.

| tier | result |
|---|---|
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | 618/618 |
| `node apps/annotate/run_tests.cjs` | 331/331 |
| default pytest (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`, worktree) | 2657 passed, 1 failed, 1 skipped, 4 deselected, 508 s, inside budget, ledger row recorded |
| browser, whole tier (`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`) | 48/49, 971 checks, **2469 s, over budget** (row `2026-12-01T07:44:34Z`, self-recorded) |
| the one red suite, `--only` | 2/2 (row `2026-12-01T07:54:12Z`) |
| witness gate `--changed-since bfaa14c7 --budget-min 10 --repo C:/workspace/tolstack` | 4/4 witnessed, 0 left to the sweep, 8m34s |

- **pytest.** The one failure is the known worktree red,
  `test_viewer_js_suite_is_green`, which fails because the worktree has no
  projection. The node tier above ran instead. The skip is
  `test_fit_bound_features.py:433`, the re-extraction that is not installed.
  The conftest printed no `concurrent pytest processes` or `full-suite lock`
  header lines.
- **The browser red** is `a saved folder the browser answers about at once`'s
  premise sub-check ("served log fetched false"). It is a load-dependent race
  in a suite that landed the same day, on code this diff does not touch, and it
  is green alone. Filed as
  `docs/issues/ISSUE_20261201_the_inbox_replaces_the_served_log_suite_loses_its_premise_race_in_a_whole_tier_run.md`.
- **The over-budget browser run** was appended as a dated measurement to the
  deferred `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`
  rather than filed as a twin. pytest and another session's slot runs were
  contending with it.
- **The doc-scan subset after my own edits** (17 files that read docs, the
  overlay or the issues, run after the report and issues were written): 1460
  passed, 1 failed. The failure is
  `test_mutation_witness_shadow_concurrency.py::test_two_different_repo_roots_both_still_succeed`,
  which hit MAX_PATH copying 79 older lesson shots (none of them mine). It
  passed in the full run above, and it is already filed as
  `ISSUE_20261104_a_lesson_screenshot_name_overflows_max_path_in_the_shadow_concurrency_test.md`
  on integration.
- **Tests did not pollute data.** The binding log is unchanged, and the runs
  wrote nothing under `data/` that I can see beyond the ledger.

## Findings

### Should-fix (unfixed, filed)

- **v2's `tan_link_mount_bore` now means a different cylinder than the binding
  it reads through `ids_from`.**
  - Location: `docs/topologies/topology_vpa_end_stop_v2.json`, node
    `tan_link_mount_bore` (its new `note`).
  - What is wrong: `DAG_TOPOLOGY.md` says a shared id "names the same feature
    there". The handoff says a bound end keeps its id "where it still means the
    same surface". Jeff's 0106 binds v1's key to the Ø4.83 bushing bore, and
    v2's node is now the Ø12.29 housing bore. The tree counts the end as bound.
    The new press fit's `to` end fits to r 2.415. Mating suggestions for the
    bushing's outer cylinder will rank against the wrong bound side.
  - Credit to the tactical: they found it, and disclosed it in the lesson and in
    issue question 3.
  - Why it is not a blocker: the handoff pinned only 0112–0114, no event is
    rewritten, the axis is right, and the fix is a design choice.
  - Filed: an addendum on
    `docs/issues/ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`
    (`audience: strategy`), with three options and a lean.
  - Overlay: a new recurring-bug entry, since `check_shared_ids` cannot see a
    change of meaning.

### Nits

- **`apps/` was fenced, and the diff touches three files there.**
  `apps/viewer/README.md`, `views/topology.js` (a comment) and `tests.js`.
  All three are count and expectation updates that the new part forces through
  guards that pin them. None of them changes behaviour. The lesson names the
  runner change as fence-driven but does not mention these three. Acceptable;
  noted.
- **The kinematic study file is outside the handoff's scope list.** The lesson
  discloses it, and the two added rows carry no term. Fine.
- **The browser check `insideGround`** matches a ground key anywhere in the
  occurrence path, not only as a prefix. Today's keys are prefixes, so it
  passes, and its witness still bites (WITNESSED by the tactical, 7m22s).

## Note for the next reviewer

`v2_cites_the_sheets_already_read` runs next and reads 214723-002. Before it
values the press fit, settle the 0106 question (the addendum's options).
Otherwise the press fit's mount-side end stays fitted to the bushing's own bore.

## Landing

The first `git fetch . review/…:integration` was refused because `integration`
had moved to `ff5d673d`, where `the_real_browser_checks_hold_their_premise_by_construction`
landed. `git merge integration` into this branch was clean. Both sides edit
`scripts/run_viewer_browser_tests.mjs`, in different hunks, and the merge left
this branch's `insideGround` intact. The landed handoff does not touch the
suite filed above.

Risky subset rerun on the combined tree:

| tier | result |
|---|---|
| viewer fast tier | 618/618 |
| annotate fast tier | 331/331 |
| browser `--only "the model drawn alone"` | 1/1 |
