# LESSONS 2026-11-30 — the_mount_carries_its_sealed_bushing_pressed_into_its_bore

v2 now has the 214723-002 sealed bushing at the drawn tangential link's mount
end. It is a press fit in the mount's attachment bore. Its flange seats on the
mount, and the mount-end inner race's face seats on the flange. The screw
through the bushing and the race has no mesh. So the race's bore still sits on
a stand-in pin, under the old id, and the pin now starts at the bushing's bore.

## The stack as authored, step by step

All mesh numbers below are measurements, never values. They are in the
assembly frame: the 215175-001 mesh is placed at the identity, and the other
meshes are placed by their recorded instance. **t** is the distance along the
bushing's axis from the mount-end ball centre (79.428, 62.430, 110.027). The
axis points along world −x, towards the mount's outer cheek.

| # | step | kind | what shows it |
|---|---|---|---|
| 1 | `tan_link_mount_bore`: the mount's attachment bore | node (existing) | 215175-A DETAIL B, "3 PLACES". On the 215175-001 mesh it is faces 768/769 of solid 0, Ø12.290, coaxial with the bushing |
| 2 | `tan_link_mount_sealed_bushing_press_fit`: the bushing's outer cylinder in that bore | `press_fit` gap | 215175-A flag note 3, "PRESS FIT OR SHRINK FIT … PER JPS00078"; Jeff, 2026-11-30. Bushing mesh faces 38/39, Ø12.320 (214723-002-A datum B) |
| 3 | `tan_link_mount_sealed_bushing_seat`: the flange underside on the mount | node on both parts | 214723-002-A datum A. Bushing face 45 at t 5.13 and mount face 810 at t 5.15: the same plane to 0.02 |
| 4 | `tan_link_mount_bore_to_sealed_bushing_seat`: the mount's bore to that face | dimension of the mount | needed so the shared seat has a dimension on the mount's side, as the plate lugs have |
| 5 | `tan_link_mount_sealed_bushing_wall`: outer cylinder to bore | dimension of the bushing | 214723-002-A: Ø12.320 datum B and Ø4.830 ⌖ to A B |
| 6 | `tan_link_mount_sealed_bushing_bore`: the bushing's bore | node | Bushing faces 20–23, 48, 49, Ø4.830. The inner groove (Ø7.590, faces 14/17) holds the AS3209-008 O-ring, whose .176 in ID seals on the screw |
| 7 | `tan_link_mount_sealed_bushing_flange_thickness`: the flange underside to its outer face | dimension of the bushing | 214723-002-A's 1.58. On the mesh, face 26 is at t 3.55 and face 45 at t 5.13 |
| 8 | `tan_link_mount_sealed_bushing_bore_to_flange`: the bore to the flange's outer face | dimension of the bushing | the same sheet |
| 9 | `tan_link_lower_inner_race_bushing_seat`: the race's face on the flange's outer face | node on both parts | MS14101-3 face 34 (solid 1) is at t 3.556, and bushing face 26 is 0.003 from it |
| 10 | `tan_link_lower_inner_race_face_to_ball`: that face to the ball centre | dimension of the race | the race's own geometry; MS14101-3's sheet is not read for it here |
| 11 | **`tan_link_lower_inner_race_on_mount`: the race's bore on the bushing's bore** | `pin_in_bore` gap, **stand-in** | below |

The external O-ring groove (Ø9.50, faces 8/11) holds the AS3209-012. Neither
O-ring is authored.

**The meshes within 16 mm of the ball:** the machined link and the
MS14101-3; the 215175-001 assembly mesh (solid 0 is the machined mount, and
solid 8 is this bushing); `asm217755_215198_001`; the bushing at t 3.55 to
11.25; and `asm217755_214936_002` at t −8.32 to −3.56. The mount is a clevis.
The race sits between the sealed bushing's flange (one cheek) and the
214936-002 countersunk bushing (the other cheek). The race's other face,
face 35, is at t −3.556, against the 214936-002's end.

**What the meshes do not have:** the screw. The 217755-001 A.1 STEP has a
collector `P7-213456-001` "COLLECTOR, TAN LINK TO MOUNT FASTENERS" at each
mount, and the drawn one is instance `prd-e-02954553.1` under
`prd-e-04224110`. It holds NAS1153E14D (flush-head screw, .1900-32 X .875"
grip), 214936-002 (countersunk plain bushing, .1900" ID), MS9363-09 (slotted
nut), MS51412-21, MS24665-153 (cotter pin) and an AS3209-012. Only the
214936-002 has a mesh. Neither 215175-A nor any mesh shows the screw.
That is why step 11 stays a stand-in. The sealed bushing's own sub-assembly
is `P2-215175` (instances `prd-e-02954553.1/.2/.3` under 215175-001.1). It
holds the bushing and its two O-rings, and the bushing's instance there is
`.3`, 3.5 mm from the ball.

## Stand-ins and the questions they leave for Jeff

