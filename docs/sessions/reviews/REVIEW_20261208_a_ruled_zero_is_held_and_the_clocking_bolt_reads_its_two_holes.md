---
type: review
handoff: docs/sessions/active/HANDOFF_20261204_a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes.md
reviewer: agent
date: 2026-12-08
verdict: APPROVE
blockers: 0
---

# Review — a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes

Branch `handoff/a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes`
(5 commits, base `1bd9a952`), merged into `review/…` at `854718ab`.
`integration` had moved only by one board rename since the base, so the merged
code is the handoff tip's code. Not already merged on arrival (containment
checked). First run of this handoff: no prior review commits on the branch;
every lesson/shot/spec file arrives as `A`, the three issue edits as `M`
(frontmatter resolution plus one addendum, all intended).

## What I verified

**Deliverable 1, a ruled zero is held.** `_structural` sends a
`confidence == stack.RULED` citation with `callout is None` to `_ruled`, after
the link-length branch and before the callout reader. A zero band gives
`ruled_zero` with `Held` on the far feature's class freedoms. The citation and
the `ruled` confidence come from `common`. A non-zero ruled band stays a
`no_callout_text` gap with a reason. A far feature with no class becomes
`no_frame`. `RULED` is a constant in `stack.py`, checked against
`CONFIDENCES` at import. It is not re-exported from `__init__`, which is
consistent with `VERDICTS`/`EXPORT_STATUSES`. PROVENANCE has its
"Amended again" clause. The rule row is in `RULES` and in DAG_TOPOLOGY's
table, and the pairing test is green.

**Deliverable 2, the clocking bolt reads its two holes.** `_pattern` hands a
radius-less record with `two_support_points(...) is not None` to
`_two_pieces(clearance / 2, …, rule="two_supports")`. Otherwise
`_what_the_holes_are` names what the record is. I grepped every other
`_why_no_frame` call site: each one is a genuine `no_frame` gap whose frame
source *is* the reason, so the one-site change is the right scope.

**Hand check, re-derived.** The arm's 2X Ø6.35 ±0.01 max is 6.36. The
NAS6304U10D shank min is .2490 in = 6.3246. The clearance is 0.0354, and
0.0354 / 66.81 = 5.299e-4 rad = 0.03036°. That matches the lesson. It also
gives 0.008576° per 0.01 mm, against the handoff's "about 0.0086°". The blade
root: 6.365 − 6.3246 = 0.0404.

