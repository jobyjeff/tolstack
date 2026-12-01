---
type: feature
priority: med
status: deferred
area: apps/viewer
reporter: agent
audience: strategy
needs: agent
resolution: triage 2026-10-30: brief BRIEF_20260911_viewer_3d_and_card_content_reach consumed 2026-10-29 without curing this (the element record's edge carries one crop by edge.crop_key; no second-side citation slot is authored or cropped, and a node's sides show only each part's first-row picture); reopened for re-triage; triage 2026-10-30: med beyond the per-repo budget, deferred 14 days to a date | woke 2026-11-15 -- date trigger passed; re-triage | re-deferred 2026-11-15 (triage) -- med beyond budget (tolstack's 3 went to two highs and the fits.json rail) | woke 2026-12-01: still live (an edge record carries one crop; node sides show only a first-row thumb); med beyond budget (3/3), deferred 14 days
class: citation_authoring_gap
defer_until: 2026-12-15
found_by: dispatch/docs/sessions/lessons/LESSONS_20261201_triage_sweep.md
---

# Second-side crops: the edge hover card renders a LIST, but the crop index only ever holds one side

The `viewer_hover_cards_and_deep_links` brief: *"an interface's two half-sides
are usually different parts/drawings BY DEFINITION, so an edge hover should
eventually show BOTH sides' crops — ship both where both exist, one where one
exists, nothing invented where none."*

The card side of that landed: `VA.edgeCard`'s `crops` field is a list, and
`views/cards.js` renders every entry in it, so the viewer needs **no shape
change** when a second side arrives. But no second side can arrive from
today's data: `crops.json` records **one crop per citation**, and an edge
carries **one** citation (its own dimension's `source_ref`). The mating part's
own callout for the same interface is a *different* citation on a *different*
drawing, and nothing in the schema authors it — neither the stack element nor
the topology edge has a "the other side's source_ref" slot, and the nodes'
`source_ref`s (which do exist, per interface) are never cropped by
`build_viewer_crops.py`.

So "both sides" needs an upstream decision before it needs viewer work:

- **Where is the second side authored?** A second citation slot on an edge /
  stack element, or crops of the two NODE citations an edge spans (`from`/`to`
  interfaces already carry `source_ref`), or something else.
- Then `build_viewer_crops.py` grows a space (or entries) for it, and
  `VA.edgeCard` appends the second entry to the list it already renders.

Until then every edge card shows one crop where one exists — correct per the
brief ("one where one exists"), recorded here so the gap keeps an owner.
