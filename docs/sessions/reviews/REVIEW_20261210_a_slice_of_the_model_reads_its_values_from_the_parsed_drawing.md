---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md
reviewer: agent
date: 2026-12-10
verdict: REQUEST CHANGES
blockers: 4
---

# Review 2026-12-10 — a_slice_of_the_model_reads_its_values_from_the_parsed_drawing

Branch `handoff/a_slice_of_the_model_reads_its_values_from_the_parsed_drawing`
(tip `6b3bc37b`, 11 commits) merged into `review/…` from `integration` at
`8ecdc8c2`. The first review of this slug: no earlier attempt is on this branch.

## The provenance audit: the 13 links, re-derived

The handoff's one data change is 13 `element_id`/`run_id` pairs written into
`docs/topologies/topology_vpa_end_stop_v2.json`, all on 212966-006. I checked
every pair against drawing-checker's index myself
(`C:\workspace\drawing-checker\data\callout_identity\index\`, read-only), with a
script of my own rather than the branch's code:

- **Every `element_id` is in the index** on container 212966-006, `status: live`,
  and `seen.run_id` = `history[0].run_id` = the citation's
  `run_id` `20261001_181931_212966-006-A`.
- **Every parsed band equals the hand band**: the four sizes (⌀215.9 +0/-0.05,
  ⌀202.14 ±0.015, ⌀92.03 +0/-0.022, ⌀106.31 +0/-0.025), the three linear
  dimensions (103.35 ±0.1, 18 ±0.05, 12.05 ±0.05), and the six frame readings
  (⊥ ⌀0.05 F → ±0.025; ⌖ ⌀0.1Ⓛ → ±0.05 four times over two frames, two
  components each; ⌖ ⌀0.1Ⓜ → ±0.05).
- **Every callout's box overlaps a box the citation's note records** on the
  cited sheet. Inboard and outboard bores print the same frame text
  (`⌖ ⌀0.1Ⓛ A B C`). The box tells them apart (`co_1cc9bc413d19` and
  `co_e074b6fb02a8`), and each was linked to its own bore.
- **drawing-checker's signed limits convention** (`plus`/`minus` as signed
  deviations, such as `⌀22 -0.007/-0.02` stored as `plus -0.007, minus -0.02`) is
  what `reading_band`'s `nominal + min(plus, minus)` assumes. I checked all
  77 `limits` callouts in the index, and none is stored unsigned.
- **The one look.** `hub_tan_link_mount_seat_to_top_deck`: the parser groups the
  callout under `VIEW-3`, and the citation says `DETAIL AA`. Value, box and form
  agree. The event log says so (`actor: agent, confidence: high, looked: …`).
- **The log.** It holds 14 events in the main checkout: 12 sure proposals, 1
  low, and 1 look. None is Jeff's.

Mandatory checks 1–7, as they apply to a link and not a new stack:
1. **Traceability**: no value changed. No hand reading or `confidence` moved,
   and every citation keeps its export and note. The link adds a second witness
   (the parse) that agrees with the first on every value. 2. **Signs**: no term
   changed. 3. **LMC/MMC**: untouched, and `fold()` is untouched. 4. **RSS**:
   unchanged (the hub study's 109.3 / ±0.25 / ±0.132288 is pinned in
   `test_the_hubs_thirteen_values_are_linked_and_their_study_folds_the_same`).
   5. **Nominal inside min/max**: no number was rewritten. A parse equal to the
   hand reading leaves the transcribed digits verbatim, which is the right call
   and is tested. 6. **Quantised hardware**: none in scope. 7. **Ratio**: no
   `confidence` changed, so the traced ratio is unchanged. This slice adds a
   second axis instead (linked / hand reading / waits on Jeff), counted on the
   page.

Nothing was written into drawing-checker. The index directory's newest file is
16:50 local, before the session's first event (18:37) and first commit (18:38).
The branch reads only that directory and `run_meta.json`, through the crop
builder's existing `pdf_from_run`.

## What I ran

- **The merge.** It conflicted in two files. (a) `scripts/guard_enumeration.mjs`'s
  fast pin: integration's `a_feature_shows_its_own_citation_or_none` had 636
  (+2 on the merge base's 634) and this branch had 638 (+4). Resolved to
  **640**, with both comments kept and the names digest re-measured on the
  merge (`29617efae22f`, printed by `node scripts/guard_enumeration.mjs`).
  (b) The open budget issue: both sides appended an entry, and I kept both. No
  marker lines left. Merge commit `6285ffb6`.
- **Inline fix, `7c2df75a`.** `tolerance_stack/stack.py`: the new
  `ELEMENT_ID_RE` block had been inserted between `GENERAL_NOTE_PHRASE`'s `#:`
  doc comment and its assignment, so that comment now documented the regex. I
  moved the block above it. Comment order only; no line of code changed. It
  lives on `review/…`, not on the handoff branch. The rework should keep or
  repeat it, not undo it.
- **Risky subset, merged tree, worktree:** `pytest -q` over
  `test_callout_links test_tolerance_stack test_topology
  test_topology_projection test_viewer_projection test_viewer_crops
  test_kinematic test_architecture_inventory test_provenance
  test_projection_provenance test_js_vocabulary_is_generated
  test_js_python_vocabulary test_mutation_witnesses test_claims_registry
  test_viewer_readme_doc_facts test_viewer_deep_link_contract
  test_rebuild_projections_script`: **944 passed, 1 skipped** (the `[real]`
  log check, which needs the main checkout's `data/`), 263 s.
- `node apps/annotate/run_tests.cjs`: **341/341**.
- **A scratch root built from the merged tree.** Root `data/scratch/sl1210`,
  copied from `hl1210` plus the main checkout's `data/inbox/callout-links`. All
  ten builders ran from the review worktree with `--data-root …
  --allow-older-tree`, every one exit 0, and every stamp says `7c2df75a`,
  `dirty: false`. Then `node apps/viewer/run_tests.cjs --repo <root>`:
  **636/640, 4 FAIL** (below).
- **Not run**, because the verdict is REQUEST CHANGES and the fix changes what
  they would measure: the post-merge default tier, the whole browser tier, and
  the witness gate. Nothing was landed on `integration`.

## Blockers — four `[real]` viewer guards red on a root built from this tree

All four guards were already on the branch's merge base (`2c10fe2c`), and every
failure message names something this branch added, so these are the branch's
reds, not merge interactions. The tactical record explains why nothing caught
them: its viewer run was `535/535 (node-fs tier skipped: no projection in the
worktree)`. The `[real]` tier never ran against a projection that carries the
new fields (the lesson's shots were taken over such a root, but the fast tier
was not run against it). **That voids the benefit of the doubt** the cadence
gives a recorded run ("a run whose tiers were disarmed"), so the next round
owes `node apps/viewer/run_tests.cjs --repo <root built from the branch>`.

1. **`[real] the topology fixture's shapes still match the builder's`**:
   `topologies[]` now carries `callout_links` and `topologies[].studies[]`
   carries `link_counts`, but `apps/viewer/topology_fixtures.js` has neither
   (`91554d7b` added only `size_link`/`link`). Regenerate it as its header says.
2. **`[real] the fixture's crop shapes still match the builder's`**: a resolved
   crop entry now carries `hand`, and `apps/viewer/fixtures.js`'s resolved crop
   entry does not.
3. **`[real] every element cell prints its edge's name whole and its hover
   title is the same string`**:
   `vpa_end_stop_v2/hub_tan_link_mount_seat_to_top_deck: "linkedthe mount's
   seat face F to the top of the boss" !== "the mount's seat face F to the top
   of the boss"`. The link badge (`linkBadge`, `apps/viewer/views/topology.js`)
   leads the name cell as the borrowed badge does, but the guard reads the
   cell's whole text. The lesson's claim that "every browser check that clicks
   or measures `td.tvcell--name` was read and none compares its text" missed
   this fast-tier `[real]` check. How the guard and the badge should meet is a
   design call, and it is the author's.
4. **`[real] no study summary explains itself in a paragraph`**:
   `vpa_end_stop_v2_blade_bores_to_tan_link_mount_face renders an unfolded
   paragraph (muted tvsum__links): From drawings: 4 linked`. The study header's
   new count line is a `p.muted`, which this prose-budget guard forbids.
   Deliverable 4 asks for the counts in the header; their shape is the
   author's to choose, without loosening the guard.

## Should-fix (the handoff still owns these)

- **`tests/test_callout_links.py::test_real_the_hubs_parsed_values_are_its_hand_readings`
  pins drawing-checker's live index to "no change, no disagreement".** The day
  a real second export of 212966-006 reaches drawing-checker, which is the very
  event deliverable 6 exists for and which the page shows as a state,
  tolstack's default tier goes red for whoever runs it next, with nothing
  wrong in either repo. Keep the durable half (every hub value linked, and
  each id resolving on its run, which `test_real_every_element_id_…` already
  checks). Check disagreement against the export the link was made on
  (`history_at(run_id)`), not the newest.
- **The lesson's projection table is off by one** (deliverable 8, "The other
  90 drawing-cited values"). Its rows sum to 89 (29 + 50 + 10). My recount with
  `cl.propose` over both topologies against the real index is **29 high / 51
  low / 10 none = 90**. The missing value is v1's `hub_blade_root_seat_position`,
  a 212966-006 citation in `vpa_pitch_linkage` (low: box and view). The look
  reasons are view **38** (not 39), box 16, form 14, value differs 4, no band 4
  and rival 2, and the shares become 32% / 57% / 11%. The real-drawing table
  (12 sure + 1 look, 0 disagreements, 14 events) re-derives exactly.

## Nits

- `callout_links.resolve`: a linked callout whose parse carries no band (`now
  is None`) and whose text has not changed sets `linked_on = None`, which then
  reads as `disagrees: True` and lists under "Disagree with the hand reading"
  with an empty parsed side. No live value hits it.

## Design (non-blocking)

Nothing else to file. Blocker 4 is the one prose-budget defect, and a guard
caught it.

## What passes, for the next round to keep

The fold, the evidence, the two-sided `SourceRef` invariant (both or neither,
`drawing` kind only, id shape), the one-writer script with Jeff-only verbs,
append-only events, a re-export simulated on a copy of the index, crops from
the linked callout's own box with the hand crop beside it, and the null pin
retired into "null pairs with null; set exists in the index". The four
follow-up issues carry frontmatter, and the Checklist one is right:
`every_feature_and_edge_is_on_a_hit_list` is still active.

## For the next reviewer

`data/scratch/sl1210` is removed. Rebuild from the round-2 merge (about 17 min,
mostly contact suggestions) and run `node apps/viewer/run_tests.cjs --repo
<root>` first: the four failures above are the round-2 bar.
