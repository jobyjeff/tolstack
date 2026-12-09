---
type: chore
priority: med
status: resolved
resolution: both arrived 2026-12-09 -- 212475-003-B.pdf in drawing-checker's inbox (Jeff), and MS27642G.pdf in tolstack's specs inbox (the bearing meets MS27642-52G by Jeff's ruling; the strategy session fetched the public sheet with his leave). Reading them is the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps.
area: topology/v2 hub chain
reporter: agent
ask: Put the MS27642 sheet (the KP52BFS428 bearing meets MS27642-52G) in tolstack's specs inbox, or say an agent may fetch the public copy
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
todo: 20261204T145006_hexzpx
---

# The blade bearings' sheets are in neither inbox

The hub's chain from blade 1's bearing bores to the tangential link mount is
authored in `topology_vpa_end_stop_v2.json` (2026-12-03). The hub's side is
cited off 212966-006. Two links of each bearing wait on a sheet nobody has
exported:

| part | 214373-003 find | what is missing | edges and ends it closes |
|---|---|---|---|
| KP52BFS428, "BALL BEARING, SINGLE ROW", the blade's outboard bearing | 1 | the maker's datasheet: bore, outside diameter, their bands, radial runout, internal clearance | `blade_outboard_bearing_od` and `blade_outboard_bearing_bore` (`size_gap`), `blade_outboard_bearing_od_to_bore` (open) |
| 212475-003, "OUTER RACE, INBOARD BEARING, BLADE, PROPELLER" | 2 | its drawing | `blade_inboard_bearing_outer_race_od` (`size_gap`), `blade_inboard_bearing_outer_race_od_to_raceway` (open) |

Neither is in `C:\workspace\drawing-checker\data\inbox\drawings\` nor in
`C:\workspace\tolstack\data\inbox\specs\`.

## Why the datasheet matters beyond the numbers

214373-003 A.1's parts list (the PRELIM 2026-NOV-18_2 export) describes find
1 as "2-5/16" BORE, 3-1/16" OD" (Ø 58.74 by Ø 77.79). Everything else says
3-1/4" by 4-3/16":

- the outboard fitting's seat, 213399-016 Ø 82.515 ±0.010, which turns in the bore;
- the hub's bore, 212966-006 Ø 106.310 0.000/-0.025 (datum E), which the outer ring is shrunk into;
- the hub assembly's mesh: inner ring bore Ø 82.55, outer ring Ø 106.36, 46 balls of Ø 6.350.

So either the nomenclature is wrong or the part number is. The datasheet for
the part actually fitted settles both.

## Also worth having, not blocking

The model's hub is 214373-002 (216231 B.1's find 1). Only 214373-003's
PRELIM sheets are in hand, and the hub detail is read off 212966-006, another
dash than the 212966-007 that 214373-003 lists (Jeff, 2026-11-30: read the hub
off the sheets that exist for this baseline).

> **2026-12-09 (strategy session).** 212475-003 arrived
> (`C:\workspace\drawing-checker\data\inbox\drawings\212475-003-B.pdf`).
> For the bearing, Jeff: "RBC KP52BFS428 meets MS27642-52G, we use it because
> it also ensures that it uses Type 1 (lithium soap) MIL-G-23827 grease, which
> is compatible with AMS3058 used throughout the propeller. A datasheet for
> MS27642-52 or MS27642-52G should be dimensionally identical (the grease is
> the only difference)." So the MS27642 sheet's -52 row is the citation for
> its dimensions, on his ruling. MS27642G (20 Jan 1998, superseded by SAE
> AS27642, calls up MIL-B-7949) is public; it is not in the specs inbox yet.
> What is still asked of Jeff is that sheet, or his leave to fetch it. The
> handoff `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`
> carries this.
>
> **Later the same day.** Jeff gave leave; the sheet is at
> `C:\workspace\tolstack\data\inbox\specs\MS27642G.pdf` (sha256
> `9b86fd814ab7e15ee62dac059cbcca7e1a4754c500ebc05a2cd7e2822cfc6ff5`). Its
> Table I has the -52 row and its Table II the eccentricities, so nothing
> about this bearing waits on MIL-B-7949.
