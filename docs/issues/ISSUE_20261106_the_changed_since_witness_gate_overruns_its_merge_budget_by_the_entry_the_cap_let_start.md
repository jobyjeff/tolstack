---
type: chore
priority: low
status: deferred
area: tests
reporter: agent
class: suite_over_budget
found_by: docs/sessions/active/HANDOFF_20261105_the_grid_fits_the_screen_and_its_brackets_say_what_nests_in_what.md
defer_until: 2027-01-07
resolution: deferred 2026-11-06 (triage) -- low defers by default; suite_over_budget has no program; 30 days | woke 2026-12-08 -- date trigger passed; re-triaged (triage 2026-12-08): low, no new evidence; 30 days
---

# The `--changed-since` witness gate overruns its merge budget by the entry the cap let start

`node scripts/run_mutation_witness_tests.mjs --changed-since integration --repo <worktree>/data/scratch/root`
on branch `handoff/the_grid_fits_the_screen_and_its_brackets_say_what_nests_in_what`
(2026-11-06) ran for 1875 s of wall time. The runner reported "38/38 witnessed,
38/55 reached in 29m26s; 17 left to the sweep" and exited 0. `suite-time record
--tier merge` said **OVER BUDGET by 1m15s**.

The 30-minute `--budget-min` cap decides whether to start an entry. It does
not bound the wall time. The last entry it starts can finish after the cap,
and the runner's startup and teardown come on top of the runner's own
"29m26s". A capped run therefore lands just past a 30-minute budget by design.

There are two ways to fix it:

- **Recommended:** start an entry only if its expected duration still fits
  before the cap. The runner already knows each browser suite's cost from the
  previous run.
- Alternatively, record the gate against a budget that includes one entry of
  slack.

## Addendum 2026-11-06 (review round 2, same branch)

The same gate ran again after the round-2 merge of `integration`. It took 1875 s
wall. The runner reported "34/43 witnessed, 43/60 reached in 30m50s; 17 left
to the sweep" and exited 1. `suite-time record --tier merge` said **OVER BUDGET
by 1m15s** again. The runner's own count is 50 s past the 30-minute cap, which
is the entry that started just inside it. The exit 1 comes from nine
kinematic-page entries whose baseline was red for the reason in
`ISSUE_20261106_two_kinematic_page_browser_checks_still_match_the_old_edge_names.md`.
It has nothing to do with this overrun. An earlier round-2 run the same day
took 2359 s (30m36s reached), and was recorded as **OVER BUDGET by 9m19s**. About 9 minutes of that fall outside the runner's own clock, which I take to be the wait for the browser slot. I did not measure it.

## 2026-11-08 measurement (triage batch merge)

`node scripts/run_mutation_witness_tests.mjs --changed-since 783515c1`, main checkout at
`6682b972`, right after the batch merge (`783515c1 -> 7d9772e6`): **2042 s wall** against the
30-minute merge budget. `suite-time record --tier merge` printed **OVER BUDGET by 4m02s**.
Runner summary: "65/66 witnessed, 66/111 reached in 33m32s; 45 left to the sweep". The
overrun is this issue's shape again. The entry the cap let start was the 5m59s
`browser__real-nothing-above-produced-an-uncaught-error__62500dca` (its suite's clean run
was red, a load flake that passed alone afterwards).
That entry ran right after a full browser tier, so the slot was not contended. Slowest entries
(runner's own timing):

    5m59s  browser__real-nothing-above-produced-an-uncaught-error__62500dca
    1m07s  annotate__a-model-that-reuses-another-s-ids-reads-that-model-s-rec__2a4aa28c
      52s  fast__a-collapsed-body-is-remembered-per-topology-per-reader-a__a17039c2
      36s  annotate__real-p2-the-spindle-coaxiality-pair-is-one-joint-at-the__020b8ea4#1
      34s  annotate__real-p2-the-spindle-coaxiality-pair-is-one-joint-at-the__020b8ea4#2
      34s  annotate__planhighlight-tints-a-bound-face-only-where-its-part-is__e95c3cac
      34s  annotate__highlight-narrows-to-one-end-of-an-edge-and-a-selected-l__b0323cf6
      34s  annotate__under-a-topology-that-declares-occurrences-a-mesh-only-c__7dc5f5b4
      34s  annotate__nexteventseq-numbers-from-seq-when-built-from-events-are__b23d3481
      34s  annotate__memoryadapter-never-overwrites-an-existing-filename-is-b__1b42eea5
      34s  annotate__embedstate-names-the-mode-and-the-subject-in-one-line-th__bd227e9f
      34s  annotate__a-proposal-never-stands-the-row-s-state-is-proposed-with__09392b85
      33s  annotate__an-event-on-an-id-a-model-shares-with-the-model-it-reuse__8a1a5db8
      33s  annotate__sweep-a-part-the-topology-puts-in-a-body-rides-it-one-re__28550e1f#2
      33s  annotate__a-part-that-declares-an-occurrence-is-drawn-there-alone__457a9310

(found_by for this measurement: dispatch/docs/sessions/lessons/LESSONS_20261108_triage_sweep.md)

**Sighting, 2026-11-09** (handoff
`the_scene_draws_the_model_alone_and_every_node_it_places_has_a_leader`):
`--changed-since integration` selected 18 entries and reached 16 in 32m45s.
2 were left to the sweep (budget), and the run was 33m03s wall: the same
overrun shape, from the last browser entry the cap let start.

**Sighting, 2026-11-09 (review of the same handoff)**: the review's
post-merge `--changed-since integration --repo C:/workspace/tolstack` run
selected 18, reached 16 in 32m44s, left 2 to the sweep, and took 33m04s wall
(`dispatch suite-time`: `OVER BUDGET by 3m04s`). Same shape as above.

## 2026-11-10 measurement (triage batch merge)

`node scripts/run_mutation_witness_tests.mjs --changed-since 382ff99ecc42c5546f27836d3eb2ae7a1b79b95e`
(the pre-merge trunk sha, because the merge was a fast-forward), main checkout at `46ed0380`,
run right after a full browser tier with the slot uncontended: **1936 s wall** against the
30-minute merge budget. `suite-time record --tier merge` printed **OVER BUDGET by 2m16s**.
Runner summary: "62/62 witnessed, 62/144 reached in 31m37s; 82 left to the sweep", exit 0.
Same shape as above: the runner's own clock is past the cap by the last entry it let start.
Slowest entries (runner's own timing):

    3m46s  browser__real-a-body-s-checkbox-in-the-nav-hides-that-body-in-the__f978b14a
    1m07s  annotate__a-folded-part-rides-its-own-body-s-subject-a-rider-body__8b48e2d1#1
      54s  python__test-each-study-carries-the-folded-stack-its-chain-re-ex__f7e89f1b
      54s  fast__a-failing-stack-s-status-is-the-one-colour-this-rail-spe__51e4b8ac
      35s  annotate__sweep-a-part-the-topology-puts-in-a-body-rides-it-one-re__28550e1f#1
      34s  annotate__the-bodies-list-reads-the-model-s-bodies-a-folded-part-u__a4282a9d#1
      34s  annotate__a-run-s-links-are-bodies-of-their-own-after-the-bodies-n__6067ff56
      34s  annotate__the-bodies-list-reads-the-model-s-bodies-a-folded-part-u__a4282a9d#2
      34s  annotate__a-folded-part-rides-its-own-body-s-subject-a-rider-body__8b48e2d1#2
      34s  annotate__the-mechanism-tree-lists-the-run-s-bodies-with-their-par__321b5d40
      34s  annotate__plangotorefusal-a-gap-edge-with-part-null-is-refused-wit__5e136fbb
      34s  annotate__parts-a-row-reads-number-name-the-id-is-on-the-hover-and__5eb08744
      34s  annotate__context-membership-is-the-scope-plus-what-the-reader-add__68080d24
      34s  annotate__rail-a-studyless-topology-s-head-says-how-many-interface__9b360014
      34s  annotate__real-the-part-names-projection-names-the-six-drawn-parts__a1799b68

(found_by for this measurement: dispatch/docs/sessions/lessons/LESSONS_20261110_triage_sweep.md)

## Measurement 2026-11-12 (review of one_selection_one_hover_and_leaders_off)

`--changed-since integration`, review worktree, `--repo C:/workspace/tolstack`:
132 of 903 entries selected, 40 reached, 40/40 witnessed, 92 left to the
sweep; the runner's own line says 30m03s, the wall clock 19:43:39 to 20:14:11
(1832 s, over by 32 s -- the shadow build and teardown around the cap). The
slowest reached entry was 4m11s (`real-a-reload-reopens-the-pane...`), and
five of the 40 were browser entries; the other 35 were fast and annotate.

## Measurement 2026-11-11, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261111_triage_sweep.md)

`node scripts/run_mutation_witness_tests.mjs --changed-since ccfd178381cb562e72394e523b1f3f17ae306acf`, main checkout at master `6a165ddc` (fast-forwarded from `ccfd1783`), run alone right after the browser tier finished: **40/40 witnessed, 40/139 reached in 29m54s; 99 left to the sweep (budget)**, exit 0. Wall **1825 s**, `suite-time record` printed **OVER BUDGET by 0m25s** — the same shape this issue names: the cap stops starting entries at 30 min, process wall lands just past it. Slowest entries:

```
    4m11s  browser__real-a-reload-reopens-the-pane-the-reader-left-open-at-t__09a1cf0a
    3m48s  browser__real-a-body-s-checkbox-in-the-nav-hides-that-body-in-the__f978b14a
    3m38s  browser__real-a-click-on-a-body-s-row-in-the-nav-folds-it-its-twi__46d66d1d
    2m06s  browser__real-a-feature-row-is-reached-by-the-keyboard-and-enter__1d3a3808
    1m56s  browser__real-a-node-picked-in-the-scene-is-selected-in-the-nav__3489e223
    1m02s  annotate__an-end-s-proposals-are-its-own-surest-first-the-other-en__9fb8193c
      49s  fast__a-feature-row-selects-its-node-an-interface-row-its-elem__c5a1c9bc#1
