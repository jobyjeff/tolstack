---
type: review
handoff: docs/sessions/active/HANDOFF_20261202_each_stop_is_a_contact_between_two_faces.md
reviewer: agent
date: 2026-12-03
verdict: APPROVE
blockers: 0
---

# Review: each_stop_is_a_contact_between_two_faces

**Verdict: APPROVE.** No blockers. Three should-fixes are filed in two issues, and
three nits are listed below. The merge was a fast-forward: the handoff branch was cut from the
`integration` tip `3ea8d2ed`, so the merged tree is the branch's own tree, `6ab10364`.
Containment was checked before the merge, and the branch was not already in
`integration`.

## What was verified

**The arithmetic of the contact.** `feature_dof.contact_worst_deviation`
maximises `g·x + |k| r ‖tilt(x)‖`. That is the right objective for the largest
|Δmeasure| over a symmetric zone, whichever sign the rim term takes. So the
"meets first on the side the tilt raises" convention cannot change a
magnitude, only the reported `worst_deviation`'s sign. The extreme-point sets
match `Slab` / `Orientation`'s own constraint polytopes (`tilt_1 / half_2`,
`tilt_2 / half_1`). The round rim's `(t/R)(‖g_tilt‖ + reach·s)` is correct for
square, equal-length tilt columns, and anything else is refused. The brute
force in `tests/test_feature_dof.py` is geometric: least closure over 360
ring azimuths, computed independently of `‖tilt‖`. It samples only the zone's
extreme points, which leans on the convexity argument rather than testing it.
That argument is standard, so this is not a finding. `rss_half_range = worst`
follows the repo's one-variate convention (`Slab.rss_half_range`).

