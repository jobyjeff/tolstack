---
priority: high
depends_on: []
model: opus   # both folds and the binding form; UI judgement on the merged page
hitl: false
---

# HANDOFF 2026-12-02 — a_high_confidence_proposal_stands_until_jeff_says_otherwise: an agent's high-confidence surface is used at once, and Jeff's tick marks it checked

Source: Jeff's forge note `20261202T173820_lb9fv7` (2026-12-02), after
accepting 27 proposals by hand: "all of the agent's suggestions appeared
correct ... In the future I'd say we should trust any agent's suggestion that
is high confidence by default, and only have me manually verify medium or
lower confidence. We have the record of the source for each binding anyways
and this is inline with the eager through two way doors philosophy. It is easy
to filter/review the agent suggested bindings later. We can still allow me to
approve the agent suggestion so we have record of which have been verified."
This replaces the 2026-10-28 rule that a proposal is never used until he
accepts it. Scope row S12 of `docs/SCOPE_end_stop_feature_solver.md`.
Baseline: `integration` at or after `151443f7`. Scope:
`tolerance_stack/feature_identity.py`, `scripts/build_feature_identity_projection.py`,
`scripts/propose_bindings.py`, the browser fold and the tree and form in
`apps/annotate/` and `apps/viewer/` that show a binding's state,
`docs/ANNOTATION_SURFACE.md` ("Proposals"), the CLAUDE.md pointer to it. Do
NOT touch `tolerance_stack/body_propagation.py`, `zone_rules.py`,
`feature_dof.py`, the topology or study JSON. No other page work (scope row
O7).

## Deliverables

1. **The fold.** A feature whose newest event is a `proposed` with
   `confidence: "high"` and that has no event by Jeff on that key folds as
   bound, with its source kept: who proposed it and that nobody has checked
   it. Medium and low stay proposals and are not used. The Python fold and the
   browser fold agree (both exist; the pages fold the served log). Frames,
   fits and the sensitivities read the result with no change of their own.
2. **Jeff's event always wins, in both directions.** His `bound`, `retracted`
   or reject on a key ends the agent's standing there. An agent proposal that
   disagrees with a binding he made is never used: it shows as a suggested
   correction on that feature and goes on the morning list.
3. **Two words on the page, everyday ones**, wherever a binding's state is
   shown (tree row, form, the map's pins if they show state): one for "an
   agent chose this, not checked", one for "checked by you". His tick on an
   agent-chosen surface writes the same accept event as today and flips the
   word. A filter in the tree lists the unchecked ones. No sentence on the
   page explains this.
4. **What is open today, proposed or re-proposed through
   `scripts/propose_bindings.py`:**
   - `pitch_link_upper_outer_race_od` (event 0134, faces 0, 1, 20, 21, high):
     never accepted; it stands under the new rule with no new event.
   - `piston_body_plate_flange_seat`, the plate's side (event 0127, faces 922,
     382, 383 of 215735-001, high). Jeff's event 0158 bound that node on the
     piston body's side (face 109), so check the fold keeps a seat's two sides
     apart: the plate side stands, the body side is his.
   - The tangential link mount's attachment bore, `tan_link_mount_bore` in
     topology `vpa_pitch_linkage`, part `tan_link_mount_215175_002`: bound by
     Jeff (event 0106) to face 1569, a sliver of r 2.415, where the form
     suggests the r 6.145 bore that fits the mating pin
     (`REVIEW_20261202_one_joint_by_hand.md`, part 3). Propose the r 6.145
     faces. By rule 2 it is a suggested correction, not used until he ticks
     it. It is the largest derived row of the study, so it is first on the
     morning list.
   - The gas-spring mount's bushing bores (213668-002). Jeff's log holds one
     face, the lower Slydring seat groove (face 53, r 25.387). He answered on
     2026-11-30 that the bushing bores are the two seat grooves. Propose both
     grooves (faces 53 and 610, 109 and 628), basis in his words. It adds to
     a binding he made, so it is a suggested correction and second on the
     morning list. Resolve
     `ISSUE_20261124_which_faces_of_the_gas_spring_mount_are_its_bushing_bores.md`
     only when his tick is in the log; until then add a dated line to it.
5. **The morning list changes shape.** `docs/ANNOTATION_SURFACE.md` says what
   a BIND list holds from now on: medium and low proposals and suggested
   corrections, each with picture and link; high ones counted in a line.

## The guard question

This removes a gate rather than adding one. The one refusal it keeps (an
agent never overrides Jeff's binding) is his own condition, quoted above, and
a misfire costs him one tick.

## Definition of done

- On a scratch copy of Jeff's log (never his own:
  `C:\workspace\tolstack\data\inbox\feature-identity\` is read, copied, and
  left byte-identical; print the before and after digest as the review page
  did), the count of the study's feature ends bound by Jeff / standing on an
  agent's high proposal / proposed only / none, before and after.
- The merged page looked at with vision at 3840 × 2160 on a spare port: an
  agent-chosen feature, a checked one, the filter, the mount bore's suggested
  correction. Shots in the lesson's folder.
- Default pytest green in the main checkout after
  `scripts/rebuild_projections.ps1`; the two fast node tiers; the browser
  runner with `--only` for each suite you changed, including
  `--only "the annotate pane's browser check"`; mutation specs for new guards.
- Lesson: the two words chosen; every place a binding's state is drawn and
  whether it now shows the source.
