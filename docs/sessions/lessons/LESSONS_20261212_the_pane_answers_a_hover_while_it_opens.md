# LESSONS 2026-12-12 — the_pane_answers_a_hover_while_it_opens

## How it was measured

Scratch root `data/scratch/pane1212/` (gitignored). Its build is `build.sh`,
which copies the main checkout's inbox and the b2walk root's meshes and
projections, then runs every builder from this worktree with
`--allow-older-tree`. The last rebuild was from `376fe785`, clean, without the
17-minute contact suggestions (`build.sh nocontacts`). Contacts is stamped from
this branch's first commit. The tree's `docs/` is exported into the root
(`git archive HEAD docs`), because the fast tier's worksheet checks read it.

"Before" is `1aee06c8` (this branch's base), exported as
`data/scratch/pane1212/before/` (`git archive 1aee06c8 apps scripts`). It was
served against the same root.

- **Opening timings:** `node data/scratch/pane1212/tools/probe.mjs <code root>
  <data root> <endstop|kin> 3000`, wrapped by `tools/run.sh <before|after>
  <endstop|kin> 3000 <tag>` (one run under the browser slot, summarised; raw
  JSON in `runs/<tag>.json`).
  - It serves the code root's `apps/` and the root's `data/` off one origin,
    the served path with no mock, and opens `?topology=vpa_end_stop_v2&pane=1`
    or `?kinematic=vpa_pitch_linkage_blade_pitch_at_the_stops&pane=1`.
  - 3 s after the pane's iframe is created it hovers, with `locator.hover`,
    the map pin `hub@hub_spindle_bore_axis` (end-stop) or the first body row
    (kinematic).
  - It logs, in the pane: every `annotate:exec` arrival, every `AA.exec`
    start and end, every `_loadPart`, the gate (`ExecQueue.markLoaded`), and
    a 50 ms sample of `__scene.lightState()`, so "lit" means a hover overlay
    is drawn. In both frames it logs `longtask` entries. In the page it logs
    the first `pointerover` on the target.
- **Filmstrip:** `node scripts/filmstrip.mjs --scenario
  data/scratch/pane1212/tools/hover_scenario.mjs --real-time --frames 12
  --interval 1000 --repo data/scratch/pane1212 --out
  docs/sessions/lessons/shots/the_pane_answers_a_hover_while_it_opens --name
  endstop_pin_hover_after`.
  - The before strip ran the same command from the `before/` export's own
    `scripts/filmstrip.mjs`, which serves its own tree.
  - Each frame's probe (`sincePane`, `sceneHover`) is in the `.json` beside
    the PNG.
- **Right-clicks:** `node data/scratch/pane1212/tools/menu_probe.mjs <code
  root> <data root> <shots dir> <before|after> [kin]`.
- **First write:** `node tests/debug_bind_latency_20261119.mjs --only accept
  [--settle] [--annotate <frozen copy>]`.

"Quiet box" means the three fast tiers were idle and nothing else of mine was
running. Other agents' work was not under my control. Every number below is
one run unless a range is given.

## The table, before and after (item 2)

End-stop model, map pin hovered 3–5 s after the pane's iframe is created.
Times are seconds from the iframe's creation.

| | before (`final_before_e`, `before_e2`) | after (`final_after_e`, `after_e3`) |
|---|---:|---:|
| `isolate parts` posted → answered | 9.1 → 41.6; 10.0 → 43.3 | 10.7 → 51.0; 6.7 → 39.2 |
| hover → lit in the scene | **39.8; 38.7 s** | **8.8; 7.3 s** |
| `locator.hover` → the page's `pointerenter` | 509; 510 ms | 525; 549 ms |
| longest main-thread task during the open | 3.5; 4.4 s | 4.1; 4.0 s |
| the pane's gate open (`markLoaded`) | 8.9; 9.5 | 10.2; 6.1 |

Kinematic page (v1, sweep), first body row hovered:

| | before (`final_before_k`, `before_k1`) | after (`final_after_k`, `after_k1`, `after_k2`) |
|---|---:|---:|
| `isolate parts` posted → answered | 10.0 → 48.6; 11.8 → 49.2 | 11.2 → 35.7; 11.1 → 37.2; 12.4 → 39.2 |
| hover → lit in the scene | **19.1; 18.5 s** | **13.9; 11.9; 9.4 s** |
| `locator.hover` → `pointerenter` | 658; 37 ms | 2367; 531; 506 ms |
| longest task | 4.3; 3.8 s | 4.3; 4.2; 4.1 s |

> **Review correction, 2026-12-13.** The two "after" columns mix code states.
> Every number re-derives from `data/scratch/pane1212/runs/<tag>.json`, but
> `after_k1` (written 21:39) and `after_e3` (21:43) predate the commits that
> batch the context (`1d62e2d7`, 21:40) and frame a cold scope early
> (`cf3e1c4d`, 21:48). `after_k1`'s last load at 128.2 s is the
> one-part-at-a-time loader the next section says was replaced. The final
> code's rows are `final_after_e` (8.8 s) and `final_after_k`, `after_k2`
> (13.9 s, 9.4 s).

**Under 1 s was the target. It is not met.** On both models the remainder is
the pane's own boot, before any part, plus the hovered part's load:

- The pane's document is ready 2.5–6.5 s after its scripts are requested at
  0.6 s. It shares the page's thread while the page boots.
- Its gate opens at 6–10.6 s.
- One part takes 3–4 s to open.

None of that is the queue, so it is filed with options:
`ISSUE_20261212_a_hover_in_the_panes_first_seconds_waits_for_its_boot_and_its_first_part.md`.

Two numbers need explaining:

- **The longest task did not shrink** (about 4 s on every run, both trees). It
  is one part's load (normals, face classes, the light's face cuts), not the
  queue. Moving work out of the queue moves when it runs, not how long one
  part's task is.
