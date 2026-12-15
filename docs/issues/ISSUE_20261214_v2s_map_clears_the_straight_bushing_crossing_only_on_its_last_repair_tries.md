---
type: chore
priority: low
status: open
area: viewer/map
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md
---

# v2's map clears the straight-bushing crossing only on its last repair tries, and the sheet has one line to spare

Two of the three reds fixed by `the_blade_chains_new_v2_rows_turn_three_real_checks_red`
are fixed with almost no slack. The next v2 edit of the same size is likely to
turn them red again.

**The map.** `pitch_link_bolt_in_straight_bushing` and
`pitch_link_straight_bushing_transition_fit` cross in `VA.mapLayout`'s first
pass on every placement tried, as they did before the blade chain. The repair
pass clears it only with 9 to 12 of its 12 tries (`VA.MAP.budget.repairs`).
Scored in node with the repairs varied: notes at 8, clean at 12. Any new
defect whose interface id sorts before `pitch_link_…` and costs a try leaves
the crossing on the map. The `[real]` map check then goes red. That is what
the blade chain's hub shoulder seat did.

One-cell moves and swaps of the six parts around the bushing (the 214820-002
bushing, the NAS6403U11D bolt, the straight bushing, the upper inner and outer
races, the NAS77A3 flanged bushing) found no placement that clears it in the
first pass.

Options:

1. Re-place the pitch link's row so the bolt reaches the bushing's side
   without crossing the fit's channel. A wider search than one cell, by a
   person or agent with the map open.
2. Order the repairs by cost rather than by id, so a cheap defect does not
   starve a dear one. This is a `map.js` change, with its own fixture.
3. Raise the budget. This costs layout time on v1's computed map, which spends
   the whole budget (see `map.js`'s memo comment).

Recommendation: 1, with 2 as the durable fix if it recurs.

**The sheet.** After the rulings moved into the side column, the v2 study's
sheet is 721 px of a 739 px printable height. That is about one line to spare.
The side column (the method's six exclusions plus the rulings) is now the
taller one. One more open row, or one more ruling, prints a second page.

A layout that fits more open rows is a design choice:

- the method's exclusions folded behind a hover;
- the largest-rows table's three-line stop headers shortened;
- the open list in three columns across the page.

Each changes what is printed, so it is listed here rather than chosen.
