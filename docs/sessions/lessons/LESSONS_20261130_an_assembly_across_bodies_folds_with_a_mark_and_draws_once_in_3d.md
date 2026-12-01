# LESSONS 2026-11-30 — an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d

Handoff: `docs/sessions/HANDOFF_20261130_an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d.md`.
Closes row 1 (option a) and row 2 (option c) of
`ISSUE_20261120_a_folded_assembly_in_two_bodies_sits_in_one_bodys_bracket_and_a_sub_assemblys_name_is_on_hover_only.md`
and the 3D half of
`ISSUE_20261120_an_assembly_in_no_body_is_listed_twice_in_the_nav_and_posed_by_nothing_in_3d.md`.

## What was built

- **Grid, the fold across bodies.** `VA.gridPlan`'s rollup carries `bodies`
  (the bodies of the rows it stands for, walk order). `VA.gridBraces` returns
  `across` — per folded row, those bodies when there are two or more *and*
  body brackets are drawn — and the row's muted count gets "across N bodies",
  the bodies named on hover ("Its parts move with pitch plate, pitch link and
  blade 1"). With the assemblies outermost there is no body bracket to sit in
  wrongly, so nothing is said.
- **Grid, the sub-assembly's name.** An assembly not `named` on its first row
  (a race starts every bearing run) gets `nameRow`: the last row of a run of
  two or more that no bracket inside it labels, deepest runs first. On v2
  with the assemblies outermost that is four bearing runs. A run whose every
  later row starts a race's label keeps the fold-hover name only.
- **3D, draw once.** The rule needs a *count*, not just "every child has a
  mesh": v2's 215177-001 plate assembly mesh holds **10** leaf products and
  the model names 3 of them (plate, two flanged bushings), so "members have
  meshes" alone would have deleted six real bushings from the scene. So
  `AA.coveredAssemblies` drops an assembly's mesh only when each child has a
  mesh of its own (not the parent's: a race is a solid of its bearing's) and
  those meshes' `n_leaf_descendants` sum to the assembly mesh's. v2: the pitch
  link (3 = 1+1+1) and the tangential link (3) are covered; the plate is not.
  `readMeshOccurrences` now returns `leavesOf`. `modelAloneShas` skips covered
  parts; `AA.drawnMeshesFor` maps a covered assembly's part id (or its sha,
  when every part on it is covered) to its members' meshes, used by
  `isolate`, `isolate parts`, `show`/`open-part` and `hide`. `open-part <sha>`
  still opens exactly that mesh (the parts list's tick, the autotest).
- **3D in a sweep.** The machined pitch link is pinned at its assembly's own
  path, a key only the *pinned* table records (copied from the instrumented
  546293 mesh), so `sweepCarriedOccurrences` over `occ.all` never saw it.
  `sweepDrawPlan` now pools the pinned copies too; the machined link rides the
  `pitch_link` subject. The assembly mesh is still *matched* (it is what the
  link's pose is found from) — it is just not opened.

## Surprises

- **`isolate off` lifts the page's own part scope.** `restoreIsolation` sets
  `state.partScope = null`, and the viewer re-posts its `isolate parts` scope
  only on change. A check that ran `isolate pitch_link` / `isolate off`
  mid-suite turned four later look checks red and hid every part after the
  sweep left. The isolate check is now the last thing the suite does. Not a
  product bug I changed; worth knowing before putting an isolate anywhere but
  the end of a browser suite.
- **Four of Jeff's bindings live on the link assembly meshes** (v1's sphere
  centres, read by v2 through reused ids). With those meshes not drawn they
  light nothing. Filed:
  `ISSUE_20261201_a_face_bound_on_a_link_assemblys_mesh_has_no_drawn_surface.md`.
- The first P2 witness mutation (skip opening a carried row at exactly a
  matched path) was NOT WITNESSED: the model has already opened the machined
  link at rest. The open-loop exception stays (it is what opens the member
  when nothing did before the run) but nothing witnesses it; the spec now
  mutates the carried pool, which is what poses it.
- Three existing specs had anchors on lines this change rewrote
  (`aloneShas`, `scopeToParts`' targets, the label class line); re-anchored,
  and run in the second witness batch.

## Sites

The grid mark reaches the folded row on every page that draws the topology
grid with body brackets; the foot name every grid with assembly brackets.
The 3D rule reaches every model drawn alone (v2) — at rest, scoped, isolated,
shown/hidden by id, and in sweep mode. Not reached: v1 (no part declares a
`parent`, so nothing is an assembly to cover; its own double draw is
`ISSUE_20261001_the_pitch_link_assembly_mesh_and_its_own_two_bearings_are_both_drawn_in_sweep_mode.md`,
addendum added), and a partly covered assembly (the plate), which is drawn
whole beside its members — the mesh is one object and one solid of it cannot
be hidden. `goto`'s element isolate passes shas from `planScopeFilter`; a
covered assembly's sha expands there too.

## The shots (`shots/an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d/`)

Taken with `node tests/debug_assembly_across_bodies_20261130.mjs` on this
branch's tree, real data read over HTTP (no grant, nothing written), at
1920×1080 and 1280×800; `probe_log.txt` has the measured numbers.

- `grid_bodies_links_open_*` — v2's grid, Bodies outermost, both links open.
- `grid_bodies_tan_link_212956_005_folded_*`, `grid_bodies_pitch_link_folded_*`
  — both links folded: each one row in its first body's bracket (ground;
  pitch plate) with "across 3 bodies" muted after its "10 dimensions".
- `grid_assemblies_bearing_name_{1..4}_*` — Assemblies outermost, the four
  bearing runs of two or more rows, the bearing's number in italic on the
  run's last row under the race's. It is the number only (the bracket
  convention), so it reads "MS14101-3" twice; filed as
  `ISSUE_20261201_a_sub_assemblys_name_on_its_runs_last_row_is_its_number_alone.md`.
- `3d_model_*` — the whole model at rest: 20 meshes, the pitch link drawn by
  its machined link (1 place) and its bearing mesh (2 places), 150 faces of
  the assembly mesh's 150.
- `3d_model_framed_on_the_pitch_link_*` — the same, framed on the link.
- `3d_pitch_link_alone_*` — `isolate pitch_link`: 2 meshes, 150 faces.

Left as it was: the row backgrounds still carry body tints under the
assemblies-outermost view (the first issue's closing note); on v2 it reads
as harmless.

## Test record

See the report for the final counts; the runs, in this worktree unless said:

- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` — 620/620.
- `node apps/annotate/run_tests.cjs` — 335/335 (its `[real]` checks read the
  main checkout's `data/meshes` by absolute path).
- `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs` —
  2720 passed, 1 skipped, 1 failed: `tests/test_viewer_js_suite.py`, the
  worktree's deliberate red (no `data/projections` here); its tier is the
  `--repo` run above. 515 s, recorded (`inside budget`).
- Browser `--only "the model drawn alone"` — 25/25 (baseline on the branch
  base, a `git archive 33df1b16` export: 22/22).
- Witness: batch 1, nine new specs — 8/9 (the P2 one, see above); batch 2 —
  see the report.
- Witness batch 2 (the P2 spec re-pointed, plus the three re-anchored specs)
  — 4/4 witnessed, 18m31s. Two batches, not one: the re-anchors were found by
  the pytest run that followed the first.
- Browser `--only` on the neighbours the 3D rule reaches: "the Groups
  switches" 11/11, "the right-click menus" 11/11, "the tree holds still" 5/5,
  "the model drawn alone" 25/25 (re-run on the final tree).
