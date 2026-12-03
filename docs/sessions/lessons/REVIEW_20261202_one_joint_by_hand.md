# One joint by hand — the feature solver's first night, read on the merged tree (2026-12-02)

Walked on `integration` `674ede78`, which holds all seven of last night's
tolstack handoffs, plus linkage's `a_stop_is_re_solved_with_its_geometry_moved`.
That one is merged into linkage's `integration` (`64aa201`) but is not on
linkage's master yet. Every projection was rebuilt from this tree into a
scratch copy of the data. Port 8000 was not served or rebuilt.

**Your binding log** (`data/inbox/feature-identity/`, `sha256sum *` piped through `sha256sum`):

| | files | digest |
|---|---:|---|
| before the walk | 145 | `3406eae78720505861f39ac07db644d02d1acd0f6b4a3dff98ed5a3251d35f7c` |
| after the walk | 145 | `3406eae78720505861f39ac07db644d02d1acd0f6b4a3dff98ed5a3251d35f7c` |

## 1. This morning

- **You can check:** one joint worked by hand with the inputs printed (part 3), and the three binding-form fixes at 3840 × 2160 (part 7: all three hold).
- **The plate's link lug is still only proposed** (event 0128), so the code worked the mount bore instead. Part 3b works the lug as it would be once you accept it. That run used a scratch copy of your log, never your own.
- **Asked of you, binding:** 29 surfaces to accept and 1 that waits on a fix (`BIND_20261202_end_stop_surfaces.md`). Then **3 bindings to redo**: the 2 on that list, plus the mount bore, found tonight (part 6).
- **Asked of you, rulings:** the 7 rulings on `RULINGS_20261202_end_stop_values.md`. Three more already sit on your list (the NAS8703 sheet, the arm's five questions, the guide rings' tipping band).
- **The catch:** accepting all 29 makes 7 more rows into numbers, and only 2 of those are nonzero. Ten rows then stop in the solver itself (part 6). That is tomorrow night's work, not a click.

## 2. The scope ledger, measured tonight

The 2026-12-02 Status column below is also written into `docs/SCOPE_end_stop_feature_solver.md`.

| # | In scope | Status 2026-12-02 | Evidence |
|---|---|---|---|
| S1 | A frame for every bound feature: origin, direction, footprint or axial length, per occurrence | **built** | `frames.json`: 133 records for 115 features. Every bound record but one has a footprint or a length. The pitch arm's clocking holes are bound, but the fitter cannot read them (two coaxial holes). The mount bore and the lug bore were re-measured off the mesh tonight (part 3) and agree to 1e-8 mm. |
| S2 | A feature with no binding takes its frame from its mate, and says so | **built** | 9 of the study's 63 feature ends (10 of the 133 records) are framed from their mate. Each names the fit and the source (`frame source: mate`). |
| S3 | Freedoms by feature class | **built** | `tolerance_stack/feature_dof.py`: plane 3, axis 4, sphere 3. A hole pattern has 3: two shifts in its plane and its clocking (decision 1, part 8). Test `test_the_freedoms_by_class_are_the_handoffs`. |
| S4 | Callout to zone: ±, position, perpendicularity, parallelism, flatness, general profile | **built** | `zone_rules.py` reads all six. All 18 callout texts in the study were read, none unreadable (`REAL_CALLOUTS`). A position with no Ø (a centre plane) has no rule yet and is a gap. |
| S5 | Fit to zone: seat, pin in bore, press, spherical, fastener clocking, the plate's slide (tipping) | **built** | The rules exist. Tonight 4 press fits are `none`, and 4 pin-in-bore fits have their clearance (0.0634, 0.0254) and wait on a bound bolt. The slide has no diameters, so tipping is not formed. The 4 ball joints have no play to bound. |
| S6 | A compound joint gives each fit the freedoms it holds | **built** | Seat + pilot + pattern is reduced (decision 3 of the propagation). Five joints of the model are another shape: `ISSUE_20261202_five_joints_…`. |
| S7 | A deviation reaches every joint on its body through lever arms; a link resolves to its length | **checked** | Part 3: the code, my arithmetic and linkage's re-solve agree on the mount bore and the lug. 11 of 50 edges derived tonight. With every proposal accepted, 10 rows stop on loops or lengths: `ISSUE_20261202_with_every_proposal_accepted_…`. |
| S8 | The study composed from S1–S7 and the sweep | not started | Night 2's. Nothing composes the rows. Table 5 has no total. |
| S9 | Each stop a contact between two faces | first cut: axial chain only | Unchanged tonight. The three stop faces' rows derive 0 (they locate no joint), and the first cut carries them through the stops' axial chains. |
| S10 | The hub's chain from the blade bores to the tangential link mount | not started | Still a declared gap in the study file (`vpa_pitch_linkage_hub_to_feather_stop`'s note, 2026-10-29). |
| S11 | Every fit and callout cited or a named gap | **built**, in part | 13 of 16 clearance and press fits have both diameters cited, and 3 have one. The v2 study's valued rows are still 6 of 41. 7 rulings wait on you. |
| S12 | Every surface bound, proposed or framed from its mate | **built**, in part | Of the 63 ends: 20 bound, 9 mate, 34 none. 30 hold a proposal: 29 accepts plus the 1 that waits on a fix. Of the bound ends, 3 look wrong (part 6). |
| S13 | Checked two ways: hand cases, and linkage re-solving a moved geometry | **checked** | The three hand cases are pinned in `test_feature_dof.py` (part 4). linkage's `resolve` verb landed and was run tonight on 2 rows and 14 deviations (part 3). |
| S14 | On the page: a row opens to its translation and tilt parts | not started | No page reads `sensitivities.json` or `frames.json`. |

