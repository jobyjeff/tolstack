---
type: chore
priority: med
status: resolved
area: topologies/v2
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261122_v2_carries_the_ten_citations_v1_already_has_and_its_own_stop_stacks.md
class: citation_authoring_gap
defer_until: 2026-12-24
resolution: deferred 2026-11-25 (triage) -- med beyond BUDGET=3 | woke 2026-12-10 -- date trigger passed; re-triage | re-deferred (triage 2026-12-10): med beyond the 3-handoff budget | resolved 2026-12-11 (the_fresh_reads_sure_findings_are_entered_in_the_model): F5 landed, v2 has no untraced workbook band left; v1 is frozen
---

# Two of the "ten citations" v1 holds are untraced workbook bands, and two table drawings differ

The handoff's table named a drawing per edge. v1's edges of those ids hold:

| v2 edge | table says | v1 actually cites |
|---|---|---|
| `pitch_arm_link_hole_to_clocking_hole` | 215071-001 | workbook `260825_End_Stop_JC.xlsx` B26, `untraced`, known-provisional (its own comment says it needs correcting) |
| `pitch_link_length` | 213862-002 | workbook `260825_End_Stop_JC.xlsx` B31, `untraced` |
| `tan_link_length` | 212956-005 | 213863-004-A (the link body's drawing), traced |
| `tan_link_mount_overall_height` | 215175-002 | 215198-A, traced |
| `piston_head_lower_face_flatness` | 214699-002 | 214699-002, `inferred` (flatness read as +/-0.025) |

All ten were copied exactly as instructed, confidence kept, so v2 now has
two `untraced` bands. They are the open work: read 215071-001's link hole to clocking
holes and 213862-002's centre distance from their drawings and replace the
workbook bands on v2 (and v1). Until then these two are gaps by the repo's
rule, not citations.

## Strategy disposition, 2026-12-11 (burndown #8)

V2's half is batch 2's (F5); v1 is frozen. Close when F5 lands.

## Resolved 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`)

F5 has landed. v2's `pitch_link_length` now cites 213861-002's ⌖ Ø0.15 B about the basic 106.0, as ±0.075, traced. That is the callout `pitch_link_race_bores` carries. The other workbook band, `pitch_arm_link_hole_to_clocking_hole`, left v2 on 2026-12-01. So v2 has no untraced workbook band from this table. v1 keeps both, because it is frozen, as the 2026-12-11 disposition says.
