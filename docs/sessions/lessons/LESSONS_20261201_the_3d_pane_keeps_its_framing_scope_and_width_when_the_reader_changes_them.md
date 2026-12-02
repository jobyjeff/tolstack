# LESSONS 2026-12-01 — the 3D pane keeps its framing, scope and width when the reader changes them

Handoff: `docs/sessions/active/HANDOFF_20261201_the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them.md`.
Browser suite: "the 3D pane keeps its framing, scope and width (a middle-click
orbit point, the reset, a width change, isolate off, the grid in the window)",
seven checks plus its skip line, each with a witness spec.

## Where the two framings came from (not where the issue guessed)

Probed with a stack-logging wrapper on `scene._frameBox`, on the
drawing-checker mount at 2560 x 1300. **The handle drag never framed
anything.** Every part `scopeToParts` loaded called `loadPart` → `frameParts()`
over *every loaded part*, so over the ~30 s a cold end-stop model takes (17
loads, about 1 s each) the camera hopped to a box over everything, blade
included: (647, −2605, 215). Only at the end did `frameMechanism(alone)` give
the close framing, (−5, −637, 248). The walk's "drag re-frames" was the load
finishing between the two reads. A reload repeats the race. The fix is to hold
per-load framing (`scene.withoutFraming`) during the scope's two load runs,
and frame once with the scope's own fit (`fitScope` in `app.js`) after each.

## The refit rule as built

- `scene._fitBox` is the box the camera was last fitted to. Every
  `_frameBox` sets it, and the reader clears it: an OrbitControls `change`
  between its `start` and `end` (orbit, pan, wheel), or a middle-click orbit
  point. `cameraState()` now carries it as `fit`, and `setCameraState` puts it
  back, so an armed pick that ends keeps or drops the rule as it found it.
- `resize()` refits to `_fitBox` when the canvas width changed and the box is
  still there. Sweep mode never refits (`frameSweepScene` clears the box),
  and neither does a hidden pane: a zero box returns before anything happens.
- **`_frameBox` is now aspect-aware.** Distance is the old
  `max(size)*1.5+50` divided by `min(1, aspect)`. Without this a refit on
  width would be a no-op, because the old distance ignored aspect. A pane at
  least as wide as it is tall frames exactly as before. A portrait pane stands
  back far enough for the model to fit across. This touches every portrait
  framing: side by side, and a narrow 3D pane.
- So "one framing per width" means a drag gives the framing Reset view gives
  at that width, and dragging back gives the load camera again. The DoD's
  "equals the camera at load" is read that way: the check compares the drag
  back to the load camera, and the dragged camera to a reset at the dragged
  width (0.01 mm tolerance on both). With an aspect-aware fit, a camera that
  stayed identical across a 300 px width change would be the old, aspect-blind
  framing.
- Measured at 2560 x 1300, 3D view: load (−5, −703, 248); 300 px left
  (−5, −964, 248), the same as Reset view there; back (−5, −703, 248).

## Middle-click, Reset view, and the "insensitive" pan and wheel

- A still middle-click calls `scene.orbitAt`. The camera stays put, the
  target moves to the surface point under the pointer (`pick(..., {all:
  true})`, which now returns `point`), and nothing is picked. A middle-drag is
  still OrbitControls' dolly. A miss leaves the target alone.
