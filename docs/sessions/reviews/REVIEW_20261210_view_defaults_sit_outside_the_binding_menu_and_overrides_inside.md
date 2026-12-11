---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_view_defaults_sit_outside_the_binding_menu_and_overrides_inside.md
reviewer: agent
date: 2026-12-10
verdict: APPROVE (round 3)
blockers: 0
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

## Re-run 2026-12-11 — round 2 (`5c095af4`)

Round 1 was REQUEST CHANGES with 1 blocker. That blocker is **closed**:
- Suggested view now always drops the saved view and goes to the view the
  feature's faces give. With no such view it takes the drawing down
  (`leaveFeatureView`).
- A view the reader went to by hand with Snap off is now taken down only by
  Snap (`a.snapped`), not by an unrelated default switch.
- New sub-check 4b drives Save view and then Suggested view with Snap off. It
  carries its own spec, which the author reports WITNESSED.
- All three round-1 nits are fixed. Both writers now refuse `settings: {}` on
  a non-`adjusted` event, pinned in both languages. A busy write repaints the
  form. Other parts' label lines up with the boxes, and the own-mark is ink.
- The lesson's re-run section is accurate.

This round a new blocker turned up, in a suite outside the branch's own. The
round-1 report asked for exactly this check: the whole tier, because of the
new menu items.

### Tests (merged tree `5203a9db`, tree `c7c65b23`, review worktree, run one after another)

- `integration` had not moved (`7882cffb`), and the merge was clean.
- Default tier: 1 failed / 3229 passed / 23 skipped / 4 deselected, 637 s.
  The failure is the worktree's known `test_viewer_js_suite`. The ledger
  says over budget by 37 s; the measurement is appended to
  `ISSUE_20261022_..._ten_minute_budget.md`.
- `run_tests.cjs --repo C:/workspace/tolstack`: 639/639.
  `apps/annotate/run_tests.cjs`: 345/345.
  `pytest tests/test_feature_views.py tests/test_mutation_witnesses.py`:
  53 passed.
- **Whole browser tier, `--repo C:/workspace/tolstack`: 54/56 in 4209 s.**
  That is over the 30-minute budget; the measurement is appended to the open
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.
  The two reds:
  - **the right-click menus, 11/13: caused by this diff.** The same suite run
    alone on the `integration` export is 13/13 (baseline:
    `git archive 7882cffb` under `%TEMP%\tsb`, `--only`).
  - **a feature's form, 0/2: a flake.** It drew 0 pencils and hit a page
    `TypeError`. Run alone on the merged tree it is 14/14 in 194 s, and on
    the `integration` baseline also 14/14.
- Witness gate `--changed-since integration --budget-min 10`: 9/9 witnessed,
  9 of 38 reached in 13m27s, exit 0. The 29 left to the sweep include all 11
  of the right-click menus' entries and the new 4b spec, which the author
  witnessed with `--only`.

### Blocker

**1. "the right-click menus" is red on two sub-checks. Both checks are still
right in intent, but their expectations predate the View controls.**
`scripts/run_viewer_browser_tests.mjs`:

- **Line ~12136, `sceneOk`.** It requires the scene menu, with a form open,
  to be exactly `add,isolate,hide`. It now ends with five `view-set` items:
  Snap, three Other parts looks, Section. With 8 items the menu box also grows
  to `bottom: 796`, and the check requires the box to stay inside the pane.
  Measured menu: `add, isolate, hide, view-set ×5`.
- **Line ~12009, `lookForRetired`.** It counts every `input, select,
  textarea` in `#navform` as a "binding's optional field". The form now
  carries `fields: 3`: the two boxes and the Other parts select. So the
  "nothing offers Flip, owner-not-in-set or a binding's optional fields"
  check fails on a bound feature's form and on a proposed one's.

Both need a decision the author should make, which is why they are not inline
fixes:
- whether the view items belong in a *face's* menu, or only in a menu on
  empty scene. The handoff says "inside the menu", and the lesson chose the
  scene menu;
- what the retired-fields check should exclude. Scope it to the faces area,
  or exclude `[data-form-list="view"]`, so that a real optional-field
  regression still trips it.

Whatever the change, the checks' witness specs
(`browser__real-with-the-form-open-a-face-of-its-part-offers-add-to__bbb1bae1`,
`browser__real-no-menu-no-feature-s-form-and-no-control-in-the-pan__26fc2f21`)
must stay witnessed. Re-run them with `--only`, since the gate's budget did
not reach them.

