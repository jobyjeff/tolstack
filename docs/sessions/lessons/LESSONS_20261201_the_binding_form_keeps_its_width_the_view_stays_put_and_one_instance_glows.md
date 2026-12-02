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
