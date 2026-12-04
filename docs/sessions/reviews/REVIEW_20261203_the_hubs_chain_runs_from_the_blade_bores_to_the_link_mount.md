---
type: review
handoff: docs/sessions/active/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
reviewer: agent
date: 2026-12-03
verdict: APPROVE (round 5)
blockers: 0
---

# Review — the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount

Branch `handoff/the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`
(tip `8ac16d30`, eight commits on `integration` `2be2c060`). It fast-forwarded
into `review/…` with no conflict. **Not landed on `integration`.**

## Blocker

**B1. 212966-006 does place F from A. The lesson's headline for Jeff, the
filed issue and the study's narrowed gap all say it doesn't.**

- **Where:** `hub_main_bearing_seat_face_to_tan_link_mount_face` (authored as
  "Open. No callout on 212966-006 places F … from A"); the study's two `stops`
  gap entries ("No callout places the mount's seat face from the hub's datum
  A"); the lesson's first section; and
  `docs/issues/ISSUE_20261203_212966_006_places_the_mounts_seat_and_pilot_from_none_of_its_datums.md`,
  which sends a strategy session to ask the hub's owner for a frame.
- **What the sheet carries.** I read it off renders of the established export
  (`b0c19da5…`):
  - Sheet 2, SECTION A-A: `103.35 ±0.10`. Its lower extension line is the
    plane of the main bearing seat face, datum A. Its upper line is the floor
    of the Ø 132.073 top bearing bore.
  - Sheet 3, DETAIL D: `18.00 ±0.05`, from that floor to the top of the boss.
  - Sheet 3, DETAIL AA: `12.05 ±0.05`, from the top of the boss down to F.
  - The nominals give 103.35 + 18.00 − 12.05 = **109.30**. That is exactly
    what the authored note itself measures on the meshes ("The meshes put F
    109.30 above A").
  - The repo already knew this shape. `WORKSHEET_endstop_vision_baseline.md`
    row 43 maps Jeff's workbook B43, "hub lower bearing flange (a-datum) to
    top bearing flange (0.20)", onto 212966-006's `103.35 ±0.10`. B44 (0.10)
    has the width of `18.00 ±0.05`. v1 carries both as
    `hub_lower_to_top_bearing_flange` and `hub_top_flange_to_top_deck`,
    workbook / untraced.
- **Why it blocks.** The handoff asked for "every dimension and fit between,
  each cited to its sheet", rooted on the datums. This chain is three ±
  dimensions that start at datum A. It should be authored and cited, about
  ±0.20 worst case. A gap claiming no callout exists is the wrong thing to
  hand Jeff "for his eye". Two lesson lines were each true but incomplete:
  "F carries ▱ 0.05 alone" and "the boss on it is 12.05 ±0.05 above it".
  The chain continues past both.
- **Fix (tactical):**
  - Author the three edges: A → top bearing seat face → top of the boss → F.
    That adds two hub nodes. Confirm each extension line on a render yourself,
    and cite sheet, zone and view.
  - Then re-judge `hub_main_bearing_seat_face_to_tan_link_mount_face`: either
    it is replaced by the chain, or it stays open and says why.
  - Re-run the study to see whether its gap entry can now become a study
    reference, or keep it with whatever reason is still true.
  - Correct the lesson's first section and its chain table with a dated
    correction blockquote. Rewrite or withdraw the issue. The radial half (the
    Ø 215.900 boss tied to B by nothing) still looks right to me: the boss
    carries only `⊥ Ø0.05 F`, and the `↗ 0.025 A B` on that sheet is on the
    Ø 132.073 and Ø 214.055 diameters, not on the boss.
  - Check v1's two workbook edges against the new citations, and say in the
    lesson whether they can be traced.

## For the rework to check (not blocking on its own)

- **The preview crop.** `10_hub_outboard_bore.png` shows the preview for
  "blade 1 outboard bearing bore (datum E)", whose size cites sheet 4 B12
  (Ø 106.310). The crop under it, though, is sheet 3 DETAIL D with
  **Ø 215.900** highlighted. The cause might be the crop builder picking a
  region for the new citations, or the "4 older" drawing history. Either way,
  look at what that crop is before shipping a screenshot that pairs one
  callout's text with another's picture.
- **The 3D pane is blank** in shots 10–14. The lesson says so. The DoD's 3D
  shot is `02_bearings_lit.png`, and it does show both supports lit.

## What I verified

- **Check 1 (provenance).**
  - Re-hashed both exports. `212966-006-A.pdf` is `b0c19da5…` in both
    drawing-checker's inbox and tolstack's. `215198-A.pdf` is `7b35fde1…`.
  - `runs` is exactly the set of `data/runs.jsonl` rows that carry each sha:
    three runs for 212966-006 and one for 215198.
  - Every new bbox on sheets 3, 4 and 6 checked against the text layer.
    Ø 215.900 0.000/-0.050 ⊥Ø0.05 F; Ø 202.140 ±0.015 ⌭0.02 ⊥Ø0.015 A, B;
    Ø 92.030 0.000/-0.022 ⌖Ø0.10Ⓛ A B C, D, 5X INDIVIDUALLY; Ø 106.310
    0.000/-0.025, same frame, E; Ø 5.50 ±0.10 ⌖Ø0.10Ⓜ A B C. All match.
  - Datum A (▱ 0.015) and F (▱ 0.05, 12.05 ±0.05) confirmed on the sheet 3
    render.
  - The ruled zero on `blade_root_inboard_race_on_outer_raceway` quotes forge
    note `20261202T173820_lb9fv7` verbatim.
  - Every bearing value that is not cited is a `size_gap` or an open edge, and
    each names its missing sheet. Nothing is invented.
  - Export paths name drawing-checker's inbox. That is house practice in v2:
    10 of the v2 file's 212966-006 citations already did so before this
    branch. Not a finding here.
- **Check 2 (signs).** No new path terms. Each ⌖ Ø0.10 is split into two
  ±0.05 components, from A along the hub's axis and from B across it, the way
  215198's attachment bore already is. That is a sound reading of a
  cylindrical zone. Stated zone only, no Ⓛ/Ⓜ bonus, and the notes say so.
- **Checks 3–7.** No stack and no lmc/mmc. Every new dimension has
  `min ≤ nominal ≤ max`. The study's numbers are unchanged per the lesson. No
  cotter or castellated hardware. Ratio: 10 new `traced` values (on 212966-006,
  4 sizes and 5 datum-placement edges; plus 215198's pilot bore size), 1
  `ruled`, 0 `untraced` values. The rest are explicit gaps.
- **Proposals.**
  - 17 events, 0182–0198, all `verdict: proposed`, `recorded_by` this
    handoff, 15 high and 2 medium, matching the lesson. No other event was
    written.
  - The `propose_bindings.py` change (`Context.part_meshes`) mirrors the frames
    builder's `declared_occurrence` rule. It carries a test with both arms: a
    sibling-occurrence mesh is refused, and the variant is accepted.
- **Scope fences.** `tolerance_stack/` and `apps/` are untouched.
- **Risky subset, pre-merge, in this worktree.** `pytest -q` over
  `test_tolerance_stack test_topology test_topology_projection
  test_viewer_projection test_propose_bindings test_model_view test_kinematic
  test_topology_map test_feature_identity test_part_mesh_aliases
  test_architecture_inventory test_provenance test_thermal_exception_list
  test_claims_registry`: **805 passed in 142 s.** Not run: the full suite,
  browser and witness tiers, and viewer `[real]`. A REQUEST CHANGES lands
  nothing, so no post-merge run is owed.
- **Tactical's recorded run.** Default tier in the worktree: 2 failed (the two
  JS wrappers, `[real]` skipped on stale projections), 3104 passed, 633 s.
  Recorded on the ledger, and over budget, appended to the open budget issue.
  The `[real]` propagation checks were run against a scratch root. The record
  is consistent with the diff.

## Note for the next reviewer

The tactical's scratch root at `data/scratch/hub1203` was built at `ecf5256d`.
The rework changes the topology, so it will need a rebuild.

## Re-run 2026-12-03 (round 2)

Round 1 was REQUEST CHANGES with 1 blocker (B1: the A-to-F chain was called
missing). B1's substance is closed: the round-2 commits (`8c5a1586` ..
`82cd9964`) author and cite all three dimensions. I re-checked each bbox
against the text layer, and the round-1 renders still apply. They also
narrow the study's gap honestly, rewrite the issue to its radial half, and
correct the lesson with dated blockquotes. The branch merged into
`review/…` with no conflict. **Not landed on `integration`.**

### Blocker

**B2. The third edge's orientation folds A to F as 133.40, not 109.30.**

- **Where:** `hub_top_deck_to_tan_link_mount_seat` in
  `docs/topologies/topology_vpa_end_stop_v2.json`.
- **What:** signs are read off orientation (`docs/DAG_TOPOLOGY.md`: an edge
  crossed `from` → `to` enters `+1`; "an edge that subtracts is an edge
  oriented the other way"). The edge runs `hub_top_deck` →
  `tan_link_mount_hub_face`, nominal +12.05. But DETAIL AA's 12.05 runs from
  the top of the boss *down* to F (mesh: z 67.00 → 54.95). The first two
  edges run up from A (z −54.35 → 49.00 → 67.00).
- **The fold.** I folded a scratch study over the merged topology with
  `summarize()`: from `hub_main_bearing_seat_face` to
  `tan_link_mount_hub_face`, selecting the three edges. Every sign comes out
  `+1`, and the result is **nominal 133.40** (133.2 to 133.6). The sheet and
  the mesh say 109.30.
- **Why it slipped through:**
  - The v2 study isn't foldable yet, so nothing has folded this chain.
  - The round-2 tests only pin which *set* each edge id is in.
  - The edge reuses v1's id and ends. In v1 the mount stands on top of the
    deck, so that orientation was right there. Here F is below it.
- **Fix (tactical):**
  - Orient the edge F → top of the boss (`from: tan_link_mount_hub_face`,
    `to: hub_top_deck`), and rename it to match. Since it now differs from
    v1's in meaning, give it a new id.
  - Add a test that folds A → F and pins nominal 109.30 and worst case
    109.10 to 109.50. Put the source comment on it (212966-006 sh 2 D4
    103.35 ±0.10, sh 3 G12 18.00 ±0.05, sh 3 G5 12.05 ±0.05). That test is
    what would have caught this.

### Should-fix (bundle with B2)

- **`ISSUE_20261203_v1s_three_hub_workbook_edges_can_cite_212966_006.md`
  says v1's B45 is the 12.05.** `WORKSHEET_endstop_vision_baseline.md` row 45
  reads "hub top deck to tan link mount (0.10)" and calls it a span across
  two parts, with the mount's half on 215175-001. The 12.05 is a hub-only
  dimension. Matching widths (0.10 and ±0.05) is not identity. Either argue
  the identification from the sheets, or drop B45 from the issue and keep
  B43 and B44. Also say in the issue that tracing them would make v1's
  nominals non-zero, and which direction each one runs.

### Checked this round

- **New citations.** Every bbox matches the text layer:
  - 103.35 ±0.10, sheet 2 [1136.6, 735.2];
  - 18.00 ±0.05, sheet 3 [83.7, 226.0];
  - 12.05 ±0.05, sheet 3 [1087.3, 281.3].
  The views and the extension-line reading agree with my round-1 renders.
  The export hash and runs are unchanged. `min ≤ nominal ≤ max` holds on all
  three.
- **Proposals 0199 and 0200**, both `proposed`, high, recorded by this
  handoff.
- **The preview crop** is now explained (the part's first crop, shown under
  every node) and filed as an issue. Fine.
- **Risky subset**, the same 14 files as round 1. Not re-run this round: the
  blocker is arithmetic no test covers. The tactical's round-2 default tier
  is recorded: 2 failed (the JS wrappers' `[real]` skips, same as round 1),
  3116 passed, 724 s, recorded on the ledger as over budget.

## Re-run 2026-12-04 (round 3)

Round 2 was REQUEST CHANGES with 1 blocker (B2, the 12.05 edge's
orientation). B2 is closed by `027358c9`:

- the edge is now `hub_tan_link_mount_seat_to_top_deck`, from F up to the top
  of the boss, with a new id;
- `test_v2_hub_folds_datum_a_to_the_mount_seat_as_the_sheet_and_the_mesh_measure_it`
  folds A → F with signs `[1, 1, -1]` and pins nominal 109.30 and worst case
  109.10 to 109.50, with the three callouts cited in its docstring;
- the should-fix is done too: B45 is dropped from the tracing issue, which now
  states the reason.

The branch merged into `review/…` with no conflict at `6ca52e67`. **Not landed
on `integration`.**

### Blocker

**B3. The model change reddens two viewer `[real]` checks that no tier run on
this branch has armed.**

- **Why no run caught it.** Every round's lesson recorded `node
  apps/viewer/run_tests.cjs` as "523/523, its `[real]` tier skipped (no
  projection in a worktree)". A record whose tier was disarmed voids the
  benefit of the doubt (the canonical "Test cadence"). The DoD asks for the
  two fast tiers green, and a skipped tier is not a green one.
- **How I armed it.** I built a scratch root from the merged tree
  (`data/scratch/rv_hub1203`: every builder, contacts included, with
  `--allow-older-tree`). Two stamps came out dirty from an uncommitted issue
  edit of mine, so I committed it and rebuilt those two. Through `--repo` the
  tier then reads **620/624**:
  1. `[real] on the end-stop model the resolver's own and touching sets are
     these ids…` (`apps/viewer/tests.js:15696`). The pin is the hub at its
     integration size. Live adds 14 `own` ids (the six new hub features and
     the eight new hub dimensions) and 6 `touching` ids (the two bearing
     parts' outside features, both shrink-fit interfaces, and the two
     bearing+hub joints). It is purely additive and **this work's**: on
     integration the hub had exactly the four features the pin names.
  2. `[real] every live dot answers the SAME on hover and on click…`. The
     check reads `apps/viewer/README.md:254`, "130 of the 180 live nodes
     answering differently". Live is 138. That is **this work's** new nodes.
  3. and 4. `fixtures.js` and `topology_fixtures.js` drift (`size`,
     `size_crop_key`, `size_gap`, `by_topology_node`). Integration already
     had 41 sized nodes. Already filed on integration as
     `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`
     and `…_node_size_keys_the_size_handoff_added.md`. **Not this work's**,
     and the rework should leave them.
- **Fix (tactical):**
  - Add the 20 ids above to the pin at `apps/viewer/tests.js:15696`, and
    update its description's counts ("the hub's four features and three
    dimensions own, its four interfaces…").
  - Update `apps/viewer/README.md:254` to the live figures: both numbers of
    "N of the M", read off the check's own failure.
  - Then run `node apps/viewer/run_tests.cjs --repo <a root built from your
    tip>` and expect exactly reds 3 and 4.
  - Both files are under `apps/`, which the handoff fenced off. They are a
    test's expected values and a counted sentence, both following the model
    this handoff changes, not app code. Say so in the lesson so the fence's
    owner can see why it was crossed.

### Checked this round

- **Risky subset** (the same 14 files): **806 passed** in 152 s.
- **Post-merge default tier**, in the review worktree at `6ca52e67`, run
  serially (no xdist in the venv): **2 failed, 3117 passed, 20 skipped, 4
  deselected in 679 s.** The 2 failures are the JS wrappers refusing a
  worktree with no projection. The 20 skips are `[real]` checks on the main
  checkout's stale projections, plus `test_fit_bound_features.py:433`. This
  repo's conftest prints no `concurrent pytest processes` or
  `full-suite lock` line. Ledger: OVER BUDGET by 1m19s, appended to the open
  budget issue.
- **`[real]` propagation**, `test_body_propagation.py` and
  `test_zone_rules.py`, re-pointed at the scratch root by a scratchpad plugin:
  **129 passed**, no skips.
- **Annotate fast tier**: 333/333. Its two `[real]` checks skip on the main
  checkout's projection, and that runner has no `--repo` flag. Named here, not
  counted as run.
- **Not run:** the whole browser tier and the witness gate. Both belong to the
  merge, which is not happening this round.
- **Main checkout:** `git status` is clean and was not written. The scratch
  root is left in place for round 4, with `venv-win` and `node_modules`
  junctioned (remove them with `cmd /c rmdir` before any `rm -rf`).

## Re-run 2026-12-04 (round 4)

Round 3 was REQUEST CHANGES with 1 blocker (B3, two viewer `[real]` pins).
B3 is closed by `e169f6c4` and `6aa369aa`:

- the resolver pin carries the 20 ids;
- the README and the `topology.js` comment read 138 of 190;
- the renamed guard's witness spec moved with its title, and the
  `DECLARED_GUARDS` names digest moved with it. `--unenrolled` does not list
  it, and exactly one spec file carries it.

The armed viewer tier is now **622/624**, the two fixture-drift reds already
filed on integration.

The merge had one conflict, in
`docs/issues/ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
Both sides had appended a measurement. I kept both, in date order, and
grepped for markers: none. Merged at `45f2fe75`. **Not landed on
`integration`.**

### Blocker

**B4. The new model reddens four browser suites, which no round has run.**

- **How measured.**
  - The whole browser tier on the merged tree (`--repo` on
    `data/scratch/rv_hub1203`): **47/52 suites**, 3624 s. The runner recorded
    its own ledger row at `45f2fe75`, with `moved_to c95abce3` (my
    budget-issue commit, docs only).
  - Each red suite re-run alone on the merge: one was a flake (below), four
    were red again.
  - A baseline, each of those four `--only` from a detached worktree at
    integration `2be2c060` (`tolstack-worktrees/hb_base`), against a root
    built from that tree (`data/scratch/rv_hub1203_base`, every builder):

| suite | integration | merged | caused by this work |
|---|---|---|---|
| the model drawn alone (the end-stop model's parts only, …) | 25/25 | 20/25 | **5 reds** |
| the map (the counts on both models, …) | 32/32 | 30/32 | **2 reds** |
| the right-click menus (a row's, a face's, …) | 11/12 | 6/12 | **5 reds**; "a feature with one suggestion and nothing bound offers Bind the suggested faces…" was already red on integration |
| the tree holds still (open, close, select, …) | 3/5 | 1/2, stopped | **1 red, and the suite dies on it**; integration's two reds there are other sub-checks |
| annotate rail holds still (…) | — | 8/9 in the whole tier, **9/9 alone** | no: a flake |

- **What the failures say:**
  - **"the model drawn alone"**: `P2: parts of the model's bodies not posed
    with their body: base/blade_outboard_bearing_kp52bfs428,
    base/blade_inboard_bearing_outer_race_212475_003`. The two bearing parts
    are drawn by the hub assembly's one mesh (`shared [[hub, kp52bfs428,
    212475_003], 1]`) and declare no occurrence, so the pose rule finds no
    placement of their own. The same three-parts-one-mesh sharing is the
    likely cause of the four hover and select sub-checks after it ("…lights
    the same thing on all four surfaces…", "a part selected…", "a body
    selected…", "a real mouse down and up on a body's district border…").
    Each reads every part's mesh at its resting look.
  - **"the map"**: the layout reports a defect, "interfaces
    hub_blade1_root_bearing_bore and pitch_arm_clocking_fastener_clearance
    cross". That is from the new bearing boxes at `[1, 8]` and `[1, 9]` in
    `map_vpa_end_stop_v2.json`. The second red, "ROW NOT CLICKED: …
    hub@hub_spindle_bore_axis — the row was not on the page for 15000ms",
    comes from the hub's tree now holding ten features.
  - **"the right-click menus"**: the scene menu, opened with a form, offers
    the tangential link mount's faces. The probe picks its feature off the
    live model, and that pick moved with the hub's new features. The five
    reds cascade from there: the row menu, Add/Take out, Bind to, both
    Unbinds.
  - **"the tree holds still"**: `waiting for
    locator('#navtree div.navtree__row[data-nav-kind="feature"][data-nav-id="undefined"]')`.
    The probe chose its feature by a rule that now returns nothing on the
    live model.
- **Fix (tactical):**
  - First decide the bearing parts' pose: give them the occurrence the hub
    assembly's mesh has at blade 1, or whatever the pose rule reads. This is a
    model fix in scope, not app code.
  - Re-place the two map boxes, scoring with `tests/debug_map_arrangement.mjs`
    as the layout file's provenance describes, so no route crosses.
  - Then run each of the four suites `--only` on a root built from the tip,
    pairing each against integration's count above.
  - Where a probe's own feature choice is what broke (the right-click menus,
    the tree holds still), fix the probe's choice in
    `scripts/run_viewer_browser_tests.mjs`. Say why in the lesson, as round 3
    did for `apps/`. Do not touch integration's three reds.

### Checked this round

- **Pre-merge subset:**
  - `test_mutation_witnesses test_topology test_model_view
    test_architecture_inventory test_viewer_readme_doc_facts
    test_js_python_vocabulary test_viewer_deep_link_contract
    test_claims_registry`: **333 passed**;
  - annotate fast tier: 333/333;
  - viewer fast tier armed: 622/624, as above.
- **Post-merge default tier**, review worktree, `45f2fe75`: **2 failed, 3117
  passed, 20 skipped, 4 deselected in 643 s.** The 2 are the JS wrappers in a
  worktree. Ledger: OVER BUDGET by 0m43s, appended to the budget issue.
- **Not run:** the witness gate. It belongs to the merge, which waits on B4.
- **Left for round 5.** The baseline worktree `tolstack-worktrees/hb_base`
  (detached at `2be2c060`, `node_modules` junctioned) and its root
  `data/scratch/rv_hub1203_base`. Reuse them while integration stays at
  `2be2c060`. Then remove the junction with `cmd /c rmdir` and run `git
  worktree remove`. The merge root `data/scratch/rv_hub1203` also stays.

## Re-run 2026-12-04 (round 5)

Handoff tip `b59fe8ff9c`, merged into the review branch at `fb81fb99`. The
only conflict was the budget issue, where both sides had appended a
measurement; I kept both. Integration was still `2be2c060`, so round 4's
baseline root stands. The merge root `data/scratch/rv_hub1203` was cleared
and rebuilt from `fb81fb99` with every builder; no stamp is `dirty`.

**Verdict: APPROVE.** B4 is closed.

### B4, the four browser suites

| suite | integration (round 4 baseline) | merged, round 4 | merged, round 5 (whole tier) |
|---|---|---|---|
| the model drawn alone | 25/25 | 20/25 | **25/25** |
| the map | 32/32 | 30/32 | **32/32** (see below) |
| the right-click menus | 11/12 | 6/12 | **11/12**, integration's own red |
| the tree holds still | 3/5 | 1/2, stopped | **5/5** (see below) |

What closed each:

- **The bearings are posed.** Each bearing part now declares the hub
  assembly mesh's one occurrence (`217755-001/prd-e-03478612.1/214373-001.1`),
  the only place that mesh is drawn. The part notes say the extraction
  records no finer instance, which is true of what's in hand. "P2" reads `-`.
- **The map has no crossing.** The clocking bolts moved to `[6, 10]`, an
  eleventh row, after two scored searches. The arrangement and provenance
  text say so. I looked at `20_map_round5.png`: no route crosses, and the
  drawing is one row taller.
- **The probes read the hub off the model.** The hub's tree-row count, its
  touching grid rows and one overlay per mesh (not per part) are now derived
  from the model, not counted at integration's hub. All three are what the
  checks meant. The overlay change is correct because the hub and its two
  bearings are three parts on one mesh.
- **The pointer probes press where the row has settled.** The right-click
  menus and the tree holds still now move the pointer first, read the row
  again and press only once it holds. The checks measure the press, so this
  is honest for what they check. The row moving on arrival is a product
  behaviour under `apps/`, and it is filed
  (`ISSUE_20261204_the_tree_moves_its_rows_when_the_pointer_arrives_over_it`,
  med). It is off this handoff's task and app code is untouched, so filing it
  is right.

### For the record (not blocking)

- **The tree suite's 5/5 is the probe, not a fix.** Integration's two reds in
  that suite pass with the new `pointAt`. Both were reading a row before the
  pointer's arrival moved it. So the browser tier no longer sees a row that
  moves on arrival; I appended that to the issue.
- **The map flaked once.** It went 27/32 in the witness gate's clean run
  ("ROW NOT HOVERED: the hub's part row"; the piston head's row "not on the
  page for 15000ms"). It was 32/32 in the whole tier and twice more `--only`,
  and 32/32 again in the entry's `--only` re-check. Also appended to the
  issue, since rows missing for seconds may be the same redraw.
- **The scene pane flaked.** "The scene pane reads over HTTP" was 9/10 in the
  whole tier, then 10/10 alone. This round touched nothing it reads, and it
  was 10/10 in round 4.

### Checked this round

- **Default tier**, review worktree, `fb81fb99`: **2 failed, 3117 passed, 20
  skipped, 4 deselected in 613 s.** The 2 are the JS wrappers in a worktree.
  Ledger: OVER BUDGET by 0m13s.
- **Viewer fast tier**, armed on the root: 622/624. The 2 reds are the
  fixture drift integration already has. **Annotate fast tier:** 333/333.
- **`[real]` propagation and topology checks** (`test_body_propagation`,
  `test_zone_rules`, `test_topology`, `test_model_view`,
  `test_propose_bindings`), re-pointed at the root: **374 passed**, 0 skipped.
- **Whole browser tier** on the root: **50/52 suites, 990 checks, 3422 s**.
  The runner recorded its own ledger row at `fb81fb99`. The 2 reds are the
  right-click menus (integration's own sub-check) and the scene pane (the
  flake above).
- **Witness gate**, `--changed-since integration --budget-min 10 --repo
  <root>`: 9 of 1061 entries reachable, 4 reached, 5 left to the sweep
  (budget).
  - `…a-body-selected-lights-every-part…__e7b05d6d` was witnessed.
  - `…a-part-s-name-clicked-on-the-map…__270bda45` was red before its
    mutation (the map flake). Re-checked `--only`, its clean run was green
    and it is **WITNESSED**.
  - The two fast entries (`48dab2dd`, `a8fb2a90`) were red before their
    mutations. That is the armed fast tier's two fixture-drift reds, already
    documented as blocking every fast `[real]` witness
    (`ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes`).
    This is not this work's doing.
  - Every reached entry that could be proved was witnessed.
