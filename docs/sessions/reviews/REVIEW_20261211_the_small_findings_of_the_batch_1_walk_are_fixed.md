---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_the_small_findings_of_the_batch_1_walk_are_fixed.md
reviewer: agent
date: 2026-12-12
verdict: APPROVE
blockers: 0
---

# Review: the_small_findings_of_the_batch_1_walk_are_fixed

**APPROVE.** Rows 1 to 5 of the walk's issue are fixed as the handoff asked,
row 8 is taken, and rows 6, 7 and 9 are left, each with a sentence. The one
data change (row 3) is a real re-cite. I opened the drawing and the band is
on it. I fixed one stale comment inline. Nothing blocks.

Reviewed `handoff/the_small_findings_of_the_batch_1_walk_are_fixed` at
`b406f21c` (13 commits on `7d013b5d`). It was merged into the review branch
(`6ce73469`), then `integration` was merged in after two more handoffs landed
(`18f4433b`, tree `79f65589`). It was not already contained in `integration`.

## Merge conflicts resolved (both carve-out)

- `docs/issues/ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`:
  conflicted at both merges. Every time, both sides had appended a dated
  measurement at the end. I kept all sections, in date order.
- `docs/prompts/REVIEW_AGENT.md` (second merge): this review's new
  recurring-bug entry and `an_accepted_twin_stays_on_the_design_mesh`'s entry
  were added at the same spot. I kept both.
- `scripts/guard_enumeration.mjs` merged cleanly. Integration changed only the
  `annotate` row, this handoff only `fast` and `browser`. The pin test
  (`test_mutation_witnesses.py`) is green on the final tree.

## The stack (row 3): mandatory checks 1 to 7

