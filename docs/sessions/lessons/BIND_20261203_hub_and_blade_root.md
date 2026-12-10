# Binding the hub and the blade root — 2026-12-03

For row S10 of `docs/SCOPE_end_stop_feature_solver.md`. Handoff `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`.

**19 proposals (events 0182 to 0200). 11 are high and stand as written: nothing to do.** The hub's datums A and B, blade 1's two bearing bores, the top bearing bore's floor and the top of the boss (the faces the 103.35, 18.00 and 12.05 run between), the outboard bearing's two rings, the inboard outer race's outside, blade 1's outboard seat and its pitch arm shoulder. **8 need you:** 2 at medium confidence, and 6 high ones on features you already bound on another blade's mesh, which wait for your tick.

- **Accept** = open the link; the surface's form shows the agent's suggestion with its faces lit; tick it.
- The blade root and the pitch link are proposed on **blade 1's own meshes** (the instrumented 551438-001 blade and 546293-002 link). Your earlier bindings are on the design meshes, which the assembly places at blades 2 to 5, so their frames are refused as another blade's.
- Each picture is the annotator's own scene: the proposed faces orange, faces already bound green.

<img src="shots/the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount/02_bearings_lit.png" width="720" alt="blade 1's two bearings in the hub, proposed faces lit">

The two supports, from the side, through the hub: the inboard outer race in its bore (left) and the outboard ball bearing in its bore (right), 70.6 mm apart along blade 1's axis.

## Look first (medium)

| Surface | Faces | Why these | Look at | Open |
|---|---|---|---|---|
| blade 1 inboard bearing race | 1072, 1073 | the Ø 64.984 land the fillet blends from, coaxial with it | the balls ride the fillet beside it (faces 1074/1075), which the fitter cannot read as a cylinder; the land gives the race's axis | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_inboard_bearing_race&pane=1) |
| blade 1 pitch arm clocking holes | 5775 to 5778 | the hole through the inner root fitting, both sides of the boss: one cylinder | your binding's twelve faces through three bonded layers read as no one feature, so it fits nothing; this is the one hole 216332's SECTION B-B dimensions | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_clocking_holes&pane=1) |

<img src="shots/the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount/15_blade_inboard_race.png" width="720" alt="blade 1 inboard bearing race">

<img src="shots/the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount/16_blade_clocking_holes.png" width="720" alt="blade 1 pitch arm clocking holes">

## Your bindings, on blade 1's own mesh (high, waiting for your tick)

| Surface | Your binding | Blade 1's faces | Open |
|---|---|---|---|
| blade root bearing bore (the outboard land) | design blade, 4033/4034 | 4156/4157 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=hub_blade1_root_bearing_bore&pane=1) |
| pitch arm locating boss (the study's arm-on-boss fit waits on this one) | design blade, 1060/1061/6439/6440 | 1060/1061/8742/8743 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_locating_boss&pane=1) |
| pitch link arm-end ball | blades 2 to 5's link, 104 | 26/27 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_lower_sphere_centre&pane=1) |
| pitch link plate-end ball | blades 2 to 5's link, 140 | 62/63 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_upper_sphere_centre&pane=1) |
| pitch link arm-end eye bore | 213861-002 at blades 2 to 5, 14/16/36/37 | 80/81 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_lower_race_bore&pane=1) |
| pitch link plate-end eye bore | an open proposal on blades 2 to 5's (0119), which stands | 74/75 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_upper_race_bore&pane=1) |

## Pictures from the app's own views (2026-12-10)

Handoff `a_suggestion_opens_on_its_own_view`. Each picture below is the 3D
pane as a link above opens it with **Snap to the suggested view** on (Display
settings): the feature's saved view where it has one, else the one its faces
give. Taken by `scripts/bind_list_pictures.mjs` over a scratch copy of the
data, so a picture and the page show the same thing. The section pictures
above are kept.

<img src="shots/a_suggestion_opens_on_its_own_view/bind_20261203/01_blade_root_inboard_bearing_race.png" width="480" alt="blade root inboard bearing race, as the app opens it">
<img src="shots/a_suggestion_opens_on_its_own_view/bind_20261203/02_blade_root_pitch_arm_clocking_holes.png" width="480" alt="blade root pitch arm clocking holes, as the app opens it">
<img src="shots/a_suggestion_opens_on_its_own_view/bind_20261203/03_hub_blade1_root_bearing_bore.png" width="480" alt="hub blade 1 root bearing bore, as the app opens it">
<img src="shots/a_suggestion_opens_on_its_own_view/bind_20261203/04_blade_root_pitch_arm_locating_boss.png" width="480" alt="blade root pitch arm locating boss, as the app opens it">
<img src="shots/a_suggestion_opens_on_its_own_view/bind_20261203/05_pitch_link_lower_sphere_centre.png" width="480" alt="pitch link lower sphere, as the app opens it">
<img src="shots/a_suggestion_opens_on_its_own_view/bind_20261203/06_pitch_link_upper_sphere_centre.png" width="480" alt="pitch link upper sphere, as the app opens it">
<img src="shots/a_suggestion_opens_on_its_own_view/bind_20261203/07_pitch_link_lower_race_bore.png" width="480" alt="pitch link lower race bore, as the app opens it">
<img src="shots/a_suggestion_opens_on_its_own_view/bind_20261203/08_pitch_link_upper_race_bore.png" width="480" alt="pitch link upper race bore, as the app opens it">