- **The kinematic page's context finished later after the change.** The last
  load ended at 88–102 s, against 53 s before. Loading the whole store one
  part at a time took 128 s, so it now loads four at a time
  (`AA.CONTEXT_BATCH`). It is background work now, and it gives way to the page
  between batches.

The end-stop filmstrip (`endstop_pin_hover_before.png` / `_after.png`):

- **Before:** the scene stays empty and nothing is lit for 50 s of frames.
- **After:** the hub is drawn with the hover's face at the second frame
  (14 s after the pane appears; the frame-0 setup took 7 s on that run).

## What was moved out of the queue, and what stayed

- **Moved:** the faint context parts (`loadScopeContext`). They load in
  batches of four after `isolate parts` answers. Before each batch the loader
  waits for the queue to empty (`ExecQueue.whenIdle`, new) and for an idle
  callback (timeout `AA.CONTEXT_IDLE_TIMEOUT_MS`). It stops when the scope it
  was started for is no longer the page's, and a restored scope restarts it.
  `window.__sceneContext` = `{loading, left}`.
- **Moved:** the page's `light`, which now runs once the pane has loaded
  (`runAfterLoad`), like the writes (`AA.UNQUEUED_VERBS`). The order of lights
  among themselves is kept.
  - **Why this was needed:** on the end-stop model nearly every part is a
    target of `isolate parts` (the model drawn alone), so answering before the
    context alone made no difference: the first after-run was *worse*,
    101.9 s, with one 55 s task on a loaded box.
  - A light naming a part that is not open is drawn when the part opens:
    `scene._loadPart` re-syncs its overlays, and `onPartLoaded` re-runs
    `applyLight` for a part the light names.
- **Order:** a part the light names opens first (`AA.nextToLoad`), both in
  the target loop and in the context batches.
- **Stayed in the queue:** everything else, `isolate parts`' own targets
  included: `goto`, `sweep`, `scene-view`, `model …`, `hover face`, `edit`.
