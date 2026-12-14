---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_the_pitch_plate_is_worked_down_the_hit_list.md
reviewer: agent
date: 2026-12-11
verdict: APPROVE
blockers: 0
---

# Review: the_pitch_plate_is_worked_down_the_hit_list

The branch is `handoff/the_pitch_plate_is_worked_down_the_hit_list` at tip
`e85da33f`, with 3 commits. `integration` had not moved since the branch was
cut (merge base `b211f301`), so the merge fast-forwarded with no conflict.
This is the first review of this handoff: `review/<slug>` carried no prior
commits, and no `REVIEW_*` for this slug existed.

## What the work is

The pitch plate's 100 hit-list lines of `vpa_end_stop_v2` are signed through
`scripts/review_model.py`: 84 `checked`, 16 `corrected`, 0 `needs_jeff`.
Those are events 0096–0195 in the main checkout's gitignored
`data/inbox/model-review/`. The corrections in
`docs/topologies/topology_vpa_end_stop_v2.json` are:

- eleven new cited sizes;
- one view name;
- four NAS6403 shank spans, moved from "open" to `per_length` straightness;
- six gap notes refreshed.

Three test pins moved with them. The lesson records the rate. One issue was
set back from `triaged` to `open`, and the default-tier measurement was
appended to the budget issue.

## Provenance audit (the mandatory checks)

**1. Every new value traces to its document. PASS.** I read every new drawing
band off the cited PDF's text layer, at the cited bbox, with
drawing-checker's pymupdf:

| node | text at the bbox | sheet / zone | verdict |
|---|---|---|---|
| `pitch_plate_link_straight_bushing_bore` | 5X ⌀ 8.520 ±0.008, ⌖⌀0.03Ⓜ GⓂ 5X INDIVIDUALLY | 215735-A sh 2, B9 | matches. On a render the box sits in column 9, row B |
| `pitch_plate_tan_link_straight_bushing_bore` | 3X ⌀ 8.520 ±0.008, ⌖⌀0.03Ⓜ FⓂ 3X INDIVIDUALLY | 215735-A sh 2, D4 | matches. The digits sit on the D/E line, just inside D; the lesson's D4-not-D3 note is right |
| `{pitch,tan}_link_straight_bushing_od` | ⌀ 8.506 ±0.016, datum A | 214820-002 A.1 sh 1, C7 | matches |
| `{pitch,tan}_link_straight_bushing_bore` | ⌀ 4.826 +0.038/0.000 | 214820-002 A.1 sh 1, D7 | matches |
| `piston_body_head_locating_boss` | ⌀ 40.000 0.000/-0.016 Ⓜ | 214700-002 sh 2, F5 | matches |
| `piston_head_lower_pilot_bore` | ⌀ 40.000 +0.025/0.000 | 214699-002 sh 1, F6 | matches; the crop also shows ⊥ ⌀0.2 A and datum B |
| `piston_head_upper_pilot_bore` | ⌀ 40.000 +0.025/0.000, ⌖⌀0.02Ⓜ A B | 214698-002 sh 1, B6 | matches |

- **The export shas re-hash.** All five PDFs re-hash to the cited sha256
  (215735-A `a06526c2…`, 214820-002 `2d6fdedd…`, 214700-002 `795b557e…`,
  214699-002 `3960b56f…`, 214698-002 `512597e9…`).
- **The NAS6403 values match library event 0007**
  (`20261122-…-u14d`), which carries both U11D and U14D:
  - `shank_dia` .1895/.1890 in = 4.8133/4.8006 mm, exactly;
  - `shank_straightness_BB` .0040.

  The two new shank sizes repeat their sibling `…_at_race` nodes' size and
  citation. The four `per_length` blocks repeat the NAS6304/NAS1153
  precedent.
- **The view correction holds.** drawing-checker's run
  `20260904_181232_214700-002-A` names a "Side View" region on sheet 2, apart
  from SECTION A-A.
- **Confidence is honest.** Every new size and rate is `traced` against a
  printed band. No `parts_list` or `workbook` citation was added.

**2/2b. Signs and coherent corners. PASS (nothing in reach).** No path term
or fold changed. I built the merged tree into a scratch root and compared it
against the tactical's baseline, built from `b211f301`:

| file | numbers compared | numbers that differ |
|---|---:|---:|
| `kinematic_studies.json` | 28,061 | 0 |
| `results.json` | 2,325 | 0 |
| `sensitivities.json` | 4,448 | 0 |
| `frames.json` | 2,391 | 0 |

This reproduces the lesson's "no study row moved".

**3. LMC/MMC. PASS.** The diff adds no `lmc`/`mmc` fields. Each size stores
min and max as printed.

**4. RSS. PASS.** Untouched, and the figures are identical.

**5. Nominal inside its own min/max. PASS.** For each size the nominal is the
printed basic size, at an edge for the one-sided bands:

| size | nominal | band |
|---|---:|---|
| plate straight bushing bores | 8.52 | 8.512–8.528 |
| straight bushing OD | 8.506 | 8.49–8.522 |
| straight bushing bore | 4.826 | 4.826–4.864 |
| bolt shank at the straight bushing | 4.8133 | 4.8006–4.8133 |
| locating boss | 40 | 39.984–40 |
| pilot bores | 40 | 40–40.025 |

**6. Quantised hardware.** Not applicable.

**7. Traced ratio.** The diff adds only traced values; the claim guards run
in the default tier (below).

## Also verified

- **Sign-off state.** With the merged topology, `review_model.py list
  --body pitch_plate` shows 84 `checked` and 16 `corrected`, with no
  `not_checked`. The builder prints `264 lines, 192 signed, 0 wrong, 2 need
  Jeff`. That is the DoD's 194 counted the way the lesson counts it (192
  signed + 2 with Jeff).
