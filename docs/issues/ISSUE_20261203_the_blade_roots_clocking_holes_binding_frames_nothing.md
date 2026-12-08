---
type: bug
priority: med
status: deferred
area: feature-geometry
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
class: feature_model_gap
defer_until: 2026-12-18
resolution: triage 2026-12-04: med beyond budget of 3, deferred 14d; class has no program, so a date; proposal 0193 gives the feature a frame on Jeff's tick meanwhile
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
