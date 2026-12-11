---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_a_feature_shows_its_own_citation_or_none.md
reviewer: agent
date: 2026-12-10
verdict: APPROVE
blockers: 0
---

# Review — a_feature_shows_its_own_citation_or_none

Branch `handoff/a_feature_shows_its_own_citation_or_none` (4 commits, tip
`22ca3eb9`), merged into `review/a_feature_shows_its_own_citation_or_none`
cut from `integration` at `02c7e2be`. Integration was ahead of the branch's
base (`a78b8db9`) by docs only (the plan, two active handoffs, one issue), so
the merge had no conflicts and the merged tree is the branch's code plus those
docs. That is why the risky subset and the post-merge run below are the same
runs: there was no code difference to separate them.

This is the first run of this handoff: one handoff in `active/`, no earlier
review on this branch, and the lesson and shots arrive as `A`.

## What the work does

- `partBlock` no longer carries `thumb`. That was the part's first resolved
  row crop, and the node Preview showed it once per side. The handoff's defect
  is fixed at its source: no record carries a part picture any more (`git grep`
  finds no `.thumb` left in `apps/`).
- A node record carries its own `size`, `sizeCitation`, `sizeGap`, `crop`
  (from `size_crop_key`, which `VA.cropForKey` now resolves through
  `by_topology_node`), `cropOwner`, and `standsOn` for a feature with no
  citation (`VA.STANDS_ON_KINDS`: fit / contact / mesh / nothing, each a link
  where there is something to link to).
- The Preview's prefetch and the dead hover-card fetch of `side.thumb` are
  both changed to match.
- `VA.cropRowCaption` prints `row lit: <row> · cited cell: <cell>` under a
  spec crop placed by a declared region, in both Previews.
- Scope fence held: the map's drawing code, `views/topology.js`'s toolbar,
  `apps/annotate/` and the topology files are untouched (the `views/topology.js`
  hunks are all in the node detail and `cropSection`).

## Deliverables and DoD

| Item | Verdict |
|---|---|
| 1. own crop only; none → what it stands on, linked | met. Pilot bore: no image, "a contact: piston cover locating boss in pilot bore" + "a mesh measurement: 214958-002 piston cover", both links (shot and report) |
| 2. part's drawing a link, every site named | met. The lesson's table names six sites. Only the node Preview drew a part picture, plus a dead fetch in `cardPngs`. I confirmed by grep: no `thumb` consumer remains |
| 3. spec cell lit, else "row" on the caption | partly met, honestly. No declared region is a cell (`crop_regions.json`), so the caption says `row lit:` and names the cited cell. Nothing invented. Filed by the tactical as `ISSUE_20261210_a_spec_crop_lights_the_whole_row_…` (type feature, med). Its counts re-derive: 28 spec edges and 25 spec sizes, every one with a `cell` |
| 4. mating surface shows both sides' own citations, labelled, or none | met for the live data. A node has one `size`, and `cropOwner` labels it on a two-part node. No live two-part node has a size, so the clamped face shows none and says "a contact of its two parts". I read "both sides' own citations" as that one labelled size, the only one the schema has |
| served-page cases (pilot bore none; `hub_spindle_bore_axis` Ø215.900; clamped face no bushing bore) | the tactical's after-shots and `after_report.txt` show all three on a projection built from this branch. I did not re-serve the page on 8000: trunk's projection does not carry this branch's code until the batch merge |
| `[real]` walk of every feature and edge | present and green on a paired root. It renders every node and edge of both live topologies with every crop image available, and fails on any `<img>` that is not the thing's own crop or its companion. It also pins the pilot bore to no image plus a stands-on block |
| shots before/after | 5 cases × before/after plus text reports |
| lesson counts | re-derived from `own1210`'s projection. v2: 112 features, 53 sized, all 53 keyed and resolved → 59 none. v1: 79 features, none sized → 138 of 191 none. Edges: 110 keyed, 104 resolved → 104 pictured / 146 none of 250. All exact |

