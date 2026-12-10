# The closing study: night 3 of the feature solver, read on the merged tree (2026-12-10)

Walked on `integration` `076158ec`. All eight of tonight's handoffs are merged there. **None is on
trunk yet**, so the page at 127.0.0.1:8000 still shows night 2. Every number below was read
tonight from projections rebuilt from this tree into a scratch copy of the data. Port 8000 was
not served or rebuilt.

| night 3 handoff | on integration | on trunk |
|---|---|---|
| the last surfaces are proposed and the clocking holes read as one bore | yes | no |
| four rules derive the rows that wait on no one | yes | no |
| the piston body is held in the end-stop model | yes | no |
| the hub chain enters the total with its two sheets as named gaps | yes | no |
| the page counts what the features leave open | yes | no |
| the study prints as one sheet | yes | no |
| the same faces on another mesh are not a correction | yes | no |
| a suggestion opens on its own view | yes | no |

**Your binding log** (`data/inbox/feature-identity/`, `sha256sum *` piped through `sha256sum`). It
includes your two events of 12-09: 0201 (both ring grooves) and 0210 (blade 1's inboard race).

| | files | digest |
|---|---:|---|
| before the walk | 211 | `77156d9c8da8a7b510d856b5cac9e69def2e6498abebb48e2e2eea27fe9739ea` |
| after the walk | 211 | `77156d9c8da8a7b510d856b5cac9e69def2e6498abebb48e2e2eea27fe9739ea` |

**Tiers:** the default tier and both fast node tiers ran on this branch; the lesson records them.
The whole browser tier and the witness gate are the review's. No result of theirs is cited here.

## 1. The answer

Degrees of blade pitch, S461-261, worst case / RSS.

| stop | requirement | tonight | 2026-12-09, before the chain | worst case | RSS | open rows |
|---|---|---:|---:|---|---|---:|
| +72 feather (nominal +72.001) | at least +70 | **±1.300 / ±0.358** | ±0.686 / ±0.245 | **meets by 0.701** (was 1.314) | meets by 1.643 | **20** (was 16) |
| −7 low (nominal −6.992) | at most −5 | **±2.817 / ±1.059** | ±2.121 / ±1.008 | **misses by 0.825** (was 0.129) | meets by 0.933 | **20** (was 16) |

- **The miss grew because rows closed.** Every row that closed added its own figure. At −7 the 11
  closed rows add 0.674 and the hub chain's one term adds 0.022: 2.121 + 0.696 = 2.817.
- **4 more open rows**: 11 of the 16 closed, and the hub chain arrived as 18 rows, 15 of them open.
- The first cut, with the hub chain now folded in, is ±2.866 at −7 (misses by 0.874) and ±1.173 at
  +72. The study and the first cut now agree on the verdict at both stops.

## 2. What is left, and whose it is

**Your tick: nothing that moves a number.** The page counts 0 of the 20 open rows as waiting on you.
Both of 12-09's asks are done: your 0201 ticked the ring grooves, and on the boss your own binding
stands (the same four faces on blade 1's mesh, now read as one). Two answers from 12-03 remain on
the list. Neither moves a row:

| what | why it is still there | open |
|---|---|---|
| tangential link mount bore: your 0179 (the bushing's Ø4.830) or 0180 (the Ø12.290 it is pressed into) | the bushing's own bore stands on 0206, so the row is the same either way | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_mount_bore&pane=1) |
| blade 1's clocking holes: 0193 (one fitting alone) | 0209 (your twelve faces on blade 1's mesh) now stands without you; reject 0193 | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_clocking_holes&pane=1) |

**A drawing: 2 rows, and 1 of them is miscounted.**

| row | waits on |
|---|---|
| hub: locating boss to blade 1's root bearing bore | 212966-006 places the boss from none of its datums. It needs 212966-007 or a ruling. |
| outboard bearing: outer ring to inner ring bore | **not a drawing.** MS27642G is in, and you ruled it equal on 12-09. The row needs a rule for a ruled band. Filed tonight: the page groups it wrong. |

**Being built: 18 rows.** 5 are from the 16, and 13 are the hub chain's (part 4).

