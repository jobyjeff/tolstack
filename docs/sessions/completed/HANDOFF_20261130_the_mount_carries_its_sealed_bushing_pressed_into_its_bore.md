---
priority: high
depends_on: [the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read]
model: opus   # topology authoring from a sheet and the meshes
hitl: false
---

# HANDOFF 2026-11-30 — the_mount_carries_its_sealed_bushing_pressed_into_its_bore: v2's tangential link mount gets the 214723-002 sealed bushing at the link's attachment bore, a press fit in the mount, in place of the stand-in

Source: Jeff, 2026-11-30: "Yes include the sealed bushings, they are press fit
into the tan link mount." It answers the mount half of question D5 on
`docs/sessions/lessons/REVIEW_20261119_the_links_and_the_pitch_plate_stack.md`
and of
`docs/issues/ISSUE_20261120_the_inner_races_at_the_pitch_arm_and_the_mount_sit_on_a_stand_in_for_hardware_nobody_has_authored.md`.
Baseline: trunk plus the handoff in `depends_on` (the mount then reads
215175-001; its id is unchanged). Scope:
`docs/topologies/topology_vpa_end_stop_v2.json`, its map layout
(`map_vpa_end_stop_v2.json`), `docs/topologies/part_mesh_aliases.json`,
`docs/DAG_TOPOLOGY.md` where it lists v2's parts, the tests that pin v2's
counts and shape. Do NOT touch: v1's topology; any existing edge's
`dimension` (handoff `v2_cites_the_sheets_already_read` runs after this one
and reads the bushing's sheet); `apps/`; the pitch arm end (its hardware is
still Jeff's to answer); Jeff's binding log
`C:\workspace\tolstack\data\inbox\feature-identity\` (never written).

## What is known

- **The sheet.** drawing-checker run
  `C:\workspace\drawing-checker\data\runs\20260904_181347_215175-A`
  (`215175_A_p01.json`; PDF
  `C:\workspace\drawing-checker\data\inbox\drawings\215175-A.pdf`): find 3
  `214723-002 BUSHING, SEALED, TANGENTIAL LINK, PROPELLER`, quantity 3 in both
  hands; finds 2 and 4 are its O-rings (`AS3209-008`, `AS3209-012`, 3 each).
  Flag note 3: install the O-rings to the bushing, and "PRESS FIT OR SHRINK
  FIT SUBASSEMBLY AT INDICATED LOCATION PER JPS00078". The bushing's own
  drawing is in hand: `214723-002-A.pdf`, run `20260910_154245_214723-002-A`.
  Read drawing-checker's files with a shell command, not a file-read tool.
- **The mesh.** `214723-002` was extracted from the CW assembly's STEP and is
  in the store (`C:\workspace\tolstack\data\meshes\`, find it by its
  `provenance.json` product name); the store's README says how.
- **The model today.** The tangential link's mount-end inner race sits on one
  gap edge, `tan_link_lower_inner_race_on_mount` (`pin_in_bore`,
  `tan_link_mount_bore` → `tan_link_lower_inner_race_bore`), a stand-in that
  names no hardware.
- **Jeff has bound there.** His log holds
  `0112_tan_link_lower_inner_race_on_mount.json`,
  `0113_tan_link_lower_ball_joint.json` and
  `0114_tan_link_lower_outer_race_press_fit.json`. His 11-22 note describes
  this bushing: "the tangential link mount flanged bushing (there is an
  integral o-ring groove in the flanged bushing, so there are two shoulders)".
- **One of those three sits on the wrong cylinder (measured 2026-11-30).** In
  `C:\workspace\tolstack\data\projections\feature-geometry\fits.json` the fit
  of `tan_link_lower_inner_race_bore` (his 0112; faces 0, 1, 20, 21 of mesh
  `34f032f0…`) is a cylinder of radius 7.141 mm. Ø14.28 is the MS14101-3
  outer race's outside diameter, so 0112 picked the outer race's outside
  cylinder, not the inner race's bore; 0114, the outer race's press fit, is
  the right surface. The axis is still correct (the cylinders are
  concentric), and anything that reads that feature's radius is wrong. Do not
  rewrite 0112. Say this in the lesson as the one thing Jeff would rebind,
  with the face ids of the inner race's small bore.
- **The mount part's id** is `tan_link_mount_215175_002` and stays so (the
  handoff ahead of this one changes its name and drawing to 215175-001, not
  its id).
- **The shape to follow.** The plate's lugs were authored the same way on
  11-19: handoff
  `docs/sessions/completed/HANDOFF_20261119_the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack.md`
  and its lesson. The rules that came with it stand: a compound joint only
  where the meshes show it; a pressed-in part is a `press_fit` gap edge to
  its bore; a part with children carries no node; a new v2-only part takes a
  new id (v2 reuses v1's ids only where the part is the same).

## Deliverables

1. **One sealed bushing, at the bore the modelled tangential link attaches
   to.** The model has one tangential link, so it gets the one bushing that
   link uses; the other two are not modelled. The bushing is a part of the
   mount's assembly and of the ground body. Its outer cylinder is a
   `press_fit` gap to the mount's bore. What sits inside it is whatever
   215175-A's views, 217755's views and the meshes within about 12 mm of the
   mount-end ball centre show. Author that and nothing more: where neither
   the sheets nor the meshes say what clamps the race, keep a stand-in for
   that one step and say so.
2. **Jeff's three bindings keep folding.** An end he bound keeps its id where
   it still means the same surface. If the stand-in edge cannot survive, his
   event is not rewritten: the lesson names the event, what it bound, and
   what he would rebind, and the walk's review page carries it. The four
   fitted sphere centres hold after the rebuild (`fits.json`); if one moves,
   stop short and ask in the lesson.
3. **It is seen where the model is seen.** A box on the map in the mount's
   district with its pins; rows in the grid under the mount; the bushing drawn
   in the 3D pane at its recorded position, through an alias row whose
   evidence is the parts-list find. Open dimensions on the new part read
   "drawing read" (its run exists). The map still reports zero crossings, or
   the lesson says why not.

## Definition of done

- Rebuild the projections in the main checkout first, then the tiers the
  repo's table gives a tactical session. The kinematic study still folds and
  its numbers are unchanged (−7: −6.992 ±2.355 / ±1.034; +72: 72.001 ±0.784 /
  ±0.283), or the lesson tables what moved and why.
- The served page, looked at before the lesson is written, at two widths:
  the map around the mount, the grid's mount rows, the bushing in 3D with the
  mount ghosted. Shots in `docs/sessions/lessons/shots/<slug>/`.
- Jeff's binding log: the same file count and listing hash before and after.
- Lesson
  (`docs/sessions/lessons/LESSONS_20261130_the_mount_carries_its_sealed_bushing_pressed_into_its_bore.md`):
  the stack as authored, step by step, each step with the view or the mesh
  that shows it; every step left as a stand-in and the question it leaves for
  Jeff; what became of events 0112-0114.