- **No line of another body was un-signed.** I listed every v2 line twice
  against the same event log: once with integration's topologies, once with
  the merged ones. Every non-plate row is identical; only the 12 plate lines
  whose fingerprint the corrections changed differ (180 → 192). Lines already
  signed by the base body stand.
- **The sign-off events.** All 100 events are `recorded_by
  agent:the_pitch_plate_is_worked_down_the_hit_list`. Every `checked` answers
  only `yes`/`does_not_apply`, and every `corrected` carries `before: …;
  after: …` in `what`.
- **Fences held.** The diff touches nothing in `apps/`, `tolerance_stack/`,
  `scripts/` or v1's topology. The ten copied edges are untouched, and
  `test_real_the_ten_copied_edges_carry_v1s_dimension_exactly` is green.
- **The issue edit is right.** `ISSUE_20261210_the_checklist_browser_suite_…`
  was triaged into this handoff, but its fix sits in fenced `scripts/`.
  Removing the `handoff:` back-link and setting `status: open` stops
  Complete from resolving it unfixed. The suite's premise still holds:
  30 unsigned four-question features remain, and the whole browser tier below
  ran with the new sign-offs in its root.
- **The tactical's full-suite record is consistent with the diff.** It
  records `6 failed, 3285 passed`: the two worktree JS wrappers plus four
  pins, then the pin commit and 492 passed on the touched files. I took that
  record on trust per the cadence.

## Tests

- **Pre-merge risky subset** (`test_tolerance_stack`, `test_topology`,
  `test_topology_projection`, `test_viewer_projection`, `test_spec_library`,
  `test_model_review`, `test_kinematic`): **707 passed**, 100 s.
- **Scratch root** `data/scratch/rv1211/`: nine builders run from the merged
  worktree (`e85da33f`), feature identity included, with the inbox logs
  freshly copied from the main checkout.
- **Viewer fast tier**, `--repo` the scratch root: **645/645**, every
  projection paired at `e85da33fdc86`.
- **Annotate fast tier** with the scratch root's `topologies.json` copied in:
  **346/346, no SKIP**. The tactical's lesson quotes `--repo` for this runner,
  a flag it ignores, so its 344/344 had two `[real]` checks unarmed.
- **`test_body_propagation` + `test_zone_rules`**, re-pointed at the scratch
  root by a pytest plugin: **169 passed, no skips**.
- **Post-merge default tier, in the review worktree:** **2 failed, 3289 passed, 25 skipped, 5 deselected, 725 s** (12m05s). The two failures are the worktree-only JS wrappers `test_viewer_js_suite` and `test_annotate_js_suite`; both tiers are green through the scratch root above. This repo's conftest prints no contention header lines. OVER BUDGET by 2m05s: ledger row recorded, and the measurement appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- **Browser tier, whole, `--repo` the scratch root:** **56/56 suites, 1042 checks, exit 0**, 3760 s, slot wait 0 s, with the `node_modules` junction armed. The Checklist suite passed 16/16 against the log carrying this session's sign-offs. Over the 30-minute merge budget by ~33 min: the runner recorded its own ledger row, and the measurement is appended to `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.
- **Witness gate `--changed-since integration --budget-min 10`:** **0 of 1181 entries reachable**, exit 0. The one entry anchored in the topology file sits more than 30 lines from every hunk and is left to the sweep.
- **`data/` pollution:** none. No file under the main checkout's `data/` outside `data/scratch/` changed during the default tier.

## Findings

No blockers.

**Should-fix, filed (out of the handoff's fence):**

1. `ISSUE_20261211_a_per_length_rate_is_outside_the_sign_off_fingerprint.md`
   (bug, med). A `per_length` span's snapshot is
   `{value: null, citation: null, binding: null, ends: …}`, so editing the
   rate un-signs nothing. That covers four lines this handoff signed
   `corrected` and four earlier ones. The fix is in
   `tolerance_stack/model_review.py`, which this handoff fences out. Both
   hit-list lessons reported it and neither filed it.
2. `ISSUE_20261211_the_hit_list_questions_miss_the_same_four_cases_two_bodies_running.md`
   (feature, med, `audience: strategy`). The same "questions left unclear"
   came up on two bodies running: missing size, open edge, gap-end sizes and
   citation view. Not filed until now.

**Nits, fixed inline** (correction blockquotes in the lesson; original text
kept):

- The per-line median is 0.11, not 0.12.
- "Twelve of the sixteen corrections" were missing sizes: it is eleven.
- "Nine" open edges: the topology notes seven.

**Nit, not fixed:** the DoD asked for one picture per correction. The two
`…_bolt_shank_at_straight` sizes have none; the lesson says their crop is
the same NAS6403 table page as their siblings'. I accept the explanation.

## Note for the next reviewer

A hit-list handoff's corrections change line fingerprints. Compare `list`
under both trees' topologies against the same event log. That one diff
shows which lines un-signed and whether any other body moved.

## Landing

- `integration` fast-forwarded `b211f301` → `b7992ede` with `git fetch .
  review/the_pitch_plate_is_worked_down_the_hit_list:integration`.
- `handoff/<slug>` was not deleted: the tactical worktree still holds it.
  Dispatch removes it at Complete.
- My scratch root `data/scratch/rv1211/` is removed. The tactical's
  `data/scratch/pp1211/` is left for its owner.

## Blocked actions

- `git push origin integration` was refused by the auto-mode classifier
  (`[Sensitive Information Leakage]`). It is for publishing `integration` to
  GitHub. I did not retry. `origin/integration` is an ancestor of local
  `integration`, so the operator's push, or the next session's, is a
  fast-forward.
