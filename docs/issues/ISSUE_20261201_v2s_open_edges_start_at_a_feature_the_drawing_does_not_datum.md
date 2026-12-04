---
type: feature
priority: med
status: resolved
area: topology/v2 structure
audience: strategy
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_v2_cites_the_sheets_already_read.md
strategy: docs/strategy/BRIEF_20261201_what_v2_cites_where_its_sheets_state_a_size_not_the_number_the_edge_asks_for.md
handoff: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
resolution: triage 2026-12-01: brief BRIEF_20261201_what_v2_cites... (question 3) | burndown #7 2026-12-02 (strategy): Decided in three parts. The hub: option 1, its edges rooted on 212966-006's datums, tonight in `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`; that the mount's pilot boss is tied to the bearing axis by nothing but a perpendicularity goes to Jeff on the review page. The piston body: option 1, staged with night 3 only if the composed study lists a row waiting on it. The rest: option 3, open until a study reads them. The two smaller items (the clevis face's profile, ISO 2768-mK not in the specs inbox) stay here. -- handoff completed 2026-12-04 -- closed automatically by dispatch when handoff `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount` moved to completed/; not independently verified.
---

# Nineteen v2 edges stay open because they start at a feature the drawing does not use as a datum

> **Burndown #7, 2026-12-02 (strategy).** Decided in three parts. The hub: option 1, its edges rooted on 212966-006's datums, tonight in `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`; that the mount's pilot boss is tied to the bearing axis by nothing but a perpendicularity goes to Jeff on the review page. The piston body: option 1, staged with night 3 only if the composed study lists a row waiting on it. The rest: option 3, open until a study reads them. The two smaller items (the clevis face's profile, ISO 2768-mK not in the specs inbox) stay here.

The handoff read every sheet in hand for 36 open v2 dimensions. 17 took a
callout. 19 stayed open. Most of the 19 are not missing data. The edge joins
two features, and each of them is toleranced to a third feature: the
drawing's datum. So a band between the two would add two zones, which is a
derivation the handoff forbids. The model was authored as a star from the
feature that seemed to locate the part, and on several sheets the datum is a
different feature.

| part | the model's star centre | the drawing's datums | edges left open by it |
|---|---|---|---|
| 214700-002 piston body | `pitch_plate_pilot_in_piston_id`, the Ø 41.072 bore (named "inner diameter datum") | A the flange face, **B the outer cylinder** Ø 47.574, C the Ø 40 boss | `piston_body_id_datum_to_fasteners`, `_to_head_boss`, `_to_head_seat` |
| 213668-002 gas-spring mount | the Ø 220.37 locating boss, the Ø 58.458 cover boss | A the base face, B the Ø 50.77 bushing groove | `gas_spring_mount_boss_to_fasteners`, `_cover_boss_to_flange`, `_cover_boss_to_fasteners` |
| 215198 (the mount, inside 215175-001) | the attachment bore and the fastener rings, joined to each other | A the base face, B the Ø 215.95 pilot bore | `tan_link_mount_fasteners_to_bore`, `_gas_spring_fasteners_to_fasteners` |
| 212966-006 hub (another dash) | `hub_spindle_bore_axis`, the Ø 215.900 boss | A, B the main bearing bore Ø 202.140, C; the boss is only `⊥ Ø0.05 F` | `hub_boss_to_tan_link_mount_fasteners`, `hub_blade_axis_offset` |
| 214698-002, 214958-002, 214699-002 heads and cover | the pilot bore and the fastener ring, each to the stop face | each sheet's A (a seat or flange face); the stop face carries no frame | `piston_head_upper_pilot_to_step_face`, `_fasteners_to_step_face`, `piston_cover_pilot_to_end_stop`, `_fasteners_to_end_stop`, `piston_head_lower_pilot_to_feather_stop` |

Each edge's note says what its sheet gives.

**Options:**

1. **Re-root each star on the drawing's datum features** (for example the
   piston body's edges from its outer cylinder and flange face). Then most of
   the 19 take a single callout. The cost is new nodes on the datum features,
   new edges, and dropped ones. Any id v1 shares cannot change its ends
   (`check_shared_ids`).
2. **Keep the stars and accept the two-zone sum as a declared composition**:
   a rule in the SOP for when two frames on one datum may be added, and how.
   That is a fold over two terms, which is already allowed, written as a
   chain through the datum node rather than as one edge.
3. **Leave them open.** The study reads few of them today. The tipping handoff
   reads `piston_body_id_datum_to_od` and `gas_spring_mount_seat_to_bushing_bore`,
   which are both cited.

**Recommendation:** option 1 for the piston body and the hub. On those two
parts the mismatch also changes what the edge means. The piston body's
outer cylinder is what the guide rings ride on. On the hub, the boss the
mount pilots on is tied to the bearing axis by nothing on 212966-006, and
that is worth Jeff's eye whatever the model does. Option 3 for the rest
until a study needs them.

Smaller items from the same reading:
- `tan_link_mount_bore_to_sealed_bushing_seat`: 215198-A DETAIL B has a
  `⌓ 0.3 A B C` on a face inside the clevis, and the plan view does not show
  which face it is. A section through the clevis, or Jeff, would settle it.
- `pitch_link_straight_bushing_bore_to_end` and its tan-link twin: the end
  faces fall to the title block's ISO 2768-mK, and that table is not in
  `data/inbox/specs/`.
