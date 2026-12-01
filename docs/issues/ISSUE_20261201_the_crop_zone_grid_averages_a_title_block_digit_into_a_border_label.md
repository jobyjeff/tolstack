---
type: bug
priority: low
status: deferred
area: viewer crops
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_v2_cites_the_sheets_already_read.md
defer_until: 2026-12-31
class: crop_border_label_noise
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# The crop zone grid averages a title-block digit into a border label

`scripts/build_viewer_crops.py::page_native_grid` takes every word within
`MARGIN_PT` (45 pt) of a page edge that looks like a zone label and
**averages** the positions per label. The title block sits inside that
margin. Its "SHEET 4 OF 6" and "REV: C" contribute a 4, a 6 and a C, and
the averages move:

| sheet | label | border position | grid reads |
|---|---|---|---|
| 216332 C.1 sheet 4 | column 6 | x 372 | x 632 |
| 216332 C.1 sheet 4 | column 4 | x 670 | x 814 |
| 216332 C.1 sheet 4 | row C | y 491 | y 589 |
| 214700-002-A sheet 2 | column 2 | x 967 | x 1047 |

A citation in zone B6 on 216332 sheet 4 crops columns 5 to 3, a region of
the sheet that has nothing to do with the callout. The two v2 blade-root
bearing edges cite no zone for this reason, so they crop the whole sheet,
and their notes give the zone, B6. Any sheet whose title block prints a
digit or letter that is also a border label can be hit. The locator's
`callout_text_in_zone` is the only symptom, and a dashed box is legitimate
on letter-spaced sheets anyway, so the error is hard to see.

Fix shape: a border label is printed on both opposite edges at the same
position. Keep only the positions that have a twin on the other edge (or
take the label nearest the outer edge), and pin it with 216332 sheet 4.
