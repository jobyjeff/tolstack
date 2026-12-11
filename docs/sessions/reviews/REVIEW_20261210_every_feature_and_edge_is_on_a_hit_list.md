---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_every_feature_and_edge_is_on_a_hit_list.md
reviewer: agent
date: 2026-12-10
verdict: APPROVE (round 2)
blockers: 0
---

# Review 2026-12-10 — every_feature_and_edge_is_on_a_hit_list

Branch `handoff/every_feature_and_edge_is_on_a_hit_list` (7 commits, `5d62ee3c`..`c6d24e41`),
merged into `review/every_feature_and_edge_is_on_a_hit_list` (`faa04652`), then
`integration` @ `30373dff` merged on top (`2ccf03aa`). Integration brought docs only
(the fresh-model-read review, issues and lesson), so there was no conflict. The handoff
is not yet on `integration` (containment check negative). This review is round 1. No
earlier attempt is on this branch.

**Verdict: REQUEST CHANGES — one blocker.** The structure is sound: the Python module,
the script, the fold, the projection, the events and the JS fold are well built and
pinned value by value. The blocker is what the page prints as a line's value, on the one
surface where the checker answers "value and band are the callout's".

## What I verified

- **The lines.** `tests/test_model_review.py` pins one line per node and edge of every
  topology file, in file order, counted from the file. The browser suite counts the same
  from the page. I re-derived the lesson's whole per-body table from the main checkout's
  `checklist.json`: base 40/54/49/46/30/54, pitch_plate 42/58/46/38/23/44, blade
  18/27/24/20/10/27, pitch_link 6/5/7/5/3/10, tan_link 6/5/7/5/2/10, across bodies
  0/2/2/1/0/2. Also 263 lines (112 + 151), 147 under the end-stop study, 69 edges with
  no value and 20 cited lines with no crop. **All exact.** v1 has 178 lines.
- **The real sign-off.** `data/inbox/model-review/0001_feature_piston_cover_pilot_bore_review.json`:
  `wrong`, by `agent:every_feature_and_edge_is_on_a_hit_list`. Its evidence checks out
  against the tree. `piston_cover_flange_to_end_stop` is 82.154 ±0.020 (82.134/82.174) on
  214958-002 rev A sheet 3 SECTION CUT A-A, and its export's run is
  `20261020_134315_214958-002-A`, as cited. The node has no `size` and no citation, and
  its note puts faces 92 and 93 at Ø58.572, matching the sign-off. The snapshot's binding
  is those two faces on the 214958-002 mesh sha. The line's own crop is `None`:
  `crops.json` has no `by_topology_node` entry for it. So the Checklist does not repeat
  the Preview's wrong picture.
- **The fold.** Python and JS fold one log identically (`test_one_log_folds_the_same…`).
  I made two mutations and both went red:
  - In Python, `fresh = mine` (ignoring the fingerprint) failed 2 tests, the
    citation-edit test and the parity test.
  - In JS, `var pool = fresh` (no human precedence) failed the parity test.
  A v1 event with the same line id is filtered by `topology_id`. A test covers this
  (`x-7`), which matters because v2 reuses v1's ids.
- **The write paths.** Agents write through `scripts/review_model.py` only. It refuses a
  `viewer:` actor, and a report is all or nothing (tested). The page writes through
  `storage/review_writer.js`. It never overwrites, because a taken name is bumped. The
  browser suite checks the event the page writes against the script's shape, and Python
  `build_event` is compared field for field with the JS `buildReviewEvent`.
- **Guards.** No refusal was added on any path Jeff runs (handoff: "Guards: none"). An
  unsigned line is a state. Fourteen browser guards were added, each with a spec, and the
  pin rose by 15 (the fifteenth is the literal-`true` skip push, as stated). The tactical
  agent recorded 14/14 witnessed with `--only`.
- **Inventory and vocabulary.** `ARCHITECTURE.md` has rows for the three modules, and
  "all thirteen projection writers" is paired. Seven `REVIEW_*` vocabularies are
  generated from `model_review.py`.
- **Tactical full-suite record.** The run was in the worktree: 2 failed, 3227 passed,
  630 s. One failure is the documented worktree red of `test_viewer_js_suite`. The other
  was a spec name that was fixed afterwards. That record is consistent with the diff, so
  I gave it the benefit of the doubt. The DoD said "in the main checkout", but the main
  checkout sits on trunk and cannot run the branch, which is the usual tension.

### Pre-merge risky subset (merged tree `2ccf03aa`)

