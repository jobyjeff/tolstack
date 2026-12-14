---
type: chore
priority: low
status: deferred
area: topology/v1
reporter: agent
audience: strategy
class: v1_model_gaps
found_by: docs/sessions/HANDOFF_20261212_v1_is_worked_down_the_hit_list.md
defer_until: 2027-01-13
---

# v1 keeps values the sheets now in hand print differently, and one edge joins a face that does not touch the hub

v1 (`vpa_pitch_linkage`) was read line by line on 2026-12-13. The handoff let
that session correct citations, zones, notes and missing node sizes. It did not
change edge values: v1's numbers are the baseline v2 is compared to
(`tests/test_kinematic.py`, `V2_DIFFERS_FROM_V1` and the `REAL` pins), and moving
them moves those pins. So the session named each value in the edge's note and
left the value. These are the edges.

| edge (v1) | v1 carries | the sheet in hand prints | v2 carries |
|---|---|---|---|
| `pitch_link_length` | ±0.03, workbook B31, untraced | 213861-002 A.1 sheet 1 E7: ⌖ Ø0.15 B about the boxed basic 106.0 (±0.075) | ±0.075 |
| `tan_link_mount_height` (in v1's blade-pitch study) | no value | 215198-A sheet 2 B11: the Ø 12.290 bore's ⌖ Ø0.2 A B | ±0.1 |
| `hub_spindle_to_tan_link_mount_face` | no value | 212966-006-A sheet 3 H9: ⊥ Ø0.05 F | ±0.025, inferred |
| `piston_body_id_datum_to_od` | no value | 214700-002-A sheet 2 D8: ⌖ Ø0.2 A B | ±0.1 |
| `pitch_arm_radius` (in v1's blade-pitch study) | no value | 215071-C sheet 2 E10: boxed basic 50.00 from the Ø 64.030 bore, with ⌖ Ø0.13Ⓛ A B C | read on `pitch_arm_bore_to_link_bore`, which starts at the bore, not the root seat |

One line is signed `wrong`:

- **`hub_spindle_to_gas_spring_mount_face`** is a structural edge on the hub. It
  runs from the spindle axis to `gas_spring_mount_hub_face`. 213668-002 does not
  touch the hub. It seats on 215175 (Jeff, 2026-11-10, "mount on mount"; 217755
  sheet 5, SECTION G-G). The node's note is corrected. The edge's ends are not,
  because re-ending or retiring it changes the structure, and ids are join keys.

## The decision

Option 1: v1 takes these readings too. That moves v1's `REAL` pins and the
v1-versus-v2 table.

Option 2 (recommended): v1 stays a frozen baseline. These rows stay as named
notes, and the `wrong` edge is retired or re-ended in one structural handoff.
v2 already carries every reading here.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13.
