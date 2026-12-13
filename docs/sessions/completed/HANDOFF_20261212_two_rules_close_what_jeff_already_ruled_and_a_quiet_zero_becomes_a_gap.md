---
priority: high
depends_on: [the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap: a face's slab meets its orientation, a ruled radial profile is a disk, and the mount's clocking row says what it does not read

Source: three issues, each with the rule or ruling it waits on already in
hand:
`docs/issues/ISSUE_20261209_the_piston_body_rows_read_their_tilt_off_the_top_face_and_the_sheets_parallelisms_are_carried_by_no_edge.md`
(routed to batch 3 by the 2026-12-11 strategy burndown: "a wrong number, the
composed −7 worst case is overstated by about 0.115 deg; its option (b)");
`docs/issues/ISSUE_20261211_a_races_profile_to_its_axis_has_no_rule_and_jeff_ruled_it_a_radial_band.md`
(Jeff's ruling of 2026-12-02, forge note `20261202T173820_lb9fv7`: "a pure
radial contact", the fillet's profile 0.04 to B a radial band; the two
`no_rule` rows of the study);
`docs/issues/ISSUE_20261212_the_mounts_fastener_pattern_row_derives_zero_with_its_clocking_unread_and_says_nothing.md`
(a row counted as closed that reads zero because the one freedom it holds is
never read; the repo's rule, an unread contribution is listed, never a quiet
zero). Staged by `batch_2_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261212_batch_2.md`). Baseline: `integration`
with batch 2 and `the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered`
merged. Scope: `tolerance_stack/zone_rules.py`, `tolerance_stack/body_propagation.py`,
their tests (`tests/test_zone_rules.py`, `tests/test_body_propagation.py`,
the `[real]` pins), `docs/DAG_TOPOLOGY.md`'s rule table, the one line in
`docs/SCOPE_end_stop_feature_solver.md`'s S4/S5 cells. Do NOT touch
`apps/` (a new gap reason or qualifier word is a module-level constant that
the JS vocabulary registry already generates; regenerate
`apps/viewer/vocab.gen.js` with `scripts/generate_js_vocabulary.py` and
commit it, nothing else there), a topology file (the previous handoff in
this lane owns v2; the ∥ 0.05 A edge of option (a) is NOT authored), or the
annotator.

## Why, with the numbers

1. **The piston body's two rows read their tilt off the top face.** The
   `plus_minus` rule reads a ± as a slab on the far face (the top face, a
   disk of reach 19.0); the shoulder carries that slab's tilt to the lower
   head, whose contact ring has radius 27.39 (−7) or 27.44 (+72), so the
   tilt reaches 27.4 / 19.0 = 1.44 × the shift. 214700-002 A SECTION A-A
   puts ∥ 0.05 A on both the top face and the shoulder, holding the
   shoulder's tilt to 0.05 over its own width (Ø 47.57 outside), about
   0.0011 rad, against the slab reading's 0.1 / 19 = 0.0053. A ± and a face
   orientation on one face are returned as two zones and never intersected
   (`zone_rules` module docstring, "Two zones on one feature intersect"; the
   2026-12-02 handoff intersected only a tube with an axis orientation). The
   composed −7 worst case is overstated by about 0.115 deg (+72: 0.083).
   Rows: `piston_body_flange_seat_to_top` (113.67 ±0.10; 0.2491 / 0.1804
   today) and `piston_body_shoulder_to_top` (5.00 ±0.05; 0.1246 / 0.0902).
2. **Two profile rows stop as `no_rule`:** `blade_root_boss_to_inboard_bearing_race`
   (211395-007's ⌓ 0.04 B on the inboard fitting's race fillet) and
   `blade_inboard_bearing_outer_race_od_to_raceway` (212475-003-B's ⌓ 0.040 B
   on the outer raceway). Each edge already carries the band as a radial
   ±0.02 and quotes Jeff's ruling. The issue says what to build: a profile
   on an edge from an axis to a surface of revolution about it, ruled
   radial, is the far feature's centre within the profile's half-width
   across the near axis, a `disk` with no tilt, the reading `ruled_band`
   gives an axis from an axis.
3. **`hub_main_bearing_bore_to_tan_link_mount_fasteners`** (212966-006's 10X
   Ø 5.50 holes, ⌖ Ø0.10Ⓜ A B C) derives 0.000 at both stops, `first_order`,
   and is counted as closed. The zone is an `axis_tube` on one hole's frame;
   the mount is held `seat_pilot_pattern`; the pilot holds the hole's shift
   and the seat its tilts, so no freedom of the zone reaches the mount. The
   pattern's clocking about the hub's axis, the one freedom the pattern
   member holds and the one ⌖ A B C bounds relative to C, is a spin about the
   pattern's axis, no freedom of the one-hole tube, so it is never read. The
   row says nothing about it. Order of size, not a value: Ø0.10 at about
   r 120 is about 0.024° of clocking.

## Deliverables

1. **A slab and an orientation on one face intersect** (option (b) of issue
   1, the general rule). For a planar feature carrying a ± across it and an
   orientation callout (∥, ⊥, ∠ to a datum) on the same face, the face's
   tilt is the smaller of the two bounds and its shift the slab's; the
   intersection is one zone with both parts named, as the tube-and-axis
   intersection of 2026-12-02 is. Apply it to every face in the study that
   has both, not only the piston body's; list each face it changes with its
   row's figure before and after. Where the orientation's datum is not the
   face the slab is measured from, the rule says so in the zone's detail and
   takes the orientation's bound anyway only if the geometry justifies it;
   otherwise it leaves the slab (and the lesson says which case each face
   is).
2. **A ruled radial profile is a disk.** A new rule (`profile_radial` or the
   name the rule table's convention gives it), reached only when the edge is
   from an axis to a surface of revolution about it AND the edge carries
   Jeff's ruling word (the edge's `ruled` statement, as `ruled_band` reads
   its ruling), never from a profile alone: O3 of the scope doc stays out
   (a profile of a surface that is not a plane, cylinder or sphere, unruled,
   is still `no_rule`). The two rows then stop, if they stop, on their frame
   (blade 1's inboard race is bound on the outboard seat's faces, waiting on
   Jeff's click, `ISSUE_20261211_blade_1s_inboard_race_is_bound_on_the_outboard_seats_faces.md`);
   that reason is the honest one and is printed.
3. **The clocking row is a gap, not a zero.** A pattern position whose only
   holding role in its joint is the clocking, with no datum C in the model
   to read it from, derives as a gap whose reason names what it waits on
   (a new `PROPAGATION_GAP_REASONS` word, or `no_rule` with the detail
   naming datum C; the word is a module-level constant and the generated
   vocabulary carries it). Apply it to every pattern row in the same
   position, not the one row. The open count rises by what it finds; print
   the new count and say in the lesson that it rose and why.
4. **Hand cases, each to every digit**, as S7 and S13 of the scope doc
   require: the piston body's flange-to-top row redone by hand with the
   intersected zone (the 2026-12-10 hand case gave 0.1 / 19.000 × 27.392 ×
   1.727892 = 0.249108 for the slab; the new figure is the orientation's
   bound through the same lever); one profile row's disk radius from the
   sheet's 0.04; and the clocking row's gap reason printed by
   `zr.edge_zones` and the propagation on a scratch build.
5. **The study before and after**, from two scratch roots built from this
   branch's base and its head (as every lane A handoff has done): the −7 and
   +72 composed totals, the open count by reason, every row that moved with
   its figure. Expect the −7 worst case to fall by about 0.115 deg from item
   1 and the open count to rise from item 3; neither figure is a verdict
   (Jeff, 2026-12-10).

Sites this reaches: every face with a ± and an orientation (item 1 lists
them), the two profile rows, every pattern row held by clocking alone, the
kinematic header's counts, the one-page sheet, the rule table in
`DAG_TOPOLOGY.md`, and the `[real]` propagation pins. It does not reach the
topology files (the sheet's ∥ 0.05 A is already a callout on the top-face
node; if it is not, that is a correction for the hit list, filed), the
annotator, or the zone of any fit.

## Definition of done

- On a page served from the scratch root, `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops`:
  `piston_body_flange_seat_to_top` opens to a Preview whose tilt part names
  the ∥ 0.05 A bound; a profile row opens to its disk or to its frame reason
  in words; the clocking row reads as a gap naming datum C. Shots of the
  three and of the header in the lesson's folder.
- `tests/test_zone_rules.py` and `tests/test_body_propagation.py` re-pointed
  at the scratch root (the batch 2 lessons describe the pytest plugin that
  sets `DATA`/`FRAMES`/`SWEEP`) run with 0 skipped; the three hand cases are
  pinned by value; every new guard has its witness spec; the witness runner
  `--only` for each; default tier once; both fast node tiers.
- Lesson (`docs/sessions/lessons/LESSONS_20261212_two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap.md`):
  the before/after totals and open rows by reason, the faces item 1 changed,
  the hand cases with their arithmetic, and which of the three issues is
  resolved, which half-done (the profile rows' frame), each with its line.
