# LESSONS 2026-12-01 — the binding form keeps its width, the view stays put, one instance glows

Handoff: `docs/sessions/active/HANDOFF_20261201_the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows.md`
(Jeff's note `20261201T180553_55uobx`). Worked 2026-12-01/02.
Browser suite: "the binding form keeps its width, the view stays put and one
instance glows (…)", seven checks plus its skip line, each check with a spec.

## The cause of each, in one line

1. **Width:** the nav's divider measured and wrote `#navtree` only
   (`navWidthNow`, `applyNavWidth`). While a form is open the tree is
   `display: none`, so a drag grew the hidden tree, and `#navform` stayed at
   the stylesheet's fixed 300 px.
2. **Camera:** `cmdArm` called `frameOccurrences` on the feature's part, and
   `disarmPick` put back the camera it found when the form opened. So the
   view jumped as the form opened, and a tick or an X threw away any orbit
   made in between.
3. **Glow:** `scene._drawWash` hung the pre-selection's wash and outline
   under every node `_occurrenceNodes` returns. The pick knew which
   occurrence it hit (`pick().occurrence`), and nothing passed it on.

All three reproduced by the new suite on `integration` `23649275` (an export
with this branch's runner copied in): **0/7**. Its own log there: the drag
took the tree to `460px` while the form stayed 300. The camera went from
(−431, −478, 422) to (0, −721, 39) on open and back on the X, and an orbit
made in a form was thrown away on the tick. The glow lit 5 of the pitch arm's
5 occurrences. On this branch: **7/7**.

## Where each width and the option are stored

- The tree: `state.navWidth`, in `localStorage` under `VA.NAV_WIDTH_KEY`
  (`tolstack.viewer.navWidth`), as before.
- The form: `state.formWidth`, in `localStorage` under `VA.FORM_WIDTH_KEY`
  (`tolstack.viewer.formWidth`, new). It uses the nav's clamp (floor 260, cap
  half the window) and is written onto `#navform` at boot and on every drag.
  So the next form opens at it, in this session and after a reload. With
  nothing stored, the stylesheet's 300 px stands.
- The nav's divider decides by what has the column. `resizeFrom` returns
  `kind: "form"` while `form` is set, and `rememberWidth` now keys on what
  the drag resized (`from`), not on the divider's spec.
- The option: `state.bindFraming` in the pane, in `localStorage` under
  `AA.PREF_KEYS.bindFraming` (`tolstack.annotate.bindFraming`), default
  `AA.DEFAULT_BIND_FRAMING = false`. It is a box, **Frame the part being
  bound**, in the pane's Display settings (both panels, bind and sweep
  mode), and a verb, `bind-framing [on|off]`. The pane reads it when a form
  opens: the arm records `framed`, so flipping it mid-form changes the next
  form, not this one.

## Every path that moved the camera during binding, and what each does now

| path | before | now (option off / on) |
|---|---|---|
| `cmdArm` → `frameOccurrences(anchoredOccurrences([targets[0]]))` | framed the part's anchored occurrence | off: nothing / on: as before |
| `cmdArm` → `loadPart` of a part not yet open → `scene.frameParts()` (bind mode only; sweep mode never framed on load) | framed every open part | off: the loads run under `scene.withoutFraming` / on: as before (the arm then frames anyway) |
| `switchArmedPart` (the end's other part) → `frameOccurrences` | framed it | off: nothing / on: as before (follows the arm's `framed`) |
| `disarmPick` (✓, ✕, Esc, Next, a write that ends the edit) → `setCameraState(a.restore.camera)` | put the opening camera back | off: nothing, so the reader's camera stays / on: as before |
| `hoverFace` (a form line hovered) on a part not open → load, then `setCameraState(camera)` | camera kept | unchanged |
| opening the form selects the feature row first → `model select` and the scope | no camera change (measured: with the option off the camera is identical to 0.01 mm through open, a face click and the X) | unchanged |

