---
type: bug
priority: low
status: deferred
area: tolerance_stack/zone_rules
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261201_a_callout_or_a_fit_is_a_zone_on_a_features_freedoms.md
class: zone_rule_band_reading
defer_until: 2027-01-01
resolution: deferred 2026-12-02 (triage) -- low, deferred by default; latent (no spherical edge cites a play yet); the class has no un-landed program, so a date
---

# A ball joint's zone radius is its play band's half-range, not half its largest play

`tolerance_stack/zone_rules.py::_spherical` sizes the `spherical` row's `ball`
as `edge.dimension.half_range`: half of `max - min` of the radial play cited
on the gap edge. The row's own words are "the bearing's radial play from its
sheet".

A bearing sheet gives radial play as a range of a non-negative quantity,
and often one that does not start at zero (a `0.005 / 0.020` clearance class,
say). The ball centre's worst offset from its nominal seat is then half the
**largest** play, `max / 2` = 0.010, while `half_range` gives
`(0.020 - 0.005) / 2` = 0.0075 and narrows the zone without saying so. The two
agree only when the band is authored as `[0, play]`, or as `±play/2` about
zero, which is how the synthetic test writes it (`ball_a`: ±0.01 for
"radial play 0.02").

Latent today: no spherical edge of the end-stop model cites a play, so all four
are `no_play` gaps. It becomes a wrong number the day the first bearing sheet
is cited.

**Fix shape:** decide how a radial play is authored on a gap edge (a
non-negative `[min, max]`, the sheet's own words) and size the ball from
`max / 2`, with a synthetic test whose band does not start at zero. If the
authoring is meant to be `±play/2` about zero instead, say that in the rule
table's `size` column and refuse a band whose `min` is not `-max`.

Found in review of `a_callout_or_a_fit_is_a_zone_on_a_features_freedoms`
(2026-12-02).
