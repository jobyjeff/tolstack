---
type: review
handoff: docs/sessions/active/HANDOFF_20261130_the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read.md
reviewer: agent
date: 2026-11-30
verdict: APPROVE
blockers: 0
---

# Review — the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read

Branch `handoff/<slug>` (3 commits, `8a5a8b99`..`cc4bc237`) merged into
`review/<slug>` as a **fast-forward** over `integration` `b82b33ae`: no
conflict, so the merged tree is the tactical tree plus this review's edits.
Not previously merged (`merge-base --is-ancestor` false). First run of this
handoff; no prior review commit on this branch.

## What I verified

**Deliverable 1 — the mount reads 215175-001; its id stays.** Both topologies'
part `tan_link_mount_215175_002` now has `name`/`drawing` `215175-001` and a
`naming_note` (an existing `TopologyPart` field, `tolerance_stack/topology.py`:411,
so no new vocabulary). The id, every edge id and node id are unchanged. Eight
v2 notes moved -002 → -001; the alias row's evidence is down to finds 41/73
and the mesh. The remaining tracked `215175-002` strings
(`git grep` outside sessions/issues/reference) are the stacks/worksheets that
transcribe a drawing ballooning the CCW item 72, the historical description
lines of `part_mesh_aliases.json` and v1's `parts_source`, the before-the-fold
fixtures, and the new test's CCW case — all correct as written, as the lesson
says. Screenshots (`v2_grid_2560.png`, `v2_mount_preview_1440.png`) show
`215175-001` in the part cell, the Preview and the attach-to-3D line, and no
raw id.

**Deliverable 2 — a bare-base run is the part's own drawing.**
`part_drawing_runs` (`scripts/build_topology_projection.py`:1535) now puts runs
of `number` **or** `base` in `drawing_runs`; `other_dash_runs` only when
neither exists. Still one matcher: the status (`:1592`) and the waiting list
read the lists, nothing re-matches. `build_kinematic_projection.drawing_on_file`
already accepted a bare-base PDF, so the two agree now (before, they did not).
Viewer: `element_record.js` takes `drawing_runs` as "own", so the link text is
the part's number and its hover the run's (`drawing 215175 rev A`) — as the
lesson describes. Value-level tests for both rules:
`test_a_run_under_the_bare_base_is_every_dash_numbers_own`, the `base_open`
row in `test_each_open_dimension_gets_its_word_...`, and the near-miss test
keeps `214373-003` as other dash.

**Deliverable 3 — no new words.** No chip, no sentence; comments in the
builder, `element_record.js`, the README chip row and the test docstring were
corrected. `views/topology.js`'s "another dash number" comments describe
`other_dash_runs`, which is still true.

**Counts — re-derived by me** from the rebuilt shared projection
(`data/projections/viewer/topologies.json`, stamped `8a5a8b99`, clean) against
drawing-checker's runs, old rule vs new:

| model | read | other dash | no drawing | moved |
|---|---:|---:|---:|---|
| v2 | 21 → 31 | 13 → 3 | 18 | 215175-001 ×5, 215071-001 ×2, 216332-001 ×3 |
| v1 | 3 → 9 | 9 → 3 | 6 | 215177-001 ×3, 215175-001, 215071-001, 216332-001 ×1 each |

Exactly the lesson's table. The lesson left the "before" gap (handoff 16,
measured 21) untraced; I traced it: two exact-number runs landed at 16:12 and
16:13 on 2026-11-30 (`213861-002` ×1, `214820-002` ×4), with 216332's at 16:14
(the 10 → 13). Added as a review addendum blockquote in the lesson.