### For the round-3 reviewer

Run `--only "the right-click menus"` and `--only "a feature opens on its own
view"`, plus the whole tier. No whole-tier green exists on the ledger for any
tree of this branch.

## Re-run 2026-12-11 — round 3 (`e2404c07`)

Round 2 was REQUEST CHANGES with 1 blocker. That blocker is **closed**. The
fix is test-only and sound: it touches only `testContextMenus` in
`scripts/run_viewer_browser_tests.mjs`.
- `lookForRetired` now leaves out the inputs inside
  `[data-form-list="view"]`. A real optional binding field anywhere else in
  the form still trips the check.
- `sceneOk` now expects the scene menu, with a form open, to read
  `add,isolate,hide` followed by the five `view-set` items. It measures the
  menu against the pane's box read while the menu is open, top edge included.
  So it still requires the whole menu to sit inside the pane.
- The view items stay in the scene menu, as the lesson chose. The handoff
  says "inside the menu", and this meets it.
- The lesson's round-3 section is accurate: the suite was 13/13, and the two
  specs were WITNESSED.

### Merge

I merged the handoff at `e2404c07`. `integration` had moved to `25bc8580`, so
I merged it too, as `ddf78067` (tree `c397946c`). There were two conflicts.
- **`scripts/guard_enumeration.mjs`, the `fast` pin.** The merge base was
  638. This branch had 639 (+1, its form-controls guard), and integration had
  642 (+4 from `a_slice_of_the_model_reads_its_values_from_the_parsed_drawing`).
  Resolved to integration's comment lines, plus this branch's note and
  `fast: { declared: 643, enrollable: 643, names: "16b748b3cca0" }`. I
  re-measured the digest on the merged tree with
  `node scripts/guard_enumeration.mjs --json`. The annotate pin (345,
  `eaf2d15710e8`) and the browser pin (853/826, `c90c2f79ca4c`) matched
  without an edit.
- **`ISSUE_20261022_..._ten_minute_budget.md`.** Both sides only appended,
  so I kept both.

### Tests (merged tree `c397946c`, run one after another, never overlapped)

I built the scratch root `data/scratch/rv1211` from this tree with all eleven
builders. The main checkout's projections were built before the integration
merge, and 6 of their inputs differ from this tree.

| tier | result |
|---|---|
| default pytest | 2 failed / 3256 passed / 24 skipped / 4 deselected, 669 s. The 2 are the worktree-only JS wrappers. The annotate wrapper turned red because the main checkout's `topologies.json` predates integration's projection inputs; its tier is green armed (next row). Over budget by 69 s: ledger row recorded, appended to the default-tier issue. |
| `apps/viewer/run_tests.cjs --repo rv1211` | 643/643, `[real]` paired with this tree |
| `apps/annotate/run_tests.cjs`, armed with rv1211's `topologies.json` | 345/345, no SKIP |
| whole browser tier `--repo rv1211` | **55/56** in 4189 s. The runner wrote its own `merge` row. Over budget, appended to the browser-tier issue. **the right-click menus 13/13** and a feature opens on its own view 10/10. |
| `--only "a feature's form"` | 14/14 in 197 s |
| witness gate `--changed-since integration --budget-min 10` | 9/9 witnessed, 9 of 38 reached, exit 0. 29 were left to the sweep. |
| witness `--only` on `bbb1bae1` and `26fc2f21` | 2/2 WITNESSED. These are the two specs round 2 asked to re-check, and the gate's budget did not reach them. |

The one whole-tier red is **"a feature's form", 0/2**. It is the same failure
as in round 2 (0 pencils, then `TypeError … reading 'length'`), and it is
14/14 alone on this tree. This diff does not touch that suite. The same
whole-tier-only red appears in at least three earlier reviews and lessons on
trees without this branch. I added a sighting to the open, deferred
`ISSUE_20261130_the_form_and_menu_suites_still_click_the_pane_handle_on_a_ten_second_budget.md`,
noting that `low` may now be too gentle. Because of that red, the ledger has
**no all-green whole-tier row for `c397946c`**. The batch merge should cite
this row with the `--only` above, not as a clean green.

### Verdict

**APPROVE.** It lands on `integration`, fast-forwarded to the review branch.
