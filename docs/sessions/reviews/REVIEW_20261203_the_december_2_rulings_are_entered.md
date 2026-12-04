---
type: review
handoff: docs/sessions/active/HANDOFF_20261202_the_december_2_rulings_are_entered.md
reviewer: agent
date: 2026-12-03
verdict: APPROVE (round 2)
blockers: 0
---

# Review: the December 2 rulings are entered

**Branch:** `review/the_december_2_rulings_are_entered`.
- The handoff branch `handoff/the_december_2_rulings_are_entered` is merged, and so is `integration` at `3ea8d2ed`.
- The merge commit is `c8125bfc`, tree `4817cf35`.
- **Nothing was landed on `integration`.**

**This is a relaunch.** The prior attempt's commit `b2aa5ceb` filed two issues and one overlay entry, and wrote no report. Nothing it did is redone here:
- `ISSUE_20261202_design_a_ruled_rows_preview_prints_a_lessons_file_name_and_spec_event_ids.md`
- `ISSUE_20261202_the_ruled_confidence_word_is_paired_with_nothing_and_the_spec_library_admits_it.md`
- the overlay entry in `docs/prompts/REVIEW_AGENT.md`

## Summary

The handoff's own work is careful and its provenance holds up.
- All 18 `ruled` citations quote Jeff verbatim.
- Every cited sha re-hashes.
- The two drawing-checker runs match their input PDFs.
- The NAS values agree with the PDFs.

**What fails is the merge with integration.** Integration's `a_shaft_held_at_two_places_takes_its_axis_from_both` landed after the tactical last merged integration (`be0b3e64`). Two of its `[real]` results on v2 do not survive this branch's new parts:

1. The clocking holes no longer derive.
2. The mount-height row derives under a rule its test does not expect.

Neither fix meets the three inline-fix prongs, so both go back to the author.

## The merge

- **Handoff into review:** clean.
- **Integration into review:** one conflict, in `docs/issues/ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`. Both sides appended a dated section at the end. Both are kept, in date order:
  1. the handoff's "2026-12-02 — what landed";
  2. integration's "Addendum 2026-12-02 (a_shaft_held…), question 5".

  No marker lines remain.

## The seven mandatory checks

### 1. Every tolerance traces to a specification or drawing callout: PASS

**Ruled citations.** All 18 have `kind: "assumed"` and name the forge note as `document`. Each `note` quotes Jeff's words verbatim; checked against the note, ruling by ruling. None has a `callout`.

**Spec-library events.** 0013 (NAS8702-8716 Rev 2), 0014 (NAS6303-6320 Rev 4) and 0015 (NAS1151-1158). Each event's `sha256` re-hashes against its PDF in `data/inbox/specs/`. I checked these values against the PDF and its renders:
- the DU8 shank and its band;
- the NAS6304 shank;
- the NAS1153 shank.

**Drawing citations.** Two drawing-checker runs; both runs' input shas match the PDFs in drawing-checker's inbox:
- 211395-007-A: run `20261202_164248_211395-007-A`
- 213399-016-A: run `20261202_164338_213399-016-A`

The fillet's profile of 0.04 to B becomes a ±0.02 radial band. The derivation is stated on the row, as the handoff requires, and 64.984 is not a stack term.

**Ruling 6.** It was extended from the handoff's 7 rows to 12. The lesson discloses this. Every added row is the same class Jeff ruled on ("without numbers we should assume zero eccentricity"): a race ball centre with no numbers. I accept it.

No `traced` label sits on a value without a document behind it.

### 2. Signs on every path term: PASS (no stack term changed)

No stack JSON under `docs/tolerance_stacks/` or `data/inbox/tolerance_stacks/` changed. The topology rows carry the direction in `sign` and the size in `coefficient`. The v2 study's totals are pinned by `tests/test_kinematic.py`, and its updated expectations pass on the merge.

### 2b. Coherent material corners: N/A

No stack fold changed.

### 3. LMC/MMC direction, per element: N/A

No `lmc`/`mmc` field was added or edited.

### 4. RSS actually computed: PASS

