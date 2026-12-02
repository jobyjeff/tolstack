---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them.md
reviewer: agent
date: 2026-12-01
verdict: APPROVE (round 2)
blockers: 0
---

# Review: the 3D pane keeps its framing, scope and width when the reader changes them

Reviewed `handoff/the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them`
at `1d4940b9` (three commits over `integration` `acc33d1d`). Merged cleanly into
`review/…` as `ce50aca1` (tree `5e48d116`), with no conflict and no marker lines.
**Not landed on `integration`**: the verdict is REQUEST CHANGES.

## Verdict in one line

All four deliverables work as the handoff asked, and the new suite is 7/7 with
every guard witnessed. But the merge turns **two existing browser suites red**,
each one green on an `integration` export and red on the merge in the whole
tier *and* in `--only`. Both are behaviour regressions in code this diff
changed, so the tactical agent needs to fix them.

## The mandatory checks (tolstack overlay)

This is a viewer/annotator change, not a stack, so checks 1–7 have no stack
data to audit:

1. Every tolerance traces: **n/a.** No element, hardware entry or band changed.
2. Signs: **n/a.** `fold()` was not touched.
2b. Coherent corners: **n/a.**
3. LMC/MMC: **n/a.** `fold()` was not touched.
4. RSS computed: **n/a.**
5. Nominal inside min/max: **n/a.**
6. Quantised constraints: **n/a.**
7. Traced ratio: **n/a.** No stack changed, so the ratio cannot move.

## What was verified

- **Deliverable 1 (middle-click orbit point, Reset view).** `scene.js` gives
  `press.button === 1` to `orbitAt` before the pick path, and `pick()` now
  returns `point`. `pick` tests visible nodes only, so a hidden part never
  takes the orbit point. The vendored OrbitControls sends `start`/`end` around
  a wheel (`vendor/OrbitControls.js:1333–1337`) with damping off, so a wheel
  does end the fit, as the lesson says. The lesson's 5.97 % per notch
  re-derives: 27.69/464 and 19.53/327. Reset view is a quiet button
  (opacity 0.6) plus **F**, with the key named in its tooltip.
- **Deliverable 2 (one framing per width).** Measured in my whole-tier run:
  load (−5, −703, 248), dragged (−5, −964, 248) = Reset view there, back to
  (−5, −703, 248). An orbit is kept across a drag.
- **Deliverable 3 (isolate off).** The snapshot chain
  (`isolation.scope` / `isolation.outer`) handles three cases: a second
  isolate (no new snapshot), a new scope over a reader isolate (drops to
  `outer`) and `resetContext` (clears both). The suite printed scoped
  `faint 7, ghost 22` → after `isolate off` the same. The page-lift ambiguity
  the lesson leaves open is filed, with frontmatter
  (`ISSUE_20261201_the_pages_isolate_off_reads_as_…`).
- **Deliverable 4 (grid in the window).** It works in the 3D view:
  1440/1440 live and reloaded, and 1148 is still remembered. The lesson's width
  sources re-derive: `.navtree { width: 300px }` is `topology.css:191`, the
  cap is `:532`, `flex: 1 1 auto` is `:1214`, and `VA.FLYOUT_WIDTH.min` is 400.
  **But see blocker 1:** the same clamp misfires in side by side.
- **Scope fences.** Only its own suite was added to
  `run_viewer_browser_tests.mjs`, and `scripts/browser_runner.mjs` is untouched.
  One spec of a neighbouring guard (`…pitch-link-isolated-by-its-own-id…`) was
  re-anchored because this diff moved its anchor line. That is correct and
  disclosed.
- **Guards and witnesses.** The +8 browser guards each carry a spec (seven
  checks and the skip push, which is pinned as declared-not-enrollable). The
  `DECLARED_GUARDS` pin and digest pass on the merged tree
  (`tests/test_mutation_witnesses.py`, part of the 226 below).
- **Docs.** The `docs/ANNOTATION_SURFACE.md` gesture table gained the
  middle-click and Reset view rows. No claim fences were added.

## Tests run

