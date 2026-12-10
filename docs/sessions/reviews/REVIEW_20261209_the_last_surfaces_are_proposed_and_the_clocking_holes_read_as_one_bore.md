---
type: review
handoff: docs/sessions/completed/HANDOFF_20261209_the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore.md
reviewer: agent
date: 2026-12-09
verdict: APPROVE
blockers: 0
---

# Review: the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore

The branch (`10b7babd`, `2dd667ab`, `a8e052d9`) fast-forwarded onto `integration`
`b32bbd96`. `integration` then moved to `36405332`: strategy docs only, merged
into the review branch with no conflict. I checked containment first, and the
work had not already been merged.

## What I verified

**Code (`feature_geometry.coaxial_holes`, `_one_surface`).** Pieces are now
the faces whose spans along the axis overlap or touch. Each piece must be one
surface (chained, both argument orders) and must go round. Radius, direction
and axis-distance checks are unchanged, and no `COAXIAL_TOLERANCES` number
moved. `coaxial_holes` is called only when `surface_groups` finds more than
one surface (`fit_face_set`), so a set that is one surface never reaches it.
`git grep` finds no other caller.

- **Red before:** the handoff's `tests/test_hole_pattern.py` run against
  pre-merge `integration` failed exactly the two acceptance tests (synthetic
  three-layer bore; `[real]` Jeff's twelve faces), and the other 29 passed.
- **Every multi-face set in Jeff's log, re-fitted (DoD item 4):** I exported
  the old and new `tolerance_stack/` trees with `git archive` and fitted each
  distinct (mesh, faces) set first seen at or before 0200 with both. That is
  **55 sets, 1 changed**: 0161, `other` → `cylindrical/coaxial_holes`. This
  reproduces the lesson.
- **Witness specs:** 8425f916 was re-pointed at the off-axis line because its
  old anchor (the span-overlap line) is gone from the code. Its old contract
  moved to the new spec 5b3933ca, which has a different mutation. That is not
  the "two specs collapsed onto one mutation" shape. The witness gate witnessed
  3/3.

**Jeff's log (DoD).** Digest of the 202 pre-existing files (0001–0201 plus
README) is `7b9fea21…`, which matches the lesson, so no existing file changed.
The 210-file digest is `dfe49479…`, which also matches. Added: 0202–0209,
agent `recorded_by`, `proposed` only. Jeff wrote 0210 after the session.

**The eight proposals.** I re-fitted each with `fit_face_set` and
`feature_size`, and every diameter and length matches the lesson and BIND list:
- 0202 and 0203: Ø8.520, 2.20 and 2.70 long.
- 0204 and 0205: Ø4.826, 3.16 long.
- 0206: Ø4.830, two pieces.
- 0207: Ø9.000, 2.45 long.
- 0208: Ø4.826, 3.01 long.
- 0209: Ø6.3498, pieces of 9.434 / 9.434.

Every callout a `basis` quotes is already cited in a node note of
`topology_vpa_end_stop_v2.json` (215735-A 5X/3X Ø8.520 ±0.008, 214723-002
Ø4.830 ±0.015, 215198-A Ø9.000 +0.015/0, 214820-002 Ø4.826 +0.038/0).
Standing: 0202–0208 are on features with no human event, so they stand. 0209
is on Jeff's 0161, so it is a suggested correction (see the inline fix below).

**The five rows, re-read** from the tactical's scratch roots
(`data/scratch/last1209/{before,final,ticked}`,
`composed.stops[].rows`). Every value in the lesson's table reproduces: gaps
15 → 11 at each stop, worst case 2.151 → 2.192 (−7) and 0.717 → 0.765 (+72).
`pitch_plate_slide_bushings_to_piston_body` is `contact_no_closed_form` in
`final` and `no_ring_span` in `ticked`, which agrees with the lesson's claim
that the move comes from Jeff's 0201.

**Shots:** 03 and 05 match the lesson's descriptions.

## Tests

The tactical recorded a full suite: 2 failed (the JS wrappers, the documented
worktree red), 3141 passed. That record is consistent with the diff.

- **Pre-merge risky subset**: `tests/test_hole_pattern.py`,
  `test_feature_frames.py`, `test_fit_bound_features.py`,
  `test_feature_geometry.py`, `test_js_vocabulary_is_generated.py`,
  `test_mutation_witnesses.py`, `test_architecture_inventory.py`,
  `test_feature_bound_once.py`, `test_claims_registry.py`. Result: **1 failed,
  282 passed, 1 skipped**. The failure is
  `test_the_issue_each_mutation_cites_is_in_the_tree`: this review worktree's
  path to a cited issue is 264 characters, over MAX_PATH. That is already filed
  on integration as
  `ISSUE_20261201_a_long_handoff_slug_puts_a_cited_lesson_past_max_path_in_the_worktree_suite.md`,
  so I filed nothing. The tactical's path is 7 characters shorter and passes.
