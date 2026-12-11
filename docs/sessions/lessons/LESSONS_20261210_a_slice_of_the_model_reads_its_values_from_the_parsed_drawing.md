# LESSONS 2026-12-10 — a slice of the model reads its values from the parsed drawing

## Jeff's concern, measured (deliverable 8)

**The drawing: 212966-006** (the hub detail, v2). Picked because it had the most
cited values that match a parsed callout: 13 of 13, against 215735-A's 12 (7
sure). **No v2 drawing has two exports in drawing-checker**: 212966-006 has one
export read by three runs (same sha), and every other v2 drawing has one. The
hub with four real exports is 212966-007, a different container the model does
not cite. So the re-export was proved on a copy of the index (below), as the
handoff allowed.

### This drawing (real)

| | values | how long |
|---|---:|---|
| linked without help (all four pieces of evidence, no rival) | 12 | the whole `propose` run took 0.1 s |
| linked after an agent looked | 1 | about 2 minutes: render sheet 3 round the callout, see it inside DETAIL AA, record `look --saw ...` |
| not linkable | 0 | |
| disagreements (parsed ≠ hand) | 0 | |

The one look: `hub_tan_link_mount_seat_to_top_deck`, 12.05 ±0.05. drawing-checker
groups that region as an unnamed `VIEW-3`; the citation says `DETAIL AA (SCALE 4:1)`.
Value, box and form agreed. Minutes per link on this drawing: about 0.15 on
average (2 minutes over 13), not counting building the machinery.

### The other 90 drawing-cited values (a projection, not a measurement)

The same `propose` pass, dry, over both models against the real index:

| | values | share |
|---|---:|---:|
| would link on the evidence alone | 29 | 32% |
| would need a look | 51 | 57% |
| no parsed callout to link (frame or dimension unread) | 10 | 11% |

The looks' reasons (a value can have several): parser names another view 38,
box not where the citation read 16, form differs 14 (mostly a ⌀ the parse
missed), value differs 4, no band parsed 4, rival 2. At about 2 minutes a look,
that is about 100 agent minutes; the 10 unreadable need drawing-checker first.
**The gap Jeff worried about is real but narrow:** the machinery generalised
with no per-drawing code (the 13 hub links used nothing hub-specific); what
does not generalise is the evidence. One drawing that the parser names well
links itself; a drawing whose views the parser leaves unnamed costs a look per
value. `ISSUE_20261210_ninety_drawing_cited_values_are_still_hand_readings.md`
carries the per-drawing table.

## What drawing-checker's index lacked

Filed as `ISSUE_20261210_what_drawing_checkers_callout_index_lacks_for_linking.md`
(work for that repo): no parse per export (history has text only, so the link
event carries the parse it was made on); views left unnamed (`VIEW-3`); a
diameter read without ⌀; frames on some sheets unread. Its `bbox` is the same
PDF-point, page-origin box the citations' notes record, which is what made the
box evidence work at all.

## What a whole-model version needs that the slice did not

- **A trigger.** The rebuild reads the newest export; nothing runs the rebuild
  when an export arrives, drawing-checker's index build is by hand, and the
  freshness stamp does not hash the index or the link log
  (`ISSUE_20261210_a_new_drawing_export_does_not_rebuild_the_linked_values.md`).
- **A place for Jeff's tick.** `accept` / `link` / `reject` are verbs of the
  script, recorded `actor: jeff`. Every link today is an agent's, marked
  "not yet ticked" in its hover. A whole model needs the tick on the page.
