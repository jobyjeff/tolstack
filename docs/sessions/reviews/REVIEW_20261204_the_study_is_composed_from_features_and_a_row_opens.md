---
type: review
handoff: docs/sessions/active/HANDOFF_20261202_the_study_is_composed_from_features_and_a_row_opens.md
reviewer: agent
date: 2026-12-04
verdict: APPROVE (round 2)
blockers: 0
---

# Review: the_study_is_composed_from_features_and_a_row_opens

The work is on `handoff/the_study_is_composed_from_features_and_a_row_opens`
(tip `ba4f2647`, 6 commits). It fast-forwards onto `integration` at `a75da762`.
The review branch holds the merge, but **`integration` has not moved**: the
verdict is REQUEST CHANGES.

## Verdict in one paragraph

The composition is sound. Every row of the composed total comes from
`sensitivities.json`: one unit-zone `Term` per derived statement, through the
one `fold()`. The checks use the first cut's own limit lines
(`_limit_fold`). Every first-cut edge appears in the composition, as a term,
a zero or a gap; none is dropped. The lesson's two totals, two checks and
"which rows moved" table reproduce to the printed digit from a root I rebuilt
from the merged tree. **One blocker, on the page:** both composed checks miss
25 rows and the hub chain, yet the verdict strip shows a green **PASS** and an
amber **MARGINAL**. Directly above them, the first cut's checks read
**incomplete**. That breaks deliverable 1's "a total with holes never reads as
complete" in the one place Jeff reads the verdict.

## What I verified

- **The fold.** `kinematic.ComposedRow`/`ComposedStop`/`compose_at_stop`/`composed_check`:
  - every derived zone's `worst_case` is a `Term` coefficient on a ±1 zone, so
    worst case is Σ and RSS is √Σ². `feature_dof.Zone.rss_half_range` is the
    worst case by definition. In the live layer, `rss_half_range ==
    worst_case` on all 58 stop entries, so reading one number loses nothing;
  - `fold()` is unchanged, and nothing reads `lmc`/`mmc`.
- **Coverage.** I compared the first cut's edges (rows plus axial-stack
  children) with the composed rows at each stop:
  - −7: 54 and 54;
  - +72: 50 and 54. The 4 extra rows are the travel-stack rows, zero at +72;
  - no first-cut edge is missing from the composition.
- **Numbers (scratch root `data/scratch/rv1204/`, all builders except contact
  suggestions, in the new rail order, stamped `ba4f2647`).**
  - +72: ±0.686 / ±0.245 RSS, 14 term / 15 zero / 25 gap, the gaps' first cut ±0.312. Margin +1.314, RSS +1.755.
  - −7: ±2.121 / ±1.008, 18 / 11 / 25, ±0.432. Margin −0.129, RSS +0.984.
  - Re-derived by hand: 72.0006 − 0.686 − 70 = 1.3146, and −5 − (−6.9917 + 2.121) = −0.129.
  - The movers table sums to the gaps between the totals (−0.313 at −7, −0.175 at +72).
  - The gaps' figure is 0.1728 + 0.1728 + 0.0864 = 0.432 at −7 and 0.3122 at +72.
- **Direction sources.** Counts are jeff 37 / mate 16 / none 2 / agent 1. The
  bindings projection's `recorded_by` values are only `annotate-app:jeff` and
  `agent:*`, so the `startswith("agent:")` split is right on today's data.
- **The rail swap.** `rebuild_projections.ps1` now runs sensitivities, then
  the kinematic projection. Run in that order on my root, both exit 0. v1's
  study reads `composed.status: absent`.
- **Mutation specs.** 7 new guards, 7 specs, and the census pin moved by the
  same 7. The tactical agent witnessed 5/5 Python specs with the runner and the
  3 fast specs by hand. I did not re-run the gate; it is owed on the rework.
- **Lesson arithmetic.** The totals, margins, factor-of-two rows and gap
  counts all re-derive. The re-solve table I took as recorded; the tools are
  kept under `data/scratch/comp1204/`.

