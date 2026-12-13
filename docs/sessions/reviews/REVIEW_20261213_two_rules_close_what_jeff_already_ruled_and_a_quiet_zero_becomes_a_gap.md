---
type: review
handoff: docs/sessions/active/HANDOFF_20261212_two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap.md
reviewer: agent
date: 2026-12-13
verdict: APPROVE
blockers: 0
---

# Review: two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap

Branch `handoff/two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap`
(tip `3d1b1514`, 12 commits) fast-forwarded onto `review/…` from `integration`
`9cb57a52` (integration had not moved). First run of this handoff: the branch's
lesson arrives as `A`, no prior review on this branch.

## What was verified

**The three rules, read against the handoff.**

1. `fd.SlabAndOrientation`: re-derived the support by hand. The set is
   `|s| + q <= t`, `q <= m`, `m = min(t, w/2)`, maximised linearly, so it gives
   `t|g_n| + m·max(0, rho - |g_n|)`. The code's `_deviation` and the contact
   candidates (the slab's tips, and the diamond or rim vertices at `m` beside
   `±(t-m)`) are that polytope's vertex set. Both are pinned against brute
   force, rectangle and round, and under a contact. `intersect` refuses
   mismatched footprints.
   - Pairing on two edges uses "the orientation edge runs from the same face
     the ± is measured from" as the datum test. That is a proxy, since the
     model writes no datum letter against a node. The lesson states it and
     lists the two cases it leaves alone.
2. `profile_radial` is reached only through `RADIAL_PROFILE_RULINGS` (the sheet,
   width and datums) and only cylinder to cylinder. An unruled sheet, or the
   ruled sheet to a face, stays `no_rule` (O3), and that is pinned. A far frame
   off the near axis is `no_frame` with the angle and offset. **Deviation from
   the handoff:** the handoff asked for the ruling to be read off the edge's
   `ruled` statement. Neither edge has one (both are `inferred`), and topology
   files were fenced, so the ruling is declared in code. The lesson discloses
   this. I accept it.
3. `unread_clocking` makes a gap only where the pattern member's holding is
   `("turn_n",)` alone, the zone has no turn, **and** the row would derive 0.0
   at every stop. A hole that holds its own part still derives, which is
   pinned. The empty-`stops` case cannot arise: contact stops are stored before
   their `continue`.

**Provenance.**

- Forge note `20261202T173820_lb9fv7` exists. Jeff's words: "The .04 can be
  used to derive a radial tolerance (eccentricity)… probably safe to treat it
  as a pure radial contact angle in for this specific study". The quote is
  faithful for 211395-007.
- Both edges' `document` values (`211395-007`, `212475-003`) match the ruling
  keys.
- See finding N1 for 212475-003.

**The study, re-derived independently.** I built my own scratch root from the
merged tree (`data/scratch/rv1212tr/a`, `rebuild_projections.ps1 -DataRoot …
-Tree <review worktree> -AllowOlderTree -Skip contacts`). I diffed its
`sensitivities.json` against the tactical agent's base root
(`tr1212/before`, built from `9cb57a52`):

- `by_status` derived 69 → 68, gap 9 → 10;
- `no_rule` 4 → 3, `no_frame` 1 → 3;
- exactly three rows moved:
  - the mount's clocking row: derived 0.000/0.000 → `no_rule`;
  - the two race rows: three `no_rule` each → one `no_frame` under
    `profile_radial`.

That is the lesson's table, row for row. No committed row's figure moved, which
confirms "no face has both a slab and an orientation".

**The lesson's arithmetic.** I re-did each figure:

- 0.1/19×27.392×1.727892 = 0.249108;
- 0.075×1.727892 = 0.129592, 0.025/19×27.392×1.727892 = 0.062277, total
  0.191869, difference 0.057239;
- +72: 0.093660 + 0.045092 = 0.138752;
- the composed WC deltas equal the row deltas (linear);
- open-by-reason sums 9 and 10.

All agree. The "0.057, not the issue's 0.115" explanation, that the
intersection keeps the slab's leftover shift, is correct.

**Shots.** Eight PNGs, all distinct by hash. I read `clocking_row.png` and
`profile_row.png`, which are what finding S1 is about.

## Tests

- **The tactical record** is consistent with the diff: the default tier at
  `e3b2c04f` was 2 failed (the documented worktree JS reds), 3351 passed, 28
  skipped. Its 16 propagation and zone `[real]` skips were re-run re-pointed:
  195/0 skipped. Both fast tiers and 6/6 witnesses were run. Benefit of the
  doubt given.
