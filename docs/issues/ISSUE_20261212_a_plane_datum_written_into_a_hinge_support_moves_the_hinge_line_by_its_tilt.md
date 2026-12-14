---
type: bug
priority: med
status: deferred
area: tolerance_stack/body_propagation
reporter: agent
audience: strategy
class: datum_placed
found_by: docs/sessions/HANDOFF_20261212_the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered.md
defer_until: 2026-12-28
---

# A plane datum written into a hinge support moves the hinge line by its tilt

**What happened.** v2's new edge from 211395-007's face A to the blade's
integral inboard race (⌓ 0.05 B A on the fillet, read as the race's place
along the axis, ±0.025) was first written from A to the race
(`blade_root_pitch_arm_shoulder` → `blade_root_inboard_bearing_race`). The
race then read as `datum_placed` from the boss (B) and from A, and A's own
squareness to the boss (`blade_root_shoulder_to_pitch_arm_boss`, ⊥ Ø0.01 A)
moved the blade's hinge line through it:

| row | −7 before | −7 with A → race | +72 before | +72 with A → race |
|---|---:|---:|---:|---:|
| `blade_root_shoulder_to_pitch_arm_boss` | 0.013285 | 0.071426 | 0.011730 | 0.020909 |

The −7 composed total rose 3.661216 → 3.719357 from that row alone. The
hinge gradient `tilt_2` went 21.6 → 120.9.

**Why it is wrong.** The race's profile is to B first and A second: its axis
follows the boss, and A only places it along the axis. A plane datum's tilt
turns the race about its own centre, which leaves its mean place where it
was; it should not tilt or shift the hinge line's support.

**What was done instead.** The edge is written from the race to A
(`blade_root_inboard_bearing_race_to_shoulder`), as
`pitch_arm_bore_to_datum_a` writes 215071-C's ⊥ (feature → datum). No row
then moves. Its mate on the hub's side,
`blade_inboard_bearing_outer_raceway_to_face`, is written the same way. That
is a choice of direction to avoid the reading, not a fix.

**What the fix needs.** In `datum_share` / `_datum_follow`, a plane datum that
a profile or position names secondary to an axis places the feature along
its normal only, and its tilt is not carried into a joint line's support.
Then the edge can be written from its datum, and a test pins that
`blade_root_shoulder_to_pitch_arm_boss` stays at 0.013285 at −7.

Measured in scratch roots under `C:/workspace/tolstack/data/scratch/ax1212/`
(`exp1`, A → race; `a`, as landed).

## 2026-12-14 triage sweep

Med beyond budget, deferred to 2026-12-28: the edge direction works around it today (no row moves), so nothing on the page is wrong while it waits.
