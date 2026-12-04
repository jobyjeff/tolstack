---
type: bug
priority: low
status: deferred
area: tolerance_stack/body_propagation
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_each_stop_is_a_contact_between_two_faces.md
class: absolute_threshold_on_scaled_geometry
defer_until: 2027-01-03
resolution: triage 2026-12-04: low deferred by default (30d); class has no program, so a date
---

# `FIRST_ORDER_DRIVER` sits exactly on the largest stop row's driver change

`tolerance_stack/body_propagation.py::FIRST_ORDER_DRIVER = 0.5`, compared with
`>` in `_first_order_notes` and `qualifier`. On the scratch rebuild of the merged
tree (`data/scratch/rv_stop1203/`), `gas_spring_mount_flange_to_end_stop` at
−7 has `contact.driver_change == -0.5` exactly, so it reads `first_order` only
because that float came out exact. Its siblings show the summation is not
always exact: `piston_head_upper_thickness` is `-0.25000000000000006` and
`piston_head_lower_thickness` is `-0.05000000000000002`. A re-ordered sum, or
a frame whose axis is a ulp off +Z, gives `0.5000000000000001`. That flips the row
to `past_first_order` with no change in the physics, and the row is the largest
contributor of the −7 travel stack (0.8639°).

The measurement behind the number is sound: linkage's re-solve is 0.86% off at
0.5 mm and 1.67% at 1.0, so 1% is about 0.6 mm (the lesson's table). The
defect is only that the threshold equals the measured row to the bit.

Fix shape: set the constant from the 1% crossing the measurement already gives
(about 0.6 mm), or compare with a relative tolerance. Add a test that pins
`gas_spring_mount_flange_to_end_stop`'s qualifier on the real projection, so the
next re-derivation cannot drift it silently.