- **Risky subset, pre-full-suite, in the review worktree**
  (`test_feature_dof test_zone_rules test_body_propagation
  test_architecture_inventory test_mutation_witnesses
  test_rebuild_projections_script test_js_vocabulary_is_generated`):
  - 1 failed, 404 passed, 18 skipped;
  - the failure is
    `test_every_mutation_spec_cites_a_file_that_exists` on a 264-character
    path in this review worktree (MAX_PATH). That is environment, already filed
    as `ISSUE_20261201_a_long_handoff_slug_puts_a_cited_lesson_past_max_path_in_the_worktree_suite.md`
    on integration;
  - the 18 skips are the `[real]` freshness refusals, covered next.
- **`tests/test_body_propagation.py tests/test_zone_rules.py` re-pointed** at
  my scratch root (a scratchpad plugin setting `DATA`/`FRAMES`/`SWEEP`):
  **195 passed, 0 skipped**.
- **`node apps/viewer/run_tests.cjs --repo <scratch>`**: **652/652**, `[real]`
  armed.
  - The first pass had 5 `[real] … worksheet` reds because the root had no
    `docs/` (the known artifact). With `docs/` copied in: green.
- **`node apps/annotate/run_tests.cjs`**: **346/346**, with the scratch
  `topologies.json` copied into the worktree to arm its two `[real]` checks
  (then removed).
- **Witness gate**
  `node scripts/run_mutation_witness_tests.mjs --repo <scratch> --changed-since 9cb57a52 --budget-min 10`:
  **19/19 witnessed, 0 left to the sweep**, 7m04s, exit 0. This covers the six
  new specs.
