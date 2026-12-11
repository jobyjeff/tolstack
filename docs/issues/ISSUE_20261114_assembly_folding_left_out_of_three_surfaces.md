---
type: chore
priority: low
status: deferred
area: viewer/assemblies
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261112_a_part_may_contain_parts.md
defer_until: 2026-12-15
resolution: deferred 2026-11-15 (triage) -- low defers by default
class: merged_page_walk_20261112
---

# Three surfaces where a part inside an assembly is still read flat

Handoff `a_part_may_contain_parts` (2026-11-14) taught the model view, the tree,
the grid and the DAG about `parent`. These sites were left as they were. Each
one is reachable only on a model that has an assembly, which today is model v2's
two links:

| Site | What it does now | What it should do |
|---|---|---|
| A kinematic page's grid (`VA.gridPlan`, `focus.stack`) | Ignores the fold. The stack's rows are its own sub-stacks, and `kinematic.py` computes no per-assembly fold. | Fold an assembly within a sub-stack. This needs a per-assembly `fold()` of the stop's terms in `build_kinematic_projection.py`, as `topology.assembly_rollups` does for a chain study. |
| The 3D pane's sweep rail (`apps/annotate/app.js`, `AA.sweepModelTree`, around `:3807`) | Lists a body's declared parts flat, in `bodies[].parts` order. | Indent a part under its parent, as the left tree does. The pane reads the authored topology, where `parts[].parent` is present. |
| The grid caret (`VA.gridBraces`, `assemblyCaret`) | Appears on the first row of an assembly that has rows of its own. An assembly with no dimension of its own, whose children do have rows, can be folded only from the toolbar. Once folded, its row has the caret. | Put the caret on the first row of the assembly's run in that case too. No committed model has the case. |

None of them changes a number. The DAG's own share is a separate issue,
`ISSUE_20261114_the_dag_draws_no_nested_outline_for_a_part_inside_an_assembly.md`.

> **2026-12-10 addendum** (`the_display_buttons_act_and_the_active_path_is_one_heavy_line`):
> the toolbar's **Collapse assemblies / Expand all** are now drawn only where
> folding would change the grid's rows (`VA.gridAssemblyFolds`), so a
> kinematic page no longer offers them -- before, both buttons were drawn on
> v2's kinematic study and a click changed nothing, which is half of Jeff's
> 2026-12-10 note (`20261210T143025_hu14bf`). The kinematic-grid row above is
> now the whole reason the buttons are absent there: once a stop's stack folds
> an assembly, `VA.gridAssemblyFolds` should stop returning "neither" for a
> kinematic page.