| tier | result |
|---|---|
| `pytest -q tests/test_model_review.py tests/test_architecture_inventory.py tests/test_js_vocabulary_is_generated.py tests/test_js_python_vocabulary.py tests/test_mutation_witnesses.py tests/test_rebuild_projections_script.py tests/test_projection_provenance.py tests/test_rebuild_terminal_state_pairing.py tests/test_viewer_readme_doc_facts.py tests/test_viewer_deep_link_contract.py tests/test_app_type_scale.py tests/test_claims_registry.py tests/test_tolerance_stack.py tests/test_provenance.py` | 424 passed, 147 s |
| prose subset after my overlay edit (`test_tolerance_stack`, `test_provenance`, `test_thermal_exception_list`, `test_claims_registry`) | 222 passed |
| `node apps/annotate/run_tests.cjs` | 343/343, no SKIP lines |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | `[real]` refused: the main checkout's projections were built from `455b4d02` (see the note below) |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/hl1210` (scratch root, every builder run from `2ccf03aa` with `--data-root`; the three stamps my uncommitted report dirtied were rebuilt clean after committing) | **634/634**, `projection paired with this tree` |
| `node scripts/run_viewer_browser_tests.mjs --repo …/hl1210 --only "the model's Checklist"` | **14/14**, 20 s: "263 rows, 263 nodes and edges in the file"; the study header reads "1 of 147 lines signed" after the suite's own sign-off in its fake folder |

No post-merge full suite, browser whole tier or witness gate was run. The verdict is
REQUEST CHANGES, so nothing lands on `integration`, and those runs belong to the round
that lands.

## Findings

### Blocker

**B1. The Checklist prints a line's value rounded to three decimals, with a band
computed in JavaScript.** Location: `apps/viewer/views/checklist.js`, `fmt` and
`VA.reviewValueText` (≈ lines 239–255). It is used for the row's Value column and the
open row's "Value".

- **What happens.** `fmt` does `Math.round(x*1000)/1000).toFixed(3)` and then strips
  zeros. The band is `v.min - v.nominal` / `v.max - v.nominal`, computed in the browser.
- **Measured over the real `checklist.json`.** I printed every valued line through the
  page's own helper in node. **31 of 202 lines print a number that is not the transcribed
  one**, for example:
  - `gas_spring_mount_bushing_bore` 47.5696 [47.5696, 47.7012] prints `47.57 +0.132/+0`
  - six bolt shanks at 4.8133 [4.8006, 4.8133] print `4.813 +0/-0.013`
  - `blade_outboard_bearing_od` 106.3625 prints `106.363`
  - `blade_outboard_bearing_od_to_bore` ±0.09017 prints `0 ±0.09`
- **Why it blocks.** The values affected are exactly the inch-converted ones, where the
  fourth decimal is the conversion.
  - This is the surface on which Jeff answers "Value and band are the callout's" and
    signs. A rounded number beside a callout invites a false "yes" or a spurious "no",
    which is the failure the hit-list exists to catch.
  - It also breaks the viewer's standing rule (`apps/viewer/README.md`, "The one rule:
    the viewer computes nothing", and again at line 808: "no `toFixed`, no band derived
    from the limits"). Earlier reviews checked that rule explicitly
    (`REVIEW_20260901_dag_viewer_poc`, `REVIEW_20260923_stack_page_check_card_balance_sheet`).
  - The agent's `review_model.py show` prints `value N [min, max]` as transcribed, so
    agents and Jeff read different numbers for the same line.
- **Not inline.** The fix changes what the page shows, and it wants a test.
- **Fix.** Print `VA.fmt(nominal)` with `[VA.fmt(min), VA.fmt(max)]`, or the grid's three
  numbers, with no computed band. Add a fast-tier test that pins a four-decimal line,
  such as 47.5696, printing as transcribed. Then send any `±` text through Python, if a
  band word is wanted at all.

### Should-fix

**S1. `apps/viewer/README.md` still says the viewer cannot write, and does not name the
Checklist.**
- Line 26 reads "**Read-only**: neither transport below has a write path." The viewer
  now writes `data/inbox/model-review/` and its served copy through
  `storage/review_writer.js`. The lesson calls this "the viewer's first write".
- The `## Layout` tree's `views/` and `storage/` rows leave out `checklist` and
  `review_writer.js`. `storage/adapter.js` is still described as "the read-only adapter
  contract".
- No section describes the Checklist, its nav row, the study header's count, or Jeff's
  sign-off and its folder grant.
- Fix with the B1 rework: correct the read-only sentence, add the two files to the
  Layout, and add a short Checklist section.

### Nits