```

## Measurement 2026-11-15, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261115_triage_sweep.md)

`node scripts/run_mutation_witness_tests.mjs --changed-since 1fedd8dff79203b4f33f0560ea70e1eedfa90d95`, main checkout at master `a80afedd` (fast-forwarded from `1fedd8df`, 127 commits), run alone right after the browser tier (1604 s, inside budget) finished: **45/45 witnessed, 45/420 reached in 29m52s; 375 left to the sweep (budget)**, exit 0. Wall **1848 s**, `suite-time record` printed **OVER BUDGET by 0m48s**: the cap stops starting entries at 30 min and process wall lands just past it, the shape this issue names. Note the selection: 420 entries from a 127-commit range, so 89% went to the sweep. Slowest entries:

```
    1m14s  annotate__a-bound-end-s-leftover-proposal-raises-no-suggestion-chi__eb1f1354
      43s  annotate__embedstate-names-the-mode-and-the-subject-in-one-line-th__bd227e9f
      42s  annotate__the-served-log-the-page-writes-is-python-s-shape-events__075668af
      42s  annotate__recordwithout-opens-the-end-the-corrected-binding-held__1ba81237
      41s  annotate__a-session-correction-leaves-one-standing-binding-the-cor__b59e6374
```

## Measurement 2026-11-16, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261116_triage_sweep.md)

`node scripts/run_mutation_witness_tests.mjs --changed-since a0e1ac5a69ac5ee397cda7ce6a0fb2690421488e`, main checkout at master `4ad98772` (fast-forwarded from `a0e1ac5a`, 72 commits), run alone right after the browser tier: **58/58 witnessed, 58/159 reached in 29m48s; 101 left to the sweep (budget)**, exit 0. Wall **1838 s**, `suite-time record` printed **OVER BUDGET by 0m38s** — the same cap-plus-last-entry overshoot this issue names. Slowest entries:

```
    1m09s  annotate__a-feature-row-s-suggestion-an-open-proposal-at-its-end-e__d21f3471
      58s  fast__a-block-part-whose-other-edges-end-on-another-block-s-pi__8f0dd948
      39s  annotate__describesuggestions-says-which-face-the-narrowing-compar__c522c8af
      38s  annotate__a-picked-hole-offers-its-pattern-the-other-holes-of-one__5731da88#2
      38s  annotate__the-mate-a-flat-bound-opposite-ranks-the-flats-that-face__820d4a66