### Tests

- **The tactical agent's record:** default tier in the worktree, 3126 passed /
  20 skipped / 6 deselected in 585 s. Viewer fast tier through `--repo`
  625/627 (two pre-existing fixture drifts). Annotate 333/333.
- **My risky subset before the merge.** I ran it on the fast-forwarded tree,
  which is the handoff tip. Files: `test_kinematic`,
  `test_architecture_inventory`, `test_body_propagation`, `test_zone_rules`,
  `test_feature_dof`, `test_rebuild_projections_script`,
  `test_projection_provenance`, `test_rebuild_terminal_state_pairing`,
  `test_js_python_vocabulary`, `test_js_vocabulary_is_generated`,
  `test_viewer_readme_doc_facts`, `test_viewer_deep_link_contract`,
  `test_mutation_witnesses`, `test_app_type_scale`, `test_provenance`,
  `test_claims_registry`, `test_tolerance_stack`.
  **690 passed, 11 skipped.** All 11 skips are `[real]` frames readers, which
  refuse the main checkout's master-built frames.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/rv1204`:
  **625/627**, paired at `ba4f2647`. The two reds are `[real] every fixture
  shape still matches the builder's` and `[real] the topology fixture's shapes
  still match the builder's`. Both are already filed and open on integration
  (`ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`,
  `…_node_size_keys_the_size_handoff_added.md`), so they are not this branch's.
- `node apps/annotate/run_tests.cjs`: **333/333**.
- **Full default tier on the merged review branch, in the worktree:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rs`.
  **2 failed, 3126 passed, 20 skipped, 4 deselected in 712 s.**
  - The 2 failures are `tests/test_viewer_js_suite.py` and
    `tests/test_annotate_js_suite.py`. Each reports a `[real]` sub-tier
    skipped because the main checkout's projections are master-built. That is
    red in a worktree by design (repo `CLAUDE.md`), and both node tiers are
    green standalone, as above.
  - 712 s is **OVER BUDGET by 1m52s**. It is recorded on the ledger, and the
    measurement is appended to the open
    `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
    The repo prints no contention header lines.
  - The run left the main checkout's `data/` untouched: every build went to
    `data/scratch/rv1204/`.
- **Not run, owed on the rework's review:** the whole browser tier and the
  witness gate (`--changed-since integration --budget-min 10`). Both gate a
  landing, and this one does not land.

## Tolstack mandatory checks

These apply to a stack. This handoff adds no stack element, so:

- **Checks 1, 3, 5, 6 and 7:** no new element values or bands. Every composed
  figure is a derived zone from the feature layer, whose bands were cited in
  earlier handoffs.
- **Check 2 (signs):** every composed term has sign +1 on a symmetric zone.
  That is correct for a worst-case magnitude. The checks' signs go through the
  first cut's `_limit_fold` unchanged.
- **Check 4 (RSS):** computed and printed, and verdicts read the worst case only.

## Findings

### Blocker

1. **The composed checks show PASS / MARGINAL with 25 rows and a chain missing.**
   `apps/viewer/views/kinematic.js`, `VA.kinematicComposedVerdicts`.
   - **What's wrong:** it passes `{stops: c.stops, checks}` to
     `VA.kinematicVerdicts`. That function sets `verdict: "incomplete"` only
     from `stop.refused_count`. A composed stop has `gap_count` and no
     `refused_count`.
   - **Effect:** the strip reads `PASS +72 deg stop (feather) · from the
     features` (green) and `MARGINAL -7 …`. The first cut's checks above them,
     with 26 refused rows, read `incomplete` (`shots/…/1_page_header.png`).
     The BUDGET chip is the same on all four, so nothing on the strip says the
     composed figure is the more incomplete one.
   - **Why it blocks:** the handoff's deliverable 1 is that "a total with
     holes never reads as complete". This is a designed-behaviour change, so I
     did not fix it inline.
   - **Suggested fix:** map `gap_count` plus `declared_gaps.length` into what
     `kinematicVerdicts` reads, or give it a composed-aware argument. Use the
     first cut's word and title shape ("N rows not derived yet — …"). Add a
     fast-tier assertion that a composed stop with gaps yields `incomplete`.

