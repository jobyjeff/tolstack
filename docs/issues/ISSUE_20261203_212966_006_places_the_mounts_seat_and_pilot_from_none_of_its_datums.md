---
type: bug
priority: med
status: deferred
area: topology/v2 hub chain
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
class: vpa_part_facts_missing
defer_until: 2026-12-18
resolution: triage 2026-12-04: needs the hub owner's frame for the boss or a ruling, a question for a strategy session to put; med beyond budget of 3, deferred 14d; class has no program, so a date
---

# 212966-006 places the mount's pilot boss from none of its datums

> **Rewritten 2026-12-03 (review round 2).** As first filed, this said the
> sheet also leaves the mount's seat face F unplaced from datum A. It does
> not: SECTION A-A's `103.35 ±0.10` (A to the top bearing bore's floor),
> DETAIL D's `18.00 ±0.05` (floor to the top of the boss) and DETAIL AA's
> `12.05 ±0.05` (top of the boss to F) place it, and v2 now cites all three.
> What remains is the radial half below. Priority lowered from high to med:
> the axial chain both stops move with is cited.

The tangential link mount pilots on the hub's Ø 215.900 boss. Nothing on the
hub's drawing ties that boss to the hub's own axis.

## What the sheet says, verbatim

- **The boss**, sheet 3, DETAIL D (zone H9): `Ø 215.900 0.000/-0.050` with
  `⊥ Ø0.05 F`. Nothing else.
- **The datums**: A, `▱ 0.015` on the main bearing seat face (sheet 3, DETAIL
  E, zone E12); B, `Ø 202.140 ±0.015` with `⌭ 0.02` and `⊥ Ø0.015 A` (zone
  C9); C, `5X ⌓ 0.3 A B` on the blade-bore end faces (sheet 2, zone D9).
- The `↗ 0.025 A B` runouts on sheet 3 are on the Ø 132.073 bore (DETAIL D)
  and the Ø 214.055 diameter (DETAIL E), not on the boss.
- Note 6: `⌓ 1.6 ALL OVER`, with no datum, so it bounds form and not place.
  Note 8: "FOR COMPLETE DEFINITION THIS DRAWING SHALL BE USED WITH THE MODEL
  212966-006."
- The mount's fastener holes, sheet 6, DETAIL M: `Ø 5.50 ±0.10` `⌖ Ø0.10Ⓜ A B
  C`. These are tied, so the mount's clocking is held.

## What follows

The mount's radial place on the hub rides the boss
(`hub_boss_in_tan_link_mount_pilot`, 0.050 to 0.130 loose), and the boss is
held to datum B by the model alone. The edge is `hub_blade_axis_offset` (the
boss to the blade bore), open.

## For whoever takes it

Option 1: ask the hub's owner whether the boss carries a frame to B on
212966-007 (the dash the 214373-003 assembly lists; PRELIM sheets in
drawing-checker's inbox) or on a later revision of -006. Option 2: Jeff rules
a value, entered as `assumed` / `ruled`. Option 3: read the fastener holes'
`⌖ Ø0.10Ⓜ A B C` as what locates the mount radially too, which it does only
if the holes, not the boss, carry the load. Recommendation: option 1 first.

> **2026-12-09 (handoff `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`).**
> Re-read for a frame on the boss: sheet 3's frames near it are `↗ 0.025 A B`
> on the Ø 132.073 bore (DETAIL D) and `↗ 0.050 A B` on the Ø 190.500
> diameter; the boss carries `⊥ Ø0.05 F` alone. The finding stands. It is now
> a named gap row of the composed study at both stops,
> `hub_blade_axis_offset`, whose new `open` field says it in words.

## Strategy disposition, 2026-12-11 (burndown #8)

Batch 2's `four_open_rows_close_on_what_is_already_in_hand`, deliverable 2, reads 212966-007 for the boss's place or records the gap.
