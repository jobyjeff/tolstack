---
type: chore
priority: low
status: deferred
area: tolerance_stacks citations, topology/v1
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261201_every_fit_in_the_end_stop_study_cites_its_two_diameters.md
class: stale_name_after_identification
defer_until: 2027-01-01
resolution: deferred 2026-12-02 (triage) -- low, deferred by default; the class has no un-landed program, so a date
---

# 213862-002-A names the pitch link's bearing, and v1 and the worksheet still call it a placeholder

213862-002-A, the PITCH LINK ASSEMBLY drawing, is in drawing-checker's inbox
(run `20260922_154236_213862-002-A`). Its parts list reads: item 2,
MS14101-3, "BEARING, PLAIN, SELF-LUBRICATING, SELF-ALIGNING, LOW SPEED,
NARROW, GROOVED OUTER RING", qty 2. Its note 2 installs that bearing by
swaging per JPS00078. So both of the pitch link's eyes carry MS14101-3,
the narrow bearing.

Handoff `every_fit_in_the_end_stop_study_cites_its_two_diameters` closed this
in `docs/tolerance_stacks/hardware_entries.json` (MS14101-3's
`assembly_status` and both of its gaps). These places still call it the
repo's "loudest placeholder", and that handoff was fenced from them:

- `docs/tolerance_stacks/WORKSHEET_pitch_link_to_pitch_plate.md`, the intake
  table's row 1 ("The 213862-002 PITCH LINK ASSEMBLY drawing ... The
  **drawing** is the open half").
- `docs/topologies/topology_vpa_pitch_linkage.json` (v1), the element note
  at the "loudest placeholder" sentence.
- `tests/fixtures/topologies_before_the_fold/topology_pitch_link_to_pitch_plate.json`
  carries the same sentence. It is a fixture, so leave it as recorded.

The stacks that fold the eye (`pitch_link_to_pitch_plate`) may also carry an
`untraced` or placeholder confidence that the drawing now supports. Check
them while you are there.
