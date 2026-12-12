---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_an_accepted_twin_stays_on_the_design_mesh.md
reviewer: agent
date: 2026-12-11
verdict: APPROVE
blockers: 0
---

# Review — an_accepted_twin_stays_on_the_design_mesh

Branch `handoff/an_accepted_twin_stays_on_the_design_mesh` (7 commits, `ee7488ca`..`795bf229`),
merged into `review/an_accepted_twin_stays_on_the_design_mesh` at `2e34bcf9` on top of
`integration` `25f1d472`. Containment checked before the merge: the handoff was not already on
`integration`.

## What the work does

When a feature is bound by a human on the mesh the page draws (the design pitch link, 213862-002,
`b221f534`), accepting an agent's proposal whose faces all twin faces of that mesh (0195/0196, on
blade 1's instrumented 546293-002, `99d065c9`) now writes the **drawn** faces. The accept names
each pair it was matched through in a new v1 field, `twins` (proposed token -> bound token).
Python's ratification check (`_answered_proposals`, via the new `_twinned`) takes a paired face out
of the "must bind" set only when the pair names a face the proposal proposes **and**
`face_matches` says the two are one surface. The same tick also answers the old drawn-mesh
proposals the set holds (0010/0013, 0008/0012), as accepts.

## Verified

- **The guard `_answers` protects is kept.** I read `_answered_proposals` before and after. The
  refusal is "a human agreeing to a face nobody proposed". With `twins` absent the old exact rule is
  untouched (`_twinned` returns the empty set). With it, each pair is checked against the target's
  faces and against `face_matches`. The new tests plant the bare accept, a pair that does not
  fingerprint (nudged area) and a pair naming a face nobody proposed, and each is refused with the
  right message. `_check_twins` refuses `twins` on anything but a v1 accept, a bound side outside
  the event's faces, a duplicate pairing and an empty object.
- **The DoD on a scratch copy of Jeff's live log, re-run by me** (copy in a temp dir, the live 211
  files byte-compared before and after: untouched). I drove the page's own `AA.twinPlan` +
  `AA.planEditCommit` in node with the home mesh taken from the feature's human bindings, wrote the
  events into the copy and refolded with `load_models()`:

      pitch_link_upper_sphere_centre (accepting 196)
        before: outcome=one faces=['b221f534:140']
          open: 10 [b221f534:140], 13 [b221f534:140], 196 [99d065c9:62, 99d065c9:63]
        wrote ratifies 0010, 0013 (no twins), 0196 twins {99d065c9:62 -> b221f534:140, 99d065c9:63 -> b221f534:141}
        after: outcome=set faces=['b221f534:140', 'b221f534:141']  open: []
          accepted: 0002, 0010, 0013, 0196
      pitch_link_lower_sphere_centre (accepting 195)
        before: outcome=one faces=['b221f534:104']  open: 8, 12, 195
        after:  outcome=set faces=['b221f534:104', 'b221f534:105']  open: []
          accepted: 0001, 0008, 0012, 0195

  This matches the lesson's numbers exactly.
- **The DoD's feature name.** The handoff asked for `pitch_link_lower_race_bore`. The lesson says
  0196 names `pitch_link_upper_sphere_centre`. Confirmed from
  `data/inbox/feature-identity/0196_pitch_link_upper_sphere_centre_proposed.json`. The author
  measured the feature the proposal actually names, and said so. Correct call.
- **Deliverable 2 (0010/0013).** Answered as accepts, not `rejected`. The reason in the lesson holds:
  their face is inside the kept set, and a `rejected` would bar face 140 from ever being proposed
  for that feature again.
- **Deliverable 3.** Rows 2–4 filed as
  `ISSUE_20261211_bound_marks_disagreements_and_the_rearmed_mesh_still_read_one_mesh.md`
  (frontmatter complete, `audience: strategy`, `class: form_arms_one_mesh`, `found_by`, no
  `handoff:`). Both source issues carry addenda and are back-linked to this handoff.