Filed as `docs/issues/ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`
(`audience: strategy`), with options and a recommendation for each:

1. **Step 11 is a stand-in for the NAS1153E14D screw.** Should the screw and
   the 214936-002 be authored the way the plate-end bolt stacks were? That
   would mean the screw's shank in three bores, the countersunk bushing in the
   other cheek, and the race's other face clamped. The screw has no mesh, so
   its shank could not be bound.
2. **The mount cannot be the bushing's parent.** `tan_link_mount_215175_002`
   is the 215175-001 assembly by its drawing and its mesh. But it carries the
   machined mount's (215198-001) features, and a part with children carries no
   node. So the bushing is a top-level part of ground. Splitting the mount the
   way 215177/215735 were split would rekey the seven mount bindings,
   0101–0109.
3. **Two bindings now sit on a neighbouring cylinder** (below).

## What became of events 0112–0114 (and 0106)

The log was not written. Before and after this session it had 116 files, and
the hash of `sha256sum * | sha256sum` was
`e3e9fd53dce27e63e19ece7e8084e064047b118d2f8cd8b4e1309310d358808d` both times.
Every event below is node-keyed, every node it names kept its id, and all of
them still fold.

- **0113** binds `tan_link_lower_ball_centre` to faces 26/27, the ball. It is
  unchanged and right.
- **0114** binds `tan_link_lower_outer_race_od` to faces 0, 1, 20 and 21, the
  outer race's outside cylinder, r 7.141. It is unchanged and right.
- **0112** binds `tan_link_lower_inner_race_bore` to the same faces 0, 1, 20
  and 21. That is the outer race's outside cylinder, not the inner race's
  bore. Its fit in `fits.json` is r 7.141, the MS14101-3 outer race's Ø14.28.
  The axis is right, because the cylinders are concentric. The radius is
  wrong for anything that reads it. **The rebind Jeff would make is faces 30
  and 31 of mesh `34f032f0…` (solid 1, r 2.410), the inner race's bore.**
- **0106** (found on the way). It is v1's key,
  `tan_link_mount_215175_002@tan_link_mount_bore`, and v2 reads it through
  `ids_from`: the tree shows the mount at "7 of 8" bound. It binds face 1569
  of the 215175-001 mesh, which is **solid 8, the sealed bushing's Ø4.83
  bore**. In v1 there is no bushing, so it is a fair pick for the attachment
  bore there. In v2, `tan_link_mount_bore` is now the mount's Ø12.290 bore
  the bushing is pressed into, faces 768/769 of solid 0. The bushing's bore is
  its own feature now. Same axis, different cylinder.

**The four sphere centres held.** The whole of `fits.json` is identical before
and after the rebuild, compared entry by entry: 34 fitted, 5 spherical, and
the one disagreement is the one there before.

## The map

The base district is one column. A district may enclose no other box, and the
bushing belongs between the race (row 5) and the mount. So the mount moved
from row 6 to row 7 and the bushing took row 6. The hub stays at row 9 with
the blade row.

