---
type: bug
priority: high
status: open
area: tests/browser
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_display_buttons_act_and_the_active_path_is_one_heavy_line.md
---

# The Checklist suite reads the fake folder before the sign-off is written, once the live log has already signed that line

`scripts/run_viewer_browser_tests.mjs`, `testTheChecklist` (added by
`every_feature_and_edge_is_on_a_hit_list`, 2026-12-10). The browser suite
"the model's Checklist" signs `feature:hub_spindle_bore_axis` from the page.
It then waits for that row's `data-review-state` to read `checked`, and reads
the in-memory folder for the written event. Two things are wrong with that.

1. **The wait can be satisfied before the click.** Since 2026-12-11 04:54Z
   the main checkout's `data/inbox/model-review/` has held 95 real sign-offs,
   including `0002_feature_hub_spindle_bore_axis_review.json` with verdict
   `checked` (`recorded_by: agent:the_first_body_is_worked_down_the_hit_list`).
   A root built from that inbox serves the row as `checked` already. So
   `waitForFunction` returns at once, the read runs before the page's
   asynchronous write, and `getDirectoryHandle("inbox")` throws
   `NotFoundError: nf`.
2. **Three checks are data-dependent.** "the pilot bore's row reads the served
   log's verdict" is red on that root even on `integration`'s own tree (14/15).
   "a sign-off on the page writes one event in the script's shape" also
   asserts exactly one file in the inbox, named `0001_…`.

Measured in the review of
`the_display_buttons_act_and_the_active_path_is_one_heavy_line`, on a root
built from the merged tree (`data/scratch/rv1211`):

| tree | inbox | result |
|---|---|---|
| merge (`aae90438`) | live, 95 events | 12/15: pilot bore, sign-off write, served copy |
| `integration` (`93355537`) | live, 95 events | 14/15: pilot bore |
| merge | empty | 13/13 PASS |

A hand probe of the same flow on the merge, waiting 2.5 s after the click,
found the write made (`data/inbox` and `data/projections` created, row
`checked`). The merge repaints the toolbar after the pane paints, which makes
it slower to reach the write and so loses the race; `integration` happens to
win it.

**Why high:** the batch merge's whole browser tier runs against the main
checkout's live data, which now has those events. This suite will go red
there, on a tree that is correct.

Fix shape (for the suite's owner): wait on the write itself — poll the fake
folder for the event file, or wait on a state change that only the click can
cause — rather than on a row state the log may already hold. Make each
check's expectation follow the served log it reads (the pilot bore's
verdict, and the count and sequence number of the inbox's files) rather than
assume an empty one.
