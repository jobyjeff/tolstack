# LESSONS 2026-12-10 — a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form

The form arms the mesh the page draws. A set that stands or is proposed on
another mesh of the part used to be invisible there. Now it is shown on its
twins, or as a line naming its mesh. A tick no longer lets go of faces the form
did not show. The doc entry is `docs/ANNOTATION_SURFACE.md`, "A proposal on
another mesh of the part is shown in the form".

## How the pairing chooses twins

`AA.twinFaces(dicts, records, VA.faceMatches)` in `binding_state.js`.
`VA.faceMatches` is the restating rule's `sameFace`, exported from
`identity_fold.js`: area and every centroid coordinate within 1e-3, in the
part's frame. For each face on the other mesh, the twin is the drawn mesh's
face whose fingerprint matches. If the face's own id matches, that one wins.
Otherwise the lowest matching id wins. A drawn face can twin only one face. The
set **pairs** only when every face has a twin. A partial pairing is never
shown, because its tick would write the part it showed.

I measured this against the live log, using the main checkout's manifests and
part aliases (scratch script, not committed):

| proposal | feature | drawn mesh | twins |
|---|---|---|---|
| 0189 | blade_root_outboard_bearing_seat | design blade `bb3745d2` | 4156→4033, 4157→4034 |
| 0194 | blade_root_pitch_arm_shoulder | design blade | 1079→**1079** (also 6432) |
| 0190 | blade_root_inboard_bearing_race | design blade | 1072→**1072** (also 6413), 1073→**1073** (also 6415) |
| 0195 | pitch_link_lower_sphere_centre | 213862-002 `b221f534` | 26→104, 27→105 |
| 0196 | pitch_link_upper_sphere_centre | 213862-002 | 62→140, 63→141 |
| 0197 | pitch_link_lower_race_bore | 213861-002 `afcc3c14` | **none** (80, 81) |
| 0198 | pitch_link_upper_race_bore | 213861-002 | **none** (74, 75) |

**Did not pair: 0197 and 0198.** Blade 1's instrumented link (546293-002) has
an r 7.144 bore that is not where 213861-002's is. The design blade holds the
fitting twice (solids 2 and 17), so 0190 and 0194 each have two coincident
twins. The own-id rule picks the solid-2 face, the same solid the proposal
named on blade 1's mesh.

## Writing back: the faces they twin

Python refuses a `ratifies` whose faces do not include the proposal's own
(sha, face) keys (`_answers`, "binds a different face"). An event is also on
one mesh only. So the tick cannot accept 0194 by writing design-blade face 1079.
`editPlanFaces` handles this: when **every** face of the set is a twin, the tick
writes the faces they twin. Otherwise it writes the drawn mesh's faces, and a
proposal on the other mesh is not answered. It stays open, which is honest.

`edit.twins` holds one other mesh. Taking a twinned correction replaces it.
Taking a twinned addition from the same mesh merges into it.

## What the form says on each path