| When | What | Where | Result |
|---|---|---|---|
| pre-land (on the merge) | `pytest -q` test_js_python_vocabulary, test_js_vocabulary_is_generated, test_feature_identity, test_part_mesh_aliases, test_viewer_readme_doc_facts, test_viewer_deep_link_contract, test_mutation_witnesses, test_app_type_scale, test_architecture_inventory | review worktree | **226 passed** |
| | `node apps/annotate/run_tests.cjs` | review worktree | **335/335** |
| | `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | review worktree | **622/622** |
| post-merge | default `pytest -q -p no:cacheprovider` (serial; no xdist here) | review worktree | **1 failed, 2730 passed, 1 skipped, 526 s** (inside budget). The one failure is `test_viewer_js_suite_is_green`, the worktree's deliberate node-fs-skip red; the same tier is 622/622 through `--repo`. This repo's conftest prints no contention header lines. |
| | whole browser tier `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack` | review worktree, node_modules junction | **48/50, 3784 s, OVER BUDGET** (ledger 2026-12-02T02:48:13Z; measurement appended to `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`) |
| | witness gate `--changed-since integration --budget-min 10` | review worktree | **8/8 witnessed, 8/23 reached, exit 0**, 855 s. The handoff's own 8 specs were left to the sweep by the budget; the tactical's `--only` row (8/8 witnessed, 2026-12-02T01:37:53Z) covers them. |
| | `node apps/annotate/run_browser_check.mjs` | review worktree | 73/83, exit 1. **Not paired with a baseline.** These fails are the class already filed (`ISSUE_20261115_the_annotate_browser_checks_correction_pass_throws_…`) and owned by the active `the_annotate_browser_check_is_green_and_a_tier_runs_it`. The rework should pair it, because this diff changes framing in `scene.js`. |
| pairs | `--only "a window resize re-clamps"` | integration export `acc33d1d` / merge | **3/3 PASS / 2/3 FAIL** |
| | `--only "3D pane follows the selection"` | integration export / merge | **32/32 PASS / 29/32 FAIL** (same three sub-checks as the whole tier) |

Data pollution: the main checkout's `git status` was clean after every run.
The baseline export lives at the gitignored `data/scratch/rv3dbase` and stays
there for the rework's pairs. Delete it afterwards (`rm -rf` it, and remove its
`node_modules` junction from PowerShell first).

## Findings

### Blocker 1: a window shrink in side by side now leaves the map's region 155 px instead of 485

- **Where:** `apps/viewer/topology_app.js`, `keepGridInWindow` (called from
  `applyPaneWidth`), together with the window `resize` handler at ~:395.
  That handler calls `applyPaneWidth()` *before* `refitPane()`.
- **What:** suite "a window resize re-clamps the pane and the map (5120 to
  1920, no reload)". At 5120 the 3D view is 1829 px; the window shrinks to
  1920. `applyPaneWidth` → `keepGridInWindow` measures the row while the 3D
  view still holds its stale width. It reads that overrun as the grid's and cuts
  the grid. `refitPane` then clamps the 3D view against the cut grid. Merge:
  `region 1841 (3D 1829) → 155 (3D 803)`, against a fresh load's
  `485 (3D 473)`. Baseline: `→ 485 (3D 473)`, the same as a fresh load.
  Reproduced in the whole tier and in `--only`.
- **Suggested fix (the author's call):** the clamp should take only the grid's
  own overrun. Either run it after the flyout's re-clamp, or limit it to the
  view where the pane's floor is its min-content (3D), and keep the
  5120→1920 suite green. Witness whichever rule is chosen.

### Blocker 2: clicking a feature row in the nav no longer selects its node in the scene

- **Where:** suite "3D pane follows the selection (sweep, bind, reload, hover)".
  Three sub-checks fail:
  - `[real] clicking a feature row in the nav selects its node in the scene, and the row and the map's pin show it selected`
  - `[real] a selected feature's row opens nothing under it and offers its pencil`
  - `[real] a feature row is reached by the keyboard, and Enter selects its node`
- **What:** the pane never reports the selection.
  `WAIT LAPSED after 10.0s: … __lastModelSelection.kind === "node" && … id === "pitch_link_lower_sphere_centre"`,
  and the same for `pitch_link_upper_sphere_centre`. Baseline 32/32, merge 29/32,
  twice. The issue this suite's old flakiness was filed under
  (`ISSUE_20261109_…fails_a_different_set_of_sub_checks_each_run`) was resolved
  on 11-30 with 5/5 green, and here the same three checks fail each time. So
  this is a regression, not that flake.
- **Mechanism: not established by me.** The diff's candidates:
  - the new `applyPaneWidth()` inside `applyPaneView()`, which runs on every
    render and every launch;
  - the ResizeObserver on the tree and the flyout, which re-applies the grid
    width (for about 10 s after the pane opens, the nav tree rebuilds several times a
    second, and a press split across a rebuild produces no click);
  - `scopeToParts` no longer running `camera frame` through `AA.exec` outside
    sweep mode.

  Bisect those against the suite.

### Should-fix (left to the rework, which owns them)

- The whole tier is now 63 min. One suite (the scene pane reads over HTTP) took
  1079 s while green and printed no lapsed wait. I could not tell whether this
  diff moved it. Measurement appended to the open over-budget issue. The rework
  should note that suite's `--only` time on baseline and merge.

### Nits

- `apps/annotate/app.js` ~:7668: the new "Reset view" comment and the
  `viewReset` wiring sit between the transport-keys comment ("Space, the arrows,
  Home and End …") and the code that comment describes. Move the reset block
  above that comment.
- Design (non-blocking): at 1440 x 900 the 3D view's load framing still puts
  part of the model past the pane's right edge (`1440_3d_before.png`). The fit
  covers the mechanism, and context parts extend beyond it. This is a judgement
  call, so it is not filed.

## Inline fixes

None. Both blockers change designed behaviour and need a test to prove the fix.

## Notes for the next reviewer

- Re-run both `--only` pairs above. The baseline export at
  `data/scratch/rv3dbase` is `integration` `acc33d1d`; re-export it if
  `integration` has moved.
- The overlay gained an entry for blocker 1's class (a width clamp that
  measures the row before a neighbour re-clamps), and its `isolate off` entry
  now points at the follow-on issue.

