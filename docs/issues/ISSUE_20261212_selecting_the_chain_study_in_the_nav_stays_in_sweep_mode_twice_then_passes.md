---
type: bug
priority: low
status: resolved
resolution: resolved 2026-12-12 by the_pane_answers_a_hover_while_it_opens -- the fix shape built (the row waited for, the page selection seen to move, a miss says which); ten runs green
area: tests/browser
reporter: agent
class: timing_assertion_under_load
found_by: docs/sessions/HANDOFF_20261211_four_open_rows_close_on_what_is_already_in_hand.md
---

# Selecting the chain study in the nav left the 3D pane in sweep mode, twice, then passed

`scripts/run_viewer_browser_tests.mjs`, suite "3D pane follows the selection
(sweep, bind, reload, hover)", step 2. The step clicks
`navRow("study", "vpa_pitch_linkage_travel_between_end_stops")` and waits 60 s
for the pane to leave sweep mode. In the review of
`four_open_rows_close_on_what_is_already_in_hand` on 2026-12-12 it failed 29/32,
twice in a row:

- in the whole browser tier, at tree `dd87707a`;
- then `--only`, on the same tree and root, straight after.

These three sub-checks were red both times:

- `[real] selecting a chain study in the nav leaves sweep mode: the bar is gone and the annotator lists that study's elements`
- `[real] ...and the head line follows it into bind mode, named by the study and not by the mode`
- `[real] in bind mode a feature's pencil opens its form in the tree's place and arms the pane at one of the feature's own ends`

The runner's `saw:` line shows the pane after the 60 s wait:

- still `mode: "sweep"`, with the selection on `pitch_link_cotter_hole_clearance`;
- the head line reads "vpa pitch chunk2 p2";
- the iframe is still the v1 kinematic study's sweep URL.

So the nav click either never landed on the chain-study row or never reached
the pane.

It then passed 32/32 four times:

- on an integration baseline (`50ff97fa`);
- on that baseline with the handoff's topology JSON applied;
- on that baseline with the handoff's code applied as well;
- `--only` again on the original merge root and tree.

The handoff touches no `apps/` file and no v1 data, and both kinematic
projections' v1 study was byte-identical between the two roots. That points to
timing, not to the diff. The two failing runs came straight after the scratch
build and the default tier, with other agents on the box. This is the same
class as the deferred
`ISSUE_20261029_three_d_pane_nav_body_checks_fail_in_a_loaded_full_run.md`,
but a different step: the click is fire-and-forget (`.catch(() => {})`) and
nothing confirms the nav row was found before the 60 s wait starts.

Fix shape: wait for the chain row to be present and visible, click it, and
assert the page's own selection moved before waiting on the pane. A failure
then names the step that missed.

## 2026-12-12 — another sighting (review of `the_last_three_bodies_are_worked_down_the_hit_list`)

Same three sub-checks red in the whole browser tier (29/32, 55/56 suites,
`--repo C:/workspace/tolstack/data/scratch/lt1212/after`, at `cc52fb9c`). The
same suite run alone on the same root right after: 32/32. That diff changes
no viewer or annotate code, only the Checklist suite's choice of line to sign.

## Resolved 2026-12-12 -- the_pane_answers_a_hover_while_it_opens

The fix shape is built. Before the 60 s wait on the pane, the step:

- waits for the chain study's row to be visible (30 s);
- clicks it with `noWaitAfter`;
- waits for the row to read `.navtree__row--on`, the page's own selection
  (15 s).

A miss prints `DIAG chain study: row … ; page selection …`. Ten runs of the
suite were green on the scratch root, two of them with the default tier
beside them. A future red now names the step that missed.
