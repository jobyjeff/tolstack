---
type: chore
priority: low
status: deferred
area: docs/PLAN_many_streams (the acceptance walk's evidence rule)
reporter: agent
audience: strategy
class: walk_evidence
found_by: docs/sessions/HANDOFF_20261211_batch_2_is_walked_counted_and_the_next_is_staged.md
defer_until: 2027-01-13
---

# A walk's cited picture can be blank, or another line's bytes, and still read as evidence

Found reviewing `batch_2_is_walked_counted_and_the_next_is_staged` (2026-12-12).
The review page `docs/sessions/reviews/REVIEW_20261212_batch_2.md` cites 44 of
its 127 shots; 28 of the 127 are byte-identical to another shot in the folder.
Three of the cited ones do not show what their cell says:

| Cited as | File | What it shows |
|---|---|---|
| A4, "the two waiting" values "listed under Linked values to look at with why" | `offb_09_linked_values_open.png` (2,569 bytes) | An empty PREVIEW pane. Same bytes as `offb_03_the_joint_open.png` and `A2_signed_row_preview_vpa_pitch_linkage.png` |
| A6, "stop pressed" (the stop buttons swap the pose and the rows) | `A6c_plus72_pressed.png` | The study header with the +72 row, the same bytes as `A4_kinematic_header.png` (at rest), `A6c_export_points.png`, `A6c_where_numbers.png` and `A6b_signed_count_press.png`; the full page at rest (`A1_study_page.png`) shows the same +72 row, so the picture cannot tell a press from no press |
| Issue row 1 of the small findings, "The joint opens to no joint block" | `offb_03_the_joint_open.png` | The same empty PREVIEW pane; the page's own row cites `offb_02_model_page_settled.png`, which does show the disclosure |

The lines themselves hold: the header picture shows "1 link waits on Jeff" and
the grid picture shows "Linked values to look at (2)"; the stop press is covered
by the walk script's own assertions and by A6's other three pictures; the
"no joint block" words are in `apps/viewer/views/stack.js`. What is wrong is
narrower: the walk scripts crop a fixed region and name the file for the step,
so a change outside the crop, a native tooltip, or a click that landed on
nothing each produce a file that reads as a picture of the step. A reader of
the page cannot tell such a file from evidence without opening it.

## What to decide (strategy; the plan's rules are not a reviewer's to change)

The plan's acceptance rule says a line passes only when it was looked at that
day, with one screenshot. Two small additions would make a blank or duplicated
picture visible to the reviewer who writes the page and to the one who reads it:

1. The walk's driver records each shot's byte size and sha beside its name, and
   the review page's table refuses (or marks) a picture under a few KB or one
   whose bytes it already cited for another line.
2. The closing reviewer's handoff (`batch_3_is_walked_counted_and_the_next_is_staged`,
   staged on `master` `af3f822c`) says, under deliverable 2: a picture that does
   not show the thing the cell claims is no picture, and the line is "not looked
   at".

Recommendation: both; (2) is one sentence in the next batch's reviewer handoff
and the plan's loop section, (1) is a dozen lines in `tools/drive.mjs` of the
next walk's scratch root. The batch 2 review's overlay entry ("A walk's cited
picture that shows nothing…") tells the next reviewer how to find them until
then.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13.
