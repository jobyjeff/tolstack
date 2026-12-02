# Binding the end stop's surfaces — 2026-12-02

For row S12 of `docs/SCOPE_end_stop_feature_solver.md`. Handoff `every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason`.

**30 surfaces still need faces. 29 are accepts, 0 are picks, 0 need a mesh, 1 needs a fix that is not yours.** Plus 2 bindings already made that look wrong (last table).

- **Accept** = open the link, the surface's form shows the agent's suggestion with its faces lit; tick it. 3 of them are marked *look first* (medium confidence): the note says what to look at.
- A link to a seat two parts share opens the seat with both sides listed; accept the side the row names.
- Accepting a row also frames everything that takes its frame from it: the four bolt shanks with no mesh read theirs from the bore they sit in (pitch arm link bore, the two inner race bores, the tangential link bushing bore).
- Each picture: the part from two sides, then the faces close up; the lit faces are orange.

## The surfaces, by part

### 213861-002 machined pitch link

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| pitch plate end bore | Accept | faces 54, 56, 72, 73 | the plate-end eye's r 7.144 bore, all four pieces; the outer race's OD (r 7.141) is coaxial in it | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_upper_race_bore&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_link_upper_race_bore.jpg" width="720" alt="213861-002 machined pitch link -- pitch plate end bore">

### 214698-002 upper piston head

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| lower piston head upper face against the upper head lower face | Accept | face 113 | the -Z face seated on the lower head (contact engine); the only flat pair 6.556 mm apart — Proposed 2026-10-28 (event 0029); looked at again this session. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=piston_heads_seat&pane=1) |
| upper piston head step face -- the extend stop's moving side | Accept | face 110 | the +Z step face Jeff named 2026-10-20; the only flat pair 6.556 mm apart — Proposed 2026-10-28 (event 0030); looked at again this session. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=piston_head_upper_step_face&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/piston_heads_seat.jpg" width="720" alt="214698-002 upper piston head -- lower piston head upper face against the upper head lower face">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/piston_head_upper_step_face.jpg" width="720" alt="214698-002 upper piston head -- upper piston head step face -- the extend stop's moving side">

### 214699-002 lower piston head

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| lower piston head lower face on the piston body's shoulder | Accept | face 7 | the lower head's -Z face at z 234.169, flat on the body's shoulder (face 168) over 97% of it | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=piston_body_head_seat&pane=1) |
| lower piston head upper face against the upper head lower face | Accept | face 0 | the +Z face, coplanar with the upper head's face 113 to 0.0004 mm (contact engine) — Proposed 2026-10-28 (event 0028); looked at again this session. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=piston_heads_seat&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/piston_body_head_seat.jpg" width="720" alt="214699-002 lower piston head -- lower piston head lower face on the piston body's shoulder">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/piston_head_lower_214699_002__piston_heads_seat.jpg" width="720" alt="214699-002 lower piston head -- lower piston head upper face against the upper head lower face">

### 214700-002 gas-spring piston body

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| lower piston head lower face on the piston body's shoulder | Accept | face 168 | the body's +Z shoulder ring at z 234.169 under the lower head's face 7, as the model names it — The engine groups faces 27, 29 and 31 with it (same plane, inside the top boss); left out: hidden under the boss, the head cannot reach them. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=piston_body_head_seat&pane=1) |
| piston body flange face (214700-002 datum A), bolted to the pitch plate | Accept | face 109 | the flange's -Z face at z 125.5, the one flat the plate's seat (922, 382, 383) touches | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_pitch_linkage&node=piston_body_plate_flange&pane=1) |
| piston body top face, inside the upper head's recess | Accept | face 1 | the body's +Z end face at z 239.169, the face the drawing dimensions the body from | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_pitch_linkage&node=piston_body_top_face&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/gas_spring_piston_214700_002__piston_body_head_seat.jpg" width="720" alt="214700-002 gas-spring piston body -- lower piston head lower face on the piston body's shoulder">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/piston_body_plate_flange.jpg" width="720" alt="214700-002 gas-spring piston body -- piston body flange face (214700-002 datum A), bolted to the pitch plate">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/piston_body_top_face.jpg" width="720" alt="214700-002 gas-spring piston body -- piston body top face, inside the upper head's recess">

