# LESSONS 2026-11-30 — the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs

v2's pitch arm now sits on the blade root the way Jeff described it. There are
three locating interfaces, each two faces across a clearance:

- face A on the blade root's shoulder
- the bore on the boss
- the clocking holes on the root's holes

Its dimensions read 215071-C sheet 2. The stand-in pin is gone. The pitch
link's arm-end inner race is clamped between the arm's two tabs, on the
NAS8703DU8 bolt. The blade-pitch study's arm contributor now reads the link
bore's ⌖ Ø0.13Ⓛ A B C, so v2's numbers part from v1's for the first time.
(The lesson file is dated 11-30, the handoff's date; the work ran 2026-12-01.)

## Which mesh face is datum A, and what showed it

**Face 250 of `asm217755_215071_001`.** It is the ring's end face, 10.46 along
the bore's axis (measured from face 253's axis point, every part placed at the
blade root's one occurrence, blade slot prd-e-03372837.2). It faces the blade
root. Blade root face **1079** (solid 2; face 6432 is the same face on the
mesh's second copy of the fitting, solid 17) is a flat annulus at 10.49,
facing back. The two faces are **0.025 apart**, which is Jeff's ".03mm I
think". The arm's other end face, **296**, is at −9.08 and faces away from the
root: no root face meets it. The two faces are 19.54 apart, the sheet's
reference (19.55).

**So the 11-23 reading was the wrong one** (A = face 296, "runs through the
lug"). The 11-17 identification of face 250 against the shoulder was right.
The 11-23 agent read A off the side view's long left edge. That edge spans the
whole ring's height on a −002-shown sheet, so the view alone cannot say which
end face it is. The meshes and Jeff's sentence settle it.

## The joint at the link bore, measured

These are mesh measurements, never values. They are taken along the link
bore's axis (world +x, parallel to the pitch axis) from face 78's axis point,
blade 1's occurrences:

| t (mm) | what |
|---|---|
| 2.22 | the near tab's outer face (arm face 61) |
| 1.00 to 2.22 | the countersink (arm faces 70/71), 7.74 × 100° |
| −1.00 to 1.00 | the link bore in the near tab (faces 78/79), Ø4.826 |
| −1.00 | the near tab's inner face (arm face 176); race face 34 is at −1.08 to −0.94 (the bearing sits 1° off square) |
| −1.38 to −1.00 | the 217970-001 plastic washer, Ø10 to Ø20, outside the race |
| −7.91 to −1.22 | the race's bore (MS14101-3 solid 1, faces 30/31, r 2.410) |
| −8.14 | the far tab's inner face (arm face 82); race face 35 is at −8.19 to −8.06 |
| −10.34 to −8.14 | the link bore in the far tab (faces 275/276) |
| −11.45 to −10.64 | the NAS1149V0332H washer, against the far tab's spot face |

The slot is 7.14 (215071-C's 7.14 +0.05/0.00). The tabs are 3.22 (the
countersunk one) and 2.50. That makes 12.86 over both, which is SECTION B-B's
12.86 ±0.08. **No mesh of the bolt exists.**

**Where the bolt is listed:** in the 217755-001 A.1 STEP, under the pitch
arm's collector `prd-e-03262343` ("COLLECTOR, PITCH ARM AND FASTENERS, CW,
RIGID BODY"). Inside it is the "PITCH ARM FASTENER COLLECTOR" (product
`prd-e-03908255`, instance `P1-215071-001.1`). That collector holds NAS8703DU8
(its instance is named **NAS1581C3T8.1**, which is why a name search missed
it), MS9363-09, NAS1149V0332H, MS24665-229 and 217970-001. It is a
sub-assembly's list, as the handoff guessed. No NAS8703 sheet is in
`data/inbox/specs/`, so its shank is a named gap.

The STEP walk (one Python pass over 2 GB, 57 s) also found the blade root's
fasteners. There are two "BLADE ROOT FASTENER COLLECTOR"s per blade
(P2-211587-001.1/.2), each holding NAS6304U10D (.250"-28), MS21299C4K,
NAS620C416L, MS9363-10 and MS24665-153. Two .250 in bolts for two Ø6.35
clocking holes makes them the clocking fasteners. That is a reading, not a
placement: none of them has a mesh (question 1 below).

## The edges

### Nodes

The ids v1 shares could not change parts (see "Gotchas"), so v2 names its
four faces with new ids.

| node | on | what |
|---|---|---|
| `pitch_arm_datum_a` | arm | face A, mesh face 250 |
| `blade_root_pitch_arm_shoulder` | blade root | face 1079 / 6432 |
| `pitch_arm_clocking_holes` | arm | datum C, faces 266/267, 271/272 |
| `blade_root_pitch_arm_clocking_holes` | blade root | solids 15/17/19, as the old shared node's note listed |
| `pitch_arm_link_bore` | arm | kept its id; now carries a face class and a note |
| `pitch_arm_bolt_head_seat` | bolt + arm | the flat head in the countersink |
| `pitch_arm_bolt_shank_at_link_bore`, `pitch_arm_bolt_shank_at_race` | bolt | two shank lengths |
| `pitch_link_lower_inner_race_near_tab_seat`, `..._far_tab_seat` | race + arm | the clamp |

### Edges with a value (215071-C sheet 2, run `20260904_181257_215071-C`, sha verified, crops resolve)

| edge | from → to | callout | band | conf. | zone |
|---|---|---|---|---|---|
| `pitch_arm_bore_to_link_bore` | B → link bore | Ø 4.826 ±0.010 (CF) with ⌖ Ø0.13Ⓛ A B C, 50.00 basic from datum B | ±0.065 | traced | E10 |
| `pitch_arm_bore_to_datum_a` | B → A | Ø 64.030 +0.030/0.000 with ⊥ Ø0.05 A, datum B | ±0.025 | inferred (an orientation zone as an offset, as 215735-A's ⊥ was read) | F8 |
| `pitch_arm_bore_to_clocking_holes` | B → C | 2X Ø 6.35 ±0.01 with ⌖ Ø0.03Ⓛ A B, datum C | ±0.015 | traced | G2 |
| `pitch_arm_tab_slot_width` | near tab → far tab | 7.14 +0.05/0.00 with ⌖ 0.2 A, P to Q | 7.14 … 7.19 | traced | B9 |

**Ⓛ frames, as the issue still says (deferred, undecided):** each is cited as
printed, the zone at least material. The growth goes in the note and not in
the band, the way the three plate frames are marked:

- the link bore: Ø0.13 at Ø4.836 grows to Ø0.15 at Ø4.816
- the clocking holes: Ø0.03 at Ø6.36 grows to Ø0.05 at Ø6.34

Datum B has no modifier, so there is no datum shift.

**Where the workbook's ±0.015 went:** it is replaced by the sheet's frame. The
end-stop workbook's B26 (untraced, "need to correct") sat on
`pitch_arm_link_hole_to_clocking_hole`. By Jeff's description it is the
clocking holes' zone. That zone is now cited from the sheet, ⌖ Ø0.03Ⓛ A B, on
`pitch_arm_bore_to_clocking_holes`: the same number, now traced. The old edge
is not in v2 (its clocking node is two nodes now). The workbook citation stays
in v1 only.

### Edges left open, each with its gap

| edge | kind | why open |
|---|---|---|
| `pitch_arm_on_blade_root_shoulder` | `planar` gap | no sheet bands it. The note quotes Jeff's ".03mm I think" as a recollection and gives the mesh's 0.025 as a measurement |
| `pitch_arm_clocking_fastener_clearance` | `fastener_pattern` gap | a fit of two diameters (the arm's holes are cited; the root's holes need 216332-001; NAS6304U10D's sheet is in the inbox but unread) |
| `blade_root_boss_in_pitch_arm_bore` | `pin_in_bore` gap (existing) | a fit of two diameters |
| `pitch_arm_bolt_in_link_bore` | `pin_in_bore` gap | the bore is cited; the NAS8703 shank has no sheet |
| `pitch_link_lower_inner_race_on_bolt` | `pin_in_bore` gap | replaces the stand-in. MS14101-3's B is on its sheet; the NAS8703 shank has none |
| `blade_root_bearing_to_pitch_arm_shoulder` | blade root | 216332-001's drawing (the next handoff's sheet). It replaces `blade_root_bearing_to_pitch_arm_seat` |
| `pitch_arm_link_bore_to_countersink` | arm | "Open. 215071-C": the countersink callout carries no band |
| `pitch_arm_datum_a_to_tab_slot` | arm | "Open. 215071-C": ⌖ 0.2 A positions the slot's median plane, not a tab face |
| `pitch_arm_bolt_head_to_shank`, `pitch_arm_bolt_shank_link_bore_to_race` | bolt | no NAS8703 sheet |
| `pitch_link_lower_inner_race_width` | race | MS14101-3's W. The plate-end race of the same number cites it; it was left open here because the handoff fences other parts' dimensions. A judgement call: say if it should have been cited |
| `pitch_link_lower_inner_race_face_to_ball` | race | as its plate-end twin: the sheet states no centre from a face |

**Not authored:** the NAS1149V0332H washer, the MS9363-09 nut and the cotter
pin. They clamp the far tab and are not in the chain, and the model has no
place for hardware outside a chain. They are named in the bolt's part note.
The 217970-001 washer is left out because Jeff said "it isn't part of the
stack and can be disregarded".

## The study, before and after

The arm contributor is `pitch_arm_bore_to_link_bore` (v1's `pitch_arm_radius`
stands there; `V1_TO_V2` maps it). It is a `sphere` on `pitch_link.point_b`,
as before.

| stop | before (worst / RSS) | after (worst / RSS) | arm term before | arm term after |
|---|---|---|---|---|
| −7 | −6.992 ±2.355 / ±1.034 | −6.992 **±2.434 / ±1.039** | 1.574 × 0.015 = 0.024 | 1.574 × 0.065 = **0.102** |
| +72 | 72.001 ±0.784 / ±0.283 | 72.001 **±0.861 / ±0.299** | 1.542 × 0.015 = 0.023 | 1.542 × 0.065 = **0.100** |

The coefficient is in deg/mm, the term in deg.

| margin against S461-261 | before (worst / RSS) | after (worst / RSS) |
|---|---|---|
| +72, at least +70 | +1.217 / +1.718, pass | **+1.140 / +1.701**, pass |
| −7, at most −5 | −0.363 / +0.958, marginal | **−0.442 / +0.953**, marginal |
| range between the stops (worst / RSS) | ±1.730 / ±0.977 | ±1.836 / ±0.986 |

Each term other than the arm's is unchanged. `test_kinematic.py`'s parity test
now checks that term by term. The arm keeps its sign and coefficient, its band
moves from ±0.015 to ±0.065, and v2's totals are pinned in `V2_REAL`. v1 is not
edited.

**The arm contributor's rows.** All have no term. Each shows the
contributor's sensitivity, the sweep's ‖J‖ over `point_b`: 1.574 deg/mm at −7
and 1.542 at +72.

| row | value | sensitivity — whose, from where |
|---|---|---|
| `blade_root_boss_in_pitch_arm_bore` | no value (a fit of two diameters) | **its own.** The arm slides across the pitch axis within the clearance, and the joint centre moves the same distance: the sweep's `point_b` columns |
| `pitch_arm_bore_to_clocking_holes` | **±0.015 cited on the edge**; the study row has no term | **not the one shown.** Off-centre holes turn the arm about the pitch axis (Jeff). No sweep column is a turn of the arm relative to the blade, and the hole-to-turn lever is not on the sheet (the holes are radial). A named gap: question 5, and `ISSUE_20261201_a_route_row_shows_its_contributors_sensitivity_even_where_its_own_is_another.md` |
| `pitch_arm_clocking_fastener_clearance` | no value | the same turn, the same gap |
| `pitch_arm_bolt_in_link_bore` | no value | its own (a translation of the bolt under the centre) |
| `pitch_arm_bolt_shank_link_bore_to_race` | no value | its own |
| `pitch_link_lower_inner_race_on_bolt` | no value | its own (it replaces the stand-in row) |
| `pitch_link_lower_inner_race_bore_to_ball`, `pitch_link_lower_ball_joint` | no value | unchanged |

The shoulder gap is not a row. It moves the arm along the pitch axis, and
where the arm sits axially while the gap is open is question 2.

**Sphere or disk.** The SOP reads a position zone as a disk normal to the
feature's axis. The link bore's axis is the pitch axis (CAD X; the sweep's
`blade_hinge.axis_b` = (1, 0, 0)). At −7, J = (0.036, 0.048, 1.573): the
sphere's 1.5741 against the disk's 1.5737, which is 0.0003 deg on the term.
The contributor stays a sphere, as v1's. The viewer titles a `disk` "a radius
over two tilt directions", which would mislead for a position zone; that is
filed in the route-row issue.

## Jeff's bindings

The log was not written. It had 116 files before and after, and `sha256sum * |
sha256sum` gave `e3e9fd53dce27e63e19ece7e8084e064047b118d2f8cd8b4e1309310d358808d`
both times. No event names a node or edge this handoff moved or retired:

- 0081 binds `hub_blade1_root_bearing_bore` (unchanged).
- 0115 binds `pitch_link_lower_race_bore` (unchanged).
- Proposals 0007–0012 are v1 edges (`pitch_arm_link_joint`, `*_centre_is_this_bearing`), which v2 never had.

The retired ids (`pitch_arm_root_seat`, `pitch_arm_blade_root_clocking`,
`pitch_arm_radius`, `pitch_arm_link_hole_to_clocking_hole`,
`blade_root_bearing_to_pitch_arm_seat`, the stand-in) carry no event. **Jeff
has nothing to rebind.** `fits.json` was identical before and after the rebuild
apart from its provenance stamp (34 fits), so the four sphere centres held.

## The map

The bolt is at [7, 9], the end of the blade row, beside the race.
`node tests/debug_map_arrangement.mjs` (the page's `VA.mapLayout`) on a scratch
build of this branch's projection:

| place | notes | crossings | diagonals |
|---|---|---|---|
| [7, 9] (chosen) | 0 | **0** | 3, the same three as before |
| [5, 10] | 0 | 0 | 4 |
| [6, 10], [4, 10] | 1 | 1 | — |
| [7, 10] | — | 2 | — |
| [3, 9] | — | 3 | — |

The bounds grew one cell wide, from 7.34 × 10.06 to 8.34 × 10.06 cells. On the
page the blade district reads root – arm – race – bolt. The arm–root joint
shows three symbols (‖ for the shoulder gap, the ring of dots, a dot in a
ring), and the bolt's two arm routes run under the race box.

## The page, looked at

Shots are in `shots/the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs/`.
The probe is `tests/debug_pitch_arm_20261201.mjs`, run against the main
checkout's projection rebuilt from this branch.

- **Map** (`map_*_blade_row.png`, `map_*_side_by_side.png`, 1536 and 3840). It
  shows the four boxes and their pins: 7 on the arm, the shoulder, clocking
  and boss pins on the root, 2 on the bolt. No map notes.
- **Model grid** (`grid_*_model_arm_rows.png`). The arm's rows read with their
  bands (`0 −0.065 0.065` and so on). Selecting `pitch_arm_bore_to_datum_a` or
  `pitch_arm_tab_slot_width` opens the 215071-C crop in the Preview
  (`crop_*_model_*.png`); the first reads "inferred", the second "traced".
- **Study grid** (`study_*_arm_rows.png`, `crop_*_study_link_bore.png`). Under
  blade 1: the three clearance rows, the arm's two rows, the bolt and the race.
  The contributor reads "centre 0.000 0.065 1.574 ±0.102 deg", and its crop is
  the link bore's frame. The totals read "+72 margin +1.140 · RSS +1.701,
  −7 margin −0.442 · RSS +0.953".
- **3D** (`pane3d_1536_arm_and_race_isolated.png`,
  `pane3d_1536_arm_and_race_root_ghosted.png`, the 3D-only view). The arm is
  solid and edge-on, with the race between its two tabs. The bolt is not drawn:
  it has no mesh, so **there is no alias row** (the handoff's "the bolt in the
  3D pane through an alias row" cannot be met until a mesh exists).
- **What the checks did not ask about.** `isolate` on the MS14101-3 mesh draws
  both of its occurrences, so the plate-end race and its lug come along in the
  frame. In Side by side the pane is too narrow to read the joint; the 3D-only
  view is the one to look at. The page carried "Data is older than the latest
  code" in the first shots, because comment and test edits had landed after
  the rebuild. The projection was rebuilt again from the final code.
- `ghost X` means *only X, see-through*, not "ghost X". `isolate X` is the one
  that draws X solid. `camera frame` takes a mesh's sha256, not its part id.

## Gotchas

- **A shared id may not change its parts or ends** (`check_shared_ids`). The
  first cut kept `pitch_arm_root_seat` and `pitch_arm_blade_root_clocking` as
  one-part nodes, and `pitch_arm_radius` with new ends. It loaded, but
  `test_a_model_that_reuses_anothers_ids_means_the_same_feature_by_each`
  refused it. Splitting a node v1 shares means new ids and dropping every v1
  edge that touches it.
- **The viewer's hover-divergence counts** (now 121 of 168 nodes, 94 by
  membership) live in `apps/viewer/README.md` and in a comment in
  `apps/viewer/views/topology.js`, which a `[real]` check pairs. Both were
  edited. They are comments and a doc, under the `apps/` fence, and they had
  no other way to stay true. So was `apps/viewer/tests.js`'s v2 numbers check:
  renamed "folds its own numbers", its witness spec re-keyed, and the census
  name digest written back in `scripts/guard_enumeration.mjs`.
- **Paths here exceed MAX_PATH for Python's `open`.** A
  `docs/issues/ISSUE_20261123_215071_c_…` path from this worktree raised
  FileNotFoundError. Use the Edit tool for such files.
- **Writing a junction into the main checkout's `data/scratch/` is refused**
  by the edit guard (it reads the junction target `data/inbox` as tracked). A
  scratch topology build into an empty `--data-root` works for scoring the
  map.
- **Rebuild time:** about 19 minutes, all of it contact suggestions. The
  kinematic step takes under a second.

## Questions for Jeff

Filed as `docs/issues/ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`
(`needs: jeff`), each answerable in a sentence:

1. Are the two NAS6304U10D bolts (P2-211587-001.1/.2) the clocking fasteners?
2. While face A stands off the shoulder, is the stop's blade pitch read with the gap open (the CAD pose) or closed (gears loaded)?
3. Can the NAS8703 standard go into `data/inbox/specs/`?
4. Is the tabs' flex onto the race (slot 7.14 +0.05/0, race 7.14 −0.05/0) ever a stack term, or only why the race does not move?
5. Should linkage publish a column for the arm's clocking angle, so the clocking rows can fold?

## Found on arrival

Nothing. The worktree was clean at `56ee6d98`, and the main checkout's
`git status` was clean.

## The run record

| what | where | result |
|---|---|---|
| projections, the nine steps of `rebuild_projections.ps1` run from this worktree with `--data-root C:/workspace/tolstack/data` | main checkout's `data/` | every step exit 0, three times: from `1481b776`, from `6e1b3617`, and last from `34a73c8f` (the bolt's `occurrence` dropped). Each takes about 19 minutes |
| default pytest (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`) | worktree, at `34a73c8f`, after the last rebuild | **2715 passed, 2 failed, 1 skipped, 4 deselected**; 528 s, inside budget, ledger row recorded. Both failures exist only in this worktree. `test_viewer_js_suite_is_green` is red because the worktree has no projection; the viewer tier ran below instead. `test_the_issue_each_mutation_cites_is_in_the_tree` is red because a cited lesson's path from this worktree is 261 characters, past MAX_PATH; filed as `ISSUE_20261201_a_long_handoff_slug_puts_a_cited_lesson_past_max_path_in_the_worktree_suite.md`. The skip is `test_fit_bound_features.py:433`, the re-extraction not installed. An earlier run at `6e1b3617` also caught two of mine, both fixed in `34a73c8f`: the bolt declared an occurrence with no mesh, and the countersink seat was missing from the named no-contact list |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | worktree, against the last rebuild | 618/618 |
| `node apps/annotate/run_tests.cjs` | worktree | 331/331 |
| browser `--only "the map (the counts on both models, the one selection on four surfaces, the view)"` | worktree, node_modules junction | 32/32 |
| witness `--only "[real] v2's blade-pitch study is listed under v2, folds its own numbers, …"` | worktree, `--repo C:/workspace/tolstack` | 1/1 witnessed, 44 s |
| binding log | `C:\workspace\tolstack\data\inbox\feature-identity\` | 116 files, `e3e9fd53…808d`, before and after |
