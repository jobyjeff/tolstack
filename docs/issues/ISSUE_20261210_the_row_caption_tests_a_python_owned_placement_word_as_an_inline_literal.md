---
type: chore
priority: low
status: deferred
area: viewer crops / vocabulary
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261210_a_feature_shows_its_own_citation_or_none.md
class: test_restates_a_python_word
defer_until: 2027-01-10
resolution: deferred 2026-12-11 (triage): low by default
---

# The row caption tests a Python-owned placement word as an inline literal

`VA.cropRowCaption` (`apps/viewer/views/crop.js`) decides whether to print
`row lit: …` with `entry.located_by !== "declared_region"`. `declared_region`
is one of `scripts/build_viewer_crops.py`'s `located_by` words, generated into
`apps/viewer/vocab.gen.js` as `CROP_PLACEMENTS` and read by the viewer as the
table `VA.CROP_PLACEMENTS`. If Python renames the word, the generated table
follows and the app's load-time key check passes, but this literal stops
matching and the caption disappears with nothing red. The inline-literal scan
does not see this shape (the fast tier was green with it).

Smallest fix: name the word once from the generated list (for example a
`VA.CROP_PLACEMENT_DECLARED_REGION` checked against `VOCAB` at load), and
compare against that. The same handoff's `standsOnBlock` in
`apps/viewer/views/topology.js` tests `item.kind === "nothing"` where
`VA.STANDS_ON_KINDS[3]` is the constant; that one is JS-owned and only
cosmetic, but fixing both together costs nothing.

Found in review of `a_feature_shows_its_own_citation_or_none` (2026-12-10).

## Also: `citationOwner` is a third drawing matcher

`apps/viewer/element_record.js` `citationOwner` picks the side a node's size
belongs to by `document.indexOf(side.runs.number) === 0`. That is a prefix test,
the shape the review overlay's architectural entry "A part number matched to a
drawing by a second rule" asks to agree with `part_drawing_runs` and
`drawing_on_file`. It reads `runs.number` from the one place, so a bare-base run
matches every dash, which is consistent. But it is still text against text, and
no live two-part node has a size to exercise it. Whoever fixes the literal above
should make it compare against what the projection already resolved (the
part's `runs` or its rows' `references`) rather than a prefix.
