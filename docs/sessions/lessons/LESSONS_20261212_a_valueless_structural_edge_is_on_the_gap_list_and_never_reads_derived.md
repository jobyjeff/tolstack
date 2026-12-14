# LESSONS 2026-12-13 — a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived

Handoff: `docs/sessions/active/HANDOFF_20261212_a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived.md`.
Source issue: `docs/issues/ISSUE_20260930_a_valueless_structural_edge_is_invisible_to_the_gap_list.md`
(resolved by this branch; addendum there).

## Baseline

Cut from `integration` @ `70ddc3d2`. The handoff's `depends_on`,
`the_page_says_it_in_the_readers_words`, is **not** on integration: its
review wrote REQUEST CHANGES and the board force-completed it unmerged
(`a9966c04`). Nothing here touches what it owned (the URL writers, the
grid's hit-list columns), so the work went ahead on integration as it is.

## The counts, by model and kind

Re-measured on this tree's topology files (the main checkout's projection was
built from an older tree, `2d4d22f8`, and said 32 open v2 edges, not 28):

| model | edges with no value | structural (open) | gap (derived) | `open` statements |
|---|---:|---:|---:|---:|
| `vpa_end_stop_v2` (157 edges) | 65 | 28 | 37 | 1 |
| `vpa_pitch_linkage` (99 edges) | 32 | 18 | 14 | 0 |

The issue's "28 of 29" (2026-09-30) and "81 of 105" (2026-11-23) are history:
both models have since gained values. Only one edge carries an `open` key
(`hub_boss_to_tan_link_mount_fasteners`); the 19 v2 notes that begin "Open."
are notes, not statements, and are not read.

Gap list, before → after (scratch root built from `6a34ca1b`):

| model | before | after |
|---|---|---|
| v2 | `unverified_value` 1 (stale projection; 0 on this tree) | `no_value_recorded` 28 |
| v1 | excluded 23, unverified 28, no tolerance 3, hardware 45 | excluded 23, **no value 18**, unverified 27, no tolerance 3, hardware 45 |