- **The in-browser fold** (`apps/viewer/identity_fold.js`) does not check a ratification's faces,
  so it needs no `twins` reading: the event binds ordinary drawn faces and moves the proposal to
  accepted, as any accept does. No JS key whitelist refuses the new field.
- **No trunk window.** The page Jeff uses is served from the main checkout (trunk), so the JS that
  writes `twins` and the Python that reads it reach him in the same batch merge.
- **Witness enrollment.** One new guard, one spec (three mutations), pin raised 345 -> 346 with a
  new digest. Three existing specs anchored on rewritten lines were re-pointed;
  `tests/test_mutation_witnesses.py` is green. The tactical's `--only` ledger rows: the new spec
  (504 s) and the re-pointed `a tick answering several proposals` (132 s).
- **Design surface.** No user-visible string changed.
- Tolerance-stack mandatory checks 1–7: not applicable — no stack, topology or value data changed.
  The traced ratio is untouched.

## Tests

- **Tactical record:** the ledger has the tactical default-tier row (989 s, over budget, appended
  to the open budget issue) but **no result counts are recorded anywhere** — not in the lesson, the
  issue addendum or a commit message. Per the canonical cadence that voids the benefit of the
  doubt, so the full suite I ran on the merged review branch is also the pre-integration full run
  (the review branch is `integration` + this handoff, nothing else).
- **Pre-merge risky subset** (the annotate and guard rows, plus the docs row for `CLAUDE.md` and
  `ANNOTATION_SURFACE.md`): `pytest -q tests/test_an_accepted_twin_stays_on_the_bound_mesh.py
  tests/test_feature_identity.py tests/test_identity_fold_is_paired.py
  tests/test_propose_bindings.py tests/test_feature_bound_once.py
  tests/test_js_vocabulary_is_generated.py tests/test_js_python_vocabulary.py
  tests/test_part_mesh_aliases.py tests/test_mutation_witnesses.py
  tests/test_architecture_inventory.py tests/test_claims_registry.py tests/test_provenance.py
  tests/test_thermal_exception_list.py tests/test_tolerance_stack.py` — **519 passed** (217 s).
- **Scratch root** `data/scratch/atw1211`, all eleven builders from the review worktree at
  `2e34bcf9` (`--data-root`, `--allow-older-tree`), no dirty stamps.
- **Fast tiers, armed:** `node apps/viewer/run_tests.cjs --repo <root>` **643/643**, freshness line
  paired at `2e34bcf9`; `node apps/annotate/run_tests.cjs` with the root's `topologies.json` copied
  into the worktree **346/346**, no SKIP (unarmed it was 344/344 with the two `[real]` checks
  skipped).
- **Default tier, post-merge, review worktree, run alone:** `2 failed, 3274 passed, 24 skipped,
  4 deselected` in 677 s. The two failures are the worktree-only JS-suite wrappers
  (`test_viewer_js_suite`, `test_annotate_js_suite`), both run armed above. tolstack's suite prints
  no contention header lines. Ledger: OVER BUDGET by 1m17s — appended to the open
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
- **Browser tier, whole, post-merge**: `node scripts/run_viewer_browser_tests.mjs --repo <root>`
  on tree `138f1526` (`2e34bcf9`): **55/56 suites, 1022 checks, 3528 s** (the runner's own
  `merge` ledger row; not recorded by hand). The one red, "the right-click menus", died on an
  early page error (`TypeError … reading 'getBoundingClientRect'` of null, 1/1 sub-checks). Run
  alone on the same tree and root it was **13/13** (261 s), including "the tree's accept against
  the form's tick", which wrote the same event both ways. That is the signature two 2026-12-10
  reviews recorded (whole-tier red, `--only` green), and the suite's flake is filed on trees
  without the change under review, so this is not this diff's; the sighting is appended to
  `ISSUE_20261130_the_right_click_menus_refused_unbind_check_flaked_once.md`. Over the 30-minute
  budget: measurement appended to
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.
- **Witness gate**: `node scripts/run_mutation_witness_tests.mjs --repo <root> --changed-since
  integration --budget-min 10` — **15/15 witnessed, 15/23 reached in 15m08s, exit 0**, among them
  the handoff's new spec (`…7e9f5df5` #1–#3) and the re-pointed `…70876882`. Left to the sweep by
  the budget: eight browser entries, two of them the handoff's re-pointed `browser__real-…70738e19`
  and `…bb51da0e`, which the tactical could not run from a worktree and so had never been
  witnessed after the re-point. I ran both: `--only` each, same root — **2/2 witnessed** (6m25s,
  3m02s), exit 0. The other six are anchored on lines this diff did not rewrite.
