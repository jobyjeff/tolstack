---
type: chore
priority: med
status: resolved
area: feature-identity/v2 mount end
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_walk_reads_the_composed_study_and_prints_the_scope.md
class: feature_model_gap
resolution: resolved 2026-12-09 by handoff the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore -- high proposal 0206 on the bushing's own mesh stands, with 0207/0208 for the screw's far support; both rows carry values
---

# The sealed bushing's bore has no proposal, and its faces are the ones bound to the mount bore

Found on the merged tree (`integration` `3194db7b`, projections rebuilt into a
scratch root, Jeff's log through event 0200).

`vpa_end_stop_v2:sealed_bushing_214723_002@tan_link_mount_sealed_bushing_bore`
is one of the two end-stop study ends with no frame (`frames.json` coverage,
source `none`, reason `not_bound`), and no proposal names it. It stops two
composed rows:

- `tan_link_mount_sealed_bushing_wall` (`no_frame`: "its part has a mesh; the
  feature is not bound");
- `tan_link_mount_screw_in_sealed_bushing` takes its frame from this bore once
  the screw has one (today `no_frame`: the screw has no mesh).

Its faces are known: faces 1569–1572, 1597 and 1598 of the 215175-001 mesh
(`9913d0cf…`), per `ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`
section 3. **Faces 1569–1572 are exactly what Jeff's 0179 (2026-12-03) bound to
`tan_link_mount_bore`**, which in v2 names the Ø12.290 bore the bushing is
pressed into. Proposal 0180 (medium) already offers the r 6.145 faces as that
feature's correction.

## Ask

Write a proposal for the sealed bushing's bore (`scripts/propose_bindings.py`,
faces 1569–1572, 1597, 1598, high: they are the bushing's Ø4.83 bore off the
mesh, coaxial with the mount bore) and add it to the next BIND list beside
0180, so one sitting answers both. The mount bore's own row no longer depends
on which bore is bound: it is a support's shift (0.031 / 0.049 deg), the same
on either coaxial cylinder.

## Resolved 2026-12-09 (handoff the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore)

0206 (`high`, standing) binds the bore on the **bushing's own mesh**
(`fec3cf49…`, faces 20 to 23, 48 and 49, Ø4.830 in two pieces either side of
the O-ring groove). The faces this issue named are on the mount's mesh, and
`propose_bindings.py` refuses them as the wrong part: the bushing's feature
reads only its own part's meshes. Same surface, same areas. With the bore framed, both rows
stopped again as `unframed_support`: the screw is held at two places, and the
far one (the countersunk bushing in the other cheek) had no frame. 0207
(the mount's Ø9.000 cheek bore, faces 706/707) and 0208 (the countersunk
bushing's bore, faces 4/5 of `f7a08ff4…`) close it. Rebuilt:
`tan_link_mount_sealed_bushing_wall` 0.00197 / 0.00309 and
`tan_link_mount_screw_in_sealed_bushing` 0.00376 / 0.00589 (−7 / +72). 0180
is unchanged and is on `BIND_20261209_last_end_stop_surfaces.md`.
