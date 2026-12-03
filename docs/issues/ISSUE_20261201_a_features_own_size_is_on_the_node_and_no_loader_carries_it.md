---
type: feature
priority: high
status: resolved
area: topology loader, projection, viewer grid
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261201_every_fit_in_the_end_stop_study_cites_its_two_diameters.md
handoff: docs/sessions/HANDOFF_20261202_a_features_size_is_a_field_the_loader_reads_and_the_projection_carries.md
resolution: triaged 2026-12-02 (triage): loader, projection, crops scan and docs staged; the grid display is scope row S14's -- handoff completed 2026-12-02 -- closed automatically by dispatch when handoff `a_features_size_is_a_field_the_loader_reads_and_the_projection_carries` moved to completed/; not independently verified.
---

# A feature's own size is on the node, and nothing past the file carries it

Since 2026-12-01, 29 nodes of `docs/topologies/topology_vpa_end_stop_v2.json`
carry `size`: a dimension of the feature itself, such as a bore's or a
shank's diameter, with `nominal`, `min`, `max`, a `source_ref` and, for a
spec value, `library: {subject, field}`. Three more carry `size_gap`, the
reason no size is cited. Between them they cover every end of the
blade-pitch study's nine clearance fits and seven press fits. The fit rule
(scope row S5, `bore max minus pin min`) reads the two ends' sizes, and the
fit edge carries no clearance of its own. Jeff chose this shape in-session
over a structural edge per diameter: an edge needs two different features,
and a second "axis" node per cylinder is what `docs/DAG_TOPOLOGY.md`'s naming
rule forbids.

What does not carry it yet, because each was fenced from that handoff:

1. **The loader.** `tolerance_stack/topology.py` `Node.from_dict` keeps only
   dataclass fields, so `size` and `size_gap` are dropped without a word.
   `Node` needs `size: Optional[Dimension]` and `size_gap: Optional[str]`,
   refused together. A fit edge whose two ends both have a `size` should
   check that the pin's band sits on the pin's side. Until this lands, the
   rule table (`zone_rules.py`, handoff
   `a_callout_or_a_fit_is_a_zone_on_a_features_freedoms`) has to read the
   raw JSON, as `tests/test_topology.py::test_v2_each_fit_end_cites_its_own_diameter_or_names_its_gap`
   does.
2. **The projection and the grid.** `scripts/build_topology_projection.py`
   serialises the loaded `Node`, so the viewer never sees a size. The model
   grid lists edges, so none of the 29 cited diameters shows on the page or
   opens a crop. The grid's valued count moved only by the one edge the
   handoff also valued (44 to 45 of 88).
3. **The crops.** `scripts/build_viewer_crops.py` scans edges' and stack
   elements' `source_ref`s, not nodes'. Each `size.source_ref` already names
   a zone, or a bbox in its note, or a library row with a declared crop
   region, so a crop needs only the scan.
4. **The docs.** `docs/DAG_TOPOLOGY.md` should describe the two keys. For
   now the topology's own last note says what they mean.

Done when a size is a field the loader checks, the projection carries it,
the grid shows it under its feature with its crop, and the test reads it
through `load_topology` instead of the raw file.
