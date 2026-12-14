---
type: feature
priority: med
status: resolved
area: callout-links
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md
handoff: docs/sessions/HANDOFF_20261211_four_more_drawings_are_linked_to_their_parsed_callouts.md
resolution: handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `four_more_drawings_are_linked_to_their_parsed_callouts` moved to completed/; not independently verified.
---

# Ninety drawing-cited values are still hand readings

The slice linked 212966-006's 13 values in v2 (`tolerance_stack/callout_links.py`,
`scripts/propose_callout_links.py`). Every other drawing-cited value in the two
models is a hand reading: 90 of 103 (plan of record line A4). The handoff fenced
every other drawing out ("the hit-list handoff corrects those"), so nothing owns
linking them once that handoff closes.

## What the same pass says about them (a dry run, 2026-12-10, a projection)

`propose` graded over every drawing-cited value of both models against
drawing-checker's real index, minus the hub:

| outcome | values | why |
|---|---:|---|
| sure on the evidence (would stand) | 29 | |
| needs a look (would wait on Jeff, or an agent's `look`) | 51 | parser names another view 38, box not where the citation read 16, form differs 14, value differs 4, no band parsed 4, rival 2 (a value can carry several) |
| no candidate | 10 | no parsed callout on the sheet has the value or sits in a cited box (213668-002 ×4, 214700-002 ×3, 214698-002 ×2, 214820-002 ×1) |

On the hub a look took about two minutes. Fifty-one looks is about 100 agent
minutes; the ten with no candidate need drawing-checker to read the frame or
the dimension first (its `fill`/eager pass), or a ruling that they stay hand
readings.

## Ask (strategy)

Stage the linking per drawing, best first (215735 9 sure / 7 looks, 215198
4 / 5, 214700-002 4 / 4 / 3 none, 214699-002 4 sure), each run as
`propose --drawing <n>` then `look` for the rest, and re-measure the share on a
direct link (the plan's number to watch). The four "value differs" rows are the
ones to read first: either the hand reading or the parse is wrong, and Jeff has
not ruled which wins.

## Addendum 2026-12-12 — the four drawings are linked

`four_more_drawings_are_linked_to_their_parsed_callouts` ran `propose` and `look`
on v2's values for 215735, 215198, 214700-002 and 214699-002. The counts above
were both models' and a day old; v2 alone, on 2026-12-12:

| drawing | sure on the evidence | linked after a look | left waiting | no candidate |
|---|---:|---:|---:|---:|
| 215735-A | 10 | 4 | 0 | 0 |
| 215198-A | 4 | 4 | 1 | 0 |
| 214700-002 | 6 | 2 | 1 | 1 |
| 214699-002 | 1 | 2 | 0 | 0 |
| **total** | **21** | **12** | **2** | **1** |

The two left waiting are not parse-against-hand disagreements: 215198's
79.00 ±0.10 is held by the model as 0 ±0.1 (no link reading takes a size's band
about zero, `ISSUE_20261212_a_size_read_as_a_deviation_about_zero_has_no_link_reading.md`),
and 214700-002's composite frame is parsed as a bare ⌖ with no zone. The one
with no candidate is the untoleranced 113.67. Both are listed in
`ISSUE_20261210_what_drawing_checkers_callout_index_lacks_for_linking.md`.

**Share on a direct link: 46 of 120** drawing-cited values (v2 46 of 100, v1 0
of 20). The model holds 120 now, not 107: the hit-list sessions added
citations. v1 was out of this handoff's scope. Its values on these four drawings
(215735 1 sure and 3 looks, 215198 1 look, 214700-002 2 looks and 2 none,
214699-002 2 sure) are still hand readings. So are the other drawings' values in
both models.
