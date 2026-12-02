---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_the_walk_works_one_joint_by_hand_and_prints_the_scope.md
reviewer: agent
date: 2026-12-02
verdict: APPROVE
blockers: 0
---

# Review — the_walk_works_one_joint_by_hand_and_prints_the_scope

**Verdict: APPROVE, 0 blockers.** I fixed one thing inline: a correction blockquote on the walk page. I filed one reviewer addendum to an issue and added one overlay entry.

## What the work is

This is a walk. It adds one page (`docs/sessions/lessons/REVIEW_20261202_one_joint_by_hand.md`), 4 shots, a lesson, one new issue and three issue addenda. The only other tracked file it touches is `docs/SCOPE_end_stop_feature_solver.md`. **Every change is under `docs/`, and no code changed.** All files are `A` except the scope file and the three addended issues, which are `M`. Those `M` changes are appends only, apart from the scope's Status cells and its header date, which the handoff asked for. Containment check: the branch was not already on `integration` before this merge.

## What I verified

- **The binding log.** I re-hashed `data/inbox/feature-identity/` in the main checkout: 145 files, digest `3406eae7…5f7c`. This equals the page's before and after values.
- **The nine parts are present.** Each handoff item maps to a section: the top five lines, the S1–S14 and O1–O7 ledger, the hand joint (with 3b, the lug as a what-if), the hand cases, the 50 edges, the binding and ruling counts, the three form fixes, the 14 decisions and the 3 questions.
- **The numbers, re-derived from the walk's scratch projections** (`data/scratch/walk1202`, `_lug`, `_all`, built from `674ede78`):
  - The summary has 11 derived edges and 39 gaps. The gap reasons are 17 / 10 / 4 / 4 / 2 / 1 / 1, the same as table 5's breakdown.
  - All 11 derived rows' translation, tilt and worst-case values at −7 and +72 match table 5.
  - The lug run gives 0.6927 / 0.6787 for the tube and 0.3463 / 0.3394 for the orientation zone.
  - The all-proposals run gives 18 derived and 32 gaps: 7 newly derived, 5 `unresolved_loop`, 2 `held_by_the_feature`, 3 new `no_length`. These are the new issue's counts.
  - `frames.json` has 133 records for 115 features. The study's ends split 20 bound / 9 mate / 34 none, and 30 are proposed. This matches S1, S2 and S12.
- **The arithmetic, by hand:**
  - The mount bore's closed form, (t/4)(‖g_d+g_φ‖+‖g_d−g_φ‖), gives 0.05 × (14.6476 + 15.2690) = 1.49584. The code prints the same four gradients.
  - The lug's two-zone intersection, 0.425025, equals 0.1 × ‖(g_d+g_φ)/2‖. At −7 the two half-gradients point almost exactly opposite each other, so the optimum is one end at radius 0.1 and the other at the centre, as the addendum says.
  - All three hand cases check (1.0 / 0.5, 0.75, 0.15).
- **The shots.** I read `3a` (the form shows bound r 2.4150 and suggests r 6.1450, "fits the mating pin") and `7c` (exactly one yellow ring on the pitch arm). Both show what their captions say. The handoff asked for "the faces lit in 3D". For the mount bore the bound face is a sliver that cannot be seen at this framing, and the page says so.
- **The issues.** The new issue has full frontmatter (`feature` / `high` / `open` / `audience: strategy` / `found_by:`). Searching `integration` for its subject found no duplicate.
- **Mandatory stack checks 1–7.** Not applicable: no stack, element or `source_ref` changed. The page's lug and "every proposal accepted" numbers are scratch what-ifs and are labelled as such on every line.

## Findings

**nit (fixed inline, a correction blockquote).** Part 3f of the page claimed "agree to every digit printed" two lines below its own worst tilt of 0.666 rad, while the code's note says 0.579 rad. The note takes the largest single tilt component of the worst deviation (`_first_order_notes`, `tolerance_stack/body_propagation.py`). At +72 that component is tilt₂ = −0.5787, while the tilt's magnitude is 0.6656 at both stops. The worst cases agree exactly.

**should-fix (filed, not in this handoff's scope since it is a code change).** The first-order flag can miss a round zone whose individual components are under 0.01 rad but whose magnitude is over it. I appended an addendum to `ISSUE_20261202_eight_of_the_eleven_derived_sensitivity_rows_are_zeros_or_past_first_order_and_the_status_does_not_say_so.md`, where the walk already argues for replacing the flag.

No other findings. No design findings: the page is a lesson document, not a user-facing surface.

## Tests

- **Pre- and post-merge, in this worktree on the merged tree (diff `docs/` only, so the overlay asks for the two fast tiers only):**
  - `node apps/viewer/run_tests.cjs`: 522/522, with the `[real]` tier skipped because this is a worktree.
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/walk1202`: **623/623**, real tier armed.
  - `node apps/annotate/run_tests.cjs`: **335/335**.
- **The tactical's record:** one default-tier run, 1 failed (the documented worktree red, `test_viewer_js_suite`), 2875 passed, 1 skipped, single process, 491 s, on the ledger. It is consistent with a docs-only diff, so I gave it the benefit of the doubt.
- **Not run:** the browser tier and the witness gate, because the diff touches nothing outside `docs/`.

## Note for the next reviewer

The tactical's scratch roots (`data/scratch/walk1202*`, `walk1202_tools`, `walk1202_linkage`) are gitignored and safe to delete. The lesson lists them all.
