---
priority: med
depends_on: [batch_2_is_walked_counted_and_the_next_is_staged]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — the_pane_answers_a_hover_while_it_opens: a hover lights the scene within a second of the pointer, whatever the pane is still loading

Source: `docs/issues/ISSUE_20261119_a_hover_waits_behind_the_pane_opening_its_model_before_the_scene_lights_it.md`
(routed to batch 3 by the 2026-12-11 strategy burndown, taking
`ISSUE_20261105_3d_pane_follows_selection_suite_flakes_under_the_witness_runner.md`
and `ISSUE_20261119_the_first_write_of_a_page_still_opens_every_event_file_to_find_the_next_seq.md`
with it); the batch 1 walk's row 9 (a tree right-click shows nothing while
the pane loads, `ISSUE_20261211_small_findings_of_the_batch_1_walk.md`,
left open by `the_small_findings_of_the_batch_1_walk_are_fixed`); staged by
`batch_2_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261212_batch_2.md`). Baseline:
`integration` with batch 2 merged. Scope: `apps/annotate/` (the exec queue,
`scopeToParts`, the model layer's loading), the "3D pane follows the
selection" and "annotate model in the scene" suites in
`scripts/run_viewer_browser_tests.mjs`, their witness specs, and the one
place in `apps/viewer/views/nav.js` / `topology_app.js` where the tree's
right-click menu returns nothing before `flyoutLoaded`. Do NOT touch the
viewer's grid, Preview, map or deep links (the page handoffs of this batch,
`the_page_says_it_in_the_readers_words` and
`a_valueless_structural_edge_is_on_the_gap_list`, own `apps/viewer/views/topology.js`,
`checklist.js`, `map.js` and the URL writers), a topology file, or
`tolerance_stack/`.

## Why

The pane runs every command the page posts through one serial queue
(`AA.ExecQueue`, `apps/annotate/exec_queue.js`; the `annotate:exec` listener
in `apps/annotate/app.js`). Opening a model posts `isolate parts <the model's
parts>`; `scopeToParts` (`app.js`, about line 395) opens the named parts one
after another and then the rest of the mesh store as faint context, all
inside that one queue entry. Every later `light` waits behind it. Measured
on the real end-stop model (the issue, 2026-11-19): a pin hover posted
15.4 s after the pane opened was drawn at 20.9 s on a quiet box and 34 s
later on a busy one; on the kinematic page a `scene-view` posted behind the
opening took 14.9 s. A reader who hovers the map, the tree or the grid in
the first tens of seconds sees three surfaces light and the scene not at
all, then all at once. The tree's right-click menu (`openRowMenu`) returns
nothing until `flyoutLoaded`, so a right-click in that window opens nothing
and says nothing (batch 1 walk, three tries at 12 to 15 parts loaded, the
fourth at 17 opened it). The same window is why "3D pane follows the
selection" fails one sub-check in about one run in four under load
(`ISSUE_20261105…`, sightings 11-08, 11-10, 11-12, 12-12) and why the
anchors message is sometimes never seen in the whole tier
(`ISSUE_20261212_the_scene_suite_gets_no_anchors_message_in_the_whole_tier_again.md`).

The issue's recommendation, which this handoff takes as its direction: answer
`isolate parts` once the named parts are open, and load the store's context
parts outside the queue. The 11-22 sighting adds that the pane is a
same-origin iframe on the page's own main thread, so the opening work
starves the page too; whatever is built is measured by input latency on the
page, not only by when the light lands.

## Deliverables

1. **`isolate parts` answers when its named parts are open.** The faint
   context parts (the rest of the store) load after the answer, outside the
   queue, in an order and at a pace that leaves the main thread free between
   parts (yield between `loadPart` calls, or load them in the idle callback).
   A `light`, a `scene-view`, a hover or a selection posted while the context
   loads is drawn before the next context part starts. `setLightLayers` and
   `applyLight` on a part that is not open yet must not throw; a light that
   names a part still loading is applied when that part finishes (the issue's
   option 1 question, answered in code).
2. **The window is measured, before and after.** The table the issue has
   (posted → answered for `isolate parts`; posted → drawn for a pin hover; and
   new: the longest main-thread task during the open, and the time from a
   `locator.hover` to the page's own `pointerenter`) is re-measured on the
   real end-stop model from a scratch root, with the three fast tiers idle,
   and printed in the lesson with the commands. Numbers under 1 s for the
   hover row on a quiet box are the target; a result above it is reported,
   not hidden.
3. **The tree's right-click while the pane loads.** `openRowMenu` opens the
   row's items that need no pane at once, and the items that do (View in 3D,
   Edit) appear in the same menu as soon as the pane is loaded. If no item
   can be offered yet, the menu is a single disabled line in everyday words
   ("3D pane still loading"), never nothing. The page's design rules bind:
   one line, no explanation of a feature the reader cannot use.
4. **The two flaky suites wait on the state, not on a settle.** "3D pane
   follows the selection" confirms the nav row it clicks exists and that the
   page's own selection moved before waiting on the pane
   (`ISSUE_20261212_selecting_the_chain_study_in_the_nav_stays_in_sweep_mode_twice_then_passes.md`,
   "Fix shape"); the body-row hover check polls for the light being on rather
   than reading it once; "annotate model in the scene" waits for the anchors
   message rather than a fixed settle. A check that still fails under load
   after this is filed with the measured window, not loosened.
5. **The first write's cold read.** With the open window shortened, re-measure
   the issue's "press → event on disk" row on the pitch plate from a scratch
   copy of the log. If the cold read is still over 2 s through the probe's
   grant, build the issue's option 1 (the served log names each event's
   file, so the first write opens only the files the served log does not
   have; `feature_identity.write_served_log` and `AA.servedLogDoc` agree on
   the field, the fold ignores it). If it is under 2 s, say so in the lesson
   and leave that issue open with the measurement; do not build it.

Sites this reaches: the pane in and out of sweep mode on both models and
every study (the opening path is one), the tree's right-click menu, the
map's and grid's hover into the scene, the two browser suites and their
witnesses, and the batch 1 walk issue's row 9. It does not reach the viewer's
own hover highlighting (page-side, already immediate), the bind form, or the
feature-identity write path beyond item 5.

## Definition of done

- On a page served from a scratch root built from this branch
  (`?topology=vpa_end_stop_v2&pane=1`, and the kinematic study with the
  pane), a hover on a map pin 3 s after the pane starts loading is lit in the
  scene within 1 s on a quiet box, with the filmstrip
  (`node scripts/filmstrip.mjs`) in the lesson's shots folder showing it; the
  before/after table of item 2.
- A right-click on a tree row at 2 s and at 10 s after the pane starts
  loading opens a menu each time (shots of both).
- `node scripts/run_viewer_browser_tests.mjs --only "3D pane follows the selection"`
  and `--only "annotate model in the scene"` green five times each in a row
  on the scratch root, with the default tier running beside them for at
  least one of the five (the load the flake needs); the annotate browser
  check's mock passes (`apps/annotate/run_browser_check.mjs`) green.
- Every guard added or changed has its witness spec (`--unenrolled` prints
  none); the witness runner `--only` for each; default tier once; both fast
  node tiers.
- Lesson (`docs/sessions/lessons/LESSONS_20261212_the_pane_answers_a_hover_while_it_opens.md`):
  the measured table before and after, what was moved out of the queue and
  what stayed, item 5's decision with its number, and which of the three
  issues this resolves, leaves with a measurement, or reopens.
