---
type: review
handoff: docs/sessions/active/HANDOFF_20261202_the_december_2_rulings_are_entered.md
reviewer: agent
date: 2026-12-03
verdict: REQUEST CHANGES
blockers: 2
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
