---
type: review
handoff: docs/sessions/active/HANDOFF_20261212_a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived.md
reviewer: agent
date: 2026-12-13
verdict: APPROVE
blockers: 0
---

# Review — a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived

Branch `handoff/a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`
(14 commits, `6a34ca1b`..`4b25693e`). It was cut from `integration` @ `70ddc3d2`,
and `integration` had not moved when this review started. The merge into
`review/…` is `d23e6ad3` (`--no-ff`, no conflicts). This was the first run of
this handoff: the review branch held no earlier attempt, and the lesson arrived
as `A`.

## What the work does

- `value_source` returns `derived` only for a `gap` edge. A `structural` edge
  with no dimension is now `open`.
- `TOPOLOGY_GAP_KINDS` gains `no_value_recorded`, sorted above
  `unverified_value`. Each row's text is the edge's `open` statement, read off
  the raw document by `open_statements()`, or else the edge's name.
- The projected edge now carries `open`.
- `vocab.gen.js` was regenerated. The viewer's `VA.VALUE_SOURCES.open` and
  `VA.GAP_KINDS.no_value_recorded` hold the reader words.
- In the Preview, the confidence chip is dropped when the source chip already
  explains why there is no value. The source chip's hover is the `open`
  statement.
- The grid's sourcing marks gain `derived`. Every gap row about an edge now
  links to that edge.
- `docs/DAG_TOPOLOGY.md` now describes four value-source cases.

## What I verified

- **Deliverables 1–4**:
  - The word is a module constant, and the regeneration was done (the
    vocabulary test is green).
  - `derived` is used only for `gap` edges. This is pinned on both live models
    by `test_both_models_list_every_open_edge_and_no_derived_one` and by the
    synthetic builder test.
  - The gap list shows its heading and count on both models.
  - The "Nothing is recorded as missing" sentence is gone: an empty list
    returns an empty panel. That had already been the case on integration, and
    the branch keeps it.
- **Item 4, re-derived**: across all 26 studies in the scratch projection, no
  study's `selection` or `layout` names a `no_value_recorded` edge. The
  kinematic page draws no gap list. `views/sheet.js` reads `declared_gaps` and
  kinematic rows, never `value_source` or topology gap kinds.
- **The lesson's counts, re-derived from the topology files**:
  - v2: 157 edges, 65 with no value, 28 structural, 37 gap, 1 `open`
    statement, 19 notes beginning "Open".
  - v1: 99 edges, 32 with no value, 18 structural, 14 gap, 0 `open` statements.

  All exact. The gap rows by kind in the scratch projection match the lesson's
  "after" table: v2 `no_value_recorded` 28; v1 excluded 23 / no value 18 /
  unverified 27 / no tolerance 3 / hardware 45.
- **Readers of the old word.** I checked every reader of
  `value_source === "derived"` across `apps/` and `scripts/`:
  - `views/topology.js`'s `tvrow--derived` (italic) now marks only gap rows;
    open rows lose the italic, which is right.
  - `VA.rowSourcingMark` gives a derived row its own mark.
  - Nothing in `apps/annotate/`, `tolerance_stack/kinematic.py` or
    `body_propagation.py` reads `value_source`. Their `derived` is a different
    vocabulary.
- **Guards.** There are three new fast guards plus one changed guard, with
  four specs (six mutations). The census went 655 → 658 with the names digest
  re-measured. Every spec was witnessed (gate below).
- **On the merged page** (my probe, the review worktree's `apps/` served over
  the scratch root):
  - v2's heading reads "Dimensions with no value (28)" and v1's "(18)".
  - The links' `textDecorationLine` is `none`.
  - Following the first v2 link opens `hub_boss_to_tan_link_mount_fasteners`.
    Its chips are `dimension` · `open — no value on record yet` (hover = its
    open statement) · `other dash read`, with no "derived" chip and no echoed
    "no value" chip.
  - No page errors.
- **Tolerance-stack mandatory checks 1–7.** Not applicable as a stack audit:
  the diff changes no element, value, band, confidence or sign in any stack or
  topology file. The traced ratio is unchanged. No `source_ref`, `lmc`/`mmc`
  or `fold()` code is touched.

## Tests

