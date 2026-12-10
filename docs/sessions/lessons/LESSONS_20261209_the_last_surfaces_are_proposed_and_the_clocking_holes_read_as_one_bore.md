# LESSONS 2026-12-09 — the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore

Four of the five rows now carry values at both stops. The fifth, the blade
root's clocking clearance, now has a bore that fits. It waits on Jeff's tick of
0209, and after that on a propagation rule another handoff owns. Morning list:
`BIND_20261209_last_end_stop_surfaces.md`.

## The five rows, before and after

Read from `composed.stops[].rows` of study
`vpa_end_stop_v2_blade_pitch_at_the_stops`. Both roots were rebuilt from this
branch into `C:/workspace/tolstack/data/scratch/last1209/` (gitignored) by
`tools/build.sh` (every builder with `--data-root`, contact suggestions copied
from the main checkout rather than rebuilt; none of the five reads them).
`before/` is the base tree `b32bbd96` over Jeff's log through 0200. `final/`
is `10b7babd` over the real log after my writes, through 0209. Nothing was
rebuilt or served on 8000.

| row | before (both stops) | after −7 | after +72 |
|---|---|---:|---:|
| `pitch_link_bolt_in_flanged_bushing` | gap `unframed_support`, 0 | term 0.027038 | term 0.026492 |
| `tan_link_bolt_in_flanged_bushing` | gap `unframed_support`, 0 | term 0.008181 | term 0.012823 |
| `tan_link_mount_sealed_bushing_wall` | gap `no_frame`, 0 | term 0.001973 | term 0.003092 |
| `tan_link_mount_screw_in_sealed_bushing` | gap `no_frame`, 0 | term 0.003755 | term 0.005885 |
| `blade_root_clocking_fastener_clearance` | gap `no_pattern_radius`, 0 | gap `other_occurrence` | gap `other_occurrence` |

Gaps went from 15 to 11 at each stop (the handoff's count of 16 was off a
2026-12-09T03:54Z trunk build). Worst case −7: 2.151 → 2.192. Worst case +72:
0.717 → 0.765. One more row moved in `final/`:
`pitch_plate_slide_bushings_to_piston_body`, `no_ring_span` →
`contact_no_closed_form`. That comes from **Jeff's own event 0201**
(gas-spring mount bushing bore, written mid-session). It did not move in a
root with my proposals but without his 0201, so it is not this change.

- **Lug rows vs the 12-02 issue's numbers.** Binding the far walls alone
  (scratch `plateonly/`) reproduces the issue's 0.02671 / 0.02617 and
  0.00821 / 0.01287 exactly. Also binding the straight bushings' own bores
  moves each support's point to the middle of the fit's own hole (3.16 long),
  which `zone_rules` takes before the plate wall. Hence +1.2 % / −0.4 %.
- **The screw row did not need a frames-builder fix.** With the sealed
  bushing's bore framed, both mount rows stopped again as
  `unframed_support`: the screw is held at two places, and the far one (the
  countersunk bushing in the other cheek) had nothing bound. Two more
  proposals (0207, 0208) closed it. Deliverable 3 asked to fix the frames
  builder if the row still stopped; the reason was data, not code.
- **The clocking row.** Before, the root's holes were framed from the pitch
  arm across the fit (`source: mate`, no pieces). Once 0161 fits, the
  frames builder takes its own fit instead. That fit is on the design blade mesh,
  whose occurrence is blade 2 to 5's, so the row says `other_occurrence`. That is
  correct, and no worse than before (a gap either way). 0209 puts the same
  twelve faces on blade 1's mesh. With its tick simulated in scratch
  `ticked/`, the row moves to `unresolved_loop`, which is
  `ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md`
  (filed by the dependency handoff; addendum added).

  **Gotcha:** a simulated accept must carry `supersedes: <0161's event_id>`.
  Without it the feature folds `disagreement` (two human binds) and is framed
  from its mate again, which looks like "the tick did nothing".

## The proposals (all `agent:the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore`)

| event | feature | mesh, faces | confidence | stands? |
|---|---|---|---|---|
| 0202 | plate `pitch_plate_link_straight_bushing_bore` | `0d6f23ee` 1380, 1381 | high | yes, no human event on it |
| 0203 | plate `pitch_plate_tan_link_straight_bushing_bore` | `0d6f23ee` 1370, 1371 | high | yes |
| 0204 | `bushing_214820_002@pitch_link_straight_bushing_bore` | `64fc8465` 4, 5 | high | yes |
| 0205 | `straight_bushing_214820_002@tan_link_straight_bushing_bore` | `64fc8465` 4, 5 | high | yes |
| 0206 | `sealed_bushing_214723_002@tan_link_mount_sealed_bushing_bore` | `fec3cf49` 20–23, 48, 49 | high | yes |
| 0207 | `tan_link_mount_215175_002@tan_link_mount_far_cheek_bore` | `9913d0cf` 706, 707 | high | yes |
| 0208 | `countersunk_bushing_214936_002@tan_link_mount_countersunk_bushing_bore` | `f7a08ff4` 4, 5 | high | yes |
| 0209 | `blade_root@blade_root_pitch_arm_clocking_holes` | `a8845282` 5775–5778, 8706–8709, 8875–8878 | high | **no**: a suggested correction of Jeff's 0161, waits for his tick |

