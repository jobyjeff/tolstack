---
type: feature
priority: med
status: deferred
area: viewer/banner
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261211_a_projection_reads_stale_when_a_linked_drawing_is_re_exported.md
class: unsurfaced_or_buried_signal
defer_until: 2026-12-28
---

# The page cannot say a linked drawing was re-exported, and does not name the export a value was read at

`a_projection_reads_stale_when_a_linked_drawing_is_re_exported` made the stamp
carry content hashes of the callout-index files a model cites and of
`data/inbox/callout-links/`, and `scripts/projection_freshness.cjs` re-hashes them
(question 5), so the `[real]` tiers and the pytest readers now see a projection built
before a new export as stale, by drawing name. Two things the handoff asked for
need `apps/`, which it fenced out:

1. **The viewer banner.** `VA.provenanceAlarms` (`apps/viewer/viewer.js`) reads only
   the two stamps' own facts (different trees, behind trunk, dirty); the page
   cannot hash a gitignored file, and the served mount's `/rebuild/status`
   is drawing-checker's. So "Data is older than the latest code — needs a rebuild"
   does not fire for a moved index. Options: the rebuild endpoint reports
   `projection_freshness.cjs`'s verdict and the banner shows it; or the page
   fetches the index's `generated_at` and compares with the stamp's
   `callout_inputs`. Recommendation: the endpoint, since the check already exists.
2. **The export a value was read at.** The one-page sheet and the study header do
   not name the run each linked value was read at. The projection carries it
   (`callout_links.values[*].callout.run_id`, `version`, `revision`); the date is not
   in the index's `seen` block, only in the run id's prefix and the file's
   `generated_at`.

Neither changes a reading rule.

## 2026-12-14 triage sweep

Med beyond budget, deferred to 2026-12-28: this is the plan's A8, whose trigger waits in drawing-checker; batch 4 and the strategy session own it.
