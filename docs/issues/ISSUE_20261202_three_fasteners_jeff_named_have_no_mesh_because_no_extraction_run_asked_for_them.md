---
type: chore
priority: low
status: deferred
area: meshes / rotorkit extraction
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
class: binding_on_an_undrawn_mesh
defer_until: 2027-01-03
resolution: triage 2026-12-04: low deferred by default (30d); class has no program, so a date
---

# Three fasteners Jeff named have no mesh, because no extraction run asked for them

Jeff, 2026-12-02, on the NAS1153E14D: "I'm not sure why it is missing from your
model, it should have been in the full propulsion assy step file." It is in the
file. What it is missing from is `data/meshes/`, and the reason is measured:

- Every `assembly_extract_*` run of the 217755-001 A.1 STEP in
  `C:\workspace\rotorkit\data\runs\` lists the product among its 1509 in
  `products.json` (three instances of NAS1153E14D, named `NAS1153E13D.2`, one in
  each mount's collector).
- `report.json`'s `requested` list is what gets tessellated and installed, and
  no run has ever requested `NAS1153E14D`, `NAS6304U10D` or `NAS8703DU8`.
  Extraction is on demand, per product; nothing dropped them.

So the 3D pane draws none of the three, and their shank nodes cannot be bound or
proposed. One extraction run requesting the three products (rotorkit
`scripts/extract_assembly_parts.py`, the 2026-11-08 run's form; its XCAF read
took about 65 minutes) would install them; then each part's `occurrence` and a
`part_mesh_aliases.json` row follow, as for the 214936-002 today. The
occurrences to pick: the screw at
`217755-001/prd-e-03300520.1/prd-e-02954553.1/NAS1153E13D.2`, the arm bolt at
blade 1's `.../P1-215071-001.1/NAS1581C3T8.1`, and the two clocking bolts in
blade 1's `P2-211587-001.1` and `.2` collectors.

The pitch arm issue's sixth question (a mesh for NAS8703DU8) is the same ask.
