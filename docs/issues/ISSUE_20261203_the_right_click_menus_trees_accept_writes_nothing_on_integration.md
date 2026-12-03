---
type: bug
priority: med
status: closed
resolution: duplicate of ISSUE_20261203_the_right_click_menus_tree_accept_check_is_red_on_the_live_log_the_premise_keeps_a_high_proposal.md, filed the same day by each_stop's review with the narrower cause (premiseLog keeps the high proposal 0030 standing); this file's integration-alone baseline is appended there
area: tests/browser
reporter: agent
class: real_suite_gated_on_live_log_state
found_by: docs/sessions/active/HANDOFF_20261202_the_december_2_rulings_are_entered.md
---

# The right-click menus suite: the tree's accept writes nothing, on integration as well

Found during the review of `the_december_2_rulings_are_entered` on 2026-12-03. The red belongs to **integration**, not to that branch.

**What is red.** The suite is "the right-click menus (a row's, a face's: …, the tree's accept against the form's tick)". It passes 11/12. The one failing sub-check is:

> [real] a feature with one suggestion and nothing bound offers Bind the suggested faces, which writes exactly the events the form's tick writes for the same suggestion taken: one bound event, the same faces, ratifying the same proposal

The run printed:

    accept from the tree []; the form's tick [{"verdict":"bound","supersedes":null,"ratifies":"proposal-0030-piston_head_upper_thickness-to","rejects":null,"retracts":null,"key":"piston_head_upper_214698_002@piston_head_upper_step_face","faces":[110]}]

**Where it reproduces.** It is red the same way three times:
1. In the whole browser tier, on the review merge `c8125bfc` (tree `4817cf35`), at scratch root `data/scratch/rvd2`.
2. With `--only` on that same merge.
3. With `--only` on **integration `3ea8d2ed` alone**. The baseline is a detached worktree at `data/scratch/rvd2_base`, with projections rebuilt there by `rebuild_projections.ps1 -RepoRoot`. Its input data was copied from the merge's scratch root.

It is not a flake. The handoff under review touches neither this feature nor the tree, nor anything about proposals.

**Likely cause (not verified).** Integration's `9ae998bc` ("a high proposal stands until a human speaks") makes a `high` proposal on an unwritten feature stand as its binding, marked `unchecked`. If proposal-0030 on `piston_head_upper_step_face` is `high`, the suite's premise breaks: the feature is no longer "nothing bound", so the tree offers something other than "Bind the suggested faces". That would explain an empty write from the tree, while the form's tick still ratifies the proposal.

The `a_high_confidence_proposal_stands_until_jeff_says_otherwise` review (`REVIEW_20261203_…`) says it lands "once the browser tier below is green", but it records no browser-tier result.

**Fix shape.** It is the same class as `ISSUE_20261124_the_right_click_menus_browser_suite_skips_once_jeff_binds_the_step_face_the_menu_offers.md`, which is resolved. Pick the subject from the folded state: a feature with one proposal and no *human or standing* binding. Or update the sub-check to what the tree now offers on an unchecked, standing proposal: accepting it writes the ratifying `bound` event. Which reading is right depends on what 9ae998bc meant the tree to do there.
