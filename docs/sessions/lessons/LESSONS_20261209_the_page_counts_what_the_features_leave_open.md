# LESSONS 2026-12-09 — the_page_counts_what_the_features_leave_open

The v2 study's header said "incomplete · 26 refused" because it counted the
first cut's refusals (`stops[].rows[].display.refused`). On a study with a
`composed` block the page now counts the features' open rows, by who they
wait on, and every row's contribution is the features'. Viewer-only:
`apps/viewer/views/kinematic.js`, `views/topology.js` (cell text, the tick
link, titles), `topology.css`, the fast-tier tests, the README bullet.

## The reason-to-group table, as built

One table: the `group` column of `VA.KINEMATIC_COMPOSED_GAP_REASONS`. Its keys
are generated from Python (`COMPOSED_GAP_REASONS`), so a new reason with no
group throws when the app loads, and a fast-tier guard holds every group to
`VA.KINEMATIC_OPEN_GROUPS` (`tick` "your tick", `drawing` "a drawing",
`built` "being built"). The group words are the page's own (a JS-only frozen
table), since Python owns the reasons but not the reading of them.

| group | reasons |
|---|---|
| your tick | `no_frame`, `unframed_support`, `unframed_contact`, `no_joint_frame`, `no_link_end`, `other_occurrence` |
| a drawing | `no_value`, `no_callout_text`, `unread_callout`, `no_diameter`, `no_play` |
| being built | `no_rule`, `class_mismatch`, `no_footprint`, `no_length`, `no_pin`, `no_engagement`, `no_pattern_radius`, `no_ring_span`, `no_body`, `unresolved_loop`, `held_by_the_feature`, `second_pilot`, `faces_disagree`, `unreached`, `contact_no_closed_form`, `locates_no_joint` |

On today's projection both stops read **16 open: 5 your tick · 3 a drawing ·
8 being built · 1 chain**. The linkage header says 13 and the stop-position
header 3. Each sub-stack header counts its own rows, and the foot counts every
open row at the stop. The handoff's "16" in the header is the foot's figure
and the totals table's; a sub-stack header printing 16 over 13 rows would be
wrong.

## Reasons I could not place exactly

Filed as `docs/issues/ISSUE_20261209_two_open_reasons_say_who_they_wait_on_only_in_their_detail_prose.md`:

- `no_frame` covers both "the feature is not bound" (a tick) and "its part has
  no mesh of its own" (no tick is possible). The second is today's
  `tan_link_mount_screw_in_sealed_bushing`, which is grouped as **your tick**.
- `unframed_support`'s link opens the row's own edge. The surfaces that need
  the tick are on the other support, which the detail names only in prose.

The handoff's example zero words ("ruled zero, press fit, no play") have no
counterpart in the data. Every zero row today carries the qualifier `held`
(shown as "held by its fit"), or `first_order` at +72 on four rows off the
grid. A zero ruled by Jeff is not a separate qualifier, so the page cannot say
"ruled". A zero with no qualifier words reads "zero".

## Decisions not in the handoff

- **The strip shows the features' verdicts alone** on a composed study. The
  first cut's verdicts carried "incomplete — 26 rows could not name their
  numbers", which is exactly what deliverable 4 removes. The " · from the
  features" suffix went with them, since nothing is left to tell apart. The
  foot's verdict is the features' too. The first cut's band stays in the
  totals table ("first cut" column) and in each row's detail.
- **A value cell the first cut cannot fill reads "—"** on a composed study,
  for open rows as well, with the first cut's reason on hover. The
  contribution cell says what the row is. The sourcing mark (⚠) is the
  topology edge's own sourcing and is unchanged.
- **Off a stop** the figures are the first cut's at the pose, because the
  composed block is per stop. An open row still says who it waits on, and a
  fit's zero (`held`, marked `everyPose` in the qualifier table) still says
  so. The foot at a pose is the linkage alone, so it counts the linkage's
  open rows.
- The tick link is `topology.html?topology=<model>&edge=<edge>&pane=1`. On the
  merged page it opens the topology with the 3D pane in bind mode and the
  edge's two features marked in the tree (`shots/.../tick_link_lands.png`).
- A drawing is named from the first cut's own `gap` words for the edge (for
  example "NAS6304U10D's sheet gives a straightness per inch of length, a rate
  and not a band"), in the row's detail and on the cell's hover. That text is
  used only for the drawing group; for the other groups it is first-cut talk.
- Words in the contribution column are set in the body face and muted
  (`.tvcell--words`). The old italic-muted `.tvcell--features` styling is
  gone: on a composed study the whole column is the features', so marking
  some cells as "theirs" marked nothing.

## Gotchas

- An edit script written in a bash heredoc with a non-raw Python string turns
  `"\n"` in the JS into a real newline, which is a JS syntax error. Use raw
  strings (`r'''…'''`), or write the script with the Write tool (the memory
  note says the same).
- The fake DOM in `run_tests.cjs` does not support descendant selectors in
  `querySelector` (`".a b"` returns null). Use `all(el, "b")`.
- The walk driver `tests/debug_walk_merged_page_20261114.mjs` serves this
  tree's apps over any scratch root's data. A root that is only a copy of the
  main checkout's `data/projections/viewer` and `feature-identity`, plus a
  junction to `data/meshes`, was enough to look at a viewer-only change.

Shots: `docs/sessions/lessons/shots/the_page_counts_what_the_features_leave_open/`
(`before_*` is the page as found; `after_grid_top` and `after_results` show the
header, the first screen of rows and the totals; `open_tick_row`,
`open_drawing_row` and `open_being_built_row` show one open row of each group;
`zero_row` shows a row held at zero; `plus72_header_and_rows` and `pose_30`
show the other stop and a pose; `older_model_study` is v1's study, unchanged;
`tick_link_lands` is where the link goes).

## What was run, and where

All in this worktree. Its declared read-only inputs and the interpreter were
linked from the main checkout by `dispatch bridge-test-inputs` (7 linked), and
the projections were rebuilt into the worktree's own `data/` from this branch
(`scripts/rebuild_projections.ps1 -RepoRoot <worktree>`, exit 0, every stamp
`dirty=False`). Nothing was written to the main checkout's `data/` except a
scratch serving root under `data/scratch/`, which has since been removed.

- `node apps/viewer/run_tests.cjs`: **630/630**, `[real]` armed, nothing
  skipped. `node apps/annotate/run_tests.cjs`: **335/335**.
- `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`: **3148
  passed, 15 skipped, 4 deselected in 688 s** (690 s wall). That is over the
  10-minute budget, and the run was contended by the witness run below.
  Recorded on the ledger and appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  The run used `-q` without `-rs`, so the 15 skip reasons were not captured.
  The 12-08 candidate had 14.
- `node scripts/run_mutation_witness_tests.mjs` once, with `--only` for the
  three new specs and the one re-pointed spec: **4/4 witnessed** (2m38s).
- The browser runner was not run. No browser suite was added or changed, and
  the suites that drive a kinematic page drive v1's study, which has no
  composed block. The exploratory walk ran in a real Chrome under the browser
  slot (`tests/debug_walk_merged_page_20261114.mjs`, port 8917, not 8000), at
  3840 x 2160.
