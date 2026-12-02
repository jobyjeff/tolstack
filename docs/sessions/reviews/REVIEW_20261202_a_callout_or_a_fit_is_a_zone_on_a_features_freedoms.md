---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_a_callout_or_a_fit_is_a_zone_on_a_features_freedoms.md
reviewer: agent
date: 2026-12-02
verdict: APPROVE
blockers: 0
---

# Review: a_callout_or_a_fit_is_a_zone_on_a_features_freedoms

Branch `handoff/a_callout_or_a_fit_is_a_zone_on_a_features_freedoms` (tip
`15d25e43`, four commits), merged into `review/…` and then `integration`
merged on top. `integration` moved during the review (`eb09a432` → `3edb07a2`:
the frames handoff `a_bound_feature_has_a_frame_a_footprint_and_a_length`
landed). Both merges were clean, with no conflict to resolve. Containment check
before the merge: the handoff was not already on `integration`.

## What was delivered, against the DoD

| DoD item | Verdict |
|---|---|
| The rule table as a module constant, paired with `docs/DAG_TOPOLOGY.md` | `zone_rules.RULES`, 13 rows (the handoff's 13), with id and zone paired row for row by `test_the_doc_carries_the_rule_table_row_for_row`. Two vocabularies (`CALLOUT_KINDS`, `GAP_REASONS`) are paired the same way. |
| The callout reader (field, else the text; two statements give two zones) | `read_callout` + `CALLOUT_PATTERNS`. `note_number` wins where it is set. The `[real]` test pins all 18 distinct callouts of the 50 edges value by value, and a second test checks that list against the study (every distinct callout, and only those). |
| The compound joint as a function from interfaces to freedoms | `reduce_joint` / `JOINT_SHAPES`. An unrecognised set comes back unreduced and is flagged on the fit. Tested on the three role-sets and on the model's three seat+pilot+pattern joints (hub to mount, mount to mount, arm to blade root). |
| One function: model + edge + frames record → zone(s) or gap | `edge_zones`: the citation is carried unchanged, along with its confidence and `held_from`. It writes no file. |
| `DAG_TOPOLOGY.md` "A callout is a zone" with the O1–O3 paragraph | Present, and it states no checkable number in prose. |
| A zone or a gap for each of the 50 edges; the lesson's table, with gaps counted by reason | I re-ran `tests/debug_zone_rules.py` on the merged tree. It printed **11 zone / 42 gap / 10 no_zone; 11 of 50 edges with a zone; `no_frame` 15, `no_value` 10, `no_diameter` 8, `no_play` 4, `no_pin` 2, `no_length` 1, `class_mismatch` 1, `no_rule` 1**, the lesson's "this branch's models" column exactly. The column's sums add up: 42 gaps, and 39 + 11 = 50 edges. |
| A test per rule row; the reader on every callout; the joint on three shapes | All present. `test_every_rule_row_has_a_synthetic_test` checks that the per-row tests cover the table. |
| The lesson: unreadable callouts, quoted, and questions for Jeff | None was unreadable (confirmed: the walk prints no `unread_callout` gap). There are nine questions, each also printed on the row it affects. |

**The handoff's fence held.** The diff touches only `tolerance_stack/zone_rules.py`,
its test, a debug printer, `ARCHITECTURE.md`, `docs/DAG_TOPOLOGY.md`, two issues
and the lesson. It touches no topology, spec library, stack, `kinematic.py`,
`feature_geometry.py` or `apps/`.

## The provenance audit (the tolstack mandatory checks)

The work is not a stack, so checks 2–7 have no subject here: no element, no
path term, no `lmc`/`mmc`, no RSS, no cotter hardware and no ratio changed.
They are stated so they are not left unmentioned. What does apply:

- **Nothing invented.** The module computes no number that has no citation. Every
  zone's size comes from a statement of the edge's own `source_ref.callout`,
  from the edge's authored band, or from the two cited node diameters. Its
  `citation` is that `source_ref`, copied unchanged. The synthetic test values
  are synthetic (`SYN-001`, `C:/nowhere/synthetic.pdf`). `REAL_CALLOUTS` quotes
  the committed model's text and fails if that text changes.
- **Confidence is honest.** A fit's clearance is derived from two cited diameters,
  so it is labelled `inferred` even when both are `traced`, and the result says
  how it was derived.
- **One fold.** `largest_clearance` is a two-term `fold()`. The module's
  `claim` block declares no exception of its own, and the `thermal.py` walker now
  runs over this module too.
- **The fits branch has not landed.** On this tree every fit diameter is missing,
  as the lesson says. I checked the fits branch's topology diff: its new
  callouts are all on node `size`s, none on edge dimensions, so the pinned
  `REAL_CALLOUTS` list will survive that merge.

## Guards observed failing

I planted one defect per new guard in the merged worktree, restored the file
each time, and the worktree came back clean:

| Planted | Test | Result |
|---|---|---|
| doc table row `plus_minus` zone `slab` → `band` | `test_the_doc_carries_the_rule_table_row_for_row` | 1 failed |
| the `datum` reader pattern broken | `-k real_the_reader` | 3 failed |
| `no_ring_span` dropped from `GAP_REASONS` | `-k vocabularies` | 1 failed |
| `largest_clearance` → `bore.max - pin.min` | `test_zone_rules_combines_no_element_values_outside_fold` | 1 failed |

No JS/browser guard was added. The python tier is outside the guard census by
design (`scripts/guard_enumeration.mjs`, `python_not_censused`), so the lesson
is right that no witness spec was owed.

## Tests

- **The tactical record** shows a default tier in its worktree on `1dad4f34`: 1
  failed (the viewer JS suite, red by design in a worktree), 2826 passed. It
  also ran both fast tiers. It counts the new tests and names the disarmed tier,
  so I gave it the benefit of the doubt.
- **The risky subset, pre-landing** (on the merge, then again after `integration`
  moved):
  - First run: `test_zone_rules test_feature_dof test_topology test_architecture_inventory test_tolerance_stack test_provenance test_thermal_exception_list test_claims_registry test_ops_toml_serve_verb test_mutation_witnesses test_js_python_vocabulary test_model_view`, **599 passed**.
  - After the frames merge: `test_zone_rules test_feature_frames test_architecture_inventory test_claims_registry test_mutation_witnesses test_topology`, **367 passed**.
  - After the overlay edit, the prose row: **222 passed**.
- **The full default tier, post-merge, in the review worktree** on `1c2fd607`:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider --durations=15`.
  It gave **1 failed, 2842 passed, 1 skipped, 4 deselected in 549 s**, inside
  budget (recorded). The one failure is `tests/test_viewer_js_suite.py`: in a
  worktree that tier cannot see the projection, so I armed it separately (next
  bullet). This repo's conftest prints no contention header lines.
  - A before/after manifest of the main checkout's `data/` (609 files, `scratch/`
    excluded) showed **zero changes** across the run.
- **The viewer fast tier with `[real]` armed**: I built a scratch root
  `data/scratch/rv_zr1202` from the merged tree, with all ten rebuild steps
  including the new frames builder, all exit 0. Then
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/rv_zr1202`
  gave **622/622**. The annotate fast tier gave 335/335.
- **The whole browser tier and the witness gate** (`--changed-since integration --budget-min 10`),
  both against the scratch root: results are in the section appended below.

## Findings

No blockers.

### Should-fix (each filed, none fixed inline)

1. **A ball joint's zone radius is its play band's `half_range`, not half its
   largest play.** `tolerance_stack/zone_rules.py::_spherical`. A sheet's
   radial play is a `[min, max]` of a magnitude, and when `min > 0` the band
   understates the worst offset. This is latent: no spherical edge cites a play
   yet. Filed as
   `ISSUE_20261202_a_ball_joints_zone_radius_is_its_play_bands_half_range_not_half_its_largest_play.md`.
2. **The `[real]` frames test has no freshness gate.**
   `test_real_every_study_edge_returns_a_zone_or_a_gap` set-pairs this tree's
   study edges with the main checkout's `frames.json`. A study edit will turn it
   red until the batch-merge rebuild. This is the second sighting of an existing
   overlay entry. Filed as
   `ISSUE_20261202_the_zone_rules_real_test_pairs_this_trees_study_edges_with_a_frames_projection_built_from_another.md`.
3. **The feature-class words are written inline** (`"plane"`, `"cylinder"`,
   `"sphere"`, `"pattern"`, 23 times). `feature_dof.FEATURE_CLASSES` already
   declares them. This is the repo's most-repeated defect class, and today it
   would show up as `class_mismatch` gaps rather than wrong numbers. The frames
   review filed the same shape for the builder an hour earlier, so I added an
   addendum there instead of filing a twin:
   `ISSUE_20261202_the_frames_builder_writes_its_source_and_reason_words_inline_and_nothing_pairs_them.md`.

### Nits (not filed)

- `JOINT_SHAPES` is keyed on a set of roles, so two pilots (two dowels) reduce
  as one. I added this as an addendum to the author's own strategy issue
  (`ISSUE_20261202_five_joints_…`), because that issue is where the shapes get
  extended.
- Pin versus hole is read from substrings of the node id (`PIN_MARKS`). This is a
  stated decision, and a gap results wherever neither mark matches. But a hole
  named `…boss…bore` would be read as a pin without complaint. The next link
  ("callouts as authored kinds") is the natural place to author it.
- `_fit`'s `no_frame` detail quotes the pin's record even though the hole's
  frame was tried first.
- **Synthetic test `three shapes`**: the handoff's "three shapes named above"
  reads most naturally as the three *joints* (all seat+pilot+pattern). The
  author covered both readings, so nothing is missing.

### Design

No user-facing surface changed. The walk is a debug printer under `tests/`,
so there is nothing to file.

## The lesson, audited

- Every count in "The counts" re-derives on this tree (above). The fits-branch
  column depends on a tree that has not landed, and the lesson labels it that way.
- "None was unreadable": confirmed.
- "Six press fits, 0.013 to 0.020 loose": the six rows are in its own table.
- "No word the apps render": confirmed, `apps/` is untouched and
  `generate_js_vocabulary.py` left `vocab.gen.js` unchanged.
- "The new tests are pytest, which the witness census does not cover":
  confirmed (above).
- Both filed issues are still valid now that the frames handoff has landed:
  `scripts/build_feature_frames.py::study_edges` is the second copy that the
  study-edges issue names.

## Found on arrival

Nothing. The review worktree was clean. The main checkout was not used as a
cwd except to read `data/` and to build under `data/scratch/`.

## Overlay

There are two edits to `docs/prompts/REVIEW_AGENT.md`. One adds a
second-sighting line to "A gap edge renamed … reddens a PYTEST `[real]` test
that has no freshness gate". The other is a new recurring-bug entry, "A zone
sized by `Dimension.half_range` from a band that is a range of a magnitude".

## Merge-tier results (appended once they finished)

- **Witness gate**: `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_zr1202 --changed-since integration --budget-min 10`
  printed `0 of 1015 entries can be reached by this diff against integration`
  and exited 0. That is expected, because the diff adds Python only and the
  python tier is outside the census.
- **The whole browser tier**: `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_zr1202`
  finished at 3153 s with 983 checks, 48 of 49 suites PASS, and exited 1. The
  runner recorded the ledger row itself (`2026-12-02T11:07:44Z`, sha
  `922b9edc`, moved_to `55e18143`, the report commit). The one red was **the
  right-click menus**, 11/12: "a refused unbind from the row: said null". Run
  alone on the same tree and root (`--only "the right-click menus"`), it passed
  **12/12** in 266 s (ledger row recorded). That flake is already filed as
  `ISSUE_20261130_the_right_click_menus_refused_unbind_check_flaked_once.md`
  (on integration), so I filed nothing new. The suite reads only the annotate
  pane and the feature-identity log, neither of which this diff touches.
- **Over budget** (3153 s against 1800): I added a measurement to
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`,
  the tier's existing over-budget issue, with the slowest suites listed.

Verdict stands: **APPROVE**.

## Integration moved again before landing

`integration` advanced to `fe8c8078`, landing `every_fit_in_the_end_stop_study_cites_its_two_diameters`
(node `size`s on the v2 topology) and `every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason`.
I merged it into this branch.

- **One conflict, in `docs/prompts/REVIEW_AGENT.md`.** Both sides had appended
  a new entry at the end of "Recurring bugs to check": mine is the
  `half_range` entry, and integration's are the loader-drops-a-new-key entry
  and the one-tick-ratifies-both entry. These are independent checklist items,
  so the resolution keeps all three, mine first. A grep for markers comes back
  clean.
- **Re-run on the re-merged tree.** The risky subset (`test_zone_rules test_topology test_feature_frames test_architecture_inventory test_claims_registry test_tolerance_stack test_provenance test_mutation_witnesses test_spec_library test_kinematic`)
  gave **717 passed**. After the resolution, the prose row plus
  `test_zone_rules` gave **282 passed**. The `[real]` callout pins survive the
  fits topology, as predicted above.
- **The walk on this tree**, which now carries the fits, gives `no_frame` 19,
  `no_diameter` 4, and otherwise the same counts: exactly the lesson's "fits
  branch's models" column. Both columns of the lesson's count table are now
  verified on a real tree.
- The browser tier and the scratch root above were measured before the fits
  merge. The fits review ran its own merge tiers on its tree. Neither this
  handoff's files nor the fits handoff's change what the other's browser
  suites read, so the batch merge's tree comparison decides whether the whole
  tier runs again.