### 215071-001 pitch arm

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| blade root bore | Accept | faces 253, 254 | both halves of the ring's r 32.015 bore, coaxial with the blade root's r 32.000 boss | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_arm_blade_root_bore&pane=1) |
| pitch arm clocking holes | Nothing (already bound) | faces 266, 267, 271, 272 | Already bound by you (event 0117). Its frame is unreadable: the two holes are coaxial on opposite sides of the ring, and the fitter reads a set like that as neither one cylinder nor a pattern. Filed as `docs/issues/ISSUE_20261201_the_pitch_arms_clocking_holes_are_two_coaxial_holes_no_fit_reads.md`. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_arm_clocking_holes&pane=1) |
| pitch arm pitch-link attachment bore | Accept | faces 78, 79, 275, 276 | the r 2.413 bore through both tabs (78/79 countersunk tab, 275/276 far tab), one axis — Take the four-face suggestion; the older one-face suggestion (face 78, event 0011) is ratified with it. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_arm_link_bore&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_arm_blade_root_bore.jpg" width="720" alt="215071-001 pitch arm -- blade root bore">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_arm_clocking_holes.jpg" width="720" alt="215071-001 pitch arm -- pitch arm clocking holes">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_arm_link_bore.jpg" width="720" alt="215071-001 pitch arm -- pitch arm pitch-link attachment bore">

### 215735-001 pitch plate

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| flange underside | Accept | face 577 | the tangential link lug's face, square to its bushing bore, under the bushing flange's face 17 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_flanged_bushing_plate_seat&pane=1) |
| piston body flange face | Accept | faces 922, 382, 383 | the plate's three coplanar +Z faces at z 125.5 under the piston body flange's face 109 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=piston_body_plate_flange_seat&pane=1) |
| pitch link flanged bushing bore | Accept | faces 1385, 1386 | both halves of the pitch link lug's r 3.975 bore, the bushing barrel (r 3.983) pressed in it | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_plate_link_flanged_bushing_bore&pane=1) |
| tangential link flanged bushing bore | Accept | faces 1375, 1376 | both halves of the tangential link lug's r 3.975 bore, the bushing barrel (r 3.983) pressed in it | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_plate_tan_link_flanged_bushing_bore&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/tan_link_flanged_bushing_plate_seat.jpg" width="720" alt="215735-001 pitch plate -- flange underside">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/piston_body_plate_flange_seat.jpg" width="720" alt="215735-001 pitch plate -- piston body flange face">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_plate_link_flanged_bushing_bore.jpg" width="720" alt="215735-001 pitch plate -- pitch link flanged bushing bore">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_plate_tan_link_flanged_bushing_bore.jpg" width="720" alt="215735-001 pitch plate -- tangential link flanged bushing bore">

### 216332-001 blade bonded assembly

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| pitch arm clocking holes | Accept, *look first* | faces 6403, 6404, 6405, 6406, 6572, 6573, 6574, 6575, 4558, 4559, 4560, 4561 | the two r 3.175 holes on one line through the pitch axis, through all three layers (solids 17, 19, 15) — The blade mesh is the bonded assembly: the holes run through three solids. Solid 17's 6403 to 6406 alone are the layer under the arm. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_clocking_holes&pane=1) |
| pitch arm locating boss | Accept, *look first* | faces 1060, 1061 | both halves of the r 32.000 land in the arm's bore (solid 2), as the model names it — The mesh carries a second copy of this land, solid 17's faces 6439 and 6440, on the same axis to 0.03 mm. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_locating_boss&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/blade_root_pitch_arm_clocking_holes.jpg" width="720" alt="216332-001 blade bonded assembly -- pitch arm clocking holes">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/blade_root_pitch_arm_locating_boss.jpg" width="720" alt="216332-001 blade bonded assembly -- pitch arm locating boss">

### MS14101-3 inner race, pitch arm end

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| bore | Accept | faces 30, 31 | both halves of the inner race's r 2.41 bore (the joint bolt has no mesh, so no contact to rank) | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_lower_inner_race_bore&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_link_lower_inner_race_bore.jpg" width="720" alt="MS14101-3 inner race, pitch arm end -- bore">

### MS14101-3 inner race, pitch plate end

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| bore | Accept | faces 30, 31 | both halves of the inner race's r 2.41 bore, the bolt shank (r 2.406) in it | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_upper_inner_race_bore&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_link_upper_inner_race_bore.jpg" width="720" alt="MS14101-3 inner race, pitch plate end -- bore">

### MS14101-3 outer race, pitch plate end

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| outer cylinder | Accept | faces 0, 1, 20, 21 | all four pieces of the outer race's r 7.141 OD, in the link eye's r 7.144 bore | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_upper_outer_race_od&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_link_upper_outer_race_od.jpg" width="720" alt="MS14101-3 outer race, pitch plate end -- outer cylinder">

