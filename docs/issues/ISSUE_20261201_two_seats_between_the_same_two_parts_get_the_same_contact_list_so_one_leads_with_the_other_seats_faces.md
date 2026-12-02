---
type: bug
priority: low
status: deferred
area: contact suggestions
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs.md
defer_until: 2026-12-31
class: contact_engine_ignores_end_geometry
resolution: triage 2026-12-01: low, deferred by default 30 days (class program landed, so a date)
---

# Two seats between the same two parts get the same contact list, so one leads with the other seat's faces

Found by the review of handoff
`the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs`,
reading `data/projections/feature-identity/contact_suggestions.json` as rebuilt
from that branch.

That handoff gave v2 the first pair of seat nodes between the **same two
parts**: the pitch link's arm-end inner race (MS14101-3) is clamped between
the pitch arm's two tabs, so `pitch_link_lower_inner_race_near_tab_seat` and
`pitch_link_lower_inner_race_far_tab_seat` are both nodes on
`pitch_link_lower_inner_race` and `pitch_arm`. A seat node is paired flat on
flat between its two parts (`interface_contact.node_pairing`;
`docs/ANNOTATION_SURFACE.md`, "A node two parts share gets a row too"), with
nothing telling the two seats apart, so both rows carry the same candidates in
the same order:

| rank | race face | arm face | gap (mm) | which seat it is (lesson's measurements) |
|---|---|---|---|---|
| 1 | 35 | 82 | 0.0076 | the far tab |
| 2 | 34 | 176 | 0.0098 | the near tab |

So the near tab's seat opens with the far tab's faces at the top of its list.
It is display and ranking only (nothing binds without Jeff's pick), but the
first row offered is the wrong surface, and a Take of it would bind face 82 to
the near tab's node.

One possible shape, for whoever takes it: when two seats share a pair of
parts, say so on both rows, or tell them apart by what their other edge ends
say (the near seat is the end of `pitch_arm_datum_a_to_tab_slot`, which
starts at datum A). Either way, the fix wants a test that plants two seats
between one pair of parts.

## Addendum 2026-12-02 — the same class on a gap edge: the clocking holes get the boss

Found by handoff `every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason`.
The pitch arm and the blade root share two v2 gap edges: `blade_root_boss_in_pitch_arm_bore`
(pin in bore) and `pitch_arm_clocking_fastener_clearance` (fastener pattern). Both pair
cylinder in cylinder, and both rows of `contact_suggestions.json` carry the same rank-1
candidate: the arm's bore (faces 253, 254) on the blade root's boss (1060, 1061, 6439,
6440, 6666, 6667), clearance 0.0149 mm. The clocking edge's own holes (the arm's 266,
267, 271, 272, now bound; the blade root's r 3.175 holes 6403 to 6406, 6572 to 6575 and
4558 to 4561) are never offered. The proposal for the blade root's clocking holes was
written from the model's note and the hole geometry instead. Same shape as the seats
above: an edge's ends name what they ask for (a hole of the pattern), and the engine
ranks every cylinder pair between the two parts the same way for both edges.