Not reached from the form, and left alone: `inspect feature`'s framing of a
selected suggestion (the pane's hidden rail), `frame-contact`, and
`camera face` (the shell's tree no longer posts it). The bind-mode load path
is not witnessed. Every part of the 3D view is already open when a form
arms, so on the real models the mutation has nothing to load. It stays as
code that is only reasoned about.

## The glow, and what was deliberate

The suite's old guard said so in as many words: "a hover over the armed
part's face pre-selects it: a tint and an outline **on every occurrence**, the
crosshair, and the state line names the face" (`testAnnotateArmedPick`, from
`a_face_is_picked_the_way_cad_picks_it`, 2026-10-29). Its handoff's
deliverable 5 does not ask for every occurrence. The test's name is the only
place it is stated. The guard is renamed "on the occurrence under the
pointer", and its spec is re-keyed.

`docs/ANNOTATION_SURFACE.md`'s "hover a candidate row" row says the row's
wash lights the face "on every drawn occurrence of its part". That is a
**list** hover (`scene.washFace`, a form line or a rail row). It names a
part's face and no occurrence, so it still lights them all. So does the set's
tint (`highlightFaces` colours the shared geometry), and so does a bound face
(`markFace`, one overlay per occurrence). Measured on v1: 18 bound marks on
parts drawn more than once, each on every occurrence. Only the pointer's
pre-selection names one occurrence, so only it lights one. A pre-selection
made by hand with no `occurrence` (`scene.preselect(face)` from a harness)
still lights every occurrence. `preselected()` now reports `occurrence`.

## Things that cost time

- **v2 draws no part twice.** The model drawn alone is the end stop, and
  every part in it has one placement (`drawnPlacements(sha).length === 1` for
  all 107 editable features). The glow check opens v1, where the pitch arm is
  drawn once per blade. It prefers `pitch_arm@…`, because the first repeated
  feature found was a washer drawn 29 times, too small for the grid search to
  hit.
- **`index.aliases` is a wrapper.** `resolveMeshIdentifier` wants
  `index.aliases.aliases || index.aliases`, as the other suites pass it.
  Passing the wrapper resolved nothing, and every part read as drawn 0 times.
- **Opening every part's row in one `evaluate` loop opens two.** Each click
  redraws the tree. The loop now clicks one twisty, waits 150 ms, and looks
  again (`openEveryPart`). That took the editable count from 12 to 107.
- **A baseline run needs the new verb to be optional.** `bind-framing` throws
  "unknown verb" on the old pane, which would have aborted the suite before
  its camera checks. The suite's `framing()` helper returns null there, so the
  reproduction reports all seven checks.
- The node edit scripts must normalise CRLF: `app.js`, `scene.js` and the
  runner are CRLF in the working tree, and a needle with `\n` matches nothing.

## Before and after on the merged page (shots/the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows/)

The page was served on the drawing-checker mount's layout, from the
`integration` export (`before`) and from this branch (`after`), at
2560 × 1300 and 3840 × 2160. The measurements are in `<size>_<tag>_facts.json`
beside the shots. Both sizes agree:

| | before | after |
|---|---|---|
| a 220 px drag with the form open (`1_form_dragged`) | form 300, hidden tree set to 480px | form 520, tree untouched |
| after the X (`1_tree_after_x`) | tree 480 | tree 300 |
| camera on open, v2 | (−5, −703, 248) → (−5, −481, 118) at 2560; → (−5, −436, 118) at 3840 | unchanged at both |
| pitch arm hovered, v1 (`3_glow`) | 5 of 5 occurrences lit (five yellow rings) | 1 of 5 (one ring) |

Item 2's filmstrips (`<size>_<tag>_2_form_open_filmstrip.png`, the probe
per frame in the `.json`) were filmed in real time. The jump is one frame,
not an animation, and a stepped clock would freeze the pane's own loads.
The frames came out about 3 s apart at 2560 and 7 s apart at 3840, not the
250 ms asked, because each screenshot took that long on a busy box. Before
the change the camera changes between frames 1 and 2 and holds. After it,
all 8 frames carry the same camera. The 3840 `before` strip timed out once
while the witness run was starting and passed on a rerun.

## The exploratory click-around (`2560_walk_walk_<n>_form|tree.png`, `2560_walk_facts.json`)

Five forms on v2, one per part: hub, tangential link mount, gas-spring
mount, piston cover, sealed bushing. Each was opened, the bar dragged with
the form open, an orbit made, a face clicked, the X pressed, the bar
dragged with the tree showing, and an orbit made before the next. Every
form opened at the width the last form was dragged to: 300 → 380, then 380
→ 320 → 400 → 340 → 420. The tree kept its own width, 300 and 260 by turns.
The camera was the same before and after every open. Every orbit made in a
form was still there after the X. No page errors.

Noticed, and not asked about:

- At the tree's 260 px floor, long part and feature names wrap onto two
  lines (`walk_5_tree`). They stay readable, and the floor predates this
  change.
- The banner "Data is older than the latest code — needs a rebuild" is on
  every shot. The main checkout's projections were built from an older tree.
  That is not this change.

## What was run (from the runs' own output)