### Should-fix (send back with the blocker)

2. **A real zero first-cut figure reads "none".** `kinematic._composed_row`:
   `first_cut=first or None`.
   - **What's wrong:** a first-cut contribution of exactly 0 becomes `None`.
     So the stop row `gas_spring_mount_flange_to_end_stop` at +72 opens to
     "first cut: none" (`shots/…/4_stop_row.png`). The first cut has a
     figure there, and it is 0.
   - **Effect:** it also drops such a gap from `gap_first_cut_count`.
   - **Suggested fix:** keep 0 as 0 (`first if first is not None else None`),
     with a fixture row that carries a zero.
3. **Nothing pairs the `composed` block with the page.**
   - **What's wrong:** the viewer's three new tests build `study.composed` by
     hand in `tests.js` (`composedStudy()`). The `[real]` kinematic tier never
     reads `composed`, and the shape pairing (`SHAPES`) has no kinematic
     entry.
   - **Effect:** a builder rename (`parts[].shift`, `gap_first_cut_count`,
     `declared_gaps`) leaves every tier green and the page blank or wrong. The
     Python side has no `[real]` check either: nothing asserts on live data
     that the composed rows cover the first cut's edges, or that the stop's
     fold equals its rows'.
   - **Suggested fix:** one `[real]` viewer test over the live study. It
     asserts the header's cells and the composed verdicts come from
     `study.composed`. It also asserts every composed row's edge is a grid row
     and the reason words resolve. Add one `[real]` Python check of the
     coverage and fold identities. These are structural identities, not pinned
     live counts.

### Nits

- `_composed_row` silently skips a `locates_no_joint` statement with no
  contact when the same edge has other derived statements. The edge is then a
  term/zero with nothing saying one statement went to the contact row. This
  never happens on today's data (the lesson says so). A `parts` note, or
  counting it, would keep the rule honest when it does.
- When a derived edge has no derived result at a stop, its gap reason is
  `locates_no_joint` even when the real cause is "no result at this stop".
  This never happens on today's data either (I checked every derived edge at
  both stops).

## Note for the rework, and for its reviewer

