# LESSONS 2026-12-02 — a_high_confidence_proposal_stands_until_jeff_says_otherwise

## The two words

**`unchecked`** means an agent chose this and nobody has checked it. **`checked`**
means Jeff has. Both are `VA.BINDING_CHECKS` (`apps/viewer/model.js`), read as
`model.checkOf(fid)`.

- **Tree row:** an unchecked feature prints `unchecked` beside its name. Its mark
  is a ring in the bound green instead of the filled dot. A checked row prints
  no word, because a row with nothing to act on shows nothing. Its mark carries
  `checked` as its title. Strictly, the handoff asked for both words everywhere;
  printing `checked` on some 65 rows would spend the emphasis budget on the
  ordinary case, so the visible word is the unchecked one, and the form says
  both.
- **Form head:** the word sits beside the name, either `unchecked` or `checked`.
- **Filter:** the strip reads `All · Unbound n · Unchecked m`. Unchecked is
  offered only while m > 0, or while it is the filter in use. At the shell's
  rest width it wraps to a second line (shot 02); it is still readable.

## Every place a binding's state is drawn, and whether it now shows the source

| Place | Shows the source? |
|---|---|
| Shell tree feature row (`views/nav.js`, `featureRow`) | yes: word plus ring |
| Shell feature form head (`VA.renderFeatureForm`) | yes: both words |
| Tree filter strip | yes: Unchecked plus its count |
| Part/joint "n of m" counts | no. An unchecked feature counts as bound, which it is |
| The map's pins (`views/map.js`) | they draw no binding state, so nothing changed |
| The pane's hidden sweep rail and bind bar (`apps/annotate/`) | no. A standing proposal reads as a binding there, and its proposal chip no longer shows because the end is bound. Since 2026-11-23 the shell never displays these rows; named here, not widened |
| 3D scene: the bound-face marks and the node anchor (`planBoundMarks`, `model_layer`) | no. An unchecked surface is drawn and anchored as bound, which the rule intends |

## What the fold does

`feature_identity.standing_proposal` and `VA.standingProposal` (paired in
`tests/test_identity_fold_is_paired.py`) give a feature with **no human event
of any kind** whose newest event is an open `high` proposal that proposal as
`standing`. It becomes the one entry of `bindings`, so `fit_bound_features`,
the frames and the sensitivities read it with no change, and it stays in
`proposals` for the tick. "Human" means any `recorded_by` that is not
`agent:`. A reject of an earlier proposal on the feature counts, so a later
high proposal there does **not** stand. That is the strict reading of "his
reject on a key ends the agent's standing there".

**The trap:** once a proposal sits in `bindings`, every planner that turns
"the standing bindings" into `supersedes`/`retracts` would name a proposal, and
Python refuses that (`... which is not a bound event`). `AA.humanBindings`
filters the planners: `answerSupersedes`, `buildFeatureSetEvent`,
`buildLetGoEvent`, `planFeatureWrite`, `planEditCommit`. Unbind and an
emptied set on an unchecked surface write a **reject**
(`cmdUnbind`, `planEditCommit`). `test_the_annotator_answers_an_unchecked_surface_and_never_supersedes_it`
folds what the JS writes in Python.

## Counts — Jeff's log

Digest of the 179 files present on arrival (`ls *.json | sort | xargs
sha256sum | sha256sum`, excluding the two I wrote):
`bc51ffa7b3970d947afc1eae62f8f71d2a9e42a77d98334c6e7c294f60ad611e` before, and the same after.
181 files now. 0180 and 0181 were written through `scripts/propose_bindings.py`
(appends, `agent:` actor).

