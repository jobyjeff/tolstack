---
type: bug
priority: med
status: open
area: feature-identity/blade root
reporter: agent
needs: jeff
ask: In the annotator, take or reject the suggested faces for blade 1's inboard bearing race; your binding sits on the outboard seat
found_by: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
todo: 20261214T044349_x4xdpf
---

# Blade 1's inboard race is bound on the outboard seat's faces

`blade_root_inboard_bearing_race` carries Jeff's binding of 2026-12-09
(event 0210). It names faces 4033/4034 of the design blade's mesh
(`bb3745d2`): the r 41.26 land at x 176.3, the outboard seat's surface.
The race is 70.8 mm inboard of that, on the inboard fitting 211395-007. Its
frame therefore sits on the outboard seat, and on another blade's occurrence.

The raceway on the hub side (`blade_inboard_bearing_outer_raceway`) takes its
frame from this one across the fit ("mate"), so it carries the same miss.

Proposal 0190 names blade 1's own race land (`a8845282`, faces 1072/1073, r
32.492 at x 104.50 to 108.50, the land the DETAIL B fillet blends from). It
shows in the race's form as a suggested correction. The agent path refuses a
second proposal of the same faces.

**No number waits on this.** Since 2026-12-11 the blade's hinge is the line
through its two bearings, and that line's inboard point is read off the outer
race's outside, which is framed on the posed occurrence. What this binding
still drives:

- the race's frame and the raceway's mate frame on the page;
- the frame of the held fit `blade_root_inboard_race_on_outer_raceway`
  (zero by Jeff's ruling, so it contributes nothing);
- the two profile rows' frames, once a profile rule exists
  (`ISSUE_20261211_a_races_profile_to_its_axis_has_no_rule_and_jeff_ruled_it_a_radial_band.md`).
