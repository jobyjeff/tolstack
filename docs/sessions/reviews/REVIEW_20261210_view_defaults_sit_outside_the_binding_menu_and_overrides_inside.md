---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_view_defaults_sit_outside_the_binding_menu_and_overrides_inside.md
reviewer: agent
date: 2026-12-10
verdict: REQUEST CHANGES
blockers: 1
---

# Review — view_defaults_sit_outside_the_binding_menu_and_overrides_inside

Branch `handoff/view_defaults_sit_outside_the_binding_menu_and_overrides_inside`
(3 commits, `19b12030..eccb48f5`). It was cut from the current `integration`
(`7882cffb`), so `review/<slug>` fast-forwarded onto it with no conflicts.
**Nothing was landed on `integration`.** The verdict is REQUEST CHANGES.

## What was verified

- **The design matches Jeff's note.** Display now holds only the defaults,
  under "When a feature opens". The form shows the same three controls (Snap,
  Other parts, Section) at once, in the same words and order, because both
  draw `AA.viewSettingRows`. A form press writes one `adjusted` event holding
  the feature's whole set. A setting the feature has of its own is marked •
  and has a ↺ back to the default. The scene's menu shows the same controls as
  `view-set` items while a form is open. Save view now records each part's
  look (`AA.viewPartLooks`).
- **Event format.** The JS and Python writers and folds are symmetric for
  `adjusted`. `test_feature_views.py` folds one log in both languages and
  pairs `VIEW_SETTING_KEYS`. The schema id is unchanged, and older readers
  skip the new action.
- **Docs.** `docs/ANNOTATION_SURFACE.md`'s controls table is the one
  statement of the controls, and the README row and the `CLAUDE.md` pointer
  agree with it.
- **Guards and witnesses.** 8 guards were added, each with a spec. The
  `guard_enumeration.mjs` pins moved +1 fast, +2 annotate and +5 browser. I
  read four of the specs: each mutates the deliverable's own wiring (the
  override taking precedence, the per-part look, the open form following a
  default, the read-back after a reload), not only a pure helper.
- **Lesson audit.** "21 drawn parts to 1 within one 60 ms step" and
  "8 × 60 ms" both re-derive from `11_override_filmstrip.json` (8 frames,
  `shown` 21 → 1 at t=60). The tactical test record is complete: default tier
  1 failed / 3229 passed. The one failure is the worktree's known
  `test_viewer_js_suite`, whose tier ran green through `--repo`.
- **The tolerance-stack mandatory checks (1–7)** do not apply. The diff
  touches no stack, topology, spec or element value, so there is no traced
  ratio to report.

### Tests run (merged tree `4382ed01`, review worktree, pre-landing)

- Risky subset, 494 passed in 156 s:
  `pytest -q tests/test_feature_views.py tests/test_propose_bindings.py
  tests/test_js_python_vocabulary.py tests/test_js_vocabulary_is_generated.py
  tests/test_feature_identity.py tests/test_part_mesh_aliases.py
  tests/test_mutation_witnesses.py tests/test_app_type_scale.py
  tests/test_viewer_readme_doc_facts.py tests/test_viewer_deep_link_contract.py
  tests/test_tolerance_stack.py tests/test_provenance.py
  tests/test_thermal_exception_list.py tests/test_claims_registry.py
  tests/test_architecture_inventory.py`
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`: 639/639.
- `node apps/annotate/run_tests.cjs`: 345/345.
- A browser probe: a scratch copy of the runner with two extra sub-checks
  appended to "a feature opens on its own view", run with
  `--repo C:/workspace/tolstack`. Result 9/11: the handoff's own 9 passed and
  my 2 probes failed (below). It wrote a `partial` ledger row. The copy has
  been deleted.
- **Not run, because of the verdict:** the post-merge default tier, the whole
  browser tier and the `--changed-since` witness gate. They belong to the
  round that lands.

## Findings

### Blocker

**1. With Snap off (the default), Suggested view does nothing on screen, its
button stays, and the stale view blocks a later Snap on.**
`apps/annotate/app.js` `saveFeatureView`, line ~4142
(`} else if (viewSettingsNow(a).snap) {`), together with `settleView`, line
~3948 (`if (s.snap && !a.view && ...)`).

What goes wrong:
- With Snap off, Save view sets `a.view` to the saved view, and the
  **Suggested view** button appears.
- Pressing Suggested view writes `cleared`, but `a.view` is only replaced when
  Snap is on. So the form keeps the old saved view object: `view state` still
  reports `source: "saved", saved: true`, the button stays on screen, the
  camera does not move, and every further press writes another `cleared`.
- Then `view set snap on` for that feature does nothing either. `settleView`
  sees that `a.view` is already set, so it never goes to the derived view.

Measured on the real projection, model v2:

```
PROBE after Save view:       {"source":"saved","saved":true} resets1=1 cam [-5,-694,248]
PROBE orbited to             [-275,-595,392]
PROBE after Suggested view:  {"source":"saved","saved":true} resets2=1 cam [-275,-595,392]
PROBE after own snap on:     {"source":"saved","saved":true,"own":{"snap":true}} cam [-275,-595,392]
```

Why it blocks:
- On `integration` the clear always ran `applyFeatureView(featureView(a))`, so
  the camera glided to the suggested view whatever Snap was. This is a
  regression, on the default setting.
- It breaks deliverable 2: "every control changes the scene when pressed".
- It contradicts the handoff's own table row ("puts the view back to the one
  its faces give").
- Jeff's complaint was a button whose only effect was to show a second
  button. On the default path, Save view still does exactly that, and the
  second button now does nothing.
- The browser check exercises Save view and Suggested view only after step 1
  has turned Snap on, so the Snap-off path is never driven.

Smallest fix (designed behaviour, so it is the author's to make):
1. On `cleared`, always drop the saved view from the form. Either go to the
   derived view, as `integration` did, or with Snap off set `a.view = null`
   (with the drawing taken down, as `leaveFeatureView` does) so the button
   goes. Pick one, and state the choice in the controls table.
2. Add a browser sub-check that presses Save view, then Suggested view, with
   Snap off. It needs its own mutation spec.

### Nits (no issue filed; for the author's rework round)

- **The two writers disagree about an empty `settings` on a non-`adjusted`
  event.** In JS, `buildFeatureViewEvent` throws, because `{}` is truthy. In
  Python, `build_event` accepts it, because `{}` is falsy. Nothing writes that
  today.
- **A busy write leaves the control out of step.** `setOwnViewSetting`
  returns `{action: "busy"}` without calling `paintEdit()`, so the box or
  select keeps the state the reader clicked even though nothing was written.
- **Design (judgement, not a named rule).** In the form, the Other parts row
  has no box column, so its label starts left of the two checkbox labels
  (`04_own_section.png`). The • own-mark is a single muted glyph about 2 px
  wide, easy to miss at the narrow rest width.

## For the rework round's reviewer

- Re-run the browser suite `--only "a feature opens on its own view"` and
  confirm the new Snap-off sub-check.
- Then run the whole tier. This diff adds a `postToPane` verb (`view set`)
  and new right-click menu items, so the "right-click menus" and annotate
  suites need the whole-tier run, not only the branch's own suite.
- The witness gate is
  `--changed-since integration --budget-min 10 --repo C:/workspace/tolstack`.
