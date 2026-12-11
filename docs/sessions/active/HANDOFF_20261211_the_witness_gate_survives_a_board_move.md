---
priority: med
depends_on: []
model: sonnet
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — the_witness_gate_survives_a_board_move: a board move during the shadow copy no longer ends the merge gate

Source: `docs/issues/ISSUE_20261211_the_witness_gate_dies_when_a_board_move_lands_while_it_copies_docs_sessions.md`
(med; read it in full). It cost the 2026-12-11 batch merge a dead run: the
post-merge gate
`node scripts/run_mutation_witness_tests.mjs --changed-since 1ded5813… --budget-min 30`
exited after 53 s with `ENOENT … tmp\mutation-witness-35892\docs\sessions`,
0 of 201 entries reached, because the chain committed two board moves
(`7d013b5d`, `35ae60f5`) while `buildShadow()` was `cpSync`-ing `docs/sessions/`.
The identical re-run passed 53/53. Baseline: master. Scope:
`scripts/run_mutation_witness_tests.mjs` (`buildShadow`, `SHADOWED`,
`SHADOW_EMPTY_DIRS`) and its tests. Do NOT touch the registry's entries or any
guard. `the_contributor_row_preview_witness_is_witnessed_again` (staged) edits
one registry entry, not the runner; the two are independent.

## Deliverables

1. **First, measure:** does any witnessed guard read `docs/sessions/`? If none
   does, move it from `SHADOWED` to `SHADOW_EMPTY_DIRS` the way `docs/issues`
   already is, and that is the fix. Say in the lesson which guards you checked
   and how.
2. **If some guard does read it**, build that part of the shadow from a git
   snapshot of the sha the run started on (`git archive`, or `git worktree add
   --detach`), not from the live tree. The ledger row already names that sha, so
   the snapshot is also the honest input. A retry on ENOENT/EBUSY is the
   fallback only if the snapshot is impractical; say why if you take it.
3. A test that reproduces the race: remove or rename a file under the source
   `docs/sessions/` while the shadow is being built (a seam or hook is fine), and
   the run still builds its shadow.

## Definition of done

- The race test is red on master and green on the branch.
- `node scripts/run_mutation_witness_tests.mjs --changed-since master` (the
  branch's merge-tier spelling) and the default tier green.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_the_witness_gate_survives_a_board_move.md`):
  which of 1 or 2 you did, with the evidence.
