---
type: bug
priority: med
status: resolved
area: tests/browser
reporter: agent
class: real_suite_gated_on_live_log_state
found_by: docs/sessions/HANDOFF_20261202_each_stop_is_a_contact_between_two_faces.md
handoff: docs/sessions/HANDOFF_20261204_the_right_click_premise_strips_the_step_faces_proposals_too.md
resolution: triage 2026-12-04: staged the_right_click_premise_strips_the_step_faces_proposals_too (a browser check red on trunk that every review has to explain)
---

# The right-click menus suite's tree-accept check is red on the live log: its premise keeps a high proposal standing

`scripts/run_viewer_browser_tests.mjs`, `testContextMenus`, has 12 sub-checks.
The last one fails on today's served log, and the other 11 pass:

> `[real] a feature with one suggestion and nothing bound offers Bind the
> suggested faces, which writes exactly the events the form's tick writes …`

The output is `accept from the tree []; the form's tick [{"verdict":"bound",
"ratifies":"proposal-0030-piston_head_upper_thickness-to", …}]`. The tree's
row menu writes nothing.

**This diff did not cause it.** It is red on two different trees on
2026-12-03, both against roots built with Jeff's log at 181 events:

- review `each_stop_is_a_contact_between_two_faces`, tree `6ab10364`
  (`data/scratch/rv_stop1203.browser.txt`). That diff touches nothing under
  `apps/` and nothing the suite reads.
- a sibling review's tree `4817cf35` (`data/scratch/rvd2.chain.browser.log`,
  and red again in `rvd2.rerun_rightclick.log`).

**Likely cause, not proven.** `premiseLog` (the premise
`the_real_browser_checks_hold_their_premise_by_construction` built for
`ISSUE_20261124_the_right_click_menus_browser_suite_skips_once_jeff_binds_the_step_face_the_menu_offers.md`,
now `resolved`) strips every event whose **`feature_key`** is the step face.
That includes Jeff's accept, `0147` (2026-12-03T01:03Z,
`ratifies: proposal-0030-…`). Proposal `0030` is keyed by **`stack_key`**
(edge `piston_head_upper_thickness`, `to`) and is `confidence: high`, so it
survives the filter. Since 2026-12-02 an unanswered high proposal stands as
the feature's binding (`standing_proposal`, `docs/ANNOTATION_SURFACE.md`). The
premise "one suggestion and nothing bound" then no longer holds, and the row's
menu stops being `edit,accept`.

This is a re-sighting of a class the resolved issue settled once: a premise
built by construction is still read through a fold whose rules moved
afterwards.

Fix shape: build the premise from the fold, not from one key field. Strip the
step face's proposals by `stack_key` as well and re-serve `0030` as `medium`,
or pick a premise feature whose only proposal is not `high`. Then add a
fixture case that puts a high proposal and an accept on the premise feature,
and assert that the suite still sees `edit,accept`.

## Addendum 2026-12-03 (review of the_december_2_rulings_are_entered)

The same sub-check is red on **integration alone**. The run was `--only "the right-click menus …"` at integration `3ea8d2ed`, in a detached scratch worktree (`data/scratch/rvd2_base`, log `data/scratch/rvd2_base.rightclick.log`). Its projections were rebuilt there, and its inputs were copied from the review merge's root. The result was 11/12, with the same `accept from the tree []`. So neither review's diff caused it.

That review had filed this independently as `ISSUE_20261203_the_right_click_menus_trees_accept_writes_nothing_on_integration.md`. That file is now closed as a duplicate of this one.