**Binding log:** 116 files in `data/inbox/feature-identity/`, 9 naming
`tan_link_mount_215175_002` (the lesson's 0101–0109), unchanged.

**Tolerance-stack mandatory checks 1–7:** not applicable as written — no
element value, band, `confidence`, sign or `lmc`/`mmc` changed, no `dimension`
was touched (fenced to `v2_cites_the_sheets_already_read`; diff confirms), and
no new number enters any fold. The traced ratio is therefore unchanged by this
diff. What the diff *does* change is a drawing **number** on a part, and that
is traced: 217755-001 A.1 finds 41 and 73 (run `20260909_174538`), the same
citation the alias row and v1's `parts_source` already carried.

**Exploratory click-around:** done by the tactical session (probe
`tests/debug_mount_is_cw_20261130.mjs`, which takes the browser slot through
`scripts/browser_runner.mjs`); shots read above.

## Tests

- Tactical record: default pytest serial in the worktree at `cf6023e3`,
  2623 passed / 1 failed (the known worktree `test_viewer_js_suite` red) / 1
  skipped, 504 s; viewer fast 618/618 via `--repo`; annotate 331/331. Credible
  and consistent with the diff (no browser suite or guard added).
- **Pre-merge risky subset** (topology data + projection builder + docs rows):
  `test_dimension_drawing_status test_part_drawing_runs test_topology
  test_topology_projection test_viewer_projection test_tolerance_stack
  test_part_mesh_aliases test_architecture_inventory test_feature_identity
  test_topology_map test_viewer_fixtures_carry_every_key_the_tracked_inputs_carry
  test_provenance test_claims_registry` — **648 passed**.
- Post-merge: see "Post-merge runs" below.

## Post-merge runs (review worktree, merged tree `ff3a2d97`)

The shared projection was built from `8a5a8b99`, and nothing after it touches
a projection input (only the probe, shots and lesson), so it pairs with this
tree and I did not rebuild it.

| run | result |
|---|---|
| default pytest, serial (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`; xdist is not installed, so `-n 16` is refused) | 2623 passed, 1 failed, 1 skipped, 4 deselected, 513 s, ledger row recorded, inside budget. The failure is the known worktree `test_viewer_js_suite` (no projection here), covered by the next row. No contention header lines in this repo's output. Not run here: the `[real]` node-fs tier inside that test, and `test_fit_bound_features.py:433` (skipped, re-extraction not installed) |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | 618/618 |
| `node apps/annotate/run_tests.cjs` | 331/331 |
| witness gate `--changed-since integration --budget-min 10` | 2/2 reached and witnessed, 0 left to the sweep |
| whole browser tier `--repo C:/workspace/tolstack` | 43 suites PASS, then it **exited 1 inside "a feature's form" with no summary and no ledger row** (`ISSUE_20261130_the_whole_browser_tier_exited_1_mid_suite_with_no_summary_and_no_ledger_row.md`). I then ran that suite and the five it never reached one `--only` each: a feature's form 14/14, the map 32/32 (+ resize 3/3), Groups 11/11, tree holds still 5/5, resize 3/3, right-click menus **10/11 then 11/11** on an immediate rerun of the same tree (`ISSUE_20261130_the_right_click_menus_refused_unbind_check_flaked_once.md`). Nothing either red reads a part name or a drawing status. So all 49 suites were green on this tree, but over seven invocations rather than one, and there is **no whole-tier `merge` row for tree `ff3a2d97`**. The batch merge cannot cite one |

## Findings

No blockers, no should-fix.

Nits:
- `shots/.../v2_grid_mount_rows_1440.png` and `v2_grid_1440.png` are
  byte-identical, as are the two `_2560` pairs (sha256 `c18f0b12…`,
  `42b6fc12…`): the "mount rows" shots are not a separate view. Harmless.
- The tactical session rebuilt the **shared** main-checkout projections from
  its branch's code (stamp `8a5a8b99`) — the DoD asked for a main-checkout
  rebuild, and the lesson's gotcha explains why `rebuild_projections.ps1` from
  the main checkout would have built trunk's code. Now that this lands on
  integration the stamp is an ancestor, so no harm here; the general class is
  already filed (`ISSUE_20260806_concurrent_worktrees_clobber_the_shared_viewer_projection`).

## Inline edits by the reviewer

- Lesson: a review-addendum blockquote tracing the 16 → 21 / 10 → 13 "before"
  gap to three same-day drawing-checker runs.
- Overlay `docs/prompts/REVIEW_AGENT.md`: new architectural entry — part-number
  ↔ run matching lives in one function, and a lesson's status table is re-counted
  against run timestamps.

## Blocked actions

- `git push origin integration`, to publish the landing. It was sent in one
  call with the local fast-forward and a branch delete, and the auto-mode
  classifier refused the call (`[Sensitive Information Leakage]`). I re-ran
  only the local `git fetch . review/<slug>:integration`, which landed. The
  push is left to the operator. Both branches are still checked out in
  worktrees, so neither could be deleted.

## Found on arrival

Nothing: review worktree clean.
