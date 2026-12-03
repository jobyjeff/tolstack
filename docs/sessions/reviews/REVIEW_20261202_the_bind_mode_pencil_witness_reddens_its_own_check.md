---
verdict: APPROVE (round 2; round 1 was REQUEST CHANGES)
---

# Review — the_bind_mode_pencil_witness_reddens_its_own_check (2026-12-02)

Branch reviewed: `handoff/the_bind_mode_pencil_witness_reddens_its_own_check` (919dc7c2),
merged into `review/...` for verification only; **not landed on integration**.

## Blocker

Deliverable 2 / definition of done: the witness must print WITNESSED. Re-run in this
review (`--repo C:/workspace/tolstack --only browser__real-in-bind-mode-a-feature-s-pencil-opens-its-form-in-t__84beba8c`):

    => NOT WITNESSED (another check reddened, but not the declared one) in 20m57s

This is the exact failure mode the handoff exists to fix (the declared check must be
the one that reddens). The lesson claims `WITNESSED` in 6m54s; this run did not
reproduce it (21 min, wrong check red). The lesson itself records an unexplained
flake ("failed the declared sub-check once ... did not chase it"), so the claim rests
on one run. The guard added to `scripts/run_viewer_browser_tests.mjs` (skip the
`holdChanged` wait, `if (!w.__embedTree.edit) return false`) does not by itself make
the declared check the one that reddens: a different check reddens first/instead.

## Asked of the author
- Find which check(s) redden under the mutation (run the mutated suite and read the
  failing names) and make the declared check the red one, or re-declare `expect_red`/
  the mutation if the suite legitimately reddens an earlier check by name.
- Repeat the witness at least twice before claiming WITNESSED; the 120 s `holdRead`
  wait lapsing makes the run slow and contention-sensitive.

## Not run
Clean suite, fast tiers and pytest were not re-run: the blocker decides the verdict.

## Round 2 (986bfbd6) — APPROVE
Round 1's blocker was a second throw site (the reopen after the hold block). Two
`.catch(() => {})` calls now let the suite reach the declared check.
- Witness re-run in this review: `WITNESSED` in 7m26s, reddens the declared check.
  (The author's own runs were 2 WITNESSED, 2 refused for a contention-red clean
  baseline; the suite's load sensitivity is pre-existing, not from this change.)
- Fast tiers: annotate 333/333, viewer 522/522 (projection tier skipped in a worktree).
- pytest: 2871 passed, 15 skipped, with the two `*_js_suite_is_green` tests deselected
  (red in a worktree by design: no `data/projections/`).
- Not run: the clean 32/32 in the main checkout; the witness runner's clean-baseline
  gate passed in the run above, which covers the suite green.
