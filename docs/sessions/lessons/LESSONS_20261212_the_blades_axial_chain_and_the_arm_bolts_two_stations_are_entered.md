# LESSONS 2026-12-12 — the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered

The fresh read's F4 (the blade's axial place through its inboard bearing) and
F11 (the arm bolt's one station for two tabs) are entered in v2. **The totals
did not move; the open count went from 5 to 9 at each stop**, every new row a
named gap. v2 is 271 lines, all signed, 4 with Jeff.

## The totals and open rows, before and after

Both roots are under `C:/workspace/tolstack/data/scratch/ax1212/`. `before/` was
built from this branch's base topologies (`1aee06c8`); `a/data` from this
branch (`632ffcaa`, the model commit; later commits touched tests, apps and
docs only). `build.sh` there is the eleven-builder script.

| stop | composed WC | composed RSS | open |
|---|---:|---:|---:|
| −7 before | ±3.661216 | ±1.099303 | 5 |
| −7 after | ±3.661216 | ±1.099303 | **9** |
| +72 before | ±2.135303 | ±0.459203 | 5 |
| +72 after | ±2.135303 | ±0.459203 | **9** |

Open rows by reason (the same at both stops):

| reason | before | after |
|---|---:|---:|
| `no_rule` | 2 | 4 |
| `unresolved_loop` | 1 | 2 |
| `no_frame` | 0 | 1 |
| `contact_no_closed_form` | 1 | 1 |
| `no_value` | 1 | 1 |

Every row whose figure or reason moved:

| row | −7 before | −7 after | +72 before | +72 after |
|---|---:|---:|---:|---:|
| `pitch_arm_bolt_shank_link_bore_to_race` | 0.035685 | not a row | 0.034968 | not a row |
| `pitch_arm_bolt_shank_near_tab_to_race` | not a row | 0.035685 | not a row | 0.034968 |
| `pitch_arm_bolt_shank_race_to_far_tab` | not a row | `no_frame` | not a row | `no_frame` |
| `hub_blade1_outboard_to_inboard_bearing_shoulder` | not a row | `unresolved_loop` | not a row | `unresolved_loop` |
| `blade_inboard_bearing_outer_raceway_to_face` | not a row | `no_rule` | not a row | `no_rule` |
| `blade_root_inboard_bearing_race_to_shoulder` | not a row | `no_rule` | not a row | `no_rule` |

The named gaps, each filed:

- **57.750, `unresolved_loop`**: the race's shrink fit holds it in every
  freedom, so the seat's axial place does not reach it; and the inboard joint is
  `pin_in_bore`, so no axial freedom crosses to the blade anyway. A second
  sighting on
  `ISSUE_20261211_the_tangential_lug_seats_tilt_stops_on_the_press_fit_that_holds_its_bushing.md`.
- **The two profile rows, `no_rule`**: the table has no row for a profile. This
  is the class of the two existing `no_rule` rows, which the next handoff in
  this lane owns (`zone_rules.py`).
- **The far span, `no_frame`**: the far station has no fit, so no frame.
  `ISSUE_20261212_the_arm_bolts_far_tab_station_has_no_fit_and_its_spans_read_the_whole_bore.md`.

The page shows "9 open: 1 your tick · 1 a drawing · 7 being built" at each
stop, ±2.135 and ±3.661 (`shots/.../kinematic_header_tall.png`).

## What was built, and the sheets behind every new value

**Nodes (two new, one split into two):**

- `hub_blade1_outboard_bearing_shoulder` (hub): 212966-006 sheet 4, DETAIL H,
  the KP52BFS428's shoulder. Mesh face 202, x 170.250.
- `hub_blade1_inboard_bearing_shoulder` (hub and the 212475-003 race, **one
  node**): DETAIL G's face with the race's datum A seated on it (212475-003
  sheet 1, SECTION A-A, ▱ 0.04, zone E8). Mesh face 118, x 112.500.
- `pitch_arm_bolt_shank_at_near_tab` and `..._at_far_tab` replace
  `pitch_arm_bolt_shank_at_link_bore`. Each carries NAS8703DU8's shank size,
  and 216231 sheet 4, SECTION H-H (zone B5) shows the two places.

**Edges (six new valued, two from one):**

| edge | value | sheet, zone | confidence |
|---|---|---|---|
| `hub_blade1_outboard_to_inboard_bearing_shoulder` | 57.750 ±0.050 | 212966-006 sh 4 DETAIL F, H8 | traced |
| `hub_blade1_outboard_bearing_bore_to_shoulder` | ±0.025 (↗ 0.05 D-E) | sh 4 DETAIL H, C3 | inferred |
| `hub_blade1_inboard_bearing_bore_to_shoulder` | ±0.025 (↗ 0.05 D-E) | sh 4 DETAIL G, F2 | inferred |
| `blade_inboard_bearing_outer_race_od_to_face` | ±0.025 (⊥ Ø0.05 A) | 212475-003 sh 1 SECTION A-A, F7 | inferred |
| `blade_inboard_bearing_outer_raceway_to_face` | ±0.025 (⌓ 0.050 B A) | 212475-003 sh 2 DETAIL B, C4 | inferred |
| `blade_root_inboard_bearing_race_to_shoulder` | ±0.025 (⌓ 0.05 B A) | 211395-007 sh 1 DETAIL B, E6 | inferred |
| `pitch_arm_bolt_shank_near_tab_to_race`, `..._race_to_far_tab` | .0040 FIM per inch | NAS8702-8716 sh 2 | traced rate |

Every zone came from the crop builder's own grid
(`page_native_grid` + `zone_cell`), and each crop was looked at after the
build.

- **The inboard joint's note** now names it an angular contact ball bearing that
  carries the blade's axial load. It cites 216231 find 3 (21X, sheet 3 SECTION
  C-C, zone F5). Its `kind` stays `pin_in_bore`: no word was added.
