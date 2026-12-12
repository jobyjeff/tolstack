---
priority: high
depends_on: [the_pitch_plate_is_worked_down_the_hit_list]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — the_blade_root_is_a_line_through_its_two_bearings: the blade's pitch axis stands on both bearings, on the hub's side and the blade's, and thirteen open rows get a value or a named gap

Source: Jeff, 2026-12-02: the blade root is "two separate bearings that ride on
separate seats on different metallic inserts on the blade"; a pin, shaft or
blade root held at two places is a line through two points, never one bore
tilting alone. Strategy session of 2026-12-11 (backlog burndown): option (a)
of `ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md`
is adopted, with that issue's 12-09 base-side addendum and its 12-10 addendum.
**Read that issue in full first; it is the specification**, with the three
that hang on it:
`ISSUE_20261209_a_fits_pin_is_read_off_its_node_id_and_the_plates_pilot_boss_keeps_v1s_id_which_names_a_bore.md`
(its option (a)),
`ISSUE_20261209_the_locating_boss_framed_on_blade_1_stops_as_held_by_the_feature.md`
and
`ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md`
(its option 1).

Why now: "Blade pitch at the end stops" had 20 open rows on 2026-12-11
(`docs/sessions/reviews/REVIEW_20261211_batch_1.md`, "The count"), unchanged
since 12-10. Thirteen of them are this: 8 `locates_no_joint` (the hub's datum
rows), 3 `no_pin`, 1 `held_by_the_feature`, 1 `unresolved_loop`. Acceptance
line A1 fails on them.

Baseline: `integration` with `the_fresh_reads_sure_findings_are_entered_in_the_model`,
`four_open_rows_close_on_what_is_already_in_hand` and
`the_pitch_plate_is_worked_down_the_hit_list` merged (they edit the same
topology file before you; `the_last_three_bodies_are_worked_down_the_hit_list`
waits on you, so the blade's lines are signed as you leave them). Scope:
`docs/topologies/topology_vpa_end_stop_v2.json` and the v2 study files,
`tolerance_stack/zone_rules.py`, `body_propagation.py`, `kinematic.py` and
their tests, `scripts/propose_bindings.py` runs for the new nodes, the
vocabulary registry if a word is added (`scripts/js_vocabulary.py`, then
regenerate), `docs/DAG_TOPOLOGY.md` and `docs/SCOPE_end_stop_feature_solver.md`
where a rule they state changes. Do NOT touch v1
(`topology_vpa_pitch_linkage.json`), `apps/viewer/` or `apps/annotate/` beyond
a regenerated vocabulary file (two page handoffs own them in this batch),
`scripts/rebuild_projections.ps1`, the callout-link files, or the `linkage`
repo (a change it needs is an issue with `audience: strategy`).

## Deliverables

1. **A node per bearing seat on each side.** The hub's two bores and the blade
   root's two seats (213399-016's outboard seat, 211395-007's integral inboard
   race). On the hub mesh the outboard bore is the bound Ø 82.55; which of the
   coaxial bores inboard of it (Ø 76.05, Ø 79.55) seats the inboard bearing is
   read from the drawings, never guessed. Each node cites its size where a
   sheet gives one and records a gap where none does. Bindings go through
   `scripts/propose_bindings.py` only; a `high` proposal stands unchecked.
2. **Two fits, one per bearing**, from the blade root's seat to the hub's
   bore. Jeff's ruling stands for the inboard race: zero clearance, radial
   contact, its fillet's profile 0.04 to B a radial band.
3. **The hinge is the line through the two bearing points, on both sides.**
   Blade side: each bearing fit is a fit between two bodies, and its deviation
   moves the hinge's point and axis through the line through the two bearing
   points (the slide's reading, once per bearing). Base side: the hinge's
   point and axis are the line through the two bearing carriers, and a bore's
   deviation is read per freedom from its datum frame (A places it along the
   hub's axis, B across it), since each bore is reached from both datums and
   graph domination alone cannot say which dimension moves it.
4. **The third spelling goes.** `hub_blade1_root_bearing_bore`'s two sides are
   surfaces other nodes already hold. Retire it by the repo's own means
   (a superseding event for a binding, never an edit to one), move
   216332's ⌖ Ø 0.08 A B to the path it belongs on so it is cited once,
   close `blade_root_boss_to_outboard_bearing_seat`, and use 211395-007's
   ⊥ Ø 0.01 A for the shoulder to the boss.
5. **A fit's pin is read from a declared role**, before any mark in a node's
   id: a module-level vocabulary, paired the way this repo pairs them.
6. **The locating boss framed on blade 1, and the root-side clocking
   clearance**, as their issues recommend.
7. **Every one of the thirteen rows ends with a value or names the one thing
   it waits on** (a sheet, a ruling, Jeff), never "being built". A row you
   could not close says why in its own words. Print, before and after: the
   open rows by reason, and −7 and +72 as worst case and RSS (before: −7
   ±2.817 / ±1.059, +72 ±1.300 / ±0.358). The totals will move; that is the
   design. Neither figure is a verdict (Jeff, 2026-12-10).

The rule that outranks all of the above: every value cites its source and
nothing is invented. A bore whose seat the sheets do not name is a gap on the
gap list.

## Definition of done

- Seen on a page served from a scratch root built from this branch:
  `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops` with the header's
  open count and the thirteen rows, each open to its evidence; the blade
  root's nodes in the map and their Preview. Screenshots in
  `docs/sessions/lessons/shots/the_blade_root_is_a_line_through_its_two_bearings/`.
- **Pictures a person can check the reading against**: the two bearing
  points and the line through them drawn on the hub and on the blade root
  (the annotate pane's shot or a plot), and a chart of each row's
  contribution at −7 before and after. A table of numbers alone is not done.
- The hit-list lines whose facts you moved read not-checked again and name
  what moved; print how many, so the count's rise is explained.
- Default pytest tier once; the two fast node tiers; a value-level test for
  each rule you add, and one mutation spec per new guard.
- Issues: the four named above carry `handoff:` to this file and close when it
  completes; say in each, by a dated addendum, what was done and what was
  left. `ISSUE_20261210_the_blades_axial_place_through_its_inboard_bearing_has_no_route.md`
  is not yours unless it falls out; say which.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_the_blade_root_is_a_line_through_its_two_bearings.md`):
  which inboard bore it is and the sheet that says so, the per-row table, what
  the first cut folded that the composed study now folds differently, and any
  row still open with what it waits on.