Mandatory stack checks 1–7: **not applicable**. The diff carries no stack or
topology data and changes no element value, sign, band or confidence. The
traced ratio is unchanged, since no stack file is in the diff.
`hub_spindle_bore_axis`'s crop is of 212966-006 while its one side is
214373-002. I opened the citation: its `export.note` documents 212966-006 as
another dash of the hub detail, read on Jeff's 2026-11-30 instruction. It is
the feature's own citation and not a borrowed picture.

## Tests run

All in the review worktree on the merged tree (`e2e7b3c1`), with `node_modules`
junctioned in. The `[real]` tiers point at the tactical's scratch root
`data/scratch/own1210` (built from `1330c246`), with a `venv-win` junction
added. Its freshness line reads `projection paired with this tree: results.json
@ 1330c24650e1, topologies.json @ 1330c24650e1, crops.json @ 1330c24650e1,
kinematic/kinematic_studies.json @ 1330c24650e1`. None of the later commits
touches a projection input.

- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/own1210`
  → **636/636**, `[real]` armed. The walk printed `features: 53 pictured, 138
  show none; edges: 104 pictured, 146 none`.
- `node apps/annotate/run_tests.cjs` → **341/341**, with 2 `SKIP [real]` lines
  (the master-built fallback). The branch does not touch `apps/annotate/`.
- Default tier, post-merge:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`
  → **2 failed, 3202 passed, 23 skipped, 4 deselected in 572 s**. The two
  failures are `tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green`
  and `tests/test_annotate_js_suite.py::test_annotate_js_suite_is_green`: the
  worktree-only wrappers, whose tiers ran directly above and are green.
  Recorded at 573 s, inside budget. This repo's conftest prints no
  contention-header lines.