**Rows meant to move tonight that did not finish:**

- **S12:** 34 ends still have no frame. That is your click, and the proposals are written.
- **S11:** the study's own valued count did not move (6 of 41). The 29 diameters live on the model's nodes, and no loader carries them yet: `ISSUE_20261201_a_features_own_size_is_on_the_node_…`, high.

**Out of scope, unchanged:**

| # | Out | Status |
|---|---|---|
| O1 | A datum's own form error moving the datum frame | out. Datum order is read as letters only. |
| O2 | MMC / LMC bonus | out. The two LMC rows print "LMC modifier: the zone at its stated size". |
| O3 | Profile of a surface that is not a plane, cylinder or sphere | out. No study row needs it. |
| O4 | Temperature | out |
| O5 | Deflection under the gas spring | out |
| O6 | Monte Carlo | out |
| O7 | Any page, map or binding feature S12 and S14 do not need | out. The binding-form fixes (part 7) were S12's. |

## 3. One joint by hand — the mount bore (`tan_link_mount_height`)

The lug has no frame on the merged tree, so this is the edge the propagation
lesson worked: 215198-A sheet 2, DETAIL B, `Ø 12.290 ±0.010 with ⌖ Ø0.2 A B,
datum C, INDIVIDUALLY`. It is the bore that carries the tangential link's
mount-end ball. **Its binding is wrong** (below), so the number is right for
the face it was handed and wrong for the part. The arithmetic is still the
arithmetic.

<img src="shots/the_walk_works_one_joint_by_hand_and_prints_the_scope/3a_mount_bore_face_lit.png" width="960" alt="the mount bore's form on the merged page: bound round r 2.4150, suggested round r 6.1450 fits the mating pin">

The form lists the bound face as "round · r 2.4150 mm". Under Suggested it
offers "round · r 6.1450 mm · 2 segments, fits the mating pin". That is the
Ø 12.290 bore. The bound face is a sliver too small to see at this framing.

**a. The frame, from the bound face** (face 1569 of the 215175-001 mesh, placed by the identity). I recomputed it off the mesh's triangles with numpy, not with the repo's fitter:

| | from the mesh, tonight | `frames.json` |
|---|---|---|
| axis | (0.999430, 0.033757, −0.000002) | same to 1e-15 |
| radius | 2.41500 | 2.41500 |
| length along the axis | 0.30047 | 0.30047 |
| middle (origin) | (86.65919, 62.63190, 110.00000) | same to 1e-8 |
| calculator check | a half cylinder: π × 2.415 × 0.3005 = 2.2797 | the face's area in the mesh manifest: 2.2794 |

The in-plane pair: first = (0.033757, −0.999430, 0) (≈ −Y), and
second = direction × first = (−0.000002, 0, −1) (≈ −Z).

**b. The zone:** a tube, t = 0.2 over L = 0.30047. Each end of the axis stays within 0.1 of nominal. Freedoms: shift₁, shift₂, tilt₁, tilt₂.

**c. The lever arm:** the joint is linkage's `tan_link.point_a` (the mount-end
ball centre), on the base body, at (79.42809, 62.42991, 110.02686).
arm = joint − origin = **(−7.23110, −0.20199, 0.02686)**. The ball sits
7.2 mm off the bore's middle, along the bore.

**d. The sweep's sensitivities used** (run `vpa-pitch-p2-20261105-204957`,
`sensitivity.by_measure.blade_pitch`, parameters `tan_link.point_a[0..2]`,
degrees per mm). −7 is sweep point 0 (−6.9917°), and +72 is point 79
(+72.0006°):

| | s_x | s_y | s_z |
|---|---:|---:|---:|
| −7 | 0.006473 | −0.258349 | 0.172423 |
| +72 | 0.012438 | −0.423045 | −0.240509 |

