---
type: feature
priority: med
status: resolved
area: topology/v2 blade root
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md
class: one_joint_modelled_at_two_granularities
resolution: burndown 2026-12-11 (strategy): option (a) adopted (Jeff's two-support rule of 2026-12-02): staged in batch 2 as `the_blade_root_is_a_line_through_its_two_bearings`, with the three issues that hang on it. -- handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `the_blade_root_is_a_line_through_its_two_bearings` moved to completed/; not independently verified.
handoff: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
---

# The blade root's two bearings are one node, so the pitch axis is not a line through two supports

Jeff's 2026-12-02 note named the blade root as the two-support archetype:
"two separate bearings that ride on separate seats on different metallic
inserts on the blade". The end-stop model has one node,
`hub_blade1_root_bearing_bore`. It is shared by the hub and the blade root,
`revolute`, and it is the blade body's root.

The hub mesh (`e28285d1…`) shows the second bore. The bound outboard bore is
Ø82.55 (faces 2356/2358). There are coaxial bores 44 to 63 mm inboard: Ø76.05
(2468/2469) and Ø79.55 (2463/2464). Which one is the inboard bearing's seat is
not read here. See shot 07 in
`docs/sessions/lessons/shots/a_shaft_held_at_two_places_takes_its_axis_from_both/`.

## What the model would need

The hub-chain handoff (`the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`)
authors the bearings tonight.

1. A node per bearing seat on each side: the hub's two bores, and the blade
   root's two seats, 213399-016's outboard seat and 211395-007's integral
   inboard race. Each node needs a binding, and a size where a band is cited.
   Jeff's ruling makes the inboard race zero clearance and radial contact, so
   its fit is held, and its fillet's profile 0.04 to B is a radial band.
2. Two fits, one per bearing, from the blade root's seat to the hub's bore.

## The design question this leaves

The blade's pitch axis is a joint between two bodies, base and blade
(linkage's `blade_hinge`), and it is the blade body's root. The two-support
rule as built handles two cases. A shaft inside one body is a part held by two
pilots. A fit between two bodies moves the joint's own parameters on one side;
that is how the plate's slide is read. Neither case reaches a joint whose two
supports are two fits between the same two bodies, at a body's root.

Two options, for a strategy session:

- **(a)** Treat each bearing fit as a fit between two bodies. Its deviation
  moves `blade_hinge`'s point and axis on the blade side, through the line
  through the two bearing points. That is the slide's reading, applied once per
  bearing.
- **(b)** Root the blade at the line through its two bearings instead of one
  bore, and propagate each seat's deviation as a support of that line.

**Recommendation: (a).** It is the reading already built and tested for the
slide, and it needs no new root decision.

> **2026-12-09 (handoff `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`): the base side has the same problem, and it is now measured.**
> The hub's chain is in the composed study (both stops, 18 rows). In v2's
> base body the blade hinge's base side, `hub_blade1_root_bearing_bore`, hangs
> from the boss (`hub_spindle_bore_axis`, the base's root) by one open edge,
> `hub_blade_axis_offset`. Nothing the hub's datum chain moves reaches it, so
> every row that places the bores reads `locates_no_joint`:
>
> | rows | first cut's figure, −7 / +72 |
> |---|---|
> | A → outboard bore ±0.05, A → floor 103.35 ±0.10, floor → deck 18.00 ±0.05, F → deck 12.05 ±0.05 (the chain's four leaves) | ±0.432 / ±0.312 together |
> | A → inboard bore, B → each bore, B → the mount's fastener holes | none (off the line) |
>
> So the composed total misses about 0.43° at −7 that the first cut now
> folds (first-cut margin −0.874, composed −0.825). Physically these are the
> rows Jeff named on 2026-10-29 ("shifting those features relative to each
> other along the z-axis actually shifts the blade angle").
>
> What the base side would need, beside this issue's option (a): the hinge's
> base-side point and axis as the line through the two bearing carriers
> (`blade_outboard_bearing_bore`, `blade_inboard_bearing_outer_raceway`), and a
> bore's deviation read per freedom from its datum frame (A places it along the
> hub's axis, B across it). Graph domination alone cannot: each bore is reached
> from both A and B, so neither dimension dominates it. Two smaller readings
> also stop these rows and belong to the same change: the three fits read
> `no_pin` off their node ids (filed as
> `ISSUE_20261209_a_fits_pin_is_read_off_its_node_id_and_the_plates_pilot_boss_keeps_v1s_id_which_names_a_bore.md`),
> and MS27642-52's ruled radial band (±0.09017, no callout) reads
> `no_callout_text`, because a ruled band with width has no rule yet.
> Recommendation: take this with option (a), one handoff, since both are the
> hinge's two supports.

## Addendum 2026-12-10 (the_whole_model_is_read_once_more_against_the_drawings)

A fresh read of v2 against 214373-003, 216332, 211395-007 and 216231 found
this same node again, and adds three facts:

- **Both of its sides are surfaces other nodes already hold.** Its hub
  binding is the KP52BFS428 inner ring's bore, solid 47 of the hub assembly's
  mesh, which is `blade_outboard_bearing_bore`. Its blade binding is the
  outboard land, which is `blade_root_outboard_bearing_seat`. So it is a
  third spelling of the outboard support, not a third surface.
- **216332's ⌖ Ø 0.08 A B is cited twice off it**: on
  `blade_root_bearing_to_pitch_arm_boss` and on
  `blade_root_bearing_to_pitch_arm_shoulder`. Meanwhile the real path's
  `blade_root_boss_to_outboard_bearing_seat` is left open, so a chain through
  the bearings stops there.
- **211395-007 gives the shoulder-to-boss relation directly**: ⊥ Ø 0.01 A on
  datum B, from the Ø 64 journal to the flange face A. No v2 edge uses it.

The axial half (the blade's place along its axis) is filed separately:
`ISSUE_20261210_the_blades_axial_place_through_its_inboard_bearing_has_no_route.md`.
Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f03_root_bearing_bore_third_path.png`.

## Strategy disposition, 2026-12-11 (burndown #8)

Option (a) adopted (Jeff's two-support rule of 2026-12-02): staged in batch 2 as `the_blade_root_is_a_line_through_its_two_bearings`, with the three issues that hang on it.

## Addendum 2026-12-11 (four_open_rows_close_on_what_is_already_in_hand)

The outboard bearing's own row now joins the hub rows above.
`blade_outboard_bearing_od_to_bore` was re-derived from MIL-B-7949E 4.5.2: each
eccentricity is an indicator's variation, twice the offset, so the band is
±0.05461 (it was ±0.09017). `zone_rules`' `ruled_band` reads it as a disk of
that radius on the bore's two shifts.

The composed row went from `no_ruled_rule` to `locates_no_joint` at both stops,
beside `vpa_end_stop_v2_blade_bores_to_tan_link_mount_face`. The bore it moves
is the outboard support of the hinge, and nothing in the base body carries a
support's shift to the hinge yet. The line through the two bearings would.
Nine rows now wait on that, not eight.

## Addendum 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings): done

Option (a), with the base side of the 12-09 addendum, is built:

- **No joint node.** `hub_blade1_root_bearing_bore` is out of v2, with the three
  edges that hung on it (`hub_blade_axis_offset`, and the two that cited
  216332's ⌖ Ø0.08 A B, one of them inferred). Its bindings stay: they are v1's
  node, which v1 still draws. Nothing was retracted.
- **The hinge is the line through the two bearings, on both bodies**
  (`body_propagation.joint_lines`): its two fits between base and blade are its
  supports. Points: the KP52BFS428 inner ring's bore at x 176.20 and the
  212475-003 outer race's outside at x 105.37 (the race's raceway and the
  blade's race have no frame on blade 1's occurrence), 70.83 apart. Each body's
  side moves as that line when its carriers move.
- **Each bore moves per datum** (`datum_share`): A places it along the hub's
  axis, B across it.
- **216332's ⌖ Ø0.08 A B** is now `blade_root_boss_to_outboard_bearing_seat`,
  cited once; 211395-007's ⊥ Ø0.01 A is `blade_root_shoulder_to_pitch_arm_boss`.
  Both are study rows.
- The blade's root is the boss the arm sits on (216332's datum B).

Every row this issue's addenda named now derives; the per-row table and the
totals are in the lesson (`docs/sessions/lessons/LESSONS_20261211_the_blade_root_is_a_line_through_its_two_bearings.md`). Left: the axial route
(`ISSUE_20261210_the_blades_axial_place_through_its_inboard_bearing_has_no_route.md`,
reopened), and the inboard race's own binding (filed for Jeff).