- Fast tiers: `node apps/annotate/run_tests.cjs` 335/335;
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` 623/623.
- Browser, from this worktree (`--repo C:/workspace/tolstack`, a
  `node_modules` junction), one `--only` each, all PASS:
  - the new suite: 7/7. The same suite on the `integration` export was 0/7.
  - "annotate armed pick": 18/18.
  - "annotate rail holds still": 9/9.
  - "a feature's form": 14/14.
  - "the right-click menus": 12/12.
  - "the tree holds still": 5/5.
  - "the annotate pane's browser check": 1/1, 362 s.
- Witness, one invocation with ten `--only`: the seven new specs, the
  re-keyed hover spec, the two re-anchored arm specs and the fast spec. 9/10
  witnessed, 10/10 reached, in 23m12s. **The fast spec was NOT WITNESSED,
  "red before the mutation"**, because `--repo` at the main checkout
  reddens every fast entry (the memory note on paired roots). I witnessed it
  by hand instead: with the mutation applied, `node apps/viewer/run_tests.cjs
  --repo C:/workspace/tolstack` printed `FAIL  a feature's form keeps its own
  width under its own key, …`. Reverted, it passed again (below).

  > **Review correction (2026-12-02).** The list above names eleven specs
  > (7 + 1 + 2 + 1), and the run had ten `--only`. The run's own ledger row
  > (`suite_times.jsonl`, 2026-12-02T08:49:30Z, tier `partial`) names them:
  > the two re-anchored arm specs, the seven new browser specs and the fast
  > spec. The re-keyed hover spec
  > (`browser__a-hover-over-the-armed-part-s-face-pre-selects-it-a-tint__437ddf2a`)
  > was not in it. Its mutation is unchanged by the re-key (only `expect_red`
  > and the note moved). The review's record says what checked it.
- Default pytest, in this worktree, serially: 2 failed, 2729 passed,
  1 skipped, 534 s (recorded, inside budget). Both failures are this
  worktree's own and match the previous lesson:
  - `test_viewer_js_suite`'s node-fs skip. The same tier is green with
    `--repo`.
  - `test_the_issue_each_mutation_cites_is_in_the_tree`. Integration's spec
    `…mock-browser-check-passes-in-full-ev__43e290e5` cites an issue whose
    path runs past `MAX_PATH` under this worktree's long name.
- Not run: the whole browser tier and the witness `--changed-since` gate
  (both the review's).
- **The shared projection moved under this session.** After the runs above,
  `data/projections/viewer` was rebuilt from another tree (`7dbab637`),
  presumably by another session. Its inputs differ from this branch's in two
  files that this change does not touch: `docs/tolerance_stacks/hardware_entries.json`
  and `docs/topologies/topology_vpa_end_stop_v2.json`. So the last
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`
  (the hand witness's revert run) reads `522/523, 1 TIER SKIPPED`. The `[real]`
  tier refuses the projection instead of passing on it. The 623/623 above
  ran against a paired projection, earlier in the session. I did not rebuild
  shared data from this worktree. The review's run, after its merge and a
  rebuild in the main checkout, is the one that counts here.

## The fix round (2026-12-02): the tree's held press

The review (`REVIEW_20261202_…`, REQUEST CHANGES) found the merged tree's
whole browser tier red twice on one check of "the tree holds still": "[real]
two presses 450 ms apart in the pane's first seconds, … both land". Its DIAG
read `afterFirst 1, afterSecond 1`: the second press did not seem to close
the part.

**Cause:** the check read the fold a fixed 450 ms after the second release.
A close takes effect only when its 140 ms ease ends (`easeShut`, driven by
animation frames). That ease runs on the thread the pane's first-seconds load
uses, in tasks of up to 3.5 s: mesh normals, face classification,
`AA.faceSubGeometry` for the marks. When one of those tasks starts just after
the release, the rows are still there at 450 ms. **The press was never lost.**
In every failing run the twisty read `aria-expanded="false"`, and the rows
went 0.5–1.6 s past the 450 ms. Nothing in this diff runs in that window.

**How it was found** (a scratch copy of the runner, never committed, the
suites picked by name, on a root built from this branch,
`data/scratch/bfw1202`). It recorded the long tasks on the page's thread, each
release's time and when the rows went:

- The changed suites (armed pick, rail holds still, the form, the menus)
  followed by the tree suite: red. The tree suite alone: also red. **So suite
  order is not the cause.** Those were the first two runs on the newly built
  root, read with a cold disk cache.
- Alternating with a detached worktree of `23649275` on the same root: this
  branch red in 1 of 7 (it also had one 1/2 run whose log was not kept), and
  `23649275` red in 0 of 8. Both trees show the same two ~3.5 s long tasks.
  The releases land 7–8 s apart, not 450 ms, because every step waits on that
  thread. A CPU profile of the 3 s after the second press is the pane's load
  in both trees.
- The first messages from the pane (`annotate:tree`, `annotate:identity`)
  arrive 6–12 s in on either tree, varying by run with no side earlier.

The review's 2-of-2 against 5-of-5 is a rate I could not reproduce
side by side (1/7 against 0/8). I name no mechanism in this diff, because
none was found.

**Fix, in the harness:** the check waits for the rows to go, at most 6 s,
before it reads `afterSecond`, and records `shutLateMs` in its DIAG. The
guard's name is unchanged. Its mutation (`navHeld()` → `false`) loses the
click, so the part never opens (`afterFirst 0`) however long the check waits.
The witness still holds.

**Run, from each run's output:**

- `--only "the tree holds still"` ×2 on `bfw1202`: 5/5, 5/5.
- The witness runner, once, with `--only` for `…__03eb325e` (this guard) and
  `…__437ddf2a` (the re-keyed hover spec, the review's finding 2): **2/2
  witnessed**, 2/2 reached, 2m41s.
- Both fast tiers: 335/335, and 623/623 with `--repo` at `bfw1202`.
- pytest for the four files that read the runner (`test_mutation_witnesses`,
  `test_browser_runner`, `test_architecture_inventory`,
  `test_app_type_scale`): 94 passed. The 1 failure is the known worktree
  MAX_PATH case.
- **Not run:** the whole browser tier, which the review asked for. The
  permission classifier refused it from this session, and `CLAUDE.md`'s table
  gives that tier to the review. It is still owed on the merge.
