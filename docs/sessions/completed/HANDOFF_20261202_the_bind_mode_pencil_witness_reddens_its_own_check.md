---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-02 — the_bind_mode_pencil_witness_reddens_its_own_check: the pencil's witness fails its named check again, not its suite

Source: `docs/issues/ISSUE_20261202_the_bind_mode_pencil_witness_aborts_its_suite_instead_of_reddening_its_check.md`
(the 2026-12-02 batch merge's witness gate: 16/17 witnessed, this one not).
Baseline: trunk `151443f7`. Scope: `scripts/run_viewer_browser_tests.mjs` (the
suite "3D pane follows the selection (sweep, bind, reload, hover)", only the
part that waits on `__embedTree.edit.read` and the declared check after it),
`scripts/mutation_witnesses/browser__real-in-bind-mode-a-feature-s-pencil-opens-its-form-in-t__84beba8c.json`,
and, only if the diagnosis says so, the arm path in `apps/annotate/app.js`
(`cmdArm` → `readEditLines`, ~lines 3480 and 3896). Do NOT touch the binding
form's layout or width code. Handoff
`a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click`
runs beside this one and owns the `[real]` projection readers, not this suite.

## Deliverables

1. **Make the mutated run fail on the declared check.** The spec's mutation
   drops `state.armed.edit = openEdit(state.armed);`. Since 12-01, arming goes
   on to `readEditLines(a)`, which dereferences `a.edit.initial` and throws (the
   throw is caught and warned). The suite then waits 120 s for
   `w.__embedTree.edit.read`, the wait lapses, and the suite aborts. The
   declared check, `[real] in bind mode a feature's pencil opens its form in the
   tree's place and arms the pane at one of the feature's own ends`, never
   runs. Pick one of these fixes and say why in the lesson:
   - The harness checks for the form's open edit as a **sub-check that fails
     by name** (a bounded wait that records a failure), rather than as a wait
     that aborts the suite.
   - Or re-declare the mutation more narrowly, so the page still runs and only
     the behaviour breaks. The spec's own note records that an earlier spelling
     (dropping the shell's arm post) left the check green, so check any new
     spelling both ways.
   - If `readEditLines` should not throw when an arm opens no edit, guard it
     there too. That is a product robustness fix, and it adds no refusal.
2. **Witness it.** Run
   `node scripts/run_mutation_witness_tests.mjs --only browser__real-in-bind-mode-a-feature-s-pencil-opens-its-form-in-t__84beba8c`
   (with `--repo C:/workspace/tolstack` from the worktree, per `CLAUDE.md`). It
   must print `WITNESSED`. Then run the suite clean with
   `--only "3D pane follows the selection"`: 32/32.

## Definition of done

- The witness line above prints WITNESSED, and the clean suite is 32/32.
- Default tier and both fast node tiers are green.
- Lesson: which fix was chosen and why, and both runs' outputs.
