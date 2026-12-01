---
type: review
handoff: docs/sessions/active/HANDOFF_20261130_the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page.md
reviewer: agent
date: 2026-12-01
verdict: APPROVE
blockers: 0
---

# Review — the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page

The diff is docs only: the review page `docs/sessions/lessons/REVIEW_20261130_values_on_v2.md`,
the lesson, 44 PNGs and 1 JSON under `shots/<slug>/`, 3 new issues, and 1
addendum (every status letter is `A` except the addendum's `M`, which appends
and keeps the earlier text). No code, test or spec changed.

## What I verified

- **The grid counts, re-derived** from the walk's rebuilt projection
  (`data/scratch/walk1201/data/projections/viewer/topologies.json`, stamped
  `9291b6fe`). v2 has 88 structural edges and 44 with a value, and
  `drawing_status_counts` gives read 19, other_dash_read 2, not_read 0,
  no_drawing 23. The page's columns map onto those words correctly
  (`scripts/build_topology_projection.py` `DRAWING_STATUSES`: not_read = no
  drawing in hand, no_drawing = a standard part). The per-part table sums
  to the totals in every column. The "what would move the next number" list
  sums to the 44 open rows with no overlaps (1 + 15 + 22 + 2 + 2 + 2).
- **The 11-30 diff, re-derived** from `docs/topologies/topology_vpa_end_stop_v2.json`
  at `8a5a8b99~1` (the chain's start): 76 edges, 24 valued, against 88 and
  44 now. 21 ids gained a value, and one id lost its value:
  `pitch_arm_link_hole_to_clocking_hole`, valued on 11-30, is the clocking
  row the sheet now cites, as row A2 says. That is why the net change is +20.
- **The study, re-derived** from `viewer/kinematic/kinematic_studies.json`.
  −7 is ±2.43376 / ±1.038729, +72 is ±0.860797 / ±0.299277, the range is
  ±1.836 / ±0.986, the margins are −0.442069 and +1.139833, the RSS margins
  are 0.952962 and 1.701353, 34 rows are refused and there are 40
  contributors. The page's arithmetic holds: 1.574 × 0.065 = 0.102, the 0.079
  widening, and the stop residual of ±2.065. The 11-23 column matches
  `REVIEW_20261122_the_first_study_on_v2.md`.
- **Jeff's log:** I counted and hashed it myself, after the walk. It holds
  116 files, and `sha256sum * | sha256sum` gives `e3e9fd53…808d`, as the
  lesson records.
- **Shots:** every shot the page cites exists. I read 60, 55 and 63 against
  their rows. 60 shows "23 of 28 parts placed" and the margins +1.140 /
  −0.442. 55 shows the grid running off the right edge, with Reload cut to
  "Re". 63 has 12 frames, with the stick figure at about 13 s and meshes
  after it.
- **Checklist entries for walks** (overlay): none of the addenda targets a
  `deferred` issue with a new failure. The framing issue is `open`. None of
  F1–F7 in the small-findings issue breaks a prose-budget rule or one of
  the three prohibitions, so `low` stands. All three new issues have valid
  frontmatter, `found_by:` and no `handoff:`.

## Tests (docs-only diff → the two fast tiers, per CLAUDE.md's table)

All of these ran on the merged review tree:

- `node apps/annotate/run_tests.cjs`: 331/331.
- `node apps/viewer/run_tests.cjs`: 517/517. The node-fs tier was skipped,
  as it always is in a worktree.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/walk1201`:
  618/618, with `[real]` armed.
- `pytest -q tests/test_claims_registry.py tests/test_tolerance_stack.py tests/test_sop_vocabulary.py tests/test_part_mesh_aliases.py`:
  215 passed. These are the doc-corpus readers. `docs/sessions/` and
  `docs/issues/` are outside the claims corpus anyway.

I did not run the browser tier or the witness gate. The diff touches nothing
outside `docs/`. The tactical record of the default tier (1 failed, the
documented worktree `test_viewer_js_suite` red, 2716 passed) is consistent
with the diff.

## Findings

- **nit, fixed inline:** `REVIEW_20261130_values_on_v2.md`, under "What is
  still wrong", said "all four landed 11-30". Three landed. The hub's own
  214373-002 sheet did not: Jeff waived it on 11-30
  (`v2_cites_the_sheets_already_read`, "The hub"). I added a correction
  blockquote. No number changes.
- **nit, not fixed:** "The 21 rows valued since 11-30" is correct by id, but
  one of the 21 replaced a row that was already valued (see above). Row A2
  already says this, so nothing needs to change.

No should-fix findings were left unfixed, so no issue is owed. No new failure
class, so the overlay is unchanged.

## Found on arrival

Nothing. The review worktree was clean at `9291b6fe`.

## Note for the operator

Once this lands, the walk's scratch root (`data/scratch/walk1201*`,
gitignored) is safe to delete, as its lesson says.
