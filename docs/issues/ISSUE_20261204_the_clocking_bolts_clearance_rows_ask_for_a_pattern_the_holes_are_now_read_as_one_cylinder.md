---
type: bug
priority: med
status: resolved
area: zone_rules/fastener pattern
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_walk_reads_the_composed_study_and_prints_the_scope.md
class: zone_kind_cannot_express_the_callout
handoff: docs/sessions/HANDOFF_20261204_a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes.md
resolution: triage 2026-12-04: staged a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes with the ruled-zero issue (same module, same composed count) | fixed 2026-12-04 by a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes: a pattern on holes in two pieces reads two_supports and the detail names what the holes are; the arm's row now stops in the propagation (ISSUE_20261204_the_clocking_bolts_held_by_two_patterns_stop_the_arms_clocking_row_in_the_propagation.md), the root's on its holes' frame (ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md)
---

# The clocking bolts' clearance rows ask for a pattern; the holes are now read as one cylinder

Found on the merged tree (`integration` `3194db7b`, scratch rebuild, Jeff's log
through 0200). Two rows of the composed end-stop study stop at both stops:

| row | gap | detail printed |
|---|---|---|
| `pitch_arm_clocking_fastener_clearance` | `no_pattern_radius` | "its frame's source is 'bound'" |
| `blade_root_clocking_fastener_clearance` | `no_pattern_radius` | "its frame's source is 'mate'" |

Both fits now have both diameters cited (the December 2 rulings: the
NAS6304U10D shank in the arm's 2X Ø6.35 and in 216332's Ø6.350), so the
clearance is known. What stops them is `zone_rules._pattern`, which wants the
hole's frame to be a `pattern` with a `pattern_radius`. Since
`a_shaft_held_at_two_places_takes_its_axis_from_both` (2026-12-02),
`fit_face_set` reads the arm's two coaxial clocking holes as **one cylinder in
two pieces** (`pieces_of: coaxial_holes`, span 66.81), so the record's class is
`cylinder` and has no pattern radius. Two defects:

1. **The rule asks for a shape the fitter no longer produces.** The two holes
   sit on one line through the pitch axis; the bolts' clearance turns the arm
   about the seat's normal by clearance over the span, the same reading
   `pitch_arm_bore_to_clocking_holes` already uses (`two_supports`, 0.0257 deg).
   A pattern of two holes on a diameter is that line, so the rule could take
   `span / 2` as the radius, or route a two-piece cylinder to `two_supports`.
2. **The detail is not a reason.** `_why_no_frame` is called for a record that
   *has* a frame, so the page says "its frame's source is 'bound'", which
   explains nothing. The detail should say the holes read as one cylinder in
   two pieces, not a pattern.

Size, by hand: a clearance of c over a 66.81 mm span turns the arm by about
c / 66.81 rad, one degree of pitch per degree of turn: 0.0086 deg for every
0.01 mm of clearance. The clearance itself was not computed on this walk.
