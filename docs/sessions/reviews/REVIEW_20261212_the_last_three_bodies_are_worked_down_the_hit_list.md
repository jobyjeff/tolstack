---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_the_last_three_bodies_are_worked_down_the_hit_list.md
reviewer: agent
date: 2026-12-12
verdict: APPROVE
blockers: 0
---

# Review — the_last_three_bodies_are_worked_down_the_hit_list

Branch `handoff/the_last_three_bodies_are_worked_down_the_hit_list` (tip
`cc52fb9c`, 6 commits). It was merged into `review/…` as a fast-forward:
`integration` was still at `d2aa9ce5`, the branch's own base. Containment was
checked before the merge, and the branch was not already on `integration`.

## What the diff is

- `docs/topologies/topology_vpa_end_stop_v2.json`:
  - three zones added (`pitch_arm_blade_root_bore` F8, and the two 213861 race
    bores E7, with their notes reworded);
  - one new band, `pitch_arm_bolt_head_to_shank` ±0.0381, inferred from
    NAS8702-8716 note /5/.
- `tests/test_topology.py`: the new band joins the set of valued edges, and a
  new test pins it by value.
- `scripts/run_viewer_browser_tests.mjs`: the Checklist suite picks the
  feature it signs, and serves the page a filtered log.
- Issue edits and one new issue (face A, `needs: jeff`).
- The lesson, with its shots.
- Outside git: 73 sign-off events (0196 to 0268) and proposal 0211 in the main
  checkout's `data/inbox/`.

## Verified

- **DoD `list`, after the merge:** `261 lines, 261 signed, 0 wrong, 5 need Jeff`.
  Before the merge (base tree) the same command showed exactly the four
  `corrected` lines as `not_checked`. That is expected: their sign-offs
  fingerprint the corrected content. A new overlay entry records this.
- **Events:** 73 files, 0196 to 0268. Verdicts over the range are 65
  `checked`, 4 `needs_jeff` and 4 `corrected`. 0267 and 0268 supersede the
  two zone-from-memory sign-offs. That is 64/3/4 over the 71 lines, as the
  lesson says.
- **Study header:** 149 lines stand under
  `vpa_end_stop_v2_blade_pitch_at_the_stops`, re-derived from the scratch
  root's `checklist.json`. Two of the three new `needs_jeff` lines are among
  them, and face A is not.
- **Lesson arithmetic, re-derived from its own tables:**
  - 71 rows; 64/4/3;
  - the minutes sum to 22.75, median 0.19, mean 0.32;
  - the exceptions take 11.33 of 22.75 minutes (49.8%);
  - 71/21.2 = 3.35 lines a minute; 4/71 = 5.6 corrections per hundred lines.
  - Base and plate columns: the plate's 55% re-derives as (9.94 + 1.10)/20.0.
    The base's 40% re-derives as the non-`checked` 12.57, plus the two named
    investigations (1.36 + 1.23), over 38.08.
  - The blade count: 45 − 2 + 1 = 44.

## The mandatory checks (one new value, three zones)

1. **Traces to a document.**
   - `NAS8702-8716.pdf` sha256 `947b97bf…4865` matches the citation.
   - Sheet 3's text layer at bbox `[117.0, 637.2, 522.9, 648.0]` reads, word
     for word: "CONCENTRICITY: CONICAL SURFACE OF HEAD TO "ØD" WITHIN .003 FIM."
   - It is a family-wide note in the NAS8702-NAS8716 NOTES list, and NAS8703
     is in the family.
   - The cited spec-library event exists
     (`docs/spec_library/events/0013_…`, `concentricity_rule`, traced).
   - Half the FIM as a radial offset is a derivation, so `inferred` is the
     honest label. `kind: spec` with `runs: []` is correct for a spec.
   - Zones: computed with `build_viewer_crops.page_native_grid` + `zone_cell`
     on the cited exports (215071-C `39669690…`, 213861-002 `9d5c6e7b…`, both
     re-hashed and matching). They give F8, E7 and C7 exactly as written, and
     the text layer in each bbox reads 64.030 / 14.288 / 14.288.
2. **Signs.** No term list changed. The new band is a symmetric radial offset
   on an edge no study row reads.
3. **LMC/MMC.** None carried; not applicable.
4. **RSS.** No check changed. The lesson's before/after comparison covered
   38,987 study numbers with none moved. The re-pointed propagation tests
   (below) agree.
5. **Nominal inside min/max:** 0 within ±0.0381.
6. **Cotter/castellation.** The edge is head-to-shank concentricity, not grip,
   so this check does not apply. The arm bolt's two-tab station stays
   `needs_jeff` under F11.
7. **Ratio for this diff:** 0 traced / 1 inferred / 0 untraced, out of 1 new
   value. Nothing was added to a gap list, because nothing untraced was added.
   The three zones sit on `traced` citations that already existed.

The new pin in `test_topology.py` cites its source (NAS8702-8716 sheet 3
note /5/) in the docstring and the set comment.

## Tests

Pre-merge risky subset (in the worktree, on the merged tree; the merge was a
fast-forward):

