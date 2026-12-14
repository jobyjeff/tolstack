---
type: bug
priority: high
status: resolved
area: viewer/checklist (the Sign block's writer)
reporter: agent
class: silent_write_in_flight
found_by: docs/sessions/HANDOFF_20261211_batch_2_is_walked_counted_and_the_next_is_staged.md
handoff: docs/sessions/HANDOFF_20261212_a_sign_press_is_one_event_and_says_so_while_it_writes.md
resolution: handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `a_sign_press_is_one_event_and_says_so_while_it_writes` moved to completed/; not independently verified. (reconciliation sweep 2026-12-14)
---

# A Sign press says nothing while it writes, every press in that window writes a twin with the same seq, and an unanswered press writes the answers given later

Seen on the batch 2 walk (2026-12-12), `integration` `bf96371a` served from a
scratch copy of the data (`C:\workspace\tolstack\data\scratch\b2walk\`), the
grid's Sign block in the Preview (since `the_grid_is_the_checklist`), v1 rows,
the walk's folder grant (the browser suite's fake picker, backed by HTTP).
Jeff's own log was never written: `C:\workspace\tolstack\data\inbox\model-review\`
is 268 files before and after. Pictures in
`docs/sessions/reviews/shots_20261212_batch_2/` (`offb_41_sign_filled.png`,
`offb_42_after_sign.png`, `offb_60_unanswered_press.png`, `offb_61_answered_press.png`,
`offb_70_after_one_press.png`); the page is `REVIEW_20261212_batch_2.md`.

## What happened

1. **A press changes nothing on the page.** The button stays live, the
   `ck__said` span stays empty, the row stays unsigned. The event landed in the
   scratch inbox **44.6 s** later on a quiet box (one press, timed against
   the folder, 275 files in the inbox). Three earlier presses, made at about
   20:07, 20:09 and 20:11 while other walk steps ran, landed at 20:09:40,
   20:11:34 and 20:13:58: about two minutes each.
2. **Every press made inside that window wrote its own event, all with one
   `seq`.** Two presses on `feature:hub_top_deck` gave files `0269` and `0270`,
   both `seq 269` (different `event_id`s, 2 s apart); three presses on
   `feature:hub_top_bearing_flange` gave `0273`, `0274`, `0275`, all `seq 271`.
   `scripts/build_model_review_projection.py` folds the log without a word
   (`vpa_pitch_linkage: 178 lines, 2 signed`).
3. **A press with nothing answered wrote a sign-off with the answers given
   afterwards.** `0273` was the unanswered press; it carries four `yes` answers
   that were clicked in the minutes after it. No "answer every question"
   refusal was shown within 5 s of the press.

## Why

`apps/viewer/storage/review_writer.js`, `ReviewWriter.prototype.write`:
every press calls `readInbox()`, which opens **every** file in
`data/inbox/model-review/` (268 today, one per sign-off, growing) to find the
largest `seq` and file number; only then does `build(seq + 1)` run, reading
the live `answers` object the block mutates on every click
(`views/checklist.js`, `go.onclick`), and only then does the "answer every
question" check (`checklist.js` line 211) throw. There is no in-flight guard,
no disabled button, no word on the page, and no re-check of the inbox after
the write. Through the walk's grant each file is two HTTP round trips, so the
window was minutes; through Jeff's real grant the reads are in-browser and
shorter, but the race, the late-read answers and the growth with the log are
the same at any speed.

## Fix shape

Snapshot the answers and refuse at the press; disable the button and say
"Signing…" (house wording) until the write lands; find the next `seq` from the
served log the page already folded, opening only the inbox files it does not
name (the shape `ISSUE_20261119_the_first_write_of_a_page_still_opens_every_event_file_to_find_the_next_seq.md`
proposes for the identity log); re-list after the write and re-number once on
a collision; make the builder print a `note:` for two events with one `seq`.
Staged as `a_sign_press_is_one_event_and_says_so_while_it_writes` (batch 3).

## What is not affected

`scripts/review_model.py sign` (the agent path) numbers from the inbox it
owns and runs alone; every batch 2 sign-off went through it. The identity
log's writer is its own issue (above). The twin-seq events exist only in the
walk's scratch copy.
