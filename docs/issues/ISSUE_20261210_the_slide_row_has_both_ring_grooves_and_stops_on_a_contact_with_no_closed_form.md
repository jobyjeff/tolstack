---
type: feature
priority: med
status: deferred
area: zone_rules / stop contacts
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261209_the_walk_reads_the_closing_study.md
defer_until: 2026-12-24
class: feature_model_gap
resolution: deferred (triage 2026-12-10): med beyond the 3-handoff budget, 14 days
---

# The slide row has both ring grooves and stops on a contact with no closed form

`pitch_plate_slide_bushings_to_piston_body` (the pitch plate's slide on the
piston body's outer cylinder, in the gas-spring mount's two Slydring grooves)
waited on 2026-12-09 for Jeff's tick on the second ring groove (`no_ring_span`).
He gave that tick on 2026-12-09 (event 0201). The row did not derive. On the
merged tree (`integration` `076158ec`, rebuilt 2026-12-10), at both stops, it
reads:

> `contact_no_closed_form`: at the minus7 stop: a axis_two_points zone that tilts a contact has no closed form here; expected one of ('slab', 'orientation', 'band', 'turn', 'none')

So the slide's zone (an axis held at two points, the two grooves) can tilt
the plate, and the stop contact's arithmetic has no case for that zone. The
page groups it as "being built". No lesson of 2026-12-09 took it up. The
surfaces handoff saw the reason change and said the change was Jeff's 0201,
not its own.

**Why it matters:** it is the one row Jeff's own tick was meant to close, and
it is the only stop-chain row left open. Its first cut has no figure either.

**Options:**

1. Give the contact a case for `axis_two_points`: take the worst tilt the
   two-point zone allows (the clearance over the groove span) and carry it to
   the contact ring the way a slab's tilt is carried. **Recommended**, because
   it is the closed form the other zones already follow.
2. Bound it by the slab case over the span and say the figure is an upper
   bound.

Needs a design call on whether the plate's tilt in its rings reaches the stop
contact at all, or is reacted by the spindle (`pitch_plate_spindle_bore_axis`).
That is why this goes to strategy.

## Strategy disposition, 2026-12-11 (burndown #8)

Kept: Jeff's answer of 12-10 frees option 1, but the slide ring as a third guide (the fresh read's F1) may change the zone and its drawing, 215256, is in neither inbox.
