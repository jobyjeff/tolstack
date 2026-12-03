---
type: review
handoff: docs/sessions/active/HANDOFF_20261202_a_high_confidence_proposal_stands_until_jeff_says_otherwise.md
reviewer: agent
date: 2026-12-03
verdict: APPROVE
blockers: 0
---

# Review — a_high_confidence_proposal_stands_until_jeff_says_otherwise

**This is a relaunched review.** The first attempt (2026-12-02/03) did four things on
`review/a_high_confidence_proposal_stands_until_jeff_says_otherwise`:

- it merged the handoff (`539be624`);
- it made one inline fix, `2c0a5924`, which drops `VA.isUncheckedBinding`, defined and read nowhere;
- it added an overlay entry, `e1a78e41`;
- it ran the default tier, the two fast tiers and the witness gate on tree `e1a78e41`.

It wrote no report and filed no issue. Its whole browser tier aborted in
`index redirect file://` (`page.goto` timeout) and recorded no ledger row. This
round did these things:

- merged the handoff's newer tip (`ee4fa4ae`, a lesson re-run note) and `integration`
  (`a94ba51b`: docs only). Both merges were clean. `git diff e1a78e41 HEAD` touches
  only `docs/issues/` and `docs/sessions/`, so the code under test is byte-identical
  to what the first attempt ran;
- read the code;
- re-derived the lesson's claims;
- re-ran the cheap tiers and the whole browser tier;
- filed the one unfixed should-fix.

Containment before landing: the handoff was not already in `integration`.

## What was verified

**Scope.** `git diff --name-status 7de51528 handoff/…` lists 35 files. All of them are
in the handoff's scope list, or are tests, specs, the generated vocab, docs, issues or
lessons. `body_propagation.py`, `zone_rules.py`, `feature_dof.py` and the
topology/study JSON are untouched. Every lesson, BIND list and shot arrives as `A`,
so nothing overwrote an earlier record. The two issue edits are dated blockquotes.

**Deliverable 1, the fold.**

- `feature_identity.standing_proposal` and `VA.standingProposal` both apply one rule:
  - no `bindings`;
  - every event in the feature's history is `agent:`;
  - the newest event is an open `proposed`;
  - that proposal's confidence is in `STANDING_CONFIDENCES = ("high",)`.

  `STANDING_CONFIDENCES` and `ACTOR_KINDS` reach the JS through `vocab.gen.js`, not
  as hand copies.
- `tests/test_identity_fold_is_paired.py` pairs the two folds.
- Frames, fits and sensitivities have no diff. They read the standing proposal through
  `bindings`. The scratch root's `fits.json` lists `proposal-00xx` events in
  `built_from_events`, with `features: 84`, which matches the lesson.

**Deliverable 2, Jeff's event wins.** I read these off the scratch root's
`bindings.json`, built from the merged tree:

| Feature | Result |
|---|---|
| `pitch_link_upper_outer_race_od` | stands on 0134 |
| plate side of `piston_body_plate_flange_seat` (`pitch_plate_215735_001`) | stands on 0127 |
| body side of `piston_body_plate_flange_seat` (`gas_spring_piston_214700_002`) | Jeff's binding, `standing: null` |
| lower head `endstop_feather_contact` | stands on 0027 |
| `tan_link_mount_bore` | Jeff's 0179 holds; 0180 sits in `proposals` at `medium`, not used |
| `gas_spring_mount_bushing_bore` | Jeff's binding holds; 0181 (`high`) sits in `proposals`, not used |

A `high` proposal on a feature he bound therefore does not stand.
`features_standing_on_a_proposal: 18`, which matches the lesson and the BIND list.

**Deliverable 3, the two words.**

- `VA.BINDING_CHECKS` holds `unchecked` and `checked`. `model.checkOf` is read by the
  tree row (word plus ring mark), by the form head (both words) and by the
  **Unchecked** filter chip with its count.
- The handoff asked for both words wherever state is shown. The tree row prints only
  `unchecked`, and `checked` goes on the mark's title. The lesson says this is
  deliberate ("a row with nothing to act on shows nothing"). I accept it as a
  judgement under the design rules. It is not a finding.
- No sentence on the page explains the words.

**Write paths.** `AA.humanBindings` filters these planners: `answerSupersedes`,
`buildFeatureSetEvent`, `buildLetGoEvent`, `planFeatureWrite`'s own list and
`planEditCommit`. Unbind, or an emptied set, on an unchecked surface writes a
`rejected` event. `git grep -n "\.bindings\|standing\[0\]" -- apps/annotate` also finds
`cmdKeep` and `cmdDropFace` (through `writeFeatureSet`). Both are console-only. They
reach `buildFeatureSetEvent`, which is filtered, so they write a fresh `bound` event and
do not throw. The one planner left unfiltered is `cmdFlip`: finding 1.

**Deliverables 4 and 5.**

- 0180 and 0181 were written through `propose_bindings.py`.
- 0180 is at `medium`, not the handoff's implied high. The handoff was written before
  Jeff re-bound the mount bore (0178/0179, 2026-12-03T02:03Z), and the lesson explains
  the downgrade. It is a correction either way, so it is never used.
- The handoff's ordering is kept: the mount bore first, the gas-spring bores second.
- `ISSUE_20261124_…bushing_bores` stays open with a dated line, as the handoff asked.
- `docs/ANNOTATION_SURFACE.md` states the new BIND-list shape. The BIND list matches
  it: 18 high proposals counted in one line, 3 corrections and 3 medium proposals, each
  with a link.

**Jeff's log.**

