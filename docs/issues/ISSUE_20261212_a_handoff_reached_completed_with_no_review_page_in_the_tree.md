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
