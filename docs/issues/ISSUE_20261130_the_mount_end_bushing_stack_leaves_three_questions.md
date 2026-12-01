---
type: chore
priority: med
status: open
area: topology/v2
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261130_the_mount_carries_its_sealed_bushing_pressed_into_its_bore.md
---

# The mount-end bushing stack leaves three questions

Handoff `the_mount_carries_its_sealed_bushing_pressed_into_its_bore` put the
214723-002 sealed bushing into v2 at the drawn tangential link's mount end:
a press fit in the mount's attachment bore, its flange seated on the mount,
and the mount-end inner race's face seated on its flange. It authored
nothing the sheets and the meshes do not show, so three things are open.
The measurements are in the handoff's lesson
(`docs/sessions/lessons/LESSONS_20261130_the_mount_carries_its_sealed_bushing_pressed_into_its_bore.md`).

## 1. The rest of the mount-end hardware

The 217755-001 A.1 STEP has a collector for each of the three mounts,
`P7-213456-001` "COLLECTOR, TAN LINK TO MOUNT FASTENERS". The one at the drawn
link is the instance `prd-e-02954553.1` under `prd-e-04224110`. It holds:

| product | STEP description | mesh in `data/meshes/` |
|---|---|---|
| NAS1153E14D | screw, flat 100° flush head, .1900-32 X .875" grip | none |
| 214936-002 | bushing, plain, countersunk, .1900" ID X .1875" long | `asm217755_214936_002` |
| MS9363-09 | nut, slotted, hexagon, shear, .1900-32 | none |
| MS51412-21 | (description not read) | none |
| MS24665-153 | cotter pin | none |
| AS3209-012 | O-ring | none |

On the meshes, the race sits between the sealed bushing's flange and the
214936-002 in the mount's other cheek. The screw runs through all three.
v2 keeps the race on a stand-in pin to the sealed bushing's bore
(`tan_link_lower_inner_race_on_mount`), as the plate end did before its bolt.

- **Option A (recommended):** author the screw and the countersunk bushing
  the way the plate ends' bolt stacks were authored. That means the screw's
  shank in three bores, the 214936-002 in the mount's other bore, and the
  race's other face clamped by it. Skip the nut, the cotter pin and the grip
  length. The screw has no mesh, so its shank cannot be bound. Rotorkit
  could extract one, as the plate end's NAS6403U14D question asked.
- **Option B:** leave the stand-in. The race is still located radially, and
  axially on one face.

## 2. Should the mount split into its assembly and its machined part?

The part `tan_link_mount_215175_002` is the 215175-001 assembly by its drawing
and its mesh. But it carries the machined mount's (215198-001) features, so it
cannot be the bushing's parent. A part with children carries no node. So the
bushing is a top-level part of ground.

- **Option A (recommended for now):** keep it as it is. Splitting would move
  every mount feature onto a new 215198-001 part. That rekeys Jeff's seven
  mount bindings (events 0101 to 0109, read through `ids_from`), which no
  rule carries across a move inside one model.
- **Option B:** split the mount as 215177 and 215735 were split, and re-pick
  the bindings.

## 3. Two bindings now sit on a neighbouring cylinder

Neither event is rewritten. Each still folds, and each has the right axis.

| event | feature | bound faces | what those faces are | the surface the feature names in v2 |
|---|---|---|---|---|
| 0112 (v2) | `tan_link_lower_inner_race@tan_link_lower_inner_race_bore` | faces 0, 1, 20, 21 of `34f032f0…` (r 7.141) | the MS14101-3 outer race's outside cylinder, solid 0 | the inner race's bore, faces 30 and 31 (solid 1, r 2.410) |
| 0106 (v1 key, read by v2) | `tan_link_mount_215175_002@tan_link_mount_bore` | face 1569 of `9913d0cf…` (r 2.415) | the sealed bushing's bore, solid 8 of the 215175-001 mesh | the mount's bore the bushing is pressed into, faces 768 and 769 (solid 0, r 6.145) |

In v1, which has no bushing, 0106 is still a fair pick for "attachment bore".
In v2 the bushing's bore is now its own feature,
`sealed_bushing_214723_002@tan_link_mount_sealed_bushing_bore`. It is
faces 1569 to 1572, 1597 and 1598 of the 215175-001 mesh, or faces 20 to 23,
48 and 49 of the bushing's own mesh.