`fold()` is untouched. The study's RSS figures come from the one combiner and are pinned in `tests/test_kinematic.py`, which is green on the merge.

### 5. Nominal inside its own min/max: PASS

Every new `traced` band holds its nominal: the NAS8703 DU8 shank, the NAS6304 shank and the NAS1153 shank as the events transcribe them, and 213399-016's 82.515 ±0.01. Each was compared with its PDF.

Each ruled zero-width value has min = nominal = max. The builder's `zero_width` gap and its `no_tolerance_recorded` gap now exempt ruled zeros only (`RULED_CONFIDENCE` in `scripts/build_topology_projection.py`). An untraced zero still raises the gap.

### 6. Quantised constraints (cotter/castellation): N/A

The cotter pin, nut and grip were skipped by the burndown decision ("Skip the nut, the cotter pin and the grip length"). No castellation enters a stack.

### 7. Traced / inferred / untraced ratio

I computed this with `tests/debug_report_tolerance_stacks.py --ratio`. It is unchanged by this branch:
- **Seeded stacks:** 5 traced / 12 inferred / 9 untraced, out of 26 element instances.
- **All stacks:** 30 traced / 16 inferred / 15 untraced, out of 61 element instances.

The v2 topology's values, which the stack ratio does not cover:

| | traced | inferred | ruled | untraced |
|---|---:|---:|---:|---:|
| before (`9fc8118a`) | 63 | 10 | — | 1 |
| after (merge) | 77 | 12 | 18 | 1 |

`ruled` is never counted as traced.

## Also verified

**The new confidence word.** `ruled` is one constant in each place it is used:
- `CONFIDENCES` in `tolerance_stack/stack.py`;
- `CONFIDENCE_ORDER` in `scripts/build_viewer_projection.py`;
- `RULED_CONFIDENCE` in `scripts/build_topology_projection.py`;
- `vocab.gen.js`, regenerated;
- the SOP's new "A ruling" section and its table row.

The `apps/viewer/viewer.js` edit (`CONFIDENCE_LABEL`, `CONFIDENCE_WORDS`) is inside the fenced `apps/`. It is disclosed, and the generated table requires it. The one literal tuple in `tests/debug_report_tolerance_stacks.py`, and the absence of any pairing test for `ruled`, are the prior attempt's second issue.

**Issue statuses.** Both issues the handoff required resolved now carry a `resolution:` line:
- the tipping-band issue;
- the NAS8703 remainder.

The mount-end, pitch-arm and standard-part issues each carry a dated line saying what landed and what is open.

**The NAS1153E14D mesh.** The lesson's "Why NAS1153E14D had no mesh" explains it, and `ISSUE_20261202_three_fasteners_jeff_named_have_no_mesh_because_no_extraction_run_asked_for_them.md` files it. No mesh was hand-built.

**The browser-suite change.** `29f74237` counts a body's overlays against the parts the scene can draw. The base's two new parts have no mesh. This is the honest count, and it is witnessed (below).

**CLAUDE.md.** No fact in it is made wrong by this diff.

## Test record

All runs were on a scratch checkout of the merge, at `C:/workspace/tolstack/data/scratch/rvd2` (`c8125bfc`, tree `4817cf35`):
- projections were rebuilt there with `scripts/rebuild_projections.ps1 -RepoRoot`;
- `data/` was copied from the main checkout;
- `node_modules` and `venv-win` were junctioned.

Jeff's live projection was not touched.

