---
type: chore
priority: med
status: resolved
area: topology/v2 pitch arm
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261130_the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs.md
strategy: docs/strategy/BRIEF_20261201_what_v2_cites_where_its_sheets_state_a_size_not_the_number_the_edge_asks_for.md
handoff: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
resolution: triage 2026-12-01: brief BRIEF_20261201_what_v2_cites... (question 4) | burndown #7 2026-12-02 (strategy): All five settled. Q1: yes (Jeff, 2026-12-02), the two NAS6304U10D bolts are authored as parts. Q3: NAS8702-8716.pdf is in the specs inbox. Q2 and Q4 are taken on their recommendations (gap open at the CAD pose; the tabs' flex is never a stack term), recorded on the nodes by `the_december_2_rulings_are_entered`. Q5: no linkage column is needed; the arm is rigid with the blade in the sweep, and the feature layer carries the arm's turn (the two clocking holes' sideways movement over their 66.8 mm span) to blade pitch through `pitch_link.point_b` (`a_shaft_held_at_two_places_takes_its_axis_from_both`, item 6). The sixth question (an NAS8703DU8 mesh from rotorkit) is not needed: a pin frames from its bores. -- handoff completed 2026-12-03 -- closed automatically by dispatch when handoff `the_december_2_rulings_are_entered` moved to completed/; not independently verified.
---

> **Review, 2026-12-01.** This issue was filed `needs: jeff` with the ask
> "five one-sentence answers about the pitch arm joint, listed below". The
> review removed both fields: four of the five are questions whose answer an
> agent then acts on (and question 5 is a design question), so they belong to
> the strategy backlog this issue already routes to (`audience: strategy`),
> the way the pitch plate's and the mount end's question issues do. Question
> 3 alone is Jeff's own action and is filed on its own as
> `ISSUE_20261201_the_nas8703_bolt_standard_is_not_in_the_specs_inbox.md`.
> A sixth question, from the same precedent: the NAS8703DU8 bolt has no mesh,
> so the handoff's "the bolt in the 3D pane through an alias row" could not be
> met. Ask rotorkit for an installed mesh, as the pitch plate's NAS6403U14D
> question does?

# The pitch arm stack leaves five questions for Jeff

> **Burndown #7, 2026-12-02 (strategy).** All five settled. Q1: yes (Jeff, 2026-12-02), the two NAS6304U10D bolts are authored as parts. Q3: NAS8702-8716.pdf is in the specs inbox. Q2 and Q4 are taken on their recommendations (gap open at the CAD pose; the tabs' flex is never a stack term), recorded on the nodes by `the_december_2_rulings_are_entered`. Q5: no linkage column is needed; the arm is rigid with the blade in the sweep, and the feature layer carries the arm's turn (the two clocking holes' sideways movement over their 66.8 mm span) to blade pitch through `pitch_link.point_b` (`a_shaft_held_at_two_places_takes_its_axis_from_both`, item 6). The sixth question (an NAS8703DU8 mesh from rotorkit) is not needed: a pin frames from its bores.

Handoff `the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs`
authored v2's pitch arm the way Jeff described it on 2026-11-30: face A on the
blade root's shoulder, the bore on the boss and the clocking holes on the
root's, each across a clearance; 215071-C's frames on the arm; the
NAS8703DU8 bolt through the two tabs with the inner race clamped between
them. The measurements and the before/after numbers are in its lesson
(`docs/sessions/lessons/LESSONS_20261130_the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs.md`).
Each question below can be answered in a sentence.

1. **Are the two NAS6304U10D bolts the clocking fasteners?** The 217755-001
   A.1 STEP lists two "BLADE ROOT FASTENER COLLECTOR" groups (P2-211587-001.1
   and .2) beside each blade's pitch arm collector, each an NAS6304U10D
   (.250"-28 X .625" grip) with an MS21299C4K countersunk washer, an
   NAS620C416L washer, an MS9363-10 nut and a cotter pin. No mesh places them,
   so v2 names them in a note only. Recommendation: yes, and author them as
   parts when their shank band is wanted, the way the plate's lug bolts were.
