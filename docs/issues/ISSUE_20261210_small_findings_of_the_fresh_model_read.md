---
type: chore
priority: low
status: resolved
resolution: resolved 2026-12-11 (the_fresh_reads_sure_findings_are_entered_in_the_model): all twelve rows entered as the sheet column reads; row 7 in v1 too
area: topology/v2 notes and citations
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
handoff: docs/sessions/active/HANDOFF_20261211_the_fresh_reads_sure_findings_are_entered_in_the_model.md
---

# Small findings of the fresh model read: notes and citations out of date

**Fix in one line:** correct the notes and citations below in
`docs/topologies/topology_vpa_end_stop_v2.json`. No value or structure changes
in any row.

| # | where | what the note or citation says | what the sheet says |
|---|---|---|---|
| 1 | part `countersunk_bushing_214936_002` | find 47 | 217755 A.1 (AUG-19 and JUL-23 POST) sheet 5 DETAIL F: find 48 |
| 2 | part `screw_nas1153e14d` | find 48 | find 49 (same view) |
| 3 | part `countersunk_bushing_214936_002` | "No 214936-002 drawing is in either drawings inbox" | `214936-002-A.pdf` arrived 2026-12-09 |
| 4 | edge `pitch_link_length`'s band note | 213862-002's drawing "still unacquired" | `213862-002-A.pdf` is in the drawings inbox |
| 5 | part `pitch_link_213861_002` | "Blade 1's is inside the instrumented 546293-002" | 546293's BOM holds 529034-003 "INSTRUMENTED PITCH LINK, PROPELLER, DB5" and 2× MS14101-3, with no 213861. The ruling to name the design part stands, but the sentence is wrong. No 529034 drawing is in either inbox. |
| 6 | edge `gas_spring_mount_seat_to_bushing_bore`'s note | "the far groove Ø 51.99" | Ø 51.99 is the two X-ring seal grooves (finds 100/101). The far guide-ring groove is Ø 50.77 under the CF flag (213668 sheet 2, SECTION A-A), so it *is* dimensioned. |
| 7 | edge `gas_spring_mount_datum_a_to_end_stop`'s note | the face "the mount bolts to the hub by" | 213668 datum A seats on 215175, not on the hub (217755 sheet 5, SECTION G-G) |
| 8 | edge `piston_head_lower_face_flatness` | cites ⏥ 0.05, which 214699 puts on datum A (the upper face) | the lower face carries ∥ 0.05 A. Same width, different callout. |
| 9 | edge `piston_head_upper_thickness` | 6.556 ±0.25 | the step face has no callout on 214698. Only the general profile note covers it. |
| 10 | edge `blade_root_inboard_race_on_outer_raceway`'s note | the ball diameter is not in hand | 216231 B.1 find 3: WB13/32SN2-1G5, 13/32 in |
| 11 | edge `tan_link_race_bores` | runs mount bore → plate bore | 213863 dimensions from datum B, the plate bore. The value is unchanged. |
| 12 | edges `*_straight_bushing_transition_fit`' notes | 214820's drawing is not in the inbox | it is (see `ISSUE_20261210_note_8_makes_three_v2_bushings_press_fits.md`) |

Picture for rows 1–2: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f14_notes_out_of_date.png`.

## Resolved 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`)

All twelve rows are entered in `docs/topologies/topology_vpa_end_stop_v2.json`. Row 7 is also entered in v1, because `test_real_the_ten_copied_edges_carry_v1s_dimension_exactly` pairs the two. Row 8 changes the citation (∥ 0.05 A, bbox [347.0, 637.6, 409.1, 653.8]) in v2 only. v1 is frozen and keeps the ⏥ 0.05, so that edge left `TEN_COPIED` for `TEN_COPIED_THEN_RECITED`, which pins the same band. Row 9 is an edge-level note, so the dimension v1 shares is unchanged. Row 11 turns `tan_link_race_bores` to run from datum B, the plate-end bore; the band is symmetric and nothing moves.

The same stale "not in the inbox" sentence was in four more v2 notes, and they are corrected too: the 212475-003 part (`212475-003-B.pdf` is in the inbox), the inboard bearing ruling's source note, and the two `*_bolt_in_straight_bushing` notes (214820-002's bore).
