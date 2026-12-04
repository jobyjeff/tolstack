# The composed study — night 2 of the feature solver, read on the merged tree (2026-12-04)

Walked on `integration` `3194db7b`, which holds **all eleven** of night 2's
tolstack handoffs. **None of them is on trunk yet**, so the page at
127.0.0.1:8000 still shows night 1. Every number here was read tonight from
projections rebuilt from this tree into a scratch copy of the data. Port 8000
was not served or rebuilt.

| night 2 handoff | on integration | on trunk |
|---|---|---|
| the study is composed from features and a row opens (S8, S13, S14) | yes | no |
| each stop is a contact between two faces (S9) | yes | no |
| the hub's chain runs from the blade bores to the link mount (S10) | yes | no |
| a shaft held at two places takes its axis from both (S5–S7) | yes | no |
| a part held by several resolves and two zones intersect (S6) | yes | no |
| the December 2 rulings are entered (S11) | yes | no |
| a high-confidence proposal stands until you say otherwise (S12) | yes | no |
| a feature's size is a field the loader reads (S11) | yes | no |
| four shared rows crop their zone | yes | no |
| a real test asks which tree built its projection | yes | no |
| the bind-mode pencil witness reddens its own check | yes | no |

**Your binding log** (`data/inbox/feature-identity/`, `sha256sum *` piped through `sha256sum`):

| | files | digest |
|---|---:|---|
| before the walk | 201 | `067899fe43feb3c99af6f40559eb32ad0ed75ce02045dcd33c9d43cb0f01da4d` |
| after the walk | 201 | `067899fe43feb3c99af6f40559eb32ad0ed75ce02045dcd33c9d43cb0f01da4d` |

