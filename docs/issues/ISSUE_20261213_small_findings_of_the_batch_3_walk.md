---
type: bug
priority: med
status: deferred
area: viewer / annotate pane / kinematic preview
reporter: agent
class: walk_findings
found_by: docs/sessions/HANDOFF_20261212_batch_3_is_walked_counted_and_the_next_is_staged.md
defer_until: 2026-12-28
---

# Small findings of the batch 3 walk (2026-12-13)

Found in the ten minutes off the acceptance list, on `integration` `24b1f79b`
served from a scratch root at 1900 × 1150 and 1366 × 768. Pictures are in
`docs/sessions/reviews/shots_20261213_batch_3/`; the page is
`docs/sessions/reviews/REVIEW_20261213_batch_3.md`. Batch 2's findings 2 to 7,
9 and 10 are still on this tree because `the_page_says_it_in_the_readers_words`
came back with REQUEST CHANGES and was force-completed unmerged; they are not
re-filed here (`ISSUE_20261212_small_findings_of_the_batch_2_walk.md` carries
them, and its handoff's rework owns them). These are the new ones.

| # | Where | What the page does | What it should do | Picture |
|---|---|---|---|---|
| 1 | The 3D pane's form on either of the hub's proposed bearing shoulders (`high` proposals `0212` and `0213`, standing unchecked since 12-12) | The form opens with an empty Faces box and its tick greyed (`data-form-waiting`), and stays so for 24 to 26 s on the walk's box before the pane's edit arrives; nothing on the form or the pane says it is waiting, and a press in that window does nothing and says nothing. Once armed, the tick writes one `bound` event ratifying the proposal within a second and the pane says "Saved · 1 faces" (`0214`, `0215` in the walk's scratch copy). Two seconds after the tick the grid's 3D word still read "unchecked" | A form that waits says so (one muted line, or the tick's own pending word), the way a Sign press says "Signing…"; and the grid's 3D word follows the tick as the tree's row does | `offc_80_form_before_tick.png`, `offc_90_outboard_form_armed.png`, `offc_91_inboard_after_tick.png` |
| 2 | A rate edge's Preview and Sign block (`pitch_arm_bolt_shank_near_tab_to_race`, `…_race_to_far_tab`) | The Preview shows no picture ("open — no value on record yet", "spec sheet"); the Sign block under it asks "The picture shows that table cell" and its Rate line reads "the whole sheet: no zone placed the callout" | The rate's crop in the Preview where the dimension's would be, or the question withheld while there is no picture. The sibling site is already noted in `ISSUE_20261213_a_rate_cell_crops_the_wrong_table_or_the_whole_sheet.md`; this row is the reader's view of it | `offc_22_edge_rate_near_tab.png`, `A3_edge_pitch_arm_bolt_shank_race_to_far_tab.png` |
| 3 | Evidence prose written this batch | New internal names on the surface, authored on 12-12 and 12-13 by the signing scripts: `(hub_boss_in_tan_link_mount_pilot)`, `0002_feature_hub_spindle_bore_axis_review.json`, `0282_edge_pitch_arm_bolt_shank_race_to_far_tab_review.json`, a full crop path under `data/projections/viewer/crops/`, `library event 0013`, mesh ids in backticks in the shoulder notes | Jeff's copy rule, as the page-words handoff's row 3 folds them for the page. The scripts that write evidence (`scripts/review_model.py`, the topology notes) should stop writing ids and paths into prose, or the fold is a treadmill: this batch added more than the fold would have hidden | `A2_signed_row_preview_vpa_end_stop_v2.png`, `A3_edge_pitch_arm_bolt_shank_race_to_far_tab.png` |
| 4 | The kinematic page's stops table at 1900 × 1150 | Only the +72 row is drawn before the Preview section begins; the −7 row is in the DOM (y 897–925) under it. Batch 2's A1 picture shows the same, so this predates batch 3; at 768 the whole table is below the fold | Both stops' open counts in view with the verdicts | `A1_study_page.png`, `offc_23_1366_kinematic.png` |
| 5 | The 3D pane's Reset view | After an orbit it reframes the scope rather than returning to the view the reader started from; two presses eight seconds apart gave camera positions 60 mm apart while the context parts were still loading. `ISSUE_20261210_reset_view_fits_twice_so_its_glide_restarts_half_way.md` is the same control | One view for Reset, the same on every press once the scope is loaded | `offc_83_after_reset_twice.png` |

A Sign press through the walk's HTTP grant took 22 s to land its file on a box
running the tier's build (the sign-press handoff measured 3 s on a quiet box);
the button was off and said "Signing…" from 1.3 s, three presses in one tick
wrote one event, and an unanswered press wrote nothing. That is the fix holding
under load, not a finding.

Rows 1 to 5 are confusing rather than wrong; none is a write that lies. The far-tab span counted as "your
tick" with no mesh to tick is an addendum on
`ISSUE_20261212_two_new_open_rows_say_on_the_page_what_they_do_not_wait_on.md`.

## 2026-12-14 triage sweep

Med beyond budget, deferred to 2026-12-28: row 2 is in a_rate_and_a_stack_line_show_their_own_crop (staged this sweep); rows 1 and 3 to 5 are batch 4 page work, held by the stop rule.

2026-12-14: row 2 is done in a_rate_and_a_stack_line_show_their_own_crop (3170dd66): the rate edge's Preview shows its rate's crop, and its source chip reads "a rate per length" instead of "open".
