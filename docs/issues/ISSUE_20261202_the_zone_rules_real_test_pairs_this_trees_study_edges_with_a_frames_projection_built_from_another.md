---
type: bug
priority: low
status: resolved
area: tests
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261201_a_callout_or_a_fit_is_a_zone_on_a_features_freedoms.md
handoff: docs/sessions/HANDOFF_20261202_a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click.md
class: checkout_dependent_red
resolution: triaged 2026-12-02 (triage): one class-scoped handoff for the four [real] readers of the shared projections -- handoff completed 2026-12-02 -- closed automatically by dispatch when handoff `a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click` moved to completed/; not independently verified.
---

# The zone-rules `[real]` test pairs this tree's study edges with a frames projection built from another

`tests/test_zone_rules.py::test_real_every_study_edge_returns_a_zone_or_a_gap`
reads the main checkout's `data/projections/feature-geometry/frames.json` by
absolute path and asserts `set(zr.study_edges(model, STUDY)) ==` the
projection's `edges`. Nothing checks which tree built that projection.

So any change to the end-stop study's edge set -- a contributor added, a chain
study's edge renamed, a stop's `axial_stack` changed -- turns this test red on
the branch that made it, on its review's merged tree and on `integration`,
until someone rebuilds `frames.json` in the main checkout (which only happens
at the batch merge). The red is the missing gate's, not the diff's. The same
shape as `ISSUE_20261103_the_contact_suggestions_real_test_pairs_this_tree_with_a_projection_built_from_another.md`
(the overlay's "A gap edge renamed, added or removed reddens a PYTEST `[real]`
test that has no freshness gate").

**Fix shape:** read the projection's provenance stamp
(`scripts/projection_provenance.py`) and skip, naming the tree, when the
projection was not built from a tree containing this one's topology files; or
drop the set-equality assertion and keep only "every study edge returns a zone
or a gap", which needs nothing from the projection beyond its records.

Found in review of `a_callout_or_a_fit_is_a_zone_on_a_features_freedoms`
(2026-12-02).
