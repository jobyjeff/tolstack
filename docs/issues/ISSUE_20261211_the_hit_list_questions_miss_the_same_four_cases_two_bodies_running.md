---
type: feature
priority: med
status: open
area: model-review
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261211_the_pitch_plate_is_worked_down_the_hit_list.md
---

# The hit list's questions miss the same four cases, two bodies running

Two bodies have now been signed: the base on 2026-12-10 and the pitch plate on
2026-12-11. Each lesson ends with "what the list's questions left unclear",
and both list the same cases. Neither filed them. The remaining bodies
(blade 45 lines, the two links 11 each) will meet them again.

1. **No question asks whether the sheet prints a size the feature lacks.**
   This produced four of the base body's five corrections and eleven of the
   pitch plate's sixteen. Every one of them was found by reading around the
   feature, not by answering a question. A sign-off on a size-less feature
   therefore does not certify that the sheet has no size for it.
2. **An "Open" edge has no word for "nothing on the sheet relates these
   two".** Every such edge gets `does_not_apply` on all value questions,
   with the absence recorded only in evidence prose. The pitch plate had
   seven; the base body had others.
3. **A gap edge has only `edge_joins_its_features` to answer.** Nothing asks
   whether both ends carry the sizes the fit rule needs.
4. **A citation's view is never asked.** `gas_spring_piston_body_od` passed
   `callout_is_this_feature` because its crop resolves by the callout's
   place, while its `view` named the wrong view.

`ISSUE_20261211_a_per_length_rate_is_outside_the_sign_off_fingerprint.md`
covers a related case separately: a `per_length` rate is invisible to the
line. That one is a bug, not a question-set design.

**Options:**
(a) Add a feature question `sheet_prints_no_other_size` and an edge answer
`absent_on_the_sheet`, so cases 1 and 2 are answered rather than narrated.
(b) Make cases 3 and 4 derived checks on the line rather than questions. A
gap line would show whether both ends are sized. A view would be compared
against drawing-checker's regions for the callout's bbox.
(c) Leave the set alone and keep the cases as reading practice in the
procedure.

**Recommendation:** (a) for 1 and 2, before the blade's session, since they
recur on every body. (b) can wait.

## 2026-12-12 — four more cases, from the third body (added at review)

The review of `the_last_three_bodies_are_worked_down_the_hit_list` files these
here so they keep an owner once that handoff completes. Its lesson,
"What the questions left unclear or missing", has the detail:

1. **A zone-less citation passes `crop_shows_the_callout` unless someone looks.**
   Three v2 citations cropped the whole sheet. `crops.json` already marks them
   `located_by: sheet_full`, so the answer could be derived from that field.
2. **A note saying a source is missing is never re-checked.**
   `pitch_arm_bolt_head_to_shank` said the NAS8703 sheet was absent for ten days
   after it arrived. A check of v2's notes for "not in data/inbox" against the
   inbox would catch this class.
3. **A two-part mating node is one line, and only one side can be bound.**
   For `pitch_arm_bolt_head_seat`, `surface_is_this_feature` is
   `does_not_apply` because the bolt has no mesh. The arm's countersink (faces
   70/71) is unbound and could be bound.
4. **"Bound: no" hides a v1 binding of the same node on another part.** The four
   link sphere centres are bound on v1's link-assembly meshes. v2 shows them
   unbound because it puts the node on the race part.

Cases 1 and 2 fit option (b): derived checks, not new questions.
