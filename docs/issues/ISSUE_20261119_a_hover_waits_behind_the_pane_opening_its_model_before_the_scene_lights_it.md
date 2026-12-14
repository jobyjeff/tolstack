---
type: bug
priority: med
status: resolved
class: serial_queue_head_of_line_blocking
defer_until: 2026-12-22
resolution: deferred 2026-11-21 (triage) -- med beyond tolstack's budget of 3 (spent on the three batch-merge handoffs plus one unroutable high); a design call with options, re-triage on wake | woke 2026-12-08 -- date trigger passed; re-triaged (triage 2026-12-08): med beyond tolstack's budget of 3 (spent: tree_holds_still, clocking bolts, fixture drift); deferred to 2026-12-22 | resolved 2026-12-12 by the_pane_answers_a_hover_while_it_opens -- options 1 and 2 both built; the window left is the pane's boot, filed as ISSUE_20261212_a_hover_in_the_panes_first_seconds_waits_for_its_boot_and_its_first_part
area: annotate/exec-queue
audience: strategy
reporter: agent
found_by: docs/sessions/HANDOFF_20261119_the_map_pin_hover_lights_its_bound_face_in_the_scene.md
---

# A hover waits behind the pane opening its model before the scene lights it

The 3D pane runs every command the page posts through one serial queue
(`AA.ExecQueue`, `apps/annotate/exec_queue.js`; `apps/annotate/app.js`'s
`annotate:exec` listener). Opening a model posts `isolate parts <the model's
parts>`, and `scopeToParts` opens the named parts one after another and then
**the rest of the mesh store** as faint context, all inside that one queue
entry. Every later `light` (the page's hover and selection) waits for it.

Measured on the real end-stop model (`vpa_end_stop_v2`), main checkout's data,
by timing each `loadPart` and each `annotate:exec` / `annotate:result` from the
map suite (2026-11-19):

| run | `isolate parts` posted → answered | a pin hover posted → drawn in the scene |
|---|---:|---:|
| quiet box | 3.0 s → 20.9 s | 15.4 s → 20.9 s (5.5 s) |
| busy box | 23.8 s → ~110 s (one part alone 25.5 s) | 76.0 s → 109.9 s (34 s) |

So for the first tens of seconds after the pane opens, hovering anything on
the map, the tree or the grid lights the page's three surfaces at once and the
scene not at all, then all at once later. Nothing tells the reader the pane is
still opening.

Not a regression: the queue and `scopeToParts` were unchanged across the
window in which the map suite's pin-hover check went red; that check was
fixed by waiting for the queue to drain (the handoff above). This is the
product side the check was hiding.

**Options** (a design call, so strategy's):

1. Let `light` skip the queue. It sets `state.light` and redraws overlays.
   Whether `setLightLayers` tolerates a part that is not open yet is
   unchecked. `applyLight` would also need re-running when each part finishes
   loading.
2. Answer `isolate parts` once the named parts are open, and load the store's
   context parts outside the queue.
3. Show that the pane is still opening, in the pane's status word.

Recommendation: 2. It is what made the wait long, and both 1 and 3 leave a
queue that is tens of seconds deep. The staged
`a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_it_waits`
measures bind latency on the same pane. If its timing table finds a press
waiting in this queue, this issue is the same cause.

## Sighting 2026-11-22 -- a_body_row_in_the_nav_takes_a_resting_hover_every_time

The same queue, on the kinematic page (v1, the pitch linkage's sweep, main
checkout's data, `--only "3D pane follows"`). After the run's bodies were up
(`__sweep.bodies`, 0.5 s) a `scene-view` posted behind everything the page had
posted took **14.9 s** to be answered. A body row hovered in that window was not
lit in the scene for the whole 20 s the check allows.

New here: the wait is not only the `light` queued. The pane is a same-origin
iframe, so it runs on **the page's own main thread**, and the opening work
(a CPU profile over the window: `_loadPart` 2.8 s, `classifyFaces` 2.7 s,
`setLightLayers`/`AA.faceSubGeometry` 1.3 s, three.js `render` 2.6 s, long
tasks of 0.3-3.1 s back to back) starves the page too: Playwright's
`locator.hover` stalled at "performing hover action" (the input event was not
acknowledged) and a 1.5 s `waitForFunction` poll returned after 15 s. A reader
would feel the whole page, nav included, lag for those seconds. So option 2
shortens the queue but, if the context parts still load on this thread, not
the lag; whatever is chosen should be measured by input latency on the page,
not only by when the light lands.

## Strategy disposition, 2026-12-11 (burndown #8)

Routed to batch 3 (named in the batch 2 reviewer's handoff): the one thing here a reader hits today. For tens of seconds after the pane opens a hover lights nothing and a tree right-click shows nothing. Takes the 3D-pane suite's flake and the first-write timing with it.

## Resolved 2026-12-12 -- the_pane_answers_a_hover_while_it_opens

Both options were built, not one. Option 2 alone did not help on the end-stop
model: there the model's own parts are the scope's targets, so `isolate parts`
was still 30 s of loads.

- `isolate parts` answers once its named parts are open. The faint rest loads
  after it, outside the queue, four at a time, each batch waiting for the
  queue to empty and for an idle turn (`loadScopeContext`).
- The page's `light` runs once the pane has loaded, not behind the queue
  (`AA.UNQUEUED_VERBS`). A part the light names opens first
  (`AA.nextToLoad`), and a part opened after the light arrived is drawn lit.
- A cold scope is framed on its first part, then again over all of them
  unless the reader has moved the camera. Before this the canvas stood empty
  until every part was open.

A pin hovered 3-5 s after the pane's iframe appears, served from a scratch root
on a quiet box, hover to lit in the scene:

| | before | after |
|---|---:|---:|
| end-stop model, map pin | 38.7-45.7 s | 7.3-9.0 s |
| kinematic page, body row | 18.5-19.1 s | 9.4-13.9 s |

What is left is the pane's boot (its gate opens 6-10 s after the iframe
appears) and the lit part's own load (3-4 s). That is
`ISSUE_20261212_a_hover_in_the_panes_first_seconds_waits_for_its_boot_and_its_first_part.md`.
The lesson (`LESSONS_20261212_the_pane_answers_a_hover_while_it_opens.md`)
has the commands.
