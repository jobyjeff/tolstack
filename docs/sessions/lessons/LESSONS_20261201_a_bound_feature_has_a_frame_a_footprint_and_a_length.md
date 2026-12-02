# Lessons — a_bound_feature_has_a_frame_a_footprint_and_a_length (2026-12-01)

Rows S1, S2 and S12 of `docs/SCOPE_end_stop_feature_solver.md`: a fit now
carries its size (`feature_geometry.feature_size`), and
`scripts/build_feature_frames.py` writes
`data/projections/feature-geometry/frames.json` — a frame per feature per
occurrence, `bound` / `mate` / `none`, and the coverage table. On the rail as
step 7, after the fits.

## The coverage counts (built from the main checkout's data, 2026-12-02 07:55 UTC)

The study names **50 edges whose ends are 63 distinct features** — not the 58
the handoff carried. 63 is the repo's own end rule
(`model_view.end_feature`, keyed by `topology.feature_identity_key`, the same
key the binding log uses); I could not reproduce 58 under any rule I tried
(first part of every node: 56; node ids alone: 56; unkeyed `(model, part,
node)`: 66). The difference is structural edges whose ends sit on a part
INSIDE the node's part (a race in its link), which count once per part.

| | ends |
|---|---:|
| bound | 20 |
| mate | 9 |
| none | 34 |
| of which hold a proposal | 5 |

> **Correction, 2026-12-02 (review).** The five proposed ends are not all
> among the 34 `none`: four are, and the fifth -- the lower piston head's lower
> face on the mount's end-stop surface, "the main datum" -- is a `mate` row
> (framed from `gas_spring_mount_213668_002@endstop_feather_contact`). The
> builder's `coverage.proposed` counts every end holding a proposal, whatever
> its source. Re-derived from a scratch build of the merged tree.

20 bound, not 19: Jeff bound `tan_link_upper_outer_race_od` (event 0116) at
17:29 local, after the strategy session's count. The `[real]` test asserts
every fitted end is `bound` and that there are at least 19.