- Browser tier, whole:
  `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/own1210`
  → **50/54 suites** in 3448 s. The runner wrote the `merge` ledger row
  itself: sha `e2e7b3c1`, tree `8053d1bb`, over the 1800 s budget. I appended
  the measurement to the deferred
  `ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`
  rather than filing a twin.
  All four reds were annotate-pane suites the diff does not reach, and each
  passed when re-run alone on the same merged tree and root:
  - `the scene pane reads over HTTP`: whole-tier red on the chevron check.
    Alone: 10/10. The chevron already has its own active handoff,
    `the_chevron_check_says_why_it_is_red`.
  - `a saved folder the browser never answers about`: whole-tier abort on a
    30 s `div.kmverdict` wait. Alone: 4/4.
  - `the right-click menus`: whole-tier `getBoundingClientRect` of null.
    Alone: 13/13. Already filed on integration several times
    (`ISSUE_20261130_the_right_click_menus_refused_unbind_check_flaked_once.md`
    and siblings).
  - `the tree holds still`: whole-tier 2/5. Alone: 5/5.
    `ISSUE_20261123_a_tree_rebuild_between_a_press_and_its_release_drops_the_click.md`
    and `ISSUE_20261202_the_panes_first_seconds_load_…` cover this.

  I did not run an integration baseline for them. Each was green alone on the
  merged tree, so there is no regression left to separate from flake.
  The suites this branch touched (`topology file://`, `topology http`,
  `served mode`, and the stack page's suites) were all green in the whole run.
- Witness gate:
  `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack/data/scratch/own1210 --changed-since integration --budget-min 10`
  → `25/26 witnessed, 26/28 reached in 9m37s; 2 left to the sweep` (exit 1).
  **All six of this branch's specs are WITNESSED**, the `[real]` walk's among
  them. The one not witnessed, `browser__a-card-with-the-pointer-on-it-is-not-re-placed-when-one__88af3e18`,
  was red before any mutation: `popover mechanics (the stack page's citation
  card)` was 21/22 after a 1670 s slot wait. The same suite was 22/22 in the
  whole browser tier on this tree an hour earlier, so I read it as a flake
  under contention, not decay. The two entries left to the sweep (budget)
  are both browser entries the diff only reaches by proximity.

The tactical's record: a default tier of 3 failed / 3201 passed / 23 skipped
at 604 s (the two wrappers, plus the enrollment census on a pin it changed
mid-run), appended to the open over-budget issue. Also three browser `--only`
runs and one witness `--only` run over all six specs, all on the ledger. That
is consistent with the diff, so the benefit of the doubt held.

## Guards

The handoff said "None added". The branch adds two fast guards and renames
four, three browser checks are renamed, and the pins are raised
(`fast 636/636`, browser digest re-keyed, count unchanged). Each new or renamed
fast guard has a spec. I read the `[real]` walk's spec and the row-caption spec.
Each puts the defect back (a borrowed row crop; a dropped cited cell), and the
gate run above checks them. The three browser renames carried no spec before
and carry none now, and the pin comment says so. The behaviour they check is
witnessed by the fast specs.

## Findings

No blockers. No should-fix.

**Nits** (one filed, the rest noted only):

- `apps/viewer/views/crop.js` `VA.cropRowCaption` compares
  `located_by !== "declared_region"`, an inline copy of a Python-owned word
  (`CROP_PLACEMENTS` in `vocab.gen.js`). If Python renames it, the caption
  vanishes silently. `standsOnBlock` similarly tests `item.kind === "nothing"`
  rather than `VA.STANDS_ON_KINDS[3]`. Filed as
  `docs/issues/ISSUE_20261210_the_row_caption_tests_a_python_owned_placement_word_as_an_inline_literal.md`
  (chore, low). I did not fix it inline: the viewer has no helper for naming a
  single generated word, so the fix is a small design choice, not a one-line
  substitution.
- `citationOwner` matches a drawing number as a prefix of the citation's
  `document`. That is an identity decided by text. It is harmless today (no
  live two-part sized node), and the null-when-ambiguous rule bounds it.
- Design: the caption repeats the row (`row lit: MS14103-3 row · cited cell:
  MS14103-3 row, column B`). This is judgement-level. It goes away when the
  cell-region issue lands, so I filed nothing separate.

## Overlay

Added a **Recurring bugs** entry: "A picture borrowed from a neighbour reads as
the selected thing's evidence". It says which keys may render, and that the
`[real]` walk covers the Preview only.

## Found on arrival

Nothing. The review worktree was clean, and I touched no main-checkout tracked
path.

## Second integration merge (before landing)

`integration` moved to `2c10fe2c` while the tiers ran. It brought
`the_chevron_check_says_why_it_is_red` (a change to
`scripts/run_viewer_browser_tests.mjs`) and
`the_whole_model_is_read_once_more_against_the_drawings`, which is docs,
issues and shots only: no topology, stack, spec-library or `apps/` file. So no
projection input moved, and `own1210` still pairs.

- **Conflict:** `docs/prompts/REVIEW_AGENT.md`. Both sides appended to the
  end of **Recurring bugs**: this review's "borrowed picture" entry, and
  integration's two model-read entries. Resolved by keeping both, mine first.
  No marker lines remain.
- `scripts/run_viewer_browser_tests.mjs` auto-merged. The chevron hunk and
  this branch's hunks are in different suites.
- Re-run on `413a5594`:
  - prose and witness subset (`test_tolerance_stack`, `test_provenance`,
    `test_thermal_exception_list`, `test_claims_registry`,
    `test_mutation_witnesses`): **271 passed**;
  - viewer fast tier via `--repo own1210`: **636/636**, paired;
  - browser `--only "the scene pane reads over HTTP"`: **10/10**;
  - browser `--only "topology http"`: **158/158**.

Integration's own overlay entry, **"A part number matched to a drawing by a
second rule"**, under Architectural errors, names this branch's
`citationOwner` shape. It decides which side a size belongs to with
`document.indexOf(side.runs.number) === 0`, a prefix test. The number it
tests against comes from `part_drawing_runs`, the one place. A bare-base run
(`215175`) prefix-matches every dash's document, which agrees with that rule.
No live two-part node has a size, so nothing reaches it today. I added this to
the filed inline-literal issue rather than holding the merge.

## Landing

Fast-forwarded locally with `git fetch . review/a_feature_shows_its_own_citation_or_none:integration`
(`2c10fe2c..713f5eb8`). The handoff branch is now an ancestor of `integration`.

## Blocked actions

- `git push origin integration`, to publish the landing. It was refused by
  the auto-mode classifier ([Sensitive Information Leakage]; it was chained
  with the local fetch). I did not retry it. The local `integration` holds
  the landing, and the operator's next push or batch merge publishes it.
