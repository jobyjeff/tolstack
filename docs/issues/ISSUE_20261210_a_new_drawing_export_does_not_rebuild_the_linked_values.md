---
type: feature
priority: med
status: resolved
area: callout-links/projections
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md
handoff: docs/sessions/active/HANDOFF_20261211_a_projection_reads_stale_when_a_linked_drawing_is_re_exported.md
resolution: handoff completed 2026-12-11 -- closed automatically by dispatch when handoff `a_projection_reads_stale_when_a_linked_drawing_is_re_exported` moved to completed/; not independently verified.
---

# A new drawing export does not rebuild the linked values by itself

Acceptance line A8 wants "a new export of a linked drawing dropped in the inbox
changes the linked values and shows what changed". The slice built the second
half: when the projections build, `callout_links.resolve` reads each linked value
at the newest export and the page lists every change, old and new (proved on a
copy of the index, `tests/debug_simulate_callout_export_20261210.py`, and by
`tests/test_callout_links.py::test_a_new_export_changes_the_model_and_lists_what_changed`).

What is not built is the trigger. Three gaps, in order:

1. drawing-checker's `scripts/callout_identity.py build` runs only by hand
   (drawing-checker's own `ISSUE_20261210_callout_identity_build_runs_only_by_hand.md`),
   so a new export is not in the index until somebody runs it.
2. Nothing here rebuilds the topology, kinematic and crop projections when the
   index changes. `scripts/rebuild_projections.ps1` does when it is run.
3. `scripts/projection_provenance.py`'s freshness stamp does not count
   drawing-checker's index or `data/inbox/callout-links/` as inputs, so a
   projection built before a new export, or before a link event, does not read
   stale on the page.

Ask (strategy): decide where the trigger lives (drawing-checker's eager pass
calling tolstack's rebuild, or a watch here), and whether the freshness stamp
should hash the index files for the linked drawings.

## 2026-12-11 — gap 3 closed in the check, gaps 1 and 2 stand

Gap 3 (`a_projection_reads_stale_when_a_linked_drawing_is_re_exported`): the stamp now
carries `callout_inputs` (content hashes of the index files that hold a callout the
model cites, and of every link event) and `scripts/projection_freshness.cjs` reports
a moved one by drawing name, so a projection built before a new export or a link
event reads stale to the tiers. The viewer's own banner still cannot see it
(`ISSUE_20261211_the_page_cannot_say_a_linked_drawing_was_re_exported.md`).
Gap 1 (drawing-checker's `callout_identity.py build` runs only by hand) and gap 2
(nothing rebuilds the projections when the index changes) stand. The strategy
question stands as asked: where the trigger lives — drawing-checker's eager pass
calling tolstack's rebuild, or a watch here. Only the second half of the old ask
("whether the stamp should hash the index files") is answered: yes, the cited
drawings' files only.