- **Post-merge default tier** (this worktree, at `a8e052d9`):
  `PYTHONIOENCODING=utf-8 C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs`
  ran **3 failed, 3140 passed, 23 skipped, 4 deselected in 500 s** (ledger:
  502 s, inside budget). The three failures are the two JS-suite wrappers
  (each refuses the main checkout's trunk-built projection) and the MAX_PATH
  test above. No contention header lines were printed; this repo's conftest
  prints none. Jeff's log and the main checkout's `git status` were unchanged
  afterwards.
- **Viewer fast tier**, `--repo C:/workspace/tolstack/data/scratch/last1209/final`
  (built from `2dd667ab`; the only difference from the merged tree is the
  lesson, which is not a projection input): **628/628**, `[real]` armed.
- **Annotate fast tier**, with that root's `topologies.json` copied in to arm
  `[real]` (then removed): **335/335**, no SKIP lines.
- **Witness gate** `--repo C:/workspace/tolstack --changed-since integration --budget-min 10`:
  **3/3 witnessed**, 33 s. A first run with `--repo` at the scratch root could
  not start its python tier, because that root has no `venv-win` junction.
- **Whole browser tier**, `--repo` the same root: **48/52 suites, 3351 s**.
  The four reds were "kinematic study page", "annotate model in the scene",
  "the model drawn alone" and "a feature's form". All were selector timeouts
  or a null read after one. Each **passed alone** with `--only`: 22/22, 22/22,
  25/25 and 14/14. The diff touches nothing under `apps/`. I read these as
  load flakes of the hour-long run, not a regression.
- **After merging the moved `integration`** (docs only): `test_tolerance_stack.py`,
  `test_provenance.py`, `test_claims_registry.py` and `test_hole_pattern.py`
  ran 242 passed.

## Mandatory stack checks

There are no stack element values in this diff, so checks 1–7 (trace, signs,
LMC/MMC, RSS, nominal in band, quantised hardware, ratio) have nothing to
apply to. No `docs/tolerance_stacks/` or topology file changed, and the
traced ratio is untouched. Provenance was still audited where this work has
it: each proposal's quoted callout is checked above.

## Findings

**Should-fix, fixed inline (docs only, no designed behaviour):** 0209 was
put on Jeff's list as `needs: jeff` / "Tick the suggested correction" on
`ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`, and
as the first row of the BIND list. 0209 names the same twelve surfaces as
his 0161 on another mesh of the same part. His form would show an unchanged
set, and a tick writes no event: exactly what he hit on the locating boss
(0162/0192) today. While this review ran, `integration` gained
`HANDOFF_20261209_the_same_faces_on_another_mesh_are_not_a_correction.md`
(depends on this handoff, names 0209). It rules that such a proposal stands
without a tick. The tactical could not have seen it. I made three edits:
- removed `needs:`/`ask:` from the issue and rewrote its `resolution:` line
  (it stays `open`), with a correction blockquote;
- added a "skip the first row" note to the BIND list;
- added a correction blockquote in the lesson's "Left" section.

**Nits (no issue):**
- `coaxial_holes`' "goes round" check sums `arc_deg` over a piece's
  overlapping faces, so three full rings count 1080°. Two overlapping halves
  on the same side would also pass. The old per-surface-group sum had the same
  weakness, so this is not a regression.
- 0208's basis quotes no callout ("I did not open 214936-002-A.pdf"). Identity
  rests on the mesh's only bore, which is enough for a binding.

## Overlay

Added to `docs/prompts/REVIEW_AGENT.md`:
- under the feature-fits row: `test_hole_pattern.py` /
  `test_feature_bound_once.py`, and the old-vs-new re-fit recipe for a
  face-set rule change;
- a recurring-bug entry: `same_surface(a, b)` is asymmetric, and a
  first-match grouping over it can split one bore.

## Cleanup

My two `node_modules` junctions are removed, along with the
`data/scratch/rv1209base` baseline export and my leftover
`tmp/mutation-witness-16896`. The tactical's `data/scratch/last1209/` is left
for its owner. Its lesson says it is safe to delete after review.
