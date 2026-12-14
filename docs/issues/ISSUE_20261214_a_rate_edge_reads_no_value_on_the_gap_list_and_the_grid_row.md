---
type: bug
priority: low
status: open
area: viewer / topology gaps
reporter: agent
audience: strategy
class: viewer_state_words
found_by: docs/sessions/HANDOFF_20261214_a_rate_and_a_stack_line_show_their_own_crop.md
---

# A rate edge's Preview says it carries a rate; the gap list and the grid row still say no value

An edge with a `per_length` rate and no band (nine in v2, the shank-straightness spans) now
reads "a rate per length" on its Preview chip, with its crop. Two other places read the
same edge from `value_source: open` and still say "open — no value on record yet":

- **The gap list** ("What's missing", `topology_gaps` in `scripts/build_topology_projection.py`):
  all nine are in `no_value_recorded` (28 rows on v2, 9 of them rates).
- **A grid row's sourcing mark** (`VA.rowSourcingMark`, `apps/viewer/topology.js`): a rate
  edge's `confidence` is null, so its row wears the `no_value` mark.

Whether a rate belongs on the list of dimensions with no value is a design question, not a
spelling one: the rate is a citation with no band until a study supplies a length, and the gap
list is the one place that says what stops a study summing. Options: (a) leave it on the list
and give the row the words "a rate per length" with its own mark; (b) take it off the list and
grade its row by the rate citation's own confidence (traced = no mark); (c) a gap of its own
kind ("rates with no length"). Recommendation: (b) for the row mark, (c) for the list.
The edge's projection row already carries `rate` (with its citation and confidence), so either
needs no new data.
