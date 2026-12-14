# LESSONS 2026-12-11 — four_open_rows_close_on_what_is_already_in_hand

**The headline: no row closed.** Each of the four rules now does what the
handoff asked, at the feature layer:

- the bearing's band is re-derived, and `ruled_band` reads it;
- the lug seat has a footprint and its squareness is a zone;
- the clocking bolts' two shanks are paired.

The fourth row is the hub's: 212966-007 does not place the boss either, so it
stays open and names both sheets.

The three rows that got a zone then stop **one layer later, in
`body_propagation`**, which this handoff did not scope:

- the bearing and the clocking bolts on `locates_no_joint`;
- the lug seat on `unresolved_loop`.

So the header still reads 20 open at each stop. The worst-case and RSS totals
did not move. The propagation stops are filed or added to the issues that own
them (below). I did not widen into `body_propagation`: two of the three belong
to the staged `the_blade_root_is_a_line_through_its_two_bearings`.

## MIL-B-7949E 4.5.2: what an eccentricity is

I read it off a 200 dpi render of page 5, not the text layer
(`shots/.../mil_b_7949e_p5_paragraph_4_5_2.png`):

> 4.5.2 Radial and lateral eccentricity. Ten nonself-aligning bearings shall be
> checked. Each bearing shall be mounted on a vertical axis. The radial
> eccentricity of the bearing inner race shall be measured by rotating the inner
> race, while preventing rotation of the outer race and measuring variations on a
> dial indicator placed radially against the outer race. For lateral
> eccentricity, the dial indicator shall be placed axially as shown on figure 1.
> The outer race radial and lateral eccentricity shall be determined by holding
> the inner race in a fixed position and rotating the outer race.

Amendment 1 (2 July 1987), page 3 under "PAGE 5", reads: "Paragraph 4.5.2
delete the first sentence and substitute 'Where specified in the applicable
military standard ten bearings shall be checked.'" Nothing else in the
amendment touches 4.5.2 or eccentricity; I searched every page of it.

**Reading.** An eccentricity is the variation an indicator shows over a turn.
A race whose centre is off by e reads 2e, so each of Table II's eccentricities
is twice the offset between centres.

**What changed:**

- `blade_outboard_bearing_od_to_bore` went from ±0.09017 to **±0.05461**.
- Spec-library event 0018 records MS27642G's -52 cells.
- Event 0019 records 4.5.2 as amended.
- The edge's note quotes the paragraph.

**F10 (split the band in two?): not split.** The rule folds one disk. The
bearing is whole in `base`, so nothing in the model takes the clearance up as
play. The note states both parts, so a later rule can split them:

- the structural eccentricities, .0014 in (0.03556 mm);
- the clearance, .00075 in (0.01905 mm).

**The rule.** `zone_rules` `ruled_band`: a ruled band with width, on an edge
from an axis to an axis, is the far axis's centre within the band's half-width
across the near one. That is a `disk` with no tilt. Any other ruled band stays
`no_ruled_rule`, and the gap now names the two end classes. The handoff's "its
kind is the edge's kind" I read as: the edge's two ends give the kind. An axis
placed from an axis is a radial offset.

## The hand case: the bearing's band, every digit

These are the cells, re-read off a 220 dpi render of MS27642G page 2. The -52
row is the one whose bore is 3.2500.

| step | value |
|---|---|
| Table II, -52 (merged -52 thru -72), RADIAL INNER | .0012 in, an indicator's variation, so the offset is .0006 |
| Table II, -52, RADIAL OUTER | .0016 in, so the offset is .0008 |
| Table I, -52 (merged -52 thru -96), RADIAL INTERNAL CLEARANCE WITHOUT SUFFIX S | .0003 TO .0015 in; one ring's centre moves .0015/2 = .00075 either way |
| worst case | .0006 + .0008 + .00075 = .00215 in |
| in mm | .00215 × 25.4 = **0.054610** |
| the code | `zr.edge_zones(..., "blade_outboard_bearing_od_to_bore", ...)` on the after root's frames: `ruled_band`, `disk`, radius **0.05461** |

The two agree to every printed digit.
`test_real_the_three_rules_of_2026_12_11_reach_their_rows` pins the radius as
`(0.0012/2 + 0.0016/2 + 0.0015/2) * 25.4`.

## What 212966-007 says of the boss

A subagent read 212966-007 A.1 from drawing-checker's newest export. The file
is `[PRELIM 2026-NOV-2] 212966-007 A.1 PROPELLER HUB, DUAL BEARING GEN 5.pdf`,
sha256 `89c919f3…1ae38`. Its title block reads REV A, ECN-212966-007-A,
"MATURITY STATE: Frozen", 7 sheets. All four -007 exports carry the same boss
callout.

I checked the boss myself on the render
(`shots/.../212966_007_sheet3_detail_d_boss.png`). Sheet 3, DETAIL D, zone
H9-H10, reads `Ø 215.900 0.000/-0.050` over `⊥ Ø0.05 F`, and nothing else.
There is no position, runout, profile or concentricity on the boss to any datum,
and no frame names it as a datum.

