---
priority: high
depends_on: []
model: opus   # pattern-setting arithmetic every later link of the feature solver stands on
hitl: false
---

# HANDOFF 2026-12-01 — a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them: the arithmetic of the feature solver, with every closed form pinned against brute force

Source: strategy session 2026-12-01. Jeff found that the solver he was told
about on 2026-10-16 was never built: tolerances are attached by hand to one
solver parameter, with no tilt and no lever arm. **Read
`docs/SCOPE_end_stop_feature_solver.md` first**; this handoff is rows S3 and
the arithmetic under S4, S5 and S7. Baseline: trunk. Scope: one new module
`tolerance_stack/feature_dof.py`, its tests, its `ARCHITECTURE.md` inventory
row. Do NOT touch: `tolerance_stack/kinematic.py`, `feature_geometry.py`,
`topology.py`, `docs/topologies/`, `apps/`, `scripts/` (parallel handoffs own
them tonight). This module reads no file and knows no part number.

## Deliverables

1. **A frame.** An origin, a unit direction (a plane's normal, a cylinder's
   axis), and two unit in-plane directions completing a right-handed triad. For
   a plane the two in-plane directions are its footprint's principal
   directions. Pure data, in whatever length unit the caller uses.
2. **A feature's freedoms, by class**, as a module-level vocabulary (never an
   inline literal; `CLAUDE.md`, "A field vocabulary"):
   - `plane`: 3. A translation along the normal and a tilt about each in-plane
     direction.
   - `cylinder` (its axis): 4. A translation along each direction across the
     axis and a tilt about each.
   - `sphere` (its centre): 3 translations.
   - `pattern` (a hole pattern as one feature): you choose its freedoms and
     state them and the reason in the docstring. A turn about the pattern's
     axis (clocking) and the two translations across that axis must be among
     them.
   A deviation is a small translation vector and a small rotation vector at the
   frame's origin, with the components a class does not have held at zero.
3. **Carrying a deviation to another place** (the rigid-body step). Given a
   deviation `(d, theta)` at origin `r_f`, a point `P` rigidly attached moves
   by `d + theta x (P - r_f)` and a direction `a` turns by `theta x a`. Provide
   the matrix that maps a feature's live freedoms (in its own frame) to (a) a
   point's three coordinates and (b) a direction's three components, both in
   the caller's base frame. This is the lever arm; it is exact to first order
   and that is all this solver claims.
4. **Zones.** A zone is a convex set of deviations of one feature relative to
   what it is toleranced from. Each zone answers two questions for a linear
   functional `g` on the feature's live freedoms (`g` is "blade pitch per unit
   of each freedom", supplied by the caller):
   - **worst case**: the largest value of `g . x` over the zone (its support
     function);
   - **RSS half-range**: one number the fold can take in quadrature. Use the
     repo's standing convention (`ARCHITECTURE.md`, "What RSS here does and
     does not claim": the zone's worst direction is treated as one variate of
     that half-range) and say so in the docstring.
   The zones (suggested closed forms in brackets; **derive each yourself, and
   where yours differs and the brute-force check agrees with yours, yours
   wins — record it in the lesson**):
   - `slab` — a face located by a ± t dimension, footprint half-extents `a`,
     `b` along its in-plane directions: every point of the face stays within
     ± t along the normal. [rectangular footprint: `|d| + a|tilt_b| + b|tilt_a|
     <= t`, worst case `t * max(|g_d|, |g_tilt_a|/b, |g_tilt_b|/a)`; round
     footprint radius R: `t * max(|g_d|, ||g_tilt||/R)`]
   - `orientation` — parallelism or perpendicularity of a face within a total
     width `t`: tilts only, the same form with no translation and half-width
     `t/2`.
   - `axis_tube` — an axis held inside a cylinder of diameter `t` over a
     length `L` (a position callout on a bore, or a pin with diametral
     clearance `t` engaged over `L`): both ends of the axis stay within radius
     `t/2`. [with `phi = (L/2) * (the tilt's displacement at an end)`, the set
     is `||d + phi|| <= t/2` and `||d - phi|| <= t/2`, worst case
     `(t/4) * (||g_d + g_phi|| + ||g_d - g_phi||)` in consistent units]
   - `axis_orientation` — perpendicularity or parallelism of an axis within
     diameter `t` over `L`: tilts only.
   - `ball` — a point within radius `r`: `r * ||g||`. `disk` — the same in a
     plane. These two are what `kinematic.py` has today; keep the same answers.
   - `band` — one freedom within ± t.
   - `turn` — a rotation about one direction within ± angle (clocking: half the
     fastener clearance over the pattern's radius is the caller's arithmetic,
     not this module's).
   - `none` — a fit that holds a freedom exactly (a press fit, a seat's
     normal).
5. **Every closed form is pinned against brute force in its own test**: sample
   the zone's boundary densely (or enumerate its vertices where it is a
   polytope), take the maximum of `g . x`, and require the closed form to match
   within a stated tolerance for at least twenty random `g`, including ones
   where the tilt term dominates and ones where the translation dominates. A
   closed form that cannot be pinned this way is not shipped; the zone raises,
   naming itself.
6. **Three hand cases, written out in the test file as arithmetic a person can
   follow** (numbers chosen by you, stated in the docstring, no part numbers):
   a 20 x 10 face under ± 0.1 tilting about its long and its short direction,
   carried to a point 50 away (the short direction's tilt moves the point
   further — say by how much); a bore 8 long under a diameter 0.2 position,
   carried to a point 30 along its axis; the same bore 40 long. These are the
   cases Jeff named on 2026-12-01: tilt depends on the footprint and the
   direction, and on the axial length.

## Definition of done

- `tolerance_stack/feature_dof.py` exists, stdlib only like its siblings, with
  the vocabulary constants, the frame, the carry matrices and the zones;
  `ARCHITECTURE.md` carries its inventory row.
- Tests: the brute-force pin for every zone, the three hand cases, and one
  test that a deviation carried to its own origin is itself. Default pytest
  green in the main checkout apart from tiers `CLAUDE.md` says a worktree
  cannot run. No guard is added, so no mutation spec.
- Nothing on the page changes. The surface for this handoff is tonight's walk
  (`the_walk_works_one_joint_by_hand_and_prints_the_scope`), which prints the
  three hand cases.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them.md`):
  each closed form as shipped beside the suggested one, with the brute-force
  agreement measured; the freedoms you gave a hole pattern; anything about RSS
  over a tilting zone the next link must know.