- **The far tab's question** is one line in `pitch_arm_tab_slot_width`'s note:
  which of the two slot edges places the far tab is not stated.

## DETAIL G read again: the 2.40 is not the shoulder's place

The 12-11 addendum on F4 read DETAIL G as "2.40 +0.05/-0.25 deep". A render
(`g_detail`, 3x) shows the 2.40 runs from the shoulder face to where the bore
starts. That is the relief groove's width, not where the face is.

The face's place along the axis is **DETAIL F's 57.750 ±0.050** from DETAIL
H's shoulder. Its extension lines were checked on a render. The meshes agree
exactly: x 170.250 − 112.500 = 57.750. DETAIL F's 18.25, from the bore's end
face (datum C) to DETAIL H, carries no tolerance, and v2 has no datum C node.
So the chain stops at H, which is placed only by its runout to bore E.

## The 9.00 of DETAIL B: not confirmed, not used

- **It is in the text layer.** The 12-11 addendum said it was absent. It is
  there, spelled `9 . 0 0` (character-spaced, like every dimension on this
  export), at [1041, 251, 1068, 262].
- **It is blue**, colour 0x0000ff. Nine vector paths (its extension lines,
  arrows and box) are the only non-black geometry on the page apart from the
  red `PRELIMINARY 05/28/2025` stamp.
- **It is not a markup.** `page.annots()` is empty, so it is not a PDF
  annotation; it is in the content stream.
- **The sheet cannot say whether it is released.** The whole sheet is stamped
  preliminary (the edges' export notes call 211395-007-A "released
  28/MAY/2025"; the stamp says otherwise; worth a look by whoever next cites
  it).

> **Review correction, 2026-12-12.** The sheet's own title block does say: its
> text layer reads `MATURITY STATE: Released` and `DRAWING RELEASE DATE:
> 28/MAY/2025`, which is what the export notes quote. The red `PRELIMINARY
> 05/28/2025` carries the same date and, with the blue 9.00, is one of the
> only two non-black items on the page, so it reads as one overlay on a
> released sheet rather than the sheet's state. Either way the 9.00 stays
> unused: it is still not confirmable as part of the release.

So it is not used. The edge's band is the black ⌓ 0.05 B A, and the nominal
place stays the model's, as every other ±-about-zero edge here reads.

## Decisions not in the handoff

