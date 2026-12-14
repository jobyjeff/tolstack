# Lessons — a_projection_reads_stale_when_a_linked_drawing_is_re_exported (2026-12-11)

## What the handoff assumed that the code did not have

The handoff said the page's "data is older than the code" banner already fires for a
moved topology file or binding log. It does not: `VA.provenanceAlarms` reads only the
two stamps' own facts (different trees, behind trunk, dirty). The check that asks
whether *inputs* moved is `scripts/projection_freshness.cjs`, which the tiers and the
pytest readers use, and it asks git, so it never saw a gitignored file. The change is
therefore in the stamp and that check; the banner is unchanged and cannot hash a file
(`docs/issues/ISSUE_20261211_the_page_cannot_say_a_linked_drawing_was_re_exported.md`).
No stale-banner screenshot exists for that reason. Deliverable 3 (the sheet and study
header naming the export) is `apps/` work and was fenced out; same issue.

## The inputs now hashed

The stamp carries `callout_inputs`: `index_files` (sha256 of each drawing-checker
callout-index file holding a callout the model cites by `element_id` — found by
text search for the ids, not by parsing), and `events` (sha256 of every file in
`data/inbox/callout-links/`). Written by the topology, kinematic and crop builders.
`inbox/callout-links` is also a `READ_INPUTS` row. The check re-hashes them and names
the drawing container or event file that moved.

## The stale/fresh pair (scratch root, committed tree)

Topology build into a scratch data root against the real index: check **fresh**
(`topologies.json @ f2560d8e534f`). Same projection, check pointed at the
simulated-export copy (`--callout-index <copy>`): **stale**, naming
`dc_20260814T010536_14dd9d`. Rebuilt with `--callout-index <copy>`, check against the
copy: **fresh**. The hash covers one index file for the model's cited drawings.

## Cost if the index grew

Building the stamp reads every `*.json` in the index once (63 files, 2.0 MB today)
as text to find the cited ids, and hashes only the cited drawings' files (1 today)
plus one hash per link event (14 in the scratch copy). The check reads only the
recorded files, not the whole index. Linear in the index's bytes at build time.

## Sites

Reaches: topology, kinematic and crop stamps; `projection_freshness.cjs` (so the
viewer/annotate `[real]` tiers and the pytest readers). Not reached: `results.json`
and the spec-library / feature-identity stamps (they read no callout). An old stamp
with no `callout_inputs` reads exactly as before, so the main checkout's existing
projection does not go stale for this change; the next rebuild writes the key. A
link event or index file that appears for a drawing the model did not cite at build
time is not seen by the index half (a newly cited drawing is a topology-file edit,
which git already sees); the events half sees any new event.

## Not run, and why

- The viewer `[real]` pairing against a root built from this branch: not built. Any
  edit to a builder makes the main checkout's projection read stale against this
  branch (loud, not green: `SKIP node-fs tier`); rebuilding the shared projection
  from a worktree is forbidden. Review runs it after the merge, rebuilt in main.
- Browser tier and witness gate: the review's. No guard was added or changed in a
  harness file; `--unenrolled` lists only the pre-existing browser skips.
- Default tier in this worktree: 3265 passed, 24 skipped, 2 failed — the two the
  worktree always fails (`test_viewer_js_suite`, `test_annotate_js_suite`: no
  `data/projections/` here). 635.7 s: **over the 600 s budget by 36 s**
  (recorded; the open `suite_over_budget` issue, if any, takes this as a
  measurement — the box was running other agents).

## Decision not in the handoff

The check takes `--callout-index <dir>` to hash the recorded files in another
directory. It is what makes "point the stamp at the simulated copy" a one-line
question rather than a rebuild.
