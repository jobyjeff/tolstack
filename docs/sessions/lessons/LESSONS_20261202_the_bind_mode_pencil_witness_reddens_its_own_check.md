# Lessons — the bind-mode pencil witness reddens its own check (2026-12-02)

**Fix chosen: harness sub-check, option 1.** The abort was not at the declared
check's wait but one step earlier, in the sweep-mode "hold the transport" block
of the same suite: after `holdRead` lapsed (no edit opened), an `inPane` read
`w.__embedTree.edit.sha256` and threw a TypeError, which took the suite down
before the bind-mode check ran. `scripts/run_viewer_browser_tests.mjs` now guards
that `inPane` (returns false when no edit is open) and skips the `holdChanged`
wait when `holdRead` is false, so the earlier check fails by name and the suite
runs on to the declared one. The mutation spec and the product are untouched:
the spec's own note says a different spelling left the check green, and
`readEditLines` throwing on a missing edit is caught and warned, so no product
fix was needed.

**Cost of the mutated run:** the `holdRead` wait still lapses at 120 s, so the
witness takes ~7 min.

## Outputs
- Witness (`--repo C:/workspace/tolstack --only browser__real-in-bind-mode-...84beba8c`):
  clean green, mutated `WITNESSED`, reddens the declared check, 6m54s.
- Clean suite `--only "3D pane follows the selection"`: 32/32 (142 s). A first run
  straight after the witness failed the declared sub-check once (322 s, so
  likely contention); the immediate rerun was 32/32 and I did not chase it.
- Fast tiers: viewer 522/522 (1 tier skipped: no projection in a worktree),
  annotate 335/335.
- pytest in the worktree: 2875 passed, 1 skipped, with
  `tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green` deselected
  (red in a worktree by design: no `data/projections/`).

## Gotcha
A fresh worktree has no `node_modules`; the witness runner then reports
"NOT WITNESSED (tier red before the mutation)" from ERR_MODULE_NOT_FOUND. Make
the junction (`mklink /J`) first.
