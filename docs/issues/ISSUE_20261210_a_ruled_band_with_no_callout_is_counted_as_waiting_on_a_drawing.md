---
type: bug
priority: med
status: resolved
area: viewer/kinematic open groups
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261209_the_walk_reads_the_closing_study.md
class: qualifier_wording
handoff: docs/sessions/HANDOFF_20261210_a_ruled_band_waits_on_a_rule_not_a_drawing.md
resolution: handoff completed 2026-12-10 -- closed automatically by dispatch when handoff `a_ruled_band_waits_on_a_rule_not_a_drawing` moved to completed/; not independently verified.
---

# A ruled band with no callout is counted as waiting on a drawing

On the merged tree (`integration` `076158ec`, projections rebuilt 2026-12-10),
the study page's header reads "20 open: 2 a drawing · 18 being built", and the
one-page sheet lists under "2 rows wait on a drawing":

> KP52BFS428 ball bearing, blade 1 outboard: outer ring to inner ring bore

That row (`blade_outboard_bearing_od_to_bore`) does not wait on a drawing. Its
sheet is in the specs inbox (MS27642G, fetched 2026-12-09 with Jeff's leave)
and Jeff ruled the bearing equal to MS27642-52 the same day. The row is a
composed gap with reason `no_callout_text`: "a ruled band (-0.09017 to 0.09017
about 0) has no callout to read a kind from". What it waits on is a rule that
reads a ruled band's kind. That is "being built", not "a drawing".

The cause is `VA.KINEMATIC_COMPOSED_GAP_REASONS` in
`apps/viewer/views/kinematic.js`, which maps `no_callout_text` to group
`drawing`. That was right when the reason meant a citation quoting no callout
text. It is wrong for a ruled band, which has no callout by design.

Why med: the sheet is what Jeff sends. "Waits on a drawing" tells its reader
that a document is missing, when the document is already in hand.

Fix shape: have the composer say which case it is (a distinct reason, or a
qualifier on the row for a ruled band), and map that case to `built`. Pair
it with the band's own reading, filed as
`ISSUE_20261209_the_outboard_bearings_ruled_band_reads_ms27642s_eccentricity_as_a_centre_distance_on_no_sheet.md`.