Evidence, measured on each mesh before writing:

- **Far walls:** Ø8.520 (r 4.2600) both, coaxial with the bound Ø7.950 flanged
  bores to about 0.0015. 2.20 long (pitch) and **2.70** (tangential: the
  node's note says 2.20, so I filed
  `ISSUE_20261209_the_tangential_lug_far_wall_note_says_2_20_long_and_the_mesh_says_2_70.md`).
- **Straight bushing bores:** Ø4.826, 3.16 long, coaxial with the Ø8.506
  outside. The basis cites 214820-002 A.1 (Ø 4.826 +0.038/0, ⌖ Ø0.02 A). The
  drawing's arrival also leaves the two transition fits' notes saying "its
  drawing is not in data/inbox/drawings/". That is already
  `ISSUE_20261118_the_pitch_plate_bushing_fits_wait_on_the_nas77_sheet_and_214820_drawing.md`
  on integration, so I filed nothing. The fits are not among the five rows.
- **Sealed bushing bore (deliverable 2), and whether it stands.** It stands,
  under the high-confidence rule: no human has written any event on
  `sealed_bushing_214723_002@tan_link_mount_sealed_bushing_bore`. The
  evidence is identity-grade: Ø4.830 matches the 214723-002-A callout to the
  micron, and it is the faces the node's note names. Jeff's 0179 is a
  *different feature's* event (`tan_link_mount_bore`, keyed under v1), so it
  does not end the standing here. **The faces differ from the issue's:** the
  issue named 1569–1572/1597/1598 of the mount mesh (`9913d0cf`, solid 8).
  `propose_bindings.py` would refuse those as `wrong_part`, because the
  bushing's feature reads only the bushing's meshes (`fec3cf49`). Faces
  20–23/48/49 there are the same surface (same areas, same Ø, the same two
  pieces either side of the O-ring groove). 0180 (medium, the mount bore's
  correction) is unchanged and is on the BIND list.
- **Far cheek bore:** Ø9.000 (215198-A DETAIL B, Ø 9.000 +0.015/0), 2.45 long,
  the only cylinder of that size on the screw's line.
- **Countersunk bushing bore:** Ø4.826, 3.01 long, the mesh's only bore. I did
  not open 214936-002-A.pdf, so the basis quotes no callout.

**The log:** 202 files before my write (Jeff wrote 0201 during the session),
digest `7b9fea21d81580cd360ae8c6bc8cbb450d6720ef8394ac5845f7d32d56e71f66`.
After: 210 files, `dfe494796fb6aa0409a610513d5e95d51f3ec17b46688c17342d0bf08af1d3ab`.
The digest of the 202 pre-existing files after the write is again `7b9fea21…`,
so no existing file changed. Added: `0202_…` through `0209_…_proposed.json`
(the eight above). Recipe: `sha256sum * | sha256sum` in
`data/inbox/feature-identity/`.

## The coaxial reading (deliverable 4)

**Why solid 25's pieces would not join solid 29's.** It was not a threshold.
`coaxial_holes` took its "holes" from `surface_groups`, which is greedy: a
face joins the first group holding a face it is one surface with. And
`same_surface(a, b)` measures b's axis point off **a's** line. The inner
fitting's long faces (7.65 long) tilt by about 0.0003 rad, which is 0.021 off at
the far side of the boss, past one surface's 0.00635 (2e-3 × r). The short
outer-layer rings agree with both sides. So one group took ten faces from both
sides of the boss and the far inner fitting's two faces were left alone. Each
group's span then ran end to end, so the spans "overlapped" and the set was
`other`. On top of that, the pieces really overlap: each layer's ring overlaps
its neighbour's by about 0.2 (solid 19's ring −4.225..−3.791 against 17's ..−4.029
and 15's −3.952..). So a "spans do not overlap" rule could never have passed
this bore.

**The change** (`feature_geometry.coaxial_holes`, `_one_surface`). Pieces
are now formed along the axis: faces whose spans overlap or touch are one
piece. Each piece must be one surface, chained, with the test tried in either
order; it must also go round. Two or more pieces make one cylinder in pieces.
Radius, direction and axis-distance checks are unchanged. **No number in
`COAXIAL_TOLERANCES` moved.** Two eccentric bores whose spans overlap still
fail, at the one-surface test (`test_overlapping_rings_that_are_not_one_surface_stay_other`).

**Re-measured over every multi-face set in Jeff's log** (55 distinct
(mesh, faces) sets across bound, accepted and proposed events, through 0200).
The old function was a copy of the base tree's module. **54 unchanged, one
changed:**

| events | mesh | faces | before | after |
|---|---|---:|---|---|
| 0161 bound `blade_root_pitch_arm_clocking_holes` | `bb3745d2` | 12 | other | cylindrical / coaxial_holes |

