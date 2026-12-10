---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md
reviewer: agent
date: 2026-12-10
verdict: APPROVE
blockers: 0
---

# Review 2026-12-10: a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form

**Verdict: APPROVE.** No blockers. One should-fix design question is filed for
strategy, plus one low design issue.

## What was reviewed

- Branch `handoff/a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`,
  three commits (`18150c93`, `000f94c1`, `ab57293b`), against `integration`
  `df63be12`. The work was not already in `integration`.
- This is the first run. There is no earlier review report on this branch, and
  every lesson and issue file arrives as `A`, or as `M` with an appended section.
- The merge is `fde89a66`. It conflicted only in
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`:
  integration's `a_ruled_band_waits_on_a_rule_not_a_drawing` addendum against
  this handoff's addendum. Both are independent dated measurements, so I kept
  both. I checked for leftover markers and found none.

## Deliverables against the handoff

1. **The tick never rejects a set the form did not show.** Met.
   `AA.planEditCommit` takes `unshown` and `untouched`. With faces standing on a
   mesh that did not pair, an emptied or untouched set writes only the
   dismissals. Every writing path goes through the pane's `edit ok`, so one
   guard covers them all. I traced the callers: the shell's `formPress(["edit","ok"])`
   (`topology_app.js:2390`, used by the tick, Enter and Next) and the pane's own
   `AA.exec(["edit","ok"])` (`app.js:8286`). The only other let-go writer is
   Unbind (`app.js:3603`), which is the explicit let-go.
   `editSnapshot.changed` also reads idle there. The fast check pins all four
   arms, and its mutation spec witnesses it.
2. **A standing proposal on another mesh is shown.** Met, option (a) as decided.
   Three things carry it:
   - `AA.twinFaces` with `VA.faceMatches` (the restating rule's `sameFace`,
     exported, not re-spelled);
   - a "mesh" line that re-arms the form (`rearmOn`);
   - `editPlanFaces`, which writes the faces they twin.

   The sites are named in the lesson: the set line, Suggested, Next's walk, the
   derived view (`viewFaces`) and the tick's idle state. Those left alone are
   filed in `ISSUE_20261210_what_a_set_on_another_mesh_of_the_part_still_does_not_reach.md`.
3. **Walk.** Shots are present. I re-checked the scratch events in
   `data/scratch/mesh1210_firstpass/` (0211–0217) field by field: each verdict,
   `ratifies`, `supersedes` and face set is as the lesson states. I then folded
   that log in Python (`fold_with_models`) and confirmed the lesson's
   end-states:
   - every feature reads `one` or `set`;
   - 0195 stays open, because of the defect pass;
   - 0198 stays open, because of Esc;
   - 0010 and 0013 stay open on the upper sphere, as the follow-up issue says.

   Jeff's live log has no event past 0210, so the walk did not write to it.

### The twin table, re-derived

I re-ran the pairing in Python against the main checkout's manifests (area and
centroid within 1e-3):

| proposal | drawn mesh | twins |
|---|---|---|
| 0189 | `bb3745d2` | 4156→4033, 4157→4034 |
| 0194 | `bb3745d2` | 1079→{1079, 6432} |
| 0190 | `bb3745d2` | 1072→{1072, 6413}, 1073→{1073, 6415} |
| 0195 | `b221f534` | 26→104, 27→105 |
| 0196 | `b221f534` | 62→140, 63→141 |
| 0197 | `afcc3c14` | none |
| 0198 | `afcc3c14` | none |

This matches the lesson's table exactly, including the coincident solid-2 and
solid-17 pairs.

## Checks

- **Tolerance-stack mandatory checks 1–7** (provenance, signs, LMC/MMC, RSS,
  nominal in band, quantised hardware, traced ratio): not applicable. The diff
  carries no stack, topology or spec-library data, and it changes no element,
  band or citation.
- **A new guard was seen failing.** There are two new annotate checks, and each
  has a spec. The tactical's `--only` run reported 4/4 witnessed. This review's
  witness gate result is below. `DECLARED_GUARDS` annotate moved 341→343 with a
  new digest, and the specs exist, so the pin was not just raised.
- **Re-anchored spec** `browser__real-and-the-form-opened-again-has-nothing-to-write__c4489958`:
  its `find` now matches the new `changed:` line. Only the anchor moved; the
  mutation is the same.
- **An identity key narrower than the thing it identifies.** A twin is chosen by
  area and centroid alone, so two coincident faces collide (design blade solids
  2 and 17). The diff handles that collision explicitly with "own id first,
  else lowest, a drawn face twins one face", and pins it with a test
  (`its own id` / `else the lowest`).
- **A fix that re-opens a settled question.** It does not re-open the 2026-12-09
  revert (arming blade 1's mesh at the posed occurrence). That mesh is opened
  only when its line is taken, and without framing unless the reader asked for
  framing.
- **The lesson's arithmetic.** The test counts hold: annotate went 341→343 and
  the guard pin is 343. The event ids and the twin table were re-derived above.
- **The surface.** A faceless line lights nothing (`nav.js`). That fixes a hover
  error banner the walk found.

## Findings

### Should-fix (filed, not blocking)

1. **A twinned accept moves a pitch-link feature onto the instrumented mesh.**
   - **Where:** `editPlanFaces` (`apps/annotate/app.js`).
   - **What happens:** to satisfy Python's ratify rule, the tick writes the
     proposal's mesh. Accepting 0195 or 0196 therefore moves a feature Jeff
     bound on the design link (213862-002) onto 546293-002, `99d065c9`. Jeff's
     2026-10-01 ruling (`ISSUE_20260930_blade_1s_pitch_link_is_the_instrumented_546293_002.md`)
     says that mesh "is not the geometry to show". The lesson records the
     decision but does not mention the ruling.
   - **Consequences:** the scene's bound marks and the per-occurrence fits then
     follow the instrumented mesh.
   - **Why it is not a blocker:** this is a design choice the handoff did not
     specify, it is recorded, and it acts only on Jeff's own tick.
   - **Filed:** `ISSUE_20261210_accepting_a_twinned_pitch_link_correction_moves_the_feature_onto_the_instrumented_mesh.md`
     (med, `audience: strategy`). It recommends writing the drawn twins and
     answering the proposal by a twin-aware rule.

### Nits / design (filed)

2. The new line reads `on 546293-002 · 2 faces` with no everyday name, because
   part names have no row for 546293-002. Filed as
   `ISSUE_20261210_design_the_on_another_mesh_line_names_blade_1s_link_by_number_alone.md`
   (low, design).
3. Shot `08_lower_race_bore_reopened_unshown.png` is cropped above the Suggested
   list, so the `bound` line the lesson describes is not visible in it. No
   action needed: the lesson's text and shot `05` show the line kind.

Inline fixes: none, apart from resolving the merge conflict described above.

## Tests

**Tactical record.** The tactical session ran:

- the default tier, worktree: 1 failed (the node-fs wrapper), 3225 passed,
  675 s, on the ledger;
- both fast tiers, armed;
- browser `--only` for two suites;
- witness `--only`: 4/4.

The record is consistent with the diff, so I gave it the benefit of the doubt.

**Pre-merge risky subset, on the merge (no conflicts in code), all green:**

- `pytest -q` over 13 files, 451 passed:
  - `tests/test_js_python_vocabulary.py`
  - `tests/test_js_vocabulary_is_generated.py`
  - `tests/test_feature_identity.py`
  - `tests/test_part_mesh_aliases.py`
  - `tests/test_mutation_witnesses.py`
  - `tests/test_viewer_readme_doc_facts.py`
  - `tests/test_viewer_deep_link_contract.py`
  - `tests/test_tolerance_stack.py`
  - `tests/test_provenance.py`
  - `tests/test_thermal_exception_list.py`
  - `tests/test_claims_registry.py`
  - `tests/test_feature_views.py`
  - `tests/test_architecture_inventory.py`
- `node apps/annotate/run_tests.cjs`: 341/341, with two `[real]` checks skipped.
  The skips are the worktree fallback to a master projection that differs in
  `tolerance_stack/zone_rules.py`, an integration change that is not part of
  this diff. Armed below.

**Scratch root.** `data/scratch/rv1210m` was built from `fde89a66` (clean).
All nine builders exited 0, every stamp reads `dirty: false`, and it has
`venv-win` and `node_modules` junctions.

**Post-merge results:**

- `node apps/viewer/run_tests.cjs --repo <root>`: **634/634**. The projection is
  paired at `fde89a66`.
- `node apps/annotate/run_tests.cjs`, with the root's `topologies.json` copied
  into the worktree and then removed: **343/343**, no SKIP.
- Default tier, review worktree:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
  gave **2 failed, 3202 passed, 23 skipped, 4 deselected in 653 s**. The two
  failures are the worktree-only wrappers. The viewer wrapper needs a projection
  in the worktree. The annotate wrapper hits the same two `[real]` skips as
  above, and both tiers are green armed. It is over budget by 0m53s; the ledger
  row is recorded and the open `suite_over_budget` issue has an addendum.
  - Contention header lines: this repo's conftest does not print them.
  - `data/` was not modified: the walk lives in `data/scratch/` and the live
    log has no event past 0210.
- **Whole browser tier:**
  `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv1210m`
  gave **54/54 browser checks passed, exit 0**. It recorded its own ledger row
  (`merge`, 3399 s, tree `e623ee5f`). That is over the 30-minute budget, and an
  addendum is on the open
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.
- **Witness gate:**
  `node scripts/run_mutation_witness_tests.mjs --repo <root> --changed-since integration --budget-min 10`
  gave **12/12 witnessed, 12 of 29 reached, 17 left to the sweep (budget),
  exit 0**, in 597 s (self-recorded). Both new specs were witnessed (`98dba182`
  #1 and #2, `654fd814`). The re-anchored `c4489958` was among those left to the
  budget, so I ran it alone with `--only "[real] ...and the form opened again
  has nothing to write"`: **1/1 witnessed** in 6m26s.

## Note for the next reviewer

`test_annotate_js_suite_is_green` is red in any worktree off this
`integration`. The cause is that integration's `tolerance_stack/zone_rules.py`
differs from master's projection stamp, which makes two `[real]` checks SKIP.
To arm them, copy a scratch root's `topologies.json` into the worktree, as the
overlay's `apps/annotate/` row says.
