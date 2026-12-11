# Model v2, read fresh against the drawings (2026-12-10)

| # | finding | where | how sure | what it would change in the study | issue |
|---|---|---|---|---|---|
| F1 | The plate has a **third guide**: slide ring 94 (215256-001), carried between the piston heads and running in the piston cover's bore. v2 models only the two Slydrings. | `pitch_plate_slide_bushings_to_piston_body`; no part, node or edge for the cover bore | sure it is drawn; likely it guides | The plate's tilt, the one open stop-chain row, may be bounded by the cover bore rather than the Slydring pair. | [new](../../issues/ISSUE_20261210_the_slide_ring_on_the_piston_heads_is_a_third_guide_v2_leaves_out.md), [drawing](../../issues/ISSUE_20261210_the_215256_slide_ring_drawing_is_in_neither_inbox.md) |
| F2 | The VPA is bolted to the plate's centre clevis. If its rod is held on the axis, that is a fourth sideways support. | the plate; the VPA is left out on purpose | question (Jeff) | Possibly a lateral constraint on the plate; nothing changes if the rod end floats. | [new](../../issues/ISSUE_20261210_the_vpa_bolt_at_the_plate_centre_may_hold_the_plate_sideways.md) |
| F3 | `hub_blade1_root_bearing_bore` is a third spelling of the outboard bearing. Its two edges to the pitch arm cite one callout twice, while the real bearing path stops at an open edge. | that node; `blade_root_bearing_to_pitch_arm_*`; `blade_root_boss_to_outboard_bearing_seat` | sure | A chain through the node skips both bearings' clearances. A chain through the bearings is open. | [addendum](../../issues/ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md) |
| F4 | The inboard bearing is an angular-contact ball bearing that also sets the blade's **axial** place. v2 has it as a radial `pin_in_bore` and no axial seat. | `blade_root_inboard_race_on_outer_raceway` | likely | The pitch-arm bore's place along the blade axis has no route to the hub. Probably second order. | [new](../../issues/ISSUE_20261210_the_blades_axial_place_through_its_inboard_bearing_has_no_route.md) |
| F5 | Each link's length is stated twice inside the link body, and the pitch link's two statements disagree: an untraced ±0.03 against the drawing's ±0.075. | `pitch_link_length` vs `pitch_link_race_bores` (and the tangential link's pair) | sure | Taking `*_length` understates the pitch link 2.5× and cites nothing. | [addendum](../../issues/ISSUE_20261123_the_v2_blade_pitch_study_leaves_out_edges_that_need_a_ruling_before_they_carry_values.md) |
| F6 | 217755 note 8 makes the countersunk bushing and the two straight bushings press fits. v2 has `pin_in_bore` and `transition_fit`. | `tan_link_mount_countersunk_bushing_fit`; `*_straight_bushing_transition_fit` | sure (note); the straight pair is a judgement | Changes the fit kind and the rule that reads it; at the mount, a clearance becomes held. | [new](../../issues/ISSUE_20261210_note_8_makes_three_v2_bushings_press_fits.md) |
| F7 | The piston body's four edges hang off its ID. 214700 dimensions from A (flange) and B (the OD, the guide surface). | `piston_body_id_datum_to_*` | sure | The guide-to-spigot chain reads two derived steps instead of the sheet's one. Option 1 was ruled, then lost its owner. | [new](../../issues/ISSUE_20261210_the_piston_bodys_re_root_on_its_own_datums_has_no_owner.md) |
| F8 | The tangential lug has no height edge from A (the pitch lug has one). | `pitch_plate_tan_link_flanged_bushing_bore` | likely | The tangential link's plate end has no place along the bolt. | already filed: `ISSUE_20261209_nothing_places_the_tangential_lug_seat_along_the_bolt.md` |
| F9 | 213668's ⌖ Ø 0.2 A B on the pilot boss is read as squareness to the seat. No edge carries the boss-to-guide-axis offset. | `gas_spring_mount_boss_to_seat` | likely | Radial chains only; travel is untouched. | [new](../../issues/ISSUE_20261210_213668s_boss_position_is_read_as_squareness_to_the_seat.md) |
| F10 | The outboard bearing's internal clearance sits inside ground, as a structural band. | `blade_outboard_bearing_od_to_bore` | likely | Worst-case sums are unchanged. A directional play rule would see it as fixed. | [addendum](../../issues/ISSUE_20261209_the_outboard_bearings_ruled_band_reads_ms27642s_eccentricity_as_a_centre_distance_on_no_sheet.md) |
| F11 | The pitch-arm bolt has one station for two tabs, and the slot is stated twice (slot width and race width on one node pair). | `pitch_arm_bolt_shank_at_link_bore`; `pitch_arm_tab_slot_width` / `pitch_link_lower_inner_race_width` | question | The bolt's straightness between the tabs is measured from a station that surrounds the race. Nothing says which width places the far tab. | [new](../../issues/ISSUE_20261210_the_pitch_arm_bolt_has_one_station_for_two_tabs.md) |
| F12 | The holes-to-holes clocking edge repeats the path through the two bolts. | `pitch_arm_clocking_holes_on_blade_root` | sure; explained by its note | None today (no study counts it). It is still a parallel route a lasso can pick. | none (kept by its note) |
| F13 | v1 still says "the plate rides on the spindle". v2 is clean. | v1 `hub_to_pitch_plate_spindle_coaxiality` | sure | None in v2; v1 misstates Jeff's mechanism. | [new](../../issues/ISSUE_20261210_v1_still_says_the_pitch_plate_rides_on_the_spindle.md) |
| F14 | Twelve notes and citations are out of date: find numbers off by one, drawings said to be missing that are now in the inbox, a callout on the wrong face, and others. | see the issue's table | sure | None (citations only). | [new](../../issues/ISSUE_20261210_small_findings_of_the_fresh_model_read.md) |