**e. The arithmetic.** For a shift along e, g = s · e. For a tilt about e, g = s · (e × arm). With the tube's two ends p± = d ± (L/2)(tilt₂, −tilt₁), each limited to a disk of radius t/2, the worst case comes out as (t/4)(‖g_d + g_φ‖ + ‖g_d − g_φ‖), where g_φ = (2/L)(g_tilt₂, −g_tilt₁).

| | −7 | +72 |
|---|---:|---:|
| g_shift₁ = s · first | 0.258420 | 0.423224 |
| g_shift₂ = s · second | −0.172423 | 0.240509 |
| g_tilt₁ = s · (first × arm) | −1.247215 | 1.739842 |
| g_tilt₂ = s · (second × arm) | −1.869453 | −3.061594 |
| g_φ = (2/0.30047)(g_tilt₂, −g_tilt₁) | (−12.44335, 8.30165) | (−20.37842, −11.58064) |
| ‖g_d + g_φ‖, ‖g_d − g_φ‖ | 14.64776, 15.26908 | 22.95231, 23.92588 |
| **worst = (0.2/4)(sum), deg** | **1.495842** | **2.343910** |
| the shifts alone, (t/2)‖g_d‖ | 0.031066 | 0.048679 |
| the worst tilt, t/L | 0.666 rad | 0.666 rad |

**f. What the code printed** (`sensitivities.json` on the scratch rebuild): the same four gradients, worst 1.4958422581 / 2.3439096666, of which translation 0.0000 and tilt 1.4958 / 2.3439. It notes "the zone's worst tilt is 0.579 rad, past first order". **Mine and the code's agree to every digit printed.**

> **Review correction, 2026-12-02.** Not every digit: the code's 0.579 rad and
> this page's 0.666 rad (row "the worst tilt, t/L" above) disagree. Both are
> right about different things. The note takes the largest single tilt
> *component* of the worst deviation (`_first_order_notes` in
> `tolerance_stack/body_propagation.py`; at +72 that is tilt₂ = −0.5787), while
> 0.666 is the tilt's magnitude, √(0.3289² + 0.5787²). The worst cases agree
> exactly. Filed as an addendum to
> `ISSUE_20261202_eight_of_the_eleven_…_does_not_say_so.md`.

**g. What the first cut printed:** ±0.1 on `tan_link.point_a[2]` alone, 0.172423 × 0.1 = **0.017242 deg at −7** and 0.024051 at +72. That is the new solver's shift along second (≈ −Z) and nothing else. The across-axis shift along ≈ −Y has the larger sensitivity (0.258), and the first cut does not carry it.

**h. linkage's re-solve** (`python -m linkage.resolve`, linkage `integration` `64aa201`, reproduction of the published sweep exact). Each case moves the joint by the deviation:

| deviation | joint moves | stop | linear | re-solved | gap |
|---|---:|---|---:|---:|---:|
| the worst shift alone (0.1 along g_d) | 0.100 mm | −7 | 0.031066 | 0.030955 | 0.36% |
| | | +72 | 0.048679 | 0.048521 | 0.32% |
| the zone's worst deviation (the tilt) | 4.80 mm | −7 | 1.495842 | 1.243069 | 16.9% |
| | | +72 | 2.343910 | 1.993957 | 14.9% |

So the code's linear arithmetic is right. On this row the zone itself is past first order, because the bound face is 0.30 mm long. On the real Ø 12.290 bore the tilt is set by that bore's length, which no binding has measured yet.

## 3b. The plate's link lug, if you accept its proposal (`pitch_plate_link_flanged_bushing_height`)

This used a scratch copy of the log: event 0128's two faces (1385, 1386, the lug's r 3.975 bore) were turned into a `bound` event, and the rail's last five steps were rebuilt. Your log was not touched. 215735-A: `5X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B C over Ø0.1 A`.

<img src="shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/pitch_plate_link_flanged_bushing_bore.jpg" width="960" alt="the lug's proposed faces, orange, in the 215735-001 plate's wall">

(The proposal's own thumbnail: the faces lit orange in the plate's wall, right.)

| | from the mesh, tonight | `frames.json` (scratch) |
|---|---|---|
| radius | 3.97500 | 3.97500 |
| length | 3.26001 (the plate wall) | 3.26001 |
| calculator check | a full cylinder, 2π × 3.975 × 3.260 = 81.42 | mesh triangles 81.22 |
| placement of the plate (occurrence `214538-001.1`) | turned 5.36° about Z, down 23.334 | |
| origin, assembly | (77.80023, −16.93351, 79.66614) | same to 1e-8 |
| axis | (0.999590, −0.028638, 0.000000) | same |

- **The joint:** `pitch_link.point_a`, the plate-end ball centre. It is a plate-body point, so it is read off the sweep's geometry at (84.972, −17.139, 79.666), not off the −7 pose, which has the plate 64.466 up. arm = **(7.17177, −0.20549, −0.00014)**.
- **The in-plane pair:** first = (−0.028638, −0.999590, 0) and second = (0, 0, −1).

