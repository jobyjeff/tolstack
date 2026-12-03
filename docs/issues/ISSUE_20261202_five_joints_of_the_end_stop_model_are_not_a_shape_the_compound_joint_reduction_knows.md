---
type: feature
priority: med
status: resolved
area: tolerance_stack/zone_rules
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261201_a_callout_or_a_fit_is_a_zone_on_a_features_freedoms.md
strategy: dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md
handoff: docs/sessions/HANDOFF_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md
resolution: triaged 2026-12-02 (triage): feature-layer design, an input to night 2 of docs/SCOPE_end_stop_feature_solver.md, which strategy stages from dispatch/docs/strategy/HANDOFF_20261201_2_strategy.md after Jeff's review; not staged by triage so it does not race that chain | burndown #7 2026-12-02 (strategy): Routed: a rule per shape, keyed on how many of each interface there are (item 1 of `a_part_held_by_several_resolves_and_two_zones_intersect`). Jeff ruled 2026-12-02 that the flanged bushings and the swaged races are press fits, so the press holds and the clamp adds nothing. The bolt that could rock under its head is left as the issue has it. | resolved 2026-12-02 (a_part_held_by_several_resolves_and_two_zones_intersect): JOINT_SHAPES keyed on role counts (a second pilot flagged), and zone_rules.HELD_SHAPES holds a part held by several -- press, clamped race, seated on one part and located on another -- each tested on the model part that is it
---

# Five joints of the end-stop model are not a shape the compound-joint reduction knows

> **Burndown #7, 2026-12-02 (strategy).** Routed: a rule per shape, keyed on how many of each interface there are (item 1 of `a_part_held_by_several_resolves_and_two_zones_intersect`). Jeff ruled 2026-12-02 that the flanged bushings and the swaged races are press fits, so the press holds and the clamp adds nothing. The bolt that could rock under its head is left as the issue has it.

`tolerance_stack/zone_rules.py` (2026-12-01, scope row S6) reduces a joint
between two parts when its interfaces are a seat, a pilot and a fastener
pattern, or a seat with one of the other two (`JOINT_SHAPES`). Every other set
of two or more interfaces is returned unreduced, and a pin-in-bore, pattern or
seat fit in it carries the flag "not a shape the reduction knows". Run over
`topology_vpa_end_stop_v2.json` on 2026-12-02, eight compound joints reduce and
five do not (the flanged-bushing row is two of them):

| Parts | Interfaces | Effect today | Recommendation |
|---|---|---|---|
| upper piston head 214698-002 and piston body 214700-002 | a pilot (`piston_body_boss_in_upper_head_pilot`) and a pattern (`piston_head_upper_fastener_clocking`); the head's seat is on the **lower head** (`piston_heads_seat`), a third part | the pilot stays an `axis_tube` and needs an engaged length; flagged | a seat reached through a part clamped between the two is still a seat for the tilts. Let the reduction look one clamped part deep, or have the model say the clamp (a seat node on the pair). |
| pitch arm and the lower inner race | two seats (`pitch_link_lower_inner_race_near_tab_seat`, `..._far_tab_seat`): the race clamped between the tabs, located by the bolt | no fit edge between the two, so no zone changes; it would flag a fit added there | a race clamped between two faces holds its axial shift and both tilts; the pilot is the bolt, a joint with another part. Recognise `{seat}` alone as a seat. |
| flanged bushing NAS77A3-015A (both) and the pitch plate | a seat (the flange) and a press fit | the press fit is `none` either way; not flagged | none needed while a press fit holds everything; if Jeff rules a press fit can clear (both cited bands allow up to 0.013 loose, `RULINGS_20261202_end_stop_values.md`), it is a pilot and this becomes seat + pilot. |
| sealed bushing 214723-002 and the tangential link mount | a seat and a press fit | the same | the same |

One reduction that **does** apply needs a reading Jeff should confirm: the
pitch arm's NAS8703 bolt and the arm (`pitch_arm_bolt_head_seat` and
`pitch_arm_bolt_in_link_bore`) reduce as seat + pilot, so the bolt in the link
bore is a `disk` with its tilts held by its head. That is right for a clamped
bolt and wrong for one that can rock under its head.

## Addendum 2026-12-02 (review)

`JOINT_SHAPES` is keyed on the **set** of roles, so it cannot see how many of
each there are. Two dowel pins and a seat (`{seat, pilot}` twice over) reduce
as seat + pilot: each dowel keeps both its shifts and the turn is left free,
where two pilots apart actually hold the turn between them and over-constrain
the shifts. No joint of the end-stop model has two pilots today, so nothing is
wrong yet; whoever extends the shapes should key them on a multiset (or count
pilots) and flag a second pilot rather than reducing it as the first.

## Resolved 2026-12-02 (`a_part_held_by_several_resolves_and_two_zones_intersect`)

JOINT_SHAPES keyed on role counts (a second pilot flagged), and zone_rules.HELD_SHAPES holds a part held by several -- press, clamped race, seated on one part and located on another -- each tested on the model part that is it. The measurement is in
`docs/sessions/lessons/LESSONS_20261202_a_part_held_by_several_resolves_and_two_zones_intersect.md`.