**Default pytest.** The command was `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`.
- Result: `1 failed, 3029 passed, 11 skipped, 4 deselected`, in 700 s.
- Recorded with `suite-time record`, which said **OVER BUDGET by 1m41s**. The measurement is appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`; I did not open a twin.
- **The one failure** is `test_viewer_js_suite`, which is the viewer tier's 2 fixture-drift reds (next item).
- **Ten of the skips** are the `[real]` tests in `test_body_propagation.py` and `test_zone_rules.py`. They hard-code main-checkout paths (`DATA`, `FRAMES`, `SWEEP`, `FIRST_CUT`) and refuse the main checkout's stale frames, which were built from `151443f7`. That refusal is correct, so these skips are not passes. The next item but one covers them.

**Viewer fast tier: 622/624.** The 2 reds are integration's known fixture drift, which comes from `3a802fc1`:
- `by_topology_node` and `unresolved_topology_node`;
- the node `size`, `size_crop_key` and `size_gap` fields.

It is filed twice, once on each side. I appended a pointer to the twin, `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`, on `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_keys_the_size_handoff_added.md`.

**Annotate fast tier: 335/335.**

**The two `[real]` modules, re-pointed at the scratch root.** I used a scratchpad pytest plugin that sets the four module paths. The tree was not edited.
- `test_body_propagation.py` + `test_zone_rules.py`: **1 failed, 118 passed, 1 skipped.**
- The failure and the skip are the two blockers below.

**Whole browser tier: 51/52, 990 checks, 3303 s.** The ledger row is at 2026-12-03T21:46:56Z, with 0 s of slot wait. That is over the 30-minute budget, and the measurement is appended to `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.
- The red is "the right-click menus", sub-check "[real] a feature with one suggestion and nothing bound offers Bind the suggested faces…". The tree's accept wrote `[]`; the form's tick wrote one `bound` event that ratifies `proposal-0030-piston_head_upper_thickness-to`.
- Re-run alone on the merge, it is red again in the same way, so it is not a flake.
- On integration alone it is red the same way, so it is integration's ("Not this branch's: the right-click red", under Findings).

**Witness gate.** The command was `--changed-since integration --budget-min 10 --repo C:/workspace/tolstack/data/scratch/rvd2`.
- Ran 672 s, after 677 s of slot wait.
- 12 selected, 10 reached, 4 witnessed, 2 left to the sweep (budget).
- The 4 witnessed include the branch's own changed guard, `[real] a body selected lights every part it holds…`, WITNESSED in 7m45s.
- The 6 `NOT WITNESSED` are all fast entries reading "the tier was red before the mutation, so nothing was proved". The viewer fast tier is red before any mutation because of the 2 fixture-drift reds above, so the 6 are not decays. They are the gate's known reading on any root whose viewer fast tier is red.
- Exit 1 for that reason only.

**Contention headers.** This repo's pytest prints no contention header lines, so there were none to read.

## Findings

### Blocker 1: the clocking holes no longer turn the arm

**What happens.** On the merge, v2's sensitivities row `pitch_arm_bore_to_clocking_holes` is `gap` / `unresolved_loop`, with this detail:

> clocking_bolts_nas6304u10d is held by ['blade_root', 'pitch_arm'], in no shape the rules know…

On integration, the same row derives at 57.2958 deg/rad: the clocking holes turn the arm one degree of pitch per degree. That was item 6 of the shaft handoff.

**Why it matters more than one row.** `test_real_the_clocking_holes_turn_the_arm_one_degree_of_pitch_per_degree` (`tests/test_body_propagation.py:816`) **skips on a gap**. So this regression turns a passing guard into a skip, and the batch merge would see no red at all.

**Cause.** This branch authors the two NAS6304U10D bolts as one part, `clocking_bolts_nas6304u10d`, with two fastener-pattern fits: one to the blade root and one to the arm. The two-support rules have no shape for a fastener pattern held by two bodies. Before the bolts were a part, the arm-to-root clocking was one interface, and the rules resolved it.

**What I suggest.**
1. Merge integration into the handoff branch.
2. Then either teach the rules that a bolt pattern held by two bodies is the pattern between them, or model the bolts so the clocking interface stays one fit with the bolts' shank as its band. Which of the two is a design decision, and it is not mine to make inline.
3. Either way, `pitch_arm_bore_to_clocking_holes` must derive again.
4. The test should fail rather than skip when that row is a gap on v2, since the row is the point of the test.

### Blocker 2: the mount-height assertion is stale

**What happens.** `test_real_the_mount_bore_reaches_the_tangential_links_ball` (`tests/test_body_propagation.py:770`) **fails** on the merge. `tan_link_mount_height` now derives as `support_shift` with a `disk` zone of radius 0.1. The test asserts `axis_tube`.

