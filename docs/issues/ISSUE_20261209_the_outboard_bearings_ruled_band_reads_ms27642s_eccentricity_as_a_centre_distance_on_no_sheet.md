---
type: chore
priority: low
status: open
area: topology/v2 hub chain
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261209_the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps.md
class: ruled_band_reading
defer_until: a_ruled_band_waits_on_a_rule_not_a_drawing
resolution: deferred (triage 2026-12-10): low; wakes when a_ruled_band_waits_on_a_rule_not_a_drawing lands (same row) -- woke 2026-12-10 -- a_ruled_band_waits_on_a_rule_not_a_drawing completed; re-triage
---

# The outboard bearing's ruled band reads MS27642's "eccentricity" as a centre distance, on no sheet

`topology_vpa_end_stop_v2.json`'s `blade_outboard_bearing_od_to_bore` carries
±0.09017 mm (`confidence: "ruled"`, `kind: "spec"`, MS27642G). It is the sum of
three cells: Table II's radial eccentricities for −52 thru −72, inner .0012 and
outer .0016, plus half of Table I's radial internal clearance without suffix S,
.0015/2. All three cells were re-read in review and are right.

The derivation is the tactical agent's own. It takes "eccentricity" as a
distance between centres. If MIL-B-7949, which MS27642 calls up for everything
else, defines it as a runout's full indicator reading, each eccentricity halves
and the band becomes ±0.0546 mm. MS27642G does not define the word, and
MIL-B-7949 is in neither inbox. The lesson says so and offers it to Jeff as "a
reading". Nothing schedules it, so it is filed here.

**Nothing folds the band today.** The row is a composed gap (`no_callout_text`:
a ruled band has no callout to read a kind from). It matters the day that row
derives. It adds three bands into one, so an RSS of the study would also treat
them as one.

**Options:**

1. Fetch MIL-B-7949 (it is public, like MS27642G), read its definition of
   eccentricity, and re-derive the band from it. **Recommended**, and it is an
   agent's job, given the same leave Jeff gave for MS27642G.
2. Keep the larger reading as the conservative one and say so on the edge.

Stake: up to 0.036 mm on one radial row of the outboard support.