- `tests/test_tolerance_stack.py`, `test_topology.py`,
  `test_topology_projection.py`, `test_viewer_projection.py`,
  `test_provenance.py`, `test_thermal_exception_list.py`,
  `test_claims_registry.py`, `test_model_review.py` and `test_kinematic.py`:
  **691 passed**.
- `tests/test_body_propagation.py` and `tests/test_zone_rules.py`, re-pointed
  at the scratch root by a pytest plugin: **184 passed, 0 skipped**. The
  overlay requires this for a v2 edge change.
- Viewer fast tier, `--repo C:/workspace/tolstack/data/scratch/lt1212/after`:
  **645/645**. The scratch root was built from `abdee784`, and every
  projection paired with this tree.
- Annotate fast tier: 344/344 with 2 `[real]` skips. Armed with the scratch
  root's `topologies.json`: **346/346**.

I reused the tactical's scratch root rather than building my own. It was
built from `abdee784`, and the commits after it touch only `docs/issues` and
`docs/sessions`. The runner's freshness line paired every projection.

Post-merge:

- **Whole browser tier,** `--repo` the scratch root: **55/56**, 3837 s. The
  runner wrote its own ledger row, `merge` tier, tree `ccb612cf`.
  - The red suite was "3D pane follows the selection" (29/32: the chain-study
    nav click leaves sweep mode). That is the known whole-tier flake.
  - The same suite alone, straight after on the same root: **32/32**.
  - A sighting is appended to
    `ISSUE_20261212_selecting_the_chain_study_in_the_nav_stays_in_sweep_mode_twice_then_passes.md`.
  - The diff touches no viewer or annotate code.
  - The tier is over its 30-minute budget. The measurement is appended to
    `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.
- **Witness gate,** `--changed-since d2aa9ce5 --budget-min 10`: **1/1
  witnessed** (`opening a row selects its element in the grid`), 71 s, exit 0.
  The tactical's four `--only` witnesses next to the suite edit were 4/4.
- **Default tier,** review worktree, after the merge:
  - 2 failed, 3295 passed, 26 skipped, 5 deselected, in 720 s. It is over
    budget by 2m00s; the ledger row is recorded, and the measurement is
    appended to the default-tier budget issue.
  - The 2 failures are the documented worktree reds, the viewer and annotate
    JS-suite wrappers. Both are green when armed (above).
  - The 26 skips are `[real]` checks that refuse the main checkout's
    master-built projections: contact suggestions, zone_rules frames,
    callout-links, and one uninstalled fixture. Body propagation and
    zone_rules were run re-pointed (above).
  - This repo's conftest prints no contention header lines.
- **Data:** no new files in `data/inbox/model-review` (still ending at 0268)
  or in `feature-identity` (still ending at 0211). The main checkout is clean.

## Findings

No blockers.

**Accepted scope crossing (not a finding):** `scripts/run_viewer_browser_tests.mjs`
is inside the handoff's `scripts/` fence. The crossing is one function of a
test harness. It applies the fix
`ISSUE_20261210_the_checklist_browser_suite_needs_an_unsigned_feature_…` had
already recommended, and without it the suite would have failed because the
work succeeded. The fix does not make the checks vacuous:

- `boss` is removed from `signedLines`. If the route filter failed to apply,
  "every line the served log does not name reads not checked" would go red.
- The four neighbouring guards were witnessed.

The lesson discloses the crossing.

**Nits / observations (no action needed):**

- The sign-off for `pitch_arm_bolt_head_to_shank` answers
  `crop_shows_the_callout: yes` against a whole-page crop of the notes sheet.
  For a one-page notes sheet with no zone grid this is acceptable. It is the
  same "whole-sheet crop" shape the lesson's case 1 names.
- The lesson's four "questions left unclear" were new, and only in the lesson.
  I appended them to
  `ISSUE_20261211_the_hit_list_questions_miss_the_same_four_cases_two_bodies_running.md`,
  so they keep an owner after Complete.
- Reopening F11 and removing its `handoff:` back-link was correct. Otherwise
  Complete would have resolved it unfixed.
- The 213861 drawings are cited from drawing-checker's inbox, outside this
  repo, as the 215071-C citation already was. This was already true before
  this diff.

## Inline edits by the reviewer

None to the work. Review artifacts only:

- this report;
- an overlay entry (hit-list sign-offs are fingerprinted against the
  handoff's own corrections; recompute zones with the grid);
- appended sections on three existing issues, and a fourth on the hit-list
  questions issue.

## Note for the next reviewer

A hit-list handoff's DoD `list` is only meaningful **after** the merge. Before
it, every `corrected` line reads `not_checked` on the base tree.

## Landing

Landed on `integration` as a fast-forward
(`git fetch . review/the_last_three_bodies_are_worked_down_the_hit_list:integration`,
`d2aa9ce5..fec17d7f`). `handoff/…` is an ancestor of `integration`.

**Blocked:** the auto-mode classifier refused `git push origin integration`
with `[Sensitive Information Leakage]`. The push is left for the operator or
for dispatch at Complete. The branch deletion was refused, as expected,
because a worktree still holds the branch.
