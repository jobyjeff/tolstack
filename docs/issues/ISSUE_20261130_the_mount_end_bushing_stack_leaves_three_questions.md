---
type: chore
priority: med
status: resolved
area: topology/v2
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261130_the_mount_carries_its_sealed_bushing_pressed_into_its_bore.md
strategy: docs/strategy/BRIEF_20261201_what_v2_cites_where_its_sheets_state_a_size_not_the_number_the_edge_asks_for.md
handoff: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
resolution: triage 2026-12-01: brief BRIEF_20261201_what_v2_cites... (question 5) | burndown #7 2026-12-02 (strategy): Decided. Q1: option A, with Jeff's 2026-12-02 ruling that NAS1153E14D is the screw; the screw, the 214936-002 countersunk bushing in the other cheek and the race's second face are authored by `the_december_2_rulings_are_entered`. Q2: option A, the mount is not split. Q3: Jeff re-bound 0112 on 2026-12-02 (events 0176, 0177). For 0106 the session takes option B, not the reviewer's A: the callout the edge cites (215198-A, Ø 12.290 with ⌖ Ø0.2 A B) is on the housing bore in both models, so the key should name that bore in both, and Jeff's 0106 is the one thing off; re-picking it is his tick, first on the morning list (`a_high_confidence_proposal_stands_until_jeff_says_otherwise` proposes the r 6.145 faces). Option A would leave the mount's three structural edges on a node bound to the bushing's bore while the callout they cite is on the housing bore, and the feature solver now reads that node's length. -- handoff completed 2026-12-03 -- closed automatically by dispatch when handoff `the_december_2_rulings_are_entered` moved to completed/; not independently verified.
---

# The mount-end bushing stack leaves three questions

> **2026-12-02 (`a_high_confidence_proposal_stands_until_jeff_says_otherwise`).** The mount bore: Jeff re-bound it at 2026-12-03T02:03Z (events 0178/0179) to four r 2.415 faces (1569–1572), after the review asked for r 6.145. Proposal 0180 (faces 768, 769, r 6.145, same axis, medium) is now a suggested correction of 0179, first on `docs/sessions/lessons/BIND_20261202_suggested_corrections.md`. It is not used until he ticks it.

> **Burndown #7, 2026-12-02 (strategy).** Decided. Q1: option A, with Jeff's 2026-12-02 ruling that NAS1153E14D is the screw; the screw, the 214936-002 countersunk bushing in the other cheek and the race's second face are authored by `the_december_2_rulings_are_entered`. Q2: option A, the mount is not split. Q3: Jeff re-bound 0112 on 2026-12-02 (events 0176, 0177). For 0106 the session takes option B, not the reviewer's A: the callout the edge cites (215198-A, Ø 12.290 with ⌖ Ø0.2 A B) is on the housing bore in both models, so the key should name that bore in both, and Jeff's 0106 is the one thing off; re-picking it is his tick, first on the morning list (`a_high_confidence_proposal_stands_until_jeff_says_otherwise` proposes the r 6.145 faces). Option A would leave the mount's three structural edges on a node bound to the bushing's bore while the callout they cite is on the housing bore, and the feature solver now reads that node's length.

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

## Addendum 2026-12-01 (review): question 3 for 0106 breaks a documented invariant

This is more than a binding on a neighbouring cylinder. `docs/DAG_TOPOLOGY.md`,
"`ids_from`", says that every node id v2 shares with v1 "names the same feature
there". In v1, `tan_link_mount_bore` is the 215175 assembly's attachment bore.
Jeff's 0106 says that is the Ø4.83 bore the link's hardware passes through,
which is the sealed bushing's. In v2 this handoff kept the id and gave it a new
meaning: the Ø12.29 bore that the bushing is pressed into (the node's new
`note`). So the one key now names two cylinders in two models. The handoff's
own rule says "an end he bound keeps its id where it still means the same
surface", and this end no longer does. Nothing checks it, because
`topology.check_shared_ids` compares kind, ends and parts, not meaning.