**What the read concludes.** The parts, their holders, the order of every
stack, the five bodies and all four ball joints are the mechanism the
drawings show. No part in the end-stop load path is missing (blade → arm →
pitch link → plate → piston body → lower head → 213668's stop face →
215175 → hub, with the tangential link clocking the plate). Three things are
wrong:

- the plate's guide is incomplete (F1, F2);
- one joint is spelled three ways (F3);
- four edges or fits do not follow their sheet (F5, F6, F7, F9).

## The spindle (Jeff, 2026-12-10)

**Neither of v2's "spindle" ids is the spindle, and no v2 joint, fit or guide
lets the spindle hold or steer the pitch plate.**

- `hub_spindle_bore_axis`: the hub's Ø 215.900 boss that the tangential link
  mount pilots on (212966-006, ⊥ Ø 0.05 F, no position to A/B/C).
- `pitch_plate_spindle_bore_axis`: 215735's datum B, the broken Ø 41.040 boss
  formed by the two clevis tabs, which pilots in the piston body's Ø 41.072
  bore.
- No v2 edge joins the two. v1 still does, with the premise Jeff corrected
  (F13).
- At the centre sit the VPA's bolt and clevis (F2). The spindle is the
  stationary shaft the VPA rod runs through (217755 sheet 3, SECTION E-E).

**What keeps the plate square as it slides.** The piston body is bolted rigidly
to the plate (seat A, pilot B, 5 fasteners). The body's outside cylinder,
Ø 47.574 (214700 datum B), runs in:

- two Trelleborg Slydrings (find 45, GR04WB328AT11) in 213668's two 6.80-wide
  grooves, Ø 50.77 CF (datum B), 28.06 apart. The four other lands and the two
  X-ring grooves between them are seals and clearance, not guides;
- slide ring 94 on the piston heads, in the piston cover's Ø 56.972 bore
  (F1);
- and, if the VPA rod is guided, the VPA's clevis bolt (F2).

v2 models the first, as one slide read by the two-support rule.

## Jeff's rules, across the whole model