- The scratch root `C:\workspace\tolstack\data\scratch\rv1204\` is built from
  `ba4f2647`, with `venv-win` and `node_modules` junctions. Reuse it with
  `--allow-older-tree` on every builder, contact suggestions excepted: its
  inputs are unchanged.
- The DoD's "default pytest in the main checkout after
  `rebuild_projections.ps1`" cannot run before the batch merge, because the
  main checkout is on master. The tactical agent said so correctly. The
  batch merge owns it.
- I added a Recurring-bugs entry to the overlay for finding 1's class.

## Re-run 2026-12-04: round 2

Round 1 was REQUEST CHANGES, with 1 blocker and 2 should-fixes. The rework is
`279fd479..3d133ba5` on the handoff branch, and all three findings are
closed. I merged it as `e49a6809`. The only conflict was the over-budget
issue's measurement log, where both sides had appended a line; the
resolution keeps both entries.

### The findings, closed

1. **Blocker, closed.** `VA.kinematicComposedVerdicts` now reads each
   composed stop's `gap_count` and `declared_gaps`. A stop with either one
   reads `incomplete`, with "N rows and M chains not derived yet" on the hover.
   - All four lines of the strip now read incomplete (`shots/…/6_round1_header_and_stop_row.png`).
   - A fast assertion pins both directions: a stop with holes reads
     incomplete, and one without reads its own verdict.
   - A new `[real]` viewer check pins it against the live block: a verdict
     is incomplete exactly when its stop misses something.
2. **Should-fix, closed.** A first cut of exactly 0 now stays 0 in
   `_composed_row`, and `gap_first_cut_count` counts any row whose figure is
   present. A fixture row and a mutation pin it.
   - My round-1 example was wrong. `gas_spring_mount_flange_to_end_stop` has
     no first-cut entry at +72; it is one of the four travel rows my own edge
     count found, so its "none" is true. The tactical agent was right to say so.
3. **Should-fix, closed.** Two `[real]` checks now pair the `composed` block
   with the page and with the fold:
   - **Viewer:** the header cells and the verdicts come from the block, every
     grid row has a composed row, and every reason and direction has words.
   - **Python** (`test_body_propagation.py`): every first-cut edge is a
     composed row, the stop's worst case and RSS are the sum and the quadrature
     of its rows', and the gaps' figure is the fold of theirs.
   - **The Python check has no mutation spec.** The reason given holds: a
     file mutation of `kinematic.py` makes the frames read as stale, so the
     check skips. I proved the guard fires another way. A pytest plugin
     replaced `ComposedStop.interval` at runtime with a fold of the first row
     only, and the test went red. Python guards are deliberately not censused
     (`scripts/guard_enumeration.mjs:112`), so no pin needed to move.

The two nits are left as they were. Neither occurs on today's data.

### Round 2 tests (merged tree `e49a6809`)

- **Scratch root** `data/scratch/rv1204/`: every builder except contact
  suggestions was rebuilt from this tree, in rail order, all exit 0, stamped
  `e49a6809`. The totals and margins are unchanged from round 1.
- **Re-pointed Python `[real]` readers** (`test_body_propagation`,
  `test_zone_rules`): **130 passed**, none skipped.
- **`node apps/viewer/run_tests.cjs --repo <root>`: 626/628.** The new
  `[real]` composed check passes. The two reds are the fixture drifts already
  filed on integration.
- **`node apps/annotate/run_tests.cjs`: 333/333.**
- **Full default tier, in the worktree:** 2 failed (the two worktree JS-suite
  wrappers, as in round 1), 3126 passed, 21 skipped, 4 deselected, in
  **695 s**. That is OVER BUDGET by 1m35s; it is on the ledger and appended
  to `ISSUE_20261022_…`.
- **Witness gate.** Command: `--repo <root> --changed-since integration
  --budget-min 10`. Exit 1, in 497 s.
  - It reached 23 of 26 entries. 9 were witnessed, and 3 browser entries were
    left to the sweep by the budget.
  - All 14 fast entries read "red before the mutation". The root's `[real]`
    tier is red on the two filed fixture drifts, so a clean run of it is
    already red.
  - **The handoff's four fast specs were witnessed by hand instead.** Each
    mutation was applied, the fast tier run against the root, and the file
    restored. Each one reddened its own test, and no other test beyond the
    two known reds: **4/4.**
- **Whole browser tier:** `node scripts/run_viewer_browser_tests.mjs --repo <root>`.
  **51/52 suites in 3490 s.** The one red is a `[real]` sub-check of the
  right-click menus suite (`[real] a feature with one suggestion and nothing
  bound offers Bind the suggested faces …`).
  - It is already filed and open on integration as
    `ISSUE_20261203_the_right_click_menus_tree_accept_check_is_red_on_the_live_log_the_premise_keeps_a_high_proposal.md`,
    red on two other trees on 2026-12-03.
  - This diff touches nothing under `apps/annotate/`, the binding log, or
    anything the suite reads.
  - The runner wrote its own ledger row.
  - 58 min is over the 30-minute merge-tier budget. That is already filed as
    `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`
    (deferred), so I filed nothing new.
- **The main checkout's `data/`** was never written. Every build went to
  the scratch root.

**Verdict: APPROVE (round 2).** I land it on `integration` by fast-forward.
The DoD's "default pytest in the main checkout after
`rebuild_projections.ps1`" belongs to the batch merge, because the main
checkout is on master.
