---
type: chore
priority: low
status: open
area: topology/v1
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_first_body_is_worked_down_the_hit_list.md
---

# v1's tan_link_mount_bore carries no size; v2 cites 215198-A's Ø 12.290

The base body's hit-list (2026-12-10) found four v2 features with no size
where their sheet prints one, and one citation with no zone; all are corrected
in v2. That handoff fenced v1 (`topology_vpa_pitch_linkage.json`), so v1 was
not read line by line.

One sighting crossed into v1: `tan_link_mount_bore` exists there with no
`size`, while v2's cites 215198-A sheet 2, zone C11, DETAIL B,
`Ø 12.290 ±0.010 with ⌖ Ø0.2 A B, datum C, INDIVIDUALLY`. The other four
corrected v2 features have no node in v1.

Fix, if v1 is still worked: copy v2's `size` block (its `export` and note
included), or record why v1 leaves the bore unsized. Then v1's hit-list line
for it can be signed.
