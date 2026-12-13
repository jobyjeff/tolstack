---
priority: med
depends_on: [two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — v1_is_worked_down_the_hit_list: verify, correct where v1 may be corrected, and sign the pitch linkage's 178 lines

Source: Jeff, 2026-12-10: agents "verify/correct and sign off on each and
every one"; plan of record `docs/PLAN_many_streams.md` (decision 2,
acceptance A2: "Every line of the hit-list is signed off"); since
`the_grid_is_the_checklist` (2026-12-12) v1's grid draws its 178 lines with
0 signed, and A2 fails on them. Staged by
`batch_2_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261212_batch_2.md`). Baseline:
`integration` with batch 2 and the two lane A handoffs before this one
merged (v2: 261 lines, all signed; v1: 178 lines, 0 signed). Scope:
`docs/topologies/topology_vpa_pitch_linkage.json` for the corrections v1
admits (below), sign-off events through `scripts/review_model.py` into
`C:\workspace\tolstack\data\inbox\model-review\`, crops through their
builder, the test pins that count v1's sized nodes. Do NOT touch `apps/`,
`tolerance_stack/`, `scripts/`, v2's topology, or any binding event.

## Why, and what v1 is

v1 (`vpa_pitch_linkage`) is the first model: the whole pitch linkage, 13
bodies, 178 hit-list lines (99 edges, 79 features; 67 cited with a value, 37
bound), including parts v2 does not model (the VPA, the ring gear, the
brake, the gas spring). It is frozen in two ways every v1 line must
respect:

- **Ten v2 edges must equal v1's field for field**
  (`tests/test_kinematic.py`, `TEN_COPIED`; the fresh read's F13 moved one
  to `TEN_COPIED_THEN_RECITED`). A correction to one of those ten on v1
  changes v2 too; it is made only if the sheet plainly refutes the shared
  value, with both pins moved and the v2 line listed as un-signed in the
  lesson, otherwise filed against both.
- **v1's values are 0 of 20 on a direct link** (plan link 4); linking is
  `scripts/propose_callout_links.py`'s and is not this handoff's. A hand
  reading stays a hand reading here.

Three sessions signed v2's 261 lines at 2.8, 5.7 and 3.3 lines a minute of
session clock (the base body 94 in 33 min; the plate 100 in 17.5; the last
three bodies 71 in 21.2), with corrections at 5.3, 16 and 5.6 per hundred
lines and about half the minutes going to the exceptions
(`LESSONS_20261210_the_first_body_is_worked_down_the_hit_list.md`,
`LESSONS_20261211_the_pitch_plate_…`, `LESSONS_20261211_the_last_three_bodies_…`:
the procedure, the rate table, and the eight question-set cases they met,
`ISSUE_20261211_the_hit_list_questions_miss_the_same_four_cases_two_bodies_running.md`).
At those rates 178 lines is 30 to 65 minutes of reading plus its exceptions:
one session, if v1's stale notes (the fresh read's F13 and F14 found several;
`ISSUE_20261210_v1s_tan_link_mount_bore_carries_no_size.md` holds two more)
are batched through one correction script and one build as the plate did.

## Deliverables

1. **Every line of `vpa_pitch_linkage`, read against its source.** List them
   with `C:\workspace\tolstack\venv-win\Scripts\python.exe scripts/review_model.py --data-root C:\workspace\tolstack\data list --topology vpa_pitch_linkage --state not_checked`
   (from your worktree; the inbox is the main checkout's), body by body
   (`--body`). For each line open the cited sheet (drawing-checker's run under
   `C:\workspace\drawing-checker\data\runs\`, or the PDF in
   `C:\workspace\drawing-checker\data\inbox\drawings\` or
   `C:\workspace\tolstack\data\inbox\specs\`) and answer the line's questions
   from the sheet, not from the model's note; read the text layer at the
   citation's own bbox where there is one (the last-three-bodies lesson says
   how), render where there is not. A bound feature's faces are read from
   `C:\workspace\tolstack\data\projections\feature-geometry\fits.json`
   (match on the node) and, where the fit does not settle it, from a picture
   (`scripts/bind_list_pictures.mjs`, about 1.3 min a picture; start it in
   the background first). A zone you write in the evidence is the citation's
   own or one computed from a bbox with the crop builder's `page_native_grid`
   and `zone_cell`; never from memory (the last-three-bodies lesson wrote two
   from memory and both were wrong).
2. **Correct what v1 admits, in the model, the same session**: a wrong
   citation, zone, view or note; a size the sheet prints that the node lacks;
   a note saying a drawing is missing that is in an inbox. Each is signed
   `corrected` with before and after in `what`. A value or band on one of the
   ten copied edges follows the rule above. A binding you think is wrong is a
   proposal through `scripts/propose_bindings.py`, never an edit to Jeff's
   event; sign the line `needs_jeff` with the question and file it
   (`needs: jeff`, an `ask:`).
3. **Sign every line** with `review_model.py sign --actor agent:v1_is_worked_down_the_hit_list ... --from-report <file>`
   (dry-run first; either every row writes or none). `checked` needs every
   asked question `yes`; an absence is `does_not_apply` with the absence
   stated in the evidence, as the three bodies did. Signing writes the served
   log in the main checkout, as every signing session's does; the Checklist
   browser suite's choice of line already survives a fully signed model.
4. **Record the rate** as the three bodies did: a `date` stamp per reading
   pass, minutes split over the lines a pass served, the five slowest lines
   with why, corrections per hundred lines, `needs_jeff` lines, and whether
   the whole model fit the session. If it does not, stop at a body boundary,
   sign what is read, and say in the lesson which bodies remain, with their
   line counts; nothing is signed unread.
5. **Rebuild the projections** into a scratch root from your branch (the
   batch 1 reviewer's lesson has the eleven-builder script;
   `the_rebuild_rail_takes_a_data_root` may have landed a one-line form) and
   read v1's grid on a page served from it: the counts strip over
   `?topology=vpa_pitch_linkage`, and v1's two study pages
   (`pitch_system_end_stop_minus7`, `vpa_pitch_linkage_blade_pitch_at_the_stops`)
   before and after, every figure compared. A v1 correction that moves a v1
   or v2 figure is named in the lesson with the row.

Sites a correction reaches: v1's topology projection, its grid rows and
crops, v1's two studies and the one-page sheet, and, for a shared id, v2's
same edge and its hit-list line. A note reaches the Preview only. It does
not reach the bindings or the link log.

## Definition of done

- `review_model.py list --topology vpa_pitch_linkage --state not_checked`
  prints only its count line, or the lesson names the bodies left with their
  counts and why the session ended there.
- On a page served from the scratch root: `?topology=vpa_pitch_linkage`
  with the counts strip reading 178 lines and the signed count; a shot per
  body heading as the three bodies' lessons did; one picture per correction.
- Default pytest tier once (the worktree's documented JS-suite reds aside),
  the two fast node tiers; `node scripts/run_viewer_browser_tests.mjs --only "the model's Checklist"`
  on the scratch root once, since the served log changes under it.
- Lesson (`docs/sessions/lessons/LESSONS_20261212_v1_is_worked_down_the_hit_list.md`):
  the rate table against the three bodies', every correction with its sheet
  and zone, every `needs_jeff` line with its question and issue, every
  copied-edge conflict filed, the figures that moved, and which questions of
  the list were again unclear (append to the question-set issue, do not
  file a twin).
