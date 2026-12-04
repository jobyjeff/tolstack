---
type: bug
priority: low
status: deferred
area: tests/feature-frames
reporter: agent
class: checkout_dependent_red
found_by: docs/sessions/HANDOFF_20261202_a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click.md
defer_until: 2027-01-03
resolution: triage 2026-12-04: low deferred by default (30d); class has no program, so a date
---

# A `[real]` test floors the live bound count, and an unbind would redden it

`tests/test_feature_frames.py::test_real_every_bound_end_of_the_study_has_a_bound_frame`
rebuilds the fits and the frames from the main checkout's live
`data/inbox/feature-identity/` events and asserts `len(bound_ends) >= 19`.
The floor holds while Jeff only binds more faces. A retraction of a bound
end in the annotator (a `retracted` event) that takes the count under 19
turns `pytest -q` red on whichever branch runs next, with nothing in that
branch's diff behind it. That is the same shape as the lug test fixed in
`a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click`
(a live binding state Jeff alone moves), but the fix is not the same one: the
number is a floor on live events, not an either-or state.

**Fix shape:** assert the property that does not depend on the count (every
end that *is* bound has a bound frame, which the next line already does) and
drop the floor, or skip under the floor with a reason naming the count. Found
in the item-3 grep of `tests/` for `[real]` assertions that pin a binding state.