(v1's unverified 28 → 27 is the tree having moved since `2d4d22f8`, not this change.)

## The word, and where it sorts

- Gap kind **`no_value_recorded`** (the issue's word; it reads beside
  `no_tolerance_recorded`). Heading "Dimensions with no value", closes "Find
  the drawing or sheet that gives the dimension and its plus/minus, and enter
  it on the edge."
- **Above `unverified_value`**, as the handoff recommended: a missing number
  is the stronger gap. The builder writes the rows in that order and the
  viewer's table keys follow it.
- Value source **`open`** for a structural edge with no dimension; `derived`
  now only for a `gap`-kind one. A row's line is the edge's `open` statement
  where it has one, else its name. The kinematic header's vocabulary
  (`KINEMATIC_OPEN_GROUPS`) groups composed rows by zone-rule reason, and a
  valueless structural edge is always `no_value` → "a drawing" there; so the
  gap list's closing sentence says the same thing in its own words rather
  than importing a group word for a kind that has only one group.

## Decisions not in the handoff

- **A derived gap row gets its own grid mark (`derived`).** Before, every row
  with no confidence wore `no_value` ("no value on record yet"), derived gaps
  included. Making that mark read "open — …" would have moved the conflation
  to the other side. Dropping the mark would have made a derived row read as
  *traced* in the legend's "no mark" line. So `VA.SOURCING_MARKS` gained
  `derived` (last, muted), and the legend grew one item.
- **The Preview drops the "no value" confidence chip when the source chip
  already says why** (open or derived). The walk's first shot showed
  "no value" and "open — no value on record yet" side by side, an echo.
- **Every gap row about an edge links to it** (`?topology=…[&study=…]&edge=…`),
  not just the new kind: the handoff asked for "the existing list's shape", and
  the existing rows had no link, so the one shape is links for all. Links are
  quiet until hover.
- **The DoD's example edge is no longer open.**
  `pitch_link_lower_outer_race_od_to_centre` carries a ruled zero now
  (value source `inline`, shot 03). The `[real]` check and shot 02 use
  `hub_boss_to_tan_link_mount_fasteners`, whose chip hover is its `open`
  statement; shot 05 is v1's `pitch_arm_radius`, the issue's other example.
- `docs/DAG_TOPOLOGY.md`'s "Where an edge's value comes from" is now four
  cases. The SOP has no sentence on `derived` (the handoff's "the SOP's one
  sentence" is this section), so the SOP is untouched.

## Item 4 and the sheet

- **No study page prints an edge twice.** A kinematic page draws no gap list
  (`showTopology` is false there). A chain study page draws the model's gap
  list under its own open-terms fold, but a chain cannot contain an edge with
  no value: across all 26 studies, chain ∩ `no_value_recorded` and
  open_terms ∩ `no_value_recorded` are both empty (scratch projection).
- **The one sheet (`views/sheet.js`) prints no value-source word and no
  topology gap kind**: it reads `declared_gaps` only. Nothing to change.

## Sites

Reached: the builder (`value_source`, `topology_gaps`, the edge's `open`), the
generated vocabulary, the gap list on both models' pages and under a selected
study, every valueless edge's Preview chip and grid mark, the element record,
the legend, the demo fixture's shape. Not reached, on purpose: the annotator
(reads no gap list; its tier is green on the new vocabulary), the hit list's
columns, `VA.edgeAttention`/`studyAttention` (a chain never holds an open edge),
the stack viewer's projection.

## Gotchas

- The demo fixture is shape-paired against the builder (`[real] the topology
  fixture's shapes still match the builder's`): a new edge key reddens it
  until every fixture edge carries it. That test only runs with real data, so
  the worktree's plain `run_tests.cjs` (fixture tier only) stays green over the
  drift. Run it with `--repo <scratch root>`.
- A scratch root needs `docs/` copied in too, or five worksheet `[real]`
  checks go red for a reason that is not the change.
- `apps/viewer/tests.js` DOM tests run in the **fast** node tier (and the
  `suite file://`/`suite http` browser suites), and their witness specs are
  `tier: fast`.
- `tests/test_topology_map.py` holds the fast tier's embedded race-rows
  projection (`apps/viewer/tests.js`, between `// BEGIN raceRowsProjection`
  markers) equal to `project_topology()`'s output. Its seven race edges carry
  no dimension, so they turned `open` and gained gap rows; the literal was
  regenerated from the builder (one line). Only the default pytest tier sees
  this pairing; the node tiers stay green over it.

## Verification record

Scratch root `C:\workspace\tolstack\data\scratch\gapv` (gitignored), built by
`scripts\rebuild_projections.ps1 -DataRoot …\gapv\data -Tree <this worktree>
-AllowOlderTree` from `6a34ca1b`, every stamp `dirty=False`; `docs/` copied in,
`venv-win` and `node_modules` junctioned.

- `node apps/viewer/run_tests.cjs --repo …\gapv`: 658/658 (final tree).
- `node apps/annotate/run_tests.cjs` with the scratch projections junctioned
  under the worktree's `data/projections/`: 348/348 (junctions since removed).
- Browser `--only`, `--repo …\gapv`: `suite file://` 539/539, `suite http`
  pass, `topology http` 158/158.
- Witness `--only` on the four specs: 6/6 witnessed; the chip spec again
  after its third mutation: 3/3. Census pin 655 → 658.
- Default tier, `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`
  in the worktree: 719 s, 4 failed / 3354 passed / 28 skipped. The viewer and
  annotate JS-suite wrappers are the documented worktree reds (stale main
  projection). The race-rows literal and the lesson-citation test were this
  branch's own; both were fixed, and those files plus the projection and
  vocabulary tests re-ran 230 passed. Over budget by 1m59s (ledger row; issue
  addendum).

> **Review correction, 2026-12-13.** Shots `01_v2_gap_list.png` and
> `04_v1_gap_list.png` show every gap-list link underlined. They were taken
> before `199deb68` ("gap-list links quiet until hover") reached the page. On the
> merged tree (`d23e6ad3`, served from the review worktree over this lesson's
> scratch root), `getComputedStyle(a.tvgaps__where).textDecorationLine` is
> `none` on both models, and the headings read "Dimensions with no value (28)"
> on v2 and "(18)" on v1. Read the shots for their content, not their link
> styling.
