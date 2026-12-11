# LESSONS 2026-12-10 — view_defaults_sit_outside_the_binding_menu_and_overrides_inside

Handoff: `docs/sessions/active/HANDOFF_20261210_view_defaults_sit_outside_the_binding_menu_and_overrides_inside.md`
(Jeff's forge note `20261210T143025_hu14bf`; plan line A7).

## The control table (as built)

The one statement is `docs/ANNOTATION_SURFACE.md`, "A feature's view", the
controls table. In short:

| control | default (Display → "When a feature opens") | this feature's own (form → "View"; scene menu while a form is open) |
|---|---|---|
| Snap to the suggested view | off; on glides each form to its view | on glides now; off takes the view down and glides the camera back to where it was when the view was taken |
| Other parts | others transparent | the same three looks, for this feature |
| Section | off; on cuts through the view's own section, else through the orbit point facing the camera | the same, for this feature |
| Save view / Suggested view | — | camera + each part's look; settings are not part of a saved view |

A form press writes at once (`view set <key> <value|default>`), one `adjusted`
event holding the feature's whole set. A default switched while a form is open
reaches every control that is not that feature's own (`settleView`, the one
place an open form follows its controls).

## What "same view" was

Jeff's "same view" button is **Save view**: the form's only view control. It
wrote a `saved` event with the camera already on screen — so nothing visibly
happened — and its one visible effect was that **Suggested view** appeared
beside it. The controls that changed the scene (Snap, Other parts, Section)
were in the Display panel over the canvas, and Other parts and Section there
acted on the open form, so they were the "second set under the play
controls". Now Display holds only defaults (labelled as such) and the form
holds the same three for one feature. Save view stays, beside them.

## The event's shape grew

Yes, by one action and one field: `action: "adjusted"` with `settings`
(`{snap?, others?, cut?}`, whole; `{}` = all back to the defaults), never with
a `proposal`. It folds apart from the view: `cleared` leaves the settings,
`adjusted` leaves the view. `AA.foldFeatureViews` and
`scripts/feature_views.py`'s `fold` both return a third map, `adjusted`, and
`tests/test_feature_views.py` folds one log with both in both languages and
pairs `VIEW_SETTING_KEYS`. The schema id stays `feature-view/v0`: an older
reader skips an action it does not know (both folds already did).

A saved view's `draw.parts` now holds every other part whose look on screen
differs from what `others` gives it (hidden, solid, see-through, wireframe),
not only the hidden ones (`AA.viewPartLooks`).

## Decisions the handoff did not make

- **Section's default is off.** On a snapped bore the derived view used to
  cut automatically; now it cuts only with Section on (default or the
  feature's own). Reason: with Snap off there is no view, and a Section
  default that cut every form through wherever the orbit point happened to be
  would surprise; and a checkbox cannot say "as the view says". A reader who
  wants every bore cut turns the default on once.
- **An override is written on the press, not at Save view.** Save view writes
  the camera; tying settings to it would make an override silently vanish on
  ✕. Settings and camera are independent records of the same feature.
- **An override equal to the default is kept.** Otherwise a later default
  change would rewrite it, which deliverable 3 forbids. ↺ is the only way back.
- **The scene menu carries the controls** (deliverable 1 says "inside the menu
  (and the form)"), as `view-set` items with a tick column; Other parts is one
  item per look. The menu does not show the own-mark — the form does.
- **Words come from the pane.** The form draws the rows the pane sends
  (`AA.viewSettingRows`), so the Display panel and the form cannot drift.

## The five not-built items of `ISSUE_20261210_what_of_the_curated_view_design_is_not_built.md`

| item | after this handoff |
|---|---|
| view settings in the context menu | built |
| no agent writes a view | remains (fenced out by the handoff) |
| a saved view records the hidden parts, not each part's look | built for shown/hidden/see-through/wireframe/solid; **sectioned per part remains** — the section is the renderer's single clipping plane; a per-part cut needs per-material clipping across shared overlay materials in `scene.js`. Recorded in the issue's addendum |
| views do not roll | remains (fenced out) |
| snap off by default | unchanged; it is now plainly a default, settable per feature |

## Gotchas

- **Filming writes on a plain served page needs a stub.** `filmstrip.mjs`
  serves the tree with no folder grant, so a form press cannot write. The
  scenario (`shots/.../film_views.mjs`) stubs the pane's view-event read in an
  init script and the grant + write after boot. Stubbing `writeGranted` in the
  init script breaks the pane's boot on a reload ("storage not ready (state:
  disconnected)") — stub the read only there.
- **The browser harness can now carry view writes across a reload**:
  `installRealAnnotatorReads(page, {..., carryViews: true})` keeps them in the
  tab's sessionStorage.
- A mutation that drops a default's `settleView` is masked by a later default
  switch, since every `settleView` also settles the cut. The browser check
  switches Other parts first, then Section, so the witness can see it.

## Shots

`docs/sessions/lessons/shots/view_defaults_sit_outside_the_binding_menu_and_overrides_inside/`,
1920×1080 on the main checkout's real projection (`--repo C:/workspace/tolstack`):
`01` the Display defaults; `02` a form the moment it opens; `03` the scene menu
with the view items; `04`/`05` this feature's own Section and Other parts,
marked; `06` the ↺'s hover; `07`/`08` Snap off on the feature and back;
`09` the next feature on the defaults; `10` after a reload, the own settings
standing. `10_enter_filmstrip` (12 × 50 ms): the form opening with its View
controls while the camera glides; `11_override_filmstrip` (8 × 60 ms): Other
parts set to "only this part" on one feature — 21 drawn parts to 1 and the
control marked within one 60 ms step.

## Test record

- Default tier, worktree: `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
  -> 1 failed, 3229 passed, 23 skipped, 4 deselected in 629 s (over the 600 s
  budget by 29 s; measurement appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`).
  The one failure is `tests/test_viewer_js_suite.py`, red by design in a
  worktree (no `data/projections/`); the tier it stands for ran green against
  the main checkout below.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` 639/639;
  `node apps/annotate/run_tests.cjs --repo C:/workspace/tolstack` 345/345.
- Browser, `--repo C:/workspace/tolstack`: `--only "a feature opens on its own
  view (...)"` 9/9 (180 s); `--only "the annotate pane's browser check"` 1/1
  (79/79 inside, 355 s).
