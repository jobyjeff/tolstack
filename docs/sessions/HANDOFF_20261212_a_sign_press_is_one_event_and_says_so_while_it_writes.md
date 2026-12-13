---
priority: high
depends_on: [batch_2_is_walked_counted_and_the_next_is_staged]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — a_sign_press_is_one_event_and_says_so_while_it_writes: the grid's Sign writes what was pressed, once, and the page says so until it has landed

Source: the batch 2 walk, 2026-12-12 (`docs/sessions/reviews/REVIEW_20261212_batch_2.md`,
off-list finding 1; filed as
`docs/issues/ISSUE_20261212_a_sign_press_says_nothing_while_it_writes_and_every_press_in_that_window_writes_a_twin.md`).
Staged by `batch_2_is_walked_counted_and_the_next_is_staged`. Baseline:
`integration` with batch 2 merged (the Sign block lives in the Preview since
`the_grid_is_the_checklist`). Scope: `apps/viewer/storage/review_writer.js`,
the Sign block in `apps/viewer/views/checklist.js` (`renderReviewForm`'s
`go.onclick` and the draft), `signLine` in `apps/viewer/topology_app.js`,
`tolerance_stack/model_review.py`'s served-log writer and
`scripts/build_model_review_projection.py` only if item 3 needs the served
log to carry a field, the Checklist browser suite ("the model's Checklist",
"the grid is the checklist") and its witness specs. Do NOT touch the grid's
columns, the Preview outside the Sign block, the map, the URL writers (the
next handoff in this lane, `the_page_says_it_in_the_readers_words`, owns
those), a topology file, or the annotator.

## What the walk saw (scratch copy of Jeff's log, 268 files, the walk's folder grant)

- A press of Sign changes nothing on the page: no word under the button, the
  button stays live, the row stays unsigned. The event landed in the inbox
  about two and a half minutes later (the exact figure is in the review
  page). `ReviewWriter.prototype.write` reads **every** file in
  `data/inbox/model-review/` on every press (`readInbox`, 268 `getFile().text()`
  calls) to find the next `seq` and file number, with no in-flight guard.
- Every press made inside that window wrote its own event, and all of them
  carry **the same `seq`**: two presses gave files 0269 and 0270 both
  `seq 269`; three presses gave 0273, 0274, 0275 all `seq 271`. The builder
  folds a log with twin seqs without a word (261 / 261 and 178 / 2 after the
  walk), so nothing downstream notices.
- A press made with **nothing answered** wrote a sign-off with the answers
  given afterwards: `build(seq + 1)` runs after the cold read and reads the
  live `answers` object, so the event records what the reader clicked in the
  minutes after pressing, and the "answer every question" refusal, when it
  fires, fires then too. The page's own rule is that a sign-off records what
  was pressed.
- Through Jeff's real folder grant the read is in-browser and faster than the
  walk's HTTP-backed one, but it grows with the log (268 files today, one per
  sign-off) and the race and the late-read answers are the same at any
  speed.

## Deliverables

1. **One press, one event, from what was pressed.** `go.onclick` snapshots
   the answers, verdict and text at the press and refuses at the press
   (every asked question answered, in the block's own words) before any
   read. While a write is in flight the button is disabled and the block
   says so in one line ("Signing…" or the house wording), and a second press
   is impossible rather than a twin. A write that fails says why in the
   `said` span (the folder words already exist) and re-arms the button.
2. **The next seq without reading every file.** The served log the page
   already has (`projections/viewer/model-review/log.json`, folded in the
   browser) knows every event's `seq`; the writer reads from the inbox only
   the files the served log does not name (the same shape
   `ISSUE_20261119_the_first_write_of_a_page_still_opens_every_event_file_to_find_the_next_seq.md`
   proposes for the identity log, option 1: the served log names each event's
   file, or the writer lists names and opens only the new ones). A seq
   collision with a file that arrived meanwhile is detected by re-listing
   after the write and, if found, the event is re-numbered and rewritten
   once, loudly in the lesson's measurement. Measure a press's time to land
   before and after through the browser suite's fake folder (the one the walk
   used) and print both.
3. **The log the walk left is cleaned by Jeff, not by code.** The twin-seq
   events are in the walk's scratch copy only
   (`C:\workspace\tolstack\data\scratch\b2walk\data\inbox\model-review\0269..0275`),
   never in `C:\workspace\tolstack\data\inbox\model-review\` (268 files before
   and after the walk). Do not write a repair for twin seqs; make the fold
   say so instead: `build_model_review_projection.py` prints a `note:` naming
   any two events with one `seq` (a warning, exit 0, per the guard rule of
   2026-10-27), and a test pins the note.
4. **The suite covers it.** "the model's Checklist" (or the grid suite) gets a
   check that a second press during a write writes nothing, that an
   unanswered press writes nothing and says why at once, and that one press
   lands one event whose answers are the ones pressed; witness specs for each
   new guard.

Sites this reaches: the Sign block in the Preview on both models' pages and
on every study page (one block), the served-log swap after a sign-off
(`signLine`), the Checklist builder's notes, and the browser suite. It does
not reach `scripts/review_model.py sign` (the agent path numbers from the
inbox it owns and runs alone; say so in the lesson), the identity log's
writer (its own issue), or the grid's columns.

## Definition of done

- On a page served from a scratch root built from this branch, with the
  walk's fake folder grant: a press with nothing answered says "answer every
  question" (or the block's words) within a second and writes nothing; a
  press with every answer disables the button, shows the in-flight line, and
  lands exactly one event whose `seq` is the inbox's max plus one; a second
  press during the write does nothing. Filmstrip or three shots in the
  lesson's folder; the before/after time to land in the lesson.
- `node scripts/run_viewer_browser_tests.mjs --only "the model's Checklist"`
  and `--only "the grid is the checklist"` green; every new guard enrolled
  and its witness `--only` run; `node apps/viewer/run_tests.cjs` and
  `node apps/annotate/run_tests.cjs`; default tier once.
- `C:\workspace\tolstack\data\inbox\model-review\` is untouched: print its
  file count and digest before and after.
- Lesson (`docs/sessions/lessons/LESSONS_20261212_a_sign_press_is_one_event_and_says_so_while_it_writes.md`):
  the two timings, how the next seq is found now, and what the identity
  log's writer could take from it (the 2026-11-19 issue stays its own).
