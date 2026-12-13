---
type: feature
priority: low
status: resolved
defer_until: 2026-12-21
resolution: deferred 2026-11-21 (triage) -- low, the default knob; the class's program (a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_it_waits) has landed, so a date, not the class | resolved 2026-12-12 by the_pane_answers_a_hover_while_it_opens -- option 1 built (the served log names each event's file); settled cold read 4.69 s -> 0.17 s
area: annotate / feature-identity write path
reporter: agent
audience: strategy
class: annotate_write_latency
found_by: docs/sessions/HANDOFF_20261119_a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_it_waits.md
---

# The first write of a page still opens every event file to find the next seq

After `a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_it_waits`
a write opens only the event files that are new since the page last read the
inbox. The **first** write after the folder is granted still opens every file
once (`FsaAdapter._readEventFiles`, cold). The reason is that an event's `seq`
is only in its file: a filename's number is not its seq (the live log has
`0001_…` holding seq 56, and the writer bumps a taken name).

Measured on Jeff's 101-file log, pitch plate Keep, scratch copy, the probe's
folder grant (each folder call an HTTP round trip, which the real grant is
not):

| page | the cold read | press → event on disk |
|---|---:|---:|
| settled (the pane has opened its model) | 2.3–2.6 s | 2.7–3.0 s |
| still loading meshes (the walk's timing) | 4.8–9.5 s | 7.9–10.7 s |

Every later write in the page: 0.1–0.6 s to disk.

## Options (none taken; a design call)

1. **The served log names each event's file.** `log.json` is one file through
   the grant; with `{file, event}` rows (or a `files` map beside `events`) the
   first write reads that one file plus the listing, and opens only the
   names the served log does not have. Needs `feature_identity.write_served_log`
   and `AA.servedLogDoc` to agree on the field, and the fold to ignore it.
2. **Warm the cache once a grant already stands**, at page load, in the
   background (a persisted `granted` permission). Does nothing for the first
   grant of a session, which is asked for inside the press.
3. **Leave it.** Through the real grant (in-browser calls, not HTTP) the cold
   read is likely well under the probe's figure; it was not measurable
   headless.

Recommendation: 1, if the walk on the real grant still shows a slow first
press; otherwise 3.

## Strategy disposition, 2026-12-11 (burndown #8)

Kept: its slow row is mostly the pane's loading window (batch 3).

## Resolved 2026-12-12 -- the_pane_answers_a_hover_while_it_opens

Re-measured first, as the handoff asked. The log has grown to 214 files (101
on 11-19). Keep is gone since the form (2026-11-23), so the page's first write
is now the form's tick: `tests/debug_bind_latency_20261119.mjs --only accept`
(added) opens the pitch plate bore's form, takes its first suggestion and
ticks. The press lands after the pane has settled (`--settle`, which now also
waits for the scene's context). The probe's HTTP grant was used, on a scratch
copy. Jeff's log had 214 files before and after every run.

| settled page | the cold read (`read the log (grant)`) | folder calls | press → event on disk |
|---|---:|---:|---:|
| before (this branch's base, `--annotate` the frozen copy) | 4.69 s | 447 | 5.5 s |
| after (option 1) | 0.17 s | 23 | 1.8 s |

The cold read was over 2 s, so option 1 is built.

- `feature_identity.write_served_log` writes `files` ({file name: event id},
  `SERVED_LOG_FILES_FIELD`).
- The page's rewrite carries the same field on: `AA.servedLogDoc`, filled from
  the folder's own listing in `FsaAdapter.readFeatureIdentityLog`.
- `tests/test_identity_fold_is_paired.py` pairs the two names.
- The first read after the grant opens the served log through the folder,
  takes the events it names as read, and opens only the files it does not
  name (`FsaAdapter._primeFromServedLog`).
- No fold reads the field.

A press made while the pane is still opening (64 s into v1's page, its context
still loading) took 17.8 s at the same step with only 23 folder calls. That
time is the fold and a busy thread, not file reads. It is the pane's loading
window (`ISSUE_20261212_a_hover_in_the_panes_first_seconds_waits_for_its_boot_and_its_first_part.md`),
not this issue.

## Addendum 2026-12-12 (a_sign_press_is_one_event_and_says_so_while_it_writes)

Option 1 is now built for the model-review log: its served copy carries
`files` beside `events` (index for index, written by both
`tolerance_stack.model_review.write_served_log` and the page's
`ReviewWriter`), and a press opens only the inbox names the copy does not
carry. On a 269-file log through the walk's HTTP-backed grant a press opened
269 event files before and 0 after. The shape, and the two differences for
this log (seq is not file order; only the first write gains), are in
`docs/sessions/lessons/LESSONS_20261212_a_sign_press_is_one_event_and_says_so_while_it_writes.md`,
"What the identity log's writer could take from this".
