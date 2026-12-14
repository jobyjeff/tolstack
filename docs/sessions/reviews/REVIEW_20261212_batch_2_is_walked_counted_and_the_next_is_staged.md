---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_batch_2_is_walked_counted_and_the_next_is_staged.md
reviewer: agent
date: 2026-12-12
verdict: APPROVE
blockers: 0
---

# Review — batch_2_is_walked_counted_and_the_next_is_staged

**Verdict: APPROVE.** The handoff's nine deliverables are in the tree or on
`master`: the review page with the count in its first line and a picture for
every acceptance line and finding; the plan's State column, status column and
count row for 2026-12-12 and nothing else in that file; three issues filed and
one measurement appended; ten batch 3 handoffs committed at the main checkout's
sessions root through the guard's carve-out, every frontmatter parsing and every
`depends_on` resolving; and a lesson with the off-list findings and the one
acceptance-list change. The diff touches nothing outside `docs/`. One number
was fixed inline (below); one should-fix is filed as an issue; the rest are
nits recorded here.

## What was reviewed

- Branch `handoff/batch_2_is_walked_counted_and_the_next_is_staged`, two
  commits `a52db35b`, `d350da57` on `bf96371a` (= `integration` at review
  start and at the merge; a fast-forward). 134 files: the review page, 127
  shots (14.7 MB; batch 1's folder is 19 MB), the lesson, three new issues, an
  addendum to the budget issue, the plan.
- `master` `af3f822c` (the batch 3 staging commit, 10 files, 1237 lines; the
  main checkout clean on `master`, nothing else uncommitted).

## What was verified

**The count, re-derived from the scratch root the page names**
(`C:\workspace\tolstack\data\scratch\b2walk\data\projections\viewer\`), not
from the lesson:

| Part of the count | Page says | Re-derived |
|---|---:|---:|
| Open rows of "Blade pitch at the end stops" | 5 at each stop (2 `no_rule`, `contact_no_closed_form`, `unresolved_loop`, `no_value`) | 5 `gap` rows at −7 and at +72, the same five reasons |
| Lines not signed (v2) | 0 (261 of 261, 5 need Jeff) | `checklist.json` counts: 261 lines, 261 signed, 0 wrong, 5 needs_jeff; v1 178 lines |
| Acceptance lines failing | 3 (A1, A2, A8) | A1 and A8 by the page's own pictures and the projection; A2 by the v1 count |
| Count | 8 | 5 + 0 + 3 = 8 |
| −7 / +72 worst case and RSS | ±3.661 / ±1.099, ±2.135 / ±0.459 | 3.661216 / 1.099303, 2.135303 / 0.459203 |
| Drawing-cited values | 46 of 120 (v2 46 linked, 52 hand, 2 waiting; v1 0 of 20) | v2 `state`: 46 linked, 52 hand reading, 2 waiting (100); v1 20 hand reading |

**Jeff's logs were not written.** `data/inbox/feature-identity/` is 212 files,
newest `0211_pitch_arm_datum_a_proposed.json` at 2026-12-12 01:04 (the walk ran
from about 19:00); `data/inbox/model-review/` is 268 files, newest 01:26. The
page's digest method is not recorded, so its hash was not reproduced; the file
counts and the mtimes stand in for it. The scratch copy's `model-review` holds
the eight walk events `0269`..`0276` with the twin `seq`s the issue describes
(269, 269, 270, 270, 271, 271, 271, 272).

**The rate table's clock** matches the board commits on `master` for every row
spot-checked (the small-findings handoff 12-11 12:27 → 12-12 14:50, the
four-drawings handoff 03:20 → 04:06, the blade root 20:59 → 00:51, the grid
14:50 → 19:02). The four-drawings handoff has no `REVIEW_*` on any ref, as the
issue says; the ledger holds its witness row (4 s) and a `partial` browser row
that died on a missing `part_mesh_aliases.json` in the review worktree.

**The plan.** The diff changes the State column's header and nine cells, the
acceptance table's new column, and one count row; no link, acceptance line or
rule. No claim fence in the file.

**Batch 3 on `master`.** `dispatch.lifecycle.parse_frontmatter` over the ten
files, run where they live: every one returns `model` (eight opus, one sonnet,
the reviewer fable), `priority`, `hitl: false`, `needs_trunk: false`, and
`depends_on` whose every slug is a file in the sessions tree. Four handoffs
name this handoff; the chains are lane A (3), lane B (4), lane C (1), lane D
(1); the closing reviewer names the four lane ends. The closing reviewer's text
says "stage batch 4", "192 → 8", and that the third stop rule fires for batch 4;
no staged handoff carries "of 103", "Do not stage batch 3" or the 12-11
figures. None of the ten is on the handoff branch.

**Issues.** The three new files open with the frontmatter block; `type`,
`priority`, `status` are in the closed sets; `found_by` names this handoff and
none carries `handoff:`. No twin on `HEAD`, `integration` or `master`. The
eight issues the page and the issues cite by name exist on `integration`.

**The two findings I could read in the code**: "no joint block" is
`apps/viewer/views/stack.js:84`; the verdict sentence is `apps/viewer/viewer.js:368`
(`VA.VERDICTS.marginal.title`).

## Findings

### Fixed inline

- **The scratch copy holds eight sign-off events, not seven.** The page's line
  under the digest table and the lesson's "Decisions taken" both said seven;
  the files are `0269`..`0276` and the issue's own presses sum to eight
  (2 + 2 + 3 + 1). Both now say eight (`79abfdbe`). No behaviour, no test.

### Should-fix, filed

- **Three cited pictures do not show what their cell says**
  (`ISSUE_20261212_a_walks_cited_picture_can_be_blank_or_another_lines_bytes_and_still_read_as_evidence.md`,
  low, `audience: strategy`). A4's "the two waiting" link is a 2.5 KB PNG of an
  empty PREVIEW pane, byte-identical to the small-findings issue's "The joint
  opens" picture; A6's "stop pressed" link is the header crop, byte-identical to
  the header at rest and to "Export points" pressed. 28 of the 127 shots are
  byte-identical to another. The lines hold on their other pictures and on the
  projection, so this is not a blocker; it is a rule the walk's driver and the
  next reviewer's handoff should carry, which is a strategy change, not a
  reviewer's. Overlay entry added.

### Nits (recorded, not filed)

- The lesson says every frontmatter "parses (printed in the report)", but the
  printout is in neither the lesson nor the page. Re-run here; all ten parse.
- Eight of the ten staged handoffs are `model: opus`, against the template's
  30–50% calibration. The handoff under review told its author "opus for
  anything in `apps/` or a topology file", which covers all eight, so this is
  the instruction's choice, not the author's.
- The page's "Lines signed 171" (the rate) and "169 lines signed" (the count's
  fall) differ because v2 lost two lines with the blade-root node and the
  rate counts the two sessions' sign-offs; the page does not say so.

## Test record

The diff touches nothing outside `docs/`, so by the environment table the
review owes the default tier and the two fast tiers, not the browser tier or
the witness gate (no suite or guard changed; the witness runner selects on
hunks and the diff has none in a harness file).

- **Tactical record:** default tier `2 failed, 3296 passed, 26 skipped, 5
  deselected in 710 s` in its worktree (the two worktree JS-suite wrappers),
  the two fast tiers green; ledger row recorded. Consistent with the diff.
- **Pre-merge risky subset** (on the handoff tree, which is the merged tree:
  the merge is a fast-forward): `tests/test_claims_registry.py
  tests/test_provenance.py tests/test_topology_prose_for_a_reader.py
  tests/test_viewer_readme_doc_facts.py tests/test_sop_vocabulary.py
  tests/test_mesh_route_doc_facts.py` — **1316 passed in 16.8 s**. These are
  the scans that read the live-document corpus the plan and the overlay sit in.
- **Fast tiers, post-merge, this worktree:** `node apps/viewer/run_tests.cjs`
  **549/549**, one tier skipped (`[real]`, no projection in a worktree — not
  run, not passed); `node apps/annotate/run_tests.cjs` **344/344**.
- **Default tier, post-merge, this worktree** (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`,
  single process, no other suite running): see the line appended below once
  the run ended.
- The suite does not print dispatch's two contention header lines; nothing
  else was running in this worktree or the main checkout during the run.
- Not run: the whole browser tier and the witness gate (a docs-only diff);
  the `[real]` checks, which skip in a worktree against the main checkout's
  trunk-built projections.

## Merge

Fast-forward of `handoff/batch_2_is_walked_counted_and_the_next_is_staged`
onto `bf96371a`; no conflict, no markers. Landed on `integration` with
`git fetch . review/<slug>:integration` after the default tier.

## For the next reviewer

Batch 3's closing reviewer is staged on `master` and waits on four lane ends.
Two of the three loop-ending or linking handoffs so far reached `completed/`
with no review record in the tree (the issue above carries both sightings);
this report is committed on `review/batch_2_is_walked_counted_and_the_next_is_staged`
before the landing so that it is not a third.
