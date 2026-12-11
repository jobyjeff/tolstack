---
priority: high
depends_on: [the_fresh_reads_sure_findings_are_entered_in_the_model]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — four_open_rows_close_on_what_is_already_in_hand: the bearing's band from MIL-B-7949, the boss's place from 212966-007, a rounded rectangle's footprint, two shanks paired in pieces

Source: `docs/PLAN_many_streams.md` ("The loop": the study's open rows, where
the rule or ruling they wait on exists) and Jeff's answer 2 of 2026-12-10
("MIL-B-7949: yes fetch it", the sheet is in); staged by
`batch_1_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261211_batch_1.md`). Baseline: `integration`
with `the_fresh_reads_sure_findings_are_entered_in_the_model` merged. Scope:
`tolerance_stack/zone_rules.py`, `tolerance_stack/feature_geometry.py`,
`tolerance_stack/feature_dof.py`, `scripts/build_feature_frames.py` as the
rules need, `docs/topologies/topology_vpa_end_stop_v2.json` for the two
values, `docs/SCOPE_end_stop_feature_solver.md`'s Status cells, tests. Do NOT
touch `apps/`, the event streams under `data/inbox/`, v1's topology, or any
other open row's reason (the eight `locates_no_joint` rows, the slide, the
boss held by itself, the root-side loop and the two profile rows wait on
strategy or are out of scope; leave their reasons as they read).

## Why

"Blade pitch at the end stops" has 20 open rows on the merged tree
(2026-12-11, `REVIEW_20261211_batch_1.md`). Four of them wait on nothing but
work: a sheet that is in the inbox, a drawing that is in drawing-checker, and
two rules whose shape their issues already state. Every closed row moves the
−7 and +72 totals; that is the design, not a regression.

## Deliverables

1. **The outboard bearing's ruled band** (`blade_outboard_bearing_od_to_bore`,
   reason `no_ruled_rule`). Read MIL-B-7949E paragraph 4.5.2 from a render of
   `C:\workspace\tolstack\data\inbox\specs\MIL-B-7949E.pdf` page 5 and the
   amendment (not the text layer: it has scanning errors), as
   `ISSUE_20261209_the_outboard_bearings_ruled_band_reads_ms27642s_eccentricity_as_a_centre_distance_on_no_sheet.md`
   asks. If the paragraph defines eccentricity as the indicator's variation
   over a turn, each of Table II's two eccentricities is twice the offset
   between centres: re-derive the band (the issue's arithmetic gives ±0.0546 mm
   in that case) as a spec-library parse event, cite the paragraph on the edge,
   and give `zone_rules` a rule for a ruled band with no callout (its kind is
   the edge's `kind`, its zone the band). Consider the fresh read's F10
   (same issue, addendum): the internal clearance is a gap between the rings,
   the eccentricities are structural; split the band in two only if the rule
   needs it to fold, and say which you did.
2. **The boss's place across the axis** (the hub row with reason `no_value`:
   the locating boss to blade 1's root bearing bore, which 212966-006 places
   from none of its datums). drawing-checker holds 212966-007 A.1 in four
   exports (`C:\workspace\drawing-checker\data\runs\20261102_161246_212966-007_A.1_PROPELLER_HUB,_DUAL_BEARING_GEN_5` is the newest).
   Read it for the callout that places the Ø 215.900 boss from the blade
   bearing bores' datums; cite it (document, revision, sheet, zone) on the
   edge with `confidence: traced`. If the sheet does not place it either,
   record a gap on the edge naming both sheets and leave the row open; do not
   infer a value.
3. **A rectangle at its smallest reach** (`pitch_plate_tan_link_flanged_bushing_bore_to_seat`,
   reason `no_footprint`). Option 2 of
   `ISSUE_20261209_the_tangential_lug_seat_is_a_rectangle_with_rounded_corners_and_has_no_footprint.md`:
   a planar face whose hull misses its corners is the same rectangle scaled
   about its centre until every corner is on the hull, beside `hull_reach` in
   `plane_footprint`, with a brute-force test. It also gives the pitch arm's
   datum A a footprint; record both faces' footprints before and after.
4. **Two shanks paired in pieces** (`pitch_arm_clocking_bolt_shank_root_to_arm`,
   reason `no_length`). The fix in
   `ISSUE_20261209_the_clocking_bolts_straightness_row_cannot_pair_two_shanks_in_pieces.md`:
   where both places are in the same number of pieces, pair each piece of the
   far place with the nearest piece of the near place along the axis, take
   each pair's span, use the longest. A test with two synthetic bolts on one
   line. If the root's holes still frame on another blade's mesh so no span
   can be read, say so and leave the row open with that reason.
5. **Redo one of the four by hand** (S13's rule): the bearing's band or the
   footprint, every digit against the code's, in the lesson.
6. **The scope ledger**: update S4, S5, S10 and S11's Status cells in
   `docs/SCOPE_end_stop_feature_solver.md` as measured, dated.
7. **Added by the strategy session of 2026-12-11 (backlog burndown), two
   small things on rows you are already in:**
   - The footprint rule of deliverable 3 closes the tangential lug seat's
     tilt. It does not place the seat along the bolt
     (`ISSUE_20261209_nothing_places_the_tangential_lug_seat_along_the_bolt.md`,
     worth 0.02 to 0.03 deg). The row keeps naming that gap; it must not read
     complete.
   - `ISSUE_20261103_one_drawing_band_enters_a_stop_twice_as_two_independent_terms.md`:
     in `kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json` the
     contributor `tan_link_mount_height` borrows the band of the edge
     `tan_link_mount_overall_height`, which the feather stack also uses. The
     issue's own condition for a fix reads as met (v2 traces the mount bore's
     own position band). Check that against the topology; if it holds, the
     contributor uses its own traced band, and both stops are re-measured
     with the change named in the totals table. If it does not hold, say why
     in the lesson and leave the study as it is.

Sites each rule reaches: the composed study's row at both stops, the header's
open count and groups (`VA.KINEMATIC_OPEN_GROUPS` reads the reason: a row that
closes leaves the count), the one-page sheet, the grid's feature cell, and the
Checklist line's fingerprint where a value changed. The first cut is unchanged.
A rule that fires on a face it should not (the footprint rule on a face that is
not a rectangle) is the misfire to test for: list every bound planar face the
new rule reaches, before and after.

## Definition of done

- The composed study on a scratch root built from this branch: the four rows
  read as terms (or name, on the edge, the sheet that still does not place
  them), with the −7 and +72 totals before and after in the lesson.
- Seen on a page served from that root: `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops`,
  the header's open count fell by the rows you closed, each closed row opens
  to its translation and tilt parts; screenshots in the lesson's shots folder.
- Default pytest tier once; the two fast node tiers; the witness runner with
  `--only` for every spec you added or changed; one mutation spec per new
  guard.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_four_open_rows_close_on_what_is_already_in_hand.md`):
  the MIL-B-7949 reading with the paragraph quoted, what 212966-007 says of the
  boss, the two footprints, the hand case, the totals, and each row still open
  with its reason.
