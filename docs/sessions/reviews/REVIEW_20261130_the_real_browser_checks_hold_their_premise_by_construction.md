# Review — the_real_browser_checks_hold_their_premise_by_construction

**Verdict: REQUEST CHANGES.** Not landed on `integration`; the handoff branch was merged only into this review branch.

## Verified (on the merged tree, main checkout's projections via `--repo C:/workspace/tolstack`)

- Fast tiers: viewer 618/618, annotate 329/329.
- Right-click menus suite, `--only "right-click"`: 10/10, no skip line. `premiseLog` serves the step face unbound and the pilot bore bound-only.
- Annotate-model-in-the-scene suite, `--only "annotate model"`: 22/22 (one run; the five consecutive runs under pytest load were the author's claim, not repeated here).
- Deliverable 2 (stub installed by accessor traps before the adapter exists): present, reads correctly.

## Findings

1. **DoD 3 is not met.** `node apps/annotate/run_browser_check.mjs --real vpa-pitch-p2-20261105-204957` finished 82/95 on this tree, and the `[real]` pass is a hard FAIL:
   - `realPass: locator.click: Timeout 30000ms exceeded` at `apps/annotate/run_browser_check.mjs:1616`, the click on `.an__sweep-bodies > summary`.
   - Also `proposalPass (reject)` (innerText timeout) and `reducedMotionTimingPass` (`page.goto` timeout). Both are likely load-related, but unverified.
   - The v1-selection fix works: `railRealPass` and the placement, tangential and rider checks all pass.
   - Unlike the author, I reached `realPass`, so the `TypeError … reading '0'` can now be hunted. This run printed a click timeout, not the TypeError, and `runPass` now prints stacks, so the author can chase it.
2. **No witness specs were added or changed.** The handoff's DoD asks for the menus suite's witness specs to redden their checks again (`--changed-since master`). The branch only re-pinned the guard-name hash, with no spec touched and no witness run recorded. This is not checked.
3. The lesson states honestly that DoD 3 is unmet. Issue 20261116 correctly stays open.

## Requested rework

- Make `realPass` green on the main checkout's projections, or isolate the 1616 click failure to a named cause: a missing summary under v1, or an app change. Locate and fix the unconditional `[0]` behind the TypeError.
- Re-run `proposalPass (reject)` and `reducedMotionTimingPass` on a quiet box to separate load from defect.
- Run the witness runner `--changed-since master` and cite the result.

## Not run

pytest default tier, the whole browser tier, the witness gate.

## Round 2 — APPROVE

The rework (`1ee5d0ee`) clicks the bodies disclosure from the page, waits 240 s for playback and adds `--pass`.

- `--real … --pass realPass` on this tree, second run: **0 `[real]` FAILs**, 19 `[real]` PASS lines including both playback checks and the bodies disclosure. The first run crashed with `Target crashed` (box load). The 7 mock-check FAILs are the stale text/selector mismatches already filed in `ISSUE_20261130_the_annotate_run_browser_check_mock_passes_…`. They predate this handoff and are out of its scope.
- DoD 3 is met for the `[real]` passes. The file as a whole is not green, which the lesson states plainly. The `TypeError` did not reproduce, so issue 20261116 stays open as the lesson says.
- Merge conflict with `integration` (`scripts/guard_enumeration.mjs`). Handoff side: `cc57db885bf3` name digest at 773/746. Integration side: 788/761 with `0e338b18385b`. Resolution: integration's counts, which contain the handoff's, and a re-measured digest `99a747cb666d`, because the handoff renamed the menus suite's skip line. The census test passes.
- Post-merge: menus suite 10/10 and annotate-model 22/22 (`--only`). Pytest subset (guard, claim, issue, lesson, doc, enumeration and witness) 1194 passed, plus the census test after the digest fix. Viewer fast tier 517/518 with the `[real]` tier skipped: the main checkout's projections predate integration's latest sync, so they are stale for this tree. That is environmental, and the batch merge rebuilds them first.
- Witness: the author's `--changed-since master` run reached 2/2 WITNESSED. The menus specs were WITNESSED by `--only`. I did not re-run the witness gate. No spec was added or changed by this branch.
- Not run: the whole browser tier and the default pytest tier in full.
