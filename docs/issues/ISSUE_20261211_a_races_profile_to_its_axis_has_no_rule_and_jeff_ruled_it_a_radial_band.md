---
type: feature
priority: low
status: open
area: tolerance_stack/zone_rules
reporter: agent
found_by: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
---

# A race's profile to its axis has no rule, though Jeff ruled it a radial band

Two rows of the blade-pitch study stop as `no_rule` at both stops:

- `blade_root_boss_to_inboard_bearing_race`: 211395-007's ⌓ 0.04 B on the
  inboard fitting's race fillet;
- `blade_inboard_bearing_outer_race_od_to_raceway`: 212475-003-B's ⌓ 0.040 B
  on the outer raceway.

Each edge already carries the band as a radial ±0.02. Its note quotes Jeff's
ruling, "a pure radial contact": an angular-contact race whose balls roll up
the fillet, zero clearance (forge note 20261202T173820_lb9fv7). The handoff
`the_blade_root_is_a_line_through_its_two_bearings` restated the ruling ("its
fillet's profile 0.04 to B a radial band") but built only the fit's zero. The
profile rule was left, because:

- the rule table reads profile only as a general note standing in for a ±
  (DAG_TOPOLOGY, "Out, by name", O3: a profile of a surface that is not a
  plane, a cylinder or a sphere is `no_rule`);
- both rows would then stop on their frame anyway. The blade's race is bound
  on the outboard seat's faces on another blade, and the raceway's frame is a
  mate of it (`ISSUE_20261211_blade_1s_inboard_race_is_bound_on_the_outboard_seats_faces.md`).

**What to build.** A rule, `profile_radial` or similar: a profile on an edge
from an axis to a surface of revolution about it, ruled radial, is the far
feature's centre within the profile's half-width across the near axis. That
is a `disk` with no tilt, the reading `ruled_band` gives an axis from an
axis.

**Expected size.** Each carrier of the hinge's inboard support then moves the
line by up to 0.02 at its point.
