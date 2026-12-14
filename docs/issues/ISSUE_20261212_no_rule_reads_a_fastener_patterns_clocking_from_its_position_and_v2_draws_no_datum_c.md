---
type: feature
priority: low
status: deferred
area: tolerance_stack/zone_rules
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261212_two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap.md
class: domain_rule_awaiting_strategy
defer_until: 2027-01-13
---

# No rule reads a fastener pattern's clocking from its position, and v2 draws no datum C

Since 2026-12-12, `hub_main_bearing_bore_to_tan_link_mount_fasteners`
(212966-006's 10X Ø 5.50, ⌖ Ø0.10Ⓜ A B C, sheet 6) has been an open row. It is
a `no_rule` gap where it used to be a quiet 0.000.

Its tube is on one hole. The mount is held by a seat, a pilot and this
pattern, so the pattern holds only the mount's clocking about the hub's axis.
The callout bounds that clocking relative to datum C. Two things are missing
to read it:

1. **A rule.** A position on N holes at radius r, read as the pattern's turn
   about its datum axis: about the callout's diameter over 2r, before any
   bonus (scope row O2 keeps Ⓜ at the stated size). At r ≈ 120 that is about
   0.10 / 240 rad ≈ 0.024°, an order of size, not a value.
2. **Datum C in v2.** 212966-006's C is the bore's end face (DETAIL F's
   18.25), which v2 does not draw
   (`LESSONS_20261212_the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered.md`).
   A clocking needs a clocking datum, and the hub has none in the model.

The blade bores are ⌖ A B C too, so the mount's clocking relative to blade 1's
bore turns the pitch plate about the hub's axis, which turns the blade. Its
gradient to pitch is computed nowhere today.

**Options.**

- (a) Add a `pattern_position` row to the rule table: a `turn` of half the
  diameter over the pattern radius, reached only where the third datum is
  drawn. Draw datum C in v2.
- (b) Leave the row open until a sheet or Jeff says how C is held.

**Recommendation: (a).** The turn zone and its propagation already exist
(the `fastener_pattern` fit row), so most of the work is the datum.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13: the rule is a strategy call; the row's own words on the page are item 2 of a_no_frame_row_says_why_it_has_no_frame (staged this sweep).