The subagent read the blade bores off sheet 4, DETAIL F; I did not view that
render. They are placed from A B C: Ø 106.310 and Ø 92.030, each
`⌖ Ø0.10Ⓛ A B C`, 5X INDIVIDUALLY. The only link from the boss to A is F's new
`∥ 0.1 A` (DETAIL Y), and both of those are orientations.

So `hub_blade_axis_offset` stays open. Its `open` and note name both sheets,
and no value is inferred.

**Differences from -006 near the boss.** -007 drops -006's ⚠21 flag on the
boss. The Ø 132.073 ±0.017 bore becomes Ø 132.046 ±0.033. Datum B,
Ø 202.140 ±0.015, becomes Ø 202.123 ±0.038. Datum F gains `∥ 0.1 A`. -007 is
not the modelled hub's sheet, so none of these were entered.

## The two footprints

The footprint rule is `feature_geometry.rectangle_reach`, written to the fit
as `reach_scale`. It reaches exactly two of the bound planar faces in
`fits.json`; every other face's class is unchanged
(`tools/remeasure.py before a/data`).

| face | before | after |
|---|---|---|
| pitch_plate `tan_link_flanged_bushing_plate_seat` (face 577) | no footprint: corner miss 0.311 of half-diagonal 15.12 (2.06%) | rectangle at its smallest reach: bounding 23.14 x 19.47, scale **0.9692**, so 22.43 x 18.87 (half-extents 11.212 x 9.435) |
| pitch_arm `pitch_arm_datum_a` | no footprint: corner miss 5.69 of half-diagonal 21.21 (27%) | rectangle at its smallest reach: bounding 41.75 x 7.582, scale **0.5303** |

Datum A comes out at about 0.53, not the issue's "about 0.7". The rule is safe
on any shape: the scaled rectangle is inside the hull, and the hull is inside
the full rectangle. So datum A's tilt is overstated by at most 1.89x, and never
understated. That is the misfire the handoff asked about. It fires on a face
that is not a rectangle, and the brute-force test runs on an L-shape for that
reason.

**A test-fixture surprise.** A clean synthetic rounded rectangle, with nodes
only on its four arcs, has a hull on one circle to 2%. The ring-with-cut-outs
rule then took it, at the inscribed radius. The real seat's straight sides carry
mesh nodes, so its hull is on no circle. The fixture puts bowed nodes on its
sides for that reason. A real face meshed with no side nodes would go to the
ring rule and read even more conservatively, which is still on the safe side.

## Two shanks paired in pieces

Since 0209 the root's holes frame on the posed occurrence. Both places are
bores in two pieces. Each arm hole pairs with the nearest root hole along the
axis: pairs of **12.38** and **12.38**. The band is .0030 × 12.38 = 0.03715,
and the far centre lies within half of that, **0.01858**. Spanning both bolts
end to end would have read about 70.

## Item 7: the tangential lug seat along the bolt, and the borrowed band

- The lug seat's row does not read complete. It is a gap at both stops, now
  `unresolved_loop`. Its place along the bolt stays
  `ISSUE_20261209_nothing_places_the_tangential_lug_seat_along_the_bolt.md`,
  untouched.
- **The borrowed band.** The issue's condition holds. v2's
  `tan_link_mount_height` (hub face to attachment bore) carries the bore's own
  traced band: 215198-A's `Ø 12.290 ±0.010 with ⌖ Ø0.2 A B`, ±0.1. The
  study's contributor now cites it in place of `tan_link_mount_overall_height`
  (79.00 ±0.10).
- Both stops were re-measured. The first cut is **unchanged to six digits**,
  because both bands are ±0.1. The change is which callout the term cites: the
  79.00 ±0.10 is no longer counted twice in one stop. The composed row was
  already read from the edge's own position zone and is unchanged.

## The totals, before and after

Both roots are under `C:/workspace/tolstack/data/scratch/four1211/`.
`before/` was built from `57841170`, this branch's base. `a/data` was built
from `34cabe7d`; its first build, from `f1bdb154`, gave the same totals.
Contact suggestions were not rebuilt, so the page shows "Data is older than
the latest code" for that projection alone.

| stop | first cut WC / RSS | composed WC / RSS | open |
|---|---|---|---|
| −7 before | ±2.936567 / ±1.069071 | ±2.887743 / ±1.064413 | 20 |
| −7 after | ±2.936567 / ±1.069071 | ±2.887743 / ±1.064413 | 20 |
| +72 before | ±1.242390 / ±0.357902 | ±1.369120 / ±0.373487 | 20 |
| +72 after | ±1.242390 / ±0.357902 | ±1.369120 / ±0.373487 | 20 |

**The four rows**, the same at both stops:

