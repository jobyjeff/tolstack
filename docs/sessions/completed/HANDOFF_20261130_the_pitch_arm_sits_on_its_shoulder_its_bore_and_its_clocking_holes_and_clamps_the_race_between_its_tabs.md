---
priority: high
depends_on: [the_mount_carries_its_sealed_bushing_pressed_into_its_bore]   # both author v2's topology and its map layout; one at a time
model: opus   # topology authoring from a sheet, the meshes and Jeff's description
hitl: false
---

# HANDOFF 2026-11-30 — the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs: v2's pitch arm is located the way Jeff described, its dimensions read 215071-C, and the pitch link's inner race is clamped between the arm's two tabs on a bolt

Source: Jeff, 2026-11-30, answering
`docs/issues/ISSUE_20261123_215071_c_datums_the_arm_from_its_lug_side_face_so_v2s_two_clamp_face_edges_cannot_take_its_callouts.md`
and the pitch arm half of
`docs/issues/ISSUE_20261120_the_inner_races_at_the_pitch_arm_and_the_mount_sit_on_a_stand_in_for_hardware_nobody_has_authored.md`.
His words are quoted whole below; they govern where they and an earlier
agent's reading disagree. Baseline: trunk plus the handoffs ahead of this one
in the chain. Scope: `docs/topologies/topology_vpa_end_stop_v2.json`, its map
layout, `docs/topologies/part_mesh_aliases.json`, the kinematic study's
declaration where it names the pitch arm's contributor, crops, `docs/DAG_TOPOLOGY.md`
where it lists v2's parts, the tests that pin v2's shape, counts and the
study's numbers. Do NOT touch: v1's topology; the mount end (the handoff ahead
of this one); the dimensions of any part other than the pitch arm, the blade
root's three arm-facing edges and the new hardware (handoff
`v2_cites_the_sheets_already_read` runs next); `apps/`; Jeff's binding log
`C:\workspace\tolstack\data\inbox\feature-identity\` (never written). No ring
gear and no second blade: Jeff, same message, "we do at some point need to
model the ring gear and its interaction with the 5 blade roots, but let's
focus on the single blade model for now."

## Jeff, 2026-11-30

> 1. 215071's A datum is the face that sits against the blade root's shoulder.
> I don't know what you mean by 'that runs through the lug'. B and C also
> locate the part as you described. There is a slight over constraint between
> the shoulder and the clocking fastener holes, so there is a slight clearance
> (.03mm I think) between the A datum and blade root's shoulder. Realistically
> this gap likely closes up locally as soon as the bevel gears are loaded up
> due to the axial component of the separation force in the gears. […] So
> realistically the pitch arm a datum to blade root shoulder is a gap, as is
> the fastener clearance.
>
> 2. .13 LMC is likely more correct. The .03 tolerance controls the distance
> from the clocking holes to the bore centerline, which is more critical to
> ensuring the parts can actually be assembled. If the clocking holes aren't
> centered on the bore then both clocking fasteners can't be installed at
> once. Having said that, if the clocking holes are slightly off center,
> within tolerance, then the pitch link attachment will move relative to the
> blade root (the fastener action line is nearly aligned with the pitch arm
> action line, and there is a small clearance in the pitch arm to blade root
> fit that allows some motion) resulting in a pitch change, so it should
> probably take both into account.
>
> 3. The pitch arm tabs are long and thin, so they are able to flex slightly.
> The inner race is clamped directly between the two tabs. The 217970 washer
> is actually a plastic washer that sits outside of the inner race to prevent
> metal to metal scraping between the pitch link and pitch arm, it isn't part
> of the stack and can be disregarded. The NAS1149 is likely the washer that
> gets clamped against the tab by the nut (the bolt is a flat head and rides
> in a countersunk hole in the pitch arm).

## What the sheet and the model say today

215071-C sheet 2 (PART DETAILS), PDF
`C:\workspace\drawing-checker\data\inbox\drawings\215071-C.pdf`, run
`C:\workspace\drawing-checker\data\runs\20260904_181257_215071-C` (read
drawing-checker's files with a shell command). As the 11-23 reading recorded
them; check each against the sheet:

| Callout | What it controls |
|---|---|
| ⏥ 0.02, datum A | the face against the blade root's shoulder (Jeff) |
| Ø 64.030 +0.030/0.000, ⊥ Ø0.05 A, datum B | the blade root bore |
| 2X Ø 6.35 ±0.01, ⌖ Ø0.03Ⓛ A B, datum C | the clocking holes, to the bore centreline (Jeff) |
| Ø 4.826 ±0.010 (CF), ⌖ Ø0.13Ⓛ A B C, basic 50.00 from B | the pitch link bore |

**The 11-23 reading took A for the other end face** (mesh face 296 of
`asm217755_215071_001`, "runs through the lug") and called face 250 the clamp
face. Jeff says A is the face on the shoulder. Settle which mesh face that is
from the sheet's view and from where the blade root's shoulder sits in the
assembly, and say in the lesson which of the two earlier identifications was
wrong.

v2 today, at the arm:

| Edge | Kind | From → to | Value |
|---|---|---|---|
| `blade_root_bearing_to_pitch_arm_seat` | structural, blade root | `hub_blade1_root_bearing_bore` → `pitch_arm_root_seat` | open |
| `pitch_arm_radius` | structural, arm | `pitch_arm_root_seat` → `pitch_arm_link_bore` | open; the study's contributor borrows ±0.015 |
| `pitch_arm_bore_to_clamp_face` | structural, arm | `pitch_arm_blade_root_bore` → `pitch_arm_root_seat` | open |
| `pitch_arm_link_hole_to_clocking_hole` | structural, arm | `pitch_arm_link_bore` → `pitch_arm_blade_root_clocking` | ±0.015, untraced, workbook `260825_End_Stop_JC.xlsx` B26 |
| `blade_root_boss_in_pitch_arm_bore` | gap, `pin_in_bore` | boss → `pitch_arm_blade_root_bore` | open |
| `pitch_link_lower_inner_race_on_pitch_arm` | gap, `pin_in_bore` (the stand-in) | `pitch_arm_link_bore` → `pitch_link_lower_inner_race_bore` | open |

The seat and the clocking are each one node shared by the arm and the blade
root, so neither clearance Jeff names has an edge. Jeff has bound here:
`0081_blade_root_bearing_to_pitch_arm_seat.json`,
`0115_pitch_link_lower_outer_race_press_fit.json`, and proposals 0007-0012.

## Deliverables

1. **The arm's three locating interfaces, each with its clearance.** The
   arm's face A and the blade root's shoulder are two surfaces with a gap edge
   between them. The arm's clocking holes and the blade root's clocking
   fasteners are two features with a gap edge between them. The bore on the
   locating boss is already a gap. Use the interface kinds
   `docs/DAG_TOPOLOGY.md` already has. Jeff's ".03mm I think" is a
   recollection, not a citation: the shoulder gap carries no value unless a
   sheet gives one, and its note quotes him.
2. **The arm's dimensions read the sheet.** Face A to the bore (⊥ Ø0.05 A),
   the bore to the clocking holes (⌖ Ø0.03Ⓛ A B), the bore to the link bore
   (⌖ Ø0.13Ⓛ A B C at basic 50.00): each a cited v2 edge with its crop. The
   workbook's ±0.015 leaves the link bore: by Jeff's description it is the
   clocking holes' zone, so it sits on the clocking edge or is replaced by
   the sheet's frame there, and the lesson says which. Treat the Ⓛ frames the
   way
   `docs/issues/ISSUE_20261123_a_position_band_read_from_a_frame_with_a_material_modifier_leaves_out_its_bonus.md`
   currently says; if undecided, cite as printed and list them.
3. **The study counts both.** The pitch arm's contributor reads the link
   bore's Ø0.13 frame. The clocking path Jeff describes (clocking hole
   position, the fastener clearance, the bore-on-boss clearance) is listed
   under the same contributor as rows of its own: valued where the sheet
   gives a band, "no value" where it is a fit between two diameters nobody
   has a rule for yet. Say in the lesson what sensitivity each row carries
   and where it came from. This repo's fold is not a solver: if a row's
   sensitivity cannot be taken from the existing sweep, it is a named gap,
   never an estimate.
4. **The race is clamped between the tabs, on the bolt.** The stand-in goes.
   In its place: the inner race's bore on the bolt's shank; the bolt in the
   arm's link bore, its flat head in the arm's countersink; the race's two
   end faces against the two tabs. Find the bolt's part number from 217755's
   parts list and the meshes at that joint, and author only what they show.
   **The bolt is NAS8703DU8** (Jeff, 2026-11-30, later the same day: "BOLT,
   SHEAR, 100° DEGREE REDUCED HEAD, RIBBED CRUCIFORM RECESS, CLOSE TOLERANCE,
   A286, CADMIUM PLATED, SHORT THREAD, DRILLED SHANK, .1900-32 UNJF-3A X
   .500\" GRIP"). Use that number. It was not among the product names
   extracted from the CW assembly's STEP, and a read of 217755's top-level
   parts list that day did not find it (it found NAS1153E14D at quantity 3 as
   the only flat-head .190 bolt), so it probably sits in a sub-assembly's
   list: say in the lesson where it is listed, and if the store has no mesh
   for it, author it without one and say so. Cite its spec sheet if one is in
   `C:\workspace\tolstack\data\inbox\specs\`; otherwise its shank is a named
   gap, never a recalled number.
   The NAS1149 washer and the nut clamp the far tab and are not in the chain:
   list them as hardware of the joint if the model has a place for that,
   otherwise name them in the lesson. The 217970-001 plastic washer is left
   out, with Jeff's sentence as the reason.
5. **Jeff's bindings keep folding.** As in the handoff ahead of this one: an
   end he bound keeps its id where it means the same surface; an event is
   never rewritten; anything he would have to rebind is named in the lesson.
   The four fitted sphere centres hold after the rebuild, or stop short and
   ask.
6. **It is seen where the model is seen.** The map's arm and blade root
   boxes with the new pins and zero crossings (or why not); the grid's rows;
   the bolt in the 3D pane through an alias row.

## Definition of done

- Rebuild the projections in the main checkout first, then the tiers the
  repo's table gives a tactical session.
- **The study's numbers will move, and that is the point.** The lesson tables
  blade pitch at both stops before (−7: −6.992 ±2.355 worst case, ±1.034 RSS;
  +72: 72.001 ±0.784 / ±0.283) and after, term by term for the pitch arm's
  contributor, and the two margins against S461-261. Tests that pin those
  numbers are updated to the measured values with the reason in the diff. v1
  is not edited to match.
- The served page, looked at before the lesson is written, at two widths:
  the map at the arm and the blade root; the study's grid with the arm's
  rows open to their crops; the arm, bolt and race in 3D with the rest
  ghosted. Shots in `docs/sessions/lessons/shots/<slug>/`.
- Jeff's binding log: the same file count and listing hash before and after.
- Lesson
  (`docs/sessions/lessons/LESSONS_20261130_the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs.md`):
  which mesh face is A and what showed it; each new edge with its callout or
  its gap; the before/after table; every question it leaves for Jeff, as a
  question he can answer in a sentence.
