---
verdict: APPROVE
---

# Review — the_witness_gate_survives_a_board_move (2026-12-11)

Deliverable 1 taken: `docs/sessions` moved from `SHADOWED` to `SHADOW_EMPTY_DIRS`.
Independently checked: of the 26 suites the witness specs name, none reads
`docs/sessions/` contents (only exclusion mentions). Race test
`test_a_board_move_under_docs_sessions_cannot_end_the_run` passes on the branch
(handoff reports red on master). `tests/test_projection_freshness.py` green.
`--changed-since master` witness gate: 0 of 1158 entries reachable (diff touches
no registry anchor), exit 0.

Note: `test_two_different_repo_roots_both_still_succeed` fails in this long-pathed
review worktree (`copytree` WinError 3 on long `docs/sessions` file names under
tmp_path, MAX_PATH) — an environment effect of the worktree path, not of the diff,
which does not touch that test's copy. The full default tier is the batch merge's.

The race test proves the shadow no longer reads the directory, not a true mid-copy
rename; accepted, as nothing else in `SHADOWED` is written by another process.
