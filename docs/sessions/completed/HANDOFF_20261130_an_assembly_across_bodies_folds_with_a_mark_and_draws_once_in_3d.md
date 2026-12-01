---
priority: low
depends_on: [the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets]   # one tolstack handoff at a time on the browser runner
model: opus   # viewer and 3D pane; the done check is a look at the merged page
hitl: false
---

# HANDOFF 2026-11-30 — an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d: a link assembly whose parts sit in two bodies folds honestly in the grid, names its bearings, and is not drawn twice in 3D

Source: strategy burndown #6, 2026-11-30, closing two issues that stopped
being latent when v2's links became assemblies across bodies (11-20):
`docs/issues/ISSUE_20261120_a_folded_assembly_in_two_bodies_sits_in_one_bodys_bracket_and_a_sub_assemblys_name_is_on_hover_only.md`
and the 3D half of
`docs/issues/ISSUE_20261120_an_assembly_in_no_body_is_listed_twice_in_the_nav_and_posed_by_nothing_in_3d.md`
(its nav half was done on 11-23). Read both: each lists its options. The
11-19 review's D9 stood on its recommendation and Jeff has not objected.
Baseline: trunk plus the 11-30 chain. Scope: `apps/viewer/` (the grid's plan
and braces), `apps/annotate/` (which meshes the model layer and the sweep
draw), their fast tests, new checks in the browser runner, a fixture
`tests/fixtures/topology_assembly_in_two_bodies_rows.json`. Do NOT touch: the
topologies, the map, the form, Jeff's binding log.

## Deliverables

1. **A folded assembly that spans two bodies carries a quiet mark** in the
   grid saying so (the first issue's row 1, option a), instead of sitting in
   one body's bracket as if it belonged there.
2. **A sub-assembly's name is on its bracket's bottom cap** (row 2, option c:
   v2's real bearings now show, which that option waited for), not only on
   hover.
3. **In 3D an assembly's own mesh is drawn only where a member has none.**
   Today, outside a sweep, a link is drawn by its assembly mesh and by its
   members' meshes at once. Members win; the assembly mesh fills what no
   member covers. In a sweep, the same rule.

## Definition of done

- Fast tests for the plan and the braces on the fixture; a browser check that
  counts the meshes drawn for the pitch link outside a sweep (each surface
  once).
- The merged page looked at, at two widths, before the lesson: the v2 grid
  with the links folded and open; the pitch link in 3D alone and in the
  model. Shots in `docs/sessions/lessons/shots/<slug>/`.
- Each new browser check gets its mutation spec in the same change.
- Lesson (`docs/sessions/lessons/LESSONS_20261130_an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d.md`):
  what each shot shows; anything of the two issues left undone.
