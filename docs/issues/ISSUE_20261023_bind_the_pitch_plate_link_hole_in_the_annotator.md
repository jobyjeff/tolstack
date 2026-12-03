---
type: chore
priority: med
status: open
area: topologies/kinematic
reporter: agent
needs: jeff
ask: When you next bind: take the suggested 2 faces (r 3.975) on 215735-001's pitch-link flanged bushing bore
found_by: docs/sessions/HANDOFF_20261022_the_pitch_plate_link_hole_states_its_axis.md
todo: 20261027T170625_swz3mn
audience: strategy
resolution: triage 2026-12-01: escalation refused the ask as a decision, not a task; audience: strategy so a strategy session puts it to Jeff
---

# Bind the pitch plate's link hole in the annotator so its bore axis can be fitted

> **Burndown #6, 2026-11-30 (strategy).** Reworded for v2. The v1 feature this named is gone (the lug is a bolt stack since 11-20); the v2 target is `pitch_plate_link_flanged_bushing_bore`. No v2 event binds it. The stake is at most 0.0053 deg and changes no verdict.

The kinematic study's contributor `pitch_plate_attach_height` still folds 215735-A's
`5X ⌀7.950 … ⌖⌀0.2 A B C` as a one-axis band on `pitch_link.point_a[2]`. The SOP
("What a term cites when its drawing does not band it") makes it a `disk` of radius
0.1 normal to the hole's axis. 215735-A was read on 2026-10-23. It puts that axis
parallel to datum A, in the plane normal to the spindle. It does not give the axis's
direction within that plane: there is no basic angle, and note 5 defers to the 3D
definition. The evidence is in the addendum to
`ISSUE_20261022_the_pitch_plate_link_hole_has_no_axis_so_its_position_zone_stays_a_band.md`.

**The person step.** In the annotator, on the installed machined plate
`asm217755_215735_001`, bind the bore of the link hole for blade 1 (the one the P2
sweep's `pitch_link.point_a` sits at, nominal (84.972, −17.139, 79.666) in CAD) to
`vpa_pitch_linkage`'s `pitch_plate_link_attach_bore`. No feature-identity event
exists yet: `data/inbox/feature-identity/` holds only its README.

**What an agent does after.** Run `scripts/fit_bound_features.py` for the bore
axis. State the axis on `pitch_system`'s `pitch_plate_link_hole` and
`vpa_pitch_linkage`'s `pitch_plate_link_attach_bore`, citing the fit and naming
215735-A for the in-plane constraint. Convert the contributor to a disk over the two
components normal to that axis, and drop the second-component line from both checks'
`excluded_terms`. Re-pin
`tests/test_kinematic.py::test_real_the_first_study_pins_both_stops_against_p2`.
If the fitted axis lands parallel to CAD X, the disk is over `point_a[1]` and
`point_a[2]`. If it does not, see
`ISSUE_20261023_a_kinematic_disk_spans_two_frame_axes_so_an_off_axis_hole_cannot_be_one.md`
first.

The stake is small: at most +0.0019° at −7° and +0.0053° at +72° in worst case,
with no verdict change, measured 2026-10-23.

## 2026-11-19 triage sweep -- the ask still stands; its target waits on D6

Left person-blocked: it is Jeff's click and it is done when he has bound it.
Since this was filed Jeff has bound `pitch_plate_link_attach_bore` on the
215177 assembly (events 0093-0100; it folds to a disagreement between faces
1380/1381 and 1380/1381/1509/1510), and which part this bore finally sits on
is now the open question
`ISSUE_20261118_which_part_the_pitch_plates_attachment_bores_sit_on.md` (D6 on
the 11-18 review page). The machined-plate face named in the ask is that
issue's option (b).

> **Addendum 2026-12-02 (handoff `a_features_deviation_reaches_every_joint_on_its_body`).**
> This one binding is now the whole of what stands between
> `pitch_plate_link_flanged_bushing_height` and a derived row: the propagation
> carries the bore's deviation to `pitch_link.point_a` through the bushing, the
> bolt and the inner race by dominance, which needs no frame on any of them, and
> the ball centre's position comes from the sweep. The proposal is event 0128 in
> the binding log, unanswered. Accepting it (on blade 1's lug, at the nominal
> above) turns `tests/test_body_propagation.py::test_real_the_lug_waits_on_its_binding`
> red, which is the cue to move the lesson's hand case to the lug.

> **Addendum 2026-12-02 (handoff `a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click`).**
> The test above is now `test_real_the_lug_is_waiting_on_its_binding_or_derived`
> and no longer goes red on the click: it holds the edge as a `no_frame` gap
> **or** derived with finite numbers, and keeps the first cut's 0.15554689
> pinned. So the cue to move the lesson's hand case to the lug is this
> paragraph, not a red suite: when `pitch_plate_link_flanged_bushing_height` is
> `derived` in `data/projections/feature-geometry/sensitivities.json` (event 0128
> accepted and the projections rebuilt), move the hand case.