| row (from the 16) | why it is open | shortest path |
|---|---|---|
| the slide: bushing bores on the piston body | both grooves bound (your 0201). Its zone tilts the stop contact, and that case has no closed form. | a contact case for a two-point axis (filed tonight, for strategy) |
| pitch arm locating boss in blade root bore | the boss is how the blade root itself is held. The deviation would move its own part. | a rule (filed 12-09) |
| clocking bolts: shanks at root to shanks at arm | both places are in pieces, so it cannot tell which shank pairs with which | pair the pieces (filed 12-09) |
| clocking bolts' shanks in the blade root's holes | the clearance is in a part nearer the root, so it makes a loop the propagation does not resolve | strategy (filed 12-09) |
| tangential lug bore to its seat (⊥ 0.05 F) | the seat is a rectangle with rounded corners, off by 2.06% against the 2% allowed | a footprint rule (filed 12-09) |

## 3. The 16 rows open on 2026-12-09

Contribution in degrees, worst case, −7 / +72. **11 closed, 5 open.**

| # | row | 12-09 | tonight | −7 | +72 | first cut |
|---:|---|---|---|---:|---:|---|
| 1 | piston body flange face to top face (113.67 ±0.1) | no path | **closed** | 0.2491 | 0.1804 | 0.1728 / 0.1249 |
| 2 | tangential link mount overall height (79.00 ±0.1) | no footprint | **closed** | 0.1555 | 0.1489 | 0.1728 / 0.1249 |
| 3 | piston body shoulder to top face (±0.05) | no path | **closed** | 0.1246 | 0.0902 | 0.0864 / 0.0624 |
| 4 | pitch arm bolt: straightness, link bore to race | no band | **closed** | 0.0357 | 0.0350 | none |
| 5 | clocking bolts in the arm's holes | loop | **closed** (12-08) | 0.0304 | 0.0304 | none |
| 6 | pitch link lug bolt in the flanged bushing | far wall unbound | **closed** | 0.0270 | 0.0265 | none |
| 7 | tangential flanged bushing flange thickness (±0.065) | clamped two ways | **closed** | 0.0202 | 0.0316 | none |
| 8 | mount-end screw: straightness, sealed bushing to race | no band | **closed** | 0.0177 | 0.0277 | none |
| 9 | tangential lug bolt in the flanged bushing | far wall unbound | **closed** | 0.0082 | 0.0128 | none |
| 10 | mount-end screw in the sealed bushing | no surface | **closed** | 0.0038 | 0.0059 | none |
| 11 | sealed bushing wall | no surface | **closed** | 0.0020 | 0.0031 | none |
| 12 | the slide | one groove | open | — | — | the contact (part 2) |
| 13 | locating boss in blade root bore | other blade's mesh | open | — | — | held by itself |
| 14 | clocking shanks, root to arm | no band | open | — | — | shanks in pieces |
| 15 | clocking bolts in the root's holes | no pattern radius | open | — | — | loop |
| 16 | tangential lug bore to seat | measures another feature | open | — | — | rounded corners |

Rows 1 and 3 are one face. Row 1 gets its own id on v2 (`piston_body_flange_seat_to_top`). Both run
1.44 × the first cut. The first cut moved the face; tonight's row tilts it, and the 19 mm top face
tilts further than the 27.4 mm ring it pushes. This errs high: the sheet's ∥ 0.05 A is carried by
no edge (filed 12-09).

**Rows 1 and 3: the piston body's top face** and the −7 contact ring it tilts.

<img src="shots/the_walk_reads_the_closing_study/r01_piston_top_face.png" width="720" alt="the piston body, its top face lit, the -7 contact ring above it with its radius">

<details><summary>Redone by hand: row 1, both stops</summary>

Inputs: the sweep `vpa-pitch-p2-20261105-204957` (∂pitch/∂actuator travel at the stop point),
the top face's footprint from `frames.json`, and the stop contact's ring radius. The ±0.1 band is a
slab. Its worst case is the larger of moving the face (shift) and tilting it across its footprint
(tilt).