- **N1. The DoD citation-edit test uses a different feature.** The DoD says to edit
  *that feature's* (the pilot bore's) citation in a scratch copy.
  `test_a_citation_edited_after_its_signoff_unsigns_the_line_and_names_it` edits
  `hub_spindle_bore_axis` instead. The pilot bore has no citation to edit, so the DoD's
  case is *adding* one, which is what the next handoff will do. It is the same code path
  (`None` → a dict). A test that adds a `size` to the pilot bore in the scratch copy, and
  reads `wrong` → `not_checked` with `changed == ["value", "citation"]`, would pin the
  case the DoD named. The lesson does not mention the substitution.
- **N2. "Selects … in the grid" is not asserted.** Deliverable 4 asks that a row select
  its element on the map and in the grid. The browser suite asserts the map only
  (`opening a row selects its element on the map`).
- **N3. The row shows the UTC date.** `who()` shows `created_at.slice(5,10)`, which is a
  UTC date. The pilot bore was signed 2026-12-10 16:31 Pacific, and the row reads
  `agent · 12-11`.
- **N4. Python and JS disagree on a non-integer `seq`.** `_valid` does not check that
  `seq` is an int. A hand-edited event with `"seq": "3"` makes the Python fold raise
  `TypeError` in the sort, while the JS fold coerces it. Both writers always write ints,
  so this is only a parity edge.

### Note — the main checkout's topology projection is stamped from the handoff branch

The tactical agent rebuilt `build_topology_projection.py` and
`build_model_review_projection.py` into the main checkout's shared `data/projections/`
from its worktree, at `455b4d02`. The DoD's "on the served page" needs that.
`topologies.json`'s stamp now names `handoff/every_feature_and_edge_is_on_a_hit_list @
455b4d02`. Until this lands on trunk:
- a trunk `rebuild_projections.ps1` refuses that projection (exit 3, which is loud);
- `run_tests.cjs --repo C:/workspace/tolstack` refuses the `[real]` tier, from trunk and
  from any worktree.

No data is wrong: the topology inputs are identical between `455b4d02` and trunk. This is
the known class (`ISSUE_20260806_concurrent_worktrees_clobber_the_shared_viewer_projection`).
It clears at the batch merge. It is worth one line in the round-2 lesson.

## Design read (non-blocking)

The table reads as designed: one colour per state, numbers right-aligned, truncated
names and kinds carry a `title`, and no sentence explains the page. The pane's height and
the missing deep link were filed by the tactical agent as
`ISSUE_20261210_the_checklist_sits_in_the_short_results_pane_and_has_no_address.md`
(`audience: strategy`). I have nothing further to file.

## For round 2

- Fix B1 and S1. The nits are optional.
- Re-run the tactical row of CLAUDE.md's table, including `--only "the model's
  Checklist"`.
- In the lesson, quote the node line that prints a four-decimal value as transcribed.

## Re-run 2026-12-10 — round 2

Round 1 was REQUEST CHANGES with 1 blocker. **Round 2 is APPROVE with 0 blockers.**
Every round-1 finding is closed by `439bc994` and `30dc7e60`, both on
`handoff/every_feature_and_edge_is_on_a_hit_list` at `30dc7e60`.

| Round-1 finding | Round 2 |
|---|---|
| **B1**: rounded value and a JS-computed band | `VA.reviewValueText` now prints `VA.fmt(nominal) [VA.fmt(min), VA.fmt(max)]` with no arithmetic. A fast-tier test pins `47.5696 [47.5696, 47.7012]`, `4.8133 [4.8006, 4.8133]` and `0 [-0.09017, 0.09017]`. The fast spec is witnessed (below). **Closed.** |
| **S1**: README says read-only and omits the Checklist | "Read-only, with one exception" names the one write. A new section, "The Checklist — the model's hit-list", describes the page. The Layout lists `storage/review_writer.js` and `checklist`, and `adapter.js` is now "every method reads". **Closed.** |
| N1: the DoD test used another feature | Added `test_the_pilot_bore_signed_wrong_reads_not_signed_once_it_gains_a_cited_size`: `wrong` reads `not_checked` with `changed == ["value", "citation"]`. **Closed.** |
| N2: no test for selection in the grid | Browser check "opening a row selects its element in the grid", with a spec. **Closed.** |
| N3: UTC date on the row | `localStamp` reads the reader's calendar. **Closed.** |
| N4: Python and JS disagree on a non-integer `seq` | Both folds now skip a non-integer `seq`, and both reject `true`. The parity test plants `"9"` and `true`. **Closed.** One residue: Python skips a float like `9.0` and JS keeps it. No writer produces one, so I'm not filing it. |

