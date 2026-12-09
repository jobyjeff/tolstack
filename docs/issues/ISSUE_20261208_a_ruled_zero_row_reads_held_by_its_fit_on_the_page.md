---
type: bug
priority: low
status: open
area: viewer/kinematic composed row
reporter: agent
found_by: docs/sessions/HANDOFF_20261204_a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes.md
---

# A ruled-zero row reads "held by its fit" on the page

Since `a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes`, the
nine structural rows Jeff ruled zero (the flanged bushings' walls, the race
centres) derive as held: `zone_rules` rule `ruled_zero`, zone `none`, the
propagation's qualifier `held`. The kinematic page prints that qualifier from
`VA.KINEMATIC_COMPOSED_QUALIFIERS.held` as "held by its fit", so an opened
ruled row (`pitch_link_flanged_bushing_wall`, screenshot
`docs/sessions/lessons/shots/a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes/composed_row.png`)
says it is held by a fit it does not have. Its statement line beneath does say
"zero, by ruling" and "bound by Jeff".

Fix shape: the row's words follow the rule rather than the qualifier alone
(a `ruled_zero` row reads "zero, by Jeff's ruling"), or the qualifier table
grows a word for it. `apps/` was fenced from the handoff that found this.
