# Lessons — a `[real]` test asks which tree built its projection (2026-12-02)

## What was built

One freshness question, asked from three doors. The answer stays
`scripts/projection_freshness.cjs` (the viewer tier's), widened three ways:

- `projectionFreshness(dataRoot, treeRoot, {files, extraInputs})` and CLI
  `--files a/b.json,c.json` (relative to `data/projections/`) / `--extra <tracked paths>`.
  Default is still the viewer's four files; their display names are unchanged.
- The verdict now carries `stale: [...]` (one line per stale file) beside `why`.
- **A stamp key that names `data/` is an output directory, not an input.**
  `frames.json`'s stamp names `fits_dir` under `data/projections/`; git can
  neither diff it nor find it in a worktree, so every worktree would have read
  stale. Viewer stamps never named `data/`, so their behaviour is unchanged.
- Python door: `tests/projection_freshness.py::stale_reason(*projections, tree=, extra=)`
  returns `None` (paired / absent) or the reason, shelling out to the CJS.
- Annotate door: `staleProjectionReason()` at the top of `apps/annotate/run_tests.cjs`.

`extra` exists because **`frames.json`'s stamp does not name the topologies it
is compared with** (only its own output dir), so the zone-rules and
body-propagation readers name `docs/topologies` themselves. No builder was
touched (the handoff fenced them).

## Sites as ported

| site | before | now |
|---|---|---|
| `tests/test_zone_rules.py::test_real_every_study_edge_returns_a_zone_or_a_gap` | read frames.json, set-equality against this tree's study edges | skips, naming the stamp sha and the moved inputs (`extra=docs/topologies`) |
| `tests/test_contact_suggestions.py` — `needs_live` (the schema/row test **and the eight other live tests**, they share the marker) | worktree-then-main fallback, no gate | `needs_live` also skips when stale; `live_path()`/`live_stale()` split out |
| `apps/annotate/run_tests.cjs` `planStudyTrace over every real study` + the live pitch-link face-suggestion check | passed against any topologies.json on disk | `SKIP  [real] ... -- topologies.json was not built from this tree: <reason>` |
| `tests/claims_registry.py::_derive_smallest_chain` (including the absolute-path fallback to the main checkout) | re-derived a published figure from whatever was on disk | `UNAVAILABLE` with the reason (a state the registry already models) |
| `tests/test_body_propagation.py::real_projection` fixture (**not named by the issues**) | same set-equality shape as zone rules (`len(edges) == len(study_edges)`) | skips when frames.json or the kinematic projection is stale — same defect, same fix |

Not reached, deliberately: `data/meshes/` and `data/inbox/*` (the stamp cannot
see gitignored inputs — `ISSUE_20260930_projection_freshness_cannot_see_a_builders_gitignored_inputs`);
`bindings.json` read by the annotate runner (an event fold, not a tree-built projection).

## The lug

`test_real_the_lug_waits_on_its_binding` is now
`test_real_the_lug_is_waiting_on_its_binding_or_derived`: `assert_the_lug_is_waiting_or_derived(row)`
holds a `no_frame` gap **or** a `derived` row with finite `worst_case` at every
stop, and keeps 0.15554689 pinned (it is the study's number, independent of the
binding). A synthetic test drives the helper's arms (gap, derived, wrong reason,
NaN, inf, moved first cut). The "move the hand case" cue is now an addendum on
`ISSUE_20261023_bind_the_pitch_plate_link_hole_in_the_annotator.md`.

**Against a scratch binding:** `data/scratch/a_real_test_asks_which_tree_built_its_projection/`
(main checkout, gitignored): `frames.json` copied from the live one with the lug
bore's record given a donor cylinder's geometry (`source: bound`), then
`bfs.build(..., frames_path=<scratch>)`. The edge builds `derived`, both results
`frame_source: bound`, first-cut contribution still 0.15554689, and the helper
holds. Jeff's binding log was not touched. (The donor geometry is arbitrary; it
shows the state change, not a believable lug.)

## The grep (item 3)

`tests/` for `no_frame|not_bound|unbound|bound count|by_source|bindings.json`:

- `test_body_propagation.py` lug — fixed (above).
- `test_feature_frames.py:327` `assert len(bound_ends) >= 19` (reads the **live**
  feature-identity events) — a floor, red only on an *unbind* taking the count
  under 19. Different fix (drop or skip the floor), so **not changed**; filed as
  `ISSUE_20261202_a_real_test_floors_the_live_bound_count_and_an_unbind_would_redden_it.md`.
- Everything else (`test_identity_fold_is_paired`, `test_feature_identity`,
  `test_feature_bound_once`, `test_zone_rules`' `no_frame`) is synthetic events or
  synthetic frames — no live state.

## Verified — the two arms the DoD asks for

- **Stale arm**, in this worktree: appended a space to
  `docs/topologies/topology_vpa_end_stop_v2.json` (backed up and restored by
  copy; `git status` clean of it afterwards) without rebuilding. Result:
  pytest `24 passed, 14 skipped` over the real/chain tests: 4 body-propagation
  fixture users, the zone-rules test and 7 contact-suggestions tests skipped, each reason
  `... was built from 151443f7e599, and 1 of its input file(s) differ in this
  tree: docs/topologies/topology_vpa_end_stop_v2.json`; annotate runner
  `333/333 passed` with both `[real]` checks printing `SKIP ... <same reason>`.
  The claims site is covered by a synthetic test (`UNAVAILABLE`).
- **Fresh arm**: the live projections are stamped `151443f7`, this tree differs
  from it only in `docs/sessions/`, so every site ran and passed with 0 skips
  (168 passed over the six touched test files; annotate `335/335`; viewer
  `--repo C:/workspace/tolstack` `623/623`). **I did not run
  `scripts/rebuild_projections.ps1` in the main checkout** — it overwrites the
  artifact every live worktree shares, and the projections were already built from
  trunk's current tip, so a rebuild would not have exercised anything more.

## Gotchas

- A `python - <<EOF` heredoc with a second heredoc in an `||` fallback hung the
  shell for the 120 s timeout and applied nothing; edit with the Edit tool.
- `claims_registry` tests use a synthetic `repo_root` in places; the stale gate
  asks node about that tree — the claims suite stayed green, but a future test
  that hands `_derive_smallest_chain` a non-git `repo_root` will get `UNAVAILABLE`.
- `needs_live` now runs node at collection time (cached per process).

## Default tier record

`venv-win/Scripts/python.exe -m pytest -q` in this worktree (default tier, 659.86 s, over the
10 min budget at single-process): **3 failed, 2878 passed, 1 skipped**. After the run I fixed
the first failure (my ARCHITECTURE.md prose carried an unpinned "one"; `test_architecture_inventory.py`
now 10 passed). The other two are not this change: `test_viewer_js_suite_is_green` is the documented
worktree red (no `data/`; the viewer tier was run with `--repo C:/workspace/tolstack`: 623/623),
and `test_the_issue_each_mutation_cites_is_in_the_tree` is the MAX_PATH slug problem already filed as
`ISSUE_20261201_a_long_handoff_slug_puts_a_cited_lesson_past_max_path_in_the_worktree_suite.md`.
The one skip is `test_fit_bound_features.py:433` (mesh not installed). Not run: browser tier and
witness gate (review's; no guard or spec added or changed, no spec anchors in the edited files).
