# Lessons — a_write_from_the_form_or_the_menu_never_vanishes_without_a_word

## What was decided

- **Transport (deliverable 3): option (a), hold it.** While a pick is armed
  (every arm carries an edit, which is what a shell form is), ▶, the steps and
  the scrubber are disabled with a hover saying why, and `play` / `seek` /
  `step` throw the same words. Space and the arrow keys are swallowed (so Space
  does not scroll the page). Why: a binding is identity against the as-modelled
  pose, and arming already goes there and pauses, so nothing the reader wanted
  from the transport is lost by asking them to tick or cancel first. Cost:
  `exec` throws **synchronously** when held (not a rejected promise) -- the bar's
  `sweepButton` and the message handler already catch that; a new caller must too.
  A standalone pane's rail Pick is held the same way (it has an edit too).
- **Unbind from a row menu (2)**: opens the feature's form and runs the form's
  own Unbind (`then: { unbind: true }`, like "Bind the suggested faces"), so a
  failure lands on `formWrite`. `formWrite` now carries `verb`; the form shows a
  one-line `navform__failed` ("not written — reason") under its head, marks the
  Unbind (not the tick) red when the verb was `unbind`. The viewer has no toast.
- **Lost press (4): the rebuild is deferred, rows are not patched in place.**
  `renderNav` returns early (and remembers) while a pointer button is down over
  the column or a fold eases; `pointerup`/`pointercancel`/blur flush it on a
  `setTimeout(0)` (after the release's own click, which must land first), and
  `easeHeight`'s end flushes it. Patching in place was the bigger change and the
  whole-rebuild + anchor design depends on it.
- **Next (5)**: no wrap; `nextUnboundFeature` walks the part's order after this
  feature and ends. Existing assertion `p1@n2 -> p1@n1` (the wrap) was the old
  rule, replaced.
- **Tick (1)**: each further answered proposal is `buildCorrectionEvent(prev, ...)`.

## Measurements

- The "tree holds still" suite's two-quiet-seconds wait is **gone** and the suite
  stayed green (5/5, 3 of 4 runs; once the close/reopen check read `gone: 1` --
  not reproduced in the next two runs, unexplained, one sighting).
- Lost-press rate after: the old 1-in-4 was measured by real presses with the
  pane's own timing; that no longer reproduces reliably in either direction, so
  the guard forces it: it posts a changed identity message between the button
  going down and up (the pane's refold blocks the thread about 4 s). Without the
  deferral the second press does not land (witnessed); with it, 3/3 clean runs.

## Surprises

- **A re-posted `annotate:tree` does not redraw the column**; a changed
  `annotate:identity` does. A first version of the guard used the tree message
  and stayed green with the fix removed -- the witness runner caught it.
- **The hold cap must outlast a busy thread.** First cap was 1.5 s; the pane's
  refold took ~4 s mid-press, the cap expired, the rebuild ran, the click was lost.
  Cap is 10 s now. A press held longer than that is not a click.
- Arming in sweep mode writes `&pose=<as-modelled>` into the URL. The 3D-pane
  browser suite's later reload step expects the URL to still be the kinematic
  study; the new transport check therefore re-opens the study's URL after it.
- That suite also had one intermittent failure on a feature-row click (3 runs
  clean before and after); the same lost-click class, not seen again.
- One witness run hit "Target crashed" in Chrome under load (slot wait 587 s);
  rerun alone was fine.

## Sites

- (1) write path only: `planEditCommit`. The single-proposal path was already
  right (`buildFeatureSetEvent` carries the fields). Python fold checked.
- (2) shell only; the hosted page has no form (no annotate mount), so no row menu.
- (3) pane; reaches every armed edit, shell-hosted or standalone.
- Not done: the pane's hidden rail writers and owner-not-in-set (fenced, deferred).

## Verification notes

- Worktree pytest cannot run the `[real]` viewer tier (data and projections are in
  the main checkout), so `tests/test_viewer_js_suite.py` is red here by design.
- Browser runs used `--repo C:/workspace/tolstack` and a node_modules junction.
