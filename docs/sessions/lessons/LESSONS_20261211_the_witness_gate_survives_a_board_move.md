# Lessons — the_witness_gate_survives_a_board_move (2026-12-11)

## What I did: deliverable 1 (no snapshot needed)

`docs/sessions` moved from `SHADOWED` to `SHADOW_EMPTY_DIRS` in
`scripts/run_mutation_witness_tests.mjs`, the way `docs/issues` and `docs/reference`
already are. No guard reads its contents, so the git-snapshot route (deliverable 2)
and a retry were not needed.

## Evidence that nothing witnessed reads `docs/sessions/`

- The python tier runs one test file each. I took the 25 test files the registry's
  specs name (`grep -rhoE "tests/test_*.py" scripts/mutation_witnesses`, less
  `tests/test_mutation_witnesses.py`, which the runner forbids as a witnessed suite)
  plus `tests/claims_registry.py`, and grepped them for `docs/`, `"docs"`, `os.walk`,
  `rglob`, `ls-files`.
- The only whole-tree walks are `live_documents()` in `test_tolerance_stack.py`
  (`_HISTORICAL_DIRS` prunes `docs/sessions`) and `claim_corpus()` in
  `claims_registry.py` (`HISTORICAL_PREFIXES`). Both skip it whether or not it exists.
  `test_sop_vocabulary.py` has the same exclusion but is not a witnessed suite.
- `tests/test_topology_prose_for_a_reader.py` does read `HANDOFF_*.md` under
  `docs/sessions/`, but no spec names it.
- Node tiers: `grep` of `apps/*/run_tests.cjs`, `apps/annotate/run_browser_check.mjs`
  and `scripts/run_viewer_browser_tests.mjs` finds only comments and a `--shots` example
  path.
- The runner's own freshness-coverage check (`shadowGaps`) is clean with the move
  (`tests/test_projection_freshness.py` green).

If a future witnessed guard needs handoff files, it will get an empty directory in the
shadow and fail on its clean run, which is loud. Build that part from `git archive` of
the run's sha then; do not move it back to `SHADOWED`.

## The race test

`test_a_board_move_under_docs_sessions_cannot_end_the_run` (in
`tests/test_mutation_witness_shadow_concurrency.py`, `@pytest.mark.sweep` like its
neighbours: it copies the whole repo). The move itself is not schedulable, so it forces
the outcome: a scratch repo with no `docs/sessions/`, which is the same ENOENT out of
`cpSync`. Red on master (`ENOENT` crash, `Node.js v24` banner), green on the branch.
Deliberate scope: it proves the shadow no longer reads that directory, not that a
mid-copy rename is survived by anything else — nothing else in `SHADOWED` is written
by another process.

## Notes

- I used `git stash push -m ... -- <path>` once to run the test against master's runner,
  and popped it straight away. A worktree branch checkout would have avoided touching the
  shared stash.
- The default tier does not run `-n 16` here: `pytest-xdist` is not installed in the main
  venv, so the whole tier is single-process.
