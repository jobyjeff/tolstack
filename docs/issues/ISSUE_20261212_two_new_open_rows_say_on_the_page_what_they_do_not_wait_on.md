---
type: bug
priority: med
status: resolved
resolution: "a frame miss and the unread clocking each name their own reason (frame_off_axis, no_mesh, no_clocking_rule), counted by who can close them; commit 89c79da9 on handoff/a_no_frame_row_says_why_it_has_no_frame (2026-12-14)"
area: apps/viewer kinematic preview (gap state words)
reporter: agent
found_by: docs/sessions/HANDOFF_20261212_two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap.md
handoff: docs/sessions/HANDOFF_20261214_a_no_frame_row_says_why_it_has_no_frame.md
---

# Two new open rows say on the page what they do not wait on

Found in the review of `two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap`
(`docs/sessions/reviews/REVIEW_20261212_two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap.md`).
That handoff fenced `apps/`, so both rows reuse an existing gap word, and the
page shows that word's fixed sentence rather than the row's own reason.

1. **The two race rows read "its surface is not bound", and it is bound.**
   `blade_root_boss_to_inboard_bearing_race` and
   `blade_inboard_bearing_outer_race_od_to_raceway` are now `profile_radial`
   rows that stop as `no_frame`. Their detail says the race's frame "is not
   about the pitch arm locating boss's axis: its axis is 73.4 deg off it and
   its centre 168.9 mm from it". The race is bound, but on the wrong seat
   (`ISSUE_20261211_blade_1s_inboard_race_is_bound_on_the_outboard_seats_faces.md`).
   The Preview's state line reads "waits on your tick · its surface is not
   bound", and the callout table under it reads "bound by Jeff". The two
   contradict each other. Before this change, every `no_frame` that
   `zone_rules` wrote carried `_why_no_frame` (no binding, no mate), so the
   sentence was true every time.
   `zone_rules._profile_radial` is the first writer that uses it for a frame
   that is bound but not coaxial. See the lesson's `profile_row.png`.
2. **The clocking row names datum C only in a hover title.**
   `hub_main_bearing_bore_to_tan_link_mount_fasteners` reads "being built · no
   rule for this callout yet". The words that name what it waits on (the
   pattern's clocking, from datum C, which v2 does not draw) are only in the
   cell's `title`. The handoff's DoD asked for "the clocking row reads as a gap
   naming datum C". The lesson discloses this as a consequence of the `apps/`
   fence.

**Fix shape, smallest first.** Give the frame miss its own gap word (for
example `frame_off_axis`) in `PROPAGATION_GAP_REASONS` /
`zone_rules.GAP_REASONS`, regenerate `apps/viewer/vocab.gen.js`, and place it
in the page's reason table with a sentence that is true: "bound, but not about
its axis". For the clocking row, either a word of its own, or show the
detail's first clause on the state line where a `no_rule` row carries one.

## 2026-12-13 -- a third row carries the sentence: a bolt with no mesh (batch 3's walk)

`pitch_arm_bolt_shank_race_to_far_tab` (the blade's axial chain, 12-12) is
`no_frame` because the far-tab station has no fit
(`ISSUE_20261212_the_arm_bolts_far_tab_station_has_no_fit_and_its_spans_read_the_whole_bore.md`).
On the kinematic page it reads "waits on your tick · its surface is not bound",
its hover prints `vpa_end_stop_v2:bolt_nas8703du8@pitch_arm_bolt_shank_at_far_tab:
its part has no mesh of its own`, the header counts it among "3 your tick", and
the one-page sheet lists it under "3 rows wait on a surface being bound". The
bolt has no mesh, so no tick of Jeff's can close it. Same fix shape as item 1:
the `no_frame` word needs the row's own reason on the state line (no fit at the
station; no mesh for the part; bound but off its axis), and the sheet's column
follows. Pictures: `docs/sessions/reviews/shots_20261213_batch_3/offc_22_edge_rate_far_tab.png`,
`A6b_sheet.png`; the page is `REVIEW_20261213_batch_3.md`, item 9.

## 2026-12-14 triage sweep

Triaged into a_no_frame_row_says_why_it_has_no_frame (med, sonnet), staged this sweep.