What follows from it today, on the merged tree:

- The v2 tree counts the mount "7 of 8" bound, and the binding behind one of
  those is not on the surface the v2 node's note describes.
- `fits.json`'s `tan_link_mount_bore` fit is r 2.415, the bushing's bore. The
  new `press_fit` gap `tan_link_mount_sealed_bushing_press_fit` ends there, so a
  consumer that reads that end's radius gets the wrong cylinder. The axis is
  right.
- Mating suggestions rank the other side of a bound interface by how it mates
  with the bound side (`AA.rankMatingFaces`). When Jeff binds the bushing's
  outer cylinder, the bound side will be the Ø4.83 bore.

Options for the strategy session:

- **A.** Give v2's Ø12.29 housing bore a v2-only id and point the press fit at
  it. `tan_link_mount_bore` keeps v1's meaning. The mount's three structural
  edges stay on it, and their values are axis locations, which both cylinders
  share. The cost is that the bushing's bore then has two nodes in v2 (the
  mount's, read through 0106, and the bushing's own).
- **B.** Keep the current shape. Record in `DAG_TOPOLOGY.md` that a shared id
  may change which coaxial cylinder it names, and ask Jeff to re-pick 0106 under
  v1's key. That re-pick changes v1 as well.
- **C.** Stop v2 from reading 0106. This needs a read-through exception that
  does not exist yet.

The reviewer's lean is A, because it is the only option that keeps the written
invariant true. It is a design call, so it is routed here and not fixed in
review.

## Addendum 2026-12-02 (walk `the_walk_works_one_joint_by_hand_and_prints_the_scope`): the binding behind it, and its fix is one click

The mount bore's binding (`annotate-1795408661416-tan_link_mount_height`)
holds one face, 1569 of mesh `9913d0cf…`: a half cylinder r 2.4150, 0.3005 long
(recomputed from the mesh: a half cylinder's π r L is 2.2797, and the
manifest's face area is 2.2794). The bore's own
node note names faces 768 and 769, Ø 12.290. Opened in the form on the merged
tree (shot `docs/sessions/lessons/shots/the_walk_works_one_joint_by_hand_and_prints_the_scope/3a_mount_bore_face_lit.png`),
the form lists the binding as "round · r 2.4150 mm" and suggests "round · r
6.1450 mm · 2 segments, fits the mating pin". That is the Ø 12.290 bore. It is
not on `BIND_20261202_end_stop_surfaces.md`'s list of bindings that look
wrong, which names only 0115 and 0112. This binding drives the study's largest
derived row tonight (1.4958 / 2.3439 deg, all of it tilt over the 0.30 mm).

## 2026-12-02 — what landed (handoff `the_december_2_rulings_are_entered`)

- **Question 1, option A, landed.** The NAS1153E14D screw is a part
  (`screw_nas1153e14d`, spec event 0015) with its shank in three bores: the
  sealed bushing (`tan_link_mount_screw_in_sealed_bushing`), the race
  (`tan_link_lower_inner_race_on_mount`, re-pointed from the bore-to-bore
  stand-in) and the 214936-002 (`tan_link_mount_screw_in_countersunk_bushing`).
  The 214936-002 is a part in the mount's other cheek bore (215198-A Ø 9.000
  +0.015/0.000 ⌖ Ø0.03 C), and the race's other face sits against it
  (`tan_link_lower_inner_race_countersunk_seat`, MS14101-3's W between the two
  faces). The nut, the cotter pin and the grip length are not authored.
- **Still open:** the 214936-002's two diameters (no drawing in either inbox:
  `ISSUE_20261202_the_214936_002_countersunk_bushings_drawing_is_in_neither_inbox.md`);
  the screw has no mesh (`ISSUE_20261202_three_fasteners_jeff_named_have_no_mesh_because_no_extraction_run_asked_for_them.md`).
- Question 2: unchanged (option A, the mount is not split). Question 3: 0106 is
  still Jeff's to re-pick; `tan_link_mount_bore` is as it was.
