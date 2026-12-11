---
type: chore
priority: low
status: closed
area: topology/v2, spec library
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
class: walk_small_findings
resolution: burndown 2026-12-11 (strategy): rows 1 and 2 are carried by the blade-root and slide issues, rows 3 and 5 need nothing, row 4 is below the model's resolution.
---

# Small findings of the December 2 rulings

Each row is small and none was the handoff's to settle.

| # | finding | where | what would close it |
|---|---|---|---|
| 1 | 216332's ⌖ Ø0.08 A B on the outboard bearing land is cited from `hub_blade1_root_bearing_bore` (`blade_root_bearing_to_pitch_arm_boss`). The land is now also the new `blade_root_outboard_bearing_seat` (213399-016's Ø 82.515), whose edge to the boss is left open so the frame is not counted twice | `topology_vpa_end_stop_v2.json` | the hub-chain handoff, when it splits the bearing node into the two supports, moves the frame onto the seat's edge or keeps it where it is, and says which |
| 2 | 213668-002 sheet 2 dimensions the base-end ring groove (Ø 50.77 +0.03/0.00) and not the far one; both grooves' widths are 2X 6.80. The mesh makes both r 25.387, and v2 reads the far ring's bore as the base one's | `gas_spring_mount_bushing_bore`'s note | a drawing that dimensions the second groove, or a ruling that the two are one callout |
| 3 | Spec event 0004 recorded NAS1151-1158's title as "OFFSET CRUCIFORM RECESS PAN HEAD, MACHINE SCREW"; the sheet's title block and figure are a 100° flush head. Event 0015 records the sheet's title and says so | `docs/spec_library/events/` | nothing: the fold now carries the right title; noted so a reader of 0004 is not misled |
| 4 | The STEP describes NAS8703DU8 as "CADMIUM PLATED"; the part number's U is passivated (sheet 3 CODE). The unplated ØD (.1895/.1890) is cited; the plated column's minimum is .1885 | `pitch_arm_bolt_shank_at_*` | a parts list or a Jeff answer on which finish is fitted, if the 0.0127 mm matters |
| 5 | The STEP's instance names disagree with their products again: NAS1153E14D's instances are `NAS1153E13D.2`, 214936-002's `NAS76A3-006P.1` | the two parts' `naming_note` | nothing for the model; the alias table records the product |

## Strategy disposition, 2026-12-11 (burndown #8)

Rows 1 and 2 are carried by the blade-root and slide issues, rows 3 and 5 need nothing, row 4 is below the model's resolution.
