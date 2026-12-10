---
type: review
handoff: docs/sessions/active/HANDOFF_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md
reviewer: agent
date: 2026-12-10
verdict: APPROVE (round 3)
blockers: 0
---

# Review — the_same_faces_on_another_mesh_are_not_a_correction

Reviewed `handoff/the_same_faces_on_another_mesh_are_not_a_correction` @
`3fce5ce4`. It was merged into `review/…` together with `integration` @
`c67d305d` (that tip had moved on and now includes `four_rules_derive_the_rows_that_wait_on_no_one`).
The merge was clean, with no conflict markers. The merged tree is `cdedd813`,
plus my inline fix below. **Not landed on `integration`**: the verdict is
REQUEST CHANGES.

## What I verified

- **The rule, in both folds.** I read `feature_identity.same_surfaces_on_another_mesh` /
  `restating_proposal` against `VA.sameSurfacesOnAnotherMesh` /
  `VA.restatingProposal`, and they agree. The rule takes a one-for-one pairing
  (twins are consumed), a single mesh on each side that is not the same mesh,
  a high proposal written after every human binding, and refuses when a
  binding is an agent's. The pairing is planted in
  `test_identity_fold_is_paired.py`, and the tolerance is copied once and
  pinned (`test_the_browser_fold_matches_faces_at_pythons_tolerance`).
  Value-level tests run on the real 0162/0192 and 0179/0180 numbers. Every
  planner that writes from `bindings` filters through `AA.humanBindings`
  (`buildLetGoEvent`, `buildFeatureSetEvent`, `planEditCommit`). The console
  `flip` now refuses on a restated feature: it sees two event ids, and it
  writes nothing. That is a nit, recorded in the overlay.
- **The study row (DoD 1).** I rebuilt all nine builders from the merged tree
  into `data/scratch/rvsame1209/root`, over a copy of the log through 0210.
  `blade_root_boss_in_pitch_arm_bore` reads `held_by_the_feature` at both
  stops, and `blade_root_clocking_fastener_clearance` reads
  `unresolved_loop`. Both match the lesson. Exactly three features restate:
  0191, 0192 and 0209. The gap count is 7 on my root and 11 in the lesson.
  The difference is `four_rules`, which landed on integration after the
  branch was cut. A baseline root built from integration `c67d305d` also gives
  7, so it is not this diff.
- **The tolerance table (deliverable 1).** I re-derived it over every open
  proposal on a feature with a human binding. 25 faces match at 0. The
  lesson's "nearest miss" was not the nearest pair, so I appended a
  correction blockquote. The nearest miss is 768↔1570 at 1.896 mm, so the
  margin is about 1900×, not 2700×. On area and centroid together, every
  non-match is ≥ 28 off. The conclusion stands.
- **Jeff's live log is untouched.** It has 211 files, digest
  `77156d9c8da8a7b510d856b5cac9e69def2e6498abebb48e2e2eea27fe9739ea`, the
  same as the lesson's before and after.
- **The tactical test record** names its full-suite run (3 failed, 3145 passed;
  the failures are the worktree `[real]` class plus one anchor it fixed), and
  I gave it the benefit of the doubt. Its browser `--only` covered only the
  annotate pane's own check. That gap is the root of finding 3 and is why the
  blockers below were not caught on the branch.
- **Issues filed by the author.** All four have frontmatter and `found_by:`,
  and none uses `handoff:`.
- **The shots.** `03` shows the boss checked with an idle tick. `05`/`06`
  show 0180 reading "adds 2 · takes out 4", with the dropped faces in grey.
  The grey is faint against the ghosted parts, which is a judgement call and
  not filed.

### Tests run (merged tree)