| rule | result |
|---|---|
| every spherical bearing is two bodies | holds at all four ends: outer race with its link, inner race with the arm (blade), the mount (ground), and the plate (twice) |
| each lug is a bolt stack | holds at both plate lugs and at the mount. At the pitch arm the stack is there with one station for two tabs (F11). |
| a pin, shaft or blade root held at two places is a line through two points | the blade root has its two bearings, plus a third node that repeats one of them (F3). The slide has its two rings through the two-support rule, but misses a third guide (F1). The pitch-arm bolt is held at two tabs with one station (F11). |
| a shared node states its joint kind | holds: 25 shared nodes, 19 seats (no word), 5 fastener patterns and 1 revolute. Every seat is two faces that touch on the drawing. |
| 215177 is only the container | holds: it owns no node and no edge |

## Bodies

All 34 gap edges inside a body are bolted, pressed, swaged or clamped, so none
of them moves. There are two exceptions:

- the outboard bearing's internal clearance, inside ground (F10);
- the clocking bolts' clearance inside the blade, a gap no sweep can take up.
  The model accepts this by construction, and it is no finding.

Every joint *between* bodies is one the mechanism moves at: four ball joints,
the plate's slide, the travel clearance, and the blade's two bearings (plus
the F3 node).

## Pictures

Each picture puts the drawing (left) beside what v2 says (right): the edges or
nodes the finding names, with the body of each end.

**F1**: ![F1](shots_20261210_the_whole_model_read_fresh/f01_slide_ring_third_guide.png)

**F2**: ![F2](shots_20261210_the_whole_model_read_fresh/f02_vpa_clevis_on_plate.png)

**F3**: ![F3](shots_20261210_the_whole_model_read_fresh/f03_root_bearing_bore_third_path.png)

**F4**: ![F4](shots_20261210_the_whole_model_read_fresh/f04_blade_axial_location.png)

**F5**: ![F5](shots_20261210_the_whole_model_read_fresh/f05_pitch_link_length_twice.png)

**F6**: ![F6](shots_20261210_the_whole_model_read_fresh/f06_note_8_press_fits.png)

**F7**: ![F7](shots_20261210_the_whole_model_read_fresh/f07_piston_body_datums.png)

**F8**: ![F8](shots_20261210_the_whole_model_read_fresh/f08_tan_lug_height.png)

**F9**: ![F9](shots_20261210_the_whole_model_read_fresh/f09_boss_position.png)

**F10**: ![F10](shots_20261210_the_whole_model_read_fresh/f10_outboard_bearing_play.png)

**F11**: ![F11](shots_20261210_the_whole_model_read_fresh/f11_arm_bolt_two_tabs.png)

**F12**: ![F12](shots_20261210_the_whole_model_read_fresh/f12_clocking_edge_repeats.png)

**F13**: ![F13](shots_20261210_the_whole_model_read_fresh/f13_v1_plate_on_spindle.png)

**F14**: ![F14](shots_20261210_the_whole_model_read_fresh/f14_notes_out_of_date.png)

<details><summary>Arithmetic and reasoning behind F1, F5 and F6</summary>

- **F1, the lever.** The lower Slydring's centre (mesh z ≈ 177.4) is 35 to 40
  from the heads (z ≈ 211 to 216). A Slydring-pair tilt of ~0.1 diametral over
  28.06 moves the heads ~0.1 × 37/28 ≈ 0.13 sideways. The bare lower head
  (Ø 56.884 ±0.012) has 0.076 to 0.151 diametral clearance in Ø 56.972
  +0.051/0, which is 0.04 to 0.08 radial. That is less than the Slydring tilt
  would demand, so the cover bore can be the tighter support. 215256's own
  section is not in hand.
- **F5.** 213861-002: 106.0 basic, ⌖ Ø 0.15 B → ±0.075. `pitch_link_length`:
  260825_End_Stop_JC.xlsx B31, ±0.03, `untraced`. 0.075 / 0.03 = 2.5.
- **F6.** Countersunk bushing: 215198 bore Ø 9.000 +0.015/0 against 214936
  Ø 8.995 ±0.015, so −0.010 to +0.035. Straight bushings: bore 8.520 ±0.008
  against Ø 8.506 ±0.016, so −0.010 to +0.038. Both are transition fits by
  their limits; the assembly's note 8 calls them press fits.

