---
type: bug
priority: med
status: deferred
area: tests/body_propagation
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_each_stop_is_a_contact_between_two_faces.md
class: guard_cannot_fail
defer_until: 2026-12-18
resolution: triage 2026-12-04: med beyond budget of 3, deferred 14d; test-only tightening with no dated wrong outcome (10-27 guard rule); class program landed, so a date
---

# The stop-contact rows' `[real]` test passes when every row is a gap, and the contact's refusals are untested

Found in review of `each_stop_is_a_contact_between_two_faces`
(`docs/sessions/reviews/REVIEW_20261203_each_stop_is_a_contact_between_two_faces.md`).

## 1. `test_real_each_stop_row_moves_its_stops_contact_by_the_first_cuts_number` cannot see the regression it is for

`tests/test_body_propagation.py`, the loop over `STOP_ROWS`:

```python
if row["status"] == "gap":
    assert row["reason"] in bp.GAP_REASONS, edge_id
    continue
```

Any of the six rows falling to a gap, for any reason in the vocabulary, passes.
**Measured:** on a `git archive HEAD` copy with `raise ValueError('mutated')` as
the first line of `_contact_stop_result`, all six rows become
`contact_no_closed_form` gaps and the test reports `1 passed`, run against a
scratch root built from the merged tree (`data/scratch/rv_stop1203/`,
`data/scratch/stop1203/run_real.py`).

Fix shape: the six rows derive today on Jeff's log (event 0181), so assert
`status == "derived"`. If a row may legitimately lose its frame, allow only
`no_frame` / `no_footprint` (the binding-state reasons), never the contact's own
`unframed_contact` / `contact_no_closed_form`.

## 2. Nothing tests `_contact`'s refusals or the two new gap reasons

`tolerance_stack/body_propagation.py::_contact` returns a reason for four
cases: the faces do not face each other (`CONTACT_TOLERANCES["normal_deg"]`),
the centres are off one axis (`centre_mm`), a face has no round footprint, and
the two rings do not overlap. `_propagate_zone` turns a contact gap into
`unframed_contact` (a stop whose contact cannot be read, or a contact read in
another topology) and a closed-form refusal into `contact_no_closed_form`.
`grep -n "do not face\|not one ring\|do not overlap\|unframed_contact\|contact_no_closed_form" tests/`
finds nothing. Only the "no frame" path is pinned
(`test_a_stops_contact_is_read_off_the_end_stop_studys_axial_stacks`).

Both tolerances also cite no measurement. The comment says a coaxial pair's fit
lands "within a few microns". On the real contacts both stops measure 0° and
0 mm across, so the gates have wide margin, and no test puts a fixture on
either boundary.

Fix shape: one synthetic case per refusal through `stop_ctx`'s model (tilt the
plate face 2°, shift its origin 0.1 mm across, make the rings disjoint, drop
`round`). Add one case where the closed form refuses (an uneven rim), and
assert the edge's gap reason.