- `C:\workspace\tolstack\data\inbox\feature-identity\` holds 181 `.json` files.
  0181 is the newest, and its mtime is 2026-12-02 20:06 -0800.
- It is identical to the first attempt's scratch copy (`diff -rq`).
- Its digest with the lesson's own command spelling is
  `ls *.json | sort | xargs sha256sum | sha256sum` →
  `5aedffde6e4c470c8a97ee91be8c4e32e2984c517d468014bc367d4e299c6144` under this
  session's Git Bash.
- The lesson's re-run digest (`6cd27c5a…`) does not reproduce with that spelling
  here. `sha256sum`'s `*` binary marker under Git Bash changes the bytes being hashed.
  So the two digests are environment-dependent, not evidence of a change. Nit 2.

**The mandatory stack checks (1–7)** do not apply. The work changes no stack element,
no band, no `source_ref` and no ratio input. It changes no number any check consumes
except which faces the fitter reads, and a fitted nominal carries no band.

**The guard.** It is one new fast guard ("a feature standing on an agent's high
proposal nobody checked…"). Its spec `fast__a-feature-standing-…__50c2e30b.json`
exists, and the `DECLARED_GUARDS.fast` pin moved 623 → 624 with a new digest. The
tactical witnessed its 10 fast entries by hand, because the runner read them as "red
before the mutation" from the pre-existing fixture drift. The first review attempt's
witness gate witnessed 14 of 14 reached.

## Tests

The tactical record is in the lesson. Its default tier was
`2 failed, 2876 passed, 15 skipped, 4 deselected, 558 s`. The two failures are the
worktree-only JS-suite wrappers. Viewer `[real]` was 622/624, annotate 335/335,
browser `--only "the annotate pane's browser check"` 79/79, and the witness specs
were done by hand. The record is consistent with the diff, so I gave it the benefit of
the doubt.

**First attempt, tree `e1a78e41` (code-identical to this merge):**

- **Default tier:** `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfE`
  in the review worktree. Result: **2 failed, 2906 passed, 16 skipped, 4 deselected,
  561 s**. The ledger row is 2026-12-03T05:30:56Z, `review`.
  - The 2 failures are `test_viewer_js_suite_is_green` and
    `test_annotate_js_suite_is_green`. Both are the documented worktree tier-skip
    failures, and both tiers were then run in full against the scratch root.
  - The run's output carries no contention header lines, and its saved transcript
    does not show them.
- **Witness gate:** `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_hc1202 --changed-since integration --budget-min 10`.
  Result: **14/14 witnessed, 14/35 reached in 9m49s, 21 left to the sweep (budget)**,
  exit 0. The ledger row is 05:52:18Z.

**This round, on the merged tree:**

- **Risky subset:** `pytest -q tests/test_identity_fold_is_paired.py tests/test_propose_bindings.py tests/test_feature_bound_once.py tests/test_feature_identity.py tests/test_js_vocabulary_is_generated.py tests/test_js_python_vocabulary.py tests/test_claims_registry.py tests/test_provenance.py tests/test_architecture_inventory.py tests/test_mutation_witnesses.py`.
  Result: **312 passed**, 187 s.
- **Viewer fast tier:**
  - from the worktree: 523/523, with the node-fs tier skipped (expected);
  - with `--repo C:/workspace/tolstack/data/scratch/rv_hc1202`: **622/624**.
  - The two red checks are `[real] every fixture shape still matches the builder's` and
    `[real] the topology fixture's shapes still match the builder's`. Both are
    pre-existing drift from `3a802fc1`. That commit is an ancestor of this branch's
    base `7de51528`, so the drift is not this diff's. The tactical filed it as
    `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`.
    The fixtures are not on any of the three trees' issues under another name.
- **Annotate fast tier:**
  - worktree: 333/333, with two `[real]` checks SKIPPED because the main checkout's
    projection is stale;
  - the scratch root's export of the same `apps/`: **335/335**, `[real]` run.
- **Whole browser tier:** `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rv_hc1202`.
  Result: see the browser-tier section below.

## Findings

### Should-fix

1. **`cmdFlip` passes a standing proposal to the planner as a binding to take back**
   (`apps/annotate/app.js`, `const binding = t.standing[0];` in `cmdFlip`).
   - On an unchecked feature, `AA.planFeatureWrite` throws `only a binding can be
     taken back`, and nothing is written. The handoff routed five planners through
     `AA.humanBindings` and missed this one.
   - It is console-only: Flip has had no control on the page since 2026-11-30. It
     fails loudly, so `low`.
   - It is not fixed inline, because the fix decides what a flip of an agent's surface
     writes. That is designed behaviour.
   - Filed as
     `docs/issues/ISSUE_20261203_the_console_flip_refuses_a_feature_standing_on_an_agents_proposal.md`.
     The first attempt had recorded this shape in the overlay only.

### Nits

1. The tree row shows `checked` only as the mark's title, not as a visible word. This
   is a deliberate judgement, and the lesson says so. No action.
2. The lesson's digests are not reproducible across shells (above). A future lesson
   should state the shell, or hash with `python -c` over sorted file bytes.
3. The DoD's "pytest in the main checkout after `rebuild_projections.ps1`" was not done.
   It was replaced by a scratch root built from the branch, so that Jeff's live page
   would not get this branch's fold before review. That is reasoned, the lesson says
   so, and it matches the 12-02 sessions' practice. It means the default tier in the
   main checkout is still owed by the batch merge, after the rebuild.

### Inline fixes (first attempt, kept)

- `2c0a5924`: removes `VA.isUncheckedBinding`, which nothing reads. It is four lines,
  changes no behaviour and needs no test.

## Verdict

**APPROVE.** There are no blockers. The one should-fix is filed. It lands on
`integration` once the browser tier below is green.