**Why.** The burndown's option A runs the NAS1153E14D screw through two cheeks: the sealed bushing and the new 214936-002 countersunk bushing. The two-support rule now reads that as a shaft held at two places.

**What the numbers say.** The coefficient still agrees with the first cut (shift_2 −0.17242 against 0.172423). So the likely fix is to update the test's expectation. But the test asserts the zone's *kind*, and which kind is right is the author's to reason through:
- two cheeks a few millimetres apart give a short support base;
- a `disk` claims the axis cannot tilt.

The author should state that reasoning on the row or in the test.

### Not this branch's: the right-click red

- **On integration alone it is red the same way.** The baseline was integration `3ea8d2ed` in a detached scratch worktree, `data/scratch/rvd2_base`. Its projections were rebuilt there and its input data was copied from the merge's root. Running `--only "the right-click menus …"` there gave 11/12, the same sub-check failing, and the same `accept from the tree []`.
- **The branch does not touch it.** It touches neither the feature (`piston_head_upper_step_face`) nor the tree, nor anything about proposals.
- **Likely cause, not verified:** integration's `9ae998bc`. A `high` proposal now stands as an unchecked binding, so the suite's "nothing bound" premise no longer holds.
- **Filed as** `docs/issues/ISSUE_20261203_the_right_click_menus_trees_accept_writes_nothing_on_integration.md`.
- **The rework does not need to fix it.**

### Nits (already filed, not blocking)

- The two issues of the prior attempt (above).
- The fixture-keys issue now names its twin on integration.
- The default tier is over budget (deferred issue, measurement appended).
- The browser tier is over budget (deferred issue, measurement appended).

### Recurring

**A handoff that adds parts to a model and lands after a feature-layer handoff has to re-merge integration and re-run the `[real]` propagation tests.** Those tests skip in a worktree, and skip again on stale main-checkout frames. So a red caused by the new parts shows up only to someone who re-points the tests at a rebuilt root. That is how both blockers were found. This is added to the overlay's Recurring bugs.

## Verdict

**REQUEST CHANGES**, with 2 blockers, both from the merge with integration's two-support rules. The rulings themselves are sound. A re-review needs:
1. the handoff branch with integration merged;
2. `pitch_arm_bore_to_clocking_holes` deriving again;
3. the mount-height test reasoned and updated.

The scratch roots `C:/workspace/tolstack/data/scratch/rvd2` (the merge) and `rvd2_base` (integration) are left in place as evidence for the rework. Both are detached worktrees and can be removed with `git worktree remove`.

## Re-run 2026-12-03 (round 2)

Round 1 was **REQUEST CHANGES**, with 2 blockers. Both are closed below. This round is **APPROVE**, with no blockers.

**What was merged.** The handoff tip is `f619ab2e`. The tactical had already merged integration `0d0ba16d` into it (`b056ed84`), so `each_stop_is_a_contact_between_two_faces` is in. Merging it into the review branch hit one conflict, in `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`: this review's measurement and `each_stop`'s review's measurement were both appended there. Both are kept, in date order, and no marker lines remain. Merging integration again was already up to date. The tested merge is `f456eded`, tree `574d41b0`. Outside `docs/sessions`, `docs/issues` and `docs/prompts`, that tree is byte-identical to the handoff tip.

### The rework

There are three commits: `71e6f6b3`, `003ae7d5` and `695288bb`. The lesson's re-run section has the full record.

**Blocker 1 is closed.** The fix adds one gap edge, `pitch_arm_clocking_holes_on_blade_root` (`fastener_pattern`, from the root's clocking holes to the arm's), beside the bolts' two fits. With it, the arm is held `seat_pilot_pattern` again, and the clocking holes turn it.
- It is cite-or-gap clean. The edge carries no value and says why: its play is the bolts' two clearances, and the study already folds those. It is not a study row, so nothing is counted twice. Its note says where its value comes from.
- The author took the review's second option, re-modelling, over the first, teaching the rules. That kept `zone_rules.py` and `body_propagation.py` untouched while `each_stop` was active in them. The lesson tables the two variants it rejected, and why.
- `test_real_the_clocking_holes_turn_the_arm_one_degree_of_pitch_per_degree` now skips only on `no_frame`, which is live data that Jeff alone moves. Any other gap fails it, so the guard can no longer pass as a skip.
- The zone-rules pin of the broken `{seat, pilot}` shape now reads `{seat, pilot, pattern}`.
- These now count the new edge:
  - `test_model_view.py`'s v2 counts;
  - the blade body's within-body count (10);
  - `DAG_TOPOLOGY.md`'s inventory sentence (136 edges, 48 branch points, 36 grounded loops, 38 gap edges). That sentence's pairing test is green.

