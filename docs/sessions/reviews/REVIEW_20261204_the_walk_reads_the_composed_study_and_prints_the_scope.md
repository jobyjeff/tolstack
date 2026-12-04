---
type: review
handoff: docs/sessions/active/HANDOFF_20261202_the_walk_reads_the_composed_study_and_prints_the_scope.md
reviewer: agent
date: 2026-12-04
verdict: APPROVE
blockers: 0
---

# Review — the_walk_reads_the_composed_study_and_prints_the_scope

The branch has two commits (`795656fe`, `3c02f3a5`), both under `docs/`. It
adds the walk page `docs/sessions/lessons/REVIEW_20261203_the_composed_study.md`,
12 shots, the lesson, two new issues and two addenda. It also edits the Status
column of `docs/SCOPE_end_stop_feature_solver.md`. No code changed.
`integration` was still `3194db7b` (the branch's base), so the merge was a
fast-forward. The merged tree `21808e88` is the handoff's own tree.

## What I verified

- **Which run this is.** It is the first run. `docs/sessions/active/` holds
  this handoff. Every lesson and page file arrives as `A`. Only the scope file
  and two issues are `M`, and those changes are a Status column and two
  appended sections.
- **Every number in parts 1, 3 and 6, re-read by my own script** off the
  tactical's scratch projections (`data/scratch/walk1203/`). They were built
  from `795656fe`, whose code is integration's.
  - Composed totals: −7 ±2.120827 / RSS ±1.007617, +72 ±0.686229 / ±0.245246.
  - First cut: ±2.43376 / ±1.038729 and ±0.860797 / ±0.299277.
  - Margins: composed −0.129136 and +1.314401, first cut −0.442069 and
    +1.139833.
  - Gaps' first-cut figures: ±0.431973 and ±0.312201.
  - Per stop: 18 `first_order`, 11 `held` and 25 gaps, by the reasons the
    page lists (9 + 3 + 2 + 2 + 2 + 2 + 1 × 5 = 25).
  - Frames: `summary` 159 records, 138 features, 78 bound. `coverage` 67 ends:
    50 bound, 15 mate, 2 none.
  - The top five rows of each stop match the page to four places.
  - RSS check by hand: −6.9917 + 1.0076 = −5.984, so it passes by 0.984.
- **The lug hand case.** Its inputs match `sensitivities.json`: the frame's
  `first`/`second`, with `first` = (−0.028638, −0.999590, 0). I re-did the
  arithmetic from the printed `s` vectors and got 0.157368 and 0.154195, as
  the page says. The page's "agree to every digit" holds. This is the failure
  the previous walk review caught.
- **The binding log.** Recomputed after the walk with `sha256sum * |
  sha256sum`: 201 files, `067899fe…01da4d`, the same as the page. That is 200
  events plus the README, which matches "Jeff's log through 0200". 0174–0179
  are Jeff's events and 0180–0200 are proposals, as the lesson says.
- **The lesson's whole-set claims.** All 11 night-2 handoffs are in
  `completed/` on `3194db7b`. `git log 3194db7b ^master` has 167 commits.
  master's last `tolerance_stack/` change is 12-02.
- **The shots.** I looked at t1, t4, r_b_lug and r_m7_1. Each matches its
  alt text and its row: the header's four *incomplete* checks with the right
  margins, the Unbound 59 / Unchecked 14 filter, the lug's far wall, and the
  stop face's ring. The seven two-support shots the page links resolve on
  integration.
- **Issues.**
  - The two new issues have well-formed frontmatter.
  - Neither duplicates an issue on integration or master. The mount-end issue
    they cite, `ISSUE_20261130_…_three_questions`, is resolved and asks other
    questions.
  - In the clocking-pattern bug, `_pattern` hands `_why_no_frame` a record
    that has a frame (`tolerance_stack/zone_rules.py:1578-1579`), as the issue
    says.
  - The `zone_rules` addendum's target is `open`. The budget addendum's
    target is `deferred`, but it is a `suite_over_budget` measurement, which
    the canonical rule says to append.
- **The handoff's scope fences hold.** No code changed. Nothing was written
  to the binding log. 8000 was not served (the page used port 8895).

## Tests

- **Pre-merge risky subset** (prose in a tracked doc, plus `tests/test_topology.py`,
  which cites the scope file): `pytest -q tests/test_tolerance_stack.py
  tests/test_provenance.py tests/test_thermal_exception_list.py
  tests/test_claims_registry.py tests/test_topology.py`: **419 passed**.
- **Fast tiers (post-merge).**
  - `node apps/annotate/run_tests.cjs`: **333/333**.
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/walk1203`:
    **626/628**, with `[real]` armed and paired to this code tree.
  - The two reds are the open fixture-shape drifts
    (`ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_…` and
    `…_node_size_keys_…`), the same two the tactical recorded. Those two open
    issues describe one defect, which is a matter for triage.
- **Browser tier and witness gate: not run.** The diff touches nothing outside
  `docs/`, and CLAUDE.md's table says such a diff runs the two fast tiers
  only.
- **Post-merge default tier:** see "Default tier result" below.

## Findings

**Nits — fixed inline (a correction blockquote, the established form):**

1. Part 2 of the page said "High proposals stand already and are not
   counted". The table under it then counts seven high proposals (0181, 0191,
   0192, 0195–0198). The rule is right: each of those is on a surface Jeff
   bound, so it is a suggested correction. The sentence misreads that. I added
   a three-line correction blockquote under it, and changed no number.

**Nits — left as is:**

2. Part 2 says "three lists" but links two files. The first file has two
   sections, so this reads correctly once the file is opened.

No blockers. No should-fix findings.

## Overlay

`docs/prompts/REVIEW_AGENT.md` has two changes:

- The "agrees to every digit" entry now says where a walk's composed numbers
  live, so one script can re-read them.
- A new entry covers a walk's ask-rule that its own table contradicts.

## Default tier result

`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`,
single process, in the review worktree at the merged tree `21808e88`:
**2 failed, 3126 passed, 21 skipped, 4 deselected in 658.99 s**. This
matches the tactical's run.

- **Failures.** The two failures are `test_viewer_js_suite` and
  `test_annotate_js_suite`, which are red by design in a worktree. Both tiers
  pass when armed (above).
- **Skips.** They are the `[real]` frames, sensitivities and
  contact-suggestion readers, because the main checkout's projections were
  built on master. The tactical re-pointed them at the scratch root and got
  130 passed. I did not repeat that, because the code tree is identical.
- **Contention headers.** This repo's conftest prints neither the concurrent
  pytest line nor the full-suite lock line, so there is nothing to quote.
- **Ledger.** The run is recorded with `--role review`: **OVER BUDGET by
  0m59s**. I appended the measurement to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- **Data.** The main checkout's `git status` is clean after the run, and the
  binding log's digest is unchanged (`067899fe…01da4d`).

The tactical's scratch root `data/scratch/walk1203/` is left in place. The
"agrees to every digit" overlay entry relies on a walk's root surviving its
review, and triage can delete it.

**Verdict: APPROVE**, 0 blockers.