The only stack change is `pitch_link_to_pitch_plate` / `bushing_214820`, which
went from `untraced` (Jeff's operator reading, export `unestablished`) to
`traced`. No number moved.

1. **Traces to a document.** I re-hashed
   `C:/workspace/drawing-checker/data/inbox/drawings/214820-002 A.1 BUSHING, PLAIN, ALUMINUM BRONZE, .1900 ID X .1875 LONG.pdf`
   and got `2d6fdedd…f2f5742`, as cited. `data/runs.jsonl` holds exactly one
   row with that sha, `20261130_161352_…`, and its `ts` matches the export's
   `runs` entry. I read the page itself (`page_1.png`). SECTION A-A dimensions
   the bushing's overall length as **4.76 with stacked limits 0.00 / −0.13**.
   The title block reads 214820-002, rev A, sheet 1 of 1, millimetres, maturity
   Released. The run's parse has the same bbox, `4.76 0.00 -0.13`, limits
   +0.00/−0.13. So `traced` is honest: the band is printed on the cited export.
   The export path points into drawing-checker's inbox, which is the
   established pattern (dozens of v1/v2 citations do the same).
   `zone: null` is correct: an A3 sheet with no printed border zones.
   The rebuilt crop resolves (`resolved_by: source_ref_export`,
   `sha256_verified: true`) and shows the callout.
2. **Signs.** Unchanged: an additive element on every path.
2b. **Coherent corners.** Not applicable (no transcribed spreadsheet columns).
3. **LMC/MMC.** Additive external length, so `mmc = max = 4.76` and
   `lmc = min = 4.63`. The drawing's 2X 0.3 × 45° edge breaks do not shorten
   the overall length the stack folds. `fold()` is untouched.
4. **RSS.** Unchanged and computed. The worksheet's asymmetric-band RSS-centre
   caveat still names the bushing, which is still one-sided.
5. **Nominal inside its band.** 4.63 ≤ 4.76 ≤ 4.76.
6. **Quantised constraint.** The MS9363 / MS24665 statement next to the
   numbers is unchanged.
7. **Ratio, computed by me** (`tests/debug_report_tolerance_stacks.py --ratio`):
   *pitch_link_to_pitch_plate 5 traced / 1 inferred / 2 untraced, out of 8
   element instances; all stacks 31 traced / 16 inferred / 14 untraced, out of
   61; seeded 5 of 26, unchanged.* This agrees with the lesson and the pins.
   The two remaining `untraced` (the washer and the eye) are both on the
   ranked gap list (rows 4 and 1), which a test pins.

The laundering guard's new exemption, `RETRACED_TO_A_DRAWING`, is narrow. It
names the element and the part's own drawing, and it requires an established
export with a sha256. The hardware entry stays a workbook transcription, and
the lesson says so.

## The viewer (rows 1, 2, 4, 5, 8)

- **Row 1.** `VA.isWaiting` = loading with nothing read. It clears however
  `load()` settles (`settleLoading`), and a crash lifts `page-waiting`. A
  reload with data on the page never blanks it. All four held-read browser
  checks hold `topologies.json` open on a served page and read the page.
- **Row 2.** The figures wrap at `VA.VERDICT_FIGURE_SEPARATOR`, and the stop's
  name is capped at 14em. The 1366 × 768 check reads both lines inside the
  results box, with no overlapping cells. Shot `05_` agrees.
- **Row 4.** Both folder-ask paths are covered: Sign
  (`views/checklist.js`), and Connect folder / Re-grant through `gesture()`.
  The pane's `noGrant` words are paired with the viewer's in the fast tier.
  The other `String(err.message)` sites are reads and navigation, not folder
  asks.
- **Row 5.** It is a deliberate second row, `VA.TOOLBAR_GROUPS`. The browser
  check reads lines, groups and left edge at 1900 and 1700 px with the pane
  open.
- **Row 8.** `filtering(state)` is the default for `isOpen`, so a fold the
  reader set still wins.

## Tests run

| when | tree | what | result |
|---|---|---|---|
| post-merge 1 | `6ce73469` | default tier, `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider tests/` (review worktree; no contention header lines, this repo's conftest prints none) | 3276 passed / 24 skipped / 4 deselected / 2 failed, both the worktree-only JS-suite wrappers. 661 s, over budget by 61 s; ledger row recorded, measurement appended to the budget issue. I meant to run a risky subset here, and a `sed` slip widened it to `tests/`. So this was the full default tier, and its first ~2 minutes overlapped the scratch build. |
| post-merge 1 | `6ce73469` | scratch root `data/scratch/rvsf1211`, every builder from this tree | 10/10 built, stamps paired |
| post-merge 1 | `6ce73469` | `node apps/viewer/run_tests.cjs --repo <root>` | 645/645, paired |
| post-merge 1 | `6ce73469` | `node apps/annotate/run_tests.cjs` (root's `topologies.json` copied in) | 345/345, 0 SKIP |
| post-merge 1 | `6ce73469` | **whole browser tier**, `--repo <root>` | 55/56. Red: "annotate model in the scene", 19/22 (no anchors message posted). **`--only` on the same tree and root: 22/22.** A whole-tier flake, filed below. |
| post-merge 1 | `6ce73469` | witness gate `--changed-since integration --budget-min 10` | 23/24 witnessed, 24/52 reached in 10m00s, 28 left to the sweep. The miss is pre-existing (see below). |
| post-merge 2 | `18f4433b` | rebuild of the root (integration brought `feature_identity.py`) | 10/10 |
| post-merge 2 | `18f4433b` | pytest subset: `test_tolerance_stack test_topology test_topology_projection test_viewer_projection test_export_stack_tabular test_js_python_vocabulary test_js_vocabulary_is_generated test_viewer_readme_doc_facts test_viewer_deep_link_contract test_mutation_witnesses test_provenance test_architecture_inventory test_claims_registry test_app_type_scale test_thermal_exception_list test_feature_identity test_part_mesh_aliases` | 814 passed |
| post-merge 2 | `18f4433b` | viewer fast tier `--repo <root>`; annotate fast tier | 645/645 paired; 346/346, 0 SKIP |
| post-merge 2 | `18f4433b` | witness gate, same spelling | 23/24 witnessed, 24/52 reached in 9m57s, 28 left to the sweep; same single miss |
| post-merge 2 | `18f4433b` | browser `--only` for the three suites this handoff changed | the study's one sheet 11/11, the model's Checklist 16/16, a study's route and the toolbar's buttons 10/10 |

The whole browser tier ran at `6ce73469`, not at the final tree. The
integration side's two handoffs ran their own whole tiers in their reviews,
and this handoff's three suites were re-run on the final tree. Because the
trees differ, the batch merge's own rule runs the whole tier again.

The tactical record is consistent with the diff. Its default tier (3279
passed, 1 worktree-only red) includes the new tests. Its node tiers ran
through a scratch root built from the branch, and the browser and witness
runners ran `--only` on every suite and spec it added. So the benefit of the
doubt held, and no pre-merge full run was owed.

## Findings

### Fixed inline (comment only)

- **nit, `apps/viewer/views/cards.js:219-223`.** The comment named
  `bushing_214820` as the live example of a loud, unestablished export,
  "whose drawing is not in this repo at all". This handoff made that untrue.
  I reworded it to past tense (`9315c193`). The leadSentence fixture text in
  `apps/viewer/tests.js:1140` says the same, but it is an input string for a
  sentence splitter, not a claim, so I left it.

### Not this diff, but surfaced by it

- **Decayed witness, already filed.**
  `fast__the-mount-without-a-launcher-or-a-launcher-without-the-m__df8f9095`
  is NOT WITNESSED. This handoff's toolbar hunks put it in the gate's
  selection. Applied by hand, the mutation stays green both with this
  handoff's `views/topology.js` and with the base's (`7d013b5d`). So the decay
  predates the diff (the fast fixture's study has no meshed part, so
  `VA.studyHasMesh` is false and the guarded branch never runs). It is
  `ISSUE_20261105_the_mount_without_a_launcher_witness_stays_green.md`
  (deferred); I appended this sighting.
- **Whole-tier-only flake, filed:**
  `ISSUE_20261212_the_scene_suite_gets_no_anchors_message_in_the_whole_tier_again.md`.

### Nits, not filed

- At a narrow results column the margin's " · " stays at the end of the first
  line ("margin +0.701 deg ·" / "RSS +1.643"). It reads fine.
- The bushing's crop frames the callout with the part cut off at the right
  and empty space above. The crop builder's framing is generic and not this
  diff's.
- A read that never settles leaves the page blank with no words. Before this
  diff it showed the wrong words. A local fetch settles, so this is
  theoretical.

### Default tier over budget

661 s against 600 s. The open (deferred) `suite_over_budget` issue already
tracks this, and I appended the measurement there rather than filing a twin.

## Checklist maintenance

New overlay entry under "Recurring bugs": *a data change that retires the
"live example" a code comment names*.

## Landing

`git fetch . review/the_small_findings_of_the_batch_1_walk_are_fixed:integration`
fast-forwarded `integration` `50ff97fa..7d110e77`, and this note follows it.
`handoff/…` is contained in `integration`. Both branches are still checked out
in their worktrees, so neither could be deleted (dispatch's Complete does it).

## Blocked actions

- `git push origin integration`: to publish the landed `integration` to
  GitHub. Refused by the auto-mode classifier (`[Sensitive Information
  Leakage]`). Not retried. Local `integration` is landed. The push is the
  operator's, or the next session that is allowed to push.
