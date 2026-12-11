# Lessons — the_display_buttons_act_and_the_active_path_is_one_heavy_line (2026-12-10)

Jeff's note `20261210T143025_hu14bf`: on v2's kinematic study the lit part was
"extremely subtle", in "multiple levels of brightness", its lit edges did not
"trace a complete, continuous path", and "Unused: dimmed/hidden, Collapse
Assemblies etc do nothing when clicked". Plan lines A5 and A6.

Shots: `shots/the_display_buttons_act_and_the_active_path_is_one_heavy_line/`
-- `before_<study>_{full,half}.png` and `after_<study>_{full,half}.png` for each
of v2's four studies at 1900 × 1150 and 950 × 575, `after_<study>_half_map.png`
(the map region alone at half), `<tag>_<study>_unused_hidden.png`, the
filmstrip of the Unused toggle (`unused_toggle.png`), and the probe's own logs
(`before_log.txt`, `after_log.txt`). The probe is
`tests/debug_display_buttons_20261210.mjs` (hand-run).

## The cause of the isolated lit edges

Two causes, and neither was the lit set.

1. **Nothing on the map was ever drawn lit.** The map (2026-11-16) gave a
   kinematic study's off-route entities `map__quiet` (opacity .35,
   `f75fb5e3`, 2026-11-23) and left the route at its *resting* ink: a
   connector at stroke-opacity .55, a jumper .55, an extension line .45. A
   connector **between two bodies** is drawn heavier by design (.85, width 4)
   whatever is selected. So the brightest lines on Jeff's screenshot -- the
   piston cover to the upper piston head, the gas-spring mount to the lower
   head and to the piston body -- were cross-body connectors, lit or not, and
   they connect to nothing lit because "lit" was not what made them bright.
   Measured before: edges at four stroke opacities (0.19, 0.3, 0.55, 0.85 --
   the handoff's 0.45/0.55/0.85/1.0 counted the stroke alone, not times the
   group's .35), boxes and pins at 0.35 and 1. A **chain study dimmed
   nothing at all**: `quietOffRoute` was called with `ctx.stack ? ctx.lit :
   null`, so on the three chain studies every map element was at full
   strength.
2. **The lit set is continuous in the walk but not on the map.** A topology
   node two parts share (a seat, a face one part sits on) is one node in the
   walk, so `VA.studyLitSet` / `VA.kinematicLitSet` run through it with no
   edge. The map draws that node as a feature on each part and an interface
   between them -- and that interface is not a topology edge, so it was never
   in the lit set. Measured on the real projection (before the fix, the route
   by `VA.mapRouteKeys`, pieces by shared features): the feather-stop study
   in 4 pieces, travel between end stops in 3, the kinematic study in 10.
   Closing the route over every interface whose ends are all lit features
   (the map's twin of `VA.closeLitSet`) makes **every study on both models
   one piece** -- all 28 that sum, checked in the page against the real projection
   (v2's 4, v1's 24). No study's rows form two chains or a branch on the map.

## What changed

- `apps/viewer/views/map.js`: `VA.mapRouteKeys` closes over interfaces and
  adds each route feature's part, every assembly round it and its body. The
  map reads a chain study's lit set (`VA.studyLitSet`) as well as a kinematic
  page's; every registered entity wears `map__lit` or `map__unlit`; the svg
  says the study's kind (`tv__map--route-chain|kinematic`) and
  `tv__map--unlit-hidden` under Unused: hidden. `onMapView` reports each view.
- `apps/viewer/map.css` + `style.css` `:root`: two strengths, two numbers --
  `--map-route-width` (9 world units; the hover's lead was 5.5) and
  `--map-unlit` (.22). The route wears the study's kind's `--group-*` (chain
  purple, kinematic the accent), as the grid's bracket does. Off the route
  every mark is drawn at its full ink and the whole mark at `--map-unlit`, so
  a between-bodies connector, a jumper, a pin, a box and a name dim to one
  level. Hidden is `visibility: hidden` + no pointer, so nothing moves.
- `views/topology.js` + `topology_app.js`: `VA.gridAssemblyFolds` (does
  folding every assembly change the grid's rows; is any row a fold), measured
  at the pane's paint into `VA.lastTopoRender.assemblyFolds`; the toolbar draws
  Collapse / Expand all only where they act and is drawn again when that
  answer changes. Fit is last on the bar and hidden (in place) while the map
  is at its fit.

## The toolbar, button by button (v2, real projection)

| Button | Before (2026-12-10, measured) | After |
| --- | --- | --- |
| Rows: Comfortable / Compact | acts: the rows get shorter | unchanged |
| Rows: labelled / values only | acts: the rows' names empty | unchanged |
| Fit | drawn always; at the first paint the map is already at its fit, so a click changed nothing | shown only once the map is off its fit; last on the bar so hiding it leaves no hole |
| Side by side · 3D · DAG | drawn only while the 3D pane is open; the pressed one names the view that is on | unchanged (its own suite, "the grid's handle in every view", still covers it) |
| Unused: dimmed / hidden | the label cycled and **nothing on the map changed** (every path/line/rect/g identical); the grid already lists only the study's rows, so "hidden" changed no row either | the map's unlit part dims to one level / is not drawn, in place |
| Collapse assemblies / Expand all | drawn on every model with an assembly; on all four v2 studies a click changed nothing (the three chains run through no assembly row; a kinematic stack folds no assembly by design) | drawn only where it acts: on v2's whole model Collapse 151 → 119 rows, then only Expand all, back to 151 |
| Groups (n of 3) | acts: hides districts / outlines / boxes | unchanged |
| View (palette) | acts | unchanged |
| View in 3D → | on a chain study with a meshed part | unchanged |

## When each dead control stopped working, and why the tests did not notice

- **Unused** was born working (`49a01088`, 2026-10-26): it dimmed or hid the
  *rails*. The rails retired in `68050619` (2026-11-17,
  `the_map_is_the_only_drawing_and_classic_retires`) and the map that
  replaced them never read `unlitStyle`; `f75fb5e3` (2026-11-23) added the
  map's quieting without it. From 2026-11-17 the button changed only its own
  word (and the 3D scene's copy). The browser check that clicks it
  ("kinematic study page", 2026-10-26) asserts the **label**, the grid's
  rows and the connectedness of `VA.bandLayout`'s walk -- a pure function
  of the lit set -- and never what the region draws. So it stayed green.
- **Collapse assemblies** never acted on a v2 study (`54b4cb1a`, 2026-11-14:
  `gridPlan` ignored the fold for a kinematic stack from birth, and v2's
  chains, authored later, run through no assembly). Its tests render the
  toolbar and call `onclick` on a fixture, never compare rows on a study.
- **The lit edges**: the fast-tier `[real]` check asserted the route's keys
  ("a contributor's dimension is on the route", "some of the model is off
  the route"), never that the route is one piece on the map or that it is
  drawn brighter than what is off it.

The new suite ("a study's route and the toolbar's buttons") reads computed
styles and clicks every button on the real projection; that is the class of
check that was missing.

## Things worth knowing

- **The main checkout's projections were stale against this tree** (built
  from an older integration: `zone_rules.py`, `model_review.py` moved), so
  `[real]` refused them. A review's scratch root built the same day
  (`data/scratch/own1210`) paired with this tree; I copied it to
  `data/scratch/db1210` (robocopy `/XJ`, ~35 s, 1.1 GB) rather than rebuild.
  Every `[real]` run here is against that copy.
- A **comma selector** (`all(root, "a, b")`) and an attribute selector
  (`[data-map-kind]`) return nothing in `run_tests.cjs`'s DOM shim; select by
  one class at a time.
- **Playwright's `locator.click` waits for visibility**, so a check that
  clicks Fit when the map is already fitted now hangs; the served-mode
  suite's `hoverMapMark` clicks it through the DOM instead.
- The kinematic route lights most of v2 (73 of 176 edges): its lit set is
  the contributors, the bands they borrow, both stop chains and the bridge
  between them. That is the lit set's definition, not the map's.
- At **half of Jeff's window** the map region is about 120 px wide, before
  and after this change: filed as
  `ISSUE_20261210_at_half_of_jeffs_window_the_map_region_is_a_strip_120px_wide.md`.
  In `after_<study>_half_map.png` the route is still told from the rest, but
  nothing in that strip is legible.

## Left open

- A chain study's order along its route (its ordinals) is not drawn: kept
  as the open half of the row in `ISSUE_20261116_what_the_map_does_not_draw_yet.md`.
- Folding an assembly inside a kinematic stack: the row already in
  `ISSUE_20261114_assembly_folding_left_out_of_three_surfaces.md`, with a
  dated addendum (the buttons are now absent there for that reason).
- The handoff's definition of done asked "Collapse assemblies changes the
  grid's rows" for each of v2's four studies. On none of them can it: so it
  is not drawn on them, per deliverable 1, and the whole model is where the
  suite clicks it.

## Verification record

All in this worktree; `[real]` data from `data/scratch/db1210` (a copy of a
root paired with this tree, see above).

- Default tier: `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs`
  -- 3202 passed, 2 failed, 23 skipped, 595 s (ledger row recorded, inside
  budget). The two failures are `test_viewer_js_suite_is_green` and
  `test_annotate_js_suite_is_green`, both refusing the main checkout's
  projection as built from an older tree (the worktree's deliberate red);
  the 23 skips are python `[real]` checks on the same stale main-checkout
  data (`frames.json`, `contact_suggestions.json`) and one absent mesh
  re-extraction. This change touches no python.
- Fast tiers against the paired root: `node apps/viewer/run_tests.cjs --repo
  <db1210>` 637/637; `node apps/annotate/run_tests.cjs --repo <db1210>` 341/341.
- Browser `--only`, each green: the new suite (8/8), "the map (the counts"
  32/32, "the DAG zoom, Fit" 35/35, "served mode" 15/15 (its Fit click
  changed), "kinematic study page" 22/22, "the Groups switches" 11/11,
  "topology http" 158/158, "the model drawn alone" 25/25.
- Witness, `--repo <db1210>`, the nine new specs: 9/9 witnessed (the
  whole-model fold guard after its clicks were made non-throwing; first run
  8/9, "the tier never reached the witness").
- Not run: the whole browser tier and the `--changed-since` gate (review's).