| tier | command | result |
|---|---|---|
| risky subset | `pytest -q` on `test_same_faces_on_another_mesh`, `test_identity_fold_is_paired`, `test_feature_identity`, `test_js_python_vocabulary`, `test_js_vocabulary_is_generated`, `test_part_mesh_aliases`, `test_mutation_witnesses`, `test_architecture_inventory`, `test_claims_registry`, `test_feature_frames`, `test_fit_bound_features` | 298 passed, 1 skipped |
| viewer fast | `node apps/viewer/run_tests.cjs --repo <root>` | 630/630, `[real]` armed |
| annotate fast | `node apps/annotate/run_tests.cjs`, root's `topologies.json` copied in | 337/337, no SKIP |
| default | `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider` (review worktree) | 2 failed (the worktree `[real]` class `test_viewer_js_suite` / `test_annotate_js_suite`; both are green armed, above), 3161 passed, 23 skipped, 730 s. Over budget, and it ran beside the browser tier. Appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`. This conftest prints no contention header lines |
| browser, whole tier | `node scripts/run_viewer_browser_tests.mjs --repo <root>` | 47/52, 4032 s (contended) |

I ran each red suite alone (`--only`) on a baseline root, built from
integration `c67d305d` in a detached worktree, and on the merge:

| suite | baseline | merge | reading |
|---|---|---|---|
| annotate rail holds still | 9/9 | 8/9 (whole tier), 6/9 | **regression**: the pitch-link framing check, red 3 of 3. The 6/9 run took 8747 s while the machine slept, so its two play checks are not counted |
| the model drawn alone | 25/25 | 24/25 (twice) | **regression**: the hub hover, finding 2 |
| a feature's form | 14/14 | 13/14 → 14/14 | **regression, fixed inline** (finding 3) |
| the 3D pane keeps its framing | 7/7 | 7/7 | flake (whole-tier `boundingBox` timeout) |
| the annotate pane's browser check | 1/1 | 1/1 | flake (whole-tier `page.goto` timeout) |

The bisect for blocker 1: with `cmdArm`'s `heldMesh` branch reverted on the
merge, the framing sub-check passed. The file was restored afterwards, and its
diff against HEAD is empty.

**Not run**, because no merge follows a REQUEST CHANGES: the witness gate
(`--changed-since integration --budget-min 10`). Round 2 owes it, and also an
`--only` on `browser__real-hovering-the-suggestion-lights-its-faces-in-the-sce__58573bdd`,
whose anchor the author re-pointed but never ran.

## Findings

### Blockers

1. **The arm's "pick on the held mesh" branch breaks the pitch-link framing.**
   `apps/annotate/app.js`, `cmdArm` (`heldMesh && heldKey.part === id ? heldMesh : …`).
   In `annotate rail holds still`, `[real] a Pick on the pitch link's end
   frames the pitch link the run poses (blade 1's), not the copies on the
   other blades` goes red: the armed mesh is drawn once (`drawn: 1`) and
   `near: false`. It was red in 3 of 3 merge runs and green on the baseline,
   and green on the merge with that branch reverted. *Fix:* find which mesh
   the branch picks for this end, and why it differs from the alias. Arm the
   held mesh only where it is another installed mesh of the part that the
   scene actually draws at the posed occurrence. Then run this suite with `--only`.
2. **A restated feature's faces sit on a mesh the page does not draw, so the
   surfaces stop lighting them.** In `the model drawn alone`, hovering the
   hub lights 34 of its 36 touching faces (`overlays 36 → 34`), and the design
   blade drops from `ghost` to `faint` ("parts off their look"). The cause is
   0191, which moves `hub_blade1_root_bearing_bore`'s faces onto blade 1's
   `a8845282…` while the end-stop view draws the alias `bb3745d2…`. Red twice
   on the merge, green on the baseline. The same will hold for every surface
   that lights bound faces by `(sha256, face_id)` on a restated feature: 0192
   and 0209 too, on the boss and the clocking holes. *Fix:* a design choice
   for the author. Either light the human binding's faces where the drawn
   mesh is his (the faces are one surface by construction, which is the
   rule's premise), or draw the restated mesh at its occurrence. Then plant
   the case in a test.

### Fixed inline (all three prongs)

3. `scripts/run_viewer_browser_tests.mjs:11315`. `[real] hovering the
   suggestion … ONE pattern line` asserted `/^\d+ holes/`, and deliverable 5
   now leads a line with its solid (`solid 0 · 9 holes …`). I widened the
   anchor to `/^(solids? [\d, ]+ · )?\d+ holes/`. The suite is now 14/14, and
   the spec's own mutation still reddens the check through its line count.
   The tactical session never ran this suite, though its diff changed what
   it reads.

### Nits

- **Lesson tolerance table:** the nearest miss is misidentified. Corrected
  by blockquote. `feature_identity.same_surfaces_on_another_mesh`'s
  docstring and `docs/ANNOTATION_SURFACE.md` both still say "2.7 mm"; the
  figure is 1.9 mm. Round 2 can fold that into its own edit.
- **Console `flip`:** on a restated feature it refuses with
  "found 2". It writes nothing, so it is safe, but the message is misleading.
- **Python `face_matches`:** it zips the centroid without a length check, while
  the JS `sameFace` requires 3. The two agree only for well-formed keys.

## For round 2

- Rebuild a scratch root from the reworked tree. Run with `--only`: `annotate
  rail holds still`, `the model drawn alone`, `a feature's form`, and the
  annotate pane's check. Then run the witness gate, and `--only` the
  re-pointed `58573bdd` spec.
- My review edits are committed on `review/…`: the harness fix, the lesson
  blockquote, the overlay entry and the budget addendum. Merge
  `review/the_same_faces_on_another_mesh_are_not_a_correction` into the
  handoff, or rebase onto it, so they are not lost.

## Re-run 2026-12-10 (round 2)

Round 1 was REQUEST CHANGES, with 2 blockers. Both are closed, and the frontmatter now holds round 2's verdict.

Reviewed `handoff/…` @ `a52d83df`, which contains round 1's review branch. The review branch fast-forwarded to it, and then `integration` @ `0c6f1ec0` (the piston-body and hub-chain landings) merged in cleanly: `318b3159`, with no markers. Not landed.

### What round 2 changed

- **Blocker 1, closed.** `cmdArm` / `rankMatesAt` no longer pick on the held mesh, so the arm stays on the mesh the part names. The form instead reads `VA.drawnFaces`, so on the drawn mesh a restated feature opens on Jeff's own faces. The case this reopens, a feature standing on a high proposal on blade 1's mesh opening an empty form, is not new. The author filed it: `ISSUE_20261209_a_feature_standing_on_blade_1s_mesh_opens_an_empty_form.md`.
- **Blocker 2, partly closed.** `VA.drawnFaces(r)` returns `faces` plus, for a restated feature, the faces of the human binding it restates. It is read by the end projection (`identity_fold.js`, `atEnd` rows), `model.js`'s face holders, `editRecord`, `cmdDropFace` and `planEditCommit`'s "unchanged" test. It carries a planted test in `run_tests.cjs` and a witness mutation (`if (!r.restating) return out;` → `return out;`).
- **Nits closed.** The docstring now says 1.9 mm (and the doc too). `face_matches` refuses a manifest centroid that is not length 3. `cmdFlip` moves the human binding on a restated feature.

### Tests (round-2 merge `318b3159`, scratch root rebuilt from it, 9 of 9 builders exit 0, stamped clean)

| tier | result |
|---|---|
| pytest subset (`test_same_faces_on_another_mesh`, `test_identity_fold_is_paired`, `test_feature_identity`, `test_mutation_witnesses`, `test_js_vocabulary_is_generated`, `test_architecture_inventory`) | 217 passed |
| viewer fast, `--repo <root>` | 633/633 |
| annotate fast, root's `topologies.json` copied in | 337/337, no SKIP |
| browser `--only "annotate rail holds still"` | 9/9 (round 1: 6/9 and 8/9) |
| browser `--only "the model drawn alone"` | 25/25 (round 1: 24/25 twice) |
| browser `--only "a feature's form"` | 14/14 |

**Not run in round 2**, because no merge follows: the default tier, the whole browser tier and the witness gate. All three are owed at the APPROVE round.

### Blocker (round 2)

1. **The scene's bound marks still read `r.faces` alone, so a restated feature loses its marks on the mesh the page draws.**
   `apps/annotate/binding_state.js:670`, `AA.planBoundMarks`, does
   `identity.features.filter(bound).map(r => r.faces…)`. Its one caller is
   the scene's bound-mark painter, `app.js:6844`, which marks only faces on
   open parts. I probed it in node against the handoff tree, with the same
   fold the round-2 test uses (`b1` bound on the alias mesh, high `p1`
   restating it on another mesh, `restating: "p1"`):
   - with the alias mesh open, `planBoundMarks` returns `[]`;
   - with the other mesh open, it returns faces 20 and 21.

   On the live log this means 0191, 0192 and 0209 (the hub bore, the boss
   and the twelve clocking holes) draw no bound mark on the design blade the
   page shows. That is the reader class round 1's blocker 2 named ("every
   surface that lights bound faces by `(sha256, face_id)`").
   `VA.drawnFaces`'s own comment says every surface that "lights or marks"
   bound faces reads it, and this one does not.

   *Fix:* map over `VA.drawnFaces(r)` in `planBoundMarks`. Plant the
   restated case beside the existing `planBoundMarks` assertions in
   `run_tests.cjs:731`, with the alias mesh open and the faces expected. Add
   a mutation to the `a42b6d23` spec. Then run `--only "the annotate pane's
   browser check"` and `"the model drawn alone"`. I am not fixing it inline,
   because it wants that test to be trustworthy (prong 2).

   Before you hand back, run `git grep -n "\.faces\b" -- apps/annotate apps/viewer`.
   The other hits I read are fine: `setFitWords` and `identity_fold`'s own
   fold. Confirm no reader added since then marks or lights from `faces`.

### For round 3

The rest is green, so round 3 is this one fix. Then the post-merge default
tier, the whole browser tier (or a `merge` ledger row for the same tree), and
the witness gate `--changed-since integration --budget-min 10`, plus `--only`
on `browser__real-hovering-the-suggestion-lights-its-faces-in-the-sce__58573bdd`.

## Re-run 2026-12-10 (round 3)

Reviewed `handoff/…` @ `8969925b`. The review branch fast-forwarded to it,
and integration had not moved at the start of the round.

**The blocker is fixed.** `planBoundMarks` (`apps/annotate/binding_state.js:670`)
now maps over `window.ViewerApp.drawnFaces(r)`. `run_tests.cjs` plants the
restated case, first with the alias mesh open and then with both meshes open,
and expects the faces. The `2ae7e150` spec gained the mutation
`drawnFaces(r)` → `r.faces`. I re-ran `git grep -n "\.faces\b" -- apps/annotate apps/viewer`:
no reader beyond `setFitWords` and the fold's own lines marks or lights
from `faces`.

### Tests, at `8969925b` (tree `c1ab8f39`)

| Tier | Result |
|---|---|
| Projection rebuild (9 builders, scratch root) | 9/9 exit 0 |
| `node apps/viewer/run_tests.cjs --repo <root>` | 633/633 |
| `node apps/annotate/run_tests.cjs` | 337/337 |
| Default pytest | 620 s, `2 failed, 3175 passed, 23 skipped, 4 deselected`. The two reds are the worktree JS-suite wrappers, and both suites are green above. On the ledger, and in `ISSUE_20261022_…` (over by 0m20s, uncontended) |
| Whole browser tier | 52/53 suites, 3367 s (the runner's own ledger row). Red: `the study's one sheet`, `[real] the sheet prints on one landscape letter page`. It is a flake, because the pair below is green on both sides |
| Witness gate `--changed-since integration --budget-min 10` | exit 0: 13/13 witnessed, 13/45 reached, 32 left to the sweep (budget). The reached entries include `2ae7e150#1` and `#2` |
| `--only browser__real-hovering-the-suggestion-lights-its-faces-in-the-sce__58573bdd` (left to the sweep by the gate; round 2 asked for it) | 1/1 witnessed, 6m46s |

### Integration moved during the chain

While the chain ran, integration moved to `418c17a3` with
`the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`, which
changes the study's sheets. I merged it into the review branch as
`2a15eba2` (tree `1000c509`). The one conflict was
`ISSUE_20261022_…`, where both sides had appended a measurement section, and
I kept both. I then rebuilt the scratch root from the merge and a baseline
root from a detached worktree at `418c17a3`, and ran the subset:

| Check | base `418c17a3` | merge `2a15eba2` |
|---|---|---|
| Projection rebuild | 9/9 | 9/9 |
| Viewer fast tier | | 633/633 |
| Annotate fast tier | | 337/337 |
| pytest: the files either side touched (`test_feature_identity`, `test_identity_fold_is_paired`, `test_same_faces_on_another_mesh`, `test_zone_rules`, `test_study_completeness`, `test_sheet_exclusions_are_paired`, `test_end_stop_travel_study`, `test_feature_frames`, `test_kinematic`, `test_topology`, `test_topology_projection`, `test_js_vocabulary_is_generated`, `test_claims_registry`) | | 734 passed, 2 skipped |
| `--only "the study's one sheet"` | 6/6 | 6/6 |
| `--only "annotate rail holds still"` | 8/9, 8/9 | 8/9, then 9/9 |
| `--only "the model drawn alone"` | 25/25 | 25/25 |
| `--only "a feature's form"` | 14/14 | 14/14 |
| `--only "the annotate pane's browser check"` | 1/1 | 1/1 |

The rail red has the same sub-check on both sides, `[real] playing the
pane's own transport moves the page's angle, chart cursor and grid numbers
with the linkage`. The pane does play, but it holds at the start for eight
samples before it moves. It was red twice on the baseline, and green in the
whole tier at `8969925b`. This diff does not touch the pane transport, so it
is not a regression here. Filed as
`ISSUE_20261210_the_rail_suites_pane_play_check_samples_before_the_transport_starts.md`
(`timing_assertion_under_load`, low).

The batch merge's whole-tier rule compares the tree this review tested
against the merged tree. The whole tier here ran on `c1ab8f39`, before
integration was merged in, so the batch merge should run the whole tier and
not cite this row.

Jeff's live log (`data/inbox/feature-identity/`) is unchanged: digest
`77156d9c…9739ea`, 211 files.

### Verdict

**APPROVE.** Round 2's one blocker is fixed, with a planted test and a
witnessed mutation. No should-fix is outstanding: round 2 closed the nits,
and the one new red is the baseline flake filed above.
