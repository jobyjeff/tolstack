---
type: chore
priority: med
status: deferred
area: feature-identity/v2 mount end
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_walk_reads_the_composed_study_and_prints_the_scope.md
class: feature_model_gap
defer_until: 2026-12-18
resolution: triage 2026-12-04: med beyond budget of 3, deferred 14d; class has no program, so a date; an agent proposal then Jeff's click, likely folded into night 3's binding work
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