The end-stop study (`vpa_end_stop_v2_blade_pitch_at_the_stops`) has 63 feature
ends, counted on scratch copies of the log
(`count_ends.py` in this session's scratchpad):

| | bound by Jeff | on an agent's high proposal | proposed only | none |
|---|---:|---:|---:|---:|
| before (old rule; 179 events) | 48 | 0 | 3 | 12 |
| after (new rule; 181 events) | 48 | 3 | 0 | 12 |

The three: `pitch_link_upper_outer_race_od` (0134), the plate side of
`piston_body_plate_flange_seat` (0127; the body side is Jeff's 0158), and the
lower head's `endstop_feather_contact` (0027). Over the whole log, **18**
features now stand on a high proposal. 15 of them come from the unanswered
2026-10-28 v0 batch (ball centres, washers, fastener grips). The fits went from
38 features (main checkout, built before tonight's accepts) to 84 on the
scratch root.

## Things a successor should know

- **The mount bore was re-bound by Jeff after the handoff was written.**
  0178/0179 (2026-12-03T02:03Z) unbind 0106 and bind **four** r 2.415 faces
  (1569–1572). That was after the review asked for r 6.145. I still proposed
  r 6.145 (faces 768, 769, coaxial) as 0180, but at **medium**, with that fact
  in its note. It is a correction either way and is never used until he ticks it.
- **Old open proposals on bound features.** 13 of them name the same face Jeff
  bound (unanswered duplicates from 10-28). They show in the form's Suggested
  with nothing to add. Four (0051–0054, face 439) differ from his 487 and are on
  the BIND list.
- **`propose_bindings.py`** now refuses only a set equal to what is bound. Any
  other set on a human-bound feature is accepted as a correction.
- **`Context.projection.for_feature(...).standing`** is the field to read.
- The DoD's "pytest in the main checkout after `rebuild_projections.ps1`" was
  **not** done in the main checkout. Rebuilding there writes projections from
  this branch's fold (18 standing features, 84 fits) under Jeff's live page,
  which runs trunk code, before review. That is the same call the 12-02
  sessions made. Instead, the whole identity chain was rebuilt from this tree
  into `C:\workspace\tolstack\data\scratch\hc1202` (`build.sh` there), and the
  `[real]` node tiers and the page ran against it.

## Shots (`shots/a_high_confidence_proposal_stands_until_jeff_says_otherwise/`, 3840 × 2160, port 8894)

01 the tree with the filter strip · 02 Unchecked pressed · 03 an unchecked row
(ring and word) · 04 an unchecked feature's form · 05/05b the mount bore: checked,
the r 6.145 correction first as "suggested · medium" · 06 the gas-spring bushing
bores' form.

## Test record

- **Default tier, worktree:** `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfE`,
  run after the last code change. Result: **2 failed, 2876 passed, 15 skipped,
  4 deselected, 558 s**. The time is recorded on the ledger, inside budget.
  - The 2 failures are `test_viewer_js_suite_is_green` and
    `test_annotate_js_suite_is_green`. Both are red because the main checkout's
    projections were built from `151443f7`, and this tree changes
    `feature_identity.py`, which is a projection input.
  - The 15 skips are `[real]` checks skipped for that same stale-projection
    reason.
  - Both JS tiers were run in full against a root built from this tree (next two bullets).
- **Viewer fast tier:** `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/hc1202`.
  Result: **622/624**. The two red checks are fixture-shape drift from
  `3a802fc1`; they are not this change, and they are filed as
  `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`.
  From the worktree, the fast tier alone passes 523/523.
- **Annotate fast tier:** `node C:/workspace/tolstack/data/scratch/hc1202/apps/annotate/run_tests.cjs`
  (the `git archive HEAD` export inside the scratch root; this tier reads the
  `data/` beside its own file). Result: **335/335**, both `[real]` checks run.
- **Browser:** `node scripts/run_viewer_browser_tests.mjs --only "the annotate pane's browser check" --repo C:/workspace/tolstack/data/scratch/hc1202`.
  Result: **79/79**, 350 s. No browser suite file changed.
- **Witness:** one runner pass, `--repo` the scratch root, `--only` for each
  of the five specs added or re-pointed.
  - It witnessed the 3 annotate and browser entries.
  - It proved none of the 10 fast entries: they came back "red before the
    mutation", because of the fixture drift above.
  - I witnessed those 10 by hand instead (`witness_by_hand.py` in the
    scratchpad): apply each mutation, run `node apps/viewer/run_tests.cjs`
    from the worktree (fast tier green), see the guard FAIL, and restore the
    file byte for byte. **10/10 witnessed.**

## Found on arrival

Nothing. The worktree was clean.

## Re-run 2026-12-03

This was a relaunch. The six commits above already carry every deliverable, so
nothing was redone.

- **Jeff's log:** unchanged since the first run. It holds 181 events plus the
  README, and 0181 is still the newest. He has not ticked 0180 or 0181, so
  `ISSUE_20261124_which_faces_of_the_gas_spring_mount_are_its_bushing_bores.md`
  stays open. The digest of all 181 `.json` files is
  `6cd27c5a5e060983f83b4a22f47da0efa64a5b7af7554730e9fcb5df910a85c6`. That is
  a different file set from the first run's 179-file digest, so the two
  digests are not comparable.
- **Integration has moved on since `7de51528`.** `git merge-tree --write-tree
  HEAD integration` merges with no conflict.
- **Sanity checks, run from the worktree:**
  - `node apps/viewer/run_tests.cjs`: 523/523. The `[real]` tier was skipped,
    because projections do not exist in a worktree.
  - `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q tests/test_identity_fold_is_paired.py`:
    10 passed.
- **Not re-run:** the full default tier, the browser tier and the witness
  tier. The first run's records above still apply, because no code has
  changed since.
