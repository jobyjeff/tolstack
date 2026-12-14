---
type: feature
priority: low
status: deferred
area: callout-links
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261211_four_more_drawings_are_linked_to_their_parsed_callouts.md
class: citation_authoring_gap
defer_until: 2027-01-13
---

# A size read as a deviation about zero has no link reading

Two values cite a plain ± dimension and carry only its band, about zero:

| model | value | the drawing prints | the model holds |
|---|---|---|---|
| v2 | `edge:tan_link_mount_overall_height` (215198-A sh 1) | 79.00 ±0.10 | 0 [-0.1 … 0.1] |
| v1 | `edge:gas_spring_body_height` (213668-002 sh 1) | 76.86 ±0.10 | 0 [-0.1 … 0.1] |

drawing-checker parses both callouts correctly, and the box agrees for the
first. But `tolerance_stack/callout_links.py` has two readings: `size` gives
79 [78.9 … 79.1], and `half_zone` takes only a frame. So `propose` grades the
first "the parsed value differs", which counts as a disagreement, and `look`
refuses it. The second gets no candidate at all. Neither is a disagreement:
the band is the same, and the model keeps only the band because the edge is a
deviation from a nominal it gets from somewhere else.

The v2 value waits on Jeff (a `low` proposal is in the log); the v1 value is a
hand reading.

## Options (strategy)

1. **A third reading, `band_about_zero`**: a dimension's band minus its
   nominal. It is the `half_zone` idea applied to a size, and it would make
   both values link on the evidence. Recommended. Small change, in
   `LINK_READINGS` and `reading_band`, with `candidates` offering it for every
   `dim`.
2. Leave them as hand readings, named. They are the only two of this shape
   found in the 2026-12-12 pass.

Found during `four_more_drawings_are_linked_to_their_parsed_callouts`, which was
fenced off `tolerance_stack/`.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13.