- **Framing, a decision the handoff did not name:** with the light drawn early
  the canvas was still empty until the scope was framed, after every target
  had loaded (about 40 s). A cold scope, with none of its targets open, is now
  framed on its first part, then framed again over all of them unless the
  reader has moved the camera. That is at most two framings, and the first is
  from an empty canvas. A re-scope with parts already open is unchanged.

## The tree's right-click (item 3), and the batch 1 walk's row 9

Row 9 did not reproduce on either tree. A part row's menu opened at 2 s and
10 s on the end-stop model. On v1's kinematic page it opened at 6–22 s, while
the pane was loading, 17–632 ms after the click, every time. `flyoutLoaded`
(the iframe's own `load` event) is true about a second after the pane appears,
so it was not what held the walk's menu. The likeliest explanation is the
walk's driver: it waited 1.2 s on a thread the pane's loading kept busy, so the
menu opened after the screenshot.

The handoff's fallback was built anyway:

- A part or body row's show/hide items need only the open pane (`canView`):
  they are page state, posted when the pane answers.
- A feature row's items need the loaded pane, so before that it shows one
  unavailable line, "3D pane still loading".
- A menu opened in that window is re-planned in place on the iframe's `load`.

The line is a focusable button with `aria-disabled` rather than `disabled`.
The menu closes on focus leaving it, and a `disabled` button cannot take focus.

`after_menu_part_at_2s.png` and `before_menu_part_at_2s.png` are byte-identical:
the same menu on the same page. The feature-row shots were dropped, because the
probe found no feature row open in the tree to click.

## Item 5 — the first write's cold read: built, with its number

Keep is gone (the form replaced it 2026-11-23). The bore is "suggested" with
two suggested sets, so the menu offers only "Edit faces". The probe's new
`--only accept` falls back to the form: it takes the first suggestion and
ticks. Through the probe's HTTP grant, on a scratch copy of the 214-file log
(Jeff's log: 214 files before and after every run):

| settled page (`--settle`, now also waiting for `__sceneContext`) | cold read | folder calls | press → on disk |
|---|---:|---:|---:|
| before (`--annotate` the frozen copy) | 4.69 s | 447 | 5.5 s |
| after | 0.17 s | 23 | 1.8 s |

The cold read was over 2 s, so option 1 is built:

- `files` ({file name: event id}) in the served log, written by Python's
  `write_served_log` and carried on by `AA.servedLogDoc` from the folder's
  listing.
- `FsaAdapter._primeFromServedLog` opens that one file and takes those events
  as read, so only the unnamed files are opened.
- The field's name is paired by `tests/test_identity_fold_is_paired.py`, and
  no fold reads it.

Unsettled (pressed 64 s into v1's page, the context still loading), the same
step took 17.8 s with 23 folder calls: the fold on a busy thread. That is the
boot issue's, not this one's.

## The three issues

- `ISSUE_20261119_a_hover_waits_behind_the_pane_opening_its_model…`:
  **resolved**, with the table. The window left is filed as
  `ISSUE_20261212_a_hover_in_the_panes_first_seconds…`.
- `ISSUE_20261119_the_first_write_of_a_page_still_opens_every_event_file…`:
  **resolved** (option 1, the numbers above).
- `ISSUE_20261105_3d_pane_follows_selection_suite_flakes_under_the_witness_runner.md`:
  **resolved**: ten runs green, two of them beside the default tier.
- Also touched:
  - The chain-study step (`ISSUE_20261212_selecting_the_chain_study…`):
    **resolved**, fix shape built.
  - The anchors wait (`ISSUE_20261212_the_scene_suite_gets_no_anchors_message…`):
    **left open**. Its red was whole-tier only, which is the review's run.
- The batch 1 walk's issue keeps rows 6 and 7. Row 9 has its addendum.

## Gotchas

- **A heredoc after a bare `cat > /dev/null;` hangs the Bash tool.** The `cat`
  reads stdin until the 2-minute timeout. Twice. Edit with the Edit tool.
- **The pane's light was "drawn" before anyone could see it.** An overlay on a
  part with the camera elsewhere counts as lit in `lightState()`. Only the
  filmstrip showed the empty canvas, so look at a strip, not only a number.
- **A probe that times `light` by its exec measures the wrong thing** once the
  light no longer waits: the exec ends with nothing open and the part lights
  later. Sample the scene's own state.
- **`litLayers()` re-spelled an anchor.** The light-overlay witness spec's
  `find` named `AA.planLightLayers(state.light, resolve)` in `applyLight`. It
  is re-pointed at `function applyLight() {\n  const layers = litLayers();`.
  `test_every_anchor_resolves_to_exactly_one_place` is the check that catches
  it.
- **The 11-19 bind probe is stale for Keep.** `--only keep` finds no control
  now, so use `--only accept`.
- **The scratch root needs `docs/`**, or five `[real]` worksheet checks fail
  ("worksheet must be readable").

## Records

- **Default tier, worktree.** The scratch root's `projections/viewer` and
  `projections/feature-identity` were junctioned into the worktree's
  `data/projections/`, so both JS-suite wrappers ran in full; the junctions
  were removed afterwards.
  - Command: `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs`.
  - Result: **3298 passed, 0 failed, 26 skipped, 5 deselected in 761 s**,
    alone. Over the 10-min budget by 2m41s: the ledger row is recorded and
    the measurement is appended to
    `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - The 26 skips are all data reads:
    - `[real]` frames: the main checkout's projection is from `64acd2a3`;
    - contact suggestions: stamped dirty, from this branch's first commit;
    - no callout-link log in the worktree;
    - the standing pitch-link re-extraction skip.
- **Two default-tier runs ran as load beside the suites, not as the record.**
  Both were red only on the two JS-suite wrappers, reporting `[real]` tiers
  SKIPPED against the main checkout's older projections (the worktree red
  CLAUDE.md names).
- **Fast tiers:**
  - `node apps/annotate/run_tests.cjs`: 348/348, no skips with the junction.
    It reads the worktree's `data/projections` before the main checkout's and
    has no `--repo`.
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/pane1212`:
    652/652, projection paired with `376fe785`.
- **Browser, `--only`, `--repo` the scratch root:**
  - "3D pane follows the selection": 32/32 ten times, in two sets of five,
    each with the default tier beside its second run. The second set ran on
    the final code, the root rebuilt from `376fe785`.
  - "annotate model in the scene": 22/22 ten times, same two sets, with one
    anchors message seen each time.
  - "the annotate pane's browser check": 1/1, its own line 79/79 (the mock
    passes of `apps/annotate/run_browser_check.mjs`).
  - "the right-click menus": 13/13. The suite was not changed; it was run
    because `openRowMenu` was.
  - The whole browser tier is the review's.
- **Witness, one run:** `node scripts/run_mutation_witness_tests.mjs --repo
  C:/workspace/tolstack/data/scratch/pane1212` with `--only` for six spec ids.
  Spec ids, not guard names, because the names hold commas, which `--only`
  splits on.
  - Result: **10/10 WITNESSED** in 26m43s.
  - New specs: `whenIdle`, and the load order plus the unqueued light.
  - Changed specs: the menu guard gains the loading line; the light-overlay
    anchor is re-pointed.
  - Guards whose suite bodies changed: the chain-study step and the anchors
    message.
  - `--unenrolled` lists none of this branch's guards. The annotate pin was
    raised to 348 with both new guards enrolled.
- **Jeff's log:** 214 files before and after every bind-probe run.

## Found on arrival

Nothing: the worktree was clean, and this session wrote nothing into the main
checkout except under `data/scratch/pane1212/`. That folder holds the root,
the probes and the run logs, and is left for the review.
