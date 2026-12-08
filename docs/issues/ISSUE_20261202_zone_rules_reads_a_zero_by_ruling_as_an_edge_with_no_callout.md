---
type: feature
priority: med
status: resolved
area: zone_rules
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
class: zone_kind_cannot_express_the_callout
handoff: docs/sessions/HANDOFF_20261204_a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes.md
resolution: triage 2026-12-04: staged a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes (9 of the composed study's 25 missing rows; below the brief bar, the SOP already rules a ruled value) | fixed 2026-12-04 by a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes: zone_rules' ruled_zero row holds the far feature; the 9 study rows are held, no total moved
---

# zone_rules reads a zero by ruling as an edge with no callout

Since 2026-12-02 eighteen v2 edges carry a value Jeff ruled where no sheet prints
one (`confidence: "ruled"`, `kind: "assumed"`, the SOP's "A ruling"): zero play on
the four ball joints, zero eccentricity on twelve ball-centre rows, zero wall on
the two flanged bushings. Each is a 0 / 0 / 0 dimension with `callout: null`
(no sheet prints it; Jeff's words lead the note).

`tolerance_stack/zone_rules.py` was fenced from that handoff (three handoffs ran
in it that night), so:

- the four **ball joints** already read right: `_spherical` takes the play from
  the edge's dimension, and a zero half-range is `Held` (the ball fixed);
- the fourteen **structural** rows go to `_structural`, which reads the callout
  and returns `gap` / `no_callout_text`. Their right reading is a zero zone (a
  `Held`, or no zone at all), with the citation and its `ruled` confidence
  carried through; `_confidence` already ranks the word.

The rows: `{pitch_link,tan_link}_{lower,upper}_outer_race_od_to_centre`,
`..._inner_race_bore_to_ball`, `..._inner_race_face_to_ball`, and
`{pitch_link,tan_link}_flanged_bushing_wall`. Seven of them and both walls are
study rows. A fix is one branch in `_structural` keyed on the confidence word
(a module constant, not a literal), and a hand case.

## Addendum 2026-12-04 (the walk of the composed study)

Measured on the merged tree (`integration` `3194db7b`, scratch rebuild): the
composed study now counts these rows. **9 of the 25 rows "not derived yet"
are ruled zeros read as `no_callout_text`**, at both stops:
`{pitch_link,tan_link}_{lower,upper}_outer_race_od_to_centre` (4),
`{pitch_link,tan_link}_lower_inner_race_bore_to_ball` (2),
`tan_link_upper_inner_race_face_to_ball`, and both flanged bushing walls. The
first cut carries each as a 0.0000 term. So the page's header ("25 rows · 1
chain") and the `incomplete` verdict on both composed checks count nine rows
that would add zero; read as held, the honest count is 16. No total moves.
`REVIEW_20261203_the_composed_study.md`, parts 1 and 6.
