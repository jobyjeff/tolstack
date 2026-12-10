---
type: review
handoff: docs/sessions/active/HANDOFF_20261209_the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps.md
reviewer: agent
date: 2026-12-10
verdict: APPROVE
blockers: 0
---

# Review — the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps

**Verdict: APPROVE, 0 blockers.** The hub chain is in the composed study at
both stops: 18 rows, 1 term, 2 held zeros and 15 gaps, each with its reason.
The declared gap is gone. All three sheets the handoff named are cited, and
I re-read every cited cell against its document. I rebuilt every projection
from the merged tree, and every figure in the lesson reproduced to the digit.

The handoff branch was not already in `integration`. It merged cleanly into
`review/…` at `5491ba8f`. Since the branch base `0c6f1ec0`, `integration` had
moved only in `apps/viewer/`, `scripts/run_*` and witness specs, and no
builder, `tolerance_stack/` module or topology file changed underneath. One
active handoff was also on the board (`the_same_faces_on_another_mesh_…`), and
nothing of it was merged here.

## Found on arrival

Not applicable: I worked only in the review worktree and a gitignored scratch
root (`data/scratch/rv_hcg1209/`).

## The provenance audit (checks 1, 5, 7)

**Exports, re-hashed:**

| export | sha256 |
|---|---|
| `MS27642G.pdf` | `9b86fd81…6ff5` |
| `212475-003-B.pdf` | `8d1e8572…8d55` |
| `214936-002-A.pdf` | `c92e76b1…5f30` |

All three match their citations. Each drawing has exactly one run in
drawing-checker's `data/runs.jsonl` whose input sha equals it:
`20261209_144251_212475-003-B` and `20261209_144316_214936-002-A`, with the
`ts` as cited. `MS27642G` has `runs: []`, which is correct for a spec. Citing
a PDF in drawing-checker's inbox by absolute path is this model's standing
practice (83 citations), so I did not raise it.

**MS27642G page 2, read off a 200 dpi render:**

- Table I, row −52: bore 3.2500; bore tolerance without S +.0000/−.0005 (the
  box spans −21 thru −96); OD 4.1875 +.0000/−.0010; W .531 and H .469 (box
  −47 thru −64); RIC without S .0003 TO .0015 (box −52 thru −96).
- Table II, box −52 thru −72: radial eccentricity inner .0012, outer .0016;
  lateral .0010 / .0016.

Every cell is as cited, and so is the author's group call. The mm figures are
exact at 25.4. Jeff's quoted ruling matches, word for word, the record in
`dispatch/docs/strategy/HANDOFF_20261209_strategy.md` (15:05) and the bearing
issue.

**212475-003-B:**

- Sheet 1, F7: Ø 92.075 +0.020/−0.005 with ⊥ Ø0.05 A, datum B.
- Sheet 2, C4 (DETAIL B): R 5.417 ±0.025 with ⌓ 0.050 B A / ⌓ 0.040 B /
  ⌓ 0.024 J↔K.

Both are as cited. The ±0.020 profile reading is labelled `inferred` and its
derivation is stated.

**214936-002-A:**

- D6: Ø 8.995 ±0.015, datum A.
- C6: Ø 4.826 ±0.013 with ⌖ Ø0.02Ⓜ A.
- D4: ⊥ 0.03 A, on the end opposite the Ø 8.0 × 100° countersink.

All as cited.

**Nominal inside min/max:** this holds on all nine new values. The MS
nominals equal their max, transcribed as basic +0/−.

**Traced ratio:** no stack changed, so the all-stacks count stands at
**30 traced / 16 inferred / 15 untraced, out of 61 element instances**
(`debug_report_tolerance_stacks.py --ratio`). The model's new citations are
4 traced, 2 inferred, 3 ruled and 0 untraced, and they close five
`size_gap`s.

**Checks 2, 3, 4 and 6:**

- **2, signs.** The four-leaf chain walks the bore and the 12.05 against.
  103.35 + 18.00 − 12.05 = 109.30, the mesh's. Every band is symmetric.
- **3, LMC/MMC.** None is carried.
- **4, RSS.** RSS is computed beside worst case. The verdicts read worst
  case.
- **6, cotter hardware.** None. The analogous caveat, that the composed stop
  is incomplete with 20 gap rows, sits on both checks.

## Re-derived on the merged tree

The scratch root was built by all nine builders from `5491ba8f`, every stamp
paired. Before and after, the composed −7 went from ±2.7949 / ±1.0587 /
−0.8032 to ±2.8170 / ±1.0589 / −0.8253. The composed +72 went from ±1.2786 /
±0.3575 / +0.7220 to ±1.2997 / ±0.3581 / +0.7009. Rows went 54 → 72
(30/22/20 and 26/26/20). The first cut went −0.442 → −0.874 and +1.140 →
+0.828. All of it is as the lesson says.

The composed totals moved by exactly the one hub term (+0.0221 and +0.0211),
so no other row shifted. I re-did the hand row: √(129.666² + 44.165²) ×
0.025/154.89962 = 0.022108.

**The widened callout reader** is narrow. An unsigned upper limit
(`Ø 106.310 0.000/-0.025`) reads. A bare `Ø 10 1/2` stays unread. A Unicode
minus stays loudly unread. `(CC)` and `J↔K` are masked, never datums.

