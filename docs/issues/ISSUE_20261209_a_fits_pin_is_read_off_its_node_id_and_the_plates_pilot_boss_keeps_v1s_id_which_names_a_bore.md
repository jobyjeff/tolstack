---
type: bug
priority: low
status: open
area: tolerance_stack/zone_rules
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261209_the_piston_body_is_held_in_the_end_stop_model.md
class: role_read_off_an_id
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
