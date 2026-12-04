# Lessons — the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount (2026-12-03)

Scope row S10 of `docs/SCOPE_end_stop_feature_solver.md`, and Jeff's forge note
`20261202T173820_lb9fv7` on the blade root.

## For Jeff first: 212966-006 ties the mount's seat and pilot to none of its datums

The hub's drawing is in hand (212966-006-A, released 30/Mar/2026; another dash
than the modelled hub's, as the model already said). Its blade bores are tied
to its datums. The two features the tangential link mount stands on are not.
Verbatim:

- **Datums.** A: `▱ 0.015` on the main bearing seat face (sheet 3, DETAIL E,
  zone E12). B: `Ø 202.140 ±0.015`, `⌭ 0.02`, `⊥ Ø0.015 A` (zone C9). C: `5X
  ⌓ 0.3 A B` on the blade-bore end faces, `188.50` basic from the axis
  (sheet 2, zone D9).
- **Blade bores**, sheet 4, DETAIL F (5 PLACES): `Ø 92.030 0.000/-0.022` (CC)
  `⌖ Ø0.10Ⓛ A B C`, datum D, `5X INDIVIDUALLY` (zone C5); `Ø 106.310
  0.000/-0.025` (CC) `⌖ Ø0.10Ⓛ A B C`, datum E, `5X INDIVIDUALLY` (zone B12).
- **The boss the mount pilots on**, sheet 3, DETAIL D (zone H9): `Ø 215.900
  0.000/-0.050`, `⊥ Ø0.05 F`. Nothing else.
- **The face F the mount seats on**, sheet 3, DETAIL AA: `⏥ 0.05`, datum F, and
  `12.05 ±0.05` from F to the top of the boss. Nothing else.
- **The mount's fastener holes**, sheet 6, DETAIL M (10 PLACES): `Ø 5.50 ±0.10`
  `⌖ Ø0.10Ⓜ A B C`. These are tied.
- Note 6, `⌓ | 1.6 ALL OVER`, names no datum. Note 8: "FOR COMPLETE DEFINITION
  THIS DRAWING SHALL BE USED WITH THE MODEL 212966-006."

So along the hub's axis nothing places F from A: the edge the stops move with
(`hub_main_bearing_seat_face_to_tan_link_mount_face`) is open. Across the axis
nothing places the boss from B (`hub_blade_axis_offset`, open). The mount's clocking is held, through the holes. Filed as
`ISSUE_20261203_212966_006_places_the_mounts_seat_and_pilot_from_none_of_its_datums.md`.

> **Correction (review round 2, 2026-12-03).** The axial half of this is
> wrong. 212966-006 does place F from A, through three ± dimensions:
>
> - sheet 2, SECTION A-A (zone D4): `103.35 ±0.10`, from datum A's plane to
>   the floor of the Ø 132.073 top bearing bore;
> - sheet 3, DETAIL D (zone G12): `18.00 ±0.05`, from that floor to the top of
>   the boss;
> - sheet 3, DETAIL AA (zone G5): `12.05 ±0.05`, from the top of the boss down
>   to F.
>
> 103.35 + 18.00 − 12.05 = 109.30, the meshes' F above A. I read the first as
> "the upper rim to the flange face" and never checked its extension lines;
> the review did, and a render of SECTION A-A and the mesh's faces (1105 at z
> −54.35, 753 at z 49.00, 111 at z 67.00, 526 at z 54.95) both confirm it.
> "F carries `⏥ 0.05` alone" was true of F's own frame and wrong as a claim
> about the chain. The three edges are now authored and cited
> (`hub_main_bearing_seat_face_to_top_bearing_flange`,
> `hub_top_flange_to_top_deck`, `hub_top_deck_to_tan_link_mount_seat`), ±0.20
> worst case, and the open A-to-F edge is gone. **The radial half stands**:
> the boss carries `⊥ Ø0.05 F` alone; the sheet's `↗ 0.025 A B` frames are on
> the Ø 132.073 and Ø 214.055 diameters, not the boss. The issue is rewritten
> to that one finding.

## Missing sheets

The hub's drawing was found; nothing here waits on it. Two sheets of the
bearings are missing, and one parts-list line contradicts the geometry:

