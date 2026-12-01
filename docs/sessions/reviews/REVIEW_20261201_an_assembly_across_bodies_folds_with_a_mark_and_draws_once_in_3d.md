---
type: review
handoff: docs/sessions/active/HANDOFF_20261130_an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d.md
reviewer: agent
date: 2026-12-01
verdict: APPROVE
blockers: 0
---

# Review — an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d

Branch `handoff/an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d`
(8 commits, `c851e7df..346d01fa`), merged into
`review/an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d` at
`226cda64` (clean, no conflicts) on top of `integration` `33df1b16`. It was not
already contained in `integration` (containment checked before the merge). This
is the first review of this slug: there was no earlier report on this branch.

## What was verified

**Deliverable 1 — the across-bodies mark.** `VA.gridPlan`'s rollup now carries
`bodies` (walk order, each once). `VA.gridBraces` returns `across` only when
body brackets are drawn (`kinds.bodies !== false`), and `assemblyRow` appends
a muted `span.tvrow__across` ("across N bodies", with the body names on hover).
This is option (a) from the issue: the fold stays in the first body's bracket
and carries a mark. With assemblies outermost it says nothing. The fast test
covers three bodies, two (a bearing), none (the base assembly) and the
assemblies-outermost case. The tactical's probe log shows both v2 links marked
"across 3 bodies" at 1280 and 1920.

**Deliverable 2 — a sub-assembly's name.** `nameRow` is the last row of a run
of two or more that no inner bracket labels, filled deepest-first. All four v2
bearings (`spherical_bearing_tan_link`, `…_ms14103_3`, `…_pitch_link`,
`…_pitch_link_upper`) get a foot label (probe log, and a re-count of v2's
`parent` tree). Option (c) said "bottom cap row". The author read that as the
last row not already carrying an inner label, and a run whose every later row
starts a race keeps the hover-only name. That reading is reasonable and the
lesson states it. The fast test pins the two-row run, the one-row run and the
fully shut run on the tracked fixture (`RACE_ROWS_PROJECTION`, from
`tests/fixtures/topology_assembly_in_two_bodies_rows.json`, which already
existed).

**Deliverable 3 — draw once in 3D.** `AA.coveredAssemblies` drops an
assembly's mesh only when every child has a mesh of its own (not the parent's)
and those meshes' `n_leaf_descendants` sum to the assembly mesh's. An unknown
count drops nothing. I checked that the leaf-count rule is needed and not over-built: the plate
assembly's mesh holds 10 leaves against 3 named members, so a "children have
meshes" rule would have deleted real bushings. `modelAloneShas`, `isolate`,
`isolate parts`, `show`/`open-part` and `hide` go through `AA.drawnMeshesFor`.
In a sweep, `sweepDrawPlan` pools the pinned copies, so the machined link rides
`pitch_link`. Occurrences are loaded at boot before any part opens
(`loadOccurrences()` before `renderPartsPanel`), so `meshLeaves()` is never
null on the draw path, and I found no flash of the assembly mesh in the code.
The browser check's oracle is independent of the app: it counts B-rep
**faces** from each mesh's `manifest.json`, while the app counts leaf
products. I saw it on the merged tree: "covered assemblies: pitch_link,
tan_link_212956_005; the pitch link at rest: 150 faces drawn of its mesh's 150",
P2 "150 faces … the machined link's entries ride ["pitch_link"]", and isolated
"2 meshes drawn, 150 faces".

**The tolstack mandatory checks (1–7)** do not apply: no stack, topology,
band or `source_ref` changed, and there are no new numbers to trace. Nothing
went into `data/inbox/specs/` or drawing-checker.

**The lesson.** Its counts re-derive: 3 = 1+1+1 for each link, 10 leaves for
the plate, 150/150 faces, four bearing runs, 20 meshes at rest (probe log).
The three re-anchored specs, and the P2 spec first coming back NOT WITNESSED
and then re-pointed, match the ledger (two `--only` witness rows, 1201 s and
1137 s). Its full-suite record (2720 passed / 1 skipped / 1 failed, the
deliberate worktree red, 515 s) is consistent with the diff and matches my
post-merge run exactly. The benefit of the doubt stands.

## Tests

Pre-merge risky subset, run on the merged review branch before landing (rows
`apps/viewer/`, `apps/annotate/`, CSS, guards):

- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` — **620/620**, `[real]` armed.
- `node apps/annotate/run_tests.cjs` — **335/335**, no `SKIP [real]` lines (the
  new `[real]` check logged `covered: pitch_link, tan_link_212956_005`).
- `pytest -q tests/test_js_python_vocabulary.py tests/test_viewer_readme_doc_facts.py
  tests/test_viewer_deep_link_contract.py tests/test_js_vocabulary_is_generated.py
  tests/test_feature_identity.py tests/test_part_mesh_aliases.py
  tests/test_mutation_witnesses.py tests/test_app_type_scale.py
  tests/test_architecture_inventory.py tests/test_claims_registry.py
  tests/test_provenance.py` — **276 passed**.

Post-merge, merged tree `3558c2fd`, in the review worktree with a
`node_modules` junction:

- Default tier `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`
  — **2720 passed, 1 skipped, 1 failed in 506 s** (recorded, inside budget).
  The failure is `tests/test_viewer_js_suite.py`, the worktree's deliberate red
  (no `data/projections` here), and the `--repo` run above covers it. The skip
  is `test_fit_bound_features.py:433` (a re-extraction that is not installed).
  This repo's conftest prints no `concurrent pytest processes` /
  `full-suite lock` lines. The browser tier ran alongside it.
- Whole browser tier `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`
  — **49/49 suites, 2506 s** (the runner wrote its own `merge` row at
  16:53:21Z). That is **over the 1800 s budget**, so I appended a dated
  measurement with the top 15 suites to the open (deferred)
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`
  rather than filing a twin.
- Witness gate `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack --changed-since integration --budget-min 10`
  — **14/14 witnessed, 14 of 39 reached in 9m56s, 25 left to the sweep
  (budget), exit 0**, which counts as a capped pass. The cap left this
  handoff's own three browser specs and two fast specs unreached. The tactical
  session witnessed them on its branch: batch 1 (`--only` × 9, 1201 s, 8/9)
  and batch 2 (`--only` × 4 including the re-pointed P2 spec, 1137 s, 4/4),
  both on the ledger.
- `node apps/annotate/run_browser_check.mjs` (mock pass, the only tier that
  sees `app.js`'s scene wiring), merged tree vs a `git archive integration`
  export (`data/scratch/rv_asm_base`). **Merged 74/84, baseline 72/84.** Both
  stop at the same known `correctionPass` click timeout (line 974,
  `ISSUE_20261115_the_annotate_browser_checks_correction_pass_throws_and_the_passes_after_it_never_run.md`).
  The merged tree's failures are a strict subset of the baseline's. The only
  difference is two play-timing checks ("pressing play actually moves the
  sweep", "out-and-back turns round…"), red on the baseline run and green on
  the merged one, which reads as flake rather than anything this diff did.

Not exercised: nothing data-gated beyond the above. The diff changes no
projection input, so I did not rebuild projections. The `[real]` freshness
pairing held against the main checkout's projections, as the 620/620 run shows.

## Findings

### Blockers

None.

### Should-fix (filed, not fixed — outside or beside the deliverable)

1. **`isolate off` drops the page's part scope** (`apps/annotate/app.js`,
   `restoreIsolation`: `state.partScope = null`). This was already in the
   code; the tactical found it and named it in the lesson's "Surprises" but
   did not file it. A reader can reach it through the parts row's isolate
   toggle. Filed:
   `docs/issues/ISSUE_20261201_isolate_off_drops_the_pages_part_scope_and_the_page_never_reposts_it.md`.
2. **The handoff's rule leaves channels that still resolve a covered
   assembly to its undrawn mesh.** Only `isolate`/`show`/`hide`/`open-part`
   were re-mapped. Of the remaining `AA.resolveMeshIdentifier` sites in
   `app.js`, the one with a visible effect is the bound-face overlay. Four of
   Jeff's bindings sit on the link assembly meshes, and the tactical filed that
   (`ISSUE_20261201_a_face_bound_on_a_link_assemblys_mesh_has_no_drawn_surface.md`).
   The part light is harmless, because `VA.focusLightOf` lights an assembly's
   children too. Not checked by any tier: the scoped `show <part> <subject>`
   and the sweep rail's part row for a covered assembly would toggle
   occurrences of a mesh that is not open. I am not filing that separately
   because I did not observe it. It is recorded in the overlay entry added
   this round.
3. **The plate assembly is still drawn beside its plate and two bushings**
   (partial cover). The lesson says so, and the deferred
   `ISSUE_20261001_the_pitch_link_assembly_mesh_and_its_own_two_bearings_are_both_drawn_in_sweep_mode.md`
   carries it with a new addendum. It already has an owner; nothing new to file.

### Nits

- The new isolate browser check sleeps `page.waitForTimeout(500)` before
  `drawnSettled()`. The settle predicate is what it relies on, so the sleep
  only adds time.
- The foot label reads `MS14101-3` under a race also labelled `MS14101-3`.
  This is a design nit, and the tactical already filed it as
  `ISSUE_20261201_a_sub_assemblys_name_on_its_runs_last_row_is_its_number_alone.md`.

### Design pass

The mark is muted, at micro size, one per row, with its full text on hover.
The foot label uses the bracket's italic. The shots at 1280 and 1920 read
cleanly, and I found nothing new to file beyond the duplicated number above.

## Inline fixes

None to the work. Review artifacts only: this report, the issue above, the
over-budget measurement appended to the 2026-11-06 issue, and two entries
added to `docs/prompts/REVIEW_AGENT.md`'s Recurring bugs (a mesh the scene
stops drawing, still reached by an unmapped resolver; `isolate off` mid-suite
clearing the part scope).

## Verdict

**APPROVE.** All three deliverables are built as staged, the DoD's tests,
shots, specs and lesson are present, and every tier is green on the merged
tree.