## Re-run 2026-12-01 (round 2)

Round 1 was REQUEST CHANGES with 2 blockers; both are closed below.

Reviewed the handoff tip `221b734b`. On top of round 1 it has:
- the fix `2e55f04b` plus `5b36942b`;
- a merge of `integration` `62c19b3a` (`f0d40890`), which brought in
  `the_annotate_browser_check_is_green_and_a_tier_runs_it`;
- the lesson `221b734b`.

I merged it into `review/…` as `350b66f8` (tree `37ad73f6`), with no conflict.
The merged tree differs from the handoff tip only by this review's own
artifacts. (Merging `integration` into the review branch separately first
conflicted on `DECLARED_GUARDS` and the suite registry. I aborted that,
because the handoff tip already contains `integration`.)

### Blocker 1: closed

`keepGridInWindow` now returns unless the shell is `tv--view-3d`, and the
ResizeObserver re-applies the grid width only in the 3D view. In side by side
the pane is again the one that gives way: `refitPane` runs after the grid on a
window resize. That is the ordering defect named in round 1, fixed at its
cause. The fix is witnessed as a second mutation on the resize suite's
existing spec (`…shrinking-the-window-to-1920-re-clamps-the-pane-the__fa30ff82`).
Whole tier on the merge: `region 1841 (3D 1829) → 485 (3D 473)`, equal to a
fresh load's 485, so 3/3. The handoff's own suite is still 7/7, so the 3D
view's clamp still works (1440/1440 live and reloaded).

### Blocker 2: closed, with an honest caveat

"3D pane follows the selection" is **32/32** in the whole tier on the
round-2 merge. The author could not reproduce my round-1 29/32 on any tree,
including my own merge tree `ce50aca1`. I did not establish what reddened it
twice in round 1. Both of my round-1 runs came right after a 63-minute whole
tier and the witness batch, which matches the author's contention guess, but
that is not a measurement. The fix also removed the one candidate that ran in
side by side (the observer re-applying the grid width on every nav rebuild).
So I take 32/32 on the merged tree as closing it.

### Tests run (round 2, all on the merge `350b66f8`)

| What | Result |
|---|---|
| default `pytest -q -p no:cacheprovider`, serial, review worktree | **2 failed, 2729 passed, 1 skipped, 533 s** (inside budget, recorded). Both failures are worktree-only: (1) `test_viewer_js_suite_is_green`'s node-fs skip; (2) `test_the_issue_each_mutation_cites_is_in_the_tree`. The cited issue exists, but its path here is 268 characters, past `MAX_PATH`. That spec is `integration`'s, already filed on `integration` as `ISSUE_20261201_a_long_handoff_slug_puts_a_cited_lesson_past_max_path_in_the_worktree_suite.md`. |
| `node apps/annotate/run_tests.cjs` | **335/335** |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | **622/622** |
| whole browser tier, `--repo C:/workspace/tolstack` | **50/51, 3148 s, over budget** (ledger 2026-12-02T05:07:19Z, recorded by the runner; appended to `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`). It now includes the annotate browser check as a suite, and that suite passed. The one red is "the right-click menus", 11/12: see below. |
| witness gate `--changed-since integration --budget-min 10` | **10/10 witnessed, 10/26 reached, exit 0**, 955 s. The tactical's round-2 `--only` row (4/4 witnessed: the changed resize spec and the two re-anchored specs) covers what the budget left. |
| `--only "the right-click menus"`, twice each, `integration` `62c19b3a` export / merge | run 1: **baseline 10/12**, merge 11/12; run 2: **12/12 / 12/12**. |

**The right-click red is `integration`'s flake, not this diff.** On the
baseline export (without this change) the same refused-Unbind sub-check failed,
plus a second one. Both trees are green on a second run, and the diff touches
nothing in the Unbind or form path. It is already filed as
`ISSUE_20261130_the_right_click_menus_refused_unbind_check_flaked_once.md`
(deferred, `flaky_browser_suite`), and the four sightings are appended there.

Round 1's nit (comment placement) is fixed: the Reset view wiring now sits
above the transport keys' comment.

### Lesson audit

The rework section's claims re-derive against the tree and my runs:
- the clamp and the observer are 3D-only (`topology_app.js`);
- the second mutation is in `…fa30ff82`;
- the `MAX_PATH` arithmetic matches what I measured here (268 characters for
  this worktree's longer name);
- the scratch exports it names are gone from `data/scratch/`.

Its blocker-2 paragraph says plainly that the cause was not established, which
is right.

### Verdict

**APPROVE (round 2).** I am fast-forwarding `integration` to the review branch.