**Lesson counts, re-derived from the projections.** I compared the main
checkout's `sensitivities.json` (built from master `93a6ea28`) with the
scratch root `data/scratch/rz1204` (built from `47cb377f`, whose inputs equal
the tip's):
- Edges: 29 derived / 25 gap → 38 / 16.
- Held: 11 → 20.
- `no_callout_text`: 9 → 0. `no_pattern_radius`: 2 → 1. `unresolved_loop`:
  0 → 1.
- Exactly ten edges change status: the nine named ruled rows (gap → derived
  held), and `pitch_arm_clocking_fastener_clearance` (`no_pattern_radius` →
  `unresolved_loop`).
- The composed checks' margins are −0.129136 / +1.314401 on both builds, as
  the lesson says. The screenshots show "16 rows · 1 chain" at both stops, and
  a ruled row opens to ±0.000 and "zero, by ruling".

**DoD outcome the work could not show.** The handoff expected the clocking
rows to move the totals slightly. They do not: the arm's row now has a zone
but stops in `body_propagation` (fenced), and the root's row has no pieces to
read. Both are stated honestly in the lesson. The first is filed as
`ISSUE_20261204_the_clocking_bolts_held_by_two_patterns_stop_the_arms_clocking_row_in_the_propagation.md`
(`audience: strategy`). The second is recorded as an addendum on the deferred
`ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`. No
person is the blocker, so no `needs:`.

**Guards observed failing.** The witness gate
`node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack --changed-since integration --budget-min 10`
selected 3 of 1074 entries and gave **3/3 WITNESSED**, 0 left to the sweep,
exit 0, in 20 s. It reached both new specs and the neighbouring
cylindrical-slide spec. It also noted 7 + 1 entries anchored more than 30
lines from any hunk, which it left to the sweep.

## Test record

The tactical report records a full default-tier run (4 failed, 3129 passed;
two expected worktree reds, two of its own reds fixed after). The benefit of
the doubt holds.

- **Pre-merge risky subset** (zone_rules, architecture inventory, provenance,
  mutation witnesses, body propagation, feature_dof, tolerance_stack, thermal
  exception list, claims registry): **464 passed, 13 skipped**. All 13 skips
  are `[real]` checks refusing master-built frames.
- **Those `[real]` checks re-pointed** at the scratch root with a pytest
  plugin (`tests/test_zone_rules.py tests/test_body_propagation.py`):
  **136 passed, 0 skipped**, including the new
  `test_real_every_ruled_zero_the_study_reaches_is_held`.
- **Post-merge default tier**, review worktree, serial:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs --durations=15`
  gave **3 failed, 3130 passed, 22 skipped, 4 deselected in 818 s**. It is
  recorded on the ledger as OVER BUDGET by 3m38s, and the measurement is
  appended to the deferred
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  This repo's conftest prints no contention header lines. The three failures:
  - `test_viewer_js_suite_is_green` and `test_annotate_js_suite_is_green`: the
    documented worktree reds. Both tiers were run armed, below.
  - `test_browser_runner.py::test_a_runner_that_ends_leaves_no_chrome[throw-True]`:
    a 150 s timeout. It went red again on an immediate re-run and green on a
    third. The diff touches nothing on that path. This is the known flake,
    `ISSUE_20261115_the_kill_witness_throw_case_reddens_again_after_its_fix.md`,
    and a dated sighting is appended there.
- **Viewer fast tier**,
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/rz1204`:
  **628/628**, with the projection paired with this tree.
- **Annotate fast tier**: 333/333 **with 2 `[real]` SKIPs** at first, because
  the runner ignores `--repo` and its fallback is master-built. With the
  scratch `topologies.json` copied into the worktree's gitignored `data/` for
  one run (then removed): **335/335**.
- **Browser tier** (whole, against the scratch root): see the addendum below.
- After the post-merge suite, the main checkout's `git status` was clean. `find data/projections data/inbox -newer <session start>` found nothing.

## Findings

**Should-fix:** none.

**Nits**
1. **Lesson, verification record.** The annotate line says "333/333 passed"
   for `run_tests.cjs --repo <scratch>`. That runner takes no `--repo`, so two
   `[real]` checks skipped inside that green. **Fixed inline** with a
   correction blockquote giving the armed 335/335. The overlay's annotate row
   now carries the arming recipe.
2. `tolerance_stack/zone_rules.py`, `_ruled`, compares the band with the
   nominal but never checks that the nominal is zero. So a ruled exact
   non-zero value (5 / 5 / 5) would also be `ruled_zero`. That is physically
   right (no variation), and it matches the handoff's "zero on both sides". But
   the RULES row and the DAG_TOPOLOGY row say "a 0 / 0 / 0 dimension", which
   is narrower than the code. No such edge exists today. I left it unfiled
   because its wording is true of every edge it reads now.
3. `_what_the_holes_are` prints "one cylinder in 1 piece(s)" and "two supports
   need two". That is awkward copy for a detail the page prints. No live row
   reaches that branch today: the blade root takes the mate branch.

**Inline fixes made:** the lesson correction blockquote (nit 1). Nothing else
was changed in the deliverable.

**Universal checks:** no new operator-facing refusal; no restated count without
a pairing (the SCOPE S8/S11 counts are prose in a Status column the handoff
scoped in, and they agree with the projection); the new issues carry full
frontmatter with `found_by:` and no `handoff:`; no test is bound to the wall
clock.

## Note for the next reviewer

A diff that edits `zone_rules.py` or `stack.py` makes every master-built
projection refuse. Arm the `[real]` checks with the tactical agent's scratch
root (check its frames stamp's `head_sha` contains the code commits). The
pytest re-point plugin recipe is in the reviewer memory. Copy `topologies.json`
in for the annotate runner.