```

## Measurement 2026-11-17, triage batch merge (found_by: dispatch/docs/sessions/lessons/LESSONS_20261117_triage_sweep.md)

`node scripts/run_mutation_witness_tests.mjs --changed-since 445106241867444ee5d50f34aa67c42573d56101 --budget-min 30`, main checkout at master `1f8c6381` (fast-forwarded from `44510624`, 68 commits), run alone right after the whole browser tier: **89/90 witnessed, 90/220 reached in 31m00s; 130 left to the sweep**, exit 1 (one known decay, `ISSUE_20261105_the_mount_without_a_launcher_witness_stays_green.md`). Wall **1904 s**, `suite-time record` printed **OVER BUDGET by 1m44s**. The overshoot is again the entry the cap let start: one browser entry alone took 6m07s. Slowest entries:

```
    6m07s  browser__real-a-body-s-twisty-in-the-nav-folds-it-it-reads-closed__ee555635
    1m07s  annotate__endsurfaceclass-reads-a-node-s-declared-face-before-its__922cbda5
      47s  fast__a-block-holds-only-its-pins-and-the-chords-between-them__88bc4b05
      34s  annotate__endsurfaceclass-reads-a-shared-node-s-stated-joint-kind__6d321b6d
      34s  annotate__requiredsurfaceclass-reads-tests-fixtures-suggestion-rul__f8afcded
      32s  fast__real-re-laying-the-product-model-s-walk-in-its-own-order__e8cbf7f8