## Tests

- **Tactical record:** `2 failed (JS wrappers), 3190 passed, 23 skipped` at
  `84d40f0c`, with skips named and re-armed through plugins. This is
  consistent with the diff, so I gave it the benefit of the doubt.
- **Pre-merge risky subset**, on the merged tree: `test_kinematic`,
  `test_zone_rules`, `test_feature_frames`, `test_topology`,
  `test_topology_projection`, `test_tolerance_stack`,
  `test_viewer_projection`, `test_body_propagation`,
  `test_architecture_inventory`, `test_mutation_witnesses`,
  `test_claims_registry`, `test_provenance`, `test_model_view` and
  `test_topology_map`. **929 passed, 14 skipped.**
- **Post-merge default tier**, in the review worktree:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rs --no-header`.
  - **Result: 2 failed, 3191 passed, 23 skipped, 4 deselected in 606 s.**
    That is OVER BUDGET by 7 s on the ledger, appended to
    `ISSUE_20261022_the_default_test_tier_…`. It was contended: the browser
    tier ran beside it.
  - The repo's conftest prints no contention header lines.
  - The 2 failures are the two JS-suite wrappers, red in any worktree. Both
    suites I ran armed, below.
  - The 23 skips are `[real]` readers of master-built projections, plus one
    mesh not installed.
- **The skipped `[real]` readers**, re-pointed at my root (the tactical
  agent's plugins): `test_body_propagation` 16 passed, `test_zone_rules`
  30 passed, `test_feature_frames` 1 passed.
- **Viewer fast tier**, `--repo <root>`: **633/633**, `[real]` paired at
  `5491ba8f`.
- **Annotate fast tier**, armed by copying `topologies.json` in and out:
  **335/335**.
- **Whole browser tier**, `--repo <root>`: 50 of 53 suites green, 3668 s,
  ledger row 2026-12-10T07:55Z. It was contended by the default tier.
  - `a feature's form …` passed 14/14 alone and `the right-click menus …`
    passed 13/13 alone, so both were load flakes.
  - **`the scene pane reads over HTTP` is 9/10 alone**, on the chevron
    sub-check. **It is identically 9/10 on `integration` 798cf0bc** (a
    detached worktree, every builder, then removed). So it predates this
    diff, which touches no app code. Filed as
    `ISSUE_20261210_the_scene_pane_over_http_chevron_check_is_red_on_integration.md`.
- **Witness gate** (`--changed-since integration --budget-min 10`, on my
  root): **10/10 witnessed in 1m58s**, 0 left to the sweep.
- **Doc guards after my edits:** `test_tolerance_stack`, `test_provenance`,
  `test_thermal_exception_list` and `test_claims_registry`, **222 passed**.

## Findings

**Should-fix (filed, not fixed):**

1. **`kind: "spec"` with `confidence: "ruled"` is a form the SOP does not
   describe**, and the open fix it collides with would refuse it.
   - The SOP's "A ruling" names only `assumed` with a forge note. The three
     MS27642 citations are a second kind: a ruling of which sheet governs.
     The handoff asked for that form.
   - The ruling has no forge note, and the citations do not say where his
     words are recorded.
   - The open issue's fix, `ruled` ⇒ `assumed`, would now refuse them.
   - I appended this to
     `ISSUE_20261202_the_ruled_confidence_word_is_paired_with_nothing_and_the_spec_library_admits_it.md`
     rather than filing a twin. It is a finding against the SOP, not against
     the author.
2. **The ±0.09017 outboard-bearing band reads "eccentricity" as a centre
   distance**, a reading no sheet in hand defines.
   - If MIL-B-7949 means a full indicator reading, the band would be ±0.0546.
   - Nothing folds it today: the row is a gap.
   - Filed as
     `ISSUE_20261209_the_outboard_bearings_ruled_band_reads_ms27642s_eccentricity_as_a_centre_distance_on_no_sheet.md`
     (low, strategy).

**Nits:**

- **Lesson.** It said later commits touched "docs, issues and tests only".
  They also edited four topology notes, which are a projection input but
  carry no value. I added a correction blockquote inline.
- **The composed study now misses about 0.43° at −7** that the first cut
  folds: the hub's datum chain reads `locates_no_joint`.
  - This is stated plainly on the rows and in the lesson.
  - It is owned by the deferred strategy issue
    `ISSUE_20261202_the_blade_roots_two_bearings_are_one_node…` (wakes
    2026-12-18), to which the author appended the measurement.
  - This is not a defect of this handoff. It is the study's largest open
    hole.

**Scope.** The handoff fenced off `apps/`, and `apps/viewer/tests.js` is
touched anyway. The change is a test-only number pin plus one `[real]`
allowance for `beside` rows, both forced by the projection change, and the
lesson names them. No app code moved.

## Fixed inline

- The lesson's correction blockquote.

Everything else I wrote is a review artifact: this report, the overlay entry
("A `ruled` citation on a kind the SOP does not describe"), and the issue
addenda and files above.

## Blocked actions

- `git push origin integration`: refused by the auto-mode classifier
  (`[Sensitive Information Leakage]`), in the same call as the local
  fast-forward. That landing re-ran alone and holds: `integration` → `37697c73`,
  the handoff contained. The push is left for the operator; it changes only
  `origin/integration` to match local, and is safe any time.
