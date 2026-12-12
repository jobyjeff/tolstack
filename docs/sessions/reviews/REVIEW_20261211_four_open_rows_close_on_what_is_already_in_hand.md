---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_four_open_rows_close_on_what_is_already_in_hand.md
reviewer: agent
date: 2026-12-11
verdict: APPROVE
blockers: 0
---

# Review 2026-12-11: four_open_rows_close_on_what_is_already_in_hand

**Verdict: APPROVE.** Each of the four rules does what the handoff asked, at the
feature layer, and every number the lesson prints re-derives. No row of the
composed study closes: three of the four stop one layer later in
`body_propagation`, which the handoff did not scope. The fourth (the hub boss)
has no source on either sheet. The lesson says this plainly in its first line,
and every stop has an owner (below). Two nits, one fixed inline.

Run: the first review of this handoff (`git log HEAD -- docs/sessions/reviews/`
had nothing for this slug). The handoff branch was not yet in `integration`
(`merge-base --is-ancestor` false).

## What I verified, and how

**The sources, re-read myself.** I rendered them with drawing-checker's venv at
200 dpi and did not trust the lesson's shots.

- **MS27642G page 2** (sha256 `9b86fd81…6ff5`). Table II row -52 sits in the
  merged box -52 thru -72: RADIAL INNER **.0012**, OUTER **.0016**. Table I
  RADIAL INTERNAL CLEARANCE WITHOUT SUFFIX S for -52 sits in the box -52 thru
  -96: **.0003 TO .0015**. The -16 thru -49 box above it reads .0003 TO .0010,
  so the row registration matters, and it is right. The -52 bore is 3.2500.
  Event 0018 quotes all of these exactly, including the sheet's own typo
  "ECCENTICITIES".
- **MIL-B-7949E page 5, 4.5.2.** Event 0019's text matches the page word for
  word, with the first sentence replaced as Amendment 1 says.
- **Amendment 1, page 3**, under PAGE 5 (file sha256 `b6e24995…be1d5`, as the
  event names it): "Paragraph 4.5.2 delete the first sentence and substitute
  'Where specified in the applicable military standard ten bearings shall be
  checked.'" The quote is exact.
- **The reading.** The inner race turns while an indicator on the outer race
  reads the variation. A centre offset e shows as 2e over a turn, so halving
  each eccentricity is right. Worst case: .0006 + .0008 + .00075 = .00215 in =
  **0.054610 mm**. That matches the edge, the event and the `[real]` pin. The
  interpretation sits in the events' `note` fields, and the `text` is a quote.
  That is the spec-library convention.
- **212966-007 A.1** (drawing-checker run `20261102_161246_…`). The parsed p3
  holds `⌀ 215.900 0.000 -0.050`. The lesson's crop of DETAIL D shows it over
  `⊥ Ø0.05 F` and nothing else. The parsed p4 holds `⌀ 106.310 0.000 -0.025`
  and `⌀ 92.030 0.000 -0.022`. The author said they had not viewed sheet 4
  themselves; the parse confirms the two diameters the edge note quotes, though
  not the frames beside them. No value is inferred, so the row stays a
  `no_value` gap naming both sheets. That is the honest outcome the handoff
  allowed.

**The code.**

- `rectangle_reach`: `convex_hull2` is a monotone chain, so the hull is
  counter-clockwise, which the left-of-every-edge test needs. A corner c + s·d
  stays inside an edge while inside + s·cross(e, d) ≥ 0, which bounds s where
  cross < 0. The corners use the same (ca, sa, h1, h2) as `corner_miss`.
- The safe-side claim holds. A plane's lift is linear, so its maximum over the
  face equals its maximum over the hull. The scaled rectangle is inside the
  hull, so the tilt is never understated. The hull is inside the bounding
  rectangle, so the overstatement is at most 1/s. The brute-force test checks
  both bounds on the rounded seat and on an L-shape. The L-shape is the
  misfire the handoff asked about.
- `_per_length` pairs pieces by nearest midpoint. It refuses when the counts
  differ, and the test checks that the pairing ignores the order the pieces
  are listed in.
- `_ruled` → `ruled_band` fires only on a cylinder-to-cylinder edge with a
  ruled, non-zero band. The new synthetic test covers that case, and the old
  plane-to-cylinder test stays a gap.
- `fold()` is untouched. Each new rule has a witness spec (five, one changed).

