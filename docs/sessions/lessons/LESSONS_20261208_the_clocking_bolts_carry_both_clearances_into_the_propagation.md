# Lessons — the clocking bolts carry both clearances into the propagation

## The rule, as written

A part held by one `pattern` fit on each of **two different parts** is the
held shape `two_patterns` (`zone_rules.HELD_SHAPES`, last row; each pattern
keeps `shift_1, shift_2, turn_n`). It is read only when nothing else claims the
part: a press fit on either side is the `press` shape, a compound joint on one
partner is that joint, and a pattern beside a pilot or a seat on the other part
is still `no_shape`. `hold_part` is where the table lives -- the handoff said
"`body_propagation`'s holding table", but the table is `zone_rules.HELD_SHAPES`;
the zone rules themselves were not touched.

In `body_propagation.propagate`:

- A deviation that is the clearance of one of the bolts' own fits, in the holes
  of the part *farther* from the root (the arm's), is seeded like a feature that
  holds its part (`_clearance_of_a_two_pattern_part` -> `_feature_holds_its_part`):
  the arm turns by the inverse about the joint's origin, the same motion the
  holes' own position gives. The bolts stay with their other holder
  (`record["stays_with"]`).
- The bolts' clearance in the holes of the part *nearer* the root moves the
  bolts, which nothing downstream follows (the arm is held by the clocking
  joint, a gap edge no rule reads): it is an `unresolved_loop` gap, not a
  derived row of zeros. Filed as
  `ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md`.
- Where both holders' members carry twists the bolts take them if they agree,
  else `faces_disagree`. The synthetic tests do not reach this branch (no
  deviation moves both sides); it is the shape's only unexercised line.

The first attempt (shape only, no seeding) derived the row as **zero** with
`locates_no_joint`: the bolts were the moving end and the arm never moved. A
derived zero is the failure to look for in this file.

## The numbers

The arm's clearance row, from the real projection built on this tree
(`build_feature_sensitivities` with `allow_older`, main checkout's data):

| | before | after |
|---|---|---|
| status | gap, `unresolved_loop` | derived, `two_supports`, `axis_two_points` |
| worst case, minus7 | none | 0.030360 deg |
| worst case, plus72 | none | 0.030360 deg |
| gradient, tilt_2 | none | -57.2958 deg/rad (the structural clocking row's) |

Hand figure: 0.0354 / 66.80764 rad x 57.2958 = 0.03036 deg. The first cut's
rows for this edge were `gap` with `contribution: null`, so the pitch stack's
worst-case total gains exactly 0.03036 deg per stop from this row (RSS in
quadrature); I did not rebuild the kinematic projection (it writes the shared
`data/projections/`), so the whole-stack total before/after is **not**
measured here -- the review's projection rebuild will show it.

Refusals that went away: one, `clocking_bolts_nas6304u10d` (the
`unresolved_loop` on `pitch_arm_clocking_fastener_clearance`). `by_status` on the
real study: derived 38 -> 39, gap 16 -> 15. No other part of the model has two
patterns on two parts, so no other row moved.

## Tests

- `test_zone_rules.py`: `test_held_a_part_with_a_pattern_on_each_of_two_parts_is_two_patterns`
  (also pins: two patterns on one part, pattern+pilot, pattern+seat refused;
  pattern+press is the press shape).
- `test_body_propagation.py`: synthetic bolted lever (`bolted_clocking_model`):
  arm side value (100 x 0.04 / 37), a side with no zone contributes nothing,
  the nearer-hole clearance is a gap, a pilot on one side stays refused; plus a
  `[real]` hand-figure test (skips unless the frames projection matches the tree).
- The press/ruled "one side" case in the handoff: a press on either side is
  *not* refused, it is `press` (by the existing rule), so the "still refused"
  test uses pattern+pilot and pattern+seat, the real no-shape cases.
- Docs: the `DAG_TOPOLOGY.md` held-shape table has the new row (the pairing
  test reads it); the sentence there saying the bolts are in no shape was stale.

## Where it ran

All in this worktree (`C:\workspace\tolstack-worktrees\...`) with the main
checkout's interpreter. `[real]` checks read the main checkout's `data/`
frames; the ones guarded by `stale_reason` skip when the frames were built from
another tree.
