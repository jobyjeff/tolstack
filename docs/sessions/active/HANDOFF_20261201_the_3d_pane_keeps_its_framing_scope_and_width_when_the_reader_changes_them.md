---
priority: med
depends_on: []
model: opus
hitl: false
---

# HANDOFF 2026-12-01 — the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them: a reset for the orbit point, one framing per width, a scope that survives `isolate off`, and a grid that never leaves the window

Source: triage sweep 2026-12-01, routing four issues about the 3D pane's state
across the reader's own gestures (two of them from Jeff's own notes and walks):

- `docs/issues/ISSUE_20261114_the_3d_pane_has_no_way_to_reset_its_orbit_point.md` (bug/med; Jeff, 2026-11-09)
- `docs/issues/ISSUE_20261201_isolate_off_drops_the_pages_part_scope_and_the_page_never_reposts_it.md` (bug/med)
- `docs/issues/ISSUE_20261201_a_grid_width_remembered_from_a_wider_window_runs_past_a_narrower_one.md` (bug/med; review page row J7)
- `docs/issues/ISSUE_20261130_the_3d_view_keeps_the_side_by_side_framing_so_the_model_sits_in_a_corner.md` (bug/low; read the 12-01 addendum)

Read all four first; each carries its repro and measurements. `opus` because
two of the items are judgement about camera behaviour a reader feels, not
mechanics a test can settle. Baseline: trunk at or after `59b292a2`. Scope:
`apps/annotate/scene.js` (camera, pointer handling), `apps/annotate/app.js`
(`restoreIsolation` and the `camera` / `isolate` verbs), `apps/viewer/topology.css`
and `apps/viewer/topology_app.js` (the side width and its cap only), their
fast tests, and new browser checks in a suite of your own in
`scripts/run_viewer_browser_tests.mjs`. Do NOT edit other suites in that file:
`the_answered_folder_suite_sets_its_own_fetch_order` (active) and
`the_annotate_browser_check_is_green_and_a_tier_runs_it` (staged) own theirs.
Do NOT touch `scripts/browser_runner.mjs` (owned by the active
`the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran`).

## Deliverables

1. **The orbit point can be reset, and a middle-click is not a face click.**
   On 2026-11-09 Jeff got the pane into a state where pan and wheel were "extremely
   insensitive" and asked for "a way to reset the orbit rotation point similar to
   Catia's middle-mouse click". Today `scene.js` (~:306) special-cases only
   `button === 2`, so a middle-click falls through to the pick path and says
   "Pick an element on the left to bind this face to". `camera reset` exists
   only as a console verb (`app.js` ~:868). Deliver: a middle-click sets the
   orbit point to the surface point under the pointer (no point under it:
   leave the target alone) and never picks; and a visible, quiet reset-view
   control in the pane (plus a key, documented in the pane's help) that frames
   the scope. The suggested direction for the orbit point is a raycast to
   the drawn meshes and moving `controls.target` there. Check it fixes the
   "insensitive" pan and wheel (they scale with the target's distance), and say
   so in the lesson.
2. **One framing per width, not two.** At 2560 x 1300 the 3D view loads at a
   far framing (camera (647, −2605, 215)); a 300 px drag of the grid's handle,
   either way, jumps to a close framing (0, −663, 245). **Decision taken here
   (reversible):** the pane refits to its scope when its width changes, unless
   the reader has orbited, panned or zoomed since the last fit. A reader's own
   framing is kept, and the page's never flips between two framings. The rejected
   alternative was "never refit on width", which leaves the side-by-side
   framing in a pane twice as wide, the 11-30 issue's complaint. The pane's
   rule that it keeps its camera while hidden ("its scene, camera and loaded
   meshes stay") is unchanged: hiding is not a width change.
3. **`isolate off` puts back the scope it found.** `restoreIsolation()` sets
   `state.partScope = null`. The scope is the page's (`isolate parts …`, posted
   only on change), so after any isolate is undone the pane has none until the
   reader changes study. Snapshot `state.partScope` with the isolation and
   restore it, as `isolation.restore` already does for visibility. Check the
   other two `partScope = null` sites (`app.js` ~:637, ~:706) and say in the
   lesson which ones are right to clear. The parts row's isolate toggle sends
   the same `isolate off`, so a reader reaches it.
4. **The grid's right edge never leaves the window.** A side width remembered
   at 2560 (1148 px) runs 58 px past a 1440 window's right edge, because
   `.tv__main`'s cap (`topology.css` ~:532, `max-width: calc(100vw - 420px)`)
   is less than the tree (300 px) plus the pane's floor (176 px). Clamp the
   remembered width on read and on window resize against what the tree and
   the pane's floor actually take, measured rather than restated. The lesson
   should say where those two numbers are declared.

## Definition of done

- Browser checks in your own suite, each run with `--only`: a middle-click
  moves the orbit target and writes nothing; the reset control frames the
  scope; at 2560 x 1300 the 3D view's camera after a 300 px handle drag
  equals the camera at load (within a tolerance you state), and an orbit
  before the drag is kept; isolate a part then `isolate off` and the scope's
  parts and looks match the pre-isolate state; at 1440 x 900 with a
  2560-remembered width the grid's right edge is at or inside the window.
- Screenshots at 2560 x 1300 and 1440 x 900 of the 3D view before and after a
  handle drag, in `docs/sessions/lessons/shots/<slug>/`.
- Witness specs for the new guards; default pytest and both fast node tiers
  green in the main checkout.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them.md`):
  the refit rule as built, the two widths' sources, and whether the
  insensitive pan and wheel came from the orbit target's distance.
