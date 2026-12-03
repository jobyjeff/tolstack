---
type: feature
priority: med
status: open
area: zone_rules
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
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