**Tiers:** the default tier and both fast node tiers (`[real]` armed against this tree's rebuild)
ran on this branch, recorded in the lesson. The whole browser tier and the witness gate are the
review's; no result of theirs is cited here.

## 1. The answer

Degrees of blade pitch, S461-261. "From the features" is tonight's composed total. "First cut" is the
2026-10-16 study.

| stop | requirement | from the features, worst / RSS | first cut, worst / RSS | worst case | rows not in the total |
|---|---|---:|---:|---|---|
| +72 feather (nominal +72.001) | at least +70 | **±0.686 / ±0.245** | ±0.861 / ±0.299 | **pass by 1.314** (first cut 1.140) | 25 rows and the hub chain; the first cut has ±0.312 for them |
| −7 low (nominal −6.992) | at most −5 | **±2.121 / ±1.008** | ±2.434 / ±1.039 | **misses by 0.129** (first cut 0.442); passes by 0.984 RSS | 25 rows and the hub chain; the first cut has ±0.432 for them |

- Both checks read **incomplete** on the page while rows are missing.
- **9 of the 25 missing rows are ones you ruled zero** on 12-02 (no eccentricity, no wall). The solver
  reads them as "no callout" instead of zero. They add nothing either way, so the honest count is 16.
  Filed (`ISSUE_20261202_zone_rules_reads_a_zero_by_ruling_as_an_edge_with_no_callout.md`, addendum tonight).
- The −7 miss is carried by two stop rows: the gas-spring mount's general profile (0.864) and
  the upper head's (0.432). Both are a general profile note, not a dimension (part 4).

## 2. What you are asked to do

**Bind: 14 surfaces on three lists.** High proposals stand already and are not counted.

> **Review correction, 2026-12-04:** "not counted" means a high proposal on a surface you have
> not bound. Seven of the 14 below are high proposals (0181, 0191, 0192, 0195–0198). Each one is on a
> surface you bound, so it is a suggested correction and waits for your tick.

| list | what | count | what it unblocks tonight |
|---|---|---:|---|
| [suggested corrections](BIND_20261202_suggested_corrections.md) | the mount bore: your r 2.415 or the r 6.145 suggested (0180, medium) | 1 | nothing in the total: the row is now a shift only, the same on either bore |
| | the gas-spring mount's two ring grooves (0181, high, your 11-30 answer) | 1 | the slide row (`no_ring_span`), the bushing tipping |
| | the plate spindle bore: face 487 or 439 (0051–0054) | 1 | nothing in the study |
| | three medium proposals off the study (0037, 0038, 0043) | 3 | nothing in the study |
| [hub and blade root](BIND_20261203_hub_and_blade_root.md) | blade 1's inboard race and clocking holes (0190, 0193, medium) | 2 | the hub chain, once composed |
| | your bindings, redone on blade 1's own meshes (0191, 0192, 0195–0198, high) | 6 | 0192 frames `blade_root_boss_in_pitch_arm_bore` (today `other_occurrence`) |

**Ask, not yet on any list:** five surfaces have no proposal. The plate lugs' four far walls
(`ISSUE_20261202_the_plate_lugs_far_walls_…`) stop two rows; the sealed bushing's bore stops one,
and its faces are the ones your 0179 put on the mount bore (`ISSUE_20261204_the_sealed_bushings_bore_…`, filed tonight).
An agent proposes them; then they are clicks.

**Rule on: nothing new.** Two exports already on your list unblock the hub chain and the mount end:
212475-003 plus the KP52BFS428 datasheet, and 214936-002.

## 3. The scope ledger, measured tonight

Written into the Status column of `docs/SCOPE_end_stop_feature_solver.md` (dated 2026-12-04).

| # | In scope | Status 2026-12-04 | Evidence |
|---|---|---|---|
| S1 | A frame for every bound feature | **built** | 159 frame records, 138 features, 78 bound. Every bound plane has a footprint or a rectangle; every bound bore a length. One ring with cut-outs has no footprint (part 6, row 38). |
| S2 | A feature with no binding takes its mate's frame | **built** | 15 of the study's 67 ends framed from their mate, each naming the fit. |
| S3 | Freedoms by feature class | **built** | Unchanged: plane 3, axis 4, sphere 3, pattern 3. |
| S4 | Callout to zone | **built** | No callout is unreadable. One ± measures another feature than its edge spans (`class_mismatch`, row 32). |
| S5 | Fit to zone | **built** | The two-support rule is in. The 4 ball joints are held (zero play, your ruling 5). The slide waits on the second groove (0181). |
| S6 | A compound joint gives each fit its freedoms | **built** | A part held by several resolves. 4 rows still stop on it: 2 unbound far walls, 1 race clamped by two faces, 1 boss on another blade's mesh. |
| S7 | A deviation reaches every joint through lever arms | **checked** | The lug row redone by hand tonight: same to 6 digits (part 4). |
| S8 | The study composed from S1–S7 and the sweep | **built** | 54 rows: 18 terms, 11 held, 25 not derived (9 of them your ruled zeros). Not on 8000 until trunk merges. |
| S9 | Each stop a contact between two faces | **checked** | 6 stop rows on v2's faces equal the first cut. The −7 general profile row redone by hand tonight: 0.5 × 1.7279 = 0.8639. |
| S10 | The hub's chain from the blade bores to the link mount | **built, in part** | Meant to move tonight; moved on the model, not in the total. The chain is authored and cited on 212966-006 (3 axial ±, the blade bores' ⌖). The study keeps it as one declared gap: the two bearing sheets are missing, and nothing places the boss across the axis. |
| S11 | Every fit and callout cited or a named gap | **built, in part** | Every fit in the study now has both diameters (no `no_diameter` left). 3 rows wait on a straightness the standard gives per inch. 9 ruled zeros misread as gaps. |
| S12 | Every surface bound, proposed or framed from its mate | **built, in part** | Of 67 ends: 50 bound (3 on a standing agent proposal), 15 mate, 2 none (the screw has no mesh; the sealed bushing's bore has no proposal). 14 surfaces on your lists, 5 not proposed. |
| S13 | Checked two ways | **checked** | Two hand cases tonight agree to 6 digits; linkage re-solved 5 composed rows within 0.36% (12-04). |
| S14 | On the page; one sheet you can send | **built** | A row opens to shift, tilt, first cut, direction and lever arm (part 7). On 8000 after the trunk merge. The sheet is not started. |

| # | Out | Status |
|---|---|---|
| O1 | A datum's own form error moving the datum frame | out |
| O2 | MMC / LMC bonus | out; the stated zone is used (the clocking holes' Ⓛ today; the far lug walls' Ⓜ and the hub bores' Ⓛ once their rows derive) |
| O3 | Profile of a surface that is not a plane, cylinder or sphere | out; no row needs it |
| O4 | Temperature | out |
| O5 | Deflection under the gas spring | out |
| O6 | Monte Carlo | out |
| O7 | Any page, map or binding feature S12 and S14 do not need | out |

## 4. The five largest rows of each stop

| stop | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| −7 | mount's general profile 0.864 | upper head's general profile 0.432 | stop face from the mount's base 0.173 | plate's pitch-link lug 0.157 | arm's link bore 0.102 |
| +72 | plate's pitch-link lug 0.154 | stop face from the mount's base 0.125 | arm's link bore 0.100 | mount's attachment bore 0.049 | plate's tangential-link lug 0.049 |

Three rows are in both lists; their pictures are shared, because a bore's lever does not change with the stop.
Every row below is all shift: no tilt reaches the total at either stop.

**−7, rows 1 and 3: the gas-spring mount's feather stop face** (one face, two callouts).

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/r_m7_1_flange_to_stop.png" width="720" alt="the gas-spring mount, its feather stop face lit, the -7 contact ring above it">

| | shift | tilt | total | first cut |
|---|---:|---:|---:|---:|
| row 1, general profile ±0.5 | 0.864 | 0 | **0.864** | 0.864 |
| row 3, ±0.1 from the base | 0.173 | 0 | **0.173** | 0.173 |

The face moves the whole −7 contact ring (r 27.39) along the axis, so no tilt governs.

<details><summary>By hand: row 1</summary>

From the sweep (`vpa-pitch-p2-20261105-204957`, point 0, −6.9917°): ∂pitch/∂actuator travel =
−1.727892 deg/mm. The face's normal shift is half the note's 1.0: 0.5 mm.
0.5 × 1.727892 = **0.863946**. The code: 0.8639461506. **They agree.**
</details>

**−7, row 2: the upper piston head's step face** (general profile ±0.25).

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/r_m7_2_upper_head.png" width="720" alt="the upper piston head, its step face lit, the -7 contact ring above">

| shift | tilt | total | first cut |
|---:|---:|---:|---:|
| 0.432 | 0 | **0.432** | 0.432 |

**+72, row 2: the stop face from the mount's base** (±0.1), at the feather contact ring (r 27.44).

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/r_p72_2_datum_a.png" width="720" alt="the gas-spring mount, its feather stop face lit, the feather contact ring on it">

| shift | tilt | total | first cut |
|---:|---:|---:|---:|
| 0.125 | 0 | **0.125** | 0.125 |

**The plate's pitch-link lug** (−7 row 4, +72 row 1). ⌖ Ø0.2 A B C, the ball 7.17 mm off the bore's middle.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/r_b_lug.png" width="720" alt="the plate's pitch-link lug: the lit bore, the far wall at left, the ball between them">

| stop | shift | tilt | total | first cut |
|---|---:|---:|---:|---:|
| −7 | 0.157 | 0 | **0.157** | 0.156 |
| +72 | 0.154 | 0 | **0.154** | 0.149 |

The far wall (left) makes it double shear, so the bore's own tilt is not used (part 5).

<details><summary>By hand: the lug, both stops</summary>

Inputs: `frames.json` (in-plane pair of the bound bore, faces 1385/1386) and the sweep's
∂pitch/∂`pitch_link.point_a`. The zone is a disk of radius 0.1 across the bore, so
worst = 0.1 × ‖(s · first, s · second)‖.

| | −7 | +72 |
|---|---:|---:|
| first | (−0.028638, −0.999590, 0) | same |
| second | (0, 0, −1) | same |
| s | (−0.042802, −0.237616, −1.555469) | (−0.028690, −0.398796, −1.489313) |
| s · first, s · second | 0.238744, 1.555469 | 0.399454, 1.489313 |
| **worst** | **0.157368** | **0.154195** |
| the code | 0.1573684277 | 0.1541951861 |
| first cut, 0.1 × \|s_z\| | 0.155547 | 0.148931 |

**Mine and the code's agree to every digit printed.** The first cut carried only the Z component.
</details>

**The pitch arm's link bore** (−7 row 5, +72 row 3). ⌖ Ø0.13 over two tabs 9.24 apart; the ball sits between them.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/r_b_arm_link_bore.png" width="720" alt="the pitch arm's two tabs lit, the ball between them on the axis">

| stop | shift | tilt | total | first cut |
|---|---:|---:|---:|---:|
| −7 | 0.102 | 0 | **0.102** | 0.102 |
| +72 | 0.100 | 0 | **0.100** | 0.100 |

**The tangential link mount's attachment bore** (+72 row 4). ⌖ Ø0.2 A B, the ball 5.68 off.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/r_b_mount_bore.png" width="720" alt="the mount's bore lit, the far cheek at left, the ball between">

| stop | shift | tilt | total | first cut |
|---|---:|---:|---:|---:|
| −7 | 0.031 | 0 | **0.031** | 0.017 |
| +72 | 0.049 | 0 | **0.049** | 0.024 |

Twice the first cut: the first cut took the disk's Z component alone.
Last night this row was 1.496 (all tilt over a 0.3 mm face); it is now a support's shift.

**The plate's tangential-link lug** (+72 row 5). ⌖ Ø0.2, the ball 9.15 off.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/r_b_tan_lug.png" width="720" alt="the plate's tangential-link lug: the lit bore, the far wall at left">

| stop | shift | tilt | total | first cut |
|---|---:|---:|---:|---:|
| −7 | 0.031 | 0 | **0.031** | 0.031 |
| +72 | 0.049 | 0 | **0.049** | 0.049 |

## 5. The two-support joints

From `LESSONS_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md`, measured on the meshes.

| shaft | the two supports | middles apart | reading | picture |
|---|---|---:|---|---|
| NAS8703 bolt in the pitch arm's tabs | two tabs, Ø4.826 | 9.24 | **two supports** (the head seat holds the tilt) | [01](shots/a_shaft_held_at_two_places_takes_its_axis_from_both/01_pitch_arm_link_bore_two_tabs.png) |
| NAS6403U11D bolt in the plate's pitch-link lug | Ø7.95 wall and Ø8.52 wall | 12.93 | **two supports: double shear** | below |
| NAS6403U14D bolt in the plate's tangential-link lug | Ø7.95 wall and Ø8.52 wall | 17.41 | **two supports: double shear** | below |
| the pitch arm on its two clocking bolts | two Ø6.35 holes | 66.81 | **two supports** (one axis in two pieces) | [04](shots/a_shaft_held_at_two_places_takes_its_axis_from_both/04_pitch_arm_clocking_holes_one_axis.png) |
| the piston body in the mount's two guide rings | two Ø50.77 grooves | 28.06 | **two supports**, waits on the second groove (0181) | [05](shots/a_shaft_held_at_two_places_takes_its_axis_from_both/05_gas_spring_mount_guide_rings.png) |
| the tangential link's mount-end screw | Ø4.83 bushing bore and a Ø9.0 cheek | ≈ 13 | **two supports** once framed; the screw has no mesh, the bushing bore no proposal | [06](shots/a_shaft_held_at_two_places_takes_its_axis_from_both/06_tan_link_mount_bore_and_far_hole.png) |
| the blade root on two bearings | the hub's two blade bores | **70.6** | **two supports** in the model since 12-03; not in the total (the hub chain) | [07](shots/a_shaft_held_at_two_places_takes_its_axis_from_both/07_hub_blade_root_two_bearing_bores.png), whose "≈ 50" the hub lesson corrected to 70.6 |

**Your question: is the plate's lug one side of a double-shear joint? Yes, both lugs.** Each section
cuts the bolt's axis: the Ø7.95 bore that carries the flanged bushing (orange), the Ø8.52 far wall
(blue), and the ball between them (red ring).

<img src="shots/a_shaft_held_at_two_places_takes_its_axis_from_both/02_plate_pitch_link_lug_two_walls.png" width="720" alt="section of the pitch-link lug: two walls, the ball between">

<img src="shots/a_shaft_held_at_two_places_takes_its_axis_from_both/03_plate_tan_link_lug_two_walls.png" width="720" alt="section of the tangential-link lug: two walls, the ball between">

So the lug's position row is the near support's shift (0.157, not last night's 0.425). The bolt's
clearance rows wait on the far walls' binding (2 rows, `unframed_support`).

## 6. Every row, side by side

Sorted by the −7 contribution. Degrees, worst case. "Frame" is where the feature's direction came
from. 18 terms, 11 held at zero, 25 not derived.

| # | Edge | Frame | Rule | Zone | −7 shift | −7 tilt | **−7** | first cut | +72 shift | +72 tilt | **+72** | first cut | Not derived because |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | piston cover flange to feather stop face | bound by Jeff | general profile | half the note's width 1: 0.5 | 0.8639 | 0.0000 | **0.8639** | 0.8639 | 0.0000 | 0.0000 | **0.0000** | none | |
| 2 | upper head seat face to step face | bound by Jeff | general profile | half the note's width 0.5: 0.25 | 0.4320 | 0.0000 | **0.4320** | 0.4320 | 0.0000 | 0.0000 | **0.0000** | none | |
| 3 | gas-spring mount base face to feather stop face | bound by Jeff | ± | ± 0.1 | 0.1728 | 0.0000 | **0.1728** | 0.1728 | 0.1249 | 0.0000 | **0.1249** | 0.1249 | |
| 4 | piston flange face (datum A) to pitch link flanged bushing bore | bound by Jeff | a support's shift | half of Ø 0.2: 0.1 | 0.1574 | 0.0000 | **0.1574** | 0.1555 | 0.1542 | 0.0000 | **0.1542** | 0.1489 | |
| 5 | blade root bore to pitch link bore | bound by Jeff | two supports | half of Ø 0.13: 0.065 at each piece | 0.1023 | 0.0000 | **0.1023** | 0.1023 | 0.1002 | 0.0000 | **0.1002** | 0.1002 | |
| 6 | feather stop face to upper head seat face | bound by Jeff | ± | ± 0.05 | 0.0864 | 0.0000 | **0.0864** | 0.0864 | 0.0000 | 0.0000 | **0.0000** | none | |
| 7 | lower bearing centre to upper bearing centre | bound by Jeff | link length | ± 0.03 | 0.0472 | 0.0000 | **0.0472** | 0.0472 | 0.0463 | 0.0000 | **0.0463** | 0.0463 | |
| 8 | feather stop face to lower head seat face | bound by Jeff | flatness | half the callout 0.05: 0.025 | 0.0432 | 0.0000 | **0.0432** | 0.0432 | 0.0312 | 0.0000 | **0.0312** | 0.0312 | |
| 9 | piston cover flange to end stop shoulder | bound by Jeff | ± | ± 0.02 | 0.0346 | 0.0000 | **0.0346** | 0.0346 | 0.0000 | 0.0000 | **0.0000** | none | |
| 10 | tangential link mount base face to attachment bore | bound by Jeff | a support's shift | half of Ø 0.2: 0.1 | 0.0311 | 0.0000 | **0.0311** | 0.0172 | 0.0487 | 0.0000 | **0.0487** | 0.0241 | |
| 11 | pilot boss to tangential link flanged bushing bore | bound by Jeff | a support's shift | half of Ø 0.2: 0.1 | 0.0309 | 0.0000 | **0.0309** | 0.0311 | 0.0485 | 0.0000 | **0.0485** | 0.0487 | |
| 12 | shank in bore (`pitch_arm_bolt_in_link_bore`) | from its mate | pin in bore | bore max 4.836 less pin min 4.801: 0.0354 | 0.0279 | 0.0000 | **0.0279** | none | 0.0273 | 0.0000 | **0.0273** | none | |
| 13 | blade root bore to pitch arm clocking holes | bound by Jeff | two supports | half of Ø 0.03: 0.015 at each piece | 0.0000 | 0.0257 | **0.0257** | none | 0.0000 | 0.0257 | **0.0257** | none | |
| 14 | shank in bore (`pitch_link_lower_inner_race_on_bolt`) | from its mate | pin in bore | bore max 4.826 less pin min 4.801: 0.0254 | 0.0200 | 0.0000 | **0.0200** | none | 0.0196 | 0.0000 | **0.0196** | none | |
| 15 | shank in bore (`pitch_link_upper_inner_race_on_bolt`) | bound by Jeff | pin in bore | bore max 4.826 less pin min 4.801: 0.0254 | 0.0200 | 0.0000 | **0.0200** | none | 0.0196 | 0.0000 | **0.0196** | none | |
| 16 | mount end bearing centre to plate end bearing centre | bound by Jeff | link length | ± 0.05 | 0.0155 | 0.0000 | **0.0155** | 0.0155 | 0.0243 | 0.0000 | **0.0243** | 0.0243 | |
| 17 | shank in bore (`tan_link_lower_inner_race_on_mount`) | from its mate | pin in bore | bore max 4.826 less pin min 4.788: 0.0381 | 0.0059 | 0.0000 | **0.0059** | none | 0.0093 | 0.0000 | **0.0093** | none | |
| 18 | shank in bore (`tan_link_upper_inner_race_on_bolt`) | from its mate | pin in bore | bore max 4.826 less pin min 4.801: 0.0254 | 0.0000 | 0.0041 | **0.0041** | none | 0.0000 | 0.0065 | **0.0065** | none | |
| 19 | pitch arm locating boss in blade root bore | bound by Jeff | pin in bore | bore max 64.06 less pin min 63.95: 0.111 | | | — | none | | | — | none | bound on another blade's mesh (0192) |
| 20 | clocking bolts' shanks in the blade root's clocking holes | from its mate | bolt pattern |  | | | — | none | | | — | none | the bolt pattern's radius is not read |
| 21 | flange to top face | bound by Jeff | ± | ± 0.1 | | | — | 0.1728 | | | — | 0.1249 | v1 row; v1 never attaches the body to the plate |
| 22 | shoulder to top face | bound by Jeff | ± | ± 0.05 | | | — | 0.0864 | | | — | 0.0624 | v1 row; v1 never attaches the body to the plate |
| 23 | shank at pitch link bore to shank at inner race | from its mate |  |  | | | — | none | | | — | none | straightness is a per-inch rate |
| 24 | shanks at blade root to shanks at pitch arm | from its mate |  |  | | | — | none | | | — | none | straightness is a per-inch rate |
| 25 | clocking bolts' shanks in the arm's clocking holes | bound by Jeff | bolt pattern |  | | | — | none | | | — | none | the bolt pattern's radius is not read |
| 26 | shank in bore (`pitch_link_bolt_in_flanged_bushing`) | bound by Jeff | a support's shift | half of bore max 4.864 less pin min 4.801: 0.0634: 0.0317 | | | — | none | | | — | none | the far lug wall is not bound |
| 27 | outer cylinder to bore (`pitch_link_flanged_bushing_wall`) | bound by Jeff |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 28 | bore to ball centre (`pitch_link_lower_inner_race_bore_to_ball`) | from its mate |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 29 | outer cylinder to lower bearing centre | bound by Jeff |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 30 | outer cylinder to upper bearing centre | bound by Jeff |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 31 | bushing bores on outer cylinder | bound by Jeff | slide |  | | | — | none | | | — | none | one ring groove bound (0181) |
| 32 | tangential link flanged bushing bore to flange underside | bound by Jeff | ±, position, squareness |  | | | — | none | | | — | none | the ± measures another feature |
| 33 | shank in bore (`tan_link_bolt_in_flanged_bushing`) | from its mate | a support's shift | half of bore max 4.864 less pin min 4.801: 0.0634: 0.0317 | | | — | none | | | — | none | the far lug wall is not bound |
| 34 | flange underside to flange-side face | bound by Jeff | ± | ± 0.065 | | | — | none | | | — | none | clamped by two faces, one moves |
| 35 | outer cylinder to bore (`tan_link_flanged_bushing_wall`) | bound by Jeff |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 36 | bore to ball centre (`tan_link_lower_inner_race_bore_to_ball`) | bound by Jeff |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 37 | outer cylinder to mount end bearing centre | bound by Jeff |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 38 | gas-spring mount base face to tangential link mount base face | bound by Jeff | ± |  | | | — | 0.1728 | | | — | 0.1249 | a ring with cut-outs: no footprint |
| 39 | shank in bore (`tan_link_mount_screw_in_sealed_bushing`) | no surface | pin in bore |  | | | — | none | | | — | none | its part has no mesh |
| 40 | shank at sealed bushing to shank at inner race | from its mate |  |  | | | — | none | | | — | none | straightness is a per-inch rate |
| 41 | outer cylinder to bore (`tan_link_mount_sealed_bushing_wall`) | no surface | a support's shift |  | | | — | none | | | — | none | its surface has no proposal |
| 42 | flange-side face to ball centre | from its mate |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 43 | outer cylinder to plate end bearing centre | bound by Jeff |  |  | | | — | 0.0000 | | | — | 0.0000 | you ruled it zero; read as no callout |
| 44 | outer cylinder in pitch link flanged bushing bore | bound by Jeff | press fit | held | 0.0000 | 0.0000 | **0.0000** | none | 0.0000 | 0.0000 | **0.0000** | none | |
| 45 | ball centre to lower bearing centre | from its mate | ball joint | the radial play's half-width 0 | 0.0000 | 0.0000 | **0.0000** | 0.0000 | 0.0000 | 0.0000 | **0.0000** | 0.0000 | |
| 46 | outer cylinder in pitch arm end bore | from its mate | press fit | held | 0.0000 | 0.0000 | **0.0000** | none | 0.0000 | 0.0000 | **0.0000** | none | |
| 47 | ball centre to upper bearing centre | from its mate | ball joint | the radial play's half-width 0 | 0.0000 | 0.0000 | **0.0000** | 0.0000 | 0.0000 | 0.0000 | **0.0000** | 0.0000 | |
| 48 | outer cylinder in pitch plate end bore | an agent's proposal | press fit | held | 0.0000 | 0.0000 | **0.0000** | none | 0.0000 | 0.0000 | **0.0000** | none | |
| 49 | outer cylinder in tangential link flanged bushing bore | bound by Jeff | press fit | held | 0.0000 | 0.0000 | **0.0000** | none | 0.0000 | 0.0000 | **0.0000** | none | |
| 50 | ball centre to mount end bearing centre | bound by Jeff | ball joint | the radial play's half-width 0 | 0.0000 | 0.0000 | **0.0000** | 0.0000 | 0.0000 | 0.0000 | **0.0000** | 0.0000 | |
| 51 | outer cylinder in mount end bore | bound by Jeff | press fit | held | 0.0000 | 0.0000 | **0.0000** | none | 0.0000 | 0.0000 | **0.0000** | none | |
| 52 | outer cylinder in attachment bore | from its mate | press fit | held | 0.0000 | 0.0000 | **0.0000** | none | 0.0000 | 0.0000 | **0.0000** | none | |
| 53 | ball centre to plate end bearing centre | from its mate | ball joint | the radial play's half-width 0 | 0.0000 | 0.0000 | **0.0000** | 0.0000 | 0.0000 | 0.0000 | **0.0000** | 0.0000 | |
| 54 | outer cylinder in plate end bore | bound by Jeff | press fit | held | 0.0000 | 0.0000 | **0.0000** | none | 0.0000 | 0.0000 | **0.0000** | none | |

**The 25 rows not derived, by reason:**

| reason | rows | what moves it |
|---|---:|---|
| you ruled it zero; read as "no callout" | 9 | a fix (filed) |
| a bolt's straightness is a per-inch rate, no band | 3 | a ruling on the rate, or leave out |
| the far lug wall is not bound | 2 | a proposal, then your click |
| the clocking bolts' rows ask for a pattern; the holes read as one cylinder | 2 | a fix (filed tonight) |
| no surface (the screw has no mesh; the sealed bushing's bore is not proposed) | 2 | a mesh; a proposal |
| a v1 piston-body row; v1 never attaches the body to the plate | 2 | move them to v2's faces |
| the boss is bound on another blade's mesh | 1 | your tick on 0192 |
| the ± measures another feature than the edge spans | 1 | a ruling |
| a race clamped by two faces, one moves | 1 | a rule |
| the slide has one ring groove bound | 1 | your tick on 0181 |
| a ring face with cut-outs has no footprint | 1 | a rule (question 3) |

## 7. The page

Served from this tree on port 8895 at 3840 × 2160, over the scratch data. No console errors.

**A row with a tilt and no first cut:** the clocking holes, 0.026 at both stops, all tilt over a 51 mm lever.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/t2_clocking_row.png" width="760" alt="the clocking-holes row: total 0.026, shift 0, tilt 0.026, first cut none">

**A two-support row:** the plate's pitch-link lug, the header above it.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/t1_lug_row.png" width="760" alt="the header with four incomplete checks; the lug row: 0.157 / 0.154, first cut 0.156 / 0.149">

**A stop row:** the general profile, 0.864 at −7, zero at +72, lever the ring's 27.392.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/t3_stop_row.png" width="760" alt="the general-profile row: 0.864 at -7, 0 at +72, lever 27.392 mm">

**The binding tree:** the filter reads All · Unbound 59 · Unchecked 14. Unchecked shows only the parts holding one.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/t4_tree_unchecked.png" width="420" alt="the tree with the Unchecked filter on: 14">

An agent's surface prints *unchecked* beside its name, with a ring; yours print nothing.

<img src="shots/the_walk_reads_the_composed_study_and_prints_the_scope/t5_tree_hub_unchecked.png" width="420" alt="the hub's six new surfaces, each marked unchecked">

**Noticed, not asked about:**

- The 3D pane was still blank 15 s after load on the end-stop model (the hub mesh is 360k triangles), as the hub lesson saw.
- Opening a part's twisty needs a second press: the tree moves its rows as the pointer arrives (filed 12-04).
- The clocking row's drawing crop opens on the sheet's border numbers.

## 8. Decisions taken tonight without you (each reversible)

| decision | lesson |
|---|---|
| **The composite position's lower segment bounds a bore's tilt only** (the strategy session's reading). On a support bore it is no zone at all. Yours to overrule. | strategy, 12-02 |
| The sensitivities build before the kinematic study, which composes from them. | composed |
| A zone's worst case enters the fold as one term; a gap's first-cut figure is folded the same way. | composed |
| "Bound by Jeff" means a person's event is behind the frame; "an agent's proposal" means only a standing proposal is. | composed |
| The lever printed is the longest arm to a joint moved, or the stop contact's radius. | composed |
| The contact is the last chain of the stop's stack that meets both bodies. | stops |
| The ring is the overlap's outer rim; a tie between shift and tilt reads as the shift. | stops |
| The slide holds 4 freedoms when it re-poses the plate. | stops |
| "Past first order" is a driver change over 0.5 mm. No composed row is past it. | stops |
| A far lug wall follows the near one's shift (215735-A positions it to the near bore). | two supports |
| A support's point is the middle of the first framed bore that carries it. | two supports |
| A clamped race reads its bolt midway between its two faces. | two supports |
| A pilot in a seat + pilot joint stays a disk even where its bore is in two pieces. | two supports |
| A part's holders are read toward the root; a clamp whose two faces move apart stops the row. | held by several |
| A ruled value is `assumed` with confidence `ruled`, between `inferred` and `untraced`. | rulings |
| Ruling 6 applied to every race of the three shapes (12 rows, not 7). | rulings |
| The two clocking bolts are one part; the 214936-002 bushing is a pin in bore. | rulings |
| The bearing parts sit beside the hub, not inside it; the inboard ball contact is a ruled zero clearance. | hub chain |
| Each ⌖ on a blade bore is two edges (along and across the hub's axis). | hub chain |
| Blade 1's features were proposed on its own meshes, including three you did not name. | hub chain |
| A high proposal stands until you answer; only the *unchecked* word shows on the tree. | high proposals |

## 9. Questions for you — only what night 3 depends on

1. **The hub chain:** compose it into the total now, with the two bearing sheets as named gaps,
   or wait for the sheets? I recommend now: it anchors both stops to the blade bores.
2. **The first cut:** keep it beside the composed total on the sheet you send, or show the
   features alone? Every derived row equals it or explains why not (part 6).
3. **A ring face with cut-outs** (the mount's base face, 0.173 / 0.125 in the first cut):
   bound its tilt by the points it actually has? That is the one rule left on that row.

**The seven rows out of scope.** Which, if any, do you want pulled in?

| # | Out | What pulling it in would cost |
|---|---|---|
| O1 | A datum's form error moving the datum frame | the datum-reference-frame solver; about two nights; moves the seat rows a little |
| O2 | MMC / LMC bonus | a night; a bonus widens every Ⓛ or Ⓜ zone, so today's figure for those rows is not their largest |
| O3 | Profile of a non-plane surface | nothing today; no row needs it |
| O4 | Temperature | a night in linkage for per-body expansion, plus each material's cited expansion rate |
| O5 | Deflection under the gas spring | a load case and a cited stiffness for each part; several nights |
| O6 | Monte Carlo | a night on the linear model, plus a distribution for each row |
| O7 | Any other page, map or binding feature | whatever you name |