`node tests/debug_map_arrangement.mjs` (the page's own `VA.mapLayout`), on
this branch's projection:

- **0 notes, 0 crossings**, 53 routes.
- The same 3 diagonals as trunk.
- The bounds grew from 3034 × 3394 to 3082 × 3394 (7.34 × 9.98 cells). The
  base column is a little wider.

## The page, looked at (shots in `shots/the_mount_carries_its_sealed_bushing_pressed_into_its_bore/`)

The probe is `tests/debug_mount_bushing_20261130.mjs`, run against the main
checkout's projection after it was rebuilt from this branch. It shot 1536 and
3840 wide, Side by side, with the 3D pane open.

- **Map** (`map_*_mount_region.png`, `map_*_side_by_side.png`). The bushing's
  box sits between the race and the mount and has four pins. To the race: a
  seat and a pin. To the mount: a seat and a press fit. Then the mount and the
  hub. No notes. At 1536 Side by side the whole map is drawn at its fit
  scale, so the region shot is small. That is the same as before.
- **Grid** (`grid_*_mount_rows.png`). The bushing has its own group under
  "214723-002". Its three dimensions read **drawing read** and link to run
  `20260910_154245_214723-002-A`. The mount's new bore-to-flange row reads
  drawing read and links to 215175-A. The two gaps (the press fit and the
  stand-in) are "across a clearance" rows.
- **Selected on the map** (`selected_*_bushing_on_map.png`). Clicking its name
  selects its three dimensions in the grid. The tree reads "214723-002 sealed
  bushing, tangential link mount · 0 of 4". The mount reads "7 of 8" and the
  inner race "2 of 3".
- **3D, the mount ghosted** (`pane_1536_bushing_mount_ghosted*.png`). The
  bushing is drawn at its recorded occurrence: its flange, its O-ring groove
  and its bore, inside the ghosted mount. The MS14101-3 sits against its
  flange face.
- **What no check asked about.** In every scene the probe read, all three
  meshes were ghosted: the mount, the bearing, and the bushing too, because
  the pane's transparency setting ghosts everything. The 215175-001 mesh also
  draws the bushing as its solid 8, so the bushing is drawn twice, once in
  each mesh. That is the same as the plate's flanged bushings inside the
  215177 mesh.

## Status counts (v2, open dimensions by where their drawing stands)

| | read | other dash read | not read | no drawing |
|---|---:|---:|---:|---:|
| before (`8a5a8b99`) | 31 | 3 | 0 | 18 |
| after (`21c5c149`) | 35 | 3 | 0 | 19 |

- read +4: the bushing's three dimensions, and the mount's bore-to-flange.
- no drawing +1: the race's face-to-ball. MS14101-3 is a standard part, so it
  has no drawing of its own.

## The kinematic study

The mount end's z route in
`kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json` now passes
through the bushing. Two rows were added, `route_of: tan_link_mount_height`,
with no term: the press fit and the bushing's wall. They go before the
stand-in pin, and the pin's row note now says what it stands on. The handoff
neither names nor fences this file. Without the two rows, the route would
skip two of the edges it crosses.

| stop | before | after |
|---|---|---|
| −7 | −6.992 ±2.355 / ±1.034 | −6.992 ±2.355 / ±1.034 |
| +72 | 72.001 ±0.784 / ±0.283 | 72.001 ±0.784 / ±0.283 |

The refused (term-less) rows went from 27 to 29 at each stop. v1's study is
unchanged.

## Gotchas

- **CRLF.** `tests/test_model_view.py`, `tests/test_topology.py` and the
  topology JSON are CRLF in the working tree, and `sed -n | cat -A` in Git
  Bash still showed plain `$`. So patch scripts must read with `newline=''` and
  match whatever line ending is there. A script written by the Write tool has
  its own CRLF, inside its triple-quoted strings.
- **The topology JSON does not round-trip through `json.dumps`.** Its escaping
  is mixed. Edit it by hand. The map, the alias table and the kinematic study
  do round-trip (`indent=2, ensure_ascii=False`, CRLF, trailing newline).
- **The Preview prose check bans an ISO date in an edge note**
  (`test_a_rendered_string_carries_no_history`). The Preview renders notes
  verbatim, so "Until 2026-11-30 it ran to …" failed.
- **A part inside a ground occurrence gets no sweep row.** The pane skips a
  rider whose occurrence lies inside a claimed one, expecting a carried row.
  Only moving bodies carry. The bushing is drawn (`drawsTheModel` is green) and
  ground never moves, so it is where it belongs. The browser check `[real] with
  the P2 run loaded every part … is posed with its own body` now counts a part
  inside a ground row's occurrence as posed (a test-side change: the handoff
  fences `apps/`). Its witness spec still bites: it drops every rider, and the
  piston cover is not inside any ground claim.
- **The browser runner takes one `--only`**: the second and third were
  ignored. Run one suite per invocation.
- **`fit_bound_features.py` stamps `inputs_absent` (4) when run from a
  worktree**, even with `--data-root` on the main checkout. It still fits
  from the main checkout's data (34 fitted). The previous session's stamp
  says the same.
- **A topology edit after the rebuild means another rebuild.** The prose fix
  came after the first rebuild, so the projection was rebuilt again from
  `21c5c149`. Each rebuild took 19 minutes, mostly the kinematic step.

## Found on arrival

Nothing. The worktree was clean at `bfaa14c7`.

## The run record

| what | where | result |
|---|---|---|
| projections: the nine steps of `rebuild_projections.ps1`, run from this worktree with `--data-root C:/workspace/tolstack/data` | worktree code at `21c5c149`, main checkout's `data/` | every step exit 0; kinematic 2 of 2 built; every stamp `21c5c149`, clean |
| default pytest (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`) | worktree, at `e766559e` | 2657 passed, 1 failed, 1 skipped, 4 deselected; 508 s, inside budget, ledger row recorded. The failure is `test_viewer_js_suite_is_green`, the known worktree red (no projection here; the tier below ran instead). The skip is `test_fit_bound_features.py:433`, the re-extraction not installed. An earlier run at `2eaae325` also caught the dated note and a contact-suggestions `[real]` check read mid-rebuild; both green since |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | worktree source, projection from `21c5c149` | 618/618 |
| `node apps/annotate/run_tests.cjs` | worktree | 331/331 |
| browser `--only`, one per run, `--repo C:/workspace/tolstack` | worktree, node_modules junction | `the map (the counts on both models…` 32/32; `the Groups switches` 11/11; `the model drawn alone` 22/22 after the check's change (21/22 before it) |
| witness `--only "[real] with the P2 run loaded every part of the end-stop model's bodies is posed with its own body"` | worktree, `--repo C:/workspace/tolstack` | 1/1 WITNESSED, 7m22s |
| binding log | `C:\workspace\tolstack\data\inbox\feature-identity\` | 116 files, `e3e9fd53…808d`, before and after |
