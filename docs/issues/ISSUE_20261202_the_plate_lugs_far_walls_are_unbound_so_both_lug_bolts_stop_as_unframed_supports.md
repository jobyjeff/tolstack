---
type: chore
priority: med
status: resolved
area: feature-identity/v2 plate lugs
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md
class: feature_model_gap
resolution: resolved 2026-12-09 by handoff the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore -- high proposals 0202 to 0205 (both far walls, both straight bushing bores) stand; both lug bolt rows carry values
---

# The plate lugs' far walls are unbound, so both lug bolts stop as unframed supports

Since 2026-12-02 a bolt held at two places takes its axis from the line through
its two supports (`docs/DAG_TOPOLOGY.md`, "A shaft held at two places takes its
axis from both"). Each support's point is the middle of the first framed bore
that carries it: the fit's own hole, else the bore the bushing sits in.

At both plate lugs the far support has nothing framed. The straight bushing's
bore and the bolt's shank there are unbound, and so is the plate bore the
straight bushing sits in. So two study rows stop as `unframed_support`:

| row | the support with no frame |
|---|---|
| `pitch_link_bolt_in_flanged_bushing` | `pitch_link_straight_bushing_bore`, `pitch_plate_link_straight_bushing_bore` |
| `tan_link_bolt_in_flanged_bushing` | `tan_link_straight_bushing_bore`, `pitch_plate_tan_link_straight_bushing_bore` |

The plate mesh (`0d6f23ee…`, 215735-001) has both far walls. They are coaxial
with the Ø7.95 bores, Ø8.52 and 2.2 long (pitch link) or 2.7 long (tangential
link). Their faces are 1380/1381 and 1370/1371, which the nodes' own notes
already name. The handoff's section shots are in
`docs/sessions/lessons/shots/a_shaft_held_at_two_places_takes_its_axis_from_both/`
(02 and 03).

Bound in a scratch root only (never in Jeff's log), the two rows derive:

| row | −7 | +72 |
|---|---:|---:|
| `pitch_link_bolt_in_flanged_bushing` | 0.02671 | 0.02617 |
| `tan_link_bolt_in_flanged_bushing` | 0.00821 | 0.01287 |

`linkage.resolve` agrees with the first row within 0.03 %.

**What would close it:** a proposal for each far wall, through
`scripts/propose_bindings.py` (an agent may propose; the binding is Jeff's
Accept). After that, a rebuild. No code change is needed.

## Resolved 2026-12-09 (handoff the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore)

Proposed at `high`, all four standing: 0202 (faces 1380/1381) and 0203
(1370/1371) on the plate mesh, and 0204/0205 (faces 4/5 of the 214820-002
mesh), the straight bushings' Ø4.826 bores, citing 214820-002 A.1. Measured on
the mesh: both far walls Ø8.520 on the flanged bores' axes to 0.0015, 2.20 and
**2.70** long (the tangential node's note says 2.20; it is 2.70, as this issue
said). Rebuilt in a scratch root:

| row | −7 | +72 |
|---|---:|---:|
| `pitch_link_bolt_in_flanged_bushing` | 0.02704 | 0.02649 |
| `tan_link_bolt_in_flanged_bushing` | 0.00818 | 0.01282 |

With the far walls alone the rows reproduce the table above to the digit. The
bushing bores move each support's point to the middle of the fit's own hole,
which the rule takes first.