**The study, rebuilt from the merged tree.** I built a scratch root
`data/scratch/rv4o1211` at `92ce30df` with all eleven builders, contacts
included, every builder exiting 0. I compared it against the tactical's
`four1211/before` root.

- **Composed totals**: −7 at ±2.8877 / ±1.0644 and +72 at ±1.3691 / ±0.3735,
  both unchanged. Each stop still has 20 gaps.
- **First cut**: 2.936567 / 1.069071 and 1.24239 / 0.357902, unchanged.
- **The four rows** at both stops:
  - `no_ruled_rule` → `locates_no_joint`;
  - `no_footprint` → `unresolved_loop`;
  - `no_length` → `locates_no_joint`;
  - the hub boss stays `no_value`, and its detail now names both sheets.

  Every one of these matches the lesson's tables.
- **Item 7.** The study's `tan_link_mount_height` contributor now cites v2's
  own edge. That edge runs from the hub face to the bore, 215198-A sheet 2 B11,
  `Ø 12.290 ±0.010 with ⌖ Ø0.2 A B`, traced, ±0.1.
- **The "one frame on two edges" check.** `tan_link_mount_pilot_to_bore`
  carries the same frame. No study contributor or composed row folds it, so no
  disk is squared.

**The lesson's arithmetic, re-derived.**

- 0.9692 × 23.14 = 22.43 and × 19.47 = 18.87.
- 1/0.5303 = 1.886, which the lesson rounds to 1.89x.
- .0030 × 12.38 = 0.03714, half of it 0.01857. The lesson prints 0.01858,
  which is a rounding of the unrounded span.
- I did not re-derive the Checklist's 264 lines and 93 → 92 signed.

**Owners for what stays open.**

- The bearing row is on `ISSUE_20261202_the_blade_roots_two_bearings…`, which
  is triaged into the staged `the_blade_root_is_a_line_through_its_two_bearings`.
- The clocking row is on `ISSUE_20261209_the_root_side_clocking_clearance…`,
  triaged into the same handoff.
- The lug seat has a new issue,
  `ISSUE_20261211_the_tangential_lug_seats_tilt_stops_on_the_press_fit…`. It has
  frontmatter, `audience: strategy` and `found_by`.
- `ISSUE_20261209_nothing_places_the_tangential_lug_seat_along_the_bolt.md` is
  untouched, as the handoff required.
- The bearing, footprint and borrowed-band issues carry this handoff as
  `handoff:`, which fits: each one's own defect is fixed here.

## The mandatory checks

This is not a stack, so the checks apply to the one changed value and its
citations.

1. **Traces.** The bearing band traces to three MS27642G cells and one
   MIL-B-7949E paragraph. Both documents are in `data/inbox/specs/` (append-only,
   nothing renamed), and I opened both. Its `confidence: ruled` is unchanged
   and rests on Jeff's equivalence ruling, quoted. As the overlay's "A `ruled`
   citation on a kind the SOP does not describe" entry says, the derivation is
   the agent's, labelled `ruled`. That is pre-existing and already filed.
   The hub boss is a gap, not a value.
2. **Signs.** No term list was edited. The study change swaps a
   `dimension_ref` between two zero-nominal ±0.1 bands.
3. **LMC/MMC.** Not touched.
4. **RSS.** Both totals are reported and unchanged.
5. **Nominal inside its band**: 0 within ±0.05461.
6. **Cotter/castellation.** No such hardware in the changed rows.
7. **Ratio.** No element's `confidence` changed (one value, still `ruled`), so
   the declared traced ratio is unaffected. The doc-scan and claims tests are
   green.

## Findings

**Nits**

- **Fixed inline:** `docs/topologies/topology_vpa_end_stop_v2.json` lost its
  trailing newline. The handoff's rewrite ended the file at `}`. I restored it
  (`92ce30df`).
- **Unfixed:** the hub edge's note states the 212966-007 sheet-4 frames
  (`⌖ Ø0.10Ⓛ A B C`, 5X INDIVIDUALLY) from a subagent's reading that the author
  did not view. The parse confirms the diameters. Nothing is valued from the
  frames, and the row stays a gap, so I am not filing an issue.

No blockers or should-fixes.

## Conflict resolution

`docs/issues/ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`
conflicted. Integration had appended the post-merge measurement from the
`an_accepted_twin…` review, and the handoff had appended its tactical
measurement at the same spot. Both are append-only measurements, so I kept
both, integration's first.

