---
type: chore
priority: low
status: resolved
area: topology/v2 hub chain
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261209_the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps.md
class: ruled_band_reading
resolution: burndown 2026-12-11 (strategy): batch 2's `four_open_rows_close_on_what_is_already_in_hand`, deliverable 1, re-reads MIL-B-7949E 4.5.2 and re-derives the band. No ask to Jeff. -- handoff completed 2026-12-11 -- closed automatically by dispatch when handoff `four_open_rows_close_on_what_is_already_in_hand` moved to completed/; not independently verified.
handoff: docs/sessions/HANDOFF_20261211_four_open_rows_close_on_what_is_already_in_hand.md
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

## 2026-12-10: the sheet is in (strategy session, with Jeff's leave: "yes fetch it")

- `C:\workspace\tolstack\data\inbox\specs\MIL-B-7949E.pdf` (479,133 bytes, sha256 `7b4006a6ef2fbccadb13df588b81efcd1d0076fced14d1a3942644256df2176d`) and
  `MIL-B-7949E_AMENDMENT-1.pdf` (232,163 bytes, sha256 `b6e2499598dc0851c8f042182439302fcb29c1a18641ff08bde92a73c86be1d5`),
  from everyspec.com. Revision E is dated 9 April 1981, the amendment 2 July 1987; both were cancelled 23 July 1998 in favour of SAE AS7949.
- Paragraph 4.5.2 (page 5, read from the text layer, which has scanning errors): the radial eccentricity of the inner race
  "shall be measured by rotating the inner race, while preventing rotation of the outer race and measuring variation on a dial
  indicator placed radially against the outer race."
- The session's reading, not a ruling: eccentricity here is the variation an indicator shows over a turn, which is twice the
  offset between centres. Read the page itself (a render, not the text layer) and the amendment before changing the band; the
  handoff that changes it cites the paragraph.

## Addendum 2026-12-10 (the_whole_model_is_read_once_more_against_the_drawings)

**The bodies view of the same band.** `blade_outboard_bearing_od_to_bore`
folds the KP52BFS428's radial internal clearance (MS27642, .0003 to .0015 in)
into a structural band of a part in ground. The bearing is whole in `base`.

That puts a joint with running play *inside* a body. A worst-case sum does not
change. Any rule that treats a gap as play the mechanism can take up in one
direction will instead see this clearance as fixed geometry.

Whoever re-reads the band should consider splitting it in two:
- the eccentricity, as structural;
- the internal clearance, as a gap between the rings.

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f10_outboard_bearing_play.png`.

## Strategy disposition, 2026-12-11 (burndown #8)

Batch 2's `four_open_rows_close_on_what_is_already_in_hand`, deliverable 1, re-reads MIL-B-7949E 4.5.2 and re-derives the band. No ask to Jeff.
