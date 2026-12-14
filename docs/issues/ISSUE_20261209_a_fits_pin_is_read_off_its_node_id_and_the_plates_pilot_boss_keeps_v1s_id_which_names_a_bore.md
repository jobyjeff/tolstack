---
type: bug
priority: low
status: resolved
area: tolerance_stack/zone_rules
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261209_the_piston_body_is_held_in_the_end_stop_model.md
class: role_read_off_an_id
resolution: burndown 2026-12-11 (strategy): in `the_blade_root_is_a_line_through_its_two_bearings`: a role read before the id marks. -- handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `the_blade_root_is_a_line_through_its_two_bearings` moved to completed/; not independently verified.
handoff: docs/sessions/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
---

# A fit's pin is read off its node id, and the plate's pilot boss keeps v1's id, which names a bore

`pitch_plate_pilot_in_piston` is the pilot that holds the piston body across the
axis. Since 2026-12-09 both of its ends cite their diameters:

- the boss, Ø 41.040 ±0.025 (215735-A);
- the bore, Ø 41.072 ±0.025 (214700-002).

The fit rule still returns `no_pin`, "the ends read as hole and neither". The
reason is how it picks the pin: `zone_rules._role` matches marks in the node id
(`PIN_MARKS` `_od`, `shank`, `boss`; `HOLE_MARKS` `bore`, `holes`).

- The boss's node is `pitch_plate_spindle_bore_axis`, which contains "bore".
- The bore's node is `pitch_plate_pilot_in_piston_id`, which contains no mark.

Neither id can be renamed. Both are shared with `vpa_pitch_linkage`, and a shared
id must keep its meaning (`check_shared_ids`).

No row reads this fit today, so no number is wrong. A study that adds the pilot
would get a gap where the cited band is 0.082 (bore max less boss min).

**Options.**

- (a) Read the role from a field: `face.surface` plus a `role: pin | hole` on the
  node where its id is ambiguous.
- (b) Prefer the node's `name` ("pilot boss", "inner diameter datum") over its id.
- (c) A per-model override table.

**Recommendation: (a).** A field is checkable and a vocabulary constant. It turns
the id-matching heuristic into a fallback.

> **2026-12-09 (handoff `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`): three more fits, now rows of the composed study.**
> Both ends of each are cited, and each reads `no_pin`:
> `blade_root_outboard_seat_in_bearing_bore` ("seat" and "bore": neither and
> hole; 0.012 to 0.045 loose on 213399-016-A and MS27642-52),
> `blade_root_inboard_race_on_outer_raceway` (neither and neither; Jeff's
> ruled zero), and `hub_boss_in_tan_link_mount_pilot` (the boss keeps v1's id
> `hub_spindle_bore_axis`, so hole and hole; 0.050 to 0.130 loose). None of
> them moves a joint yet (see the blade-bearings issue's addendum of the same
> date), so no number is wrong today.

## Strategy disposition, 2026-12-11 (burndown #8)

In `the_blade_root_is_a_line_through_its_two_bearings`: a role read before the id marks.

## Addendum 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings): done, option (a)

A node may declare `fit_role: pin | hole` (`topology.FIT_ROLES`); the fit rule
reads it before any mark in the id (`zone_rules.fit_role`). Declared on six
v2 nodes: the outboard seat, the inboard race and the hub's boss (pins), the
raceway and the piston body's pilot bore (holes), and the plate's pilot boss
(pin). The three study fits now derive: the outboard seat in its bearing
(0.011581° at -7), the boss in the mount's pilot (0.015694°), and the inboard
race on its raceway, held: Jeff ruled the fit zero on the edge itself, which
`ruled_zero` now reads for a fit as it did for a dimension. The plate's pilot
in the piston body reads as a fit too; no study row carries it. One guard
came with it: the walk outward from a support follows press and transition
fits only (`body_propagation.CARRYING_FITS`), so a newly declared pin cannot
carry the lugs' supports into the piston. Lesson: `docs/sessions/lessons/LESSONS_20261211_the_blade_root_is_a_line_through_its_two_bearings.md`.
