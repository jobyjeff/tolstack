---
type: bug
priority: low
status: deferred
area: topology/v2 pitch arm
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
class: one_fact_written_twice
defer_until: 2027-01-13
---

# The pitch-arm bolt has one station for two tabs, and the slot is stated twice

**Fix in one line:** split `pitch_arm_bolt_shank_at_link_bore` into a near-tab
and a far-tab station on either side of the race, as the other three bolt
stacks do. Then say which of the two slot edges places the far tab.

**The bolt has one station where it needs two.**
- 215071 sheet 2 shows two tabs (2.50 ±0.10 and 3.22 ±0.15) and one callout,
  Ø 4.826 ±0.010, through both. So one bore node, `pitch_arm_link_bore`, is
  faithful.
- The bolt, though, is held at two places with the race between them:
  216231 sheet 4, SECTION H-H.
- v2 gives the bolt one station at "the link bore" and one at the race. The
  straightness edge `pitch_arm_bolt_shank_link_bore_to_race` therefore runs
  from a station that surrounds the race.
- Every other stack has three stations (bushing, race, bushing): both plate
  lugs and the tangential link mount.
- Jeff's rule is that a pin held at two places is a line through two points.

**The slot is stated twice.**
- `pitch_arm_tab_slot_width` (7.14 +0.05/0) joins the same two seat nodes as
  `pitch_link_lower_inner_race_width` (7.14 +0/−0.05). That is a loop of two
  values on one pair.
- The up-to-0.10 difference closes as the tabs flex under the clamp, and
  nothing in the model says which edge places the far tab.
- The mount end avoids this because its countersunk bushing floats.

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f11_arm_bolt_two_tabs.png`.

## 2026-12-12: signed needs_jeff, not fixed; set back to open

The blade's hit-list session
(`the_last_three_bodies_are_worked_down_the_hit_list`) was told to sign this
as what it is, not resolve it. It signed
`feature:pitch_arm_bolt_shank_at_link_bore` `needs_jeff`, with this issue's
question. Its value (NAS8703 ØD unplated, .1895/.1890) is right. The two
slot edges (`pitch_arm_tab_slot_width`, `pitch_link_lower_inner_race_width`)
and the shank's straightness span were each signed `checked` on their own
values. The `handoff:` back-link is removed and the status is `open` again,
so that handoff's Complete does not mark this resolved.

## Addendum 2026-12-12 (the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered): the station is split; the slot question remains

The first half is done: `pitch_arm_bolt_shank_at_near_tab` and
`pitch_arm_bolt_shank_at_far_tab`, with the race's station between, and two
straightness spans through it (216231 sheet 4 SECTION H-H, zone B5). Both
stations are signed `checked`. The fit stays one (a second would read
`second_pilot`;
`ISSUE_20261212_the_arm_bolts_far_tab_station_has_no_fit_and_its_spans_read_the_whole_bore.md`).

**What remains is the second half, and only that:** `pitch_arm_tab_slot_width`
(7.14 +0.05/0) and `pitch_link_lower_inner_race_width` (7.14 +0/−0.05) join
the same two faces, and which of the two places the far tab is not stated.
The question is written into `pitch_arm_tab_slot_width`'s note. Status stays
`open`.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13: the station split landed 12-12; only the slot-stated-twice question remains, a strategy call.
