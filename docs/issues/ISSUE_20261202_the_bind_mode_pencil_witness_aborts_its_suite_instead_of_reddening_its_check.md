---
type: bug
priority: med
status: resolved
area: tests/mutation witnesses
reporter: agent
class: decayed_witness
found_by: dispatch/docs/sessions/lessons/LESSONS_20261202_triage_sweep.md
handoff: docs/sessions/HANDOFF_20261202_the_bind_mode_pencil_witness_reddens_its_own_check.md
resolution: triaged 2026-12-02 (triage): a red of the 12-02 batch merge's witness gate, staged as the merge-red fix outside the budget -- handoff completed 2026-12-03 -- closed automatically by dispatch when handoff `the_bind_mode_pencil_witness_reddens_its_own_check` moved to completed/; not independently verified.
---

# The bind-mode pencil's witness aborts its suite instead of reddening its check

The 2026-12-02 batch merge's witness gate,
`node scripts/run_mutation_witness_tests.mjs --changed-since 49fb731d --budget-min 30`
(main checkout at `151443f7`, 1607 s, exit 1), reported 16 of 17 reached entries
witnessed. One was not:

- `browser__real-in-bind-mode-a-feature-s-pencil-opens-its-form-in-t__84beba8c`
  (`scripts/mutation_witnesses/`). The suite is "3D pane follows the selection
  (sweep, bind, reload, hover)", and the declared check is `[real] in bind mode a
  feature's pencil opens its form in the tree's place and arms the pane at one of
  the feature's own ends`.

The run was repeated alone with
`node scripts/run_mutation_witness_tests.mjs --only browser__real-in-bind-mode-a-feature-s-pencil-opens-its-form-in-t__84beba8c`
(377 s, exit 1). The clean run is green. The mutated run gives `NOT WITNESSED --
the tier went red, but not on the declared check ... the suite ABORTED rather than
failing a check`:

```
WAIT LAPSED after 120.2s: pane: (w) => !!w.__sweep && w.__embedTree && w.__embedTree.edit && w.__embedTree.edit.read
warning: reading the feature's surfaces failed: TypeError: Cannot read properties of undefined (reading 'initial')
    at readEditLines (apps/annotate/app.js:3898)
ABORTED after 20 sub-checks, 0 of them already FAILED
ERROR: page.evaluate: TypeError: Cannot read properties of null (reading 'sha256')
```

The mutation drops `state.armed.edit = openEdit(state.armed);`. Since the 12-01
commits to `apps/annotate/app.js` (`30e84600`, `b4aa6f43`), arming goes on to
`readEditLines(state.armed)` (line ~3483), and that function dereferences
`a.edit.initial`. The suite's wait for `edit.read` lapses, and a later evaluate
reads a null `sha256`. So the suite aborts before the declared check can fail.
The gate selected the entry because a hunk landed within 30 lines of its anchor.

The guard may still be sound. But a witness that can only abort its suite proves
nothing about it, and per `CLAUDE.md` an abort is not a named failure.
