---
type: review
handoff: docs/sessions/active/HANDOFF_20261212_a_sign_press_is_one_event_and_says_so_while_it_writes.md
reviewer: agent
date: 2026-12-12
verdict: APPROVE
blockers: 0
---

# Review 2026-12-12 — a_sign_press_is_one_event_and_says_so_while_it_writes

**Verdict: APPROVE, 0 blockers.** One inline bookkeeping edit (below), no
should-fix left unfixed, no design finding.

The branch is the first run of this handoff (`docs/sessions/active/` holds the
one handoff it worked; every lesson, shot and spec file arrives as `A`, and the
three re-pointed specs, two issue addenda and code files as `M`). Review branch
had no prior commits. `handoff/…` was not already in `integration`.

## What was verified

**Deliverable 1 — one press, one event, from what was pressed.** `signLine`
(`apps/viewer/topology_app.js`) now calls `VA.buildReviewEvent` synchronously
at the press. That copies `answers` into a fresh object, so answers clicked
during the write cannot reach the event. The writer's `build(seq)` is
`Object.assign({}, pressed, {seq})`, a shallow copy of an event that already
holds its own `answers`, so that is safe too. Its refusals ("answer every
question", verdict and answer contradictions) come back as a rejected promise
before `grant()`, so no folder is asked for. `go.onclick` sets
`draft.writing`, and `draft.show` disables the button, sets `aria-busy` and
shows "Signing…". A failure re-arms the button and puts `folderAskWords` in
`said`. `ReviewWriter.write` keeps a `_writing` flag and refuses a second call
while one is in flight, which covers callers that bypass the button.
Cross-line case: while line A's write is in flight, a press on line B is
refused with "a sign-off is already being written" in B's `said` span.
That is ordinary words and acceptable.

**Deliverable 2 — the next seq without reading every file.**
`write_served_log` (Python) and the page's writer both emit
`{schema, files, events}`, index for index. `readInbox` lists names, takes
every name the served copy carries from it, and opens only the rest. A copy
with no `files` (or mismatched lengths) is read past, whole. After the write
the writer lists the inbox again and opens only new names. If one of them
carries this event's seq, the event is re-numbered past all of them and its
own file rewritten once (`renumbered`). The fast tests cover all three:
opened 2 of 40 with 38 served, then 0; a second write refused; a twin
re-numbered.

**Deliverable 3 — the builder notes twin seqs, never repairs.**
`mr.twin_seqs` plus `twin_seq_notes` print `note:` lines and exit 0.
`test_the_builder_notes_two_signoffs_that_carry_one_seq_and_folds_on` pins
both the note and silence on a clean log. I re-derived it on real data:
Jeff's log gives `[]`. The walk's scratch copy gives three twin groups (seq
269, 270, 271×3).

**Deliverable 4 — the suite.** Three fast, three browser and one python
guard, each with a spec. `DECLARED_GUARDS` was raised by exactly +3/+3 with
matching enrollable counts, so no claim of un-witnessability. Three specs
were re-pointed where their anchors moved. The browser check holds the press
at the inbox listing (`window.__listGate`), which is where the event gets
built. The lesson's gotcha, that a hold at the file's close cannot see a
late-built event, holds up, and I added it to the overlay.

**Lesson audit.** I re-derived these claims:
- Jeff's inbox has 282 files. The first 268 by name digest to `837415c32ec1…ba6a6`, as claimed.
- The 14 new files are all `agent:the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered`, none `viewer:`, as claimed.
- `--only "the model's Checklist"` matches no suite in the runner (0 hits), as claimed.
- The 8 shots are byte-distinct, and I viewed the held in-flight and unanswered shots: they show "Signing…" with Sign off, and "answer every question" with no answers.
- "master is 35 commits ahead of integration": today the branches have diverged (36 / 122). That is loose wording, not a wrong number, so it is left as written.
- The timings table is the tactical agent's measurement through its HTTP grant driver. I did not re-time it.

**Mandatory stack checks 1–7.** Not applicable. The diff touches no file under
`docs/tolerance_stacks/`, `docs/topologies/` or `data/inbox/specs/`, so no
element value, sign, LMC/MMC mapping, RSS, nominal or ratio moved. The traced
ratio is unchanged by construction. Nothing was written into drawing-checker
or `data/inbox/specs/`.

**Universal checks.**
- Test I/O stays in tmp dirs and in-memory grants. The `data/inbox` file count and `projections/viewer` listing were identical before and after my post-merge full suite.
- No new operator-facing refusal. The in-flight refusal is on the page's own writer, and the button is off.
- The new guards were observed failing: 16/16 witnessed post-merge.
- The served log's new `files` field has one Python writer, one JS writer and a test on each side.
- No fix-at-one-of-N: the identity log's writer is deliberately out of scope and carried by `ISSUE_20261119_…`, which got an addendum.

## Tests

- **Tactical record:** default tier 3297 passed / 2 failed (the expected worktree JS wrappers) in 701 s. Fast tiers 655/655 and 344/344 on a scratch root built from the branch. Browser `--only "the grid is the checklist"` 20/20. Witness 9/9 plus 1/1. Consistent with the diff, so the benefit of the doubt applies.
- **Risky subset (merged tree):** `tests/test_model_review.py tests/test_architecture_inventory.py tests/test_mutation_witnesses.py tests/test_js_vocabulary_is_generated.py tests/test_js_python_vocabulary.py tests/test_viewer_readme_doc_facts.py tests/test_app_type_scale.py tests/test_projection_provenance.py` gave 196 passed. `node apps/viewer/run_tests.cjs` gave 552/552 with the node-fs tier skipped in the bare worktree, and **655/655 with no tier skipped** via `--repo C:/workspace/tolstack/data/scratch/signpress`. `node apps/annotate/run_tests.cjs` gave 344/344.
- **Default tier, post-merge, review worktree:** `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` gave 2 failed (`test_viewer_js_suite`, `test_annotate_js_suite`, the deliberate worktree reds; both suites are green above through the scratch root), 3302 passed, 26 skipped in 694 s. This repo's conftest prints no contention header lines. The run is over budget by 1m34s: the ledger row is recorded and the measurement is appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- **Witness gate:** `node scripts/run_mutation_witness_tests.mjs --repo …/signpress --changed-since integration --budget-min 10` gave 16/16 witnessed, 0 left to the sweep, in 9m23s, exit 0.
- **Whole browser tier:** `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/signpress` gave **56/56 suites passed**, exit 0, on tree `7e818fac`. The runner recorded its own ledger row. That run includes "the grid is the checklist" 20/20, where the unanswered press showed its words after 120 ms with no folder asked. My first attempt died at import because the review worktree had no `node_modules` junction, so I added one and re-ran.

The scratch root is the tactical agent's `data/scratch/signpress`, built from
the handoff tip. `integration` moved since then only in
`scripts/rebuild_projections.ps1` and its test, neither of which is a
projection input, and the viewer tier pairs that root with the merged tree
(655/655, no refusal).

## Inline edits (review artifacts only)

- `docs/issues/ISSUE_20261212_a_sign_press_says_nothing_…_twin.md`: added
  `handoff:` naming this handoff. It is the issue this handoff was staged to
  fix and carried no back-link, so Complete would not have resolved it.
- Overlay: a new **Recurring bugs** entry, "A page write that builds its
  record after an `await`".
- Over-budget issue: the review's measurement is appended.

## Found on arrival

Nothing. The review worktree was clean, and the only arrival debris was my
own chain's leftover `tmp/mutation-witness-51084` shadow tree, with no
junctions inside. I removed it.

## Note for the next reviewer

The handoff's suite name "the model's Checklist" no longer exists. It is
"the grid is the checklist" since 2026-12-11.

## Landing (2026-12-13)

`integration` moved under the review: `the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered`
landed as `9cb57a52`. Merging it into `review/…` conflicted in two files:

- `scripts/guard_enumeration.mjs`, the fast-tier pin. Integration renamed
  one guard and kept 652 (`27d976fea5e3`). This branch added three, giving
  655 (`d3f2a4fa590c`). Resolution: both comments kept, 655/655, and the
  names digest re-measured on the merged tree with `enumerateGuards()` +
  `guardNameDigest()`, which gave `63ac86f724e3`. The annotate and browser
  pins were unchanged.
- The over-budget issue: both sides appended measurements. Integration's
  was kept first, then this handoff's two.

After the merge, `tests/test_mutation_witnesses.py tests/test_model_review.py tests/test_architecture_inventory.py
tests/test_tolerance_stack.py tests/test_claims_registry.py` gave 280 passed,
and `node apps/viewer/run_tests.cjs` gave 552/552. Integration fast-forwarded
to `2125ad19`, tree `4acd2c15`.

**Not run on the landed tree:** the whole browser tier and the default tier.
Their greens above are on tree `7e818fac`, before integration's v2 topology
change came in. That change does not touch the Sign block, the writer or the
checklist, but it does move v2's rows. So the batch merge's "trees differ"
rule applies, and it should run the browser tier rather than cite my row.

**Blocked actions:** `git push origin integration` and
`git branch -d handoff/a_sign_press_is_one_event_and_says_so_while_it_writes`
were refused by the auto-mode classifier (`[Destructive or Unwanted Actions]`).
Local `integration` holds the work. The push is left for the operator, and
dispatch's Complete removes the branches.
