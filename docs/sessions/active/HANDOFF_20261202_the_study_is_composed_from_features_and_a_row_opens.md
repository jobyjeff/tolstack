---
priority: high
depends_on: [each_stop_is_a_contact_between_two_faces, the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount, a_high_confidence_proposal_stands_until_jeff_says_otherwise, a_features_size_is_a_field_the_loader_reads_and_the_projection_carries]
model: opus   # the study's numbers and the surface Jeff reads them on
hitl: false
---

# HANDOFF 2026-12-02 — the_study_is_composed_from_features_and_a_row_opens: "Blade pitch at the end stops" totals from the feature layer, beside the first cut, and each row opens to its parts

Source: scope rows S8, S13 and S14 of `docs/SCOPE_end_stop_feature_solver.md`.
Jeff, 2026-12-01: "The whole point was that this was a deterministic solver,
not something hand-calculated by agents, and the bound surfaces were inputs to
that." Baseline: `integration` with the four handoffs above merged, plus
`the_december_2_rulings_are_entered` (through the hub chain). Scope:
`tolerance_stack/kinematic.py`, `scripts/build_kinematic_projection.py`,
`scripts/build_feature_sensitivities.py` where the composition needs it, the
viewer's grid and the row's detail in `apps/viewer/`, tests. Page work is
limited to what S14 names (scope row O7). Do NOT touch `apps/annotate/` or
the binding log.

## Deliverables

1. **Compose the study (S8).** For the v2 study
   (`docs/topologies/kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json`),
   every row's contribution at −7 and +72 comes from `sensitivities.json` (the
   feature layer: frame, zone, lever arm, the sweep's sensitivities, run
   `vpa-pitch-p2-20261105-204957`), worst case and RSS through the one
   `fold()`. No row's parameter or band is attached by hand. A row the layer
   cannot derive is a gap with its reason (read each derived row's qualifier
   field: a zero from a face that locates no joint is the stop's contact
   row's to supply, never a zero contribution), and the total says how many rows it
   is missing and their first-cut sum, so a total with holes never reads as
   complete.
2. **The first cut stays beside it** (Jeff's standing decision, 2026-12-01):
   the study prints both totals and both checks against S461-261 (+70 at the
   feather stop, −5 at the low stop). First-cut figures on 2026-12-01: +72
   72.001 ±0.861 worst case; −7 −6.992 ±2.434 worst case, of which ±2.065 is
   the two axial stacks. Where the composed total differs, the lesson says
   which rows moved it, largest first.
3. **Re-solve what is past first order (S13).** Every row flagged by joint
   travel is re-solved through `python -m linkage.resolve`
   (`C:\workspace\linkage`, master) and prints the re-solved figure beside
   the linear one; the total uses the linear one and says so.
4. **A row opens to its parts (S14).** On the grid at
   `http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2`
   (after Jeff's merge), a study row opens to: its shift part and its tilt
   part in degrees at each stop, the lever arm, where its direction came from
   (bound by Jeff, chosen by an agent, from its mate), the callout as a crop
   on hover, and the first cut's figure. The study's header shows both totals
   and both checks. Tables, not sentences; everyday words; nothing on the
   page describes the page; every figure opens to what backs it.
5. **The "no value" and "no band on file" cells Jeff asked about on
   2026-12-01** ("nearly every parameter just says 'no value' under
   nominal/min/max ... 'no band on file' under all the alerts"): after the
   size loader and the rulings, count the grid's cells that still read either
   phrase, list them by reason in the lesson, and fix any that hold a value
   the page fails to show.

## Definition of done

- The composed study's two totals and two checks, with the count of rows
  derived / gap, in the lesson's first table.
- The merged page looked at with vision at 3840 × 2160 on a spare port with
  a scratch data root: the header, three rows opened (a tilt-led one, a
  two-support one, a stop), shots in the lesson's folder. Click around before
  the checks, per the repo's rule for a change to what the viewer draws.
- Default pytest green in the main checkout after
  `scripts/rebuild_projections.ps1`; the two fast node tiers; the browser
  runner with `--only` for each suite changed; mutation specs for new guards.
- Lesson: every row whose composed figure differs from the first cut by more
  than a factor of two, with the reason; what a sendable one-sheet summary
  (S14's last clause, night 3) would need that the page does not yet hold.