| Tier | Where / how | Result |
|---|---|---|
| Risky subset, pre-merge-equivalent (the tree is identical to the merged one, since integration had not moved) | `pytest -q tests/test_topology_projection.py tests/test_js_vocabulary_is_generated.py tests/test_js_python_vocabulary.py tests/test_topology_map.py tests/test_mutation_witnesses.py tests/test_architecture_inventory.py tests/test_viewer_deep_link_contract.py tests/test_claims_registry.py`, review worktree | 292 passed, 1 failed: `test_the_issue_each_mutation_cites_is_in_the_tree`. That is MAX_PATH (a 264-character path from this slug), already filed as `ISSUE_20261201_a_long_handoff_slug_…`; sighting appended |
| Viewer fast tier, armed | `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/gapv` (the tactical session's root, built from `6a34ca1b`; no projection input changed after it, and the freshness pairing accepted it) | 658/658, `[real]` included |
| Annotate fast tier, armed | scratch `topologies.json` copied into the worktree's `data/projections/viewer/`, then removed | 348/348, no SKIP |
| Browser, whole tier | `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/gapv` | 54/56 in 4132 s. Both reds are integration's, filed as `ISSUE_20261213_two_real_browser_checks_red_on_integration_since_the_blades_axial_chain_landed.md`: the one sheet's page count, and the map's `pitch_link_bolt_in_straight_bushing` / `…_transition_fit` crossing (same note text). `topology http` 158/158, `suite http` 539/539. Over the 30-min budget; the runner wrote its own ledger row, and the measurement is appended to the browser-tier budget issue |
| Witness gate | `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack/data/scratch/gapv --changed-since integration --budget-min 10` | 20/20 reached, 20/20 witnessed, 7m12s, 0 left to the sweep |
| Default tier, post-merge | `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`, review worktree | 3 failed / 3355 passed / 28 skipped / 5 deselected, 742 s. The fails are the two documented worktree JS-suite wrappers (both tiers green when armed, above) and the MAX_PATH red. The repo's conftest prints no contention header lines. Over budget by 2m22s; ledger row recorded, measurement appended to the default-tier issue |

The tactical lesson records a full-suite run (719 s, 4 failed / 3354 passed),
explains every red, and re-ran the affected files green afterwards. Counts are
consistent with the diff.

**Not exercised.** The default tier in the main checkout was not run: the diff
touches no path resolution. The annotate `run_browser_check.mjs --real` passes
were not run either: the annotator is untouched.

**Data pollution.** Main checkout `git status` is clean. Nothing under
`data/` outside `data/scratch/` changed during the review.

## Findings

No blockers, no should-fixes.

Nits:

1. **Lesson shots 01 and 04 show underlined gap-list links**, but the shipped
   CSS (`199deb68`) makes them quiet until hover. The shots predate that commit.
   **Fixed inline** with a correction blockquote in the lesson, giving the
   merged tree's computed style.
2. **The open statement is the chip's hover, not its label.** The handoff said
   "the chip says that"; the visible label is the generic "open — no value on
   record yet". This is defensible: only one edge carries a statement, it is
   long (241 characters), and the Preview's note shows it in full. Not filed.
3. **Long rows in the gap list.** v2's one `no_value_recorded` row is
   241 characters. It sits inside the collapsed "What's missing" fold, and v1's
   existing rows already run to 1199 characters. This is not new to this diff.
   Not filed.
4. **Every gap row now links, not just the new kind.** This is mild scope
   growth beyond the handoff, but it is the shape the handoff named and the
   lesson says so.
5. **The source issue's `handoff:` names the staged root path**
   (`docs/sessions/HANDOFF_…`). It is already `status: resolved`, so the
   auto-resolve does not depend on that path. Left as written.

## Inline edits by the reviewer

- Lesson: an appended review correction blockquote (nit 1).
- `ISSUE_20261201_a_long_handoff_slug_…`: a dated sighting.
- `ISSUE_20261022_…default_test_tier…` and `ISSUE_20261106_…browser_tier…`:
  budget measurements.
- Overlay `docs/prompts/REVIEW_AGENT.md`: one Recurring-bugs entry. When a
  vocabulary word is split in two, grep every reader of the old word.

## Note for the next reviewer

A browser probe that imports `scripts/browser_runner.mjs`'s `launchBrowser`
must pass `{ channel: "chrome" }`. Without it, Playwright looks for its own
unbundled Chromium and throws.

## Landing

`integration` was fast-forwarded from `70ddc3d2` to `6bd12538`
(`git fetch . review/<slug>:integration`); the handoff branch is contained in it.

## Blocked actions

- `git push origin integration`: refused by the auto-mode classifier
  ("Sensitive Information Leakage"). Purpose: publish the landed `integration`
  to its GitHub remote. Local `integration` carries the merge. The operator's
  next push or batch merge publishes it.