- Reset view is a quiet button at the top right of the stage
  (`#view-reset`, opacity 0.6 until hovered) plus the **F** key. It runs
  `camera reset`, which is now `fitScope` (the scope's framing) rather than
  "every visible part". **The key is documented in the button's tooltip**, not
  in the help panel: since 2026-11-24 the panel holds the display settings
  only ("a page never describes itself"), and a line of gesture help there
  would bring that back.
- **Yes, the insensitivity came from the orbit target's distance.** In three's
  OrbitControls a wheel notch scales the camera-to-target distance by a fixed
  factor, and pan moves by distance × tan(fov/2) per pixel. Measured
  (`shots/…/2560_wheeled_in.png`): at a 464 mm orbit distance one notch moved
  the camera 27.69 mm; after a middle-click on a nearer surface (327 mm) it
  moved 19.53 mm. Both are 5.97% of the distance. Wheeling in only approaches
  the target and never passes it, so near the target every step shrinks
  toward nothing. That is Jeff's "stuck" state. A middle-click on a far
  surface, or Reset view, gives back a distance the steps can work with.

## isolate off and the three `partScope = null` sites

- `isolateOrGhost` now snapshots the page's scope with the view
  (`isolation.scope`) and the scope's own isolation beneath it
  (`isolation.outer`). `restoreIsolation` puts both back and re-applies the
  scope's visibility and looks (`applyPartScope`). An `isolate off` with only
  the scope standing (no `isolation.scope`) is the page lifting its scope
  (`VA.partScopeCommand([])`), and it still clears it.
- `app.js` site 637, the reader's isolate: the clear stays, but it now
  happens only when the isolate resolved some target, and the snapshot
  restores the scope afterwards. Before, a fully-missed isolate dropped the
  scope too.
- Site 706, `resetContext` (leaving a topology, a study or sweep mode): right
  to clear. The arrival that follows re-posts its own scope.
- A new `isolate parts` while a reader's isolate stands drops that isolate
  (`state.isolation = state.isolation.outer`). The new scope supersedes it.
- **Left open:** if the page lifts its scope (`isolate off`) *while* a
  reader's isolate stands, the pane reads that as the reader's undo and puts
  the old scope back. The two senders use the same words, and telling them
  apart means changing the page's verb (`apps/viewer/topology.js`, outside
  this handoff's scope). Filed as
  `docs/issues/ISSUE_20261201_the_pages_isolate_off_reads_as_the_readers_undo_while_a_reader_isolate_stands.md`.

## The grid's two widths, and where they are declared

- The tree is **300 px**: `.navtree { width: 300px }` in
  `apps/viewer/topology.css`, inside `.tv__left`.
- **The pane's floor in the 3D view is declared nowhere.** It is the flyout's
  min-content width (176 px measured, its head line), the implicit
  `min-width: auto` of `.tv--view-3d dialog#annotate-flyout[open] { flex: 1
  1 auto }`. `VA.FLYOUT_WIDTH.min` (400, `views/topology.js`) is the
  side-by-side clamp's number, not this one.
- So the clamp measures instead of restating: `keepGridInWindow` takes the
  row's overrun of the window (`.tv__main`'s right edge less
  `documentElement.clientWidth`) off the grid's *laid-out* width. The
  stylesheet's `max-width` may already have cut it below the width written; my
  first version subtracted from the written 1148 and changed nothing. It runs
  in `applyPaneWidth`: on read, on window resize, on every `applyPaneView`
  (and so every render), and from a ResizeObserver on the tree and the
  flyout. The observer is what fixes the reload, because the floor is only
  known once the pane has drawn its head. The remembered width is never
  rewritten, so a wider window gets 1148 back.

## Exploratory click-around (shots/the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them/)

`2560_3d_before` / `2560_3d_after_drag` and `1440_3d_before` /
`1440_3d_after_drag` (the DoD's four); `2560_reset_hover` (the control lit);
`2560_wheeled_in`, `2560_after_middle_click` (no notice, nothing picked) and
`2560_after_reset`; `2560_side_by_side` and `2560_back_to_3d`. Noticed but
not asked about:

- After a 300 px drag at 1440 the pane is at its floor and the model is small
  but whole. That is the aspect rule doing its job.
- In side by side at 2560, after the drag, the map's region is about 200 px
  wide. That is the grid's width the reader chose, not this change.

## Surprises

- `AA.exec` returns a plain value for a synchronous verb (`camera reset`), so
  `AA.exec(...).catch` threw. Wrap it as `Promise.resolve().then(() =>
  AA.exec(...))`.
- Wrapping `w.AnnotateApp.exec` from a browser probe does not catch posted
  commands. The message handler holds its own `AA` binding. Wrap a scene
  method instead.

## What was run (from the runs' own output)

- Browser, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack --only "the 3D pane keeps its framing"`
  from this worktree (a `node_modules` junction to the main checkout's): 7/7 sub-checks, PASS, about 90 s.
- Witness, one invocation with eight `--only` (the seven new specs, plus the
  re-anchored `browser__real-the-pitch-link-isolated-by-its-own-id-is-its-machin__7850cda9`,
  whose anchor this change moved): 8/8 witnessed, 8/8 reached, in 20m10s.
- Fast tiers: `node apps/annotate/run_tests.cjs` 335/335;
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` 622/622.
- Default pytest (`C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`),
  in this worktree, serially: 2 failed, 2729 passed, 1 skipped, 506 s (recorded, inside budget).
  One failure was the rotted anchor above, fixed after that run (`tests/test_mutation_witnesses.py` 49/49 since).
  The other was `tests/test_viewer_js_suite.py`, the worktree's deliberate red on the node-fs skip;
  the same tier is green with `--repo` (above).
- Not run: the whole browser tier and the witness `--changed-since` gate (the review's).
  `aspect`-aware `_frameBox` moves every portrait-pane framing, so suites that
  read a camera after a frame are the ones to watch in the review's whole-tier run.