| | −7 | +72 |
|---|---:|---:|
| s = ∂pitch/∂`pitch_link.point_a` | (−0.042802, −0.237616, −1.555469) | (−0.028690, −0.398796, −1.489313) |
| g_shift₁, g_shift₂ | 0.238744, 1.555469 | 0.399454, 1.489313 |
| g_tilt₁, g_tilt₂ | −11.160052, 1.712920 | −10.685397, 2.865967 |
| g_φ = (2/3.26001)(g_tilt₂, −g_tilt₁) | (1.050869, 6.846644) | (1.758258, 6.555445) |
| ‖g_d + g_φ‖, ‖g_d − g_φ‖ | 8.500506, 5.353137 | 8.329097, 5.245193 |
| tube Ø0.2 alone, (0.2/4)(sum) — **the code's row** | **0.692682** | **0.678714** |
| the orientation zone Ø0.1 alone, (0.1/3.26001)‖g_tilt‖ | 0.346341 | 0.339357 |
| **both zones at once** (my optimisation; the code does not do this yet) | **0.425025** | **0.416455** |
| the shifts alone, (0.2/2)‖g_d‖ | 0.157368 | 0.154195 |
| **first cut:** ±0.1 on `pitch_link.point_a[2]` | **0.155547** | **0.148931** |
| linkage re-solve of the both-zones deviation (joint moves 0.270 mm) | 0.423087 (0.46%) | 0.417391 (0.22%) |

- **Mine and the code's agree to every digit** on both rows the code prints.
- **They differ on what the edge is worth.** The code prints the tube and the orientation zone as two rows and notes "the two bound one deviation, so they are not added". It never forms their intersection. The intersection is 0.4250. The issue's suggested stop-gap, "take the smaller", would give 0.3463, 19% low. Filed as an addendum to `ISSUE_20261201_feature_zones_leave_three_rules_to_the_next_link.md`.
- **The lug is past the code's first-order flag** (0.061 rad), yet re-solving agrees to 0.74% at the tube's worst. The flag measures the feature's tilt, while what breaks the linear answer is the joint's travel. Addendum on `ISSUE_20261202_eight_of_the_eleven_…`.
- **Against the first cut**, the lug is 2.7× at −7 (0.425 against 0.156). Almost all of the difference is the tilt over the 7.17 mm arm.

## 4. The three hand cases (`tests/test_feature_dof.py`, axis-aligned frame)

| case | set-up | arithmetic | answer |
|---|---|---|---|
| a face tilting about its long and its short direction | a face 20 long (x) by 10 wide (y), located ±0.1 along z; a point 50 above its middle | tilt about x rocks the face across its 10: the edges at y = ±5 reach 0.1 at 0.1/5 = 0.02 rad, which swings the point 50 × 0.02 = **1.0** along y. Tilt about y rocks it across its 20: 0.1/10 = 0.01 rad, giving 50 × 0.01 = **0.5** along x. A shift alone moves the point 0.1 along z. | 1.0 and 0.5: the short side tilts twice as far |
| a short bore | a bore 8 long on z, a Ø0.2 position; a point on the axis 30 from its middle | the worst line runs from −0.1 at z = −4 to +0.1 at z = +4: slope 0.2/8 = 0.025, so at z = 30 it is 0.1 + 26 × 0.025 = **0.75**. In the closed form, g_d = (1, 0), g_φ = (2/8)(30, 0) = (7.5, 0), and (0.2/4)(8.5 + 6.5) = 0.75. | 0.75, seven times the bore's own 0.1 |
| a long bore | the same with L = 40 | slope 0.2/40 = 0.005, so 0.1 + 10 × 0.005 = **0.15**. Closed form: g_φ = (1.5, 0), and (0.2/4)(2.5 + 0.5) = 0.15. | 0.15: five times the length, a fifth of the error |

The tube closed form is the one in part 3e. With p± the ends' displacements, d = (p₊ + p₋)/2 and (tilt₂, −tilt₁) = (p₊ − p₋)/L. The objective then splits into p₊ · (g_d + g_φ)/2 + p₋ · (g_d − g_φ)/2, and each p is limited to t/2. I re-derived it tonight and it agrees with the module.

## 5. Every edge, side by side (merged tree; degrees of blade pitch, worst case)

T is translation and tilt is tilt, each the part of the worst deviation's
pitch carried by those freedoms. They are not separate worst cases. The first
cut is the 2026-10-16 study's row. Where its contribution is "gap", the first
cut has the row and no band. No total: the study is composed tomorrow. Where
an edge has two zones, the larger is shown (only the lug has two, and it is a
gap tonight).

