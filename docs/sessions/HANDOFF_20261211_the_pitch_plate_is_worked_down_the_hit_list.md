---
priority: high
depends_on: [four_open_rows_close_on_what_is_already_in_hand]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — the_pitch_plate_is_worked_down_the_hit_list: verify, correct and sign the pitch plate's 100 lines

Source: Jeff, 2026-12-10: agents "verify/correct and sign off on each and every
one"; plan of record `docs/PLAN_many_streams.md` (decision 2, acceptance A2);
staged by `batch_1_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261211_batch_1.md`). Baseline: `integration`
with `four_open_rows_close_on_what_is_already_in_hand` merged (it and the handoff before it move
values on the plate's edges; sign them after it, not before). Scope:
`docs/topologies/topology_vpa_end_stop_v2.json` for corrections, sign-off
events through `scripts/review_model.py` into
`C:\workspace\tolstack\data\inbox\model-review\`, crops through their builder.
Do NOT touch `apps/`, `tolerance_stack/`, `scripts/`, v1's topology, or any
line of another body.

## Why

The base body (94 lines) was signed on 2026-12-10 in about 33 minutes of
reading plus a 25-minute picture job, with 5 corrections and 2 lines for Jeff
(`docs/sessions/lessons/LESSONS_20261210_the_first_body_is_worked_down_the_hit_list.md`,
"The rate"). The pitch plate is the next body by the −7 stop's share (35%) and
has 100 lines: 42 features and 58 edges, 46 cited, 38 with a crop of their
own, 23 features bound. By the measured rate that is one session if it has a
handful of exceptions.

## Deliverables

1. **Every line of body `pitch_plate` of `vpa_end_stop_v2`, read against its
   source.** List them with
   `C:\workspace\tolstack\venv-win\Scripts\python.exe scripts/review_model.py --data-root C:\workspace\tolstack\data list --topology vpa_end_stop_v2 --state not_checked --body pitch_plate`
   (from your worktree; the inbox is the main checkout's). For each line open
   the cited sheet (drawing-checker's run under
   `C:\workspace\drawing-checker\data\runs\`, or the PDF in
   `C:\workspace\drawing-checker\data\inbox\drawings\` or
   `C:\workspace\tolstack\data\inbox\specs\`) and answer the line's questions
   from the sheet, not from the model's note. A bound feature's faces are read
   from `C:\workspace\tolstack\data\projections\feature-geometry\fits.json`
   (match on the node, not the topology: v2 reuses v1 ids) and, where the fit
   does not settle it, from a picture (`scripts/bind_list_pictures.mjs`, about
   1.3 min a picture; start it in the background first).
2. **Correct what is wrong, in the model, the same session**: a wrong value,
   band, citation, zone or note is fixed in the topology file and the line
   signed `corrected` with before and after in `what`. A missing size that the
   sheet prints is a correction too (four of the base body's five were exactly
   that). A binding you think is wrong is a proposal through
   `scripts/propose_bindings.py`, never an edit to Jeff's event; sign the line
   `needs_jeff` with the question.
3. **Sign every line** with `review_model.py sign --actor agent:the_pitch_plate_is_worked_down_the_hit_list ... --from-report <file>`
   (dry-run first; either every row writes or none). `checked` needs every
   asked question `yes`; an absence (an "Open" edge with nothing on the sheet
   relating its two ends) is `does_not_apply` with the absence stated in the
   evidence, as the base body did.
4. **Record the rate** as the base body's lesson did: a `date` stamp per
   reading pass, minutes split over the lines a pass served, the five slowest
   lines with why, corrections per hundred lines, and whether the whole body
   fit the session.
5. **Rebuild the projections** into a scratch root from your branch and read
   the Checklist on a page served from it: the pitch plate's lines all signed,
   the end-stop study's header count of signed lines, and any study row whose
   figure moved (compare the −7 and +72 totals before and after; a correction
   that moves a figure is named in the lesson with the row).
6. **Lines already signed by the base body** stay as they are; a line of
   another body that your correction un-signs (a shared node, a dimension_ref)
   is listed in the lesson, not re-signed by you.

Sites a correction reaches: the topology projection, the Checklist line and
its crop, the composed study's row, the one-page sheet and the grid of every
study on the edge; a note reaches the Preview only. Ten v2 edges must equal
v1's field for field (`test_real_the_ten_copied_edges_carry_v1s_dimension_exactly`);
a fix on one of those is filed against v1, not made.

## Definition of done

- `review_model.py list --topology vpa_end_stop_v2 --body pitch_plate` shows no
  `not_checked` line; the builder prints the new `signed` count for v2 (194 if
  every plate line signs and nothing un-signs).
- On a page served from a scratch root built from your branch:
  `?topology=vpa_end_stop_v2`, Checklist, filtered or scrolled to the pitch
  plate, every row signed; a screenshot in the lesson's shots folder, and one
  picture per correction (before and after where the picture changed).
- Default pytest tier once (the worktree's documented JS-suite reds aside), the
  two fast node tiers; the browser Checklist suite only if you touched its
  fixture (`ISSUE_20261210_the_checklist_browser_suite_needs_an_unsigned_feature_the_plan_signs_them_all.md`
  says what signing a real line can do to it: read it before you sign).
- Lesson (`docs/sessions/lessons/LESSONS_20261211_the_pitch_plate_is_worked_down_the_hit_list.md`):
  the rate table, every correction with its sheet and zone, every `needs_jeff`
  line with its question (also filed as one issue with `needs: jeff` and an
  `ask:`), the study figures that moved, and which questions of the list were
  again unclear.
