---
type: chore
priority: med
status: deferred
area: topology/v2 citations
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261201_every_fit_in_the_end_stop_study_cites_its_two_diameters.md
class: uncited_fit_size
defer_until: 2026-12-16
resolution: deferred 2026-12-02 (triage) -- med beyond tolstack's budget of 3; the class has no program, so 14 days
---

# Ten v2 fits outside the blade-pitch study have no sizes on their ends

Handoff `every_fit_in_the_end_stop_study_cites_its_two_diameters` gave a
`size` (or a `size_gap`) to every end of the blade-pitch study's 16 fits
(`ISSUE_20261201_a_features_own_size_is_on_the_node_and_no_loader_carries_it.md`
says what the key is). Ten of v2's other fits have neither on either end.
The fit rule will return a gap for each of them, and the axial stacks reach
some of them:

| edge | interface |
|---|---|
| `hub_boss_in_tan_link_mount_pilot` | pin_in_bore |
| `gas_spring_mount_boss_in_tan_link_mount_pilot` | pin_in_bore |
| `gas_spring_mount_boss_in_piston_cover_pilot` | pin_in_bore |
| `pitch_plate_pilot_in_piston` | pin_in_bore |
| `piston_body_boss_in_lower_head_pilot` | pin_in_bore |
| `piston_body_boss_in_upper_head_pilot` | pin_in_bore |
| `pitch_link_bolt_in_straight_bushing` | pin_in_bore |
| `tan_link_bolt_in_straight_bushing` | pin_in_bore |
| `pitch_link_straight_bushing_transition_fit` | transition_fit |
| `tan_link_straight_bushing_transition_fit` | transition_fit |

Many of these diameters are already quoted in other edges' callouts:

- 215198-A's Ø 215.95 +0.03/0.00 pilot bore;
- 215735-A's 5X and 3X Ø 8.520 ±0.008 straight-bushing bores;
- 214820-002's bore and outside diameter;
- 214700-002's bores.

The NAS6403 shanks are already in the spec library. The same pattern applies
to each: one `size` per end, pinned in
`tests/test_topology.py::test_v2_each_fit_end_cites_its_own_diameter_or_names_its_gap`'s
tables (widen `V2_STUDY_FITS` to these edges, or add a sibling set).

## Addendum 2026-12-09 (handoff the_piston_body_is_held_in_the_end_stop_model)

`pitch_plate_pilot_in_piston` now has a size on each end:

- the boss, Ø 41.040 ±0.025 (215735-A);
- the bore, Ø 41.072 ±0.025 (214700-002).

Nine rows are left. The fit still reads `no_pin`, because the boss keeps v1's id,
which names a bore:
`ISSUE_20261209_a_fits_pin_is_read_off_its_node_id_and_the_plates_pilot_boss_keeps_v1s_id_which_names_a_bore.md`.
