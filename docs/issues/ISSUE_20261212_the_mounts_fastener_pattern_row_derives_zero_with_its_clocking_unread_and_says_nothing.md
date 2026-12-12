---
type: bug
priority: med
status: open
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
---

# The mount's fastener-pattern row derives zero with its clocking unread, and says nothing about it

Found in the review of `the_blade_root_is_a_line_through_its_two_bearings`
(`docs/sessions/reviews/REVIEW_20261212_the_blade_root_is_a_line_through_its_two_bearings.md`).

`hub_main_bearing_bore_to_tan_link_mount_fasteners` (212966-006's 10X Ø 5.50
holes, ⌖ Ø0.10Ⓜ A B C, sheet 6, DETAIL M) was an open row of "Blade pitch at
the end stops" (`locates_no_joint`) until this handoff. It now derives **0.000
at both stops**, `qualifier: first_order`, and is counted as closed. The row's
only note is the MMC one.

Why it is zero (re-derived on a scratch build of `a269ebd7`): the zone is an
`axis_tube` on **one hole's** frame (origin about 120 mm off the hub's axis),
freedoms `shift_1 shift_2 tilt_1 tilt_2`. The mount is held
`seat_pilot_pattern`. The pilot holds the hole's shift and the seat its tilts,
so no freedom of the zone reaches the mount. The pattern's **clocking** about
the hub's axis -- the one freedom the pattern member holds in that joint, and
the one a ⌖ A B C bounds relative to C -- is a spin about the pattern's axis,
which is no freedom of the one-hole tube. So it is never read.

The tactical lesson says so ("The pattern's clocking is datum C's, which v2
does not model; the row says zero, not a gap"), but the row on the page does
not, and the open count fell by one for it. The blade bores are ⌖ A B C too,
so the mount's clocking relative to blade 1's bore is bounded by the two
position zones and moves the pitch plate about the hub's axis, which turns the
blade. Order of size, not a value: Ø0.10 at about r 120 is about 0.024° of
clocking; its gradient to blade pitch is not computed anywhere.

**The question.** Should this row (and any pattern position whose only
holding role is clocking) be a gap naming datum C, or carry a qualifier /
note that says "clocking not read", until the model has C? Recommendation: a
gap (`no_rule` or a new reason) naming what it waits on -- the repo's rule is
that an unread contribution is listed, never a quiet zero.