The round-2 lesson section re-derives. Its 31-of-202 figure is mine from round
1, and its "fast spec proved by hand" is confirmed by the runner below.

### Merges

- `c486e476` merges `handoff/…@30dc7e60`. `1c0f73d4` merges `integration@c3483e7b`
  (only the chevron suite's `namedWait` in the browser runner).
- `415c1b11` merges `integration@8ecdc8c2`, which brought
  `a_feature_shows_its_own_citation_or_none` (viewer `element_record.js`,
  `topology_app.js`, `detail.js`, `crop.js` and the guard pins). It had three
  conflicts:
  - `apps/viewer/topology.css`: both sides appended a block at the file's end.
    I kept both, this handoff's `.ck__*` and `.kmhead__review` first, then
    integration's `.detail__standson*` and `.detail__crop-caption`.
  - `docs/issues/ISSUE_20261022_…ten_minute_budget.md`: both sides appended
    dated measurement sections. I kept both.
  - `scripts/guard_enumeration.mjs`: each side's pins were measured without the
    other's guards, so neither side was right. I took integration's as a
    placeholder and re-measured with `node scripts/guard_enumeration.mjs --json`:
    - fast `637/637 fd2020adba3e` = integration's 636 + this handoff's 1;
    - browser `838/811 4e05e05543c8` = integration's 822/795 + this handoff's 16.
    I kept both sides' comments. `git diff HEAD | grep` for marker lines finds
    none.

### Post-merge tiers

The tiers ran on `1c0f73d4`, and those marked † were re-run on `415c1b11` after
the second merge. The scratch root was `C:/workspace/tolstack/data/scratch/hl1210`,
all eleven builders run from the review worktree with `--data-root`. Every stamp
was clean and paired with the tree.

| Tier | Result |
|---|---|
| default, `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`, review worktree | 1 failed, 3225 passed, 23 skipped, 4 errors, 1668 s (see the list below) |
| † risky subset: `test_model_review`, `test_mutation_witnesses`, `test_js_vocabulary_is_generated`, `test_js_python_vocabulary`, `test_viewer_readme_doc_facts`, `test_viewer_deep_link_contract`, `test_architecture_inventory`, `test_app_type_scale`, `test_claims_registry`, `test_viewer_projection` | 278 passed |
| † `node apps/viewer/run_tests.cjs --repo …/hl1210` | **637/637**, paired at `1c0f73d4` (the second merge moved no projection input) |
| `node apps/annotate/run_tests.cjs` | 343/343, no SKIP lines |
| whole browser tier, `node scripts/run_viewer_browser_tests.mjs --repo …/hl1210` | 53/55, 4025 s (ledger `merge` row, tree `5a63628a`; see the list below) |
| † `--only "the model's Checklist"` | **15/15** |
| witness gate, `--repo …/hl1210 --changed-since master --budget-min 10` | exit 0: 97 selected, 15/97 reached, 15/15 witnessed, 10m37s, 82 left to the sweep |
| witness `--only` on the two round-2 specs (the gate left both to the sweep) | **2/2 witnessed**, 1m51s |

About the default tier:
- The failure is the worktree-only `test_viewer_js_suite` wrapper, covered by the
  `--repo` row.
- The 4 errors are `test_mutation_witnesses.py` setup: a 600 s subprocess timeout,
  under contention with my own projection build. That file ran 49 passed when
  alone.
- The conftest prints no contention header lines here.
- The 1668 s is contended and over budget. It is recorded on the ledger and
  appended to `ISSUE_20261022_…`.

About the browser tier's two reds:
- **"a feature's form"**: 0/2 in the tier (618 s stall), then 14/14 alone.
- **"annotate rail holds still"**: aborted in the tier, then 7/9 and 8/9 alone,
  failing on `[real] and a pause in the pane holds the page on the frame it
  stopped on`. It passed 9/9 on an `integration` baseline worktree, and 9/9
  twice on `415c1b11`. This diff touches nothing in `apps/annotate/` or the
  pane's transport. It is the deferred timing class
  `ISSUE_20261210_the_rail_suites_pane_play_check_samples_before_the_transport_starts.md`,
  and I appended a dated sighting there.
- The tier's 4025 s is over budget and appended to
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`.

The scratch root, the baseline worktree and the junctions are removed after
landing. Nothing was written to the main checkout's `data/`. The round-1 note
still stands: the main checkout's `topologies.json` and
`model-review/checklist.json` carry this branch's stamp until the batch merge.

**APPROVE (round 2).** Landing on `integration` by fast-forward from this branch.