- **Readings beyond two.** `size` and `half_zone` cover every hub value. The
  models also read a frame as a component of a zone (two edges of one zone,
  e.g. the blade bores' radius and height), which `half_zone` covers only
  because both components carry the same half. A reading that is a sum of two
  callouts, or a general note's band, has no reading yet: such a value stays a
  hand reading.
- **The Checklist column** (`ISSUE_20261210_the_checklist_does_not_yet_say_where_a_value_comes_from.md`).

## Decisions the handoff did not make

- **The topology file carries the outcome; the log carries the judgement.**
  `element_id`/`run_id` are written into the citation by the script from the
  fold of `data/inbox/callout-links/`, so a reviewer sees the link in the diff
  and the projection needs no log to know a value is linked. A `[real]` test
  holds the two equal (main checkout only — the log is gitignored;
  `data/inbox/callout-links` is now a `candidate_inputs` entry).
- **"Disagree" is the hand reading against the parse *at the export the link
  was made on*; "changed" is that parse against the newest.** A disagreement
  keeps the hand reading (Jeff has not ruled); a change moves the model to the
  new value. Without that split a re-export could never change the model,
  because the hand reading would always "disagree" with the new value.
- **A value equal to its hand reading is not rewritten.** `103.35 + 0.1` is
  `103.44999999999999`; writing the parse back moved the kinematic projection's
  unrounded bands by an ulp. Only a changed value is written, at six decimals.
- **A carry drawing-checker wants checked (`look`) or a retired callout keeps
  the linked value** and is listed, rather than adopting an uncertain carry.
- **The crop of a linked value is its callout's box at the newest export**
  (`located_by: linked_callout`, `resolved_by: linked_callout_run`), and the
  hand crop rides beside it (`hand`) for the disagreement list. On the simulated
  export the crop is honestly unresolvable (no run directory for a simulated
  run), so the change lists with no picture.
- **The proposal rule is feature identity's** (`PROPOSAL_CONFIDENCES`,
  `STANDING_CONFIDENCES` imported, not copied).

## Deliverable 6, on a copy of the index

`tests/debug_simulate_callout_export_20261210.py --out <dir>` copies
drawing-checker's whole index and, in the copy, carries 212966-006 to a
simulated export: 18.00 ±0.05 re-read as 18.10, the 12.05 carried with `look`,
the rest carried. Built into a scratch root with `--callout-index <dir>` (topology,
kinematic and crop builders all take it):

- the hub study's total went **109.3 → 109.4** (worst case 109.15 … 109.65);
  the 18.00 row reads 18.1, and its citation still says 18.00 by hand;
- "Linked values to look at (2)": `value changed: 18 [17.95 … 18.05] → 18.1
  [18.05 … 18.15]`, and `needs a look: the value stays as linked until the carry
  is checked`;
- every other study unchanged.

Shots: `shots/a_slice_of_the_model_reads_its_values_from_the_parsed_drawing/`,
`linked_*` (real index) and `after_export_*` (the copy), taken by
`tests/debug_callout_links_20261210.mjs --repo <root>` against this tree's apps/
over a scratch data root built from this tree.

## Click-around (before the checks)

Real index, scratch root: the hub study's four rows read "linked", the study pane
"From drawings: 4 linked", totals 109.3 / ±0.25 / ±0.132288 (unchanged from
master's projection; all 26 chain studies compared equal, and the kinematic
projection is byte-equal but for the new link fields). Selecting the 12.05 row:
the "linked" chip, "read from the parsed callout 12.05 ±0.05 on sheet 3 — linked
by an agent, not yet ticked", and the crop is DETAIL AA with the callout boxed.
A 215735 row reads "hand reading". The end-stop study's header reads "From
drawings: 4 linked · 17 hand reading". No page errors. The "data is older than
the code" banner on the shots is the scratch root's (built from a dirty tree),
not the feature's.

## Gotchas

- The session temp dir is too long a path for the crop builder's PNG names
  (MAX_PATH); use `C:\workspace\tolstack\data\scratch\<short>`.
- The main-checkout edit guard refuses a junction pointing into
  `data/inbox` (it holds tracked READMEs): copy the inputs into the scratch root
  instead.
- A kinematic study deep-links as `?kinematic=<id>`, not `?study=`.
- The node DOM shim has no descendant selectors (`.a b`): query the container
  first.

## Found on arrival

Nothing: the worktree was clean.

## The link events are real data

`data/inbox/callout-links/` in the main checkout holds 14 events written by this
session (13 agent proposals for 212966-006, one agent look). They stand whatever
happens to this branch; if the branch were dropped, the next `propose` or any
write verb would re-sync the topology file from them.