```

## Measurement, 2026-11-19 (triage batch merge, `dispatch/docs/sessions/lessons/LESSONS_20261119_triage_sweep.md`)

`node scripts/run_mutation_witness_tests.mjs --changed-since 9eb46002fd57913fa40e0dbdc5896783a8b0313f --budget-min 30`,
main checkout at trunk `f510260e637d`: **1801 s** wall (runner: 60/119 reached
in 29m11s, 60/60 witnessed, 59 left to the sweep, exit 0). `suite-time
record` answered `OVER BUDGET by 0m01s`, the same overrun-by-the-last-entry
shape this issue names. Slowest entry: `browser__real-a-bound-feature-s-body-is-one-line-naming-its-face__a2a7fb36`
4m18s.

## Measurement 2026-12-04 (triage batch merge, contended)

`node scripts/run_mutation_witness_tests.mjs --changed-since 680d84bb --budget-min 30`,
main checkout at trunk `39b85dca` (tree = merged `93a6ea28` plus docs-only triage commits):
**1892 s** wall, the runner's row 1834 s (OVER by 34 s), runner: `67/100 witnessed,
100/117 reached in 29m42s; 17 left to the sweep`, exit 1. The same overrun-by-the-last-entry
shape. Every one of the 33 misses is a `fast__` entry reported "the tier was red before the
mutation", which is the viewer fixture drift
(`ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`),
not a decayed witness. **Contended**: other repos' merge workers were running at the same time.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261204_triage_sweep.md)

## Measurement 2026-12-10 (triage batch merge)

`node scripts/run_mutation_witness_tests.mjs --changed-since ee7fed8e7fccb8682ca4bef7fdbf7d443e251cfd --budget-min 30`,
main checkout at trunk `3799d3be` (merged `ec3e3f8e` plus one docs-only issue commit), projections
rebuilt first: **1868 s** wall, the runner's row 1832 s (OVER by 32 s against the 30m00s budget),
runner: `57/57 witnessed, 57/174 reached in 29m52s; 117 left to the sweep`, exit 0. Same
overrun-by-the-last-entry shape. The annotate entries dominate: one at 1m36s
(`annotate__a-feature-s-view-is-one-event-shape-folded-latest-wins-b__9252022f`) and a long
run of ~39 s each, so only a third of the reachable entries fit under the cap.
A prior run of the same gate from the merge candidate's worktree (`--repo C:/workspace/tolstack`)
wrote a 1596 s `merge` row for sha `2a061be1`; that run was red on all 109 misses for the stale
main-checkout projection, not decay — discount it.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261210_triage_sweep.md)

## 2026-12-11 20:59 UTC: the batch merge, 1846 s (over by 46 s)

`node scripts/run_mutation_witness_tests.mjs --changed-since 1ded581331cd7b74c81b52db208a529c1eb15e0d --budget-min 30`,
run in the main checkout after the merge and rebuild. 201 of 1158 entries
were reachable; 53 were reached in 30m13s and all 53 were witnessed, and 148
were left to the sweep (budget). Exit 0. The runner wrote a 1846 s `merge`
row at `4cfee886` (moved_to `44de27c6`). It overran the same way as before:
the last entry the cap let start ran past the cap. An earlier attempt at the
same command died after 53 s while building its shadow tree (a board move
landed mid-copy). That attempt wrote a 15 s `partial` row; see
`ISSUE_20261211_the_witness_gate_dies_when_a_board_move_lands_while_it_copies_docs_sessions.md`.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261211_triage_sweep.md)

## 2026-12-14: the batch merge, 1802 s (over by 2 s)

`node scripts/run_mutation_witness_tests.mjs --changed-since 88ceea99 --budget-min 30`, main
checkout at `80590bf5` after the batch merge and a clean actuator rebuild: 61/61 witnessed, 61/266
reached in 29m49s, 205 left to the sweep (budget); exit 0. The runner's ledger row says 1802 s
(1846 s shell wall). No board move killed it this time.
(found_by for this entry: dispatch/docs/sessions/lessons/LESSONS_20261214_triage_sweep.md)