</details>

## What was compared

Four readers, one per region (ground, plate, blade, links), each read the
drawings and meshes first and the model's notes last. The tables below are
generated from the model, so nothing in v2 is left off them.

<details><summary>Every part and every joint of v2, with what it was read against</summary>

### Every part (40)

| part | body | read against | verdict |
|---|---|---|---|
| `hub` | base | 212966-006 sh3 DETAIL D/AA; 217755 sh4 SECTION A-A | agrees: the mount sits on face F, piloted on the Ø 215.900 boss, 10 fasteners (finds 51/52/80) |
| `blade_outboard_bearing_kp52bfs428` | base | 214373-003 sh2 SECTION A-A; 216231 sh3 DETAIL D | agrees on place and holder; its play sits inside ground (F10) |
| `blade_inboard_bearing_outer_race_212475_003` | base | 214373-003 find 2, note 6 | agrees: shrunk into datum D, seated on the hub shoulder; the axial seat is not modelled (F4) |
| `tan_link_mount_215175_002` | base | 217755 A.1 (AUG-19) sh4 SECTION A-A, AD-AD, AF-AF | agrees: on the hub, piloted, 10 fasteners |
| `sealed_bushing_214723_002` | base | 215175-A find 3, flag note 3 | agrees: pressed into the mount's attachment bore |
| `screw_nas1153e14d` | base | 217755 A.1 (AUG-19) sh5 DETAIL F | agrees: through the countersunk bushing, the race and the sealed bushing; find number in the note is off by one (F14) |
| `countersunk_bushing_214936_002` | base | 217755 A.1 (AUG-19) sh5 DETAIL F | place agrees; its fit is a press fit by note 8 (F6); find number off by one (F14) |
| `gas_spring_mount_213668_002` | base | 217755 A.1 (AUG-19) sh5 SECTION G-G; 213668-002 sh1-2 | agrees: on the tangential link mount (not the hub), piloted, 10 fasteners; it is find 1 of 215176-002, a container the model rightly skips |
| `blade_root` | blade | 216332 sh4 DETAIL A; 216231 sh3; 211395-007; 213399-016 | agrees: held at two bearings; see F3, F4 |
| `pitch_arm` | blade | 215071-C sh1-3; 216231 sh4 F-F | agrees: Ø 64.030 bore on the Ø 64 journal, face A on the flange face, two clocking bolts |
| `bolt_nas8703du8` | blade | 216231 sh4 SECTION H-H, find 14 | agrees: flat head in the countersunk tab; one station for two tabs (F11) |
| `clocking_bolts_nas6304u10d` | blade | 216231 sh4 DETAIL G; 216332 B-B | agrees: two radial bolts, arm to root (F12) |
| `pitch_plate_215177_001` | pitch_plate | 215177-A | agrees: the container only (215735 + 8 NAS77A3 + 1 NAS77A4); owns no node |
| `pitch_plate_215735_001` | pitch_plate | 215735-A sh1-2 | agrees: seat A, boss B, pattern C as the edges say; the tangential lug has no height edge (F8) |
| `flanged_bushing_nas77a3_015a` | pitch_plate | 215177 find 2; 217755 A.1 (AUG-19) sh4 DETAIL B | agrees: pressed into the far lug, flange against the race |
| `flanged_bushing_nas77a3_015a_tan_link` | pitch_plate | 215177 find 2; 217755 A.1 (AUG-19) sh4 DETAIL B | agrees |
| `bushing_214820_002` | pitch_plate | 217755 A.1 (AUG-19) find 34, sh4 DETAIL B | agrees on place; note 8 says press fit (F6) |
| `bolt_nas6403u11d` | pitch_plate | 217755 A.1 (AUG-19) find 38, sh4 DETAIL B | agrees: head on the straight bushing |
| `straight_bushing_214820_002` | pitch_plate | 217755 A.1 (AUG-19) find 34, sh4 DETAIL B | agrees on place; note 8 says press fit (F6) |
| `bolt_nas6403u14d` | pitch_plate | 217755 A.1 (AUG-19) find 35, sh4 DETAIL B | agrees |
| `gas_spring_piston_214700_002` | pitch_plate | 214700-002 sh2; 217755 A.1 (AUG-19) sh5 SECTION H-H | agrees on place and holder; its edges hang off the wrong datum (F7) |
| `pitch_link` | none | 216231 find 30; 213862-002 | agrees (blade 1's is the instrumented 546293, ruled 2026-10-01); its length is stated twice (F5) |
| `pitch_link_213861_002` | pitch_link | 213861-002 A.1 | agrees; the note on the instrumented link is wrong (F14) |
| `spherical_bearing_pitch_link` | none | 213862 find 2 | agrees: two bodies (outer race with the link, inner with the blade) |
| `pitch_link_lower_outer_race` | pitch_link | 213862 note 2 (swaged) | agrees: in the link's body |
| `pitch_link_lower_inner_race` | blade | 216231 sh4 SECTION H-H | agrees: clamped between the arm's tabs, in the blade's body |
| `spherical_bearing_pitch_link_upper` | none | 213862 find 2 | agrees: two bodies |
| `pitch_link_upper_outer_race` | pitch_link | 213862 note 2 | agrees |
| `pitch_link_upper_inner_race` | pitch_plate | 217755 A.1 (AUG-19) sh4 DETAIL B | agrees: clamped between the flange and the straight bushing, in the plate's body |
| `tan_link_212956_005` | none | 217755 A.1 (AUG-19) find 24, sh5 DETAIL F | agrees |
| `tan_link_213863_004` | tan_link | 212956 find 3; 213863-004-A | agrees |
| `spherical_bearing_tan_link` | none | 212956 find 2 | agrees: two bodies |
| `tan_link_lower_outer_race` | tan_link | 212956 note 2 (swaged) | agrees |
| `tan_link_lower_inner_race` | base | 217755 A.1 (AUG-19) sh5 DETAIL F | agrees: clamped between the two mount bushings, in ground |
| `spherical_bearing_tan_link_ms14103_3` | none | 212956 find 1 | agrees: two bodies |
| `tan_link_upper_outer_race` | tan_link | 212956 note 2 | agrees |
| `tan_link_upper_inner_race` | pitch_plate | 217755 A.1 (AUG-19) sh4 DETAIL B | agrees: in the plate's body |
| `piston_head_lower_214699_002` | pitch_plate | 214699-002; 217755 A.1 (AUG-19) sh6 DETAIL W, find 93 | agrees: a washer on the body's spigot; its lower face is both seat and feather stop |
| `piston_head_upper_214698_002` | pitch_plate | 214698-002; 217755 A.1 (AUG-19) sh6 DETAIL W, find 91 | agrees: on the spigot, 3 bolts into nutplates in the body; carries slide ring 94 with the lower head (F1) |
| `piston_cover_214958_002` | base | 214958-002 sh2-3; 217755 A.1 (AUG-19) sh6 DETAIL W, find 102 | agrees: on 213668's shoulder, spigot pilot, 5 fasteners; its bore guides the heads (F1) |

### Every joint: the 42 gap edges

| joint | kind | bodies | verdict |
|---|---|---|---|
| `hub_boss_in_tan_link_mount_pilot` | pin_in_bore | base | agrees (0.05-0.13 loose) |
| `gas_spring_mount_boss_in_tan_link_mount_pilot` | pin_in_bore | base | agrees (0.05-0.21 loose); the boss's position callout is filed elsewhere (F9) |
| `gas_spring_mount_boss_in_piston_cover_pilot` | pin_in_bore | base | agrees (0.076-0.152 loose) |
| `pitch_arm_on_blade_root_shoulder` | planar | blade | agrees (face A on the 211395 flange face; Jeff's gear-load clearance) |
| `pitch_arm_clocking_fastener_clearance` | fastener_pattern | blade | agrees |
| `blade_root_clocking_fastener_clearance` | fastener_pattern | blade | agrees |
| `pitch_arm_clocking_holes_on_blade_root` | fastener_pattern | blade | repeats the path through the bolts; the note says no study counts it (F12) |
| `blade_root_boss_in_pitch_arm_bore` | pin_in_bore | blade | agrees (Ø 64.030 on Ø 64.000) |
| `pitch_plate_pilot_in_piston` | pin_in_bore | pitch_plate | agrees (Ø 41.040 boss in Ø 41.072 bore, bolted) |
| `piston_body_boss_in_lower_head_pilot` | pin_in_bore | pitch_plate | agrees |
| `piston_body_boss_in_upper_head_pilot` | pin_in_bore | pitch_plate | agrees |
| `pitch_link_lower_outer_race_press_fit` | press_fit | pitch_link | swaged, limits a transition; press fit by Jeff's ruling, kept |
| `pitch_link_lower_ball_joint` | spherical | blade / pitch_link | agrees: the ball joint, between two bodies |
| `pitch_arm_bolt_in_link_bore` | pin_in_bore | blade | one station for two tabs (F11) |
| `pitch_link_lower_inner_race_on_bolt` | pin_in_bore | blade | agrees (clamped) |
| `pitch_link_upper_outer_race_press_fit` | press_fit | pitch_link | as above |
| `pitch_link_upper_ball_joint` | spherical | pitch_link / pitch_plate | agrees |
| `tan_link_lower_outer_race_press_fit` | press_fit | tan_link | as above |
| `tan_link_lower_ball_joint` | spherical | base / tan_link | agrees |
| `tan_link_lower_inner_race_on_mount` | pin_in_bore | base | agrees (clamped) |
| `tan_link_mount_screw_in_sealed_bushing` | pin_in_bore | base | agrees |
| `tan_link_mount_screw_in_countersunk_bushing` | pin_in_bore | base | agrees |
| `tan_link_mount_countersunk_bushing_fit` | pin_in_bore | base | press fit by note 8, modelled pin_in_bore (F6) |
| `tan_link_mount_sealed_bushing_press_fit` | press_fit | base | agrees (215175 note 3) |
| `tan_link_upper_outer_race_press_fit` | press_fit | tan_link | as above |
| `tan_link_upper_ball_joint` | spherical | pitch_plate / tan_link | agrees |
| `pitch_plate_slide_bushings_to_piston_body` | cylindrical_slide | base / pitch_plate | agrees for the two Slydrings (two-support rule); a third guide is missing (F1, F2) |
| `travel_between_end_stops` | clearance | base / pitch_plate | agrees: the study's unknown, upper head step to the cover's shoulder (214958 82.154 from A) |
| `pitch_link_flanged_bushing_press_fit` | press_fit | pitch_plate | agrees (215177 note 3) |
| `pitch_link_straight_bushing_transition_fit` | transition_fit | pitch_plate | note 8 says press fit (F6) |
| `pitch_link_bolt_in_flanged_bushing` | pin_in_bore | pitch_plate | agrees |
| `pitch_link_upper_inner_race_on_bolt` | pin_in_bore | pitch_plate | agrees (clamped) |
| `pitch_link_bolt_in_straight_bushing` | pin_in_bore | pitch_plate | agrees |
| `tan_link_flanged_bushing_press_fit` | press_fit | pitch_plate | agrees |
| `tan_link_straight_bushing_transition_fit` | transition_fit | pitch_plate | note 8 says press fit (F6) |
| `tan_link_bolt_in_flanged_bushing` | pin_in_bore | pitch_plate | agrees |
| `tan_link_upper_inner_race_on_bolt` | pin_in_bore | pitch_plate | agrees (clamped) |
| `tan_link_bolt_in_straight_bushing` | pin_in_bore | pitch_plate | agrees |
| `blade_outboard_bearing_shrink_fit` | press_fit | base | agrees (214373 note 2) |
| `blade_root_outboard_seat_in_bearing_bore` | pin_in_bore | base / blade | agrees |
| `blade_inboard_bearing_outer_race_shrink_fit` | press_fit | base | agrees (214373 note 6) |
| `blade_root_inboard_race_on_outer_raceway` | pin_in_bore | base / blade | a ball bearing that also places the blade axially (F4) |

### Every joint: the 25 shared nodes (a node two parts touch at)

| node | kind | bodies | verdict |
|---|---|---|---|
| `hub_blade1_root_bearing_bore` | revolute | base / blade | a third spelling of the outboard support (F3) |
| `tan_link_mount_hub_face` | seat | base | agrees: the two parts touch there on the drawing |
| `tan_link_mount_fastener_clocking` | fastener_pattern | base | agrees: the pattern clocks the two parts |
| `tan_link_mount_sealed_bushing_seat` | seat | base | agrees: the two parts touch there on the drawing |
| `tan_link_mount_gas_spring_seat` | seat | base | agrees: the two parts touch there on the drawing |
| `gas_spring_mount_fastener_clocking` | fastener_pattern | base | agrees: the pattern clocks the two parts |
| `piston_cover_mount_flange_seat` | seat | base | agrees: the two parts touch there on the drawing |
| `piston_cover_fastener_clocking` | fastener_pattern | base | agrees: the pattern clocks the two parts |
| `endstop_feather_contact` | seat | base / pitch_plate | agrees: the lower head's lower face on 213668's top face (76.86 from A) |
| `pitch_arm_bolt_head_seat` | seat | blade | agrees: the two parts touch there on the drawing |
| `pitch_link_lower_inner_race_near_tab_seat` | seat | blade | agrees: the two parts touch there on the drawing |
| `pitch_link_lower_inner_race_far_tab_seat` | seat | blade | agrees: the two parts touch there on the drawing |
| `pitch_link_flanged_bushing_plate_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `pitch_link_upper_inner_race_flange_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `pitch_link_upper_inner_race_clamp_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `tan_link_flanged_bushing_plate_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `tan_link_upper_inner_race_flange_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `tan_link_upper_inner_race_clamp_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `piston_body_plate_flange_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `gas_spring_piston_fastener_clocking` | fastener_pattern | pitch_plate | agrees: the pattern clocks the two parts |
| `piston_body_head_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `piston_heads_seat` | seat | pitch_plate | agrees: the two parts touch there on the drawing |
| `piston_head_upper_fastener_clocking` | fastener_pattern | pitch_plate | agrees: the pattern clocks the two parts |
| `tan_link_lower_inner_race_bushing_seat` | seat | base | agrees: the two parts touch there on the drawing |
| `tan_link_lower_inner_race_countersunk_seat` | seat | base | agrees: the two parts touch there on the drawing |

The 109 structural edges were read for their two ends against each part's datums; the ones that do not follow the drawing are F3, F5, F7, F8, F9, F11 and the citation rows of F14. The 112 nodes all map to a drawn or meshed feature except as F3 says.

</details>

## What was not read, and why

- **Not in either inbox:**
  - 215256-001 (slide ring) and 213859 (seal cap);
  - 529034-003 (the instrumented link);
  - 212475-003 (inboard outer race);
  - the MS14101/MS14103 sheets (the RBC catalogue stood in) and AS81820;
  - the KP52BFS428 datasheet.
- **Not opened:** 215198-A (its diameters were taken from the model's
  citations) and 212966-007; the hub was read on 212966-006 and 214373-003.
  216332 sheets 5 and 6 (airfoil) are outside the end stop.
- **Not resolved at the scales on hand:** which pitch-arm tab is the
  countersunk one relative to datum A (216231 SECTION H-H), and whether the
  plastic 217970 washer sits outside the clamp.
- **Meshes:** read for the Slydring spacing, the hub/mount face heights and
  the bearing rings. No mesh was fitted for the slide ring or the head-in-cover
  contact. The hub-top-to-mount-base 0 to 0.55 on the meshes was not resolved
  (214373-002 mesh against the 215198 base).
- **Not checked:** blades 2 to 5, the ring gear's free play (216231 note 7,
  0.08 to 0.25 deg; outside the model by its description), and the hit list
  (signed by another handoff).