**Blocker 2 is closed.** The test now asserts `support_shift`, a `disk` of radius 0.1, and the screw's support note. Its docstring gives the reasoning round 1 asked for, and I agree with it:
- The disk is the bore as one support of a screw held at two places.
- The screw's tilt is carried by the line through the two supports' middles.
- What drops out is the bore's own tilt over its 3.4 mm length, which a screw held again in the far cheek does not follow.
- The shift coefficient is still the first cut's.

**Provenance.** The rework adds no value, so the round-1 count stands. The v2 values remain 77 traced, 12 inferred, 18 ruled, 1 untraced. The stack ratio is unchanged.

### Test record (round 2)

All runs were on the scratch checkout `data/scratch/rvd2`, moved to `f456eded`.
- **Input data:** re-copied from the main checkout, because Jeff's log had moved since round 1.
- **Projections:** rebuilt there.

**A first chain attempt was discarded.** When I refreshed the data I deleted `data/projections/.gitkeep`, a tracked file. The rebuild then stamped every projection `dirty: true`, and the `[real]` tiers refused them, correctly. I killed that run's browser runner and witness runner trees and cleared the runner's `tmp/` leftovers. I then restored the file and re-ran everything on a clean checkout. The results below are that second run only.

**The two `[real]` propagation modules, re-pointed at the scratch data:** **129 passed, 0 skipped.** In round 1 these were 1 failed, 118 passed, 1 skipped.

**Default pytest:** `1 failed, 3048 passed, 12 skipped, 4 deselected` in 675 s.
- `suite-time record` said OVER BUDGET by 1m15s. The measurement is appended to the deferred `ISSUE_20261022_…`.
- The failure is `test_viewer_js_suite`, the inherited fixture drift.
- 11 of the skips are the two hard-coded `[real]` modules on the main checkout's stale frames. The re-pointed run above covers exactly those.

**Viewer fast tier: 622/624.** The 2 reds are the inherited fixture drift. **Annotate fast tier: 335/335.**

**Whole browser tier: 51/52, 990 checks, 3293 s.** The ledger row is at 2026-12-04T01:50:48Z, with slot wait 0. It is over budget, a measurement already filed today on the deferred issue.
- The one red is the right-click menus tree-accept sub-check. It is red on integration alone too.
- It is filed as `ISSUE_20261203_the_right_click_menus_tree_accept_check_is_red_on_the_live_log_the_premise_keeps_a_high_proposal.md`, by `each_stop`'s review. This review's twin issue is closed as its duplicate, and the integration-alone baseline is appended to it.

**Witness gate:** `--changed-since integration --budget-min 10`, 552 s.
- 12 selected, 10 reached, 4 witnessed, 2 left to the sweep.
- Exit 1, for the 6 `fast__` entries whose tier was red before the mutation. That is the inherited viewer fixture drift, which also leaves the default tier red.
- `each_stop`'s APPROVE recorded the same shape (23 such entries) and the same reason.
- The branch's own changed browser guard was witnessed in round 1, and that guard has not changed since.

**Contention headers.** This repo's pytest prints none.

### Verdict (round 2)

**APPROVE.** There are no blockers. The open items are all filed and none is this branch's:
- the fixture drift, filed twice;
- the right-click premise;
- the default tier and browser tier over budget;
- round 1's two issues on the ruled word and the ruled rows' Preview.

The scratch checkout `data/scratch/rvd2` is left in place as the tested tree. The round-1 baseline worktree `rvd2_base` has been removed; its log `data/scratch/rvd2_base.rightclick.log` stays.