- **Whole browser tier**: **53/56 suites** on the review branch's pre-integration tree
  (tip `3d1b1514`, tree `6924312e`), 3883 s, exit 1. The runner recorded
  its own ledger row. The first attempt died at import (`playwright-core`) with
  no `node_modules` in the review worktree. I added a junction, re-ran, and
  removed it afterwards. All three reds are accounted for, and none is this
  diff's:
  - **`annotate sweep rail …`** 21/24: the hub spindle bore end listed 0
    candidates. The cause was my scratch root, which was built with
    `-Skip contacts` and had no `contact_suggestions.json` at all. With the main
    checkout's copy in place (the same bytes the tactical base root had), the
    `--only` re-run gave **24/24**.
  - **`the study's one sheet …`** 10/11 (`[real] the sheet prints on one
    landscape letter page`) and **`the map …`** 31/32 (the layout note
    `interfaces pitch_link_bolt_in_straight_bushing and
    pitch_link_straight_bushing_transition_fit cross`): both are red on the
    **base** as well. A detached worktree at `9cb57a52` against the tactical
    agent's base root (`tr1212/before`) with `--only` gave the same two reds.
    They are also red on the merged tree (`ff0c460a`, after a rebuild).
    The review of `the_pane_answers_a_hover_while_it_opens` has filed them as
    `ISSUE_20261213_two_real_browser_checks_red_on_integration_since_the_blades_axial_chain_landed.md`
    (on that review's branch at the time of writing), traced to the blade-chain
    landing `9cb57a52`. My baseline agrees, so I did not file a duplicate.
  - The whole tier ran before integration was merged in (see below). The batch
    merge's `git diff --quiet` will see a tree difference and run the tier
    itself; do not cite this row as a green.
- **Default tier, post-merge**: 3 failed, 3351 passed, 28 skipped, 5 deselected, in
  **697 s**, run alone on the merged tree `ff0c460a`. The reds are expected:
  - the two worktree JS-suite wrappers;
  - `test_the_issue_each_mutation_cites_is_in_the_tree`, on a 264-character
    path. That is MAX_PATH in this review worktree. The file is tracked, and the
    case is the one already filed as `ISSUE_20261201_a_long_handoff_slug_…`.

  The 28 skips are the `[real]` freshness refusals against the main checkout's
  projections, which were built from `64acd2a3`. The propagation and zone-rule
  ones are covered by the re-pointed 195/0 run above. Ledger row recorded,
  OVER BUDGET by 1m37s, and the measurement is appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.

## Findings

### Should-fix

- **S1, the two race rows say "its surface is not bound", and the clocking row
  names datum C only on hover.**
  - `zone_rules._profile_radial` is the first writer of `no_frame` for a frame
    that *is* bound but not coaxial.
  - The page's fixed sentence for `no_frame` then contradicts the same
    Preview's "bound by Jeff" (lesson shot `profile_row.png`).
  - The clocking row's DoD words are in a `title` only. The lesson discloses
    that.
  - `apps/` was fenced, so this is not this handoff's to fix. Filed as
    `docs/issues/ISSUE_20261212_two_new_open_rows_say_on_the_page_what_they_do_not_wait_on.md`
    (med).

### Nits

- **N1, fixed inline: Jeff's ruling was stated as covering 212475-003.** His
  note rules on 211395-007's fillet. Reading 212475-003's raceway the same way
  is the edge's own extension (its note says "the one 211395-007's mating
  fillet already takes"). The second `RADIAL_PROFILE_RULINGS.ruling` string
  and `DAG_TOPOLOGY.md`'s "Jeff ruled each surface's profile" presented it as
  his words. I reworded both to say the raceway is read the same way by
  extension to the mating race (`fb4d899b`). This is string-only: the ruling text is
  printed in notes, and no test reads it. Prongs: no behaviour change, no
  test needed, a few lines.
- **N2:** several new test asserts read `assert "…"         in r.detail` and
  `==         (…)`. A line continuation's backslash-newline looks collapsed by
  an edit script. It is valid Python, but it is long and odd. Not fixed.
- **N3:** the ruling lives in code keyed by sheet, width and datums, with
  nothing pairing it to the two edges' notes. If an edge is re-cited, the row
  falls back to `no_rule` (loud), so this is acceptable. When topology files
  are next open, a `ruled` field on the edge would let `RADIAL_PROFILE_RULINGS`
  go.

### DoD items not shown on the real model (accepted)

- "`piston_body_flange_seat_to_top` opens to a Preview whose tilt part names
  ∥ 0.05 A": v2 carries the ∥ only in a node `note`.
  - The handoff fenced the topology files and said to file this, and the work
    did (an addendum on `ISSUE_20261209_…`, back to `open`).
  - The experiment root shows the rule doing it (0.249108 → 0.191869).
  - No `needs:` is required: this is agent work, not Jeff's.

## The merge with integration

`integration` moved while the tiers ran: `59d43c76` added
`a_sign_press_is_one_event_and_says_so_while_it_writes` and
`the_contributor_row_preview_witness_is_witnessed_again`. I merged it in as
`ff0c460a`. The one conflict was append-only, in the default-tier budget
issue, where both sides appended a measurement. I kept both: integration's
first, then this branch's. After the merge:
- I rebuilt the scratch root from `ff0c460a`. The study was unchanged at
  68 derived and 10 gaps (`no_frame` 3, `no_rule` 3, `unresolved_loop` 2,
  `contact_no_closed_form` 1, `no_value` 1).
- I re-ran the two pre-existing browser reds on it (still red, as above), then
  ran the default tier.
- The witness gate was not re-run. Integration's own reviews witnessed its
  hunks, and this branch's 19 entries were witnessed on the pre-merge tree.

## Found on arrival

Nothing. The review worktree was clean at `9cb57a52`.

## Mandatory stack checks

This is rule code, not a stack. Check 1 (traces) is covered by the provenance
audit above: no new element value, and the ruling is cited to a real note.
Checks 2–7 (signs, LMC/MMC, RSS, nominal in band, quantised constraints,
traced ratio) are not touched by this diff; the one fold is unchanged.

## After the report: the doc-scan subset on the final tree

Every test file that reads `docs/prompts/REVIEW_AGENT.md`, `docs/issues/`,
the reviews, `DAG_TOPOLOGY.md` or the claims registry, run on the final tree
(report, overlay entry, measurement): 2 failed, 2236 passed, 18 skipped. Both
reds are MAX_PATH in this review worktree and both are already filed:
- `test_the_issue_each_mutation_cites_is_in_the_tree`, as above;
- `test_mutation_witness_shadow_concurrency.py::test_two_different_repo_roots_both_still_succeed`,
  where the copy into pytest's temp directory fails on the long names of a
  completed handoff and lesson shots
  (`ISSUE_20261104_a_lesson_screenshot_name_overflows_max_path_in_the_shadow_concurrency_test.md`).
  The same test was green in the default tier above.

Neither touches a file this branch changed.