### MS14103-3 inner race, plate end

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| bore | Accept | faces 6, 7 | both halves of the inner race's r 2.413 bore (the joint bolt has no mesh, so no contact to rank) | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_upper_inner_race_bore&pane=1) |
| flange-side face | Accept, *look first* | face 11 | the inner race's +Z end face, the one toward the bushing flange's top (face 18), as the model names it — The engine finds no contact: the bearing is placed with the link, so its faces lean on the lug's axis. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_upper_inner_race_flange_seat&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/tan_link_upper_inner_race_bore.jpg" width="720" alt="MS14103-3 inner race, plate end -- bore">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/tan_link_upper_inner_race_flange_seat.jpg" width="720" alt="MS14103-3 inner race, plate end -- flange-side face">

### NAS6403U11D shoulder bolt, pitch link

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| shank at flanged bushing | Accept | faces 36, 37 | both halves of the plain shank (r 2.406) under the head, which runs through the flanged bushing — The engine adds 7 and 9, the cotter-pin end past both bores; left out. The shank at the inner race is the same cylinder. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_bolt_shank_at_flanged&pane=1) |
| shank at inner race | Accept | faces 36, 37 | both halves of the plain shank (r 2.406) under the head, which runs through the inner race — The shank at the flanged bushing is the same cylinder. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_bolt_shank_at_race&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_link_bolt_shank_at_flanged.jpg" width="720" alt="NAS6403U11D shoulder bolt, pitch link -- shank at flanged bushing">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_link_bolt_shank_at_race.jpg" width="720" alt="NAS6403U11D shoulder bolt, pitch link -- shank at inner race">

### NAS77A3-015A flanged bushing, tangential link

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| bore | Accept | faces 2, 3 | both halves of the bushing's r 2.413 bore (the tangential link bolt has no mesh, so no contact to rank) | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_flanged_bushing_bore&pane=1) |
| flange underside | Accept | face 17 | the flange's barrel-side face, flat on the plate's lug face (577) | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_flanged_bushing_plate_seat&pane=1) |
| flange-side face | Accept | face 18 | the flange's outer face, the one the inner race's end (face 11) sits on, as the model names it — The engine finds no contact: the bearing is placed with the link and leans on the lug's axis. | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_upper_inner_race_flange_seat&pane=1) |
| outer cylinder | Accept | faces 8, 9 | both halves of the barrel (r 3.983), pressed into the plate's r 3.975 lug bore | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_flanged_bushing_od&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/tan_link_flanged_bushing_bore.jpg" width="720" alt="NAS77A3-015A flanged bushing, tangential link -- bore">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/flanged_bushing_nas77a3_015a_tan_link__tan_link_flanged_bushing_plate_seat.jpg" width="720" alt="NAS77A3-015A flanged bushing, tangential link -- flange underside">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/flanged_bushing_nas77a3_015a_tan_link__tan_link_upper_inner_race_flange_seat.jpg" width="720" alt="NAS77A3-015A flanged bushing, tangential link -- flange-side face">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/tan_link_flanged_bushing_od.jpg" width="720" alt="NAS77A3-015A flanged bushing, tangential link -- outer cylinder">

### NAS77A3-015A flanged bushing, pitch link

| Surface | Do | Faces | Why these | Open |
|---|---|---|---|---|
| bore | Accept | faces 2, 3 | both halves of the bushing's r 2.413 bore, the bolt shank (r 2.406) in it | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_flanged_bushing_bore&pane=1) |
| outer cylinder | Accept | faces 8, 9 | both halves of the barrel (r 3.983), pressed into the plate's r 3.975 lug bore | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_flanged_bushing_od&pane=1) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_link_flanged_bushing_bore.jpg" width="720" alt="NAS77A3-015A flanged bushing, pitch link -- bore">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_link_flanged_bushing_od.jpg" width="720" alt="NAS77A3-015A flanged bushing, pitch link -- outer cylinder">

## Two bindings already made that look wrong

Not on the work list (they are bound), but each gives a wrong radius to a frame the solver reads.

| Surface | Bound to | Should be | Open | Issue |
|---|---|---|---|---|
| 213861-002 machined pitch link — pitch arm end bore (event 0115) | face 15: the outside of the eye, r 9.000 | faces 14, 16, 36, 37: the eye's r 7.144 bore | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_lower_race_bore&pane=1) | `ISSUE_20261202_the_pitch_links_arm_end_race_bore_is_bound_to_the_eyes_outside.md` |
| MS14101-3 inner race, mount end — bore (event 0112) | faces 0, 1, 20, 21: the outer race's OD, r 7.141 | faces 30, 31: the inner race's r 2.41 bore | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_lower_inner_race_bore&pane=1) | `ISSUE_20261123_the_mount_end_outer_race_od_holds_the_inner_race_bores_four_faces.md` (already on your list) |

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/check_pitch_link_lower_race_bore.jpg" width="720" alt="event 0115: face 15, the outside of the eye">

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/check_tan_link_lower_inner_race_bore.jpg" width="720" alt="event 0112: the outer race OD faces">
