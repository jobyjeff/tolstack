# LESSONS 2026-11-25 (run 2026-11-30) — the_pane_opening_browser_suites_are_green_every_run

## The cause, one per suite

| suite | cause | reading |
|---|---|---|
| the scene pane reads over HTTP | the handle click had `{ timeout: 5000 }` with its error swallowed, then 5 s for `[open]` | **slow first paint under load**, not a lost message |
| 3D pane follows the selection | the same 5 s handle click; the "abort on `contentWindow` of null" is every step after a pane that never opened | the same |
| annotate model in the scene | not reproduced: green on trunk (which carries `73ef0aee`) on the baseline and in 5 runs | the bare `__lastAnchors.nodes` read now names what is missing |
| the nav-stays witness | the check sat after ~20 nav-driven steps, which failed first on a hidden nav | the check is measured the moment the pane opens |
| the map (nav feature-row click) | not reproduced in 6 runs; the click was unguarded, so a dropped click aborted the suite | clicks wait for the row node to hold still (`clickQuietRow`) and name the row on a miss |

**What showed it.** `openPaneReported` prints the time from the handle click to an
open `<dialog>` on every run. Over ten `--only` runs on the main checkout's
projections, with no other browser in the slot:

- HTTP suite: 4.1, 1.3, **8.9**, 3.6, **7.2** s (and 2.3 s in the first
  instrumented run; 4.1 s from the `git archive` export).
- 3D pane suite: 2.4, 2.4, **5.3**, 2.9, 1.8 s (and 3.1 s in the first run).

Three of the ten went past the old 5 s click budget. The old code would have
failed all three, silently, exactly the way the 2026-11-24 runs did, and the
review's 10/10 was simply a run that came in under it.

> **Correction (review, 2026-11-30).** The printed number is not the click's
> time. `openPaneReported` starts its clock before the `#pane-handle:visible`
> wait and stops it when `[open]` appears, so it covers the visibility wait,
> the click's actionability checks *and* the open. The old code gave the click
> 5 s and then the open a further 5 s, so a total over 5 s fails only when the
> click alone took more than 5 s. With the click measured at ~3.5–4 s on a quiet
> box, the 5.3 s run would probably have passed. The 8.9 s and 7.2 s runs are
> the likely failures. "Would have failed all three" is not shown by these
> numbers. The cause and the fix stand either way: a click budget sitting near
> the measured click time, with its failure swallowed.

**Why a click takes seconds.** A throwaway probe sampled the handle's box on
every `requestAnimationFrame` for 3 s before the click. It sat at one rect, so
the handle is not moving. Frame gaps ran up to 300–533 ms. A CPU profile of the
same window (CDP `Profiler`) was ~3.0 s idle, ~1.2 s "(program)", and almost no
JavaScript. So the page's own scripts are done once `div.kmverdict` is up, and
the renderer (layout, paint and compositing of the kinematic page at 2400×1000
in a CPU-capped headless Chrome) holds the frames. Playwright's actionability
checks (stable box over two frames, hit test) each cost a frame, so the click
alone took ~3.5–4 s on a quiet box. The wait genuinely needs longer than 5 s
under load. The suites now use the shared helper's 15 s `noWaitAfter` click
(`openPaneByHandle` always had it, and the scene suite that used it never
reddened at the open), and the time is printed every run, so a creeping
number is visible before it crosses 15 s.

## What changed

- `paneWaits(page, label, timeout)` returns the suite's own `inPane` / `until`
  / `untilShell`. A lapse prints `WAIT LAPSED after Ns: <the predicate's source>`,
  then `saw:` (the handle's armed/visible, `flyoutOpen`, the iframe's src and
  `contentWindow`, the head line, and the pane's readyState, mode, selection,
  sweep, model, scene, `__lastInspect`, `__lastAnchors` and banner), then the
  pane console's last 8 lines and page errors.
- `{ quiet: true }` is for a poll that is expected to lapse and is retried (the
  3D suite's body-hover loop). Without it the first run printed two expected
  lapses, and each snapshot slowed the loop.
- Widened to the two unfenced suites with the same 5–10 s click ("the Preview
  from the scene", "the tree holds still"). The feature-form and right-click
  suites are fenced to sibling handoffs and filed:
  `ISSUE_20261130_the_form_and_menu_suites_still_click_the_pane_handle_on_a_ten_second_budget.md`.

## Gotchas

- A Python edit script written through a Bash heredoc turns `\u001b` inside a
  normal (non-raw) string into a literal ESC byte in the `.mjs`. `node --check`
  passes it. `grep -c $'\x1b'` finds it. Fixing it with `sed` mangled it twice
  before an `Edit` of the freshly re-read line worked.
- The fast viewer tier's `[real]` half refuses the main checkout's projection
  today, because `kinematic/kinematic_studies.json` is stamped `dirty: true`
  (built 2026-11-25 from `2a4e62d0`). Filed:
  `ISSUE_20261130_the_main_checkouts_kinematic_projection_is_stamped_dirty.md`.
  The browser tier does not check that stamp. I did not rebuild the shared
  projections: a rebuild rewrites them under any other agent's in-flight run.

## Runs

All runs used `--repo C:/workspace/tolstack` (the main checkout's projections,
master `f6001f0a`). Each run took the slot alone.

| what | tree | result | time |
|---|---|---|---|
| baseline `--only` HTTP / 3D pane / scene / map | trunk + branch base | 10/10, 30/30, 22/22, 32/32 | 72, 106, 58, 108 s |
| first instrumented round, the same four | `de922ea6` | all green | 60, 183, 75, 118 s |
| HTTP ×5 | `879d3fd1` | 10/10 every run | 66, 63, 68, 212 (slot wait), 80 s |
| 3D pane ×5 | `879d3fd1` | 30/30 every run | 129, 123, 117, 125, 109 s |
| scene ×5 | `879d3fd1` | 22/22 every run | 94, 75, 77, 74, 61 s |
| map ×5 | `879d3fd1` | 32/32 every run | 106, 106, 116, 113, 117 s |
| HTTP from a `git archive` export of `879d3fd1` (`data/scratch/pobs`, `node_modules` junction) | `879d3fd1` | 10/10 | 60.8 s |
| witness `--only "[real] the nav stays beside the open pane -- it is what drives it"` | `879d3fd1` | **WITNESSED** | 7m16s |
| the Preview from the scene; the tree holds still (`--only`, after the widening) | `ea2c5926` | 8/8; 4/4 | 8, 64 s |
| whole browser tier | `879d3fd1` (the runner as read at start) | **46/46**, 958 checks, no skips | 2164 s (over the 30-min budget; appended to `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`) |
| default pytest (worktree, serial) | `879d3fd1` | 2621 passed, 1 skipped, 1 failed: `test_viewer_js_suite`, the documented worktree red | 476 s |
| `node apps/annotate/run_tests.cjs` | `879d3fd1` | 329/329 | |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | `879d3fd1` | 517/518, node-fs tier SKIPPED: the dirty kinematic stamp above | |

The whole tier ran on the runner as of `879d3fd1`. `ea2c5926` changed only the
two suites in the row above it, which were then run `--only`. No red was seen in
any run, so the deliverable-1 lapse output has not yet caught a failure. What it
caught on green runs is the handle-to-open times above. A future red prints its
own cause.
