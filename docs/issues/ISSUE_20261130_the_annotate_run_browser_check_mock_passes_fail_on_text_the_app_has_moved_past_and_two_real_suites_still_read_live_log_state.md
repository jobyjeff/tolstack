---
type: chore
priority: med
status: resolved
area: tests/browser
reporter: agent
class: real_suite_gated_on_live_log_state
found_by: docs/sessions/active/HANDOFF_20261125_the_real_browser_checks_hold_their_premise_by_construction.md
handoff: docs/sessions/HANDOFF_20261201_the_annotate_browser_check_is_green_and_a_tier_runs_it.md
resolution: triage 2026-12-01: staged the_annotate_browser_check_is_green_and_a_tier_runs_it (class handoff, with the 10-28 and 11-13 reds of the same file) -- handoff completed 2026-12-02 -- closed automatically by dispatch when handoff `the_annotate_browser_check_is_green_and_a_tier_runs_it` moved to completed/; not independently verified.
---

# `run_browser_check.mjs` fails on mock-pass text the app has moved past, and two `[real]` suites still read live log state

Two findings from the handoff that fixed the other four sites of this class.

## 1. `node apps/annotate/run_browser_check.mjs` is red on its mock passes, with no gate to say so

Measured 2026-11-30 on a busy box, three runs, `integration` plus the handoff's
change (which touches none of `apps/annotate/`):

- Deterministic text mismatches (same on every run): "away from it, picking is
  off and the gate line says where the pose is" (reads `As modelled: frame 80 of
  80, 72.000 deg.Go there`), "the help in sweep mode is about sweep mode, not
  about binding", "the Display panel offers exactly the layers the verb parses"
  (the page now lists `Joints and links, 3D parts, Paths, Where it started, The
  model, See-through parts, Bound faces`), "the mock's bound face moves its node
  onto the face's fitted point", "the anchors message is computed for a drawn
  frame", "...and the bind bar is back, with no instruction", "a face clicked with
  no element selected says what to do".
- Probably load: "pressing play actually moves the sweep" and "out-and-back turns
  round" read `0 -> 0` / `fps 0` (a headless frame counter on a box with ~50
  Chrome processes), and `correctionPass`, both `proposalPass`es and
  `reducedMotionTimingPass` time out in `page.goto`.

No tier runs this file, so none of it was seen. The handoff fixed only the `[real]`
passes. Whoever takes this should split the deterministic from the load-bound
failures first, and decide whether the file joins a tier (it is the only
checker of `placement_world` and the pick rule on real geometry).

## 2. Two other `[real]` suites read raw log history

Found while grepping the runner for the shape the handoff named. Neither is
flipped by Jeff's *binding* gesture, so neither was changed:

| suite | what it reads | red variant |
|---|---|---|
| `testFeatureForm` | pilot bore's last raw `bound` event; the hub's fastener pattern "bound to one hole" in Jeff's log | a retracted pilot binding, or Jeff taking the other nine holes, reddens it |
| `testTheMap` | a raw `bound` event on `MAP_BOUND_EDGE` | a retracted hub binding leaves the suite running on a binding that is no longer the fold's |

Fix shape: the same served-log route `testContextMenus` now has (`premiseLog`).

## Addendum (rework, same day): three more are not load

`correctionPass` waits for `.an__end[data-direction=from]` and both `proposalPass`es
for `.an__proposal`. Neither class name occurs in `apps/annotate/app.js` any more (the
2026-11-23 form replaced that surface), so these time out at 30 s every run, load or
not. They belong with the 7 text mismatches above, not with the load-bound ones.
`reducedMotionTimingPass` (`page.goto` timeout) is the one still unseparated from load.

`node apps/annotate/run_browser_check.mjs --real <run> --pass realPass` now runs one
pass alone (the main-page mock checks still run first).
