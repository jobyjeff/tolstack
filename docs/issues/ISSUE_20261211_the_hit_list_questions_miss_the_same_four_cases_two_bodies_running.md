---
type: feature
priority: med
status: deferred
area: model-review
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261211_the_pitch_plate_is_worked_down_the_hit_list.md
class: check_semantics
defer_until: 2026-12-28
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

## 2026-12-13 — v1's 178 lines (`v1_is_worked_down_the_hit_list`)

The same cases came up again, in bulk:

- **A size the sheet prints and the node lacks.** It was found eleven times,
  all by reading around the feature. No question asks for it.
- **Notes that say a source is missing, when it is in an inbox.** There were
  eight lines: five said "unacquired" or "not in the inbox", and three pointed at
  214373-002, which is in neither inbox, while the machined hub's 212966-006-A is
  in hand. A grep of the notes for "unacquired", "has not acquired", "not in" and
  "own drawing", checked against the two inboxes, found all of them in a
  minute. That is a derived check, as case 2 above.
- **"Open" and placeholder lines have nothing to answer.** After the
  corrections, 100 of the 178 lines carry no value. On every one of them all
  three value questions are `does_not_apply`, with the absence stated in the
  evidence.

New:

1. **An axis bound by two coaxial diameters.** `pitch_plate_link_attach_bore` is
   bound to the plate's Ø 8.520 bore and a Ø 4.826 bushing bore on one axis.
   The fit projection refuses the set ("2 faces disagree"), so the line has no
   fit to read. The axis was checked face by face with `fit_face`.
   `surface_is_this_feature` has no word for "right axis, mixed diameters".
2. **A node whose bore is two diameters on the sheet** (215735's 5X and 3X lug
   bores: Ø 7.950 for the flanged bushing, Ø 8.520 for the straight one) cannot
   take one size. v2 split each into two nodes. v1 cannot, so "does the sheet
   print a size it lacks" has no single answer there.
3. **A line with no crop because its edge is a `dimension_ref`** (31 on v1). Filed
   as `ISSUE_20261213_a_hit_list_line_on_a_dimension_ref_edge_shows_no_crop.md`.
4. **A workbook band the sheet now refutes.** `value_is_the_callout` is `yes`
   against the cited workbook cell, while the drawing in hand prints a different
   band (`pitch_link_length`). No question compares the cited source with a
   better one in hand. Filed as
   `ISSUE_20261213_v1_keeps_values_the_sheets_now_in_hand_print_differently.md`.

## 2026-12-14 triage sweep

Med beyond budget, deferred to 2026-12-28: the two derived checks landed with the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement; the question set itself is a strategy call, and A2 now passes on both models.