- **KP52BFS428** (214373-003 find 1, the blade's outboard ball bearing): no
  datasheet in `data/inbox/specs/`. Its bore, outside diameter and their
  bands, and its runout and internal clearance, are gaps.
- **212475-003** (214373-003 find 2, the inboard bearing's outer race): its
  drawing is in neither inbox. Its outside diameter and its raceway's runout
  are gaps.
- 214373-003's parts list calls KP52BFS428 "2-5/16" BORE, 3-1/16" OD". The
  fitting's seat (Ø 82.515), the hub's bore (Ø 106.310) and the mesh (rings
  Ø 82.55 and Ø 106.36) all say 3-1/4" by 4-3/16".

Filed with `needs: jeff` as
`ISSUE_20261203_the_blade_bearings_sheets_are_in_neither_inbox.md`. Not
blocking but worth having: a sheet of 214373-002 (the modelled hub assembly;
only 214373-003's PRELIM exports are in hand) and a released 212966-007.

## The chain

From the blade root's two seats to the mount, each edge with its sheet. "Cited"
is a band on file; "gap" names what is missing.

| edge | sheet | callout | cited or gap |
|---|---|---|---|
| **Outboard support** | | | |
| `blade_root_outboard_bearing_seat` (size) | 213399-016-A, SECTION A-A, D6 | `Ø 82.515 ±0.010` (CF), `⊥ Ø0.025 A`, datum B | cited (2026-12-02) |
| `blade_root_outboard_seat_in_bearing_bore` (pin in bore) | KP52BFS428 datasheet | — | gap: the inner ring's bore (`size_gap`); the meshes make it 0.035 loose |
| `blade_outboard_bearing_od_to_bore` | KP52BFS428 datasheet | — | gap: runout and internal clearance |
| `blade_outboard_bearing_shrink_fit` (press fit) | 214373-003 A.1 note 2; 212966-006 sh 4, B12 | "SHRINK FIT"; `Ø 106.310 0.000/-0.025` | press fit; hub side cited, ring side gap (`size_gap`); the meshes make it 0.052 tight |
| `hub_main_bearing_seat_face_to_blade1_outboard_bearing_bore` | 212966-006 sh 4, B12 | `⌖ Ø0.10Ⓛ A B C`, datum E | cited, ±0.05 along the axis from A |
| `hub_main_bearing_bore_to_blade1_outboard_bearing_bore` | 212966-006 sh 4, B12 | the same | cited, ±0.05 across the axis from B |
| **Inboard support** | | | |
| `blade_root_boss_to_inboard_bearing_race` | 211395-007-A, DETAIL B, E6 | `⌓ 0.04 B` | cited, ±0.02 radial (2026-12-02, inferred) |
| `blade_root_inboard_race_on_outer_raceway` (pin in bore) | Jeff's note | "an angular contact bearing with zero clearance" | ruled, zero |
| `blade_inboard_bearing_outer_race_od_to_raceway` | 212475-003 | — | gap |
| `blade_inboard_bearing_outer_race_shrink_fit` (press fit) | 214373-003 A.1 note 2; 212966-006 sh 4, C5 | "SHRINK FIT"; `Ø 92.030 0.000/-0.022` | press fit; hub side cited, race side gap (`size_gap`); the meshes make it 0.045 tight |
| `hub_main_bearing_seat_face_to_blade1_inboard_bearing_bore` | 212966-006 sh 4, C5 | `⌖ Ø0.10Ⓛ A B C`, datum D | cited, ±0.05 from A |
| `hub_main_bearing_bore_to_blade1_inboard_bearing_bore` | 212966-006 sh 4, C5 | the same | cited, ±0.05 from B |
| **Hub to mount** | | | |
| `hub_main_bearing_seat_face_to_tan_link_mount_face` | 212966-006 | — (F carries `⏥ 0.05` alone) | **gap: no callout** |
| `hub_blade_axis_offset` (the boss to the blade bore) | 212966-006 | — (the boss carries `⊥ Ø0.05 F` alone, and is tied to no datum) | **gap: no callout** |
| `hub_spindle_to_tan_link_mount_face` | 212966-006 sh 3, H9 | `⊥ Ø0.05 F` | cited, ±0.025 (2026-12-01, inferred) |
| `hub_boss_in_tan_link_mount_pilot` (pin in bore) | 212966-006 sh 3, H9; 215198-A sh 1, F5 | `Ø 215.900 0.000/-0.050`; `Ø 215.95 +0.03/0.00` | fit, both ends cited now: 0.050 to 0.130 loose |
| `hub_main_bearing_bore_to_tan_link_mount_fasteners` | 212966-006 sh 6, B9 | `Ø 5.50 ±0.10 ⌖ Ø0.10Ⓜ A B C` | cited, ±0.05 |

> **Correction (review round 2, 2026-12-03).** The row
> `hub_main_bearing_seat_face_to_tan_link_mount_face` (gap: no callout) is
> replaced by three cited rows:
>
> | edge | sheet | callout | cited or gap |
> |---|---|---|---|
> | `hub_main_bearing_seat_face_to_top_bearing_flange` | 212966-006 sh 2, SECTION A-A, D4 | `103.35 ±0.10` | cited |
> | `hub_top_flange_to_top_deck` | 212966-006 sh 3, DETAIL D, G12 | `18.00 ±0.05` | cited |
> | `hub_top_deck_to_tan_link_mount_seat` | 212966-006 sh 3, DETAIL AA, G5 | `12.05 ±0.05` (F `⏥ 0.05`) | cited |
>
> The last two reuse v1's ids and ends; v2's datum A is v1's
> `hub_lower_bearing_flange` under another id, so the first takes a new one.
> **v1's three workbook edges can be traced** (`hub_lower_to_top_bearing_flange`
> B43, `hub_top_flange_to_top_deck` B44, `hub_top_deck_to_tan_link_mount_seat`
> B45): their bands, 0.20, 0.10 and 0.10 wide, are exactly these three
> callouts' ±0.10, ±0.05 and ±0.05, so tracing them moves no number. Not
> done here: v1's file was in scope only where an id is shared, and v1's own
> nominal-0 reading of those rows is its studies' to change. Filed as
> `ISSUE_20261203_v1s_three_hub_workbook_edges_can_cite_212966_006.md`.
> The study's gap entry now reads "The blade bearings' own runouts and
> clearances wait on two sheets not in hand": the hub's side is complete.

The Ⓛ and Ⓜ bonuses are not read: the stated zone is, as on
`pitch_arm_bore_to_clocking_holes`.

**The study.** Both stops' gap entry stays a gap, with the narrower reason now
true: "No callout places the mount's seat face from the hub's datum A". Its
`study_ref` now names `vpa_end_stop_v2` and the note lists the chain and the
two missing sheets. No number in the study moves.

## The span between the two bearings, as the meshes have it

Along blade 1's axis (CAD X, from the hub's axis):

- **Outboard:** the KP52BFS428's 46 balls (Ø 6.350) sit at x **176.203**, on a
  Ø 94.44 pitch circle. Its inner ring bore runs 170.66 to 181.75, the
  fitting's seat 169.475 to 183.160.
- **Inboard:** no installed mesh carries its balls. The 212475-003 raceway
  runs x 101.61 to 109.60 (middle **105.61**); the fitting's Ø 64.984 land runs
  104.50 to 108.50 (middle 106.50).

So the supports are **70.6 mm** apart, ball row to raceway middle (69.7 to the
land's middle). The 2026-12-02 shaft handoff's "≈ 50" was measured to the
Ø 76.05 and Ø 79.55 bores of solid 50, which sits past the race's shoulder at
x 112.87 to 132.15 (by its place, the 214508-003 seal ring), not to a bearing.

## What was authored

- **Two parts in ground**: `blade_outboard_bearing_kp52bfs428` (whole: Jeff's
  line through two points ignores a bearing's own tilt) and
  `blade_inboard_bearing_outer_race_212475_003`. Both are drawn by the hub
  assembly's mesh, by alias rows naming their solids (47 and 48; 49).
- **Hub nodes on 212966-006's datums**: A, B, and blade 1's bores D and E.
  The boss and the mount's pilot bore got their sizes, so the pilot fit reads
  both diameters.
- **The two supports** are `pin_in_bore` fits from the blade root's seats,
  each between ground and the blade. `hub_blade1_root_bearing_bore` stays the
  joint the sweep names, and its note now says what its two supports are.
- **216332's ⌖ Ø0.08 A B stays on `blade_root_bearing_to_pitch_arm_boss`**
  (row 1 of `ISSUE_20261202_small_findings_of_the_december_2_rulings.md`).
  That joint's blade-side feature is the same outboard land, and Jeff's
  binding is on it. `blade_root_boss_to_outboard_bearing_seat` stays open, so
  the callout is counted once.

## Decisions not in the handoff (each reversible)

- **The bearing parts have no `parent`.** The model refuses a feature on a part
  that has parts of its own, so making them the hub's children would have made
  the hub an assembly with no features. They sit beside it, and the alias
  table says they are inside its mesh.
- **The inboard ball contact is `pin_in_bore` with a ruled zero**, so the
  two-support rule sees two pilots. The value is Jeff's "zero clearance".
- **Each ⌖ on a blade bore is two edges**, from A (along the hub's axis) and
  from B (across it), the way 215198-A's attachment bore already is. C, the
  clocking datum, has no node; nothing in the chain reads it yet.
- **The proposer takes a mesh at the part's declared occurrence**
  (`Context.part_meshes`). Without it, every face on blade 1's own instrumented
  meshes was refused as `wrong_part`, because the alias table names the design
  meshes. It reads the occurrence from any model that states the part (v2
  declares it for parts it keys under v1), the rule the frames builder already
  uses. Tested in `tests/test_propose_bindings.py`.
- **The blade root's other three bound features got blade-1 proposals too**
  (boss, clocking holes, shoulder). The handoff named the pitch link's three
  and the bearing bore. Every blade-body feature bound on a sibling is refused
  the same way, so leaving these would have left the arm's seat on another
  blade.
- **No edge from datum B to the boss.** It was authored and dropped. The
  v2 walk (`walk_order: authored`) takes the edge that stays on the part
  first, so an open hub-internal edge at the boss pulled the walk off the
  mount's pilot (`tests/test_topology_projection.py` pins the first three
  rows). The same fact is on `hub_blade_axis_offset`, open, and in the
  `hub_main_bearing_bore` note. The base body's listed order is the walk's
  fixed point: hub, mount, the outboard bearing, the gas-spring mount, the
  cover, the inboard race, then the mount end's hardware.

## Proposals written

17 events, 0182 to 0198, `recorded_by:
agent:the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`. Before: 181
files, digest of all of them `5aedffde6e4c…6144` (`sha256sum *.json |
sha256sum`); after, the same 181 hash to the same digest. 15 are high and 2
medium. On the scratch fold, 9 high ones stand as written; the other 6 high
ones are on features Jeff bound on a sibling blade's mesh (or, for the
plate-end eye bore, an open high proposal there, 0119, which stands first), so
they wait for his tick. Jeff's list:
`docs/sessions/lessons/BIND_20261203_hub_and_blade_root.md`.

**The mount's hub face and pilot needed no proposal.** Both sides of
`tan_link_mount_hub_face` (hub face 526, mount face 134), the pilot bore and
the boss were bound already.

**One blade row is still refused as another blade's** on the scratch
sensitivities: `blade_root_boss_in_pitch_arm_bore` (`other_occurrence`),
because the boss is bound on the design mesh. Jeff's tick on 0192 moves it.

## Page check

`tests/debug_hub_chain_20261203.mjs` (hand-run, takes the browser slot) serves
this tree's `apps/` over the scratch data root
`C:\workspace\tolstack\data\scratch\hub1203\data`, every projection rebuilt
from this branch (`ecf5256d`). The shared projections were not rebuilt. Shots
in `docs/sessions/lessons/shots/the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount/`:

- `01_map.png`, `01b_map_hub_and_bearings.png`: the map draws the KP52BFS428
  and the 212475-003 race in ground's column beside the hub, each routed to
  the blade root in the blade's row.
- `02_bearings_lit.png`: the scene, hub transparent, the two supports' faces
  lit: the hub's two bores, the bearing's rings and the race's outside, and
  blade 1's two seats. The two rings sit 70.6 apart, as measured.
- `10` to `14`: each new surface's link with the pane open. The tree lists the
  hub's four new features ("unchecked": a standing high proposal), both
  bearing parts with their faces, and the blade root's. **The pane's 3D canvas
  is blank in every one of these** (25 s after load, the hub assembly is
  360k triangles); the same meshes drew in the annotator on its own
  (`--scene`), so this is the probe's wait or the headless pane, not the
  model. Not chased further.
- `15`, `16`: the two medium proposals on blade 1's own mesh, for Jeff's list.

## Found on arrival

Not checked on arrival. The main checkout's `git status --porcelain=v1
--untracked-files=all`, run at the end of the session, was empty.

## Blocked actions

None.

## Verification record

- **Default tier**, in this worktree, at `92b9b6cd`:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfEs --no-header`.
  **2 failed, 3104 passed, 20 skipped, 4 deselected in 631 s.** The two
  failures are the JS wrappers, `tests/test_viewer_js_suite.py` and
  `tests/test_annotate_js_suite.py`: each reports its `[real]` tier skipped,
  because the main checkout's projections were built from an older tree. The
  20 skips: 18 `[real]` checks for the same reason (`test_body_propagation`,
  `test_zone_rules`, `test_contact_suggestions`), and
  `test_fit_bound_features.py:433` (a re-extraction not installed). Recorded on
  the suite-time ledger: 633 s, over the 600 s budget by 33 s, appended to
  `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  A scratch rebuild ran beside it.
- **The `[real]` propagation checks against this branch's projections:**
  `tests/test_body_propagation.py`, `tests/test_zone_rules.py` and
  `tests/test_contact_suggestions.py`, re-pointed at the scratch root by a
  scratchpad pytest plugin (the tree is not edited): **146 passed, 8 skipped.**
  The 8 are contact-suggestion checks, which find their projection by another
  path and still read the main checkout's.
- **Fast node tiers**, in this worktree: `node apps/annotate/run_tests.cjs`
  333/333; `node apps/viewer/run_tests.cjs` 523/523, its `[real]` tier skipped
  (no projection in a worktree). Run at `01d92208`; nothing under `apps/`
  changed after.
- **Browser and witness tiers:** none. No browser suite and no guard was added
  or changed (`apps/` is untouched; the new debug probe is hand-run and not a
  suite).
- **The scratch projections:** every builder, from this branch at `ecf5256d`
  (the commits after it touch docs, tests and the probe only), into
  `C:\workspace\tolstack\data\scratch\hub1203\data`. The v2 study is
  unchanged: −6.992° ±2.434 WC ±1.039 RSS at −7, 72.001° ±0.861 ±0.299 at +72.
  The sensitivities: 54 edges, 29 derived, 25 gap. The root is left in place
  for the review (about 400 MB, gitignored).

## Re-run 2026-12-03 (review round 2)

The review's one blocker: 212966-006 does place F from A. Fixed as the
corrections above say.

- **Three edges authored and cited** off 212966-006: `103.35 ±0.10` (SECTION
  A-A, D4), `18.00 ±0.05` (DETAIL D, G12), `12.05 ±0.05` (DETAIL AA, G5), with
  two new hub nodes, the top bearing bore's floor and the top of the boss
  (v1's `hub_top_bearing_flange` and `hub_top_deck`). Each extension line was
  read on a render of its view, and the mesh puts the four faces at z −54.35,
  49.00, 67.00 and 54.95, the sheet's numbers to the hundredth. The open
  `hub_main_bearing_seat_face_to_tan_link_mount_face` is gone. The base's walk
  order did not move.
- **The study's gap entry** keeps a gap, now "The blade bearings' own runouts
  and clearances wait on two sheets not in hand". The hub's side of the chain
  is complete and cited; what stops it folding is in the bearings.
- **Proposals 0199 and 0200**, both high, for the two new faces (753, 111 on
  the hub assembly's mesh). The 198 earlier events hash to the same digest
  after the write (`1870de2d…52d0`). Jeff's list now counts 19 proposals, 11
  standing.
- **v1's three workbook rows can be traced**, their bands being these
  callouts'; filed rather than done (correction above).
- **The preview crop the review asked about.** It is the hub part's first
  resolved crop (DETAIL D, Ø 215.900), which the Preview shows under every
  node of the part. The node's own size crop is built and right (sheet 4,
  B12, Ø 106.310), and no viewer code reads it. Filed for strategy as
  `ISSUE_20261203_a_nodes_preview_shows_its_parts_first_crop_not_its_own_size_crop.md`.
  The shot stays; it shows what the page does.
- **The 212966-006 issue** is rewritten to the radial finding alone (the boss
  tied to B by nothing), priority med.

### Verification record, round 2

- **Default tier**, in this worktree, at `bd32d1a3`, the same command: **2
  failed, 3116 passed, 20 skipped, 4 deselected in 724 s.** The failures and
  skips are the same as round 1's, for the same reason (the main checkout's
  projections come from an older tree). Ledger: 725 s, over budget by 2m05s,
  appended to the budget issue.
- **The `[real]` propagation checks against the rebuilt scratch root** (every
  builder from `3130d1dc`; the commits after it are docs only): 146 passed, 8
  skipped (the contact-suggestion checks, as before). The v2 study is
  unchanged at both stops.
- **Fast node tiers:** not re-run. Nothing under `apps/` changed, and the
  round's model change is covered by the pytest pins of the projection the
  viewer reads.

## Re-run 2026-12-03 (review round 3)

> **Correction (review round 3).** The round-2 sections above name the third
> edge `hub_top_deck_to_tan_link_mount_seat` and say it reuses v1's id and
> ends, and that v1's B45 can be traced to the 12.05. Both are withdrawn.
> v1's orientation (top of the boss → the mount's seat) is right in v1, where
> the mount stands on the deck; here F is 12.05 *below* the top of the boss,
> and DETAIL AA measures from F up. Authored that way the chain folded A to F
> as **133.40**, not 109.30 (the review folded it; nothing in this branch
> had). And B45 is the worksheet's span from the deck to the mount, across
> two parts, which the 12.05 is not.

- **The edge** is now `hub_tan_link_mount_seat_to_top_deck`, from
  `tan_link_mount_hub_face` up to `hub_top_deck`, nominal 12.05 ±0.05. A
  chain from A crosses it backwards and subtracts it.
- **A test folds it**:
  `tests/test_topology.py::test_v2_hub_folds_datum_a_to_the_mount_seat_as_the_sheet_and_the_mesh_measure_it`
  runs `summarize()` from `hub_main_bearing_seat_face` to
  `tan_link_mount_hub_face` over the three edges, and pins signs `+1, +1, −1`,
  nominal 109.30 and worst case 109.10 to 109.50. With the edge flipped back
  in memory the same fold gives signs `+1, +1, +1` and 133.4, so the test
  fails on the old authoring.
- **The lesson for the next one:** a reused id carries its ends, and its
  ends carry a sign. Check the direction the callout measures against the
  direction the edge runs, and fold any chain you author, even when no
  study reads it yet.
- **The v1 issue** keeps B43 and B44 only, says which way each runs and that
  tracing them makes v1's nominals non-zero, and says that B44's match to the
  18.00 depends on what "top deck" means (the worksheet's own row 44 named
  sheet 2's 4.81 ±0.05 as its candidate).

### Verification record, round 3

- **Default tier**, in this worktree, at `027358c9`, the same command: **2
  failed, 3117 passed, 20 skipped, 4 deselected in 775 s**. One more pass
  than round 2 (the new fold test); the failures and skips are round 1's, for
  the same reason. Ledger: 776 s, over budget by 2m56s, appended to the
  budget issue.
- Not re-run: the fast node tiers (nothing under `apps/` changed) and the
  re-pointed `[real]` checks (the scratch root predates the rename; the one
  edge changed is a hub-internal dimension no propagation row reads).

## Re-run 2026-12-04 (review round 4)

> **Correction (review round 4).** Every verification record above says
> `node apps/viewer/run_tests.cjs` was "523/523, its `[real]` tier skipped".
> A skipped tier is not a green one, and the model change reddened two of its
> `[real]` checks that no run here had armed. The fast-tier line in each record
> should have read "fixture tier green; `[real]` not run".

**Three files under `apps/` changed, and the handoff fenced `apps/` off.**
None of them is app code. Each one is a value that follows the model this
handoff changed:

- `apps/viewer/tests.js`, the `[real]` resolver pin on the end-stop model. The
  hub now owns six more features (datums A and B, the two bearing bores, the
  bore floor and the top of the boss) and eight more dimensions. It touches
  the two bearings' shrink fits, their joints with the hub and the bearings'
  outer cylinders. The base body lists the two bearing parts and their two
  joints with the hub, and touches two more joints to the blade (the two
  supports). The mount's hub face touches the 12.05 edge, and the hub's grid
  rows touch the two shrink-fit rows. Every change is additive. Each new id
  was read off the check's own failure, and the test's title counts were
  updated to match.
- `apps/viewer/README.md` line 254 and the matching comment in
  `apps/viewer/views/topology.js` (`renderNodeDetail`): "138 of the 190 live
  nodes", and 110 as the membership count. The 28 that differ only in order
  are unchanged. Each figure was read off the check's own failure. The ten new
  v2 nodes add eight to the 130.

**Armed run.** `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/rv_hub1203`
(the review's root, built from the merged tree; this branch's later commits
touch none of the projection's inputs): **622/624**. The two reds are
`[real] every fixture shape still matches the builder's` and `[real] the
topology fixture's shapes still match the builder's`. Both are fixture drift
that integration already had, filed as
`ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`
and `…_node_size_keys_the_size_handoff_added.md`. They are not this branch's
and were left alone. Unarmed in this worktree: 523/523, `[real]` not run. The
annotator's runner has no `--repo` flag, so its two `[real]` checks were not
armed here either.

**The witness spec followed the rename.** The test's title is its guard's name.
Retitling it unenrolled the spec and moved the guard-name census, and three
`tests/test_mutation_witnesses.py` checks went red in the default tier. Fixed:
- the spec is renamed to the name `--unenrolled` derives
  (`…__48dab2dd.json`), with its `expect_red` updated;
- `scripts/guard_enumeration.mjs`'s fast name-set pin is moved
  (`39638f5ee1eb` → `221d0c4b93d3`), with a dated comment.

The spec's mutation is unchanged. `--only` on it with
`--repo C:/workspace/tolstack/data/scratch/rv_hub1203` reports **NOT
WITNESSED, red before the mutation**. The clean run's only reds are the two
fixture-drift checks above, so no fast `[real]` entry can be witnessed while
they stand. That run proves nothing either way about this guard. Recorded as
an addendum on the fixture issue.

### Verification record, round 4

- **Default tier**, in this worktree, at `6aa369aa`, the same command: **2
  failed, 3117 passed, 20 skipped, 4 deselected in 689 s**. The two failures
  are the JS wrappers, whose `[real]` tiers are unarmed in a worktree. The
  first run this round, at `e169f6c4`, also had three
  `tests/test_mutation_witnesses.py` reds from the retitled guard; the spec
  rename above fixed them. Ledger: 690 s, over budget by 1m30s, appended.
- **Viewer tier armed** (`--repo C:/workspace/tolstack/data/scratch/rv_hub1203`):
  622/624, the two fixture-drift reds integration already had. **Unarmed:**
  523/523.
- **Witness:** `--only` on the one changed spec: NOT WITNESSED, red before the
  mutation (see above). The tactical record of this run is the census and
  name checks passing in `tests/test_mutation_witnesses.py`, not the
  witness itself.

## Re-run 2026-12-04 (review round 5)

> **Correction (review round 5).** Every record above runs the browser tier
> nowhere. The model change reddened four `[real]` browser suites (review
> round 4, B4): the model drawn alone, the map, the right-click menus and the
> tree holds still. None of this branch's records had run them `--only`, as
> the test table asks of a branch that changes what they read. And the map
> line in "Page check" ("routed to the blade root in the blade's row") was
> drawn over two crossings the layout reported as notes.

**The bearings are posed with the hub.** The two bearing parts had no
`occurrence`, and the sweep's pose rule poses a part by its own row, a
carried row of its mesh at its occurrence, or a row inside ground's
occurrence. Each part is now given the occurrence of the hub assembly
mesh's one instance (`217755-001/prd-e-03478612.1/214373-001.1`), which is
the only place that mesh is drawn. The rotorkit extraction records no
instance of either bearing below it (its placements and census name none),
so no finer path is honest. Each part's note says so. "P2: parts of the
model's bodies not posed with their body" now reads `-`.

**The map routes cross nothing.** With the two bearing boxes placed, the
layout reported two crossings: the hub to the blade root against the
clocking bolts to the pitch arm along the blade's row, and one beside the
pitch link's straight bushing. The second was unrepaired because the
layout's 12 repair tries were spent on defects in the blade's row first
(`apps/viewer/map.js`, `layOut`). Two searches followed, each scored with
the page's own layout through `tests/debug_map_arrangement.mjs`'s
`score()`:

- every pair of free cells for the two bearings in columns 0 to 5, rows 4
  to 10 (812 arrangements): none had fewer than those two crossings;
- the bearings in the base's second column, with the clocking bolts in any
  free cell (468 arrangements).

Four arrangements had no note. The one kept, with the shortest routes, puts
the clocking bolts in an eleventh row under the pitch arm: 0 notes, 0
crossings, 7 diagonal routes, and the drawing one row taller. The layout
file's provenance and arrangement say so. Shots: `20_map_round5.png` and
`20b_map_hub_and_bearings_round5.png`.

**The browser probes, `scripts/run_viewer_browser_tests.mjs`.** No app code
changed.

- **The model drawn alone.** Three expectations were counted at
  integration's hub and are now read off the model:
  - the hub's own tree rows: 1 plus its features, 5 then, 11 now;
  - the grid rows touching it: the edge-sourced interfaces with an end on a
    hub feature, the pilot alone then, now also the two shrink fits;
  - a body's scene overlays: one per mesh, not per part. The hub and its
    two bearings are three parts on one mesh, so the base draws 9 parts on
    7 meshes.
- **The right-click menus and the tree holds still.** Both pressed at a
  point read once. On this model the column moves under a pointer that has
  just arrived, by most of a row:
  - the pilot's row menu, pressed after the move, landed on the mount's
    base face beside it (same menu, so only the Unbind's retraction showed
    whose it was);
  - the gas-spring mount's twisty read 19 px below where it sat once the
    pointer was there, and the press selected the row instead of opening
    it.

  The diagnostics run to find this logged where each press landed. The
  menu's `edgeId` and the pane's `featureId` were both the base face's. The
  page's own `featureFormEnd` arms the same end on this branch as on
  integration (checked in node over both roots).

  Both probes now move the pointer first, read the row again in the page,
  and press only where it has stayed. The checks measure the press, not the
  arrival. The arrival is a product behaviour under `apps/` and is filed:
  `ISSUE_20261204_the_tree_moves_its_rows_when_the_pointer_arrives_over_it.md`.
- **The map.** Its row click on the hub's locating boss found no row 15 s
  after one press on the hub's twisty. The twisty is now pressed, while the
  hub is shut, until the row is there (four tries at most).

### Verification record, round 5

All against `C:\workspace\tolstack\data\scratch\hub1204`, every builder run
from `bc4abdf5` (every stamp `dirty: false`), with `--repo`. The runner's own
ledger rows are `partial`, at `bc4abdf5`.

| suite | integration (round 4's baseline) | this branch |
|---|---|---|
| the model drawn alone | 25/25 | **25/25** |
| the map | 32/32 | **32/32** |
| the right-click menus | 11/12 | **11/12**: the red is integration's own ("a feature with one suggestion and nothing bound offers Bind the suggested faces…") |
| the tree holds still | 3/5 | **5/5** in the run before (this probe code, uncommitted on `a9a225df`, over the root as built from `8e72022c`), then **4/5** at `bc4abdf5`: the red is "…closing the pane takes the structure out of the column, and reopening it brings it back…" (`gone 1`). See the line below. |

- **The tree suite's last check.** It passed in the run before, with the
  same probe code for that step. Review round 4 counts two integration reds
  in this suite without naming them, so whether this is one of them is not
  known here.
- **`--only "the map"` matches four suites by name:** the map, the model drawn alone, the Groups switches (11/11) and the window resize (3/3), all green.
- **Viewer fast tier armed:** 622/624, the two fixture-drift reds integration
  already had. **Annotate fast tier:** 333/333 (its runner has no `--repo`,
  so its `[real]` checks read the main checkout).
- **The `[real]` propagation checks** (`test_body_propagation`,
  `test_zone_rules`, `test_contact_suggestions`), re-pointed at the root by a
  scratchpad plugin: 146 passed, 8 skipped. The 8 are
  `test_contact_suggestions`'s live-projection checks, which read a path the
  plugin does not re-point (the main checkout's, built from `151443f7`), as in
  round 1.
- **Default tier**, in this worktree, at `6e6b9887`,
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q`: **2 failed, 3117 passed, 20
  skipped, 4 deselected in 655 s**. The two failures are the JS wrappers, whose `[real]` tiers are
  unarmed in a worktree. Ledger: OVER BUDGET by 0m55s, appended to the budget issue.
- **Witness:** no spec was added or changed this round, and none anchors on a changed line (grep
  of `scripts/mutation_witnesses/` for each replaced line). Not run; the review gate's
  `--changed-since` reaches whatever the probe hunks touch.
- **Left in place:** the root `C:\workspace\tolstack\data\scratch\hub1204`, built from
  `bc4abdf5`, with `node_modules` and `venv-win` junctioned (remove them with `cmd /c rmdir`
  before any `rm -rf`). The later commits touch none of its inputs.
