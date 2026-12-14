---
type: bug
priority: low
status: resolved
resolution: resolved 2026-12-11 (the_fresh_reads_sure_findings_are_entered_in_the_model): new edge gas_spring_mount_bushing_bore_to_boss carries the ⌖ Ø0.2 A B as ±0.1 from B, traced; boss_to_seat keeps the A-primary squareness
area: topology/v2 gas-spring mount
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
handoff: docs/sessions/active/HANDOFF_20261211_the_fresh_reads_sure_findings_are_entered_in_the_model.md
---

# 213668's boss position is read as squareness to the seat

**Fix in one line:** give `gas_spring_mount_locating_boss` an edge to the
guide axis (datum B, `gas_spring_mount_bushing_bore`) carrying 213668's
⌖ Ø 0.2 A B. Leave `gas_spring_mount_boss_to_seat` with only what the
sheet gives it.

213668-002 sheet 2, DETAIL B: the Ø 220.37 0/−0.08 boss that pilots in the
tangential link mount carries ⌖ Ø 0.2 A B. That callout is a position of the
boss's axis from the guide-ring axis B, framed on A.

v2 files it under `gas_spring_mount_boss_to_seat` (boss → base face) as
squareness. No edge carries the boss-to-B offset (±0.1). That offset places
the plate's slide axis relative to the mount's pilot.

This does not affect axial travel. It does affect any radial or concentricity
chain through the slide.

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f09_boss_position.png`.

## Resolved 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`)

- New edge `gas_spring_mount_bushing_bore_to_boss`, from `gas_spring_mount_bushing_bore` (datum B) to `gas_spring_mount_locating_boss`: 213668-002 sheet 2 DETAIL B's ⌖ Ø0.2 A B, as ±0.1 across the axis, traced.
- `gas_spring_mount_boss_to_seat` keeps its inferred squareness to A, the frame's primary datum, and its notes now point at the new edge for the location from B.
