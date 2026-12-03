---
type: feature
priority: high
status: resolved
area: topology/kinematic_study
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261130_the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets.md
strategy: docs/strategy/BRIEF_20261201_what_v2_cites_where_its_sheets_state_a_size_not_the_number_the_edge_asks_for.md
handoff: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
resolution: triage 2026-12-01: high, a ruling no tactical session may make; brief BRIEF_20261201_what_v2_cites_where_its_sheets_state_a_size... (question 1) | burndown #7 2026-12-02 (strategy): Ruled by Jeff 2026-12-02 (forge note 20261202T173820_lb9fv7): option A, the spacing measured from CAD under the general profile note, and the ring wall's +0/-.002 in reference dimension may be used. `the_december_2_rulings_are_entered` authors the inputs; `a_shaft_held_at_two_places_takes_its_axis_from_both` forms the tilt as clearance over spacing. | resolved 2026-12-02 (the_december_2_rulings_are_entered): option A on Jeff's ruling -- the rings' bore (groove less two walls, inferred), the body's cylinder and the spacing 28.06 +/-0.5 (note 12) are on the slide's ends; the tilt is the two-support rule's
---

# The bushing-tipping band needs a ruling on the rings' spacing and on the catalogue's reference-only wall

> **Burndown #7, 2026-12-02 (strategy).** Ruled by Jeff 2026-12-02 (forge note 20261202T173820_lb9fv7): option A, the spacing measured from CAD under the general profile note, and the ring wall's +0/-.002 in reference dimension may be used. `the_december_2_rulings_are_entered` authors the inputs; `a_shaft_held_at_two_places_takes_its_axis_from_both` forms the tilt as clearance over spacing.

The gas-spring bushing tipping term is a row of
`kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json` since
2026-12-01 (edge `pitch_plate_slide_bushings_to_piston_body`, a `disk` on
`plate_slide.axis_a[0]`/`[1]`). P2 gives it a sensitivity of 144.7 deg/rad at
the −7 stop and 106.9 deg/rad at +72. **It has no band**, because both halves of
the band (a tilt: diametral clearance over the rings' spacing) rest on a reading
this repo has not ruled on:

1. **The spacing (the lever) is dimensioned nowhere.** 213668-002 sheet 2 gives
   each ring groove's width (2X 6.80 +0.06/−0.20) and diameter (Ø 50.77
   +0.03/0.00), not where they sit. 217755 sheet 6 DETAIL W balloons the rings
   and dimensions nothing. Note 5 makes the model the product definition, and
   note 12 is ⌓1 UNLESS OTHERWISE SPECIFIED. The handoff said the spacing was
   cited on edge `gas_spring_mount_seat_to_bushing_bore`. That edge cites the
   groove's diameter and squareness (⊥ Ø0.05 A), not a spacing.
2. **The ring's bore is printed nowhere.** The Trelleborg catalogue (spec
   library subject `GR04WB328AT11`) prints the 1/16 wall as ".063 in
   maximum" and a +.000/−.002 in tolerance captioned "for reference only". The
   installed bore is the groove less two walls.

## Options

- **A. Take the spacing from the model, banded by note 12.** The SOP's row for
  a model-defined surface under a general profile note allows exactly this:
  ±0.5 about the model nominal, `drawing`/`traced`, anchored to the note. The
  handoff that staged this work said "nothing is derived from a mesh", so it was
  not done here. Take the reference-only wall at `inferred`.
- **B. Keep the band a gap until Trelleborg's drawing of GR04WB328AT11 and a
  dimensioned 213668 arrive.** Honest, and it leaves the largest angular term
  unfolded.
- **C. A with a conservative lever:** the inner faces of the two grooves rather
  than the centres. This gives the largest tilt that uses no ring width, since the
  ring width is not printed either.

**Recommendation: A, centre-to-centre, at `inferred`, with the clearance as a
fold of its three cited inputs.** The inputs are 213668-002's groove, the
catalogue's wall at 2× and 214700-002's outer cylinder. They are folded by
`fold()`, not by hand. Its maximum reproduces the source workbook's
row-63 "0.18 mm based on TB tolerances", which is evidence this is the reading
the workbook's author made.

## What it would do (measured 2026-12-01 in scratch, not committed)

| | now | A, centres (≈28.06 mm) | A, outer edges (≈34.36 mm) |
|---|---|---|---|
| tilt band | — | ±0.00635 rad | ±0.00519 rad |
| −7: the term / worst / RSS | — / ±2.434 / ±1.039 | ±0.919 / ±3.353 / ±1.387 | ±0.751 / ±3.184 / ±1.281 |
| +72: the term / worst / RSS | — / ±0.861 / ±0.299 | ±0.679 / ±1.540 / ±0.742 | ±0.555 / ±1.415 / ±0.630 |
| travel, worst / RSS | ±1.836 / ±0.986 | ±2.091 / ±1.018 | ±2.044 / ±1.008 |
| S461-261 reach, −7 | −0.442 marginal | −1.361 marginal | −1.193 marginal |
| S461-261 reach, +72 | +1.140 pass | +0.461 pass | +0.585 pass |

The clearance behind both columns runs from −0.004 mm (all three parts at their
printed nominal limits) to +0.178 mm diametral. The spacings are mesh
measurements of `machined_213668` (the 2026-11-03 issue's groove faces), shown
only to size the decision.

Two smaller things that ride with it:
- The sweep tilts the slide axis about `plate_slide.point_a`, which is not
  between the rings. So the column is the tilt's sensitivity plus a small radial
  shift's (P2's offset sensitivity is about 0.05 deg/mm).
- The same clearance also lets the plate shift sideways without tilting. A
  study can hold one contributor per edge, so that row is not drawn. Its size
  is about 0.004 deg.

## 2026-12-02 — entered (handoff `the_december_2_rulings_are_entered`)

Jeff took option A ("yes fine to use your suggestion A (measure from CAD with
global surface profile). Also fine to use the +0/-.002" reference dimension for
the bushing thickness."). On `topology_vpa_end_stop_v2.json`:

- `gas_spring_mount_bushing_bore.size`: 47.5696 to 47.7012, `inferred`, folded by
  `fold()` from the groove (Ø 50.77 +0.03/0.00) less two Slydring walls
  (.061 to .063 in).
- `gas_spring_piston_body_od.size`: 214700-002's Ø 47.574 0.000/−0.051, `traced`.
- `gas_spring_mount_ring_groove_spacing`: 28.06 ±0.5, the model's centres under
  213668-002 note 12, `traced` (the SOP's general-note row), to a new node
  `gas_spring_mount_ring_groove_far`.

Bore max less body min is 0.178 and the nominal limits give a 0.004
interference: the check figures. The tilt is not folded here; the two-support
handoff forms it.
