# LESSONS 2026-12-09 — four_rules_derive_the_rows_that_wait_on_no_one

Four of the six rows now carry values at both stops. The other two stop on a
precise reason with an issue behind each. Gaps per stop: 11 → 7. No other
composed row moved.

## The four rules, as built

1. **A clamp with one floating face** (`zone_rules.HELD_SHAPES` `clamped_one_floating`,
   `zone_rules.float_clamp`, `body_propagation._follow_the_clamp`). When exactly one
   of a clamp's two faces is on a part held along the bolt by something else (a
   member that keeps a normal shift: a press fit or a seat), that face wins. The
   race takes its normal shift and both tilts and stays on its bolt. The other
   face keeps nothing, and its part slides along the bolt by the race's motion
   there, a translation only.
2. **A ring with cut-outs is round at its smallest reach** (`feature_geometry.hull_reach`,
   `plane_footprint`'s `reach_radius`, `zone_rules.round_reach`). This applies to a
   face whose hull lies on one circle, with gaps wider than a rim allows, and which
   does not fill its rectangle's corners. It is round at the inscribed radius of
   its hull about the rim's centre. A stop's contact reads the same radius.
3. **A straightness per inch is a band over the length it spans** (`zone_rules`
   `straightness_per_length`, the edge's `per_length` field). The band is the rate
   times the length the two places span end to end along the far place's axis,
   measured from each place's span or its bore's. It is capped at a printed overall.
   The far place's centre moves across its axis within half the band (indicator,
   FIM/TIR) or all of it (a line-element frame). It does not tilt.
4. **An edge from a bore to a face square to it takes the squareness as tilt**
   (`zone_rules` `square_to_bore`). The `⊥` is the face's two tilts over its
   footprint, held from the bore. The `±` (another feature's size) and a position
   with no `Ø` (the face placed from its datums) are `no_zone` and say so.

## The six rows, before and after

Study `vpa_end_stop_v2_blade_pitch_at_the_stops`, `composed.stops[].rows`. Both
roots are scratch copies of the main checkout's data, rebuilt with every builder
taking `--data-root`:

- `before/` was built from this branch's base, `0e9e508a`.
- `after/` was built from `f3e1db6a`, the code as it lands. Later commits on this
  branch touch only docs and issues.

The roots live under `C:/workspace/tolstack/data/scratch/four1209/` (gitignored).
The recipe is `tools/build.sh`, and `tools/table.py` prints this table. Nothing
was rebuilt or served on 8000. Each cell reads shift + tilt = total, in degrees
of blade pitch.

| row | before (both stops) | after −7 | after +72 |
|---|---|---|---|
| `tan_link_flanged_bushing_flange_thickness` | gap `faces_disagree` | 0 + 0.020154 = **0.020154** | 0 + 0.031566 = **0.031566** |
| `tan_link_mount_overall_height` | gap `no_footprint` | 0.155547 + 0 = **0.155547** | 0.148931 + 0 = **0.148931** |
| `pitch_arm_bolt_shank_link_bore_to_race` | gap `no_value` | 0.035685 + 0 = **0.035685** | 0.034968 + 0 = **0.034968** |
| `pitch_arm_clocking_bolt_shank_root_to_arm` | gap `no_value` | gap `no_length` | gap `no_length` |
| `tan_link_mount_screw_shank_sealed_to_race` | gap `no_value` | 0.017699 + 0 = **0.017699** | 0.027735 + 0 = **0.027735** |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | gap `class_mismatch` | gap `no_footprint` | gap `no_footprint` |

Stop totals (worst-case half / RSS half):

- −7: 2.1921 / 1.0085 → 2.4212 / 1.0214.
- +72: 0.7649 / 0.2490 → 1.0081 / 0.2952.

The worst-case change is exactly the four new rows' sum at each stop.

**`tan_link_mount_overall_height`** is 0.1555 / 0.1489. The first cut gives
0.1728 / 0.1249, and 2026-12-01 gave 0.1189 / 0.0888 on the bounding rectangle.
In one line: the mount's shift along its own normal now sets the row through the
stop's contact (S9, since 12-03), at 1.555 / 1.489 deg/mm against the first cut's
1.728 / 1.249 on the actuator's coordinate. The tilt over R 117.7 reaches only
0.1164 / 0.1111 and does not win. The 12-01 figure was all tilt, on the bounding
rectangle, before the stops were contacts.

## One row by hand: `pitch_arm_bolt_shank_link_bore_to_race`

The script is `tools/hand.py`. It reads the raw sweep file
(`sensitivity.by_measure.blade_pitch`), the frames, and the blade's body map.
None of these go through `body_propagation`.

- **Rate:** NAS8703 Z = .0040 in per inch, which is 0.0040 mm/mm (NAS8702-8716.pdf
  sheet 2, column Z /6/; note /6/ reads "FIM PER INCH OF LENGTH").
- **Length:** the pitch arm's link bore (the clevis) runs x 77.2300 → 88.5700, and the
  race runs 79.7001 → 86.3029. Along the shank's axis the two span **11.3380** end
  to end.
- **Band:** 0.0040 × 11.3380 = 0.045352. Read on an indicator, the axis offset is half
  of it, so the disk radius is **0.022676**.
- **Gradient:** d pitch / d `pitch_link.point_b` in the blade frame is
  (0.036021, 0.047622, 1.572963) at −7 and (0.028690, 1.539656, 0.080929) at +72.
  Turned by the blade map and dotted with the shank frame's two axes across, that
  is (−0.531899, 1.481074) and (−1.489587, −0.398803) deg/mm.
- **Worst case:** 0.022676 × ‖g‖ = **0.035685** at −7 and **0.034968** at +72. The
  code matches to every printed digit.

## Where the decisions did not fit the part

- **Deliverable 4's row still stops.** The rule is built and the `±0.08` and
  `⌖ 0.2 A B C` read `no_zone`. But the plate's lug seat (face 577) is a 23.14 ×
  19.47 rectangle with rounded corners: a corner misses by 0.311, which is 2.06%
  against the 2% allowed. Its hull is on no circle, so rule 2 does not reach it.
  I did not add a rectangle-at-its-reach rule beyond the decision of record. I
  filed `ISSUE_20261209_the_tangential_lug_seat_is_a_rectangle_with_rounded_corners_and_has_no_footprint.md`
  instead, with the options and a recommendation (scale the rectangle to its hull,
  ~2% over).
- **The named gap (deliverable 4's last clause):** nothing in the model places the
  lug seat along the bolt. The callout that should carry it is 215735-A's
  `⌖ 0.2 A B C` on the ear's centre plane plus half the `4.06 ±0.08`, on an edge
  from the plate's datum frame to the seat. Neither was moved onto the squareness
  edge. Filed as `ISSUE_20261209_nothing_places_the_tangential_lug_seat_along_the_bolt.md`.
- **"Rate times the shank length" needed two readings the handoff did not give.**
  - *Which length.* Between the two places' middles, the pitch arm bolt's span is
    0.10 mm: the race sits in the middle of the clevis. So the length is the span
    the two places cover end to end: 11.34 for the clevis, 14.25 for the screw.
  - *Which share of the band.* NAS8703 (FIM) and NAS6304 (TIR) are indicator
    readings, which read twice the axis's offset, so the share is half. NAS1153's
    `⏤ .005 / TOL Z/1.00` has no `Ø` and sits on the shank's surface. A bowed
    line element bows as far as the axis, so the share is all of it. That doubles
    the screw row over the first build (0.0088 → 0.0177 at −7). Its .005 overall
    cap (0.127 mm) does not bind over 14.25. Both readings are decisions; the
    rule's `PER_LENGTH_READINGS` is the one place to change them.
- **The clocking bolts' row** reads `no_length`. The blade root's holes are framed
  on blade 2 to 5's mesh and wait on Jeff's tick of 0209. After that tick, both
  places are bores in two pieces (one per bolt), and the rule does not pair them.
  Filed: `ISSUE_20261209_the_clocking_bolts_straightness_row_cannot_pair_two_shanks_in_pieces.md`.
- **NAS6304's BB is .0030, not .0040.** The .0030 cell is merged across the
  NAS6304 and NAS6305 rows (NAS6303 has its own .0040), the same layout event
  0007 recorded on the NAS6403 sheet. I read it off a 2.78x render of sheet 1's
  second table. It is recorded as correction event 0016. NAS1153's Z and frame
  are correction event 0017.
- **The floating clamp reaches two more races:** the tangential link's lower race
  (the sealed bushing is pressed and the countersunk one floats) and the pitch
  link's upper race (the same lug shape). No deviation of the study moves one of
  their faces alone, so no row moved. The pitch link's lower race, between the
  arm's two tabs, stays `clamped`.
- **A known limit of the slide.** The floating part is written after the race,
  but parts the propagation already read are not revisited. Here the bolt is
  `two_supports`, keeps only the shifts across, and is unmoved by an along-bolt
  slide. A part that read the floating part along the bolt would be missed.

## Footprints re-measured (deliverable 2)

These are every bound planar fit in `fits.json`, before and after. Nine moved
from "no footprint" to a ring with cut-outs. None moved the other way, and every
other class is unchanged (`tools/remeasure.py`).

| feature | outer R | reach R | widest gap |
|---|---:|---:|---:|
| gas_spring_mount `piston_cover_mount_flange_seat` | 46.79 | 45.02 | 31.6° |
| gas_spring_mount `tan_link_mount_gas_spring_seat` | 128.0 | 117.4 | 47.1° |
| gas_spring_piston `piston_body_plate_flange` | 42.99 | 36.62 | 60.3° |
| gas_spring_piston `piston_body_plate_flange_seat` | 42.99 | 36.62 | 60.3° |
| hub `tan_link_mount_hub_face` | 166.3 | 154.9 | 42.6° |
| piston_cover `piston_cover_mount_flange_seat` | 48.88 | 41.55 | 61.9° |
| pitch_plate `piston_body_plate_flange_seat` | 48.00 | 45.77 | 35.1° |
| tan_link_mount `tan_link_mount_gas_spring_seat` | 128.5 | 117.7 | 47.4° |
| tan_link_mount `tan_link_mount_hub_face` | 128.5 | 117.7 | 47.4° |

Two faces are still without a footprint: the pitch arm's `pitch_arm_datum_a`
(corner miss 27%) and the plate's tangential lug seat (2.06%).

## Tests and witnesses

- **Each rule is pinned by brute force:**
  - the floating clamp, as a rigid-body reading over 20 000 slab deviations;
  - the reach, over a notched ring's own vertices, never under and at most
    1 / cos 25° over;
  - the squareness, over 40 000 feasible tilts of a rectangle's corners;
  - the straightness, over 20 000 bowed shanks the indicator passes.
- **The model's own parts:** the tangential and pitch-link races are pinned as
  floating clamps. A clamp with both faces held still stops.
- **The citations:** the three library rates are pinned, and each edge's
  `per_length` is paired to the library value it cites.
- **Docs:** the rule and held-shape tables in `docs/DAG_TOPOLOGY.md` gain their
  rows (the pairing tests read them).
- **Witnesses:** I wrote five python witness specs and ran them once with five
  `--only` flags: **5/5 witnessed**, 1m23s. The spec for the replaced test
  (`test_a_clamp_whose_two_faces_move_apart_stops_naming_both`) moved to its
  successor, `test_a_clamp_whose_two_faces_are_both_held_stops_naming_both`,
  with the same mutation.

## Test record

- **Default tier.** I ran it once, in this worktree, at `77c8085e`:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
  It took 515 s, inside the 10-minute budget; the ledger row is recorded.
  Result: 3152 passed, 6 failed, 23 skipped.
  - Two failures are the JS-suite wrappers. Their `[real]` tiers are skipped in a
    worktree: the main checkout's `topologies.json` was built from `815efeeb`, and
    four of its inputs differ in this tree. That is the deliberate red.
  - Four failures were mine: the three straightness edges' notes carried a date
    and no longer opened "Open. ". The notes were reworded, and
    `test_topology.py` gained `V2_STRAIGHTNESS_PER_INCH`. Re-run on the five
    files touched (topology, prose, mutation witnesses, zone rules, spec library):
    1664 passed, 2 skipped.
- **Fast node tiers.** In the worktree: viewer 526/526 with the node-fs tier
  skipped, annotate 333/333.
  - The viewer was also run with `--repo` pointed at the `after/` scratch root:
    623/628. Every composed-study `[real]` check passed. The 5 failures are
    worksheet checks that read `docs/` worksheets the scratch root does not
    carry.
- **Not run here (the review's).** The whole browser tier and the witness gate
  `--changed-since`. No browser suite was added or changed.