## Tests

The tactical record is complete: default tier 3 failed / 3279 passed, with the
third failure fixed and re-run; the fast tiers; the five-spec witness `--only`
5/5. I gave it the benefit of the doubt.

- **Risky subset** (merged tree, review worktree): `test_zone_rules`,
  `test_feature_frames`, `test_feature_geometry`, `test_spec_library`,
  `test_spec_library_review`, `test_tolerance_stack`, `test_topology`,
  `test_topology_projection`, `test_viewer_projection`, `test_body_propagation`,
  `test_kinematic`, `test_architecture_inventory`, `test_claims_registry`,
  `test_provenance`, `test_mutation_witnesses`, `test_fit_bound_features` and
  `test_js_vocabulary_is_generated`. Exit 0, with 13 `[real]` skips against
  trunk's projections.
- **`[real]` zone-rule and propagation tests**, re-pointed at the scratch root
  with a pytest plugin: `tests/test_body_propagation.py
  tests/test_zone_rules.py`, **169 passed, 0 skipped**.
  `test_real_the_three_rules_of_2026_12_11_reach_their_rows` was included.
- **Post-merge default tier**, review worktree at `92ce30df`, run alone:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfs`.
  - Result: 2 failed / 3289 passed / 25 skipped / 5 deselected, in 719 s.
  - The two failures are `test_viewer_js_suite_is_green` and
    `test_annotate_js_suite_is_green`, the documented worktree-only wrappers.
  - The 25 skips are `[real]` checks refusing trunk's projections. They are
    covered by the re-pointed run above and by the node tiers below.
  - This repo's conftest prints no "concurrent pytest processes" or
    "full-suite lock" lines.
  - The run was **over budget by 1m59s**. The ledger row is recorded, and the
    measurement is appended to the open
    `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- **Fast tiers**, against the scratch root:
  - viewer `run_tests.cjs --repo`: **643/643**, every projection paired at
    `92ce30df`;
  - annotate, with the root's `topologies.json` copied in: **346/346, 0 SKIP**.
- **Browser tier, whole, post-merge**:
  `node scripts/run_viewer_browser_tests.mjs --repo <scratch root>`, tree
  `dd87707a` (`92ce30df`).
  - Result: **55/56 suites, 1034 checks, 3801 s**, from the runner's own
    ledger row. Over the 30-minute budget; the measurement is appended to the
    deferred `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes…`.
  - The red suite was "3D pane follows the selection", 29/32: the chain-study
    nav click left the pane in sweep mode. It failed `--only` straight after,
    too.
  - I bisected it on a detached worktree at integration `50ff97fa`, with a
    copy of the root and the builders run against it each time. The suite went
    32/32 on the baseline, 32/32 with the handoff's topology JSON applied, and
    32/32 with the handoff's three code files applied as well.
  - Then `--only` on the original merge root and tree: **32/32**.
  - The diff touches no `apps/` file, and the v1 kinematic study is
    byte-identical between the roots. I read this as a timing flake, not the
    diff, and filed it as
    `ISSUE_20261212_selecting_the_chain_study_in_the_nav_stays_in_sweep_mode_twice_then_passes.md`
    (low, `timing_assertion_under_load`).
- **Witness gate**, `--repo <scratch root> --changed-since integration
  --budget-min 10`: **9/9 witnessed, 0 left to the sweep**, 114 s.
- **After `integration` moved** (`the_small_findings_of_the_batch_1_walk_are_fixed`
  landed, with its own review), I merged it in. No file overlaps this diff, and
  there was no conflict. I re-ran the risky pytest subset: **1111 passed,
  15 skipped**.
- **`data/`**: the suite writes nothing to the main checkout's `data/`. All
  builds went to `data/scratch/rv4o1211`.

## Note for the next reviewer

When a handoff is scoped to `zone_rules` but its definition of done counts
composed-study rows, check the propagation layer as well as the zone layer.
Here every rule landed, and no row moved, because three of the four rows stop
in `body_propagation`. I added a Recurring-bugs entry to the overlay.

## Filed and appended

- Filed `ISSUE_20261212_selecting_the_chain_study_in_the_nav_stays_in_sweep_mode_twice_then_passes.md`.
- Appended measurements to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`
  (default tier) and `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`
  (browser tier).
- Overlay: a new Recurring-bugs entry, "A handoff scoped to `zone_rules` whose
  definition of done counts composed-study rows".
