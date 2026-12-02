---
type: chore
priority: low
status: deferred
area: tolerance_stack/zone_rules
reporter: agent
found_by: docs/sessions/HANDOFF_20261201_a_callout_or_a_fit_is_a_zone_on_a_features_freedoms.md
class: fact_read_in_two_places
defer_until: 2027-01-01
resolution: deferred 2026-12-02 (triage) -- low, deferred by default; the class has no un-landed program, so a date
---

# Which edges a kinematic study names is read in two places once the frames builder lands

`tolerance_stack/zone_rules.py` (2026-12-01) has `study_edges(model, study_path)`:
every edge a kinematic study's contributors name, plus the chain of every chain
study a `study_ref` or a stop's `axial_stack` refers to, walked by `traverse()`.
The frames handoff (`a_bound_feature_has_a_frame_a_footprint_and_a_length`,
unmerged when this was written) has the same rule as `study_edges(study_id,
topologies_dir)` in `scripts/build_feature_frames.py`, written independently the
same night. Both return the same 50 edges for the end-stop study today
(`tests/test_zone_rules.py::test_real_every_study_edge_returns_a_zone_or_a_gap`
asserts the set equals the frames projection's `edges`).

Two copies of one rule drift. Once both are on `integration`, have the frames
builder import `zone_rules.study_edges` (or move it to `tolerance_stack/topology.py`
beside `traverse`, which both read) and delete the script's copy.
