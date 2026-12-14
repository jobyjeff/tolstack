---
type: bug
priority: low
status: resolved
area: model-review/crops
reporter: agent
found_by: docs/sessions/HANDOFF_20261212_v1_is_worked_down_the_hit_list.md
handoff: docs/sessions/HANDOFF_20261214_a_rate_and_a_stack_line_show_their_own_crop.md
resolution: fixed in 3170dd66 on handoff/a_rate_and_a_stack_line_show_their_own_crop -- model_review._crop follows dimension_ref to the stack crop
---

# A hit-list line on a `dimension_ref` edge shows no crop, though the stack's crop exists

v1 has 31 edges that take their dimension from a tolerance stack element
(`dimension_ref`): the four fastener joints' grips, bushings, washers, flanges and
bearings. Each one's hit-list line has `crop: null`, so the page shows no picture
for it.

The cause is in `tolerance_stack/model_review.py::_crop`. It reads only
`crops.json`'s `by_topology` / `by_topology_node`. But
`scripts/build_viewer_crops.py` puts a `dimension_ref` edge's crop under
`by_stack/<stack>/<element>` on purpose ("already resolves through `by_stack`").
For 25 of the 31, that crop is resolved.

To reproduce, run `review_model.py show --topology vpa_pitch_linkage --line edge:fastener_grip_u2h`.
It prints no crop. `crops.json` has `by_stack.rotor_fastener_length.fastener_grip_u2h`
resolved (`declared_region`).

So `crop_shows_the_callout` cannot be answered on the page for these lines. The
2026-12-13 sign-offs answered `does_not_apply` and named the stack crop in the
evidence.

The fix: `_crop` follows `dimension_ref` to the stack's crop, the way
`scripts/build_topology_projection.py`'s `crop_key` already does.

## 2026-12-14 triage sweep

Triaged into a_rate_and_a_stack_line_show_their_own_crop (med, sonnet), staged this sweep (item 3).

## 2026-12-14 a_rate_and_a_stack_line_show_their_own_crop

Done, in 3170dd66. 26 of the 31 lines (not 25) now carry the stack's crop; all 26 were re-answered (0481-0506), 3 of them `wrong`: `ISSUE_20261214_three_jb_nas77_lines_light_the_wrong_row_or_no_note.md`.
