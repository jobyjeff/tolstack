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
