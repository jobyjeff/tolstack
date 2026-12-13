# LESSONS 2026-12-12 — a_sign_press_is_one_event_and_says_so_while_it_writes

The grid's Sign now builds its event at the press, refuses there, holds one
write at a time and says "Signing…" with the button off until the event has
landed. The writer finds the next seq without opening the log. The model-review
builder prints a `note:` for any seq that two sign-offs carry.

## The two timings (deliverable 2, the DoD)

The walk's HTTP-backed folder grant (`b2walk/tools/drive.mjs`'s fake picker and
`/fs/` routes, re-pointed in `data/scratch/signpress/tools/press.mjs`), over a
scratch root built from this branch (`data/scratch/signpress/`, all eleven
builders, `tools/build.sh`, 20 min). Each event file is one HTTP round trip
through that grant. One v1 feature row per run; the inbox file counts in
brackets.

| | before (`integration` 1aee06c8's viewer) | after (this branch) |
|---|---:|---:|
| unanswered press → its words on screen | 3,812 ms (269), after a whole read | 135 ms (268), before any folder ask |
| press → event file on disk | 4,134 ms | 2,992 ms |
| press → the row turns | 5,317 ms | 3,001 ms |
| event files opened by the press | 269 | 0 |
| in flight | button live, nothing said | button off, "Signing…" |
| a second press during the write | (not pressed; the walk's twins are the evidence) | wrote nothing; one event, seq 269 = max + 1 |

Shots: `shots/a_sign_press_is_one_event_and_says_so_while_it_writes/`:
`after_1_unanswered`, `held_2_in_flight`, `after_3_landed`, and the matching
`before_*`. The in-flight shot is a second run with the server holding the
event file's write 10 s (`--hold 10000`), because at three seconds the press
had landed before the screenshot finished. That run's timings are the hold's,
not the press's, so they are left out of the table. The held run also
pressed twice and landed one event (0272, seq 272 = max + 1).

These numbers are smaller than the walk's 45 s to 2 min. That figure was
taken on a loaded box with the pane still loading meshes. On a quiet box,
the old cost is about 10 ms an event file over this grant, and it grows with
the log, one file a sign-off. What is left of the 3 s "after" is the grant's
per-call round trips (directory stats and creates) plus reading and
rewriting the 1.3 MB served log. It no longer grows with the number of
files to open, only with the bytes of the log.

The browser suite's in-memory grant runs too fast to time (the gate opening
to the row turning takes 1.2–1.3 s, mostly the repaint). It prints the
unanswered press at about 450–500 ms, which is mostly Playwright's own wait.

## How the next seq is found now

- `write_served_log` (Python) and the page's writer both write the served log
  as `{schema, files, events}`. `files[i]` is the name of the file holding
  `events[i]`, index for index.
- A press reads the served log once through the grant, lists the inbox
  (names only, no file opened), and opens only the names the log does not
  carry. Every other event is taken from the log. A served log written
  before this change has no `files`, so it is read past and every file is
  opened, as before, once. The rewrite that follows puts `files` back.
- After its file is written, the writer lists the inbox again. It opens any
  name that arrived meanwhile, and if one carries the same seq it gives the
  event the next seq past all of them and rewrites its own file once
  (`renumbered: true` in the result). The fast tier's twin-seq check makes
  this happen. Neither the walk nor the DoD runs ever hit it for real. A
  re-numbering still has to be measured on a live log.
- `ReviewWriter.write` refuses a second call while one is in flight
  (`VA.REVIEW_WRITE_IN_FLIGHT`). The page never shows that refusal, because
  the button is off. It is the belt for a caller that skips the button.
- The event is built in `signLine` at the press, from a copy of what was
  pressed, and only its `seq` is set later. `buildReviewEvent`'s refusals
  (an unanswered question, a verdict its answers contradict, a missing
  "what") therefore fire before the folder is asked for.
- The in-flight state lives on the draft (`draft.writing`, `draft.said`,
  `draft.show`). A repaint of the Preview during the write (the crop
  arriving, say) redraws the button off and the line saying so, and a
  failure re-arms whichever form is on screen. When the write lands, the
  Sign closes only if the reader is still on the draft it came from.

## What the identity log's writer could take from this

`ISSUE_20261119_the_first_write_of_a_page_still_opens_every_event_file_to_find_the_next_seq.md`
stays its own issue. Its option 1 is now proven on the review log: the served
copy names each event's file beside the event, so the first write opens only
the files the copy does not name. For the identity log, that means
`feature_identity`'s served-log writer (`projections/viewer/feature-identity/log.json`)
gains the same `files` array, and the FSA adapter's cold read takes known
names from it.
Two differences to weigh there. That log is folded by seq, not by file order,
and a filename's number is not its seq on that log (0001 holds seq 56). So
the served copy must keep the name→event pairing explicit, never infer it
from order. Its writer already keeps a per-page cache of what it has read,
so only the first write gains.

## Not reached, deliberately

- `scripts/review_model.py sign`, the agent path, still numbers from the inbox
  it reads whole (`mr.next_numbers`). It runs alone, writes a batch in one
  process and never races a press, so it has neither defect.
- The identity log's writer (above), the grid's columns and the URL writers
  (the next handoff in this lane) are untouched.
- The walk's twin seqs (0269–0276) are in the walk's scratch copy only, never
  in Jeff's log. Nothing repairs them. The builder now prints, for example,
  `note: seq 269 is carried by 2 sign-offs: 0269_…, 0270_…` and exits 0
  (`tests/test_model_review.py::test_the_builder_notes_two_signoffs_that_carry_one_seq_and_folds_on`).
  On Jeff's real log it prints nothing.

## Jeff's log, untouched

`C:\workspace\tolstack\data\inbox\model-review\`: before, 268 files, sha256 of
the files concatenated in name order `837415c32ec1…ba6a6`. After, 282 files.
The first 268 by name give the same digest, `837415c32ec1…ba6a6`. The 14 new
ones (0269–0282, all written at 2026-12-12 21:42 local) are
`agent:the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered`'s
sign-offs through `scripts/review_model.py`, a concurrent session. None is a
`viewer:` event, and every press of this session landed in the scratch copy
(0269–0272 there). That session's served log, written by the old code, has no
`files` yet. The page reads past that, and the next build or press puts
`files` back.

## Gotchas

- **The handoff's "the model's Checklist" suite no longer exists.** It became
  "the grid is the checklist" on 2026-12-11. `--only "the model's Checklist"`
  matches nothing, so there is one suite to run.
- **The main checkout's projections are built from `master`,** which is 35
  commits ahead of `integration` (v2 has 263 lines there, 261 here). So
  `--repo C:/workspace/tolstack` turns two of the suite's checks red ("one row
  per node and edge", "the head counts the lines") with no change of mine in
  them. A scratch root with only the topology and model-review projections
  rebuilt left the kinematic check red. A full rebuild of all eleven
  projections into the scratch root gave 20/20.
- **The edit guard refuses a junction whose target is in the main
  checkout's `data/meshes`.** It reads the target as a write to a tracked
  file. Point the scratch root's `data/meshes` junction at another scratch
  copy (`b2walk/data/meshes`) instead.
- **A driver serving the grant from a tree with no `data/` dir** (a `git
  archive apps` export) answers the grant's bare `data` lookup with "not
  found", and the page says "choose the tolstack folder". Route `data` itself
  to the scratch root as well as `data/...`. The first "before" run lost
  20 minutes to this.
- **Two more specs anchored on code this change moved**:
  `the-signed-row-turns` (the state swap in `signLine`) and
  `a-cancelled-folder-pick-...` (the `.catch` in `go.onclick`). An earlier
  grep only for specs whose `file` was the writer missed them, and
  `tests/test_mutation_witnesses.py`'s anchor check caught them. Grep the
  anchors' text, not just the `file` field.
- **A hold on the file's close cannot see a late-built event.** The new
  writer builds its event right after the inbox listing, long before any
  close, so a gate in `createWritable().close()` let the mutation that
  builds from the live answers pass ("the witness cannot see the
  difference"). The hold belongs where the event is numbered, on the inbox
  listing (`window.__listGate`). The fake grant then needs the inbox folder
  to exist, empty: on a bare `data/` the writer skips the listing, numbers
  past an empty inbox and is never held. With both changes the spec
  witnessed.
- **A witness run with `--repo <scratch>` needs `docs/` there too.** The
  node-fs tier reads the worksheets from `<repo>/docs/tolerance_stacks/`, so
  without it every fast entry is "red before the mutation" (650/655). A
  `docs` junction in the scratch root, pointing at the worktree's own
  `docs`, fixed it, alongside the `venv-win` junction the python entries
  need.

## Verification record

- Default tier, worktree:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` gave
  3297 passed, 26 skipped, 2 failed (`tests/test_viewer_js_suite.py` and
  `tests/test_annotate_js_suite.py`, the deliberate worktree reds: their
  `[real]` tiers have no projection here) in 701 s. That is over budget;
  the measurement is appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`
  and the ledger row is recorded.
- Fast tiers on the scratch root built from this branch:
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/signpress`
  655/655 with no tier skipped;
  `node apps/annotate/run_tests.cjs --repo …/signpress` 344/344. In the bare
  worktree: 552/552 plus the node-fs tier skipped, and 344/344.
- Browser:
  `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/signpress --only "the grid is the checklist"`
  20/20 (ledger row `partial`). Against `--repo C:/workspace/tolstack` the
  same suite is 18/20, the two reds being master's 263-line topology (see
  Gotchas).
- Witness: one batch of the nine browser and fast specs added or re-pointed,
  `--repo …/signpress`, 9/9 witnessed in 6m26s, after a first batch that
  was 5/9 for the two reasons above. Then the python spec alone, 1/1.
- `pytest -q tests/test_model_review.py`: 20 passed, which includes the
  served log now holding `files` and the twin-seq note.
- Jeff's inbox: see "Jeff's log, untouched". At the end of the session the
  first 268 files still digest to `837415c32ec1…`.

## Scratch left behind

`C:\workspace\tolstack\data\scratch\signpress\` (gitignored): the root built
from this branch, `tools/build.sh`, `tools/press.mjs` (the DoD driver;
`--hold <ms>` holds an event write) and the logs. It holds junctions to
`b2walk/data/meshes`, the main checkout's `venv-win` and this worktree's
`docs`. Remove those three junctions from PowerShell (`cmd /c rmdir`) before
deleting the folder, so the targets survive. `before/` is `integration`
1aee06c8's `apps/`. All of it is safe to delete once this lands.
