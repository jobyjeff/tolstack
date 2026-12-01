---
priority: med
depends_on: [the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page]
model: opus   # topology and study authoring from a catalog and two sheets
hitl: false
---

# HANDOFF 2026-11-30 — the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets: the piston's tilt in its two guide rings becomes a cited term, or a named gap

Source: strategy burndown #6, 2026-11-30, replacing the ask on
`docs/issues/ISSUE_20261103_the_bushing_tipping_term_needs_the_slydring_and_piston_body_bands.md`
(read it whole: the term, its lever and why it matters at the stops). It
asked Jeff for three documents; all three are on disk. Baseline: trunk plus
the 11-30 chain through its walk (v2 then cites 214700-002 and 213668-002).
Scope: `docs/tolerance_stacks/hardware_entries.json` (one entry),
`docs/topologies/topology_vpa_end_stop_v2.json` and its map layout, the v2
kinematic study and the two end-stop studies' declarations, crops, the tests
that pin them. Do NOT touch: v1's topology; `apps/`; Jeff's binding log
`C:\workspace\tolstack\data\inbox\feature-identity\` (never written).

## What is on disk

- The guide ring: `GR04WB328AT11`, `not_transcribed` in
  `docs/tolerance_stacks/hardware_entries.json`. Its catalogue is
  `C:\workspace\tolstack\data\inbox\specs\trelleborg_aerospace_gb_en.pdf`
  (there since 09-04; Table I lists the GR0_W piston bearing, 1/16 in wall,
  against AS4716 dash 328). `AS4716.pdf` and `SAE_AS4716_Glands_RevC (2).pdf`
  are in the same folder.
- The piston body's outside diameter: 214700-002-A, edge
  `piston_body_id_datum_to_od` (cited by `v2_cites_the_sheets_already_read`).
- The spacing of the two ring seats (the lever): 213668-002, edge
  `gas_spring_mount_seat_to_bushing_bore` (cited by the same handoff).
- Not checked: whether the catalogue gives the ring's inside diameter a band.

## Deliverables

1. **The ring is transcribed** as a spec event with its three outcomes kept
   apart: a value, an absence, an unreadable. Decode the part number against
   Table I and AS4716-328; cite page and table.
2. **The clearance is a gap between two cited diameters** (ring inside, piston
   outside), and the lever is the cited seat spacing. Where the catalogue does
   not band the ring, the gap stays valueless and says so. Nothing is derived
   from a mesh or recalled.
3. **The tilt is a term of the v2 study and of both end-stop studies**, with
   its sensitivity taken from the existing sweep where the sweep has it, and a
   named gap where it does not. The fold is not a solver.
4. **It is seen**: the new rows in each study's grid, open to their sources.

## Definition of done

- Rebuild the projections in the main checkout first; then the tiers the
  repo's table gives a tactical session.
- The lesson tables blade pitch at both stops and travel between the stops
  before and after, term by term for the new rows. A number that moved is a
  finding for Jeff, stated, never tuned.
- The served page looked at before the lesson is written: the study's grid
  with the tilt rows, at two widths; shots in
  `docs/sessions/lessons/shots/<slug>/`.
- Lesson (`docs/sessions/lessons/LESSONS_20261130_the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets.md`):
  what the catalogue gives and lacks; the before/after table; the binding
  log's before/after count and hash.
