---
priority: high
depends_on: [a_callout_or_a_fit_is_a_zone_on_a_features_freedoms, a_bound_feature_has_a_frame_a_footprint_and_a_length]
model: opus   # the step that replaces every hand-attached sensitivity; architecture others build on
hitl: false
---

# HANDOFF 2026-12-01 — a_features_deviation_reaches_every_joint_on_its_body: derived sensitivities, feature by feature, with nothing attached by hand

Source: strategy session 2026-12-01. **Read
`docs/SCOPE_end_stop_feature_solver.md` first**; this is row S7 and the first
half of S13. Today each row of the kinematic study names by hand the solver
parameter its tolerance moves (`parameters: ["pitch_link.point_a[2]"]`,
coefficient 1). Jeff, 2026-12-01: "The whole point was that this was a
deterministic solver, not something hand-calculated by agents, and the bound
surfaces were inputs to that." This link derives, for every edge, how its
feature's freedoms move every joint on its body. Baseline: trunk plus the
zones, the rule table and the frames projection. Scope: one new module
`tolerance_stack/body_propagation.py`, a builder script and its projection,
tests, `ARCHITECTURE.md`, `docs/DAG_TOPOLOGY.md` (the fence, item 6). Do NOT
touch: `tolerance_stack/kinematic.py` and the two `kinematic_study_*.json`
(the first cut keeps printing unchanged; composing the study is tomorrow's
link), `docs/topologies/topology_*.json`, `apps/`.

## Inputs (all read-only)

- The model: `docs/topologies/topology_vpa_end_stop_v2.json` (5 bodies: `base`,
  `pitch_plate`, `blade` are rigid bodies; `tan_link`, `pitch_link` are links)
  and the v1 edges its axial stacks borrow.
- Frames: `C:\workspace\tolstack\data\projections\feature-geometry\frames.json`.
- Zones: `tolerance_stack.zone_rules`, `tolerance_stack.feature_dof`.
- The sweep: `C:\workspace\tolstack\data\inbox\linkage-sweeps\vpa-pitch-p2-20261105-204957.json`.
  `geometry.names` lists 60 parameters: each joint's `point_a`, `point_b`,
  and for the slide, the actuator and the blade hinge their axis directions
  (`axis_a`, `u_a`, `w_a`, `u_b`, `w_b`, `axis_b`), plus `pitch_link.length`,
  `tan_link.length`, `actuator.value`. `geometry.features[]` says which model
  node and body each label is. `sensitivity.by_measure` is pitch per unit of
  each, at every sweep point. Read `C:\workspace\linkage\ARCHITECTURE.md` for
  what frame those parameters are written in, and the frames handoff's lesson
  for whether it is the assembly frame at the as-modelled pose.

## Deliverables

1. **The joints of a body.** From `geometry.features[]`: for each rigid body,
   the solver parameters that live on it (a joint centre's three coordinates,
   a joint axis's three components) and the model feature each one is.
2. **Which joints an edge moves.** Inside a body the parts and features form a
   graph (dimensions inside a part, fits between parts). Pick a root feature
   per body and give each edge the set of joints on the far side of it from
   the root. Where the graph offers two paths (a compound joint), the rule
   table's reduction already says which fit holds which freedom; an edge then
   moves a joint only in the freedoms it holds. A loop the reduction does not
   resolve is reported, naming its edges, and its edges are gaps.
   **Check that the root does not matter:** moving every joint of one body by
   one rigid motion must change pitch by nothing (the sweep's sensitivities
   times that motion sum to zero, within float noise). Test it per body at both
   stops. If it fails for a body, find out why before going on (the measure
   may be referenced to a feature of that body; say which) and record it.
3. **The matrix.** For each edge with a zone: (blade pitch per unit of each of
   its feature's live freedoms) at each stop, obtained as
   (sweep sensitivity to each joint parameter the edge moves) times
   (`feature_dof`'s carry matrix from the feature's frame to that joint's
   centre or axis). A tilt reaches a joint centre through the lever arm from
   the feature's origin to the centre, and reaches a joint axis by turning it.
   Nothing is typed in: every number comes from the frames, the model's graph
   and the sweep.
4. **A link is its length.** For `pitch_link` and `tan_link` every edge on the
   link (race bore to race bore, outer race outside diameter to centre, the
   press fits) moves a ball centre in the link's own frame; only the component
   along the line between the two centres counts, and it enters through the
   sweep's `*.length` sensitivity. A ball's play (`spherical`) enters the same
   way, as the ball's radius along that line.
5. **The projection**
   (`C:\workspace\tolstack\data\projections\feature-geometry\sensitivities.json`,
   through the provenance gate, added to `scripts/rebuild_projections.ps1`):
   per edge of the end-stop study and its axial stacks, per stop (the sweep
   points nearest −7 and +72 deg, found as `kinematic.py` finds them): the
   feature, its frame's source (`bound`, `mate`, `none`), the zone, the
   gradient on its freedoms split into its translation part and its tilt part
   with the lever arm used, the worst case and the RSS half-range from the
   zone, or the gap and its reason. Beside each, the first cut's coefficient
   and contribution for the same edge where it has one
   (`data\projections\viewer\kinematic\kinematic_studies.json`), so the two
   can be read side by side. Do not fold the rows into a total tonight.
6. **The fence moves, in writing.** `docs/DAG_TOPOLOGY.md` says tolstack is
   "not a solver". Amend it: tolstack still never solves or differentiates a
   mechanism (linkage does, and its sweep is cited); it now composes that
   cited sensitivity with rigid-body arithmetic inside each body. Keep the
   one-fold rule: this module produces coefficients and never adds two
   contributors together.

## Definition of done

- The projection builds from the main checkout's data. For every one of the 50
  edges it holds a derived result or a gap with a reason. The lesson states how
  many of each, and the reasons counted.
- **One joint worked by hand in the lesson**: the pitch plate's link lug (edge
  `pitch_plate_link_flanged_bushing_height`, 215735-A's ⌖ Ø0.2 A B C on the
  flanged bushing bore), whose bore is not square to the base frame. Show the
  bore's frame, its length, the zone, the lever arm to the plate-side ball
  centre, the sweep's sensitivities used, and the arithmetic to degrees at
  −7 and +72, next to what the code printed and what the first cut printed
  (±0.1 on the Z coordinate alone, 0.156 deg at −7). If the lug's bore has no
  frame yet, do the same for the nearest edge that has, and say so.
- Tests: the rigid-motion check per body; a synthetic two-body mechanism where
  the answer is known by construction (a lever: a tilt at a seat moves a joint
  by tilt times arm); a link's length from its two ends; `[real]` checks on the
  hand-worked joint, value by value. Default pytest green in the main checkout
  apart from tiers a worktree cannot run.
- The surface is tonight's walk, which prints the side-by-side table.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_a_features_deviation_reaches_every_joint_on_its_body.md`):
  the hand-worked joint; the gap count by reason; the rigid-motion check's
  residual per body; every decision you took that changes a number (the root,
  an unresolved loop, a frame convention), each one reversible and named.
