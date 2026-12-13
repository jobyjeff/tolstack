---
type: chore
priority: low
status: open
area: dispatch / board (review landing)
reporter: agent
audience: strategy
class: review_record_missing
found_by: docs/sessions/HANDOFF_20261211_batch_2_is_walked_counted_and_the_next_is_staged.md
---

# A handoff reached `completed/` with no review page in the tree

`four_more_drawings_are_linked_to_their_parsed_callouts` was moved
`active -> completed (merged, by the chain)` on 2026-12-12 04:06:52 (board
commit `74d367b3`), and the branch's commits are on `integration`. No
`docs/sessions/reviews/REVIEW_*four_more_drawings*.md` exists on
`integration`, on `master`, on any ref (`git log --all -- 'docs/sessions/reviews/*four_more*'`
is empty), or in the main checkout's working tree. The review ran: the
suite-time ledger has two review-role rows for the slug (a witness gate of
4 s at 12:04:52Z and a `partial` browser row of 268 s at 12:10:23Z), and the
review committed `00342327 review: overlay entry for callout-link handoffs`
(13 lines in `docs/prompts/REVIEW_AGENT.md`). The review worktree directory
`C:\workspace\tolstack-worktrees\four_more_drawings_are_linked_to_their_parsed_callouts-review`
is still on disk and empty (not a git repository).

So the verdict, the round count and the post-merge test record of that
review are nowhere a later reader can find them. The batch 2 reviewer's rate
table carries "no review file found" for that row.

Every other batch 2 handoff has its page. Whether the page was never written
or was written and lost with the worktree is not knowable from the tree.

**Ask (strategy / dispatch):** the chain's `active -> completed` move could
require a `REVIEW_<date>_<slug>.md` on the merged tree, or warn when there is
none, the same way a handoff with no lesson is already visible on the board.

## Second sighting, 2026-12-12 (the batch 2 walk's reviewer)

`batch_1_is_walked_counted_and_the_next_is_staged` has the same shape: moved
`active -> completed (merged, by the chain)` on 2026-12-11 06:30:05 (board
commit `1ded5813`), and no `REVIEW_*batch_1_is_walked*.md` was ever added on any
ref (`git log --all --diff-filter=A -- 'docs/sessions/reviews/*walked_counted*'`
is empty). The suite-time ledger has only its tactical row (default tier,
689 s, 2026-12-11T14:15:22Z); the `review/` and `handoff/` branches are
deleted, and the review worktree directory
`C:\workspace\tolstack-worktrees\batch_1_is_walked_counted_and_the_next_is_staged-review`
is on disk and empty. So of the three handoffs that ended a batch or linked
drawings in this loop, two reached `completed/` with no review record in the
tree. The batch 2 walk's own review is
`docs/sessions/reviews/REVIEW_20261212_batch_2_is_walked_counted_and_the_next_is_staged.md`,
committed on its review branch before the landing.
