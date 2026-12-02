---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_a_bound_feature_has_a_frame_a_footprint_and_a_length.md
reviewer: agent
date: 2026-12-02
verdict: APPROVE
blockers: 0
---

# Review — a_bound_feature_has_a_frame_a_footprint_and_a_length

Branch `handoff/a_bound_feature_has_a_frame_a_footprint_and_a_length` (tip
`15c45709`, 5 commits), merged into `review/…` at `17ec597f` (a true merge:
`integration` had moved since the branch was cut; no conflicts). First review
of this slug; no prior attempt on the review branch.

## What the work is

`feature_geometry.feature_size` (plane footprint by min-area rectangle round the
hull, round/annulus by a rim-gap rule; cylinder axial span with pieces and gaps;
pattern centre/radius and per-hole lengths), carried by `fit_bound_features.py`
as added keys and placed per occurrence; a new projection writer
`scripts/build_feature_frames.py` -> `frames.json` (bound / mate / none per
feature per occurrence, mate inheritance across coaxial/coincident/concentric
interfaces, coverage table), step 7 of `rebuild_projections.ps1`; ARCHITECTURE
rows; 14 tests; 5 witness specs; 2 issues; lesson.

## What I verified

- **Scope fence**: no change to `tolerance_stack/kinematic.py`, `apps/`,
  `docs/topologies/`, no `feature_dof.py`. `projection_provenance.py` was named
  in scope but needed no edit: its writer list is the set of importers, and
  ARCHITECTURE's row now counts eleven and names the new one (paired by
  `test_architecture_inventory.py`, green).
- **Binding log untouched**: `data/inbox/feature-identity/`, 119 files, digest
  `9576cfa5…12eab7` at review start and after every tier — the same pair the
  lesson prints.
- **Coverage counts re-derived** from a scratch `build()` of the merged tree:
  50 edges, 63 ends, 20 bound / 9 mate / 34 none, 5 proposed; whole model 115
  features, 133 records, 36 / 10 / 69; of the 34 `none`, 29 `not_bound`, 4
  `no_mesh`, 1 `unresolved`. All match the lesson, except the one correction
  below.
