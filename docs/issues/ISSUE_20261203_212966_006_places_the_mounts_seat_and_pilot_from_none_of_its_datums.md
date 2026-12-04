---
type: bug
priority: high
status: open
area: topology/v2 hub chain
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
---

# 212966-006 places the mount's seat face and pilot boss from none of its datums

Both end stops are indexed to the blade-root bores (Jeff, 2026-10-29). The
hub's drawing ties the blade bores to its datums and leaves the two features
the tangential link mount sits on tied to nothing.

## What the sheet says, verbatim

- **The blade bores**, sheet 4, DETAIL F (5 PLACES): `Ø 92.030 0.000/-0.022`
  `⌖ Ø0.10Ⓛ A B C`, datum D, `5X INDIVIDUALLY` (zone C5); `Ø 106.310
  0.000/-0.025` `⌖ Ø0.10Ⓛ A B C`, datum E, `5X INDIVIDUALLY` (zone B12).
- **The datums**: A, `▱ 0.015` on the main bearing seat face (sheet 3, DETAIL
  E, zone E12); B, `Ø 202.140 ±0.015` with `⌭ 0.02` and `⊥ Ø0.015 A` (zone C9);
  C, `5X ⌓ 0.3 A B` on the blade-bore end faces, 188.50 basic from the axis
  (sheet 2, zone D9).
- **The mount's pilot boss**, sheet 3, DETAIL D (zone H9): `Ø 215.900
  0.000/-0.050` with `⊥ Ø0.05 F`. Nothing else.
- **The mount's seat face F**, sheet 3, DETAIL AA (zone F1): `⏥ 0.05`, the
  datum F box, and `12.05 ±0.05` from F to the boss's top. Nothing else.
- **The mount's fastener holes**, sheet 6, DETAIL M (10 PLACES): `Ø 5.50 ±0.10`
  `⌖ Ø0.10Ⓜ A B C`. These are tied.
- Note 6: `⌓ 1.6 ALL OVER`, with no datum, so it bounds form and not place.
  Note 8: "FOR COMPLETE DEFINITION THIS DRAWING SHALL BE USED WITH THE MODEL
  212966-006."

## What follows

- **Along the hub's axis**, nothing places F from A. The blade bores' axes are
  in a Ø0.10 zone from A; F, which the mount and so both stops stand on, is
  wherever the model puts it (109.30 above A on the mesh). The edge is
  `hub_main_bearing_seat_face_to_tan_link_mount_face`, open. This is the edge
  that moves both stops with the blade angle, and it has no value.
- **Across the axis**, nothing places the boss from B. The mount's radial
  place on the hub rides the boss (`hub_boss_in_tan_link_mount_pilot`, now
  0.050 to 0.130 loose), and the boss is held to the hub's own axis by the
  model alone. The edge is `hub_blade_axis_offset` (the boss to the blade bore), open.
- The fastener holes are tied to A B C, so the mount's clocking is held.

## For whoever takes it

Option 1: ask the hub's owner whether F and the boss carry a frame on
212966-007 (the dash the 214373-003 assembly lists, PRELIM sheets in
drawing-checker's inbox) or on a later revision of -006. Option 2: Jeff rules
a value for each (as he did on 2026-12-02 for the bearings), entered as
`assumed` / `ruled`. Option 3: read note 6's `⌓ 1.6` as the band, which it is
not (no datums). Recommendation: option 1 first, since the newer hub dash may
already say; then option 2 if it does not.
