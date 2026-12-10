---
type: bug
priority: low
status: deferred
area: tests/browser
reporter: agent
found_by: docs/sessions/reviews/REVIEW_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md
class: timing_assertion_under_load
defer_until: 2027-01-09
resolution: deferred (triage 2026-12-10): low by default, 30 days
---

# The rail suite's pane-play check samples before the pane's transport has started

`annotate rail holds still`, sub-check `[real] playing the pane's own transport moves the page's angle, chart cursor and grid numbers with the linkage`, read red three times in four runs on 2026-12-10, during round 3 of the review of `the_same_faces_on_another_mesh_are_not_a_correction`:

| tree | runs | result |
|---|---|---|
| integration `418c17a3` (detached baseline) | 2 | 8/9, 8/9 |
| review merge `2a15eba2` (integration merged in) | 2 | 8/9, then 9/9 |
| review `8969925b`, whole browser tier | 1 | 9/9 |

The pane does play. The red runs show the transport holding at the start for eight samples and then moving:

> `pane play: [pane 0.00 angle -7.0 cursor 508] ×8, [pane 12.00 angle -1.0 cursor 482] [pane 18.00 angle 11.0 cursor 422.17] ×2`

So the check's sampling window opens before the transport has left the start, and on a loaded box it closes before enough samples have moved. The reds came right after two projection rebuilds and other `--only` runs. Nothing in either diff touches the pane transport.

## What would close it

The check should wait for the pane's first `annotate:pose` past the start (or for the pane's own playing state) before it opens its sampling window, rather than sampling on a fixed clock from the click.