| | −7 (point 0, −6.9917°) | +72 (point 79, +72.0006°) |
|---|---:|---:|
| k, deg per mm | −1.727892 | −1.248804 |
| footprint radius | 19.0000 | 19.0000 |
| ring radius R | 27.3920 | 27.4420 |
| shift alone, 0.1 × \|k\| | 0.172789 | 0.124880 |
| tilt alone, (0.1 / 19.000) × R × \|k\| | **0.249108** | **0.180367** |
| the code | 0.2491075048 | 0.1803667210 |

**Mine and the code's agree to every digit printed.** The shift alone is the first cut.
</details>

**Row 2: the tangential link mount's base face**, a ring with cut-outs, read round at its smallest reach.

<img src="shots/the_walk_reads_the_closing_study/r03_mount_base_face.png" width="720" alt="the tangential link mount, its base face lit in four lands, levers to the joints it carries">

<details><summary>Arithmetic: row 2</summary>

All shift: the ±0.1 moves the mount, and everything it carries, along the axis. Its tilt part
is 0. 0.155547 at −7, 0.148931 at +72. The first cut carried the band as
actuator travel, 0.1 × |k| = 0.1728 / 0.1249.
</details>

**Row 4: the pitch arm bolt's straightness.** The shank takes its axis from the race bore, so the
picture lights the bore. The ball sits on it, so there is no lever arm.

<img src="shots/the_walk_reads_the_closing_study/r04_arm_bolt_straightness.png" width="560" alt="the pitch link lower race, its bore lit, the ball centre on the axis">

<details><summary>Arithmetic: row 4</summary>

NAS8703: 0.004 per unit length over the 11.34 the two places span gives a band of 0.04535. The far
place's centre sits within half of that (an indicator reads twice the offset), 0.02268. As a disk
across the race bore: 0.0357 / 0.0350.
</details>

**Row 5: the clocking holes**, the bolts' clearance turning the arm about the blade axis (lever 51.0 to the link joint).

<img src="shots/the_walk_reads_the_closing_study/r05_clocking_clearance.png" width="560" alt="the pitch arm, the two clocking holes lit, the lever to the pitch link joint">

**Row 6: the pitch link lug bolt**, its clearance in the flanged bushing.

<img src="shots/the_walk_reads_the_closing_study/r08_lug_bolt_clearance.png" width="560" alt="the lug bolt, its shank lit, the joint 0.68 off its middle">

**Row 7: the tangential flanged bushing's flange-side face**, all tilt, lever 5.55 to the ball.

<img src="shots/the_walk_reads_the_closing_study/r06_flange_thickness.png" width="560" alt="the flanged bushing, its flange-side face lit, the lever to the ball">

**Row 8: the mount-end screw's straightness**, framed from its race bore, like row 4.

<img src="shots/the_walk_reads_the_closing_study/r07_screw_straightness.png" width="560" alt="the tangential link lower race, its bore lit, the ball centre on the axis">

## 4. The hub chain

Its 18 rows are in the total since 12-09. Contribution at −7 / +72.

