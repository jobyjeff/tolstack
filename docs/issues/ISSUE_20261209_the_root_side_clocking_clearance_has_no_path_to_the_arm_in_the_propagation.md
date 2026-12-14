---
type: feature
priority: low
status: resolved
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: unresolved_loop
found_by: docs/sessions/HANDOFF_20261208_the_clocking_bolts_carry_both_clearances_into_the_propagation.md
resolution: burndown 2026-12-11 (strategy): in `the_blade_root_is_a_line_through_its_two_bearings` (option 1). -- handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `the_blade_root_is_a_line_through_its_two_bearings` moved to completed/; not independently verified.
handoff: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
---

# The root-side clocking clearance, once framed, reaches nothing the propagation can follow

`blade_root_clocking_fastener_clearance` is still a `no_pattern_radius` gap on
the real data (its holes have no frame; `ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`).
The propagation's `two_patterns` shape handles the **arm's** clearance (the
holes' part turns, the bolts stay with the root). The mirror case -- the bolts'
clearance in the holes of the part nearer the root -- moves the bolts, and the
arm follows them only through `pitch_arm_clocking_holes_on_blade_root`, a gap
edge no rule turns into motion. Rather than write a derived row of zeros,
`propagate` returns `unresolved_loop` for it (pinned on the synthetic bolted
lever, `test_the_bolts_clearance_in_the_nearer_holes_is_a_gap_not_a_zero`).

Once the root's holes are bound, the row will read that gap. Giving it a size
(the arm turning about the root by that clearance over the same span, so the
joint's play is the sum of the two rows, as the note on the joint edge says)
needs a design call: whether the bolts' shift in the root's holes is carried to
the arm's holes by the joint edge. Options: (1) treat the joint edge as the
carrier and move the arm by the bolts' twist; (2) keep the root row a gap and
fold the whole play in the arm's row. Recommended: 1.

## Addendum 2026-12-09 (handoff the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore)

Confirmed on real data. The root's holes now fit (Jeff's 0161 reads as one
bore in two pieces). Proposal 0209 puts them on blade 1's own mesh, waiting
for his tick. With that tick simulated in a scratch root (never in his log),
the frame is the root's own, with pieces 9.434 / 9.434 and a gap of 45.132, at
blade 1's declared occurrence. The row reads `unresolved_loop` with exactly
the detail above. Until he ticks it, the row says `other_occurrence` (0161's
mesh is a sibling blade's). So this issue is the row's last blocker after the
tick.

## Addendum 2026-12-09 (handoff the_same_faces_on_another_mesh_are_not_a_correction)

No tick is needed any more. 0209 names the very twelve surfaces of 0161 on
blade 1's own mesh (each face's area and centroid equal to the logged six
decimals), so under the restating rule (`feature_identity.restating_proposal`)
it stands on that mesh and the feature stays checked. On a scratch root built
from that branch @ `9f1711b6` over the live log through 0210, with no new
event of Jeff's, `blade_root_clocking_fastener_clearance` reads
`unresolved_loop` at both stops, as the simulated tick above did. This issue
is now that row's only blocker.

## Strategy disposition, 2026-12-11 (burndown #8)

In `the_blade_root_is_a_line_through_its_two_bearings` (option 1).

## Addendum 2026-12-11 (four_open_rows_close_on_what_is_already_in_hand)

The clocking bolts' straightness row has a zone now, and it stops in the
propagation too. `pitch_arm_clocking_bolt_shank_root_to_arm` pairs the two
bolts' pieces: each arm hole is paired with the nearest root hole along the
axis, giving two shanks of 12.38. The zone is a disk of 0.01858 (.0030 TIR per
inch, half of 0.0371).

The composed row went from `no_length` to `locates_no_joint` at both stops: a
bend of the bolt in the arm's holes moves no joint the sweep differentiates by.
It is the same missing path as this issue's: from the bolts to the arm's turn
about the root. When that path exists, re-read this row with it.

## Addendum 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings): done, option 1

The bolts carry the clocking joint they make (`carried_by_bolts`). Where the
deviation moves the bolts' place in one part's holes, that part follows
through the joint, in its pattern member's turn. Two cases move it:

- the bolts' clearance in the root's holes, where the bolts ride the root's
  side;
- their bend between the two places.

The bend is read at each bolt, each bowing on its own, so the far place is
the line through its pieces (`two_supports`).

- `blade_root_clocking_fastener_clearance`: 0.042421° at both stops.
- `pitch_arm_clocking_bolt_shank_root_to_arm`: 0.031863°, which is
  57.2958 x 2 x 0.01858 / 66.81.

The synthetic pin that held the gap, `test_the_bolts_clearance_in_the_nearer_holes_is_a_gap_not_a_zero`,
is replaced by one that pins the value. Lesson: `docs/sessions/lessons/LESSONS_20261211_the_blade_root_is_a_line_through_its_two_bearings.md`.
