---
priority: high
depends_on: []
model: opus   # mesh geometry with measured thresholds; the frames every sensitivity is derived from
hitl: false
---

# HANDOFF 2026-12-01 — a_bound_feature_has_a_frame_a_footprint_and_a_length: the feature frames projection, and which of the end-stop study's surfaces have one

Source: strategy session 2026-12-01. **Read
`docs/SCOPE_end_stop_feature_solver.md` first**; this is rows S1, S2 and the
count under S12. The feature solver derives every tilt and lever arm from the
bound CAD surfaces. Today a fit records where a surface is and which way it
points, and one `extent` number; it does not record a plane's footprint or a
bore's axial length. Baseline: trunk. Scope:
`tolerance_stack/feature_geometry.py` (additions only),
`scripts/fit_bound_features.py` or a new sibling builder,
`scripts/rebuild_projections.ps1` (one step), `scripts/projection_provenance.py`
(the writer list), tests, `ARCHITECTURE.md`. Do NOT touch:
`tolerance_stack/kinematic.py`, a new `tolerance_stack/feature_dof.py`
(parallel handoff), `docs/topologies/`, `apps/`, and Jeff's binding log
`C:\workspace\tolstack\data\inbox\feature-identity\` (read only, always).

## What is on disk (measured 2026-12-01)

- `C:\workspace\tolstack\data\projections\feature-geometry\fits.json`: 34
  fitted features (16 cylindrical, 8 planar, 5 spherical, 5 hole patterns), 1
  unresolved. A cylinder's fit carries `axis`, `axis_point`, `radius`,
  `arc_deg`; a plane's `point`, `normal`; a sphere's `centre`, `radius`; a
  pattern's `holes`, `axis`, `centres`. Each has `occurrences[]` with the
  assembly placement applied.
- The end-stop study (`vpa_end_stop_v2_blade_pitch_at_the_stops`, with its two
  axial stacks) names 50 edges whose ends are 58 distinct features. In
  `data\projections\feature-identity\bindings.json`: **19 are bound, 3 are
  proposed, 36 are neither.** Many of the 36 are on parts with no mesh of
  their own (bolt shanks, bushings, races) or sit on an axis another feature
  already defines.

## Deliverables

1. **A fit records its size as well as its place.**
   - Plane: the footprint's two principal in-plane directions and its
     half-extent along each (from the bound faces' vertices projected into the
     plane), and whether it is better read as round (an annulus or a disc:
     give the outer radius, and the inner one if any).
   - Cylinder: the axial length the bound faces cover, and the two end points
     on the axis. A feature bound as several faces (a split cylinder, two
     coaxial seats) spans all of them, and says how far apart its pieces are.
   - Sphere: nothing new.
   - Hole pattern: the pattern's own axis, centre and radius, and each hole's
     axial length.
   All in the part's frame and per occurrence, as the existing fields are.
   Thresholds are measured on the installed meshes, as that module already
   does; record the measurement in the docstring.
2. **`frames.json`, a new projection**
   (`C:\workspace\tolstack\data\projections\feature-geometry\frames.json`,
   built through the provenance gate like every other writer): one record per
   model feature `{topology_id, part, node}` of `vpa_end_stop_v2` and of the
   v1 edges its axial stacks borrow, holding its class (`plane`, `cylinder`,
   `sphere`, `pattern`), its origin, direction and in-plane directions in the
   assembly frame at the as-modelled pose, its footprint or length, and
   **where the frame came from**: `bound` (its own faces), `mate` (see 3), or
   `none` with the reason. Where a feature has several occurrences (a part
   used more than once), one record per occurrence, and the record says which
   occurrence belongs to which body where the model can tell.
3. **A feature with no faces of its own takes its frame from its mate, and
   says so.** Where a gap edge's interface makes two features coaxial (pin in
   bore, press fit, transition fit) or coincident (a seat), and one side has a
   frame, the other side gets the same axis or plane with `source: mate`,
   naming the edge and the feature it came from. Follow a chain of such fits
   (a bolt shank from a bushing bore, an inner race's bore from the shank).
   The length or footprint is not inherited: it is the engaged length or the
   overlap if both sides' sizes are known, else absent with the reason. An
   inherited frame is never written back as a binding.
4. **A coverage table, in the projection and printed by the builder**: for the
   58 feature ends, how many are `bound`, `mate`, `none`; and for each `none`,
   the one binding that would give it a frame (itself, or the nearest feature
   up its chain of fits that has a mesh). This table is Jeff's list of what is
   left to bind, so it is ordered by part and it names the surface in the
   words the tree uses.
5. **`scripts/rebuild_projections.ps1` builds it**, after "feature fits".

## Definition of done

- `frames.json` builds from the main checkout's data and holds a record for
  each of the 58 feature ends; the builder prints the coverage counts. State
  them in the lesson.
- Tests: footprint and length on synthetic faces whose answer is known by
  construction (a rectangle, an annulus, a split cylinder, two coaxial seats
  apart); mate inheritance over a three-fit chain; a `[real]` check that the
  19 bound ends each have a `bound` frame. Default pytest green in the main
  checkout apart from tiers a worktree cannot run.
- Nothing is written to `data\inbox\feature-identity\`. Check its file count
  and a digest before and after, and print both in the lesson.
- The surface is tonight's walk, which prints the coverage table; the
  proposals handoff reads it.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_a_bound_feature_has_a_frame_a_footprint_and_a_length.md`):
  the coverage counts; every feature whose footprint or length you could not
  read and why; whether the as-modelled pose's assembly frame is the frame
  linkage's body-local geometry is written in (read
  `C:\workspace\linkage\ARCHITECTURE.md` and the sweep artifact
  `C:\workspace\tolstack\data\inbox\linkage-sweeps\vpa-pitch-p2-20261105-204957.json`,
  `frame` and `bodies`; the propagation handoff needs the answer).