| rows | what they add | the frames they stand on |
|---|---|---|
| 1 term: locating boss to the tangential link mount's base face (⊥ to the bore) | **0.0221 / 0.0211** | yours |
| 2 held: both bearings' shrink fits | 0 | **an agent's proposal, unchecked** |
| 8 open: datum A or B to the blade bores, the top bearing floor, the boss top, the mount's fasteners | nothing: they reach no joint the sweep moves (the hinge's base side hangs from the boss, not from its two bearings) | 7 an agent's, unchecked; 1 yours |
| 3 open: fits with no pin (outboard seat, inboard race, the boss in the mount's pilot) | nothing yet | 1 an agent's, 1 from its mate, 1 yours |
| 2 open: profile callouts with no rule | nothing yet | 1 yours, 1 from its mate |
| 1 open: the bearing's ruled band | nothing yet | an agent's |
| 1 open: the boss's place across the axis | nothing yet | yours |

**11 of the 18 stand on an agent's high proposal you have not ticked.** None of them moves a number
tonight.

## 5. The page and the sheet

Served from this tree on port 8897 at 3840 × 2160, over the scratch data. No console errors.

**The study's header:** both verdicts read *incomplete*, with the open count and who each row waits on.

<img src="shots/the_walk_reads_the_closing_study/t1_study_header.png" width="760" alt="the header: +72 margin +0.701, RSS +1.643; -7 margin -0.825, RSS +0.933; 20 open: 2 a drawing, 18 being built">

**One open row, "being built":** the tangential lug bore to its seat. It shows its reason ("the
face's size is not measured"), its callout and the drawing crop. No row waits on your tick, and the
grid shows no "a drawing" row: those two are hub rows, which the grid does not list (filed 12-09).

<img src="shots/the_walk_reads_the_closing_study/t2_open_row_being_built.png" width="560" alt="the grid with the open row selected, its preview: being built, the face's size is not measured">

**The sheet** (One-page summary), in the 3840 × 2160 window, then the paper alone.

<img src="shots/the_walk_reads_the_closing_study/t5_sheet.png" width="760" alt="the one-page sheet in the full window">

<img src="shots/the_walk_reads_the_closing_study/t5b_sheet_paper.png" width="760" alt="the sheet: results, the 20 open rows in two groups, exclusions, the seven largest rows, the rulings">

It reads right except for one line: the outboard bearing's row sits under "wait on a drawing" (part 2).

## 5b. A suggestion on its own view

**The blade root's locating boss**, opened from the tree with *Snap to the suggested view* on. It
took about 20 s for the scene to load. Until then the Faces box was empty (filed tonight).

<img src="shots/the_walk_reads_the_closing_study/t6_boss_on_its_view.png" width="560" alt="the boss's form: checked, faces solids 2 and 17, two suggestions; the scene cut through the boss">

**Next across three Unchecked suggestions** (5, 6 and 7 of 21):

| 5 of 21: blade root shoulder | 6 of 21: outboard bearing seat | 7 of 21: pitch link outer race |
|---|---|---|
| <img src="shots/the_walk_reads_the_closing_study/t7_unchecked_next_1.png" width="300" alt="shoulder: empty set, a busy hub view"> | <img src="shots/the_walk_reads_the_closing_study/t7_unchecked_next_2.png" width="300" alt="outboard seat: empty set, five suggestions"> | <img src="shots/the_walk_reads_the_closing_study/t7_unchecked_next_3.png" width="300" alt="outer race: its face lit and centred"> |

The first two open with an empty set and a view that does not light the feature. Both are
blade-root features standing on blade 1's mesh (filed 12-10). The third opens as designed.

**The glides**, 12 frames 50 ms apart. From 5 to 6 it reads as a cut, then a slow turn. From 6 to 7
it is a full glide.

<img src="shots/the_walk_reads_the_closing_study/t8_next_filmstrip_a.png" width="760" alt="filmstrip, Next from the shoulder to the outboard seat">

<img src="shots/the_walk_reads_the_closing_study/t8_next_filmstrip_b.png" width="760" alt="filmstrip, Next from the outboard seat to the pitch link outer race">

**Not built of your design** (`ISSUE_20261210_what_of_the_curated_view_design_is_not_built.md`):
- The view settings are in Display, not in the right-click menu.
- No agent writes a view yet; every view tonight is derived.
- A saved view records the hidden parts, not each part's look.
- Views do not roll.
- Snap is off by default.

## 6. The scope ledger, measured tonight

Written into the Status column of `docs/SCOPE_end_stop_feature_solver.md` (dated 2026-12-10).
Nothing from tonight is **on the page** (8000) until the trunk merge.

| # | In scope | Status 2026-12-10 | Evidence |
|---|---|---|---|
| S1 | A frame for every bound feature | **built** | 158 records, 137 features, 86 bound. Two bound planes have no footprint: the tangential lug seat (rounded corners) and the arm's datum A. |
| S2 | No binding: take the mate's frame | **built** | 16 of 84 ends, each naming the fit |
| S3 | Freedoms by class | **built** | unchanged |
| S4 | Callout to zone | **built** | the one "measures another feature" now reads as tilt and waits on a footprint |
| S5 | Fit to zone | **built** | both ring grooves bound; the slide stops on its contact (filed) |
| S6 | A compound joint | **built** | of 12-04's 4 stopped rows, 2 lug bolts and the clamp derive; the boss and the root clocking do not |
| S7 | Deviation to every joint | **checked** | the piston body row redone by hand tonight, every digit |
| S8 | The study composed | **built** | 72 rows; −7: 30 terms, 22 held, 20 open |
| S9 | Each stop a contact | **checked** | the piston body rows derive on v2's chain, tilt-led; hand case above |
| S10 | The hub chain | **built, in part** | 18 rows in; 1 derives (0.022), 15 open |
| S11 | Every fit and callout cited | **built, in part** | the bearing sheets are in; 2 of 3 straightness rows derive; the bearing band's reading is an agent's |
| S12 | Every surface bound or framed | **built** | 84 ends: 68 bound, 16 mate, 0 none; no row waits on your tick |
| S13 | Checked two ways | **checked** | hand cases on 12-04 and 12-10; linkage's re-solve is 12-04's, not re-run |
| S14 | On the page; one sheet | **built** | the header counts who each row waits on; the sheet prints on one page |
| S15 | Each suggestion on its own view; Next | **built** | views, snap, eased moves, Next with n of m; blade-1-mesh features open empty (filed) |

| # | Out | Status |
|---|---|---|
| O1 | A datum's own form error moving the datum frame | out |
| O2 | MMC / LMC bonus | out; the stated zone is used, and the modifier is printed |
| O3 | Profile of a non-plane surface | out; two hub rows carry a profile callout and wait on a rule (part 4) |
| O4 | Temperature | out |
| O5 | Deflection under the gas spring | out |
| O6 | Monte Carlo | out |
| O7 | Any other page, map or binding feature | out; you pulled the curated views in as S15 |

## 7. Decisions taken without you (each reversible)

| decision | from |
|---|---|
| The hub chain composes now, with the two sheets as named gaps | strategy, 12-09 |
| The sheet shows the features alone; the first cut is one line | strategy, 12-09 |
| A clamp's floating face follows the race | strategy, 12-09 |
| A ring with cut-outs is round at its smallest reach | strategy, 12-09 |
| A straightness per inch is a band over the length it spans | strategy, 12-09 |
| A bore-to-seat edge takes the squareness as tilt only | strategy, 12-09 |
| The same faces on another mesh of the part are not a correction; they stand without a tick | strategy, 12-09 |
| A view is derived from the faces when none is saved; it holds what is drawn as well as the camera; a saved view is its own event | strategy, 12-09 |
| The span of a straightness is end to end (11.34 clevis, 14.25 screw); FIM/TIR takes half the band, a line element all of it | four rules |
| NAS6304's straightness is .0030; NAS1153's is recorded as a correction event | four rules |
| The piston body's top face and its two dimensions move to v2; a new pilot edge cites both sizes | piston body |
| The first cut folds the hub chain too (its range grew from 1.836 to 1.956) | hub chain |
| MS27642's eccentricity is read as a distance between centres: ±0.090, not ±0.055 | hub chain |
| The sealed bushing's bore is proposed on the bushing's own mesh, not the mount's | last surfaces |
| A clocking bore in pieces is pieces along its axis, each one surface that goes round | last surfaces |
| A value the first cut cannot fill reads "—"; off a stop the page shows the first cut | page counts |
| The paper is white on screen too; the sheet's date is the build's UTC date; O7 is left off its exclusions | one sheet |
| Snap is off by default; Snap and Frame stay two settings; Next never lets a feature go | own view |

## 8. Questions for you

1. **The −7 verdict: worst case or RSS?** Tonight it misses by 0.825 worst case and meets by 0.933
   RSS. The two general-profile rows alone are 1.296 of the 2.817. Which one goes on the sheet as the
   answer?
2. **May an agent fetch MIL-B-7949**, as you allowed for MS27642G? It defines "eccentricity". That
   decides whether the outboard bearing's band is ±0.090 or ±0.055.
3. **The slide:** does the pitch plate's tilt in its two Slydring grooves reach the −7 stop, or does
   the spindle take it? That decides whether the last stop-chain row adds a figure or is held.
