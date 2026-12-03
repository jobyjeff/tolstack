---
priority: high
depends_on: [the_december_2_rulings_are_entered]
model: opus   # topology authoring under cite-or-gap, read off drawings and meshes
hitl: false
---

# HANDOFF 2026-12-02 — the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount: the declared gap between the blade-root bores and the tangential link mount is authored

Source: scope row S10 of `docs/SCOPE_end_stop_feature_solver.md` (not
started), and Jeff's forge note `20261202T173820_lb9fv7` (2026-12-02) on the
blade root. Baseline: `integration` with `the_december_2_rulings_are_entered`
merged (it brings in 211395-007-A and 213399-016-A and authors the blade
root's two bearing seats). Scope: `docs/topologies/topology_vpa_end_stop_v2.json`
(v1's file only where an id is shared), the v2 study file's `stops` gap
entries, the model's map layout file if a new part needs a place, proposals
through `scripts/propose_bindings.py`. Do NOT touch `tolerance_stack/` (three
handoffs run there tonight), `apps/`, or write any binding event other than a
proposal.

## What is missing

`docs/topologies/kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json`
carries, under both stops, the gap "Neither stop is yet anchored to the
blade-root bores" (`study_id: vpa_pitch_linkage_hub_to_feather_stop`, declared
2026-10-29): no chain runs from the blade-root bearing bores, the hub datum
the blade angle is indexed to, to the tangential link mount's hub face, where
both stops' axial stacks begin. Read that note in full; it quotes Jeff.

## Deliverables

1. **The blade root as Jeff described it, 2026-12-02.** 216332 is a bonded
   assembly. The blade rides on two bearings on two metal fittings: the
   outboard fitting 213399-016 (outer bearing seat 82.515 ±0.01) and the
   inboard root fitting 211395-007, whose integral race takes slot-loaded
   balls that "roll up onto the large fillet radius, creating an angular
   contact bearing with zero clearance"; the fillet's profile is 0.04 to B
   (the pitch arm's seat). Jeff: for this kind of joint "ignore the tipping
   of each individual bearing axis, and instead model the pin/shaft/blade root
   axis as a line passing through two points". Author what that needs in the
   model: the two bearings as two supports of the blade on the hub, each with
   its seat on the blade side and its bore or race on the hub side, spaced
   along the pitch axis. The solver's two-support rule
   (`a_shaft_held_at_two_places_takes_its_axis_from_both`, running tonight)
   reads them; you author nodes, edges, fits and citations only.
2. **The hub's chain.** From those two bores on the hub to the tangential
   link mount's hub face and pilot: every dimension and fit between, each
   cited to its sheet or recorded as a gap naming the sheet that is missing.
   Find the hub's drawing in `C:\workspace\tolstack\data\inbox\drawings` and
   drawing-checker's exports; if it is not there, the chain is authored with
   gaps and the missing sheet is the first line of your lesson and an issue
   with `needs: jeff` saying exactly which drawing number to export.
3. **Replace the two gap entries** in the study's `stops` with the authored
   chain's study reference, or keep the gap with the narrower reason that is
   now true.
4. **Proposals for every new surface.** The hub's two bearing bores, the hub
   face and pilot under the mount, the blade root's two seats. Jeff:
   "I'm not sure we've bound all the surfaces for the blade roots in
   particular." Run `scripts/propose_bindings.py` for each, with a confidence
   and the basis in plain words. The 216332 mesh is the bonded assembly and
   carries more than one solid on one axis (the locating boss exists on
   solids 2 and 17); say which solid each proposal took and why.
5. **A list for Jeff**, `docs/sessions/lessons/BIND_20261203_hub_and_blade_root.md`,
   in the form of `BIND_20261202_end_stop_surfaces.md`: only the proposals
   that are medium or low confidence, each with its picture and its link.
   High-confidence ones are counted in one line at the top, not listed.

## Definition of done

- The model loads, the map draws the new parts, default pytest green in the
  main checkout after `scripts/rebuild_projections.ps1`, the two fast node
  tiers green.
- One shot of the map and one of the 3D pane with the two bearings' proposed
  faces lit, from a spare-port serve of your branch on a scratch data root, in
  the lesson's shots folder. Look at both before you write the lesson.
- Lesson: the chain as a table (edge, sheet, callout, cited or gap); every
  sheet that is missing; the span between the two bearings as the mesh has it.
