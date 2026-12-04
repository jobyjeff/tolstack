---
type: bug
priority: low
status: deferred
area: scripts/build_viewer_crops
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_four_shared_rows_crop_their_zone_not_the_whole_sheet.md
class: extraction_false_absence
defer_until: 2027-01-03
resolution: triage 2026-12-04: low deferred by default (30d); class has no program, so a date
---

# A letter-spaced dimension never corroborates its cited zone

`scripts/build_viewer_crops.py` finds a callout with `page.search_for(needle)`.
On 215198-A p1 and 213668-002 A.1 p1 the text layer carries the dimension one
glyph at a time (`7 9 . 0 0 ± 0 . 1 0`), so `79.00 ±0.10` and `76.86 ±0.10`
match nothing: `needle: null`, `callout_text_in_zone: false`, even with the
right zone cited and the dimension plainly inside the padded crop (both
`located_by: zone_cell`, 2026-12-02 scratch rebuild).

Rows affected: `tan_link_mount_overall_height` (zone B7) and
`gas_spring_mount_datum_a_to_end_stop` (zone B12), v1 and v2. Their notes carry
the callout's bbox by hand. A fix would match needles with whitespace removed
from both sides (or via `get_text("words")`), so the flag reads true for them.
Out of scope for the handoff that found it, which fenced the builder.
