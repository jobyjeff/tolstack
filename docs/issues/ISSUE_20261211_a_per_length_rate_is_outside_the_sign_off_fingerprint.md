---
type: bug
priority: med
status: open
area: model-review
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261211_the_pitch_plate_is_worked_down_the_hit_list.md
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
