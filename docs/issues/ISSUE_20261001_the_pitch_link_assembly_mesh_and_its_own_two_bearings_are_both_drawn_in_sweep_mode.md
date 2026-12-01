---
type: chore
priority: low
status: deferred
area: apps/annotate
reporter: agent
found_by: docs/sessions/reviews/REVIEW_20261001_kinematic_sweep_animation.md
class: one_solid_drawn_twice
defer_until: 2026-12-21
resolution: woke 2026-11-21 -- date trigger passed; re-triaged (triage 2026-11-21): low, the default knob; deferred to 2026-12-21 | deferred 2026-10-01 (triage, second sweep) -- low, and the budget rule defers low by default. Grouped on its class so the set is judged together. -- class trigger `class:one_solid_drawn_twice` moved to 2026-11-20 -- class has no program (HANDOFF_20261016_class_triggers_resolve_through_a_program_registry, 2026-10-21)
---

# Sweep mode draws the pitch-link assembly and, on top of it, the two bearings that assembly already contains

Measured, not inferred — `node apps/annotate/run_browser_check.mjs --real
vpa-pitch-p1-20261001-203656` prints both placements:

```
pitch_link / pitch_link: matched -> 213862-002.1 @0.0001 mm
pitch_link / spherical_bearing_pitch_link:
  matched -> …/213862-002.1/MS14101-3.2 @0.0001 mm
          + …/213862-002.1/MS14101-3.1 @0.0007 mm
```

`asm217755_213862_002`'s own `provenance.json` records
`product_is_assembly: true`, `n_solids: 5`, `n_leaf_descendants: 3` — the body
`213861-002` plus the two `MS14101-3` bearings, which is what `213862-002 A`'s
parts list says it is. The `spherical_bearing_pitch_link` row then places the
same two bearings again, at their own occurrences *under* `213862-002.1` — so
the two draws are coincident by construction, not merely near each other. Two
costs: the bearing surfaces z-fight (both are translucent by default, so it
shows as a mottle rather than a flicker), and the bearings are drawn twice at
whatever tessellation the store holds.

Nothing here is wrong about the kinematics and no number on the bar is
affected. It falls out of two correct decisions meeting: Jeff's 2026-10-01
ruling named `asm217755_213862_002` (the **assembly**) for the `pitch_link`
alias row, while `docs/topologies/topology_vpa_pitch_linkage.json` separately
declares `spherical_bearing_pitch_link` as a part of the same body, and sweep
mode draws every part a body carries.
`ISSUE_20260930_four_pitch_linkage_alias_rows_wait_on_rotorkits_extraction.md`
anticipated exactly this question from the other direction ("`pitch_link` is
the *assembly* `213862-002` and the mesh will be the *body* `213861-002` …
Decide it explicitly in the evidence string") and the row's evidence does not
answer it.

## Done when

One of three, decided rather than defaulted: the alias row points at
`asm217755_213861_002` (the body, which **is** installed, four instances); or
sweep mode skips a part whose occurrence is a descendant of an occurrence it
is already drawing; or the row's evidence string says the overlap is accepted
and why. Whichever way it goes, the `pitch_link` row's evidence answers the
assembly-or-detail question in words, the way `pitch_plate_215177_001`'s row
already does.

## Addendum 2026-11-18 -- the class grew by three parts (the_pitch_plate_is_an_assembly_with_its_bushings)

Model v2's 215177 pitch plate assembly now has children with their own mesh
alias rows: the machined plate `pitch_plate_215735_001` (`asm217755_215735_001`,
which is solid 0 of the assembly's `asm217755_215177_001` face for face) and two
NAS77A3-015A flanged bushings (`asm217755_NAS77A3_015A` at NAS77C3-015.4 and
.1, which are solids 4 and 1 of the same assembly mesh). Where the assembly and
a child are both open, that solid is drawn twice in the same place. The
handoff's suggestion -- a child naming a solid of its assembly's mesh rather
than a mesh of its own -- is the fix shape this class has wanted since
2026-10-01; the solids are known (provenance instance order = solid order on
this mesh, measured).

## Addendum 2026-12-01 -- v2 draws each link once (an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d)

Under model v2 the overlap is gone, in sweep mode and out of it: an assembly
whose children have meshes of their own holding as many leaf products as its
mesh does is drawn by them and not by its mesh (`AA.coveredAssemblies`). v2's
pitch link (3 leaves: 213861-002 and two MS14101-3) and tangential link
(3 leaves) qualify; a browser check counts the pitch link's faces drawn,
150 of its mesh's 150, at rest, isolated and in P2. The plate assembly
(10 leaves, 3 children named) does not qualify and is still drawn beside
its plate and two flanged bushings -- the partial case this issue's last
addendum describes. Model v1 is unchanged: it declares no `parent` on any
part, so nothing there is an assembly to cover.