**The rebuild (DoD row 1).** I built a scratch root from the merged tree,
`data/scratch/rv_stop1203/` (copied inbox, meshes and non-viewer projections;
all builders `--allow-older-tree`; Jeff's log at 181 events, the same as the
tactical's 0181).

- `sensitivities.json`: 50 edges, 22 derived (7 held, 0 locates_no_joint,
  1 past_first_order, 14 first_order). The gaps include `unreached` ×2.
- Against the tactical's `sens.before.json`, exactly 8 edges moved. They are
  the lesson's rows 5–7 and 13–17, each at the lesson's numbers.
- Against the tactical's `sens.after.json`, 0 edges differ.
- I re-did each derived number by hand as zone × driver sensitivity:
  0.1×1.7279, 0.5×1.7279, 0.02×1.7279, 0.025×{1.7279, 1.2488}, 0.05×1.7279,
  0.25×1.7279. Every one matches.
- The hand case (0.12488 shift against 0.12033 rim) re-derives.
- The re-solve table's gaps re-derive from `stop1203/resolve/out.json`.

**The contacts** are read off the study: −7 `closes travel_between_end_stops`
(cover shoulder against the upper step), +72 `crossing endstop_feather_contact`.
On the real faces both pairs measure 0° and 0.000 mm across, well inside
`CONTACT_TOLERANCES` (1°, 0.05 mm).

**Provenance.** The handoff's hard rule was "read the parameters from the
sweep run, never a number from this file". No sweep value is typed into code:
the driver, slide, poses and sensitivity are all read from the sweep. The only
new numbers are thresholds. `FIRST_ORDER_DRIVER` cites linkage's re-solve,
whose table is in the lesson. `CONTACT_TOLERANCES` cites no measurement (see
the second should-fix). No stack, topology or study JSON changed, nothing
under `apps/` changed, and no binding log was touched. The stack checklist
(checks 1–7) does not apply: no stack element changed, and the traced ratio
is unaffected.

**Deliverables.**

| # | Deliverable | Outcome |
|---|---|---|
| 1 | Stop as a joint, rule stated, brute-forced | Done. |
| 2 | The held-by-the-feature issue | Option (a) is built, and its addendum says so. The two named rows turned out to be a different cause (`unreached` in v1) and are routed to `ISSUE_20261123` item 5. |
| 3 | Chain composed from dimensions | Done. |
| 4 | Side-by-side with the first cut | Done. The tilt term is 0 everywhere, with the reason stated. |
| 5 | The flatness-edge issue | Read, and its addendum filed. |

DoD "default pytest green in the main checkout after
`rebuild_projections.ps1`": the main checkout is on `master`, so a rebuild
there measures master, not this work. I ran the merged tree in this worktree
instead, with the `[real]` checks against the paired scratch root (below).

**Lesson audit.** Every number in the two tables, the hand case and the
re-solve table re-derives. "Every other edge of the 50 is unchanged" holds:
exactly 8 edges moved. I did not re-derive "7 of 35 nodes reached in v1". It
agrees with the issue addendum's "28 of 35 unreached".

## Tests

| What | Where | Result |
|---|---|---|
| Pre-merge risky subset: `test_body_propagation`, `test_zone_rules`, `test_feature_dof`, `test_rebuild_projections_script`, `test_architecture_inventory`, `test_mutation_witnesses`, `test_claims_registry`, `test_tolerance_stack` | worktree | **447 passed, 11 skipped**, all 11 `[real]` |
| Default tier, post-merge: `pytest -q -p no:cacheprovider --deselect tests/test_viewer_js_suite.py --deselect tests/test_annotate_js_suite.py` | worktree | **2945 passed, 20 skipped in 541 s** (inside budget, recorded on the ledger) |
| `tests/test_body_propagation.py` `[real]` through `data/scratch/stop1203/run_real.py` | paired scratch root | **14 passed** |
| `node apps/viewer/run_tests.cjs --repo <root>` | paired root | **622/624** |
| `node apps/annotate/run_tests.cjs` | worktree | **333/333** |
| Witness gate: `run_mutation_witness_tests.mjs --repo <root> --changed-since 3ea8d2ed --budget-min 10` | paired root | **17/17 witnessed, 0 left to the sweep**, 3 m 52 s |
| Whole browser tier: `run_viewer_browser_tests.mjs --repo <root>` | paired root | **51/52 suites, 990 checks, 3242 s** (self-recorded ledger row 2026-12-03T22:21:29Z; over the 1800 s budget, appended to the open `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`) |

Notes on the table:

- **The default tier's 20 skips:** 8 contact-suggestion checks (the live
  projection is master's), 11 `[real]` frames and sensitivities readers, and
  1 mesh that is not installed. This repo's conftest prints no
  contention header lines.
- **The viewer tier's two reds** are `[real] every fixture shape…` and
  `[real] the topology fixture's shapes…`. Both are `crops.by_topology_node` /
  `unresolved_topology_node` missing from `fixtures.js`. That comes from
  `3a802fc1`, not this diff, and is already filed as
  `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`.
- **The annotate tier's 2 `[real]`** skipped: the topology projection is
  master's.
- **The browser tier's one red** is the right-click menus suite, 11/12. Its
  sub-check is "the tree's accept writes what the form's tick writes", and
  the output is `accept from the tree []`. It does not come from this diff,
  which touches nothing under `apps/` and nothing the suite reads. A sibling
  review hit the same red on a different tree, `4817cf35`, twice. The likely
  cause: the suite's `premiseLog` strips the step face's events by
  `feature_key`, while Jeff's high proposal `0030` is keyed by `stack_key`,
  so it survives and stands as the binding. Filed as
  `ISSUE_20261203_the_right_click_menus_tree_accept_check_is_red_on_the_live_log_the_premise_keeps_a_high_proposal.md`.
  It re-sights the class of the resolved `ISSUE_20261124_…step_face…`.
- **The witness gate's first attempt** reported every python entry as "could
  not be started". The root had no `venv-win` junction. The 17/17 above is
  the re-run after adding it.

## Findings

### Should-fix (filed; APPROVE does not wait on them)

1. **The new `[real]` row test cannot fail on its own regression.**
   `tests/test_body_propagation.py::test_real_each_stop_row_moves_its_stops_contact_by_the_first_cuts_number`
   `continue`s past any row whose status is a gap, for any reason in the
   vocabulary. I made `_contact_stop_result` raise on a `git archive HEAD`
   copy, and all six stop rows became `contact_no_closed_form`. The test
   still passed. →
   `docs/issues/ISSUE_20261203_the_stop_contact_rows_real_test_passes_when_every_row_is_a_gap_and_the_contacts_refusals_are_untested.md`
2. **`_contact`'s four refusals and the `unframed_contact` /
   `contact_no_closed_form` gap paths have no test.** Only "no frame" is
   pinned, and `CONTACT_TOLERANCES` cites no measurement. Same issue as
   finding 1.
3. **`FIRST_ORDER_DRIVER = 0.5` equals the largest stop row's driver change
   to the bit.** `gas_spring_mount_flange_to_end_stop` at −7 is exactly
   −0.5, and the threshold compares with `>`. Its siblings come out a ulp off
   (`-0.25000000000000006`), so a re-ordered sum flips the row to
   `past_first_order`. →
   `docs/issues/ISSUE_20261203_first_order_driver_sits_exactly_on_the_largest_stop_rows_driver_change.md`
   (low).

### Nits (not fixed)

- `tolerance_stack/body_propagation.py:1913` and `:2114`: a line
  continuation collapsed into ~15 spaces mid-line (`… or             _driver_travel(…)`).
  It is harmless, but it is a sign of an edit script joining lines. I did not
  fix it inline, because `body_propagation.py` is a stamped projection input
  and the edit would have voided the paired root the tiers had just run on.
- `contact.governs` is a vector or the string `"the whole ring at once"`,
  mixing types in one projection field, and the string is an inline literal.
  No consumer reads it yet (S14 will). It is worth a constant before S14
  reads it.
- **The re-solve checks only the second half of the chain.** It perturbs
  `actuator.value` alone, so it confirms driver → pitch linearity, not that a
  face's shift equals the driver change. That half rests on the synthetic
  tests and the hand case. The DoD asked for "linear against re-solved", which
  it is.

## Note for the next reviewer

The tactical's scratch tools survive under `data/scratch/stop1203/`.
`run_real.py <tree> <data root> [-k]` runs any tree's `test_body_propagation`
`[real]` checks against any root. That is how the mutation probe above was
run.