## Suite record

- Default tier, worktree, single process (`pytest -n` is refused here):
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rf`
  — **4 failed, 3227 passed, 24 skipped in 675 s** (over the 10-min budget by
  1m15s; appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`).
  Two of the four were this branch's and are fixed after the run (a witness
  anchor my preview edit moved, re-pointed and witnessed; three PROVENANCE rows
  amended): `tests/test_provenance.py` and `tests/test_mutation_witnesses.py`
  then 59 passed. The other two are the worktree's expected reds:
  `test_viewer_js_suite` and `test_annotate_js_suite`, whose `[real]` tiers
  refuse the main checkout's projections as not built from this tree.
- Skips: the `[real]` frames / contact-suggestion checks (projections built from
  another tree), `test_callout_links.py`'s log check (the log is main-checkout
  only), one re-extraction mesh not installed.
- Fast tiers: `node apps/viewer/run_tests.cjs` 535/535 (node-fs tier skipped:
  no projection in the worktree), `node apps/annotate/run_tests.cjs` 341/341.
- Witness runner: once for the four new guards (5/5 witnessed), once for the
  re-pointed open-dimension spec (4/4 witnessed).
- Browser tier: no browser suite added or changed, so none run here; the grid's
  name cell now leads with a word on drawing-cited rows, and every browser check
  that clicks or measures `td.tvcell--name` was read and none compares its text.
- **Not run in the main checkout after a rebuild**: the main checkout is on
  master and this branch's code is not in it, so the post-merge rebuild and the
  default tier there are the review's.

## Re-run 2026-12-10 — review round 1 (REQUEST CHANGES)

- **The projection table was off by one.** It summed to 89; the reviewer's
  recount is 29 sure / 51 look / 10 none = 90 (v1's `hub_blade_root_seat_position`,
  a 212966-006 citation, was missed: low on box and view), and the view reason
  is 38. Corrected in place above and in the ninety-values issue.
- **Four `[real]` viewer guards were red** on a root built from this branch,
  and my record said the viewer tier passed with its node-fs tier skipped. The
  lesson for the next slice: **a branch that changes a projection's shape owes
  `node apps/viewer/run_tests.cjs --repo <a root built from the branch>`**, not
  the worktree run, which never sees the new fields.
  - The fixtures lacked `callout_links`, `link_counts` and a crop's `hand`.
  - The element cell read "linked" + the name; the guard holds the cell to the
    name alone. The link word now sits in the sourcing cell beside the mark
    (the column that already says where a value comes from), widened 30 → 124.
  - The study's count line was an unfolded paragraph; it is now a pair on the
    "What was measured" card ("from drawings"). The kinematic header keeps a
    one-line `div`.
- **The `[real]` hub test pinned "nothing changed since"** against
  drawing-checker's live index, so a real second export would have reddened the
  tier. It now asserts only no disagreement at each link's own export.
- **A parse with no band no longer reads as a disagreement** (tested).
- The reviewer's comment-order fix to `stack.py` is cherry-picked.
- **Round-1 record.**
  - `node apps/viewer/run_tests.cjs --repo C:\workspace\tolstack\data\scratch\sl1211`
    (all ten builders run from this branch into that root, inbox/meshes/other
    projections copied, `docs/` copied): **638/638, `[real]` tier armed**. The
    first run without `docs/` was 633/638, all five worksheet reads.
  - `node apps/annotate/run_tests.cjs`: 341/341.
  - Default tier, worktree: **3 failed, 3229 passed, 24 skipped in 666 s**
    (over budget by 1m06s, appended to the budget issue). The failures: the two
    worktree-only JS-suite wrappers, and the column-grip spec's anchor on the
    sourcing column's width, re-pointed (30 → 124) and witnessed; then
    `tests/test_mutation_witnesses.py` 49 passed.
  - Witness runner: the renamed row guard (its spec renamed, with a second
    mutation that puts the word back in the element cell), the study-pane guard
    and the count-line guard 5/5; the column-grip spec 1/1.
  - Shots `round2_*` (sourcing-cell word, the basis card's "from drawings").
