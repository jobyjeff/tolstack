---
type: bug
priority: med
status: deferred
area: annotate/scene, feature-identity
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261130_an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d.md
defer_until: 2026-12-15
class: binding_on_an_undrawn_mesh
resolution: triage 2026-12-01: med beyond budget, deferred 14 days; its own recommendation (c, leave it) stands until a v2 feature reads one of the four
---

# A face bound on a link assembly's mesh has no drawn surface in model v2

Since 2026-11-30 v2 draws each link assembly by its members' meshes and not
by its own (`AA.coveredAssemblies`, `apps/annotate/sweep.js`). Four standing
bindings in Jeff's log are faces **of those assembly meshes**, written under
v1 and read by v2 through its reused ids:

| Feature (v1 key) | Mesh | Face |
|---|---|---|
| `pitch_link` @ `pitch_link_lower_sphere_centre` | `b221f534…` (213862-002) | 104 |
| `pitch_link` @ `pitch_link_upper_sphere_centre` | `b221f534…` | 140 |
| `tan_link_212956_005` @ `tan_link_lower_sphere_centre` | `8f519ff4…` (212956-005) | 64 |
| `tan_link_212956_005` @ `tan_link_upper_sphere_centre` | `8f519ff4…` | 0 |

The mesh they sit on is not opened under v2, so a light that reaches one
overlays nothing. The model-drawn-alone browser suite logs the base body's
touching tier as 4 faces, 3 overlays (it was 4 and 4) -- most likely the
mount-end centre on `8f519ff4`, not traced face by face. No binding, value or
fit changes -- `fits.json` reads the log, not the scene -- and v1, which
draws the assembly meshes, still shows them.

The faces exist on the members too: the assembly mesh's solids are its
members' solids in order (213862-002 face 0's centroid is 213861-002 face
0's; faces 78..149 are the two bearings'). Options, for whoever owns the
bindings side:

- (a) re-bind the four on the races (v2 moved these centres to the races on
  2026-11-20) -- Jeff's clicks, through the form; the old events stay;
- (b) map an assembly-mesh face to its member's (solid order plus placement)
  when lighting, display only -- the scene would then draw a binding on a
  mesh it does not draw;
- (c) leave it: v1 still shows them, and v2's own features bind on the races.

Recommendation: (c) until a v2 feature is found that reads one of the four,
then (a). Measured on the merged tree of the handoff named above.
