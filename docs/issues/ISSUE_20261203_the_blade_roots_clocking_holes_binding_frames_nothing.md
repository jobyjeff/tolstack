---
type: bug
priority: med
status: deferred
area: feature-geometry
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
class: feature_model_gap
resolution: 2026-12-09 the twelve faces now fit as one bore in two pieces; 0209 (the same faces on blade 1's mesh) waits on handoff the_same_faces_on_another_mesh_are_not_a_correction, then the row on ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md | deferred (triage 2026-12-10): med beyond the 3-handoff budget, 14 days
defer_until: 2026-12-24
---

# The blade root's clocking holes binding frames nothing

Jeff bound `blade_root@blade_root_pitch_arm_clocking_holes` (event 0161) to
twelve faces on the design blade mesh (`bb3745d2...`): solids 15 (4558 to
4561), 17 (6403 to 6406) and 19 (6572 to 6575). Every face is r 3.175 on one
axis to 0.001. `feature_geometry.fit_face_set` reads the twelve as "not one
cylindrical surface and not one pattern of like holes", so the binding has no
fit of its own. The frames builder gives the feature a frame anyway, across
the clocking fit from the pitch arm's holes (`source: mate`, built 2026-12-03
on a scratch root), so the root's own holes enter nothing. The same twelve on
blade 1's own mesh (`a8845282...`,
solids 25, 29, 31) read the same way.

Measured 2026-12-03 on blade 1's mesh:

| set | `fit_face_set` |
|---|---|
| solid 25's four faces (the inner fitting, both sides of the boss) | one cylinder |
| solid 29's four | one cylinder |
| solids 29 and 31 together | one cylinder |
| solids 25 and 29 together | other |
| all twelve | other |

The holes are pieces of one bore through three bonded layers; the fitted
axis points sit at ±25.4 to 25.6 (solid 25), ±29.2 (solid 31) and ±30.1
(solid 29) along the hole's axis. Why the inner fitting's pieces will not join
either outer layer's under the coaxial-piece reading (`COAXIAL_TOLERANCES`)
was not traced here.

Proposal 0193 offers the inner fitting's hole alone (solid 25, four faces,
`medium`) on blade 1's mesh, so a tick there gives the feature a frame either
way. What would close this: `fit_face_set` reads coaxial pieces that overlap
as one cylinder, or the binding is taken to be the inner fitting's hole
(216332 SECTION B-B dimensions that hole).

## Addendum 2026-12-04 (handoff a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes)

`blade_root_clocking_fastener_clearance` now waits on this issue alone. Its
diameters are both cited (clearance 0.0404: the root's Ø 6.350 +0.015/0 less
the NAS6304U10D shank min), and `zone_rules._pattern` reads a cylinder in two
pieces as two supports. The root's holes are framed from the arm's across the
fit (`source: mate`), which carries no `piece_lengths`, so the row stays
`no_pattern_radius`, now saying "the holes are framed from their mate, which
carries no pieces". A binding of the root's own holes that fits as one
cylinder in two pieces (one either side of the pitch axis) would derive it,
with no change to `zone_rules`. A binding of one hole alone (proposal 0193)
gives one piece, and the row would still say it needs two.

## Addendum 2026-12-09 (handoff the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore)

**Why the pieces did not join.** Not a threshold. `coaxial_holes` took its
pieces from `surface_groups`, which puts a face in the first group holding a
face it is one surface with, and `same_surface` reads the first face's line.
The inner fitting's long faces tilt by 0.0003 (float noise), which is 0.021
off at the far side of the boss, past one surface's 0.0064. So the greedy pass
made a group of ten faces spanning both sides and a group of the far inner
fitting's two, and their spans overlapped. The pieces also really overlap:
each layer's ring overlaps its neighbour's by about 0.2.

**What changed.** A piece is now the faces whose spans along the axis
overlap. It must be one surface (chained, in either order) and go round, and
two or more such pieces apart are one cylinder in pieces. No number in
`COAXIAL_TOLERANCES` moved. Of the 55 multi-face sets in the log, only 0161
changed class. 0161 now fits as Ø6.350 in two 9.434 pieces 45.132 apart,
64.000 end to end, through the pitch axis (`tests/test_hole_pattern.py`).

**Why the row still stops.** 0161 is on the design blade mesh, which the
assembly places at blades 2 to 5. Now that it fits, the frames builder takes
its own fit, at a sibling blade's occurrence, and the row stops as
`other_occurrence`. Proposal 0209 offers the same twelve faces on blade 1's
own mesh (`a8845282…`, solids 25, 29, 31: 5775–5778, 8706–8709,
8875–8878), which fit identically. It is a suggested correction, because 0161 is
Jeff's, so it waits for his tick. With the tick simulated in a scratch root
(an accept that supersedes 0161), the row moves on to `unresolved_loop`: the
bolts' clearance in the holes of a part nearer the root. That is filed as
`ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md`.
0193 is no longer needed.

> **Review correction, 2026-12-09** (`REVIEW_20261209_the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore.md`).
> The addendum above left this issue `needs: jeff` with the ask "tick the
> suggested correction" for 0209. That tick cannot do anything: 0209 names the
> same twelve surfaces as Jeff's 0161 on another mesh of the blade, so his
> form shows an unchanged set and a tick writes no event (the boss case, 0162
> against 0192, which Jeff hit the same day). The strategy session ruled that
> such a proposal stands without a tick, and staged
> `docs/sessions/HANDOFF_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md`
> (it names 0209). The review removed `needs:`/`ask:`; nothing here is Jeff's.
