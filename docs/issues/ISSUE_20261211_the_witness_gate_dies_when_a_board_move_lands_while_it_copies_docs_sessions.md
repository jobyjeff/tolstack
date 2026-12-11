---
type: bug
priority: med
status: resolved
area: tests/mutation-witness
reporter: agent
class: shared_mutable_state_across_worktrees
found_by: dispatch/docs/sessions/lessons/LESSONS_20261211_triage_sweep.md
handoff: docs/sessions/HANDOFF_20261211_the_witness_gate_survives_a_board_move.md
resolution: handoff completed 2026-12-11 -- closed automatically by dispatch when handoff `the_witness_gate_survives_a_board_move` moved to completed/; not independently verified.
---

# The witness gate dies when a board move lands while it copies `docs/sessions`

## What happened

At the 2026-12-11 batch merge (trunk `1ded5813` -> `2d4d22f8`), the post-merge
witness gate was run in the main checkout:

```
node scripts/run_mutation_witness_tests.mjs --changed-since 1ded581331cd7b74c81b52db208a529c1eb15e0d --budget-min 30
```

It exited 1 after 53 s, having reached **0 of 201** selected entries:

```
building the shadow tree at C:\workspace\tolstack\tmp\mutation-witness-35892
RUN ENDED EARLY -- unhandled rejection: ENOENT, The system cannot find the file specified. '\\?\C:\workspace\tolstack\tmp\mutation-witness-35892\docs\sessions'; it was between units; 201 never reached: ...
the tree moved during the run: it ran 7d013b5d and HEAD is now 35ae60f5
Error: ENOENT ... at copyDir (node:internal/fs/cp/cp-sync:145:22)
    at buildShadow (file:///C:/workspace/tolstack/scripts/run_mutation_witness_tests.mjs:1070:5)
```

While `buildShadow()` was copying, dispatch committed two board moves on trunk
(`7d013b5d` and `35ae60f5`, both `staged -> active (by the chain)`). Those moves
rename files under `docs/sessions/`. `SHADOWED` includes `["docs", "sessions"]`,
and `cpSync(..., { recursive: true })` fails outright when its source changes
during the copy. The identical command, re-run straight away, passed: 53/53
witnessed and 53 of 201 reached in 30m13s.

## Why it matters

`docs/sessions/` is the one tracked directory in this repo that something other
than the person running the command writes to all the time. The dispatch server
and the chain move handoffs there whenever a session starts or ends. The gate's
only valid place is the main checkout after the merge, so it always runs there,
next to those writers. When the race happens, the merge gate gives no answer and
the operator has to notice and re-run. Here that cost one extra run. In the
worst case the gate is skipped and someone cites an earlier run.

The 2026-10-01 per-run-shadow fix
(`ISSUE_20261001_two_mutation_witness_runs_on_one_worktree_corrupt_each_others_shadow.md`)
stopped two runs from destroying each other's shadow. It did not change how a
run copies a source tree that is changing under it.

## Fix direction (for whoever picks it up)

- Build the shadow from a git snapshot of `HEAD` (`git archive` or
  `git worktree add --detach`) instead of from the live working tree, at least
  for `docs/sessions/`. The ledger row already names the sha the run started
  on, so a snapshot is also the more honest input.
- Failing that, retry `cpSync` once on ENOENT/EBUSY. Or copy `docs/sessions`
  file by file and tolerate a file that disappears during the copy.
- In either case, check whether any witnessed guard actually reads
  `docs/sessions/`. If none does, it can move to `SHADOW_EMPTY_DIRS` like
  `docs/issues`.
