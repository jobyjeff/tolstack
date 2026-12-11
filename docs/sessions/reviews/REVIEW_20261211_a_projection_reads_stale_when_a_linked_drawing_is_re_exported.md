---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_a_projection_reads_stale_when_a_linked_drawing_is_re_exported.md
reviewer: agent
date: 2026-12-11
verdict: APPROVE
blockers: 0
---

# Review — a_projection_reads_stale_when_a_linked_drawing_is_re_exported

Merged `handoff/<slug>` into `review/<slug>` (not previously contained in integration).

## Verified
- Diff read in full: `projection_provenance.callout_inputs` (cited ids found by text, only the index files holding them hashed, every link event hashed), the three builders pass it, `projection_freshness.cjs` question 5 re-hashes and names the moved drawing/event, `--callout-index` override, `READ_INPUTS` row + ARCHITECTURE paragraph. Old stamps without the key read as before.
- Pre-merge subset: `test_callout_inputs_stamp`, `test_projection_provenance`, `test_projection_freshness`, architecture inventory: 57 passed. The tests cover cited/uncited export, added/changed/removed event, gone file, the pointed-at-copy check and the real simulated export.
- Post-merge default tier (worktree): 3265 passed, 24 skipped, 2 failed — only the two worktree-only JS-suite wrappers (no `data/projections/` here), as designed. 19m40 wall: over the 10-min budget, box shared; the open over-budget issue already carries the author's measurement.
- `node apps/annotate/run_tests.cjs --repo main`: 343/343. `node apps/viewer/run_tests.cjs --repo main`: 540/541, the `[real]` tier SKIPPED (loud) because main's projection predates this tree — the expected effect of any builder edit. **The `[real]` pairing against a root built from this branch was NOT run**; rebuilding shared projections from a worktree is forbidden, so it belongs to the operator's post-batch rebuild.
- Witness gate (`--changed-since integration`, `--repo main`): one NOT WITNESSED, `the-projection-this-tier-reads-was-built-from-this` "tier was red before the mutation" — the same unpaired-root artifact (main projection vs. this tree), not a decay this diff caused. Browser tier not run (diff touches no `apps/`; only the freshness script the tier shares).

## Findings
- **Should-fix (filed, not a blocker):** the stale banner and handoff deliverable 3 (sheet/study header naming the export) were not delivered; both need `apps/`, which the handoff fenced out, so the handoff contradicted itself. The author filed `ISSUE_20261211_the_page_cannot_say_a_linked_drawing_was_re_exported.md` and corrected the old issue (gap 3 closed, 1 and 2 stand). The DoD screenshots of a stale banner therefore do not exist. Accepted because the issue owns it.
- Nit: stamp discovers cited ids by regex over text, so an id appearing in a non-`element_id` position isn't hashed — acceptable, documented.
