---
priority: med
depends_on: [batch_2_is_walked_counted_and_the_next_is_staged]
model: sonnet
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — the_rebuild_rail_takes_a_data_root: one command builds every projection into a scratch root from any tree

Source: `docs/issues/ISSUE_20261110_rebuild_projections_cannot_run_from_a_worktree_so_a_handoff_cannot_prove_a_projection_input_change.md`
(routed to batch 3 by the 2026-12-11 strategy burndown: "the rebuild script
takes a data root, since every batch handoff builds a scratch root by hand");
staged by `batch_2_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261212_batch_2.md`). Baseline: `integration`
with batch 2 merged. Scope: `scripts/rebuild_projections.ps1`, its tests, and
the two sentences in `CLAUDE.md` and `ARCHITECTURE.md` that describe the
rail. Do NOT touch any builder's own code (`scripts/build_*.py`,
`fit_bound_features.py`, `build_feature_frames.py`, `build_contact_suggestions.py`,
`build_model_review_projection.py`, `build_feature_sensitivities.py`,
`build_kinematic_projection.py`), `apps/`, `tolerance_stack/`, or a
topology file.

## Why

Every batch 1 and batch 2 handoff that changed a projection input built a
scratch root by hand: a copy of the main checkout's `data/inbox`,
`data/meshes` and `data/projections`, then eleven builder commands each with
`--data-root` and `--allow-older-tree`, in an order each author re-derived
from the rail's docstring. Nine such scripts exist under
`C:\workspace\tolstack\data\scratch\*\tools\build.sh` and
`*_build.sh` (`b1walk`, `b2walk`, `fresh1211`, `four1211`, `blade1211`,
`lt1212`, `pp1211`, `sf1211`, `fm1212`). Three of them skipped a leg (part
names, identity, contact suggestions) and said so in the lesson; one moved
the root after building and the viewer tier refused it. The rail itself,
`scripts/rebuild_projections.ps1`, refuses a worktree (no `venv-win` there)
and, run with `-RepoRoot C:\workspace\tolstack`, rebuilds the projection port
8000 serves to everyone, which every handoff forbids.

## Deliverables

1. **`-DataRoot <dir>`.** When given, every step that writes under `data/`
   writes under `<dir>` instead: each builder gets `--data-root <dir>` (every
   builder on the rail already takes it: the nine scripts above prove it for
   all eleven), the provenance-stamp and open-dimensions reports at the end
   read `<dir>\projections\viewer\...`, and the closing `--report` of the
   kinematic builder reads the same root. Without `-DataRoot` the script
   does exactly what it does today, byte for byte in its output.
2. **`-Tree <worktree>`.** The scripts run are the given tree's
   (`<worktree>\scripts\...`), the interpreters stay the main checkout's
   (`C:\workspace\tolstack\venv-win\Scripts\python.exe` and drawing-checker's);
   the preflight that today says "run this from the MAIN checkout" says
   instead where the venv is missing and how to pass the main checkout. A
   worktree's `rebuild_projections.ps1 -DataRoot <scratch> -Tree <itself>`
   is the one line a handoff writes.
3. **`-AllowOlderTree`**, off by default, forwarded to every builder that
   takes `--allow-older-tree`. It is what a scratch build from a branch
   needs when the copied projections were built by trunk; the script prints,
   once, that it was passed. Without it the provenance gate's exit 3 still
   stops the rail, as today.
4. **The order is one list.** The eleven steps (vocabulary, topology, viewer,
   part names, crops, identity, fits, frames, contacts, model review,
   sensitivities, kinematic) stay in the order the docstring gives; a step
   added to the rail later is added once. Nothing in this handoff changes
   the order.
5. **A skip is loud.** `-Skip contacts` (and only names from the step list)
   leaves that projection as it is in `<dir>` and prints `SKIPPED
   <step>: <dir>\...\<file> is as copied` at the end beside the stamps, so a
   lesson that says "contact suggestions were copied, not rebuilt" has the
   line to quote. A name not on the list is an error before anything runs.
6. **Docs.** `CLAUDE.md`'s "Rebuild the projections BEFORE those four" bullet
   and the `data/` bullet under "Things that cost previous sessions time" each
   gain the one line that names the data-root form; `ARCHITECTURE.md`'s row
   for the script says what the three parameters do. Nothing else there
   changes. The issue is resolved by this handoff's Complete (it carries no
   `handoff:` today; set it).

Sites this reaches: the rail's own output (stamps, reports), the two docs,
and every future handoff's "build a scratch root" step. It does not reach
the main checkout's projections (a run with no `-DataRoot` is unchanged),
drawing-checker, or the `[real]` tiers' pairing rule.

Suggestion, not binding: build the scratch root for your own check with
the new flags from this worktree
(`powershell -ExecutionPolicy Bypass -File scripts/rebuild_projections.ps1 -DataRoot C:\workspace\tolstack\data\scratch\<slug>\data -Tree <this worktree> -AllowOlderTree`),
after copying `inbox`, `meshes` and `projections` from `C:\workspace\tolstack\data\`
with robocopy from PowerShell (Bash's robocopy returns 16 on forward-slash
paths; the batch 1 reviewer's lesson has the note). The contact-suggestions
step takes about 20 minutes on this box; the rest about 3.

## Definition of done

- The command above, run from this worktree, ends with eleven stamps whose
  `sha12` is this branch's head and none dirty; `node apps/viewer/run_tests.cjs --repo C:\workspace\tolstack\data\scratch\<slug>`
  reports the projection paired with the tree (645 or more passed, the
  `[real]` tier armed, not skipped).
- The same command with `-Skip contacts` prints the `SKIPPED` line and leaves
  `<dir>\projections\feature-identity\contact_suggestions.json` byte-identical
  to the copy.
- Run with no `-DataRoot` against a test seam (the existing
  `-DrawingCheckerPython` kill-a-leg seam, pointed at a missing path) it
  exits non-zero before building anything, as today.
- A pytest test (next to `tests/test_rebuild_projections_script.py` if one
  exists; otherwise new) reads the script and asserts the eleven step names
  are one list, that every step passes `--data-root` when `-DataRoot` is set,
  and that `-Skip` refuses a name not on the list. Default tier once, the
  two fast node tiers; the main checkout's `data/projections` is untouched
  (print its `topologies.json` stamp before and after).
- Lesson (`docs/sessions/lessons/LESSONS_20261212_the_rebuild_rail_takes_a_data_root.md`):
  the wall time of the full scratch build on this box, step by step; which
  of the nine hand-written build scripts the new flags could not have
  replaced, if any, and why.
