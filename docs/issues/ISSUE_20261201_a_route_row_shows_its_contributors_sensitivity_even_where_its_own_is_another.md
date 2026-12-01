---
type: feature
priority: low
status: deferred
area: kinematic
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261130_the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs.md
defer_until: 2026-12-31
class: sensitivity_shown_on_a_row_it_is_not_for
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# A route row shows its contributor's sensitivity even where its own is another

A kinematic study's `route_of` row reads its contributor's sweep columns and
zone by construction (`tolerance_stack/kinematic.py`, `_check_routes`), and the
grid shows that sensitivity on the row ("a row with no value still shows its
sensitivity"). That is right for a row that moves the same point the same
way -- a pin in a bore under the joint centre.

The v2 blade-pitch study now has two rows where it is not
(`kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json`, under
`pitch_arm_bore_to_link_bore`):

| row | what it does to the joint centre | what the grid shows |
|---|---|---|
| `pitch_arm_bore_to_clocking_holes` (215071-C ⌖ Ø0.03Ⓛ A B, ±0.015, cited) | turns the arm about the pitch axis; the centre moves by the turn times its radius | the centre's translation sensitivity, ~1.57 deg/mm at −7 |
| `pitch_arm_clocking_fastener_clearance` (no value) | the same turn | the same |

Both rows are gaps (no term), and each row's `gap` and `note` say the shown
sensitivity is not its own, so no number is wrong. But a reader of the grid
sees a sensitivity beside a row it does not belong to. The handoff that added
them was fenced from `apps/` and the study schema.

Two ways to close it, for a strategy session:

1. **A row may declare its own columns** (a `route_of` row whose `parameters`
   differ from its owner's, refused today), once the sweep publishes a column
   for the arm's clocking angle (see question 5 of
   `ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`).
2. **A route row may say its sensitivity is unknown**, and the grid shows
   nothing in its sensitivity cell. Smaller, and honest until (1) exists.

Recommendation: (2) now, (1) when the column exists.

A second, smaller wording point found on the way: the viewer titles a `disk`
zone "a radius over two tilt directions" (`apps/viewer/views/kinematic.js`).
The SOP ("What a term cites when its drawing does not band it") reads a
position zone as a `disk` over the two components normal to the feature's
axis -- a position, not a tilt -- so the day a study uses `disk` that way the
title misleads. The arm's contributor stays a `sphere` for now (as v1's); at
both stops the axial component is about 2% of the norm (−7: J = (0.036,
0.048, 1.573) deg/mm, sphere 1.5741, disk 1.5737), so the two readings agree
to 0.0003 deg on the term.