Of the 34 `none`: 29 are `not_bound` (the part has a mesh: bind the feature
itself), 4 are `no_mesh` (the two NAS6403U14D and the two NAS8703DU8 shank
ends; each names the nearest meshed feature up its chain of fits — a bushing
bore, an inner race's bore, the pitch arm's link bore), 1 is `unresolved`
(the pitch arm's clocking holes, below). The builder prints the whole list by
part; it is the proposals handoff's input.

Whole model (v2's features plus v1's borrowed ends): 115 features, 133
records — 36 bound, 10 mate, 69 none.

## Footprints and lengths I could not read, and why

- `pitch_arm@pitch_arm_clocking_holes` (bound tonight, event 0117): the fit
  refuses it. Two whole Ø6.35 holes on ONE axis, 66.8 mm apart along it and
  0.0405 mm off it (1.28 % of the radius) — a cross-bore, neither a pattern
  nor "one surface" at the 0.2 % tolerance. Filed:
  `docs/issues/ISSUE_20261201_the_pitch_arms_clocking_holes_are_two_coaxial_holes_no_fit_reads.md`.
- `pitch_plate_215177_001@pitch_plate_link_attach_bore`: `disagreement` in
  the log, nothing fitted (not a study end).
- Every `mate` record: no size by design (an engaged length needs both
  sides' sizes, and the inheriting side has none).
- Read but wrong, both already filed: `tan_link_lower_inner_race_bore` fits
  the outer race's OD (R 7.141, `ISSUE_20261123_the_mount_end_outer_race_od_holds_the_inner_race_bores_four_faces.md`),
  and `tan_link_mount_bore` is the sealed bushing's Ø4.83 bore
  (`ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`) —
  so the sealed bushing's OD takes its frame from that bore. The AXIS is
  still right (the bushing's bore and OD are coaxial); no size travels.
- Worth a look, not filed: the tangential link mount's pilot bore is 9 faces
  spanning 0.700 mm, and the hub's "fastener pattern" end is one hole
  (`cylinder`, not `pattern`) while the mount's is ten.

## Is the as-modelled assembly frame linkage's frame? Yes — with two traps

Read `C:\workspace\linkage\ARCHITECTURE.md` ("The artifact") and the sweep
`vpa-pitch-p2-20261105-204957.json` (`frame`, `bodies`). The axes and origin
are one: the 217755 assembly frame (Z the spindle, X blade 1's pitch axis),
and at the sweep point nearest 72° (index 79, 72.0006°) the world joint
points coincide with the fitted centres — the tangential link's two to
1e-3 mm at its declared occurrence `prd-e-03438709.1`. Bodies: linkage's
`base` / `pitch_plate` / `blade` list v1 part ids; `frames.json` names the
model's own bodies (`base`, `blade`, `pitch_plate`, `tan_link` appear), so
`tan_link` — a link, posed by `points[i].links` — and any v2-only part need
mapping onto a linkage body or link by the propagation, not by name.

The two traps, both filed in
`docs/issues/ISSUE_20261201_the_sweeps_blade_points_are_at_zero_pitch_and_blade_1s_features_are_framed_on_sibling_blades.md`:

1. `geometry.values` for a BLADE-body point is at 0° pitch: the pitch link's
   `point_b` is (83.000, -35.355, 35.355) there and (83.000, -44.550,
   -22.700) in the 72° joint; +72° about X maps one onto the other. The
   frame statement says geometry values are in the 72° configuration. Read
   blade points from `points[i].joints` or through the poses, never from
   `geometry.values`.
2. Blade 1's own pitch link is the instrumented 546293-002, and the blade
   root is bound on blade 2's instance — so every blade-side bound frame is
   a sibling blade's. `frames.json` says so on each record
   (`occurrence.which: null`, `declared_absent: <the model's path>`).

## Decisions taken without the handoff

- **Frame origin** is the feature's middle: a plane's footprint centre (the
  minimum-area rectangle round the hull, or the rim circle's centre when
  round), the middle of a cylinder's span, a pattern's centre. In-plane
  directions: the footprint's sides; for a pattern, toward its first hole
  (a clocking reference); for a cylinder, an arbitrary right-handed pair.
- **Round** is decided on the convex hull's rim: every hull node within the
  cylinder radial fraction of one circle AND no empty wedge wider than 20°.
  Measured on the eight bound planes: round 6.7° and 13.7°; the six
  not-round have every hull node on one circle too and a 31.6°–61.9° wedge
  (a flat or a lug). Recorded in `FOOTPRINT_TOLERANCES`' comment.
- **Pieces** of a span touch at the float32 resolution of the nodes'
  coordinates (`cylinder_node_ulps`), so two faces sharing a seam always
  merge — no length threshold. Measured: the two locating bosses come out as
  two seats with a 4.5–5.0 mm relief.
- **Mates** (`MATE_INTERFACES`): a seat (shared node, no joint word) is
  `coincident`; pin in bore, press, transition, revolute, cylindrical slide,
  thread, fastener pattern `coaxial`; spherical `concentric`. `planar` and
  `clearance` are NOT mates. A mate hands on only a class its relation
  carries and the receiving node's own shape rule accepts — without that the
  pitch arm's link bore took the pitch link's ball centre as its frame.
- **Occurrences**: the study model (v2) is asked for a part's declared
  occurrence before the key's model (v1 declares none), and an enclosing
  assembly's declaration counts as a path prefix. A declaration the mesh
  does not record is NOT a licence to call the one occurrence "only".
- **Study edges are read off the documents**, not through
  `load_kinematic_study`: the rail's kinematic step is "the one leg that
  reads the sweeps", and a `[real]` test pairs the two readers' edge lists.

## Nothing written to the binding log

`C:\workspace\tolstack\data\inbox\feature-identity\`, all files, sorted
`sha256sum` of each piped through `sha256sum`:

| | files | digest |
|---|---:|---|
| before (session start) | 119 | `9576cfa5b9a3eb251f7e619d59b33b46eb5657e100d7dd5c46c6521b0d12eab7` |
| after (before the hand-back) | 119 | `9576cfa5b9a3eb251f7e619d59b33b46eb5657e100d7dd5c46c6521b0d12eab7` |

## Projections I rebuilt in the main checkout

`bindings.json` (it predated events 0116–0118), `fits.json` (now with the
size keys — additions only; linkage reads it) and `frames.json`, all from
this branch through the provenance gate.

## Verification record

- Default tier, in this worktree:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
  — **1 failed, 2746 passed, 1 skipped, 4 deselected in 544.6 s**. The one
  failure is `tests/test_viewer_js_suite.py`, the deliberate worktree red (the
  viewer's `[real]` tier has no projection here). The skip is
  `test_fit_bound_features.py:433` (a 2026-10-01 re-extraction not installed).
  The `[real]` tests in `tests/test_feature_frames.py` ran against the main
  checkout's `data/` by absolute path. Recorded on the suite-time ledger
  (inside budget).
- `node apps/viewer/run_tests.cjs`: 521/521, `[real]` tier skipped (no
  projection in a worktree). `node apps/annotate/run_tests.cjs`: 335/335.
- Witness runner, `--repo C:/workspace/tolstack` with `--only` for the five
  new python specs: 5/5 witnessed, 39 s.
- No browser suite was added or changed (`apps/` is untouched).
