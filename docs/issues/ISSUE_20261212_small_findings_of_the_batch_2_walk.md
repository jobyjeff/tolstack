---
type: bug
priority: med
status: deferred
area: viewer / kinematic page / stack page
reporter: agent
class: walk_findings
found_by: docs/sessions/HANDOFF_20261211_batch_2_is_walked_counted_and_the_next_is_staged.md
defer_until: 2026-12-28
---

# Small findings of the batch 2 walk (2026-12-12)

Found in the ten minutes off the acceptance list, on `integration` `bf96371a`
served from a scratch root at 1900 × 1150 and 1366 × 768. Pictures are in
`docs/sessions/reviews/shots_20261212_batch_2/`; the page is
`docs/sessions/reviews/REVIEW_20261212_batch_2.md`. The Sign block's writer
is its own issue
(`ISSUE_20261212_a_sign_press_says_nothing_while_it_writes_and_every_press_in_that_window_writes_a_twin.md`).
Rows 1 to 8 are taken by the batch 3 handoff `the_page_says_it_in_the_readers_words`;
row 9 by `a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`.

| # | Where | What the page does | What it should do | Picture |
|---|---|---|---|---|
| 1 | Model page and stack page, top of the right column | A disclosure "The joint" opens to the words "no joint block" when nothing is selected | Show nothing when there is no joint to show | `offb_03_the_joint_open.png`, `offb_02_model_page_settled.png` |
| 2 | Kinematic header, the "incomplete" chip | Its hover reads "… No single build is guaranteed — this joint needs selection at assembly, not a clean analytical answer" | No verdict sentence: the sheet prints both figures and calls neither the answer (Jeff, 2026-12-10) | `offb_22_incomplete_clicked.png` |
| 3 | Preview evidence and provenance | Internal names on the surface: `scripts/bind_list_pictures.mjs` and `(signed wrong, event 0001)` in a signed row's evidence; `Note /5/ at bbox [117.0, 637.2, 522.9, 648.0]` on `pitch_arm_bolt_head_to_shank`; a handoff slug and a solver commit under "Where these numbers come from"; `NAS1149 is still not in data/inbox/specs/` on the pitch-link stack page (element 5, the washer) | No file, script, event id, path or slug on a page; evidence prints document · revision · sheet · view · zone and the reader's words; provenance folds once | `A2_signed_row_preview_vpa_end_stop_v2.png`, `A3_edge_pitch_arm_bolt_head_to_shank.png`, `A6c_where_numbers.png`, `offb_12_stack_untraced_rows.png` |
| 4 | Model grid at 1366 × 768 | ELEMENT spans 1172 to 1392 in a column that ends at 1366; 2D, 3D and VERIFIED need a sideways scroll (at 1900 the three facts do too, `ISSUE_20261212_the_grids_three_facts_are_past_the_default_column_at_1900.md`) | The identity columns narrower by default so the facts fit | `offb_24_1366_model_grid.png` |
| 5 | Kinematic page at 1366 × 768 | The stops table (first cut · from the features · open) is below the fold at 1170 px on a 768 px window; the verdict rows are in view | The open count stays in view with the verdicts | `offb_25_1366_kinematic.png` |
| 6 | Kinematic grid at rest | The header counts 5 open; the grid shows two "being built" rows; the other three sit inside the folded hub sub-stack whose header reads "3 open". Clicking the header in view unfolds it (works) | A sub-stack with open rows opens by default, or its count opens it | `A1_grid.png`, `offb_30_hub_substack_rows.png` |
| 7 | Every selection; the model select; the count filters | The address follows only the pane view and the sweep pose (batch 1 row 7, left); `?review=needs_jeff` stays after a study or the other model is chosen (`ISSUE_20261212_the_review_filter_stays_in_the_address_after_the_reader_leaves_the_models_page.md`) | The selection written with `replaceState`; `review` cleared when the filter stops applying | `offb_23_v1_after_filter.png`, `offb_10_pick_a_study.png` |
| 8 | Page load | Nothing is drawn for 11 to 12 s on the walk's served root (3 MB topologies, 2 MB kinematic, 0.9 MB checklist, the identity log and the crops index; the shell is hidden until the first read answers, by batch 2's design). Measured twice: grid rows at 10.9 s and at 12.2 s after the page load | Measure where the seconds go and take the cheap ones; a one-line loading state if the first paint cannot come under about 3 s | `offb_50_page_at_2s.png`, `offb_51_page_first_paint.png` |
| 9 | Any valueless edge's Preview | "DERIVED — the quantity a study computes" beside "being built · it tilts the stop in a way no rule covers" or "waits on a drawing · no tolerance on file" (`ISSUE_20260930_a_valueless_structural_edge_is_invisible_to_the_gap_list.md`) | `derived` only for a study's residual | `offb_21_open_row_bushing_cylinder.png`, `offb_31_open_row_fastener.png` |

Seen and not filed again: a part row's Preview stays "PREVIEW"
(`ISSUE_20261211_small_findings_of_the_batch_1_walk.md` row 6); a signed row
reads "jeff · 12-12" whoever signed it on the served page (batch 1, row 7's
note); the "Data is older than the latest code" banner on a root built from a
branch 29 commits behind trunk (the scratch root's circumstance, not 8000's).

What worked without a note: every feature and edge opened to its own crop or
to "Stands on" (A3, 10 nodes and 8 edges); the count filters and their address;
the 2D word opening the row's crop and the 3D word opening the pane; Reset
view after an orbit once the pane had its parts; Next through Unchecked; the
pane's three views; the stop buttons, Export points, the one-page sheet (no
untrue page before it now); Display defaults and the form's overrides; the
hub sub-stack unfolding when its header is clicked in view; a tree right-click
while the pane loads now opens a two-item menu (Isolate, Hide); the v1
studies; no console error on any page.

## 2026-12-14 triage sweep

Med beyond budget, deferred to 2026-12-28: its rows are owned by the_page_says_it_in_the_readers_words, force-completed unmerged on 12-13; its rework is batch 4's first item, for the strategy session after Jeff answers.
