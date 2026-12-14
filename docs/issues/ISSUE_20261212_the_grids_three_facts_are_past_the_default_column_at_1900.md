---
type: feature
priority: med
status: deferred
area: viewer/grid
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261211_the_grid_is_the_checklist.md
class: viewer_narrow_window
defer_until: 2026-12-28
---

# The grid's three hit-list facts are past the default side column at 1900 and 1366

`the_grid_is_the_checklist` (2026-12-11) put Jeff's three facts (where a value
comes from in 2D, a feature's bound surface, who verified it) in the grid,
seated right after ELEMENT. The side column's default width is
`max(560, window - 1260)` (`topology_app.js`, `applyPaneWidth`,
`MIDDLE_KEEPS`/`PANE_DEFAULT_MIN`): 640 px at 1900 wide, 560 px at 1366. The
grid's PART + DESCRIPTION + # + ELEMENT are 586 px, so with no width dragged
the 2D word is half on screen and 3D and VERIFIED need a sideways scroll. A
width the reader drags is remembered, and the walk's shots
(`docs/sessions/lessons/shots/the_grid_is_the_checklist/00_*` against `01_*`)
show both.

The same short window is the other half: with the Preview at its default 40 %
the grid shows ~12 rows at 1900 x 1150, so a checker of 263 rows leans on the
count filters.

Options for a strategy session:

1. A wider default column on a model with a hit-list (MIDDLE_KEEPS less there),
   taking width from the map.
2. Narrower identity columns by default (DESCRIPTION 140 → ~90, its words on
   hover), so the three facts fit 640.
3. Leave it to the remembered drag.

Recommendation: 2, then 1 if 2 is not enough at 1366. Both change a layout
rule other pages share, which is why this is not decided in the handoff.

## 2026-12-14 triage sweep

Med beyond budget, deferred to 2026-12-28: its rows are owned by the_page_says_it_in_the_readers_words, force-completed unmerged on 12-13; its rework is batch 4's first item, for the strategy session after Jeff answers. Jeff's live test (batch 4 issue, item 5) asks him about these columns.