- **Rows 5–7** derive 0 here because a stop face locates no joint. The first cut's number on those rows is the stop's position, carried through the axial chain. That is S9's job, tomorrow.
- **Row 1** is the wrong binding from part 3.
- **Row 2's** footprint is the bounding rectangle of the mount's base face (256.2 × 246.2). The face is a ring, so it tilts more than that rectangle says (zone-rules question 7).

| # | Edge | Frame | Rule | Zone | −7 T | −7 tilt | **−7** | +72 T | +72 tilt | **+72** | First cut −7 / +72 | Gap |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 1 | tangential link mount base face to attachment bore (`tan_link_mount_height`) | bound | position | tube Ø0.2 over 0.3 | 0 | 1.4958 | **1.4958** | 0 | 2.3439 | **2.3439** | 0.0172 / 0.0241 |  |
| 2 | gas-spring mount base face to tangential link mount base face (`tan_link_mount_overall_height`) | bound | plus_minus | slab ±0.1 rect 256.2 × 246.2 | 0 | 0.1189 | **0.1189** | 0 | 0.0888 | **0.0888** | 0.1728 / 0.1249 |  |
| 3 | lower bearing centre to upper bearing centre (`pitch_link_length`) | bound | link_length | band ±0.03 along the line | 0.0472 | 0 | **0.0472** | 0.0463 | 0 | **0.0463** | 0.0472 / 0.0463 |  |
| 4 | mount end bearing centre to plate end bearing centre (`tan_link_length`) | bound | link_length | band ±0.05 along the line | 0.0155 | 0 | **0.0155** | 0.0243 | 0 | **0.0243** | 0.0155 / 0.0243 |  |
| 5 | gas-spring mount base face to feather stop face (`gas_spring_mount_datum_a_to_end_stop`) | bound | plus_minus | slab ±0.1 round R 28.48 | 0 | 0 | **0** | 0 | 0 | **0** | 0.1728 / 0.1249 |  |
| 6 | piston cover flange to feather stop face (`gas_spring_mount_flange_to_end_stop`) | bound | general_profile | slab ±0.5 round R 28.48 | 0 | 0 | **0** | 0 | 0 | **0** | 0.8639 / — |  |
| 7 | piston cover flange to end stop shoulder (`piston_cover_flange_to_end_stop`) | bound | plus_minus | slab ±0.02 round R 27.49 | 0 | 0 | **0** | 0 | 0 | **0** | 0.0346 / — |  |
| 8 | outer cylinder in pitch arm end bore (`pitch_link_lower_outer_race_press_fit`) | mate | press_fit | none (held) | 0 | 0 | **0** | 0 | 0 | **0** | gap / gap |  |
| 9 | outer cylinder in mount end bore (`tan_link_lower_outer_race_press_fit`) | bound | press_fit | none (held) | 0 | 0 | **0** | 0 | 0 | **0** | gap / gap |  |
| 10 | outer cylinder in attachment bore (`tan_link_mount_sealed_bushing_press_fit`) | mate | press_fit | none (held) | 0 | 0 | **0** | 0 | 0 | **0** | gap / gap |  |
| 11 | outer cylinder in plate end bore (`tan_link_upper_outer_race_press_fit`) | bound | press_fit | none (held) | 0 | 0 | **0** | 0 | 0 | **0** | gap / gap |  |
| 12 | pitch arm locating boss in blade root bore (`blade_root_boss_in_pitch_arm_bore`) | none | pin_in_bore |  |  |  |  |  |  |  | gap / gap | a diameter is not cited (boss has no size, ruling 1) |
| 13 | flange to top face (`piston_body_flange_to_top`) | none | plus_minus |  |  |  |  |  |  |  | 0.1728 / 0.1249 | surface not bound yet |
| 14 | shoulder to top face (`piston_body_shoulder_to_top`) | none | plus_minus |  |  |  |  |  |  |  | 0.0864 / 0.0624 | surface not bound yet |
| 15 | feather stop face to lower head seat face (`piston_head_lower_face_flatness`) | none | flatness |  |  |  |  |  |  |  | 0.0432 / 0.0312 | surface not bound yet |
| 16 | feather stop face to upper head seat face (`piston_head_lower_thickness`) | none | plus_minus |  |  |  |  |  |  |  | 0.0864 / — | surface not bound yet |
| 17 | upper head seat face to step face (`piston_head_upper_thickness`) | none | general_profile |  |  |  |  |  |  |  | 0.4320 / — | surface not bound yet |
| 18 | shank in bore (`pitch_arm_bolt_in_link_bore`) | none | pin_in_bore |  |  |  |  |  |  |  | gap / gap | a diameter is not cited (NAS8703 sheet missing) |
| 19 | shank at pitch link bore to shank at inner race (`pitch_arm_bolt_shank_link_bore_to_race`) | none |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 20 | blade root bore to pitch arm clocking holes (`pitch_arm_bore_to_clocking_holes`) | none | position |  |  |  |  |  |  |  | gap / gap | bound, but the faces read as no one shape (two coaxial holes) |
| 21 | blade root bore to pitch link bore (`pitch_arm_bore_to_link_bore`) | none | position |  |  |  |  |  |  |  | 0.1023 / 0.1002 | surface not bound yet |
| 22 | clocking holes on the blade root's (`pitch_arm_clocking_fastener_clearance`) | none | fastener_pattern |  |  |  |  |  |  |  | gap / gap | nothing modelled through the two holes |
| 23 | shank in bore (`pitch_link_bolt_in_flanged_bushing`) | none | pin_in_bore |  |  |  |  |  |  |  | gap / gap | surface not bound yet |
| 24 | outer cylinder in pitch link flanged bushing bore (`pitch_link_flanged_bushing_press_fit`) | none | press_fit |  |  |  |  |  |  |  | gap / gap | surface not bound yet |
| 25 | outer cylinder to bore (`pitch_link_flanged_bushing_wall`) | none |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 26 | ball centre to lower bearing centre (`pitch_link_lower_ball_joint`) | mate | spherical |  |  |  |  |  |  |  | gap / gap | the bearing prints no radial play (ruling 5) |
| 27 | bore to ball centre (`pitch_link_lower_inner_race_bore_to_ball`) | mate |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 28 | shank in bore (`pitch_link_lower_inner_race_on_bolt`) | none | pin_in_bore |  |  |  |  |  |  |  | gap / gap | a diameter is not cited (NAS8703 sheet missing) |
| 29 | outer cylinder to lower bearing centre (`pitch_link_lower_outer_race_od_to_centre`) | bound |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 30 | ball centre to upper bearing centre (`pitch_link_upper_ball_joint`) | mate | spherical |  |  |  |  |  |  |  | gap / gap | the bearing prints no radial play (ruling 5) |
| 31 | shank in bore (`pitch_link_upper_inner_race_on_bolt`) | none | pin_in_bore |  |  |  |  |  |  |  | gap / gap | surface not bound yet |
| 32 | outer cylinder to upper bearing centre (`pitch_link_upper_outer_race_od_to_centre`) | bound |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 33 | outer cylinder in pitch plate end bore (`pitch_link_upper_outer_race_press_fit`) | none | press_fit |  |  |  |  |  |  |  | gap / gap | surface not bound yet |
| 34 | piston flange face (datum A) to pitch link flanged bushing bore (`pitch_plate_link_flanged_bushing_height`) | none | position |  |  |  |  |  |  |  | 0.1555 / 0.1489 | surface not bound yet |
| 35 | bushing bores on outer cylinder (`pitch_plate_slide_bushings_to_piston_body`) | bound | cylindrical_slide |  |  |  |  |  |  |  | gap / gap | a diameter is not cited (neither ring nor body) |
| 36 | tangential link flanged bushing bore to flange underside (`pitch_plate_tan_link_flanged_bushing_bore_to_seat`) | none | plus_minus |  |  |  |  |  |  |  | gap / gap | the ± is the ear's width, not this edge |
| 37 | pilot boss to tangential link flanged bushing bore (`pitch_plate_tan_link_flanged_bushing_radius`) | none | position |  |  |  |  |  |  |  | 0.0311 / 0.0487 | surface not bound yet |
| 38 | shank in bore (`tan_link_bolt_in_flanged_bushing`) | none | pin_in_bore |  |  |  |  |  |  |  | gap / gap | not bound: the part has no mesh |
| 39 | flange underside to flange-side face (`tan_link_flanged_bushing_flange_thickness`) | none | plus_minus |  |  |  |  |  |  |  | gap / gap | surface not bound yet |
| 40 | outer cylinder in tangential link flanged bushing bore (`tan_link_flanged_bushing_press_fit`) | none | press_fit |  |  |  |  |  |  |  | gap / gap | surface not bound yet |
| 41 | outer cylinder to bore (`tan_link_flanged_bushing_wall`) | none |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 42 | ball centre to mount end bearing centre (`tan_link_lower_ball_joint`) | bound | spherical |  |  |  |  |  |  |  | gap / gap | the bearing prints no radial play (ruling 5) |
| 43 | bore to ball centre (`tan_link_lower_inner_race_bore_to_ball`) | bound |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 44 | sealed bushing bore to bore (`tan_link_lower_inner_race_on_mount`) | bound | pin_in_bore |  |  |  |  |  |  |  | gap / gap | nothing modelled through the two holes (ruling 2) |
| 45 | outer cylinder to mount end bearing centre (`tan_link_lower_outer_race_od_to_centre`) | bound |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 46 | outer cylinder to bore (`tan_link_mount_sealed_bushing_wall`) | mate | position |  |  |  |  |  |  |  | gap / gap | framed from its mate, so no length |
| 47 | ball centre to plate end bearing centre (`tan_link_upper_ball_joint`) | mate | spherical |  |  |  |  |  |  |  | gap / gap | the bearing prints no radial play (ruling 5) |
| 48 | flange-side face to ball centre (`tan_link_upper_inner_race_face_to_ball`) | mate |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |
| 49 | shank in bore (`tan_link_upper_inner_race_on_bolt`) | none | pin_in_bore |  |  |  |  |  |  |  | gap / gap | not bound: the part has no mesh |
| 50 | outer cylinder to plate end bearing centre (`tan_link_upper_outer_race_od_to_centre`) | bound |  |  |  |  |  |  |  |  | gap / gap | the model gives this edge no band |

