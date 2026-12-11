---
type: chore
priority: low
status: open
area: viewer crops / vocabulary
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261210_a_feature_shows_its_own_citation_or_none.md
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
