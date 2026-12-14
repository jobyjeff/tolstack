---
type: chore
priority: low
status: deferred
area: viewer/checklist
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261211_the_grid_is_the_checklist.md
class: unpaired_hand_copy
defer_until: class:unpaired_hand_copy
---

# The grid's count filters hand-copy two verdict words, paired by nothing

`apps/viewer/views/checklist.js` (the_grid_is_the_checklist, 2026-12-11)
keys `VA.REVIEW_FILTERS` by hand: `signed`, `wrong`, `needs_jeff`.
`VA.reviewFilterKeeps` then compares a line's folded state to the key itself
(`return state === filter`), so `wrong` and `needs_jeff` are second copies of
`tolerance_stack/model_review.py`'s `VERDICTS[2]` and `VERDICTS[3]` — which
the page already has, generated, as `VOCAB.list("REVIEW_VERDICTS")`, and which
`VA.reviewCounts` (three screens up, same file) reads by index.

Nothing pairs the two. If a verdict word were renamed in Python and
regenerated, the header's count would keep counting (it reads the generated
list) while its filter showed zero rows, and the fast tier's filter test would
still pass on its own literal fixture.

The same diff routes `VA.REVIEW_SOURCE_KINDS` through `VOCAB.table(...)`,
which throws on a missing key — the right mechanism, applied to one of the two
tables (the overlay's "one vocabulary-keyed table and one hand-keyed table in
the same diff" shape).

Fix shape: derive the filter test from the generated list (a filter names the
verdict it shows, e.g. `{ verdict: V[2] }`) or add a fast test asserting every
non-`signed` key of `REVIEW_FILTERS` is a member of `REVIEW_VERDICTS`. The
keys are also the `?review=` address (README deep-link table), so keep the
spelling and pin it rather than rename it.

Low: the verdict words are in every stored sign-off event, so a rename would
break far more than this filter, and nothing renames them today.

## 2026-12-14 triage sweep

Low, deferred onto class:unpaired_hand_copy (program R2, built, not yet done).
