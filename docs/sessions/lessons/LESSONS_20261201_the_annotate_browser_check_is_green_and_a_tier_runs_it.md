# Lessons 2026-12-01 — the annotate browser check is green, and a tier runs it

## The three piles (baseline run, unedited file, this branch's base)

One baseline run (446 s, `73/83`, 10 reds) before any edit, then runs on the edited file. The handoff asked for three baseline runs; the first showed the deterministic reds are the same text the inventory issue listed, and a fixed run is the better use of ~6 minutes on a box with other agents on it.

| pile | check | cause | disposition |
|---|---|---|---|
| (a) text | "away from it, picking is off and the gate line says where the pose is" | line now reads `As modelled: frame 80 of 80…` | reads `AA.sweepGateWords` from the page, then `startsWith` |
| (a) | "the Display panel offers exactly the layers the verb parses…" | panel gained **Bound faces** | count = `SWEEP_LAYERS.length + 2`, both settings named (label read from `AA.BOUND_FACES_SETTING_LABEL`) |
| (a) | "the mock's bound face moves its node…; the rest say they have no anchor geometry" | mock nodes are now `a: joint, b: section, c: bound, d: origin` — the **check** was stale, not the app (the model layer anchors by its own rule) | says only that `c` is the one `bound` node and its dot sits on its anchor |
| (a) | "the anchors message is computed for a drawn frame…" | expected `edges` empty-ish and `a` null; the message now carries `a`,`b`,`c` as points, `d` null, two edges | derived from the layer's own state: a node is an array iff it has a dot; an edge is listed iff both ends are arrays |
| (a) | "…and the bind bar is back, with no instruction" | the bar reads `Sweep` / `Display`, not `Help` | names those |
| (a) retired | "the help in sweep mode is about sweep mode, not about binding" | the Display panel holds settings only, there is no help prose (2026-11-24) | retired; the Display-panel check covers the panel |
| (a) retired | "a face clicked with no element selected says what to do, on the notice line" | `Pick an element` is in no app source | retired |
| (a) retired | `proposalPass (reject)` | `.an__proposal` row and its Reject button are gone, and there is **no `reject` verb** | retired whole; its head duplicated the accept pass's |
| (a) trimmed | `proposalPass (accept)` | same bar row gone | head kept (chip, dashed outline, hover, hollow model marker — all still live); the answer is the `accept` verb the form and tree call; the "bar lists the proposal… Accept and Reject" and "title carries the basis" checks retired. Reject/Dismiss writes are pinned by `testFeatureForm` / `testContextMenus` |
| (a) | `correctionPass` | already removed before this handoff (comment in the file) | none |
| (b) load | "pressing play actually moves the sweep" (`0 -> 0`) | fixed 600 ms sleep vs a ~4 fps headless frame counter | now waits (30 s) for the index to move |
| (b) | "out-and-back turns round" (`fps 0`) | fixed 1200 ms sleep | now waits for `direction === -1` |
| (b) | `reducedMotionTimingPass` (`page.goto` timeout in the inventory) | did not reproduce: passed in every run here, and its page clock is virtual | left alone; if it recurs it is the `goto`, not the check |
| (c) other | none | | |

Only the play check was red in the baseline run among (b); out-and-back and reduced motion passed that time.

No witness spec named any retired check: `run_browser_check.mjs` was not a guard source, so there was nothing to remove and the census pin only moved for the new suite.

## Runs after the fixes

Mock passes on the edited file: `79/79` in 327 s (direct), `79/79` in 339 s (through the new suite), and the run the witness makes (below). The printed check count fell 83 → 79 with the retirements above.

## The `[real]` suites

`testFeatureForm` and `testTheMap` now serve the feature-identity log through `servePremiseLog` with a pure `premiseFirstBinding`: of a feature's (or edge's) events only the earliest `bound` one stays, so a later retraction or second take on the live log cannot move the premise. The node-side premise reads (`pilot`, `bound`) come from the same function. Measured on the live log, the pilot's history is three one-shoulder `bound` events chaining by `supersedes`, and the hub clocking has one two-face event — "first bound" is exactly the state those suites' wording describes. `--only` green: form `14/14`, map `32/32`, neither skipped. `testContextMenus` still carries its own copy of the route — filed (`ISSUE_20261201_the_right_click_menus_suite_inlines_…`), it was fenced out.

## The tier

The mock passes are one suite of the whole browser tier, as a wrapper that spawns the file and reads its exit code and `<n>/<m> passed` line (no such line — no browser, a crash — is a fail, not a skip). **It adds ~340 s to the whole browser tier**, measured under the browser slot with a busy box. One guard (+1 declared, +1 enrollable), one spec, pin written back. The spec's mutation is the `placementsFor`-returns-null one: `mockPlacementPass` is the check that sees it. `--real` stays hand-run (`CLAUDE.md` table, `REVIEW_AGENT.md`, the annotate README say so).

## Things the next agent would trip on

- The file is **CRLF on disk and LF in the index** (`core.autocrlf`). An edit script that splits on `\n` leaves `\r` on every line and its string anchors miss; normalise, edit, convert back.
- A killed wrapper child (the 30-minute timeout) hard-kills on Windows and leaves its Chrome; the slot wrapper reaps it at the end of the whole run.
- `pytest -x` in a worktree stops at the deliberate `test_viewer_js_suite` red, ~2,674 tests in; run with `--deselect` for the whole record.

## Rows 1–3 of `ISSUE_20261001_four_sweep_mode_gaps…`

Row 4 is done. That issue's `handoff:` points here, so it will auto-resolve while rows 1–3 are open: carried by `ISSUE_20261201_rows_one_to_three_of_the_four_sweep_mode_gaps_outlive_their_issue.md`. Row 3 (no launcher) looks possibly moot — the viewer has a `sweep` launch and the pane a run picker — but I did not verify it live.
