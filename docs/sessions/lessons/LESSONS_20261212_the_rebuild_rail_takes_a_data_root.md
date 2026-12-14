# Lessons — the_rebuild_rail_takes_a_data_root (2026-12-12)

`scripts/rebuild_projections.ps1` now takes `-DataRoot`, `-Tree`, `-AllowOlderTree`, `-Skip`;
the twelve steps are one `$Steps` list run by one loop.

## Full scratch build, wall time per step (this box, scratch root `data/scratch/rail1212/data`)

| step | time |
|---|---|
| js vocabulary | 1 s |
| topology | 4 s |
| viewer results | <1 s |
| part names | 1 s |
| viewer crops | 1 m 57 s |
| feature identity bindings | 1 s |
| feature fits | 3 s |
| feature frames | 1 s |
| contact suggestions | 16 m 52 s |
| model review | 1 s |
| feature sensitivities | 1 s |
| kinematic | 6 s |

Whole rail 19 m 09 s plus stamps. `-Skip contacts` rail: 2 m 03 s, `contact_suggestions.json` byte-identical.
Main checkout `topologies.json` stamp before and after: `2d4d22f88270`, mtime unchanged.

## Decisions not in the handoff

- `-Skip` takes short **keys** (`contacts`, `identity`, `part names`, ... — the handoff's own list), not the printed step
  names; the handoff's DoD spells `-Skip contacts`. Both live in `$Steps` (`Name`, `Key`).
- `-Tree` without `-DataRoot` is refused: the worktree's own `data/` dies with it.
- Feature identity takes `--data-root` but has no `--allow-older-tree`, so the flag is not forwarded there (a test pairs
  each row's `Older` against the builder's source). Four steps passed `--data-root` before; they still do without `-DataRoot`.
- Stamps print nine files (the rail's list), not eleven; contact suggestions has no stamp line (unchanged from before).
- A witness spec anchored on the old `Invoke-Step -Name "feature identity bindings"` text; re-pointed to the `Script =` field.

## Gotchas

- The viewer node tier against a scratch root also needs `<root>/docs/tolerance_stacks` (five real worksheet checks fail
  "must be readable" without it); 652/652 with it copied.
- A build started with `Start-Process -WindowStyle Hidden` died silently on step 1 when my turn ended (30 min lost).
  Run it as a harness background job instead.
- Default tier in a worktree: 4 failed / 3299 passed / 26 skipped in 11 m 38 s. Two reds were mine (ARCHITECTURE quantifier,
  witness anchor), fixed after; the other two are the designed worktree reds (`test_viewer_js_suite`, `test_annotate_js_suite`).
  Skips are `[real]` stale-projection pairings against the main checkout's older projections.

## Of the nine hand-written build scripts

Eight are replaced by the flags (`-Skip` for the subset ones: fresh1211, four1211, sf1211). `blade1211` passes
`--topologies-dir` (an alternate topology folder) to the topology builder, which the rail does not forward. `lt1212`, `pp1211`,
`fm1212` no longer exist on disk, so I could not check them.