- **The seat is one node, not two nodes and an edge.** Every face-to-face seat
  in v2 is one node on both parts. `planar` means two faces across a clearance
  (as face A on the shoulder is, by Jeff's ruling). No interface word is
  `seat`. Note 6's "50 MICRON MAX" stays a note, as the handoff said. The DoD's
  "hub shoulder node" is this node.
- **A face node shows no crop.** A node's picture is its own size's crop, and
  no planar node in v2 has a size. `node=hub_blade1_inboard_bearing_shoulder`
  opens its Preview with both sheets cited in its note and "Stands on" (its
  two parts and its binding). The citations with crops are on its edges; see
  `edge_57_750.png`.
- **The profile edges run from the feature to datum A.** Written the natural
  way (A → race), the race read as `datum_placed` by A. A's squareness to the
  boss then moved the blade's hinge line:
  `blade_root_shoulder_to_pitch_arm_boss` went 0.013285 → 0.071426 at −7, and
  the total rose by 0.058°. That is wrong physics: the profile is to B first.
  Written race → A (as `pitch_arm_bore_to_datum_a` writes 215071-C's ⊥), no
  row moves. Filed:
  `ISSUE_20261212_a_plane_datum_written_into_a_hinge_support_moves_the_hinge_line_by_its_tilt.md`.
- **One fit for the bolt, not two.** A second fit from the far tab was measured:
  the bolt goes `second_pilot`, and three rows stop, `pitch_arm_bore_to_link_bore`
  (0.102290) among them. Filed in the far-tab issue.
- **Two spans through the race, not one tab-to-tab span.** That is the shape of
  the plate's and the mount's three-station bolts. The near span reads the
  whole bore's 11.34 (a station takes its bore's span, and the bore is one node
  across both tabs), so it equals the old single span exactly.
- **Two proposals were written** to `data/inbox/feature-identity/`: 0212 (face
  202) and 0213 (face 118), both `high`. These are the faces the bore nodes'
  notes already named, and both classify `planar`. They give the shoulders
  frames, which turns the 57.750 row from `no_frame` into its real stop. They
  stand unchecked until Jeff ticks them.
- **Authored order moved twice for the walk.** The new hub and race edges are
  last in the edge list. The base body's `parts` now lists the 212475-003 race
  before the KP52BFS428, because the hub's shoulders reach it through its seat
  first.

## The hit list

- **271 lines**, from 261 at the base: +12 new, −2 gone
  (`feature:pitch_arm_bolt_shank_at_link_bore`,
  `edge:pitch_arm_bolt_shank_link_bore_to_race`).
- **14 signed**, events 0269 to 0282, all `checked`:
  - the 12 new lines;
  - two existing lines un-signed because an end moved to the new station:
    `edge:pitch_arm_bolt_in_link_bore` and `edge:pitch_arm_bolt_head_to_shank`.
- `review_model.py list --topology vpa_end_stop_v2 --state not_checked` prints
  only `271 lines, 271 signed, 0 wrong, 4 need Jeff`.
- 4 need Jeff, down from 5: F11's line is gone with the split, and the
  `needs_jeff` half that remains is the slot question, carried by F11's
  addendum.
- Two lines whose notes changed stayed signed, because the fingerprint does not
  read a note: `blade_root_inboard_race_on_outer_raceway` and
  `pitch_arm_tab_slot_width`.

## The one line the far-tab question now stands on

`pitch_arm_tab_slot_width`'s note: "Open question: this slot and the race's
width (`pitch_link_lower_inner_race_width`) join the same two faces, and which
of the two places the far tab is not stated."

## Pins moved

- `tests/test_model_view.py`:
  - `MODEL_V2_COUNTS`: features 135 → 139, dimensions 108 → 115, interfaces
    66 → 67, contacts 24 → 25, within bodies 57 → 58;
  - the shared-feature count, 48 → 50;
  - `MODEL_V2_WITHIN` base, 19 → 20;
  - the hub, (9, 10) → (11, 13);
  - the race–hub joint added to `MODEL_V2_INNER_JOINTS`.
- `tests/test_topology.py`:
  - `V2_THE_AXIAL_CHAIN` (new);
  - `V2_STRAIGHTNESS_PER_INCH` with the two spans;
  - `V2_FIT_END_SPEC_SIZES`, the near-tab station;
  - sized nodes, 68 → 69;
  - `MODEL_V2_BODIES` base order;
  - two new tests, pinning the axial chain's values and the bolt's stations.
- `tests/test_topology_projection.py`: sized nodes 68 → 69; library sizes
  25 → 26.
- `tests/test_zone_rules.py`: the 57.750 added to `REAL_CALLOUTS`; one
  `_role` id.
- `docs/DAG_TOPOLOGY.md`: the v2 inventory line (114 interfaces, 157 edges,
  58 branch points, 44 grounded loops), and the arm's paragraph.
- `apps/viewer/tests.js`: the end-stop resolver check, renamed with the hub's
  counts. Its spec was renamed with it (`__20668b8c` → `__3b604b85`), and the
  fast names digest moved (`57f1e6b89596` → `27d976fea5e3`). The base's part
  and joint order also moved.
- `apps/viewer/README.md` and `views/topology.js`: live nodes 190 → 193, 138 →
  139 differing; the same-set aside 28 → 29.

## Test record

- **Default tier, whole, in this worktree, at `91a256b0`:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`.
  5 failed, 3326 passed, 26 skipped, 5 deselected, in 676 s. That is over the
  budget by 1m16s; a ledger row is recorded and the measurement appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - Two failures are the documented worktree reds
    (`test_viewer_js_suite_is_green`, `test_annotate_js_suite_is_green`).
  - Three were pins this change moved, fixed after the run in `94129678`:
    - `test_spec_library`'s per-length count, 8 → 9;
    - two `test_callout_links` checks that counted 212966-006's values. Its
      thirteen links stand, and the three new hub values are named hand
      readings.

    Those two files then gave **104 passed, 1 skipped** (the callout-link
    log, absent in a worktree). The whole tier was not run again.
  - **The 26 skips:**
    - 12 `[real]` propagation and zone-rule checks, which refuse the main
      checkout's projections;
    - 8 contact-suggestion checks (stale for this tree);
    - the callout-link log;
    - one fixture that is not installed;
    - and the rest of the same projection-freshness kind.
- **The 12 propagation and zone-rule skips, re-pointed** at `ax1212/a/data`
  with a scratchpad plugin (`-p repoint_data`):
  `tests/test_body_propagation.py tests/test_zone_rules.py` gave **185 passed,
  0 skipped**.
- **Fast node tiers:**
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/ax1212/a`
    gave **652/652**, with the `[real]` tier armed (it was red on the pins
    before they moved).
  - `node apps/annotate/run_tests.cjs` gave **344/344**. Its `[real]` checks
    read the main checkout's projection, since it takes no `--repo`.
- **Witness**, run once with `--only` on the renamed resolver check and
  `--repo` the scratch root: **1/1 witnessed**, 46 s.
  `tests/test_mutation_witnesses.py` gave 49 passed.
- **Not run here (the review's):** the whole browser tier and the witness gate
  `--changed-since`. No browser suite was changed. Browser checks that read
  v2's counts may move with this model; the blade root's review found one such
  check in `scripts/run_viewer_browser_tests.mjs`. A grep there for the retired
  ids found none.
- **Projections:** the main checkout's are not rebuilt; they stay master's
  until the batch merge.

## Pictures

- The hub shoulder's Preview: ![](shots/the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered/hub_shoulder_node.png)
- The 57.750 with its crop: ![](shots/the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered/edge_57_750.png)
- The blade side's profile edge: ![](shots/the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered/edge_root_race_to_shoulder.png)
- The bolt's stations (tree rows "shank at countersunk tab", "shank at far tab", "shank at inner race"): ![](shots/the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered/bolt_near_tab_node.png)
- The study header, 9 open at each stop: ![](shots/the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered/kinematic_header_tall.png)

## Gotchas

- **Bash heredocs ate `\\` again** (`\\\n` became `\\n`). Edit scripts went
  through the Write tool after that.
- **The authored walk is depth first, and a node's own-part edges sort first.**
  A shared seat node therefore pulls its other part forward in the base's order
  wherever the hub reaches it. Expect `MODEL_V2_BODIES` and the viewer's
  part and joint order pins to move with any new shared node.
- **A test title that states a count is a guard name.** Renaming it moves its
  witness spec's file name and the names digest
  (`guard_enumeration.specFileName` reproduces the name; `--unenrolled` from a
  worktree against the main checkout lists the main checkout's own drift too).

## Found on arrival

Nothing. The worktree was clean at `1aee06c8`. Writes outside it:

- `data/scratch/ax1212/`;
- two proposals in `data/inbox/feature-identity/` (0212, 0213);
- fourteen sign-offs in `data/inbox/model-review/` (0269 to 0282).
