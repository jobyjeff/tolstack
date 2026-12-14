---
type: feature
priority: low
status: deferred
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: one_callout_two_edges
found_by: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
defer_until: 2027-01-13
---

# The lugs and the mount's bore carry a whole position band on one of two per-datum edges

Since 2026-12-11 a feature placed by one callout from several datums, written as
an edge from each, moves per datum (`body_propagation.datum_placed`,
`datum_share`): A places what moves it along A's normal, B what moves it
across B's axis. That reading is switched on only for the features that carry a
support of a joint drawn as a line: the hub's two blade bores, and from B the
mount's fastener holes.

The same shape, or a single-datum position from one of its datums, is on four more features of v2, each still read the old way:

| feature | its per-datum edges | in the study |
|---|---|---|
| `pitch_plate_link_flanged_bushing_bore` | `pitch_plate_link_flanged_bushing_radius` (B), `pitch_plate_link_flanged_bushing_height` (A) | `_height` only |
| `pitch_plate_tan_link_flanged_bushing_bore` | `pitch_plate_tan_link_flanged_bushing_radius` alone, from the spindle (a datum of the link lug's pair) | it is the row |
| `gas_spring_piston_fastener_clocking`, `pitch_plate_pilot_in_piston_id` | one edge each from a datum of the lug's pair (`pitch_plate_pilot_to_piston_fasteners`, `piston_body_id_datum_to_flange`) | not rows |
| `tan_link_mount_bore` | `tan_link_mount_height` (A, the face), `tan_link_mount_pilot_to_bore` (B) | `tan_link_mount_height` only |

Measured, with the reading switched on for all of them (a scratch build on
2026-12-11):

- `pitch_plate_link_flanged_bushing_height` 0.157368 -> 0.155547 at -7;
- `pitch_plate_tan_link_flanged_bushing_radius` 0.030884 -> 0.025622;
- `tan_link_mount_height` 0.031066 -> 0.017242.

In each case the other datum's share sits on an edge that is not a row, so
the study would lose it.

**The question.** Should each feature read per datum, with both edges as study
rows (the two shares add back to the band, less the turn about the feature's
own axis)? Or should the one study row keep carrying the whole band?

**Recommendation:** per datum, with both rows. The single row overstates
nothing, but it attributes the whole band to one datum. The one-per-callout
reading is what the hub's bores now do, and two readings of one shape is the
drift this repo keeps paying for.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13.