2. **Where does the arm sit axially while face A stands off the shoulder?**
   The shoulder gap (mesh: 0.025; Jeff: about .03) is authored as a `planar`
   gap with no value. If the clocking fasteners hold the arm off the shoulder
   until the gears load it, the arm's axial position is the clocking holes'
   (215071-C does not band their axial location; it positions them ⌖ Ø0.03Ⓛ
   A B). Is the stop's blade pitch read with the gap open (rest, the CAD pose)
   or closed (gears loaded)? Recommendation: open, matching the CAD the sweep
   was solved on.
3. **The NAS8703DU8 sheet.** No NAS8703 spec sheet is in
   `data/inbox/specs/`, so the bolt's shank is a named gap in both bolt fits
   (in the link bore and under the race). Can the NAS8703 standard be dropped
   in the inbox? Its grip (.500") is also on its STEP title.
4. **Does the slot between the tabs close on the race, or the race on the
   slot?** 215071-C's slot is 7.14 +0.05/0.00 and MS14101-3's ball width W is
   7.14 +.000/-.002 in, so the tabs always flex inward (0 to about 0.1) when
   the nut is torqued -- that is the clamp Jeff described. v2 records the slot
   and the race width as two edges between the same two faces (a loop), with
   no rule for the deflection. Is that deflection ever a stack term, or only
   the reason the race does not move? Recommendation: the latter; leave it out
   of every stack.
5. **The clocking holes' and the fastener clearance's effect on blade pitch.**
   Jeff: off-centre clocking holes turn the arm on the blade root and change
   pitch. The study lists both under the arm's contributor with no term,
   because the P2 sweep has no column for a turn of the arm relative to the
   blade, and converting the holes' position (mm) into that turn needs a lever
   the sheets do not state (the holes are radial). Should linkage publish a
   column for the arm's clocking angle (one rotation about the pitch axis
   between the arm and the blade), so these rows can fold? Recommendation:
   yes; the term is then the zone over the holes' radius, which the solver,
   not this repo, would supply.

## 2026-12-02 — what landed (handoff `the_december_2_rulings_are_entered`)

- **Question 1:** Jeff: "Yes NAS6304U10D are the clocking fasteners." The two
  bolts are one part, `clocking_bolts_nas6304u10d` (the holes are one 2X node on
  each side, and a pattern fits a pattern), with two fastener-pattern fits,
  arm side and root side, both ends cited (spec event 0014). No mesh (see
  `ISSUE_20261202_three_fasteners_jeff_named_have_no_mesh_because_no_extraction_run_asked_for_them.md`).
- **Question 2:** taken on its recommendation (the strategy burndown): the stop's
  pitch is read with the shoulder gap open; recorded on `pitch_arm_datum_a`.
- **Question 3:** closed, NAS8703 read (event 0013).
- **Question 4:** taken on its recommendation: the tabs' flex is never a stack
  term; recorded on `pitch_link_lower_inner_race_near_tab_seat`.
- **Question 5:** still open, and needs no linkage column per the burndown: the
  two-support handoff carries the arm's turn on the blade root through the
  feature layer. *(2026-12-03: answered by the addendum below. Authoring the
  bolts as a part had broken it -- the arm was no longer held by its clocking
  pattern, so the row was a gap -- and the review's rework restored the arm's
  clocking joint on the root, `pitch_arm_clocking_holes_on_blade_root`, beside
  the bolts' two fits; the row derives at 57.2958 deg/rad again.)*
- The sixth (a mesh for NAS8703DU8): still open, in the no-mesh issue above.

> **Addendum 2026-12-02 (`a_shaft_held_at_two_places_takes_its_axis_from_both`), question 5.**
> Measured: the clocking holes' position turns the arm, and the arm's turn
> reaches blade pitch at 57.2958 deg/rad at both stops (−7 and +72), through
> `pitch_link.point_b` alone -- one degree of pitch per degree of arm turn, what
> a rigid arm on the blade must give. No linkage column was needed. The row is
> 0.02573 deg for ⌖ Ø0.03 over the holes' 66.81 mm span; `linkage.resolve`
> agrees within 0.02 % (`docs/sessions/lessons/LESSONS_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md`).

