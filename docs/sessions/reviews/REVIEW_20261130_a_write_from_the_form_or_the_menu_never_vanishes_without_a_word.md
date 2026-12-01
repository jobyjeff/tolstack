---
type: review
handoff: docs/sessions/active/HANDOFF_20261125_a_write_from_the_form_or_the_menu_never_vanishes_without_a_word.md
reviewer: agent
date: 2026-11-30
verdict: APPROVE
blockers: 0
---

# Review — a_write_from_the_form_or_the_menu_never_vanishes_without_a_word

Merge: `handoff/<slug>` was not yet in `integration`; it landed on the review
branch as a fast-forward (no conflicts).

## Verified (all five deliverables read against the diff)

1. Tick with several proposals: each further answer is now
   `buildCorrectionEvent(prev, …)`. Annotate check + Python-fold pairing test
   (`test_a_tick_answering_several_proposals_…`) stand on note/`M`/owner.
2. Row-menu Unbind: opens the form and runs its Unbind (`formThen`), so
   `formWrite` carries the refusal; `navform__failed` line, Unbind marked.
3. Transport: option (a), controls disabled with hover, verbs refuse, Space and
   arrows swallowed. Lesson states the choice and why.
4. Lost press: rebuild deferred while a pointer is down or a fold eases, flushed
   on release; 10 s cap. The two-quiet-seconds wait is gone.
5. Next ends at the last feature; doc updated to the rule as built.

Covered issues are `resolved`; lesson present.

## Tests run

- Fast: annotate 330/330, viewer `--repo` 618/618.
- pytest subset (identity fold, vocab, feature identity, witnesses, type scale):
  206 passed.
- Full pytest on the merged tree in the worktree, `test_viewer_js_suite`
  deselected (its `[real]` tier is covered by the `--repo` run above):
  2622 passed, 1 skipped, 5 deselected, 472 s. Not exercised in the worktree:
  the `[real]` pieces of the viewer JS suite via pytest.
- Browser, one `--only` each: feature form 14/14, right-click menus 11/11, tree
  holds still 5/5 (without the quiet wait), 3D pane 32/32 on one run.
- Witness: gate with `--changed-since` exited 0; the five new specs re-checked
  with `--only` (see below).

## Findings

- **nit / pre-existing flake**: the 3D-pane suite fails one sub-check in some
  runs (three runs on the merged tree: 31/32, 32/32, 31/32, a different
  pre-existing check each time; three runs on an `integration` export: 27/30,
  30/30, 30/30). Same lost-click class the handoff's lesson names; present
  without this diff, so not a blocker. Worth a sweep of that suite.
- **nit**: a standalone pane's rail Pick is now held too (it carries an edit);
  the lesson records this.
