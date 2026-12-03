---
type: chore
priority: med
status: resolved
area: spec inbox
reporter: agent
needs: jeff
ask: Drop the NAS8703 bolt standard (its spec sheet PDF) into the tolstack specs inbox
found_by: docs/sessions/HANDOFF_20261130_the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs.md
todo: 20261201T154143_v7gowl
resolution: resolved 2026-12-02 (strategy): Jeff dropped NAS8702-8716.pdf into data/inbox/specs on 2026-12-02 | read 2026-12-02 (the_december_2_rulings_are_entered): spec event 0013, NAS8703DU8's shank cited on the arm bolt's two ends
---

# The NAS8703 bolt standard is not in the specs inbox

v2's pitch arm joint is clamped on an NAS8703DU8 bolt (Jeff, 2026-11-30;
handoff `the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs`).
No NAS8703 sheet is in `data/inbox/specs/`, so four v2 edges stay open with
"no NAS8703 sheet" as their gap: the bolt in the arm's link bore
(`pitch_arm_bolt_in_link_bore`), the race on the bolt
(`pitch_link_lower_inner_race_on_bolt`), the head to the shank
(`pitch_arm_bolt_head_to_shank`) and the shank to the shank
(`pitch_arm_bolt_shank_link_bore_to_race`). The shank diameter is never
recalled from memory here, so only the sheet can close them.

Split out by the review from question 3 of
`ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`: it is
the one question there that only Jeff can act on and that is finished when he
has (getting the standard). Once the PDF is in the inbox, an agent reads it
into the spec library and cites it.

## 2026-12-02 — read (handoff `the_december_2_rulings_are_entered`)

Spec library event 0013 (`NAS8702-8716.pdf`, revision 2): NAS8703DU8's shank
ØD .1895/.1890 in (the unplated column the part number's U selects), grip
.500 ±.010, length .823 ±.015. Both of the bolt's shank nodes carry it, so
`pitch_arm_bolt_in_link_bore` and `pitch_link_lower_inner_race_on_bolt` have
both diameters cited. `pitch_arm_bolt_shank_link_bore_to_race` stays open: the
sheet's straightness is a rate per inch (note /6/, Z .0040), as on the plate's
bolts.