**The 50 rows by outcome:**

| outcome | rows |
|---|---:|
| derived | 11 |
| … of which nonzero | 4 |
| gap | 39 |

**The 39 gaps by reason:**

| reason | rows |
|---|---:|
| surface not bound | 17 |
| no band in the model | 10 |
| a diameter not cited | 4 |
| no play | 4 |
| no pin | 2 |
| framed from its mate, no length | 1 |
| the ± spans another feature | 1 |

## 6. What is left to bind and to rule on, and what each unblocks

**Binding** (`BIND_20261202_end_stop_surfaces.md`): 30 surfaces, 29 to accept and 1 that waits on a fix. **Bindings to redo:** 3.

| what                                                                             | count | rows of table 5 it touches                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| -------------------------------------------------------------------------------- | ----: | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| accept the 29                                                                    |    29 | The 17 "surface not bound" rows all get a frame. Measured on a scratch copy with every proposal accepted: **7 derive** — the lug (0.6927 / 0.6787, or 0.4250 / 0.4165 for both zones) and the tangential link's lug radius (0.1735 / 0.2724), plus 5 that are zero by construction (3 press fits, the lower head's flatness, the upper head's thickness). **10 stop** in the solver: 5 on a part held by several, 2 on a feature that holds its own part, 3 on a pin with no length. Filed: `ISSUE_20261202_with_every_proposal_accepted_ten_of_the_seventeen_unframed_edges_still_stop_in_the_propagation.md` (high, for night 2). |
| wait on a fix: the pitch arm's clocking holes                                    |     1 | `pitch_arm_bore_to_clocking_holes` (`ISSUE_20261201_the_pitch_arms_clocking_holes_…`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| redo: the mount bore, bound to r 2.415 (should be the r 6.145 the form suggests) |     1 | row 1, the study's largest derived row tonight. **Not on the BIND list.** Addendum on `ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| redo: 0115, the pitch link's arm-end race bore, bound to the eye's outside       |     1 | `pitch_link_lower_outer_race_press_fit` (row 8: a press fit, so 0 either way). The radius matters once S8 reads sizes.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| redo: 0112, the mount-end inner race bore, bound to the outer race's OD          |     1 | `tan_link_lower_inner_race_on_mount`, `tan_link_lower_inner_race_bore_to_ball`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

**Rulings** (`RULINGS_20261202_end_stop_values.md`): 7, plus 3 already on your list.

| ruling | rows |
|---|---|
| 1. the blade root's boss has no size | `blade_root_boss_in_pitch_arm_bore` |
| 2. the tangential link's mount end has no pin (the NAS1153E14D screw) | `tan_link_lower_inner_race_on_mount` |
| 3. a swaged race is a press fit | the 4 outer race press fits: rows 8, 9 and 11 are held tonight and the ruling confirms them; the pitch link's upper race waits on its binding |
| 4. the plate's flanged bushings: press fit or the bands' clearance | `pitch_link_flanged_bushing_press_fit`, `tan_link_flanged_bushing_press_fit` |
| 5. the bearings print no radial play | the 4 `*_ball_joint` rows |
| 6. where a race's ball centre is | 7 of the 10 "no band" rows |
| 7. a flanged bushing's wall | the other 2 walls |
| already listed: the NAS8703 sheet | `pitch_arm_bolt_in_link_bore`, `pitch_link_lower_inner_race_on_bolt`, `pitch_arm_bolt_shank_link_bore_to_race` (the 10th "no band" row) |
| already listed: the arm's five questions | `pitch_arm_clocking_fastener_clearance` |
| already listed: the guide rings' tipping band | `pitch_plate_slide_bushings_to_piston_body` |

## 7. The three binding-form fixes, on the merged page at 3840 × 2160

Served from this tree on a spare port (8893), with the scratch data and a fresh browser context. Every number below was read off the page.

| fix | tried | result | shot |
|---|---|---|---|
| the bar, with the tree showing and with a form open | **form open:** opened the mount base face's form, then dragged the bar 240 px. **Tree showing:** after the X, dragged the bar −60 px, then opened another form. | Form open: the form went 300 → 420 halfway → 540, and the tree stayed 300 behind it. After the X the tree was back at 300. Tree showing: the tree went to 260 (its floor; 300 − 60 clamps there). The next form opened at 540, its own remembered width. No page errors. | `7a_2_form_dragged_240.png` |
| open a form and watch the camera | orbited, read the camera, opened the mount bore's form, orbited again inside it, pressed the X | The camera was at (−416.5, −412.68, 414.33) → (−5.37, 0, 130.43) before and identical after the form opened. The orbit made in the form, to (−135.29, −528.42, 482.31), was still there after the X. Run twice, the same both times. | `7b_2_form_open.png` (the form open, the view as it was) |
| hover a face of a part used more than once | v1, the pitch arm (drawn once per blade), *Frame the part being bound* on, form open on the arm's root seat, pointer on the arm | 5 occurrences drawn, **1 lit**: occurrence 2, the one the pointer's ray hit. Every bound mark on a part drawn more than once covered all of its occurrences (each count equal to the part's drawn count), as designed. | `7c_1_hover_one_pitch_arm_lit.png` (one yellow ring) |

**Noticed, not asked about:**

- Every shot shows "folder needed" at the top right. The fresh context had no folder grant, and nothing tonight wrote.
- The mount bore's form is how I found its wrong binding (part 3).

## 8. Decisions taken last night without you (each reversible)

| # | decision | where it is printed | lesson |
|---:|---|---|---|
| 1 | A hole pattern's freedoms are its two shifts in its plane and its clocking. Its shift along the axis and its tilts belong to the seat it is drilled into, so a compound joint does not count the seat's tilt twice. | the zone's freedoms | freedoms and zones |
| 2 | Flatness on a seat is a normal shift of half its value, with no tilt (the scope's own decision). | `piston_head_lower_face_flatness`'s note | zone rules |
| 3 | Each body's root: the base at the hub spindle bore (the frame the pitch measure is fixed in), the blade at its root bearing bore, the plate at its spindle bore (shown not to matter). A link's root is its `point_a` centre. | `sensitivities.json` `roots` | propagation |
| 4 | Every closed form is the suggested one. The one convention: tilt₁ (about first) divides by the half-extent along *second*. | `feature_dof.py` | freedoms and zones |
| 5 | A direction delta goes to linkage as a rigid rotation of every direction vector on that side of the joint (Δ = R(θ)v − v), never as a change of length. | linkage's resolve lesson | linkage re-solve |
| 6 | A composite position's lower segment (`over Ø0.1 A`) orients and places nothing: tilt only. | the lug's second row | zone rules, Q1 |
| 7 | A face that is not round uses its bounding rectangle as its footprint. | row 2's zone | zone rules, Q7 |
| 8 | A press fit whose bands could clear (by 0.013–0.020) is still held, with the clearance printed. | the press fits' notes | zone rules, Q5; ruling 3/4 |
| 9 | A link's length takes the edge's own band, not the position callout in its text. | `tan_link_length` | zone rules, Q8 |
| 10 | Where the root is ambiguous, the end farther from the root is the one that moves. A held fit moves nothing. The stop stacks' v1 edges propagate in v2's graph. | the row notes | propagation, decisions 2, 4, 5 |
| 11 | "Past first order" is flagged at 0.01 rad of feature tilt. Tonight's re-solve says joint travel is the better measure (part 3b). | the row notes | propagation, decision 7 |
| 12 | A frame's origin is the feature's middle. A face counts as round when its rim has no gap wider than 20°. | `frames.json` | frames |
| 13 | A proposal names the whole feature: every face, read as one surface or one pattern. | the proposer | proposals |
| 14 | The tree and the form keep separate widths. *Frame the part being bound* is off by default. | Display settings | binding form |

(The feature-size field on the model's nodes was your call in-session, so it is not listed.)

## 9. Questions for you — only the ones tomorrow night's staging depends on

1. **The composite position on the plate's lugs** (`⌖ Ø0.2 A B C over Ø0.1 A`): is the lower segment a tilt-only zone on each bore (tonight's reading, which gives the lug 0.4250 at −7), or a second, tighter tube about the pattern? Night 2 composes the lug row from whichever it is.
2. **A bushing pressed into the plate and clamped by its bolt** (the 5 loops in part 6): may the solver treat the press as what holds the bushing, so that the clamp adds no freedom of its own? That one rule, plus taking a bolt's engaged length from its bore, turns 8 of the 10 stuck rows into numbers.
3. **The first cut**: keep printing it beside the solver through night 2 (the plan), or retire it as soon as the composed row exists? Table 5 shows it understates both lug rows by leaving out the across-axis shift and the tilt.
