---
type: chore
priority: low
status: deferred
area: topology/v1 hub
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
class: citation_authoring_gap
defer_until: 2027-01-03
resolution: triage 2026-12-04: low deferred by default (30d); class has no program, so a date
---

# v1's two hub workbook edges below the deck can cite 212966-006

> **Rewritten 2026-12-03 (review round 3).** As first filed this named three
> v1 rows and matched B45 to DETAIL AA's 12.05 by width. Width is not
> identity: `WORKSHEET_endstop_vision_baseline.md` row 45 reads B45 as "hub
> top deck to tan link mount", a span across the hub and the mount whose
> mount half is 215175-001's, and the 12.05 is the hub's alone. B45 is dropped
> here; v2 no longer reuses its id either (`hub_tan_link_mount_seat_to_top_deck`
> runs from F up to the top of the boss, the other way).

v1 (`topology_vpa_pitch_linkage.json`) carries two rows of Jeff's workbook
on the hub as `untraced`, nominal 0 (variation only). 212966-006 has a
callout of each one's width on the features its names describe:

| v1 edge | workbook row | width | 212966-006 callout | direction on the sheet |
|---|---|---|---|---|
| `hub_lower_to_top_bearing_flange` (`hub_lower_bearing_flange` → `hub_top_bearing_flange`) | B43, "hub lower bearing flange (a-datum) to top bearing flange" | 0.20 | sheet 2, SECTION A-A, zone D4: `103.35 ±0.10`, datum A's plane up to the floor of the Ø 132.073 top bearing bore | from A up: the edge's own direction |
| `hub_top_flange_to_top_deck` (`hub_top_bearing_flange` → `hub_top_deck`) | B44, "hub top bearing flange to hub top deck" | 0.10 | sheet 3, DETAIL D, zone G12: `18.00 ±0.05`, the bore floor up to the top of the Ø 215.900 boss | from the floor up: the edge's own direction |

- **B43.** The worksheet's row 43 already named the 103.35 as the candidate
  and left open which two faces it spans. Its extension lines settle that:
  datum A's plane and the top bearing bore's floor, which the hub assembly's
  mesh puts 103.35 apart (faces 1105, 753). This is the stronger match.
- **B44.** The worksheet's row 44 named a different candidate, sheet 2's
  `4.81 ±0.05` (the flange thickness at the rim). The 18.00 ±0.05 runs between
  the two faces B44's words name, if "top deck" is the top of the boss: that
  reading is the agent's, not the workbook's, and Jeff's word on what "top
  deck" means would settle it.
- **Tracing either makes v1's nominal non-zero.** v1 reads both as variation
  about zero; the sheet's nominals are 103.35 and 18.00, each in its edge's own
  direction, so a v1 study crossing them from A upward adds them. Whether v1
  keeps its nominal-0 reading with a cited band, or takes the printed nominal,
  is the v1 studies' call.
- v2 cites both (2026-12-03), under a new id for the first (v2's datum A node
  is `hub_main_bearing_seat_face`) and v1's id for the second.

What would close it: copy v2's two source refs onto v1's rows, decide the
nominal, re-pin whatever reads v1's traced ratio; and for B44, a word from
Jeff on "top deck".
