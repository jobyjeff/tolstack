---
type: chore
priority: med
status: resolved
area: dispatch / board (staging from a worktree)
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261210_batch_1_is_walked_counted_and_the_next_is_staged.md
resolution: 2026-12-11 strategy session -- option 3, narrowly. dispatch 9aa2cfbe lets a worktree session git add new docs/sessions/HANDOFF_*.md files at a main checkout's staged root and commit only those; the batch 2 reviewer's handoff names the exact form and has its first handoffs depend on the reviewer so the chain starts the next batch.
---

# A batch reviewer cannot stage the next batch in the main checkout

`batch_1_is_walked_counted_and_the_next_is_staged`, deliverable 8, says: write
the next batch's handoffs into the main checkout's sessions root
(`C:\workspace\tolstack\docs\sessions\`) and commit them there, and if the
worktree guard refuses, commit them on the branch and file this issue.

It refused. `cp` into the main checkout went through (the guard models
`Write`, redirects and the git verbs, not a copy), but `git add` of the eight
files was blocked by `dispatch/hooks/main_checkout_edit_guard.py` rule 1: a
worktree session touching the main checkout's tracked tree. The copies were
removed again so the main checkout is clean, and the eight handoffs are
committed on `handoff/batch_1_is_walked_counted_and_the_next_is_staged` under
`docs/sessions/` (the staged root):

- `HANDOFF_20261211_the_fresh_reads_sure_findings_are_entered_in_the_model.md`
- `HANDOFF_20261211_four_open_rows_close_on_what_is_already_in_hand.md`
- `HANDOFF_20261211_the_pitch_plate_is_worked_down_the_hit_list.md`
- `HANDOFF_20261211_the_last_three_bodies_are_worked_down_the_hit_list.md`
- `HANDOFF_20261211_four_more_drawings_are_linked_to_their_parsed_callouts.md`
- `HANDOFF_20261211_the_small_findings_of_the_batch_1_walk_are_fixed.md`
- `HANDOFF_20261211_a_projection_reads_stale_when_a_linked_drawing_is_re_exported.md`
- `HANDOFF_20261211_batch_2_is_walked_counted_and_the_next_is_staged.md`

**What this costs.** The board reads the main checkout's sessions root, so
batch 2 is invisible to it until this branch is reviewed, merged into
`integration` and batch-merged to trunk. Batch 1 took 12 hours from first
launch to last completion; its reviewer's staging now waits one review and
one batch merge more than the plan's loop assumed.

**Options for the strategy session:**

1. The review agent that merges this branch also moves the eight files into
   the main checkout's root (a review runs in a worktree too, so the same
   guard applies; it would need the operator's hand or an exemption).
2. Let the batch merge do it: the files are on `integration` after the
   review, and the batch merge to trunk puts them in the main checkout's
   root as staged. No change anywhere; the cost is the wait above.
3. Give the batch reviewer's handoff an exemption in the guard for
   `docs/sessions/HANDOFF_*.md` at the sessions root, since staging is the
   deliverable and a staged handoff is exactly the file the board expects to
   appear there (the guard's own reason, "lands outside your branch", is the
   point here).

Recommendation: 3, narrowly (new files at the sessions root only, never a
replace), or 2 if the guard is to stay as it is.