The full 55-row table was printed by the scratchpad script
`remeasure.py`. Every other row's class (cylindrical, planar, spherical,
hole_pattern, cylindrical/coaxial_holes) is the same before and after. 0161
now reads Ø6.3498 through the pitch axis: two pieces of 9.434, a gap of
45.132, 64.000 end to end. Blade 1's mesh gives the same to the micron.

**Tests (value-level, `tests/test_hole_pattern.py`):** a synthetic
three-layer bore built so the greedy groups straddle the boss (red under the
old rule, green now), the same bore with one ring eccentric (`other` under
both), and `[real]` Jeff's twelve faces on the design mesh (red under the
old rule). The old-rule run patched `fg.coaxial_holes` with the base tree's
copy through a scratchpad pytest plugin: the two acceptance tests failed and
the rest of the file passed.

**Witness specs.** The 12-02 spec on
`test_holes_off_one_axis_or_overlapping_along_it_are_not_one_cylinder`
anchored on the removed `spans` overlap line. I re-pointed it at the
off-axis check, which that test's first assertion is about. The overlap half
of its old contract now belongs to the new spec on
`test_overlapping_rings_that_are_not_one_surface_stay_other` (mutation: drop
the one-surface test).

## Section shots (`shots/the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore/`)

Sections through each bore's axis, drawn straight off the mesh buffers
(`tools/section.py` in the scratch root, numpy and matplotlib from linkage's
venv). Every shot was read after it was made:

- `01_pitch_lug_far_wall.png`: the Ø7.950 flanged bore (blue) and the Ø8.520 far
  wall (red), on one centre line, the wall visibly the larger and 2.2 long.
  Only the bores and their chamfers show. The plate's flat faces cross the
  window edge, so the clip drops them.
- `02_tan_lug_far_wall.png`: the same for the tangential lug, wall 2.7 long.
- `03_mount_sealed_bushing_bore.png`: the mount mesh. The bushing's Ø4.830 bore
  (red) sits in two pieces either side of the O-ring groove (the two circles
  are the O-rings), inside the Ø12.290 mount bore (blue), with the Ø9.000 far
  cheek bore (green) across the clevis. This is the picture behind 0206/0207,
  and it shows why 0179's faces are the bushing's, not the mount bore's.
- `04_sealed_bushing_own_mesh.png`: the bushing on its own mesh, the faces
  0206 binds.
- `05_blade1_clocking_bore.png`: blade 1's clocking bore. The inner fitting
  (red) and the two thin outer layers (blue, green) overlap at each end, and
  the two pieces sit 45 mm apart across the pitch axis.

## Found on arrival

Nothing: the worktree was clean, and I did not touch the main checkout
outside the gitignored `data/` (the scratch root and Jeff's log, through the
script).

## Left

- Jeff's tick of 0209, filed as `needs: jeff` on
  `ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`
  (kept `open`). 0193 can then be rejected.

  > **Review correction, 2026-12-09.** 0209 is the same twelve surfaces on
  > another mesh, which Jeff's form shows as an unchanged set; his tick would
  > write nothing. Handoff `the_same_faces_on_another_mesh_are_not_a_correction`
  > (staged on `integration` after this branch was cut, and naming 0209) makes
  > such a proposal stand without him. The review removed the `needs: jeff`
  > ask from the issue and marked the BIND row.
- The root-side `unresolved_loop`: the issue above, owned by strategy.
- The scratch root `data/scratch/last1209/` is safe to delete after review.

## Test record

- **Default tier**, from this worktree at `2dd667ab`:
  `PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs`
  ran **2 failed, 3141 passed, 23 skipped, 4 deselected in 474.63 s**
  (ledger: 476 s, inside budget). Both failures are the JS-suite wrappers
  (`test_viewer_js_suite_is_green`, `test_annotate_js_suite_is_green`). Each
  refuses the main checkout's projection, built from trunk `815efeeb`: the
  worktree red CLAUDE.md describes. The skips have the same cause (the
  `[real]` frames, zone-rules and contact checks read that projection), plus
  one missing re-extraction in `test_fit_bound_features`.
- **Viewer fast tier**, `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/last1209/final`
  (a root rebuilt from `2dd667ab`, with crops, and a copy of this tree's
  `docs/`): **628/628 passed**, `[real]` armed. Against the main checkout it is
  526/527 with the node-fs tier refused, for the same reason.
- **Annotate fast tier**, `node apps/annotate/run_tests.cjs`: **333/333 passed**,
  but its two `[real]` tiers SKIPPED (planStudyTrace over the real projection,
  face suggestions over the live pitch-link joint). They read the main
  checkout's trunk-built `topologies.json`, and this runner takes no `--repo`,
  so I could not arm them from here. Not run, not passed: the review's
  post-merge run is the first that can.
- **Witness**, `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack --only "test_overlapping_rings_that_are_not_one_surface_stay_other" --only "test_holes_off_one_axis_or_overlapping_along_it_are_not_one_cylinder"`:
  **2/2 witnessed** in 39 s.
- No browser suite was added or changed, and nothing under `apps/` was touched.