- **`integration` moved during the chain** (`the_witness_gate_survives_a_board_move`,
  `the_fresh_reads_sure_findings_are_entered_in_the_model`). Merged in at `206b3575`; the one
  conflict was again the append-only budget issue (kept both). Its diff touches no file of this
  handoff's other than that issue; the risky subset re-run on the merged tree: **519 passed**
  (153 s).
- **After my own doc edits** (overlay, issue addenda, lesson): `pytest -q tests/test_claims_registry.py`
  plus every test file that reads `REVIEW_AGENT.md`, issue frontmatter or `docs/issues` —
  **1688 passed, 1 failed**. The failure is `test_mutation_witness_shadow_concurrency.py::
  test_two_different_repo_roots_both_still_succeed`, a `sweep`-marked test the default tier
  deselects (it ran because I named its file): `copytree` WinError 3 on long `docs/sessions`
  file names under `tmp_path` (MAX_PATH), the environment effect the
  `the_witness_gate_survives_a_board_move` review recorded the same day. Not this diff's.

## Findings

### Blockers

None.

### Should-fix

None.

### Nits

1. **No full-suite counts in the tactical record** (above). The run happened (ledger row) but
   nothing says what it returned. Tactical prompt's run-it-and-record-it bullets.
2. **The lesson overstates `_check_twins`.** It says "each proposed side must be on another mesh".
   The code refuses only a proposed token that is one of the event's own faces
   (`feature_identity.py:593`); a proposed face on the same mesh but another face id passes the
   shape check and is left to `face_matches`. Harmless (the design blade's coincident solids are
   one surface by fingerprint), but the sentence is wrong. Fixed inline with a correction
   blockquote in the lesson.
3. **One decision not listed under "Decisions not in the handoff".** In a set only some faces of
   which twin, the twin pairs are still passed (`AA.twinPlan`'s reversed pairs), so a proposal on
   the other mesh **every** face of which twins a face in the set is now accepted through its
   twins, with the set on the drawn mesh. Before, it stayed open. The JS test pins it ("the one
   pair kept for answering") and Python verifies each pair, and it is the same rule the tick
   already applies on one mesh (a proposal the set holds is answered), so I agree with it. It is a
   behaviour change in the "twin-some" arm the handoff called unchanged, so it is recorded here.
4. **No paired-fold case for a twinned accept** in `tests/test_identity_fold_is_paired.py`. Not
   needed today (the browser fold never reads `twins`), noted for whoever next makes the JS fold
   check a ratification.

## Inline fixes

- Lesson: correction blockquote for nit 2.
- Merge conflict (carve-out): `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md` —
  `integration` had appended a 2026-12-11 measurement for
  `a_projection_reads_stale_when_a_linked_drawing_is_re_exported`, the handoff appended its own.
  Both are append-only measurements; kept both, integration's first. The same file conflicted
  again on the second `integration` merge (`206b3575`); kept both again.
- Appended: the review's default-tier measurement (budget issue), the browser tier's
  (`ISSUE_20261106_…`), and the right-click flake sighting (`ISSUE_20261130_…`).

## Overlay

Added one Recurring-bugs entry: a DoD that names a feature by a proposal number — read the
proposal's own `feature_key` in the log.

## Verdict

APPROVE.
