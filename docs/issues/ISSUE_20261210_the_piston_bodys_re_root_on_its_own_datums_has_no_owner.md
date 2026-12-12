---
type: chore
priority: low
status: resolved
resolution: resolved 2026-12-11 (the_fresh_reads_sure_findings_are_entered_in_the_model): re-rooted on datums B and A: the holes and the head boss from B, each cited, the bore's squareness from A, the bore's position about B unchanged (a v1 id keeps its ends)
area: topology/v2 piston body
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
handoff: docs/sessions/active/HANDOFF_20261211_the_fresh_reads_sure_findings_are_entered_in_the_model.md
---

# The piston body's re-root on its own datums has no owner

**Fix in one line:** re-root 214700-002's four edges on datum B, the outer
cylinder (`gas_spring_piston_body_od`), and datum A, the flange face, as the
ruling already chose.

214700-002 sheet 2 dimensions from A (the flange face) and B (the Ø 47.574
outer cylinder). The ID, the Ø 40.000 spigot (C, ⌖ 0.025 Ⓜ A B) and the 5X
Ø 4.900 (⌖ 0.2 Ⓜ A B) are all placed from B.

v2 hangs all four edges off the ID node `pitch_plate_pilot_in_piston_id`:
`piston_body_id_datum_to_od`, `_to_flange`, `_to_fasteners` and `_to_head_boss`.

`ISSUE_20261201_v2s_open_edges_start_at_a_feature_the_drawing_does_not_datum.md`
chose option 1 for the piston body, "staged with night 3 only if the composed
study lists a row waiting on it". That issue is `resolved`, and v2 still
roots the body on its ID, so nothing now owns the change. B is also the
surface the plate slides on, so the guide-to-spigot chain would read as the
drawing does.

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f07_piston_body_datums.png`.

## Resolved 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`)

- `piston_body_id_datum_to_fasteners`: from B (`gas_spring_piston_body_od`), 5X Ø 4.900 ⌖ Ø0.2Ⓜ A B over Ø0.1Ⓜ A, as ±0.1, traced (zone D2).
- `piston_body_id_datum_to_head_boss`: from B, Ø 40.000 ⌖ Ø0.025Ⓜ A B, as ±0.0125, traced (zone F5).
- `piston_body_id_datum_to_flange`: from A (`piston_body_plate_flange_seat`) to the bore, the same callout and band.
- `piston_body_id_datum_to_od` keeps its ends: v1 shares the id, so `check_shared_ids` holds them. It already relates the bore to B with one callout.
The edge ids still say `id_datum`; ids are join keys, so only the names changed.
