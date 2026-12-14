---
type: bug
priority: low
status: resolved
resolution: resolved 2026-12-11 (the_fresh_reads_sure_findings_are_entered_in_the_model): re-noted as no joint, not retired: events 0003 and 0005 stand on it, ids are join keys, and its interface word stays the axis comparison
area: topology/v1
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
handoff: docs/sessions/active/HANDOFF_20261211_the_fresh_reads_sure_findings_are_entered_in_the_model.md
---

# v1 still says the pitch plate rides on the spindle

**Fix in one line:** retire v1's `hub_to_pitch_plate_spindle_coaxiality`, or
re-note it as no joint. The plate is guided by the piston body in the
gas-spring mount's Slydrings, not by the spindle.

Jeff, 2026-12-10: "The spindle doesn't interact with the gas spring/pitch
plate (though it is coaxial in CAD)."

**v1 contradicts that.** `docs/topologies/topology_vpa_pitch_linkage.json`
still has:
- `hub_to_pitch_plate_spindle_coaxiality`, a `cylindrical_slide` from
  `hub_spindle_bore_axis` to `pitch_plate_spindle_bore_axis`, noted "The plate
  rides on the spindle";
- feature-identity events 0003 and 0005 accepted on it (0005 ratifies
  proposal 0062, on the plate's Ø 41.04 boss half, face 487).

**v2 is clean.** No v2 edge joins the two nodes. In v2:
- `hub_spindle_bore_axis` is the hub's Ø 215.900 boss that the tangential link
  mount pilots on (212966-006, ⊥ Ø 0.05 F, no position to A/B/C);
- `pitch_plate_spindle_bore_axis` is 215735's datum B, the broken Ø 41.040 boss
  that pilots in the piston body's bore.

Neither is the spindle, which is the stationary shaft the VPA rod runs through
(217755 sheet 3, SECTION E-E). Both ids keep v1's word. Renaming them is not
asked for here, since ids are the join keys.

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f13_v1_plate_on_spindle.png`.

**Related (added by the review, 2026-12-10).** The same edge is already the
subject of `ISSUE_20261107_one_edge_only_should_claim_the_plate_slide_interface.md`
(deferred to 2027-01-07): its `cylindrical_slide` word is what `AXIS_INTERFACES`
judges as axes, and `test_real_the_hub_and_pitch_plate_coaxiality_is_judged_as_axes`
plus the annotate and browser suites depend on it, so retiring the edge is not a
note-only change. Item 2 of `ISSUE_20261103_linkages_plate_slide_still_joins_the_hub_and_the_plate.md`
(resolved) recommended keeping it as an axis comparison. Jeff's 2026-12-10
statement is the new evidence; whoever takes this takes that one with it.

## Resolved 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`)

`hub_to_pitch_plate_spindle_coaxiality` in `docs/topologies/topology_vpa_pitch_linkage.json` now opens "No joint.", quotes Jeff's 2026-12-10 statement, says neither end is the spindle, and says why the edge is kept. Its kind and its `cylindrical_slide` word are unchanged, so `ISSUE_20261107_one_edge_only_should_claim_the_plate_slide_interface.md` (deferred) is untouched. Nothing else in v1 changed except the row 7 note of `ISSUE_20261210_small_findings_of_the_fresh_model_read.md`.
