---
type: chore
priority: low
status: deferred
area: topology/v1
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_first_body_is_worked_down_the_hit_list.md
class: v1_model_gaps
defer_until: 2027-01-10
resolution: deferred 2026-12-11 (triage): low by default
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

## A second v1 finding: a stale seat name, held in v2 by the copy rule

`gas_spring_mount_datum_a_to_end_stop`'s citation note, in both models, reads
the gas-spring mount's datum A as `gas_spring_mount_hub_face`, "the face the
mount bolts to the hub by". Jeff's 2026-11-10 ruling ("mount on mount")
retired that face: the seat is `tan_link_mount_gas_spring_seat`. v2's edge
is one of ten copied from v1 and must equal v1's dimension exactly
(`tests/test_kinematic.py::test_real_the_ten_copied_edges_carry_v1s_dimension_exactly`),
note included, so the fix has to land in both files in one change. The value,
band and citation fields are right.

## 2026-12-12 — a third v1-copied note: `tan_link_length`'s citation

Found by `the_last_three_bodies_are_worked_down_the_hit_list`. v2's
`tan_link_length` citation note says the ball-centre offset "is the two
`*_ball_centre_offset` edges, still uncited". That is true of v1. v2 has no
such edges: it states the offset as the ruled `tan_link_*_outer_race_od_to_centre`
and `*_inner_race_bore_to_ball` edges (zero, Jeff 2026-12-02). The value
(61.40 ±0.05) is right, and the line is signed `checked`. The edge is in
`TEN_COPIED` (`tests/test_kinematic.py`), so its note cannot change in v2
alone. Fix it with v1's, or release the edge from the copy rule.

## 2026-12-13 — the first finding is entered; v1 was worked line by line

`v1_is_worked_down_the_hit_list` gave v1's `tan_link_mount_bore` 215198-A's
Ø 12.290 ±0.010 (sheet 2, C11) as its size, with ten more node sizes the sheets
print. The second finding was entered on 2026-12-11. The third
(`tan_link_length`'s note naming `*_ball_centre_offset` edges) stays: on v1 it is
true, because both edges are there and valueless. Edge values v1 still lacks,
where the sheet in hand prints one, are filed as
`ISSUE_20261213_v1_keeps_values_the_sheets_now_in_hand_print_differently.md`.