- Witness runner once, eight `--only` (the two annotate, the one viewer fast,
  the five browser specs this handoff added): 8/8 WITNESSED in 24m03s, exit 0.
- Not run: the whole browser tier and the `--changed-since` witness gate (the
  review's).

## Re-run 2026-12-10 — the review's REQUEST CHANGES

**Blocker (fixed): Suggested view did nothing with Snap off.** I had gated the
form's move after a `cleared` on Snap, so with Snap off (the default) the form
kept the saved view. The button stayed, the camera stayed, each press wrote
another `cleared`, and a later own Snap-on found a view already "open" and did
nothing. Now `cleared` always goes to the view its faces give (or an
agent's), as `integration` did, and the saved view and its button leave with
it.

Found while fixing it: a view the reader goes to by hand with Snap off (Save
view, Suggested view) would have been taken down by any later default switch,
because `settleView` left every view whenever Snap read off. Now Snap takes
down only a view it has held (`a.snapped`). The controls table says both.

The lesson for the next author: every branch I gated on a control had its
other arm untested. The suite turned Snap on in step 1 and kept it on, so the
default (Snap off) path was never driven. The new sub-check (4b) drives Save
view and then Suggested view with Snap off, and it carries its own spec.

**Nits fixed:**
- The JS and Python writers now both refuse any `settings`, even `{}`, on a
  non-`adjusted` event. This is pinned in both languages.
- A busy override write now repaints the form, so the control goes back to
  what stands.
- Other parts' label now lines up with the boxes' labels (an empty box
  column), and the own-mark is ink-coloured rather than muted.

**Test record, review round** (worktree; browser and witness runs use `--repo C:/workspace/tolstack`):
- Default tier `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`:
  1 failed (the worktree's `test_viewer_js_suite`), 3229 passed, 23 skipped,
  4 deselected, in 637 s. That is 37 s over budget; the measurement is
  appended to the default-tier issue.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`: 639/639.
  `node apps/annotate/run_tests.cjs`: 345/345.
- Browser `--only "a feature opens on its own view (...)"`: 10/10, including
  the new Snap-off sub-check.
- Witness runner, four `--only`: the new spec plus the three whose code paths
  changed (Snap off on one feature, the two-layer fold, the form and menu
  controls). 4/4 WITNESSED in 12m33s, exit 0.
- The whole browser tier and the `--changed-since` gate are the review's.
  The review asks for the whole tier this round, because of the new
  `view set` verb and the menu items.

## Re-run 2026-12-11 — the review's round 2

**Blocker (fixed): "the right-click menus" was red on two sub-checks** that
were older than the View controls. Both checks keep their intent, and the
product code is unchanged.

- **The face's menu with a form open.** The menu now ends with the five
  `view-set` items, and I kept them there. The decision: the view's controls
  belong in *every* scene menu while a form is open, a face's included. With a
  part filling the pane, nearly every right-click lands on a face, so a menu
  on empty scene alone would hide them. The check now expects `add, isolate,
  hide` followed by the five items.
- **The menu inside the pane.** The pane's box is now read while the menu is
  open, which is the box `VA.placeMenu` clamps the menu into. The old check
  used a box read before the form opened, and the eight-item menu
  (bottom 796) failed against it. Measured against the box it was placed in
  (top 38, bottom 1000, left 301, right 701), the menu fits: 550 to 796,
  301 to 520. The check also gained the missing `top` side.
- **The retired-fields check.** It no longer counts the inputs inside
  `[data-form-list="view"]`. Any other input, select or textarea in the form
  still trips it, and so do the retired words.

The lesson: a new control in a shared surface (the form, the scene menu)
reaches every suite that reads that surface. Running only the branch's own
suite missed this; the whole tier caught it.

**Test record, round 2** (browser and witness runs use `--repo C:/workspace/tolstack`):
- Browser `--only "the right-click menus"`: 13/13 (log: "14 menus (9 kinds)
  and two forms read; none offered").
- Witness runner once, two `--only` (the menus' two specs the review named,
  `bbb1bae1` and `26fc2f21`): 2/2 WITNESSED in 14m36s, exit 0.
- `pytest -q tests/test_mutation_witnesses.py tests/test_feature_views.py`:
  53 passed. Guard names and census pins are unchanged.
- No product code changed this round, so the default tier and the two fast
  tiers were not re-run; round 1's results (above) stand for this code.
- The whole browser tier, `--only "a feature opens on its own view"` and the
  `--changed-since` gate are the round-3 review's.
