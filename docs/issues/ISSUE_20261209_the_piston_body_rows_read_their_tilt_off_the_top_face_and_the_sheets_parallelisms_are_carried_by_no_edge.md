---
type: feature
priority: med
status: deferred
area: docs/topologies v2 (the piston body)
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261209_the_piston_body_is_held_in_the_end_stop_model.md
class: tilt_read_off_a_size_band
defer_until: 2026-12-28
---

# The piston body's two stop rows read their tilt off the top face, and the sheet's ∥ 0.05 A is carried by no edge

Since 2026-12-09 the two piston-body rows of `vpa_end_stop_v2_blade_pitch_at_the_stops`
derive on v2. Both come out tilt-led:

| row | callout | −7 / +72 now | shift alone (= first cut) |
|---|---|---|---|
| `piston_body_flange_seat_to_top` | 113.67 ±0.10 | 0.2491 / 0.1804 | 0.1728 / 0.1249 |
| `piston_body_shoulder_to_top` | 5.00 ±0.05 | 0.1246 / 0.0902 | 0.0864 / 0.0624 |

**Why.** The `plus_minus` rule reads a ± as a slab on the far face, here the top
face (a disk of reach 19.0). The shoulder carries that slab's tilt to the lower
head. The lower head's contact ring has radius 27.39 (−7) or 27.44 (+72), so the
tilt reaches 27.4 / 19.0 = 1.44 × the shift (case 2 of
`LESSONS_20261203_each_stop_is_a_contact_between_two_faces.md`: a face narrower
than the ring it meets).

**What the sheet says instead.** 214700-002 A SECTION A-A puts ∥ 0.05 A on both
the top face and the shoulder. That holds the shoulder's tilt against the flange
to 0.05 over its own width (Ø 47.57 outside), about 0.0011 rad, against the slab
reading's 0.1 / 19 = 0.0053. No v2 edge carries either parallelism. A ± and a
face orientation on one face are also returned as two zones, never intersected
(`zone_rules` module docstring, "Two zones on one feature intersect"; the
2026-12-02 handoff intersected only a tube with an axis orientation).

The composed −7 worst case is overstated by about 0.115 deg (+72: 0.083).

**Options.**

- (a) Author `∥ 0.05 A` as an edge from the flange seat to the shoulder (the
  orientation the sheet prints), and read the two ± rows as shift only where an
  orientation on the same face is carried.
- (b) Derive the slab-and-orientation intersection for a face (the issue's old
  row 1, the face half) and apply it to every face with both.
- (c) Leave it: the reading errs high, never low.

**Recommendation: (b).** It is the general rule. The −7 margin moves with it
(composed −0.803 today), and several other faces in the model carry a ± beside
an orientation.

## Strategy disposition, 2026-12-11 (burndown #8)

Routed to batch 3 (named in the batch 2 reviewer's handoff): a wrong number, the composed -7 worst case is overstated by about 0.115 deg. Option (b).

## Addendum 2026-12-12: option (b) is built; the rows wait on the ∥ being carried

Handoff `two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap`
built the rule. `feature_dof.SlabAndOrientation` is one zone for a face's ± and
its orientation, pinned against brute force and under a stop's contact.
`zone_rules` pairs the two on one callout, or on two edges that both run **from
the same face to it**. The status moved from `deferred` to `open` because what
is left is a data change, not this rule.

**Neither piston row moved.** v2 carries the sheet's ∥ 0.05 A nowhere: not on
an edge, and not on the top-face node. It is only in that node's `note`. The
handoff fenced the topology files, so the missing callout is filed here.

**What would move them.** One edge from `piston_body_plate_flange_seat` (datum
A) to `piston_body_top_face` citing 214700-002 SECTION A-A's ∥ 0.05 A (±0.025).
It must run in the same direction as the 113.67, from A to the face. An
orientation edge written from the face to its datum (as
`piston_head_lower_face_flatness` is) does not pair.

That edge was tried on a scratch copy of the topologies
(`data/scratch/tr1212/exp_topologies`, not committed):

| row | −7 | +72 |
|---|---:|---:|
| `piston_body_flange_seat_to_top`, slab alone | 0.249108 | 0.180367 |
| the same, with the ∥ (shift 0.129592 + tilt 0.062277 at −7) | 0.191869 | 0.138752 |
| composed worst case, today | ±3.661216 | ±2.135303 |
| composed worst case, with the ∥ | ±3.603977 | ±2.093689 |

**The −7 total falls by 0.057, not the 0.115 this issue estimated.** The
estimate removed the tilt down to the shift alone. The intersection keeps the
slab's leftover shift, 0.1 − 0.025 = 0.075, beside the ∥'s full tilt.

**`piston_body_shoulder_to_top` does not move.** Its ± is measured from the
shoulder. The top face's ∥ is to A, so it bounds the top's tilt against A, not
against the shoulder: the slab stands, and its row says so. The shoulder's own
∥ 0.05 A bounds the shoulder against A directly. The model reaches the shoulder
through the top face (113.67 up, then 5.00 down), so carrying that ∥ needs a
modelling decision, not one edge. That decision is the strategy question left
here.

## 2026-12-14 triage sweep

Med beyond budget, deferred to 2026-12-28: the one parallelism edge left is a v2 data change, and it is batch 4's model work (REVIEW_20261213_batch_3.md, 'What batch 4 would hold'), held by the plan's third stop rule until Jeff answers.
