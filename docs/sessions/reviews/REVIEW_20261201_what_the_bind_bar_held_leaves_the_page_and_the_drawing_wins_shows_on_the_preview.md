---
type: review
handoff: docs/sessions/active/HANDOFF_20261130_what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview.md
reviewer: agent
date: 2026-12-01
verdict: APPROVE
blockers: 0
---

# Review 2026-12-01 — what the bind bar held leaves the page, and the drawing wins shows on the Preview

Branch reviewed: `handoff/what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview`
(3 commits, tip `0496ba19`). It was cut from the `integration` tip (`a65d649e`), so the merge into
`review/<slug>` was a fast-forward with no conflict. The review branch had no prior attempt
(`git log HEAD -- docs/sessions/reviews/` shows only other handoffs' reports). Every lesson, issue and shot
arrives as `A`, and nothing earlier is overwritten.

## What I verified

**Deliverables against the diff**

1. *No control for the three gestures.* The bar's controls were already gone (2026-11-23/24). This
   diff removes the last driver of one: `apps/annotate/run_browser_check.mjs`'s `correctionPass`,
   which clicked `.an__bound-flip`. I grepped `apps/annotate` and `apps/viewer` for `flip`,
   `owner_not_in_set`, `composition_note`, `gdt_modifier` and `(optional)`. What is left is
   the console verb (`cmdFlip`, `flip` in `IDENTITY_WRITE_VERBS` / `WRITE_FAILURE_VERBS` /
   `BODY_VERB_WORDS`), the fold and the writers. All of those are inside the handoff's fence.
   It also leaves `binding_state.js`'s display label for an `owner_not_in_set` *state*. That label is
   a reading, not a control, and no event in the log reaches it. The new browser check
   (`testContextMenus`) reads 14 menus, a bound and a proposed feature's form and the pane's
   controls for the retired words and selectors. I checked the regex's bytes: `\b` is a literal
   backslash-b. The lesson's heredoc gotcha was caught before commit.
2. *Orientation.* I re-read the lesson's claim against the tree. `fit_plane`
   (`tolerance_stack/feature_geometry.py:875`) takes the caller's area-weighted normal at both call
   sites (`:1208`, `:1755`). `facesParallel` treats a flip as parallel (`apps/annotate/run_tests.cjs:3809`).
   The claim holds; there is one wording nit, below.
3. *ANNOTATION_SURFACE.md* has a single table, "What the page does not write", with one row per
   gesture: what it records, that the page does not write it, and how it is still written. The
   2026-11-03 bullet that described Flip and Correct carries a dated blockquote rather than an edit.
4. *The Preview line.* `VA.boundEdgeIds` goes through `VA.endView`. A binding at either end counts.
   `drawingWins` needs a `drawing` citation outside `VA.UNVERIFIED_CONFIDENCES` and a standing
   binding. The record memo's key now holds `identity` (the recurring "a memo on a render path: its
   key must hold every input" entry is satisfied). `onPaneIdentity` rebuilds the records. No
   chip is added, and the fast test asserts that. **I recounted the lesson's "6 edges on v1 and
   19 on v2"** with a node probe over the served `topologies.json` and `feature-identity/log.json`:
   `vpa_pitch_linkage` 6 of 31 bound edges and `vpa_end_stop_v2` 19 of 50. Both exact.
5. The brief carries the `**CONSUMED 2026-11-30 — ` blockquote directly under its H1, and the three
   issues are `status: resolved` with a resolution line. Their `handoff:` back-link was written
   at triage, which is correct.

**DoD.** Two fast tests and one browser check, each with a mutation spec. The census pin moved
+2 fast and +1 browser, with names digests, and the specs were written rather than only raising
the pin. There are eight shots at 1280 and 1920 covering the Preview line, a row menu and two forms.
I read `03_preview_drawing_wins_1280.png` and `06_form_1280.png`: the line is muted and on one row
under the citation, and the form holds ✓/Next/✕, the part, mates with, Faces, Unbind and History.
The lesson answers deliverable 2 and lists every remaining reader of a retired field.

**Tactical test record.** It records full pytest in the worktree as `3 failed, 2718 passed` with
two of the failures fixed afterwards, plus the documented worktree red. It also records the viewer
tier through `--repo` 622/622, annotate 335/335, the browser `--only "the right-click menus"`
12/12, and the witness `--only` for all three specs WITNESSED. That is consistent with the diff,
so I gave the benefit of the doubt.

## Tests I ran

Pre-merge risky subset (rows `apps/viewer/`, `apps/annotate/`, a CSS rule, a guard/witness, prose):

- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`: **622/622**, 0 SKIP, including
  `[real] the projection this tier reads was built from this tree` and both new "drawing's" tests.
- `node apps/annotate/run_tests.cjs`: **335/335**.
- `pytest -q tests/test_js_python_vocabulary.py tests/test_viewer_readme_doc_facts.py
  tests/test_viewer_deep_link_contract.py tests/test_js_vocabulary_is_generated.py
  tests/test_feature_identity.py tests/test_part_mesh_aliases.py tests/test_app_type_scale.py
  tests/test_mutation_witnesses.py tests/test_projection_freshness.py tests/test_tolerance_stack.py
  tests/test_provenance.py tests/test_thermal_exception_list.py tests/test_claims_registry.py`:
  **455 passed** (134 s).

Post-merge (review worktree, merged tree `28518d60`, `node_modules` junctioned in):

- Default tier, `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`:
  **1 failed, 2720 passed, 1 skipped, 4 deselected in 500 s**. The one red is
  `test_viewer_js_suite_is_green`, the documented worktree red (no `data/` here). The `--repo` run
  above is that tier, armed, at 622/622. This conftest prints no `concurrent pytest processes` /
  `full-suite lock` header lines. Recorded on the ledger as inside budget.
- Whole browser tier, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`:
  **48/49 suites, 975 checks, 2383 s**. The runner wrote its own ledger row (`2026-12-01T18:54:15Z`,
  over budget). The one red was `a saved folder the browser answers about at once`'s
  `[real] premise` sub-check (`served log fetched false`). It is the known premise race
  (`ISSUE_20261201_the_inbox_replaces_the_served_log_suite_loses_its_premise_race_in_a_whole_tier_run.md`,
  open): the same tree's `--only "a saved folder the browser answers"` run went 2/2 straight
  afterwards, and the diff touches nothing on the annotator's load path. I appended a sighting
  addendum to that issue. The handoff's own suite, `the right-click menus`, went 12/12 and printed
  `retired gestures: 14 menus (9 kinds) and two forms read; none offered`. The 9m43s over budget is
  appended as a measurement, with the top 15, to the deferred
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.
- Witness gate, `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack
  --changed-since integration --budget-min 10`: **exit 0, 14/14 witnessed, 14/23 reached, 560 s**.
  That covers the handoff's two new fast specs (`…7e1e3e68`, `…542767f9`) and the re-anchored
  `…4b817336`. The cap left the handoff's own browser spec (`…26fc2f21`) to the sweep, so I ran it
  `--only`: **1/1 WITNESSED, 8m18s**.
- `data/` pollution: a before/after manifest (path, size, mtime) of the main checkout's
  `data/inbox`, `data/projections` and `data/meshes` across the whole chain. **Identical**: 584 files, byte sizes and mtimes unchanged. The main checkout's `git status` was clean before and after.

## Findings

No blockers, and no should-fix.

**Nits, fixed inline (all three prongs hold: wording only, no behaviour, a few words):**

- `docs/ANNOTATION_SURFACE.md`, "What the page does not write": "none of them was in any of the
  116 events of his log". The log holds **115** events (served `log.json` `events.length`, and the
  inbox's 116 files are 115 events plus `README.md`). The handoff's "116" counted files. This is a
  quantity in prose that nothing reads. I removed the count rather than correcting it, so the
  sentence cannot go stale again.
- The lesson, deliverable 2: "`scripts/fit_bound_features.py` reads no `direction`". It copies the
  end's `direction` through onto a legacy row (`:369`) and orients nothing with it. I added a
  correction blockquote, and the conclusion stands.
- The lesson, "Anything that still reads a retired field": "the rest of that file
  [`apps/annotate/run_browser_check.mjs`] is stale in the same way (it drives
  `.bind-form__bind` and `.an__bound-row`)". After this diff, `.bind-form__bind` appears nowhere,
  because it lived only in the deleted `correctionPass`. What remains is `.an__bound-text`
  (`:1056`, the proposal pass) and one *negative* count of `.an__bound-row` (`:1098`). I added a
  correction blockquote.

**Noted, not filed:**

- The pane-write refresh of the Preview (`onPaneIdentity`) has no browser check. The tactical agent
  already filed it (`ISSUE_20261130_the_previews_drawing_wins_line_after_a_tick_has_no_browser_check.md`,
  open, low), so nothing new is filed.
- No gate runs `apps/annotate/run_browser_check.mjs`, and its last issue
  (`ISSUE_20261115_…correction_pass_throws…`) is `resolved`, so I filed nothing about what
  stays stale in it (see the lesson correction above).
- Design: the line reads as metadata (muted, one line, no chip, no negation), so I filed no design issue.

## For the next reviewer

The browser check's word list (`RETIRED_WORDS`) includes `not in this set`, which is the
`owner_not_in_set` state's own display label. It is correct today, because no event carries that
verdict. If an agent script ever writes one, this check will red on a *reading*, not on a control,
and that red means the word list needs narrowing, not that the page regressed.

## Overlay

`docs/prompts/REVIEW_AGENT.md` gets two new Recurring-bugs entries. One is "N events in Jeff's log"
counted as files. The other is the retired-words list that holds a state's own label.
After the inline edits I re-ran the doc-scan and witness subset (`test_tolerance_stack`,
`test_provenance`, `test_thermal_exception_list`, `test_claims_registry`,
`test_mutation_witnesses`, `test_viewer_readme_doc_facts`): **273 passed**.