| path | set | Suggested | tick |
|---|---|---|---|
| Standing proposal on another mesh, pairs (0189, 0194) | the twins, e.g. `solid 2 · flat` | as before | active; writes an accept on blade 1's mesh |
| Correction on another mesh, pairs (0190, 0195, 0196) | his set | `solid 2 · round · r 32.4920 mm · 2 segments` · `suggested · medium · adds 2 · takes out 2` | taken, then ticked: an accept on the proposal's mesh, superseding his binding |
| Correction on another mesh, does not pair (0197, 0198) | his set | `on 546293-002 · 2 faces` · `suggested · high` | taking it re-arms the form on 546293-002 with faces 80/81. The set's line then offers the way back: `on 213861-002 pitch link, propeller · 4 faces` · `bound` |
| Standing faces on another mesh that do not pair (0197's feature after its accept) | empty | `on 546293-002 · 2 faces` · `bound` | idle. Pressing it writes nothing (`unshown`), and so do Next and Enter |

All writes go through the pane's `edit ok`, so one guard covers the tick
button, Next, Enter and the right-click menu's accept. The guard is
`AA.planEditCommit`'s `unshown`: an empty or untouched set writes only the
dismissals. Unbind is still the way to let go. The shell's own Next guard from
2026-12-10 is unchanged.

**Sites.** Reached: the form's set line (`openEdit`), the Suggested list
(`editSuggestions`), Next's Unchecked walk (the set is no longer empty), the
derived view (`viewFaces` falls back to a proposal's twins), and the tick's
idle state (`editSnapshot.changed`). Left alone, and filed in
`ISSUE_20261210_what_a_set_on_another_mesh_of_the_part_still_does_not_reach.md`:
the scene's bound marks, a disagreement across meshes, the old same-mesh
proposals an accepted move leaves open, and where the re-armed mesh is drawn.

## A defect the walk found, fixed here

On 0195 the Suggested line `104-105 · suggested · high · adds 1` belonged to
**0008**, not 0195. The old proposal names face 104, and `put` widens a face to
its surface, which gave 104+105. 0195's twinned line had the same key and was
deduplicated away. So the tick ratified 0008 and 0012 on 213862-002 (scratch
events 0215 and 0216, kept in `data/scratch/mesh1210_firstpass/`), and 0195
stayed open. The fix: a twinned line takes a key from a line that got the same
faces only by widening. After the fix, 0196 read `proposal-0196` and its tick
accepted 0196 on 546293-002 (0217).

## The walk (deliverable 3)

The scratch root is `data/scratch/mesh1210`: a copy of the main checkout's
inbox (the live log through 0210), meshes and projections. It was rebuilt by
`data/scratch/mesh1210_tools/build.sh` from `18150c93` (all nine builders exit
0) and driven by `tests/debug_walk_merged_page_20261114.mjs --port 8877`. Shots
are in `shots/a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form/`.

**First pass** (events kept in `data/scratch/mesh1210_firstpass/`):

- `01`/`01b`: the shoulder (0194) opens with `solid 2 · flat`. The tick
  wrote **0211**, an accept of 0194 on `a8845282` face 1079.
- `02`: the outboard seat (0189) opens with its two faces. Enter wrote
  **0212**, an accept of 0189 on `a8845282` faces 4156 and 4157.
- `03`/`03b`: 0190 hovered, then taken. The tick wrote **0213**, an accept of
  0190 on `a8845282` faces 1072 and 1073, superseding 0210.
- `04`/`04b`: 0197's line `on 546293-002 · 2 faces`, then the form re-armed
  there. The tick wrote **0214**, an accept of 0197 on `99d065c9` faces 80 and
  81.
- `05`: 0198's line. Esc closed it, and nothing was written.
- `06`: 0195. **0215** and **0216** wrote the defect above.
- `07`: 0196 after the fix. **0217** is an accept of 0196 on `99d065c9` faces
  62 and 63.
- `08`: 0197's feature reopened. Its set is empty, the `bound` line names
  546293-002, and the tick wrote nothing (still 217 events).

The scratch log through 0217 folds in Python (`build_feature_identity_projection.py`,
exit 0). All seven features read `bound`.

**Second pass, Next:** I moved 0211–0217 out, rebuilt the served copy and
filtered the tree to Unchecked (two features in v2). `09_next_walk_1`: the
shoulder showed `5/21` with its face. **Next** wrote **0211**, an accept of
0194, and opened the seat at `6/21` with its two faces (`09_next_walk_2`). The
tick wrote **0212**, an accept of 0189. Both are on `a8845282`, and the log
folds.

Jeff's live log: `(ls; cat *.json) | sha256sum` over
`data/inbox/feature-identity/` was `8779dfe0…bfd5ea` before and after.

## Decisions not in the handoff

- **The accept goes on the proposal's mesh, not the drawn one.** It has to:
  Python's ratification rule requires it. This moves a feature Jeff bound on
  213862-002 onto 546293-002 when he accepts 0195 or 0196. That is what the
  agent proposed.
- **A re-armed mesh is let go with the arm** (`restore.opened`). It is opened
  without framing unless Frame the part being bound is on.
- **A line with no face on the drawn mesh lights nothing** on hover
  (`nav.js`). Before this change it posted `hover face <sha>` with no ids, and
  the pane showed an error banner (seen in `04b`).

## Gotchas

- `pytest -n` is refused here (no xdist). The memory note was right.
- The walk page reads the **served** log copy, so after you move events out of
  the scratch inbox, rebuild the identity projection first.
- A part's features are under a twisty in the tree
  (`button[data-nav-twisty="p:<part>"]`). Until it is opened, the feature rows
  are not in the DOM.

## Test record

- **Default tier**, worktree, `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`:
  1 failed, 3225 passed, 1 skipped, 4 deselected, in 675 s. The failure is
  `test_viewer_js_suite_is_green`, the worktree node-fs skip wrapper (no
  projection in a worktree), and its tier is armed below. 675 s is over budget
  by 1m15s. The run is on the ledger and appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  After the docs edit I re-ran the doc-reading modules: 1317 passed.
- **Viewer fast tier**:
  - `node apps/viewer/run_tests.cjs`: 531/531, with the node-fs tier skipped.
  - With `--repo C:/workspace/tolstack/data/scratch/mesh1210`: 634/634, armed.
- **Annotate fast tier**: `node apps/annotate/run_tests.cjs` gave 343/343,
  including its `[real]` checks. This branch adds 2 checks. `DECLARED_GUARDS`
  is now 343.
- **Browser**, `--repo` the scratch root, one `--only` each:
  - "the annotate pane's browser check": 1/1, 342 s;
  - "a feature's form (…)": 14/14, 191 s.
- **Witness**: one run, `--repo` the scratch root, `--only` for both new specs
  and the re-anchored `c4489958`. 4/4 witnessed in 11m39s.

## Found on arrival

Nothing. The worktree was clean. The main checkout was touched only in its
gitignored `data/scratch/`.
