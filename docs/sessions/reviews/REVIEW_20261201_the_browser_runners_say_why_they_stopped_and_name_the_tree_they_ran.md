---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_the_browser_runners_say_why_they_stopped_and_name_the_tree_they_ran.md
reviewer: agent
date: 2026-12-01
verdict: APPROVE
blockers: 0
---

# Review — the browser runners say why they stopped and name the tree they ran

Merge of `handoff/...` into the review branch was clean (no conflict).

## Checked

- Diff against the three deliverables: `beginRun`/`noteEndReason` print one `RUN ENDED EARLY` line and append a
  `partial` row (`ended`, `in_unit`, `never_reached`, `units`); start identity taken once, `moved_to` when HEAD
  moved; the witness runner writes its own whole-run row (`merge`, `sweep` for `--full`, `--only` stays `partial`)
  with `slot_wait_s` apart from `seconds`. No suite body touched; dispatch untouched. CLAUDE.md wording matches.
- `tests/test_browser_runner.py` (28 tests, incl. forced throw / reject / exit / noted / signal / kill / finish /
  moved fixtures): 28 passed in the review worktree.
- `node apps/viewer/run_tests.cjs` 622/622; `node apps/annotate/run_tests.cjs` 335/335.

## Not run here

- The whole browser tier and a browser `--only` run: no `node_modules/playwright-core` in a worktree
  (`ERR_MODULE_NOT_FOUND`, the known worktree limit). The change touches the runners' ledger/exit paths only, and the
  handoff's lesson cites a real `--only` row (`seconds 26`, `slot_wait_s 1`). Witness gate: the diff reaches no guard
  anchor; the tactical run cited 1/1 witnessed.
- Full default pytest not re-run (the handoff's run: only the by-design worktree red `test_viewer_js_suite_is_green`).

## Notes (non-blocking)

- The 11-30 death was not reproduced; the lesson says so plainly and covers the hard-kill case with a wrapper line,
  pinned by source text rather than a wrapper test. Acceptable per the handoff ("if it cannot be reproduced, say so").
- Browser-tier `seconds` is now the run alone (was run + queue): a deliberate, documented change; old rows include the queue.
