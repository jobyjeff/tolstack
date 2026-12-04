---
type: chore
priority: low
status: open
area: topology/v1 hub
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
---

# v1's three hub workbook edges can cite 212966-006

v1 (`topology_vpa_pitch_linkage.json`) carries the hub's chain from datum A to
the tangential link mount's seat face as three workbook rows, each
`untraced`, nominal 0 (variation only):

| v1 edge | workbook | width | 212966-006 callout | band |
|---|---|---|---|---|
| `hub_lower_to_top_bearing_flange` | B43 | 0.20 | sheet 2, SECTION A-A, zone D4: `103.35 ±0.10` | ±0.10 |
| `hub_top_flange_to_top_deck` | B44 | 0.10 | sheet 3, DETAIL D, zone G12: `18.00 ±0.05` | ±0.05 |
| `hub_top_deck_to_tan_link_mount_seat` | B45 | 0.10 | sheet 3, DETAIL AA, zone G5: `12.05 ±0.05` | ±0.05 |

Every band is the sheet's, so a citation changes no number. v2 cites all three
(the last two under the same ids) since the hub-chain handoff's review round 2;
v2's own A node is `hub_main_bearing_seat_face`, v1's `hub_lower_bearing_flange`.
212966-006 is another dash than v1's modelled hub (214373-002), the same
standing v2's citations carry. B45's note says the row "spans two owners"; on
the sheet it does not: 12.05 is the hub's own, from the top of its boss to F.

What would close it: copy v2's three source refs onto v1's rows (keeping v1's
nominal-0 reading or moving to the printed nominals, which is the v1 studies'
call), and re-pin whatever reads v1's traced ratio.
