---
type: bug
priority: med
status: resolved
area: model-review
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261211_the_pitch_plate_is_worked_down_the_hit_list.md
resolution: fixed by the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement (merged 12-14) -- checked: model_review.SNAPSHOT_FIELDS and vocab.gen.js REVIEW_SNAPSHOT_FIELDS carry rate, fit_role and open
---

# A `per_length` rate is outside the sign-off fingerprint, so changing it un-signs nothing

A sign-off on the hit list pins a line's snapshot, and a later change to the
line is supposed to un-sign it. For an edge carrying a `per_length` rate (a
shank straightness span), the snapshot leaves the rate out. Here is the
snapshot `scripts/review_model.py` wrote for
`edge:pitch_link_bolt_shank_straight_to_race` on 2026-12-11. That span was
corrected that day from "open" to NAS6403's BB rate, .0040 TIR per inch:

```
{"value": null, "citation": null, "binding": null,
 "ends": {"from": "pitch_link_bolt_shank_at_straight", "to": "pitch_link_bolt_shank_at_race",
          "kind": "structural", "interface": null}}
```

The rate, its reading and its `source_ref` are all absent. So:

- someone could edit the rate, its library pointer or its citation, and the
  line would stay `corrected`/`checked`. The Checklist would keep showing it
  signed.
- `value_is_the_callout` and `crop_shows_the_callout` can only be answered
  `does_not_apply` on these lines. A signature on them therefore says nothing
  about the rate it was meant to certify.

There are eight such spans in v2 today. Four were added by
`the_pitch_plate_is_worked_down_the_hit_list` and four were already there.
Both hit-list sessions reported this gap in their lessons
(`LESSONS_20261210_the_first_body_…`, on the NAS1153 span;
`LESSONS_20261211_the_pitch_plate_…`, "What the list's questions left
unclear", item 2). Neither filed it.

**Fix shape:** carry the edge's `per_length` (characteristic, rate, reading,
library pointer and citation document/cell) in the line's snapshot, so that
it enters the fingerprint. Let the value and citation questions apply to it.
Add a test that edits a signed span's rate and asserts that the line reads
`not_checked`. The change lives in `tolerance_stack/` and `scripts/`. The
hit-list handoffs fence both, which is why neither session fixed it.

## Addendum 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings): two more facts outside the snapshot

The same gap, met twice more on v2:

- **A node's `fit_role`.** It decides which end of a fit is the pin, so it
  decides whether the fit has a zone at all. Since this handoff six v2 nodes
  declare one. Four of them carry a sign-off that stays signed:
  `hub_spindle_bore_axis`, `pitch_plate_spindle_bore_axis`,
  `pitch_plate_pilot_in_piston_id` and `blade_inboard_bearing_outer_raceway`.
- **An open edge's `open` statement.** `hub_boss_to_tan_link_mount_fasteners`
  (signed, seq 15) now carries the statement the retired
  `hub_blade_axis_offset` carried (signed, seq 16): neither 212966 sheet places
  the boss from A B C. Its fingerprint did not move.

Not fixed here. A new snapshot field is a new word in the viewer's generated
vocabulary (`REVIEW_SNAPSHOT_FIELDS`) and in whatever renders `changed`, and
`apps/viewer/` was fenced to two page handoffs this batch. The hit list's count
moved only by what the snapshot sees:

- 264 lines became 261, and 192 signed became 190;
- the four lines that went with the joint node are gone, two of them signed;
- one line is new, `blade_root_shoulder_to_pitch_arm_boss`;
- one line's value and citation moved, `blade_root_boss_to_outboard_bearing_seat`,
  which was unsigned.

## 2026-12-14 triage sweep

Resolved: the fingerprint handoff's snapshot carries the rate, fit_role and open statement (checked on trunk).