| row | before | after | why it still stops |
|---|---|---|---|
| `blade_outboard_bearing_od_to_bore` | `no_ruled_rule` | `locates_no_joint` | the bore is the hinge's outboard support, and nothing carries a support's shift to the hinge yet (added to `ISSUE_20261202_the_blade_roots_two_bearings_are_one_node…`, staged as `the_blade_root_is_a_line_through_its_two_bearings`) |
| `hub_blade_axis_offset` | `no_value` (one sheet) | `no_value` (names 212966-006 and -007) | neither sheet places the boss |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | `no_footprint` | `unresolved_loop` | the seat is a node of the bushing's flange, and the bushing is held by its press fit alone; filed `ISSUE_20261211_the_tangential_lug_seats_tilt_stops_on_the_press_fit_that_holds_its_bushing.md` (recommends press plus seat) |
| `pitch_arm_clocking_bolt_shank_root_to_arm` | `no_length` | `locates_no_joint` | a bend of the bolt in the arm's holes reaches no joint (added to `ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm…`, same staged handoff) |

The 20 open rows by reason, counted off the after root:

- 10 `locates_no_joint`: the hub's eight, the bearing and the clocking bolts;
- 3 `no_pin`;
- 2 `unresolved_loop`: the root-side clocking clearance and the lug seat;
- 2 `no_rule` (profile);
- one each of `held_by_the_feature`, `contact_no_closed_form` and `no_value`.

`no_footprint`, `no_length` and `no_ruled_rule` no longer appear in the
study.

**Every other open row keeps its reason:**

- 8 hub datum rows: `locates_no_joint`;
- the slide: `contact_no_closed_form`;
- the boss held by itself: `held_by_the_feature`;
- the root-side loop: `unresolved_loop`;
- 2 profile rows: `no_rule`;
- 3 fits with no pin: `no_pin`;
- the boss's place: `no_value`.

## Shots

`shots/four_open_rows_close_on_what_is_already_in_hand/`:

- `kinematic_totals.png`: the header, "20 open: 1 a drawing · 19 being built"
  at each stop, ±1.242 / ±1.369 and ±2.937 / ±2.888;
- `outboard_bearing_band.png`: the edge, ruled, with the MS27642G crop;
- `lug_seat_squareness.png`;
- `hub_boss_open.png`;
- the three source renders named above.

No closed row exists to open to its translation and tilt parts.

## Issues

- Filed: `ISSUE_20261211_the_tangential_lug_seats_tilt_stops_on_the_press_fit_that_holds_its_bushing.md`.
- Addenda: `ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md`
  and `ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md`.
- Resolved here: `ISSUE_20261209_the_clocking_bolts_straightness_row_cannot_pair_two_shanks_in_pieces.md`.
- The bearing, footprint and borrowed-band issues carry this handoff as
  `handoff:`, so dispatch closes them on Complete.

## The Checklist

v2 still has 264 lines; signed went from 93 to 92. One line changed its
fingerprint: `edge:blade_outboard_bearing_od_to_bore`, whose value moved from
±0.09017 to ±0.05461. It was signed, so it is un-signed now, by design. The hub
edge's note changed, but notes are not in the fingerprint.

## Test record

- **Default tier**, worktree, at `fd921153`:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`.
  - 3 failed, 3279 passed, 25 skipped, 4 deselected, in 674 s. That is over the
    10-minute budget by 74 s; the ledger row is recorded and the measurement is
    appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - Two of the failures are `test_viewer_js_suite_is_green` and
    `test_annotate_js_suite_is_green`, the worktree reds CLAUDE.md documents.
  - The third was mine. The hub edge's note carried the 212966-007 export's
    sha256 and text boxes, which `test_topology_prose_for_a_reader` bans in a
    string the viewer renders. I trimmed it at `f294c6dd`; the prose, topology
    and zone-rule files then gave 1572 passed and 3 skipped.
  - The 25 skips are `[real]` checks that refuse the main checkout's
    projections, which were not built from this tree: body_propagation,
    zone_rules, contact suggestions and callout-links, plus one fixture that is
    not installed.
- **The `[real]` propagation and zone-rule tests, re-pointed** at
  `data/scratch/four1211/a/data` (built from this branch) with a scratchpad
  plugin: `tests/test_body_propagation.py tests/test_zone_rules.py` gave
  **169 passed, 0 skipped**. That includes the new
  `test_real_the_three_rules_of_2026_12_11_reach_their_rows`. A scratch root
  for this has to sit at `<root>/data/projections`: `stale_reason` resolves
  paths under `data/projections`.
- **Fast node tiers.** `node apps/viewer/run_tests.cjs --repo
  C:/workspace/tolstack/data/scratch/four1211/a` gave 643/643 against the
  root rebuilt at `f294c6dd`. `node apps/annotate/run_tests.cjs` gave 343/343,
  but its two `[real]` checks read the main checkout's projection and skipped:
  it takes no `--repo`.
- **Witness**, run once with five `--only` flags (four new specs, plus the
  ruled-zero spec whose anchor this change moved): **5/5 witnessed**, 1m20s.
- **Not run here (the review's):** the whole browser tier and the witness gate
  `--changed-since`. No browser suite was added or changed.
- **A gotcha:** I moved the scratch root after building it, and the viewer tier
  refused it. The projection's stamp records the callout-links directory by
  absolute path, so a moved root reads as "14 link events changed". Rebuild
  after a move.
