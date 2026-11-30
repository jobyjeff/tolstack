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