- **DoD tests** exist and are by construction: rectangle at 30°, annulus, disc,
  square-on-a-circle (the gap rule's load-bearing case), split cylinder, two
  coaxial seats apart, pattern, placement of the new keys, three-fit mate chain,
  relation/acceptance refusal, nearest-meshed; `[real]` every fitted study end is
  `bound` (≥ 19), record per end, declared/sibling occurrence bodies, and a
  pairing of the study-edge reader against `load_kinematic_study`. The `[real]`
  tests build fits into `tmp_path` and read the main checkout's data read-only.
- **Guards observed failing**: the witness gate ran all five new python specs
  plus one selected neighbour, 6/6 witnessed (mutations: inherited size copied,
  rim-gap widened to 95°, every interval merged into one piece, the receiving
  feature's shape check dropped, the footprint directions moved as points).
- **Pattern hole pairing** (`feature_size` zips `surface_groups` with the fit's
  `centres` by position): checked — both come from `fit_face` over the same ids
  in the same order through the same `surface_groups`, so the order agrees by
  construction.
- **Lesson's linkage-frame answer** read against the handoff's question; the two
  traps are filed in an issue with `audience: strategy`.

## Tests

| tier | where | result |
|---|---|---|
| risky subset (pre-landing): `test_feature_frames`, `test_fit_bound_features`, `test_feature_geometry`, `test_architecture_inventory`, `test_projection_provenance`, `test_rebuild_projections_script`, `test_rebuild_terminal_state_pairing`, `test_mutation_witnesses`, `test_js_vocabulary_is_generated`, `test_js_python_vocabulary` | review worktree, merged tree | 210 passed, 1 skipped, 262.6 s |
| default pytest, post-merge | review worktree | 1 failed, 2746 passed, 1 skipped, 4 deselected, 549 s (ledger: inside budget). The one failure is `test_viewer_js_suite.py`, the deliberate worktree red (no viewer projection in a worktree); the skip is `test_fit_bound_features.py:433`. This conftest prints no `concurrent pytest processes` / `full-suite lock` header lines. |
| viewer fast tier `--repo <scratch root>` | root built from the merged tree (`data/scratch/rv_frames_1202`, nine builders at `89695b4d`) | 622/622, `[real]` paired |
| viewer fast tier `--repo C:/workspace/tolstack` | main checkout | 521/522, node-fs tier refused: `feature_geometry.py` is an input in every viewer projection's stamp, so the main checkout's projections no longer pair with this tree (expected; why the scratch root exists) |
| annotate fast tier | review worktree | 335/335 |
| witness gate `--changed-since integration --budget-min 10 --repo <scratch root>` | | 6/6 reached, 6/6 witnessed, 1m01s, 0 left to the sweep |
| whole browser tier `--repo <scratch root>` | | 51/51 suites, 983 checks, exit 0, 3075 s at `89695b4d` (tree `4df6c9fb`) -- over the 1800 s merge budget; the runner wrote its own ledger row, measurement appended to `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md` |

## Mandatory tolstack checks

This is not a stack, a topology edit or a parse event, so checks 1–7 have no
element values to audit: the diff adds **no** `source_ref`, band, nominal or
`confidence`. What matters for the "nothing is invented" rule here is that a
frame is a mesh measurement, never a value — the builder's docstring says so,
frames carry no band, and an inherited frame is never written back as a binding
(the builder writes one file). Thresholds are measured and the measurement is in
the docstring (`FOOTPRINT_TOLERANCES`: 6.7°/13.7° round vs 31.6°–61.9° not).

## Findings

### Blockers

None.

### Should-fix (unfixed, issue filed)

1. **Vocabulary words written inline, nothing pairs them** —
   `scripts/build_feature_frames.py` `bound_records`/`propagate`/`build`/`_count`.
   `FRAME_SOURCES` and `NONE_REASONS` each say "this tuple is the definition",
   and the write sites spell the words as literals; `OCCURRENCE_WHICH` is read by
   index; `_count` silently adds a bucket for an unknown word. Every emitted word
   matches today. Filed:
   `docs/issues/ISSUE_20261202_the_frames_builder_writes_its_source_and_reason_words_inline_and_nothing_pairs_them.md`
   (`type: chore`, `priority: med`).
2. **A coincident mate crosses two bodies at the end-stop contact** —
   `piston_head_lower_214699_002@endstop_feather_contact` is `mate`,
   `body: pitch_plate`, framed from the gas-spring mount's face (`body: base`).
   Right at the as-modelled pose (the heads rest on the mount at 72°), not a
   frame that moves with `pitch_plate`, and nothing in the record flags the body
   change. For the propagation handoff, not a defect here. Appended as a dated
   addendum to the tactical's own strategy issue,
   `docs/issues/ISSUE_20261201_the_sweeps_blade_points_are_at_zero_pitch_and_blade_1s_features_are_framed_on_sibling_blades.md`.

### Nits (no issue)

- `frames.json` stores `"fits": str(fits_path)`, an absolute workstation path.
- `nearest_meshed` walks every mate link regardless of `RELATION_CARRIES` /
  `accepts`, so a suggested "bind this" target could, once bound, not hand its
  class back along the chain. None of today's four `no_mesh` suggestions is
  affected (each walks coaxial links to a cylinder).

## Fixed inline

- **Lesson arithmetic** (correction blockquote, original left intact): the
  coverage table put "of which hold a proposal: 5" under `none`; four of the
  five are `none`, the fifth (the lower piston head's main-datum face) is a
  `mate` row. `coverage.proposed` counts every source.

## Overlay

Added a risky-subset row for `feature_geometry.py` / `fit_bound_features.py` /
`build_feature_frames.py`, including the fact that a `feature_geometry.py` edit
makes the main checkout's viewer projections refuse to pair.

## Found on arrival

Nothing: the main checkout's `git status --porcelain` was empty, and no file
under its `data/` (outside `data/scratch/`) changed during this review's tiers.

## Note for the next reviewer

The scratch root `data/scratch/rv_frames_1202` (built at `89695b4d`, all nine
builders, frames included; `venv-win` junction, `docs/` copy) is reusable with
`--allow-older-tree` for the propagation and proposals handoffs that read
`frames.json`.

## Verdict

APPROVE.

## After syncing `integration` (2026-12-02)

`integration` moved to `eb09a432` while the tiers ran (the parallel
`a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them` landed
`tolerance_stack/feature_dof.py`). Merged clean, no conflicts, no markers. On the
synced tree: risky subset plus `tests/test_feature_dof.py` and
`tests/test_projection_freshness.py`, 255 passed, 1 skipped; viewer fast tier
622/622 with `[real]` paired (topology, viewer, part-names, crops and kinematic
legs rebuilt into the scratch root at the synced tip); annotate 335/335; witness
gate 6/6 witnessed in 43 s. The whole browser tier was not re-run: the sync
added only `feature_dof` (a module no viewer page reads, its tests and docs),
which its own review tested; the batch merge's tree-diff rule decides whether it
runs again.
