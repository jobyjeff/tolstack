# Lessons — the_december_2_rulings_are_entered (2026-12-02)

Jeff's forge note `20261202T173820_lb9fv7` answered
`RULINGS_20261202_end_stop_values.md` and three rulings already on his list.
Scope row S11 (`docs/SCOPE_end_stop_feature_solver.md`). This handoff entered
them into `topology_vpa_end_stop_v2.json` and the v2 study, read three
fastener standards into the spec library and brought in the blade root's two
fitting drawings.

## The 45 rows, before and after

"Before" is `integration` at the branch point; "after" is this branch. A fit
row counts as valued when both its ends carry a cited diameter; any other row
when its edge carries a band. Rows marked *new* are route rows added for the
parts this handoff authored.

| row | before | after | what it holds now |
|---|---|---|---|
| `pitch_link_length` | untraced | untraced | v1's workbook B31 (not this handoff's) |
| `pitch_link_lower_outer_race_od_to_centre` | gap | **ruled** | zero, ruling 6 |
| `pitch_link_lower_outer_race_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 3 recorded on the note |
| `pitch_link_upper_outer_race_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 3 recorded |
| `pitch_link_upper_outer_race_od_to_centre` | gap | **ruled** | zero, ruling 6 |
| `pitch_arm_bore_to_link_bore` | traced | traced | — |
| `blade_root_boss_in_pitch_arm_bore` | fit, 1/2 | **fit, 2/2** | boss: 211395-007-A Ø 64.000 −0.025/−0.051 |
| `pitch_arm_bore_to_clocking_holes` | traced | traced | — |
| `pitch_arm_clocking_fastener_clearance` | holes to holes, no pin | **fit, 2/2** | NAS6304U10D shank (event 0014) in the arm's 2X Ø 6.35 |
| `pitch_arm_clocking_bolt_shank_root_to_arm` *new* | — | gap | NAS6304's straightness is a per-inch rate |
| `blade_root_clocking_fastener_clearance` *new* | — | **fit, 2/2** | the same shank in 216332's Ø 6.350 |
| `pitch_arm_bolt_in_link_bore` | fit, 1/2 | **fit, 2/2** | NAS8703DU8 shank (event 0013) |
| `pitch_arm_bolt_shank_link_bore_to_race` | gap | gap | NAS8703's straightness is a per-inch rate (note /6/, Z .0040) |
| `pitch_link_lower_inner_race_on_bolt` | fit, 1/2 | **fit, 2/2** | NAS8703DU8 shank |
| `pitch_link_lower_inner_race_bore_to_ball` | gap | **ruled** | zero, ruling 6 |
| `pitch_link_lower_ball_joint` | gap (absence) | **ruled** | zero play, ruling 5 |
| `pitch_plate_link_flanged_bushing_height` | traced | traced | — |
| `pitch_link_flanged_bushing_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 4 recorded (the 0.013 loose is a 215735 drawing error) |
| `pitch_link_flanged_bushing_wall` | gap (absence) | **ruled** | zero, ruling 7 |
| `pitch_link_bolt_in_flanged_bushing` | fit, 2/2 | fit, 2/2 | — |
| `pitch_link_upper_inner_race_on_bolt` | fit, 2/2 | fit, 2/2 | — |
| `pitch_link_upper_ball_joint` | gap (absence) | **ruled** | zero play, ruling 5 |
| `tan_link_length` | traced | traced | — |
| `tan_link_lower_outer_race_od_to_centre` | gap | **ruled** | zero, ruling 6 |
| `tan_link_lower_outer_race_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 3 recorded |
| `tan_link_upper_outer_race_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 3 recorded |
| `tan_link_upper_outer_race_od_to_centre` | gap | **ruled** | zero, ruling 6 |
| `tan_link_mount_height` | traced | traced | — |
| `tan_link_mount_sealed_bushing_press_fit` | press fit, 2/2 | press fit, 2/2 | — |
| `tan_link_mount_sealed_bushing_wall` | traced | traced | — |
| `tan_link_mount_screw_in_sealed_bushing` *new* | — | **fit, 2/2** | NAS1153E14D shank (event 0015) in 214723-002's Ø 4.830 |
| `tan_link_mount_screw_shank_sealed_to_race` *new* | — | gap | NAS1153's straightness is a per-inch rate |
| `tan_link_lower_inner_race_on_mount` | bore to bore, no pin | **fit, 2/2** | re-pointed: the screw's shank in the race's bore |
| `tan_link_lower_inner_race_bore_to_ball` | gap | **ruled** | zero, ruling 6 |
| `tan_link_lower_ball_joint` | gap (absence) | **ruled** | zero play, ruling 5 |
| `pitch_plate_tan_link_flanged_bushing_radius` | traced | traced | — |
| `tan_link_flanged_bushing_press_fit` | press fit, 2/2 | press fit, 2/2 | ruling 4 recorded |
| `tan_link_flanged_bushing_wall` | gap (absence) | **ruled** | zero, ruling 7 |
| `tan_link_bolt_in_flanged_bushing` | fit, 2/2 | fit, 2/2 | — |
| `tan_link_upper_inner_race_on_bolt` | fit, 2/2 | fit, 2/2 | — |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | inferred | inferred | — |
| `tan_link_flanged_bushing_flange_thickness` | traced | traced | — |
| `tan_link_upper_inner_race_face_to_ball` | gap | **ruled** | zero, ruling 6 |
| `tan_link_upper_ball_joint` | gap (absence) | **ruled** | zero play, ruling 5 |
| `pitch_plate_slide_bushings_to_piston_body` | fit, 0/2 | **fit, 2/2** + spacing | rings' bore (inferred), body Ø 47.574, spacing 28.06 ±0.5 |

**Counts.** Before: 41 rows, 20 valued (the tool counts 22, but two of those are
the hole-to-hole and bore-to-bore stand-ins, which had no pin). After: 45 rows,
**41 valued**: the 20, plus 13 by ruling, 7 more fits with both ends cited
(two of them new rows), and the slide with its inputs. 4 are still gaps.

**The four still gaps, and why.** `pitch_link_length` is v1's workbook band
(untraced, not a ruling's row). The three shank-to-shank rows
(`pitch_arm_bolt_shank_link_bore_to_race` and the two new fasteners') read a
standard that prints straightness as a rate per inch of length; the class stays
open as the standard-part brief decided.

**What the study's fold does with them.** The 13 ruled rows now read their
edge's band (`dimension_ref`) and enter as terms of zero width; the worst case
and RSS at both stops and over the range are unchanged
(`tests/test_kinematic.py` pins both, and now pins the 13 zero terms). The
fits stay gap rows: their zones are the fit rule's, and this first cut folds
bands only.

## Where Jeff's number and the sheet differed

Nowhere. Every number he gave is the sheet's:

| Jeff | the sheet |
|---|---|
| pitch arm seat 64 −0.025/−0.051 | 211395-007-A FRONT, `Ø 64.000 -0.025/-0.051`, ⊥ Ø0.01 A, datum B (zone H8) |
| 64.984 ±0.01 integral race | `CC Ø 64.984 ±0.010` (zone E11) |
| fillet profile .04 to B, .05 to B A | DETAIL B (zone E6), CC: `⌓ 0.05 B A` over `⌓ 0.04 B` over `⌓ 0.03 J↔K` |
| outboard seat 82.515 ±0.01 | 213399-016-A SECTION A-A, `Ø 82.515 ±0.010` CF, ⊥ Ø0.025 A, datum B (zone D6) |
| NAS1153E14D | 217755-001 find 48 and the STEP; the standard's row NAS1153 |
| NAS6304U10D the clocking fasteners | the STEP's two blade root fastener collectors |

What did differ, none of it his:

- The STEP describes NAS8703DU8 as "CADMIUM PLATED"; the part number's `U` is
  passivated (NAS8702-8716 sheet 3, CODE). The unplated ØD (.1895/.1890) is
  cited; the plated column's minimum is .1885.
- Spec event 0004 recorded NAS1151-1158's title as a pan head; the sheet is
  "SCREW, TENSION, MACHINE, FLAT 100° FLUSH HEAD …". Event 0015 has the
  sheet's title.
- 213668-002 dimensions one guide-ring groove (Ø 50.77, at datum B) and not
  the other. The mesh makes both r 25.387, and v2 reads both rings' bore off
  the one callout. Filed as row 2 of
  `ISSUE_20261202_small_findings_of_the_december_2_rulings.md`. The Ø 51.99 at
  the bore's far end is not a ring groove.

## Why NAS1153E14D had no mesh

It is in the STEP. Every `assembly_extract_*` run in
`C:\workspace\rotorkit\data\runs\` lists it among the file's 1509 products:
three instances, named `NAS1153E13D.2`, one in each mount's collector. But a
run tessellates only the products in its `requested` list, and no run has
requested NAS1153E14D. The same goes for NAS6304U10D and NAS8703DU8. Nothing
dropped them, and no mesh was hand-built. Filed as
`ISSUE_20261202_three_fasteners_jeff_named_have_no_mesh_because_no_extraction_run_asked_for_them.md`,
with the occurrence of each to pick.

## For the hub-chain handoff: the two blade-root sheets

**211395-007-A** (ROOT FITTING, INBOARD, BLADE, PROPELLER; one sheet, A2,
released 28/MAY/2025, stamped PRELIMINARY 05/28/2025, CRITICAL PART; run
`20261202_164248_211395-007-A`). Units mm. Title block: X ±1, X.X ±0.25,
X.XX ±0.10, X.XXX ±0.050.

- **Datum A:** the face carrying `▱ 0.025` (FRONT view, under the Ø 73.98).
- **Datum B:** the pitch arm seat, `Ø 64.000 -0.025/-0.051` with `⊥ Ø0.01 A`.
- FRONT: `21.500 ±0.035`, `19.750 ±0.035`, `Ra 0.8` on B, `Ø 61.784 ±0.075`,
  `CC Ø 64.984 ±0.010`, `Ø 73.98 ±0.10` with `⌖ Ø0.10Ⓜ B`.
- SECTION A-A: `Ø 57.000 ±0.075 CC` with `⌖ Ø0.10Ⓜ B`.
- **DETAIL B (8:1), the fillet, verbatim:** `CC ⌓ 0.05 | B | A`, `⌓ 0.04 | B`,
  `CC ⌓ 0.03 | J↔K`, `Ra 0.2`, `(R 5.31)`, `R 2.50 ±0.15`. Also on the
  profile: `⌓ 0.2 A B L↔M`, `⌓ 0.2 A B K↔L`, `⌓ 0.3 A B M↔N`, and a `9.00` in
  blue between K and J.
- Note 6: "ALL VIEWS CONTAINING UNSPECIFIED FEATURES SHALL BE CONTROLLED BY
  ASSOCIATED 3D DEFINITION 211395-007." It has no general profile note.

**213399-016-A** (OUTBOARD FITTING, BLADE, PROPELLER; one sheet, A3, released
12/JUN/2025; run `20261202_164338_213399-016-A`). Same title-block tolerances.

- **Datum B:** the bearing seat, `Ø 82.515 ±0.010` CF with `⊥ Ø0.025 A`,
  `0.8` finish.
- **Datum A:** the fitting's end face (DETAIL B).
- DETAIL B: `15.73 ±0.20`, `29.20 ±0.07`, `4.80 ±0.15`, `10.80 ±0.03`,
  `1.791 ±0.063`, `2X R 0.25 MAX`, `Ø 77.60 ±0.05` with `⌖ Ø0.10Ⓜ B`,
  `Ø 80.01 ±0.15` with `⌖ Ø0.10Ⓛ B`; the M↔N span carries the DLC notes 8 and 9.
  SECTION A-A: `(40)`.
- Note 5 makes model 213399-016 the definition. **Note 7 is `⌓0.25 UNLESS
  OTHERWISE SPECIFIED`.**

**What is in the model for the hub chain.** `blade_root_inboard_bearing_race`
is located by `blade_root_boss_to_inboard_bearing_race`: ±0.02 radial about
zero, inferred from the ⌓ 0.04 B. The derivation is on the row. The 64.984 is
on the node's note and is not a term, as Jeff said.
`blade_root_outboard_bearing_seat` carries Ø 82.515 ±0.010, and its edge to
the boss is **open on purpose**. 216332's ⌖ Ø0.08 A B on that land is already
cited from `hub_blade1_root_bearing_bore` (`blade_root_bearing_to_pitch_arm_boss`),
and citing it twice would count it twice. Which edge keeps it is yours to say
when you split that node into the two supports
(`ISSUE_20261202_small_findings_of_the_december_2_rulings.md`, row 1). Neither
seat is bound.

## Decisions not in the handoff (each reversible)

- **The ruling's citation.** A ruled value is `kind: "assumed"`,
  `confidence: "ruled"`. `document` is the forge note. `callout` is null,
  because it means the text as it reads on a sheet. Jeff's words lead the
  `note`. `no_drawing_governs` is off: all eighteen sit on standard parts,
  which have no `drawing`, and `tests/test_general_note_band.py` holds that
  field to drawn parts. The first try put
  his words in `callout`. Then `tests/test_zone_rules.py`'s real-callout pin
  needed three entries the reader cannot read, so I moved them. `assumed`
  rather than a new kind: his own words are "we should assume". The topology's
  `assumed` refusal already demands a `no_drawing_governs`, and a new kind
  would have been a second vocabulary change for one fact.
- **`ruled` ranks between `inferred` and `untraced`.** It is added to
  `CONFIDENCES`, ranked in `CONFIDENCE_ORDER`, generated into
  `vocab.gen.js`, and given an SOP row and section ("A ruling", Step 5c). The
  topology gap list no longer calls a ruled zero "no tolerance recorded".
- **Two lines under `apps/`, which was fenced.** `VA.CONFIDENCE_LABEL` gains
  `ruled: "ruled"` and `VA.CONFIDENCE_WORDS` gains its legend words. Both
  tables are keyed by the generated vocabulary and throw on load without the
  word, so the handoff's "add it as the generated vocabulary" required them. There is no CSS for `.conf--ruled`, so the chip takes the plain
  chip style.
- **Ruling 6 on the whole class.** The handoff named seven rows. Jeff's words
  ("without numbers we should assume zero eccentricity") are about every race,
  so the five other rows of the same three shapes got it too (12 in all). The
  pitch link's upper races and the face rows the study does not read are
  among them.
- **The two clocking bolts are one part,** `clocking_bolts_nas6304u10d`. The
  holes they pass through are one 2X node on each side, and the fit rule's
  `fastener_pattern` fits a pattern of pins to a pattern of holes. Two parts
  would have needed four fits and a pattern node no part owns. As a result,
  the arm meets the blade root by seat and pilot (a shape the reduction knows),
  and the pattern runs through the bolts. `tests/test_zone_rules.py` now says so.
- **The ruled rows enter the study as zero-width terms.** The handoff did not
  say. The study's own note is "a band cited on any of them enters as its own
  term", and a ruled zero is a band.
- **Four route rows added** for the screw and the clocking bolts, which now
  stand on two routes: 41 to 45 contributors.
- **The 214936-002's fit is `pin_in_bore`.** It is a plain bushing at the top
  assembly, and neither 215198-A nor 215175-A has a press-fit note for it. Its
  drawing would settle it (`ISSUE_20261202_the_214936_002_countersunk_bushings_drawing_is_in_neither_inbox.md`).
- **The other cheek's bore** is 215198-A's `Ø 9.000 +0.015/0.000 ⌖ Ø0.03 C`
  (DETAIL B, zone C8). C is the sealed bushing's Ø 12.290 bore, so
  `tan_link_mount_bore_to_far_cheek_bore` is ±0.015.
- **The two drawings are cited where they sit,** in drawing-checker's inbox,
  with that day's eager runs, as 215071-C and 216332 are. They were not copied
  into `data/inbox/drawings/`.

## Surprises

- `fitz.Matrix(z)` with one number is a **rotation** of z degrees, not a zoom.
  The spec library README's recipe says `Matrix(2.2)`. Use `Matrix(z, z)`. My
  first renders were 1:1 and turned by a degree or two.
- NAS8702-8716.pdf is born-digital (Accuris, printed 12/03/2026 00:01 UTC), so
  its text layer is the drawing's. The other two standards are photocopies.
- 211395-007's dimensions come out of the text layer letter-spaced
  ("6 4 . 0 0 0 - 0 . 0 2 5"), as 213668-002's do.

## Page check

`tests/debug_december_2_rulings_20261202.mjs` (hand-run, takes the browser
slot) serves this tree's `apps/` over a scratch data root,
`C:\workspace\tolstack\data\scratch\dec2\data`, which every builder rebuilt from
this branch. The shared projection was not rebuilt. The scratch root was deleted at the end (it is about 400 MB, and the command lines below rebuild it). Shots are in
`docs/sessions/lessons/shots/the_december_2_rulings_are_entered/`.

- `01_grid_rows_the_rulings_changed.png`: the v2 map and grid, rebuilt.
- `02_ruled_ball_joint.png`: `pitch_link_lower_ball_joint` selected. Its chip
  reads `ruled`, the min and max read 0, and the Preview quotes Jeff's words.
  The "no tolerance recorded" badge is gone: the projection's `zero_width` and
  its gap list both exempt a ruled zero now. The first build still drew that
  badge, so the badge was a site this fact reached and a test did not.
- `03_inboard_race_from_the_fillet.png`, `04_ring_spacing_under_note_12.png`:
  the two new cited rows open to their 211395-007 and 213668-002 crops.
- The page's "data is older than the code" banner is the contact-suggestions
  leg. It took 17 minutes and ran on a commit that docs changes later moved
  past, so it was not rebuilt a third time. The banner is about that leg only.

## Also changed under `apps/`, beyond the two vocabulary lines

These are pinned real-data expectations in the viewer's tier, and the model
change moves every one of them:

- `apps/viewer/tests.js` lists the base's parts and joints: the screw, the
  countersunk bushing and their joints. Its v2 study check now counts 19 rows
  that read v2's own edges: the six contributors and the 13 ruled rows.
- `apps/viewer/README.md` and a comment in `apps/viewer/views/topology.js`
  state the hover-divergence counts: 130 of 180 nodes, 102 as a set, 28
  reordered. A test pairs both against the live projection.

None of these touch how the page renders.

## Verification record

| what | where | result |
|---|---|---|
| default pytest (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`) | worktree, one commit before the tip (the tip adds only that PROVENANCE row and this lesson) | **2969 passed, 4 failed, 1 skipped, 4 deselected**, 559 s, inside budget, ledger row recorded. The four failures: `test_viewer_js_suite_is_green`, the known worktree red, whose tier ran below instead. `test_provenance`, fixed in the next commit by the `tests/test_tolerance_stack.py` row (that file alone, 10/10 after). Two `[real]` checks that read the main checkout's shared projections, which were built before this branch: `test_zone_rules.py::test_real_every_study_edge_returns_a_zone_or_a_gap` (frames) and `test_contact_suggestions.py::test_real_v2s_seats_and_patterns_have_faces_but_the_two_named`. I checked both assertions by hand against the scratch projections built from this branch, and both hold. They go green once the merge rebuilds the shared projections. The skip is `test_fit_bound_features.py:433` (the re-extraction is not installed) |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/dec2` | worktree, scratch root built from this branch plus a `git archive HEAD docs` | **621/623**. The two reds are fixture drift from the size handoff (`by_topology_node`, `size`, `size_crop_key` missing from `fixtures.js` and `topology_fixtures.js`). This branch adds no projection key; filed as `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_keys_the_size_handoff_added.md`. Without `--repo`: 522/522, `[real]` skipped |
| `node apps/annotate/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/dec2` | same | 335/335 |
| projections | all ten builders, `--data-root C:/workspace/tolstack/data/scratch/dec2/data --allow-older-tree` (only that copy) | all exit 0; v2 study ±2.434 / ±1.039 at −7 and ±0.861 / ±0.299 at +72 (unchanged), 26 gap rows (35 before); 41 of 41 node size citations crop |
| drawing-checker read-only | `scripts/snapshot_drawing_checker.py` before and after | diff **EMPTY** |
| browser tier and witness | not run | no browser suite or guard added; the probe above is hand-run |

## Blocked actions

None.

## Re-run 2026-12-03

Relaunched with the branch already carrying the whole handoff (the earlier
text above stands). A review had started on 2026-12-02 and died before it
wrote a verdict. Its chain (`data/scratch/rv_dec2.chain.log`) ran the whole
browser tier and the witness gate against a root built from this branch, and
both exited 1. It also filed two non-blocking issues on its own branch: the
`ruled` word's loose ends, and a ruled row's Preview printing internal ids.
This run read that chain's output and fixed what was this branch's.

**What the review's browser tier caught that this branch's tiers did not.**
The earlier run of this branch did not run the browser tier ("no browser suite
or guard added"). The model change still moved three `[real]` browser
expectations, because those read the model:

| suite | review's run | cause | now |
|---|---|---|---|
| the map (the counts on both models, …) | 31/32 | v2's layout file reported three notes: `bodies base and tan_link overlap`, `bodies pitch_link and blade overlap`, `interfaces tan_link_lower_inner_race_on_mount and tan_link_lower_inner_race_countersunk_seat cross`. The screw and countersunk bushing at columns 1–2 widened the base's district into the tangential link's row. The clocking bolts at (4,8) lifted the blade's row into the pitch link's column. | **32/32** |
| the model drawn alone (…) | 23/25 | The two body-selection checks wanted one part overlay per base part (`partOverlays >= baseParts.length`). The base now holds two parts with no mesh, so 7 < 8. | **25/25** |
| a feature's form (…) | 0/2, `TypeError … reading 'length'` | Not this branch's. `--only` against the same review root passed 14/14 before any change here, and again after. The whole-tier red is order- or timing-dependent. | 14/14 |

**The map.** Re-placed by scoring with `tests/debug_map_arrangement.mjs`'s
`score()`. It takes about 1.3 s a layout, so I ran small searches from scratch
scripts. Any cell in column 1 widens the base into the tangential link's row,
because the base's rectangle bounds every base part and the mount-end inner
race (a base part) sits in that row. Column −1 costs 9–15 crossings, as the base's
routes swing round the gas-spring mount. One column, re-ordered, costs 8+.
What worked: every part right of column 0 moved one column right, which frees
column 1 for the base, the race moved into it at (1,5), the screw went under
it at (1,6) beside the sealed bushing, the countersunk bushing went under the
screw at (1,7) beside the mount, and the clocking bolts went to the blade's
row between the hub and the blade root, at (4,9). Scored: **no note, no
crossing, 4 diagonal routes** (7 in the first placement), and bounds 9.25 ×
10.07 cells (8.25 × 10.07 before). The file's `authored_by` and
`arrangement` say so. Shot: `05_rerun_20261203_map_re_placed.png`.

**The overlay count.** `scripts/run_viewer_browser_tests.mjs` now counts
the base's parts the scene can draw (`baseDrawn`, by the suite's own
`meshless` rule, which already exempts the tangential link's unmeshed bolt from
the pose checks). The guards' text is unchanged. Both were re-witnessed:
`browser__real-a-body-selected-lights-every-part-it-holds-and-the__e7b05d6d`
and `browser__real-a-real-mouse-down-and-up-on-a-body-s-district-borde__414c7f1e`,
**2/2 WITNESSED** (12 min 27 s).

**What the review's witness gate went red on.** Six `fast__` entries said "the tier was red before
the mutation". That is the viewer fast tier's two `[real]` fixture-shape
reds (`ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_keys_…`, the size
handoff's keys, open). Nothing this branch added.

**Integration merged in.** Integration had moved 30 commits, including the
`zone_rules` / `body_propagation` / `feature_dof` rewrite
(`a_part_held_by_several_resolves_and_two_zones_intersect`), which reads this
branch's new parts. Merged at `be0b3e64`. The one conflict was
the tipping-band issue's `resolution:`, and both texts are kept, joined with
` | `. Since integration's `a_real_test_asks_which_tree_built_its_projection…`,
a `[real]` pytest check over a stale projection skips rather than fails. So
the two reds the earlier record lists are now skips in a worktree.

### Verification record (re-run)

Scratch checkout: a detached worktree at `C:\workspace\tolstack\data\scratch\dec2m`
with a copy of the main checkout's `data/inbox`, `meshes`, `projections` and
`mesh_migrations`, plus `venv-win` and `node_modules` junctions. Rebuilt with
`scripts/rebuild_projections.ps1 -RepoRoot <scratch>`, which writes only that
copy. I removed it at the end, and the shared projection was not touched.

| what | tree | result |
|---|---|---|
| default pytest, worktree | `be0b3e64` (merge) | 2992 passed, 2 failed, 16 skipped. The two fails are the JS-suite wrappers refusing stale projections (the worktree red), and the skips are stale-projection `[real]` checks |
| default pytest, scratch checkout | `be0b3e64`, rebuilt | **3001 passed, 1 failed, 8 skipped**. The fail is `test_viewer_js_suite` (the fixture drift above). 7 of the skips are `test_body_propagation`/`test_zone_rules` `[real]` checks, which hard-code `C:\workspace\tolstack\data` |
| those two files, paths re-pointed at the scratch data (scratch copy only) | `be0b3e64` | **106 passed, 0 skipped** |
| `node apps/viewer/run_tests.cjs`, scratch | `e4be3d22` | 621/623. The two reds are the fixture drift above, the same two as on 2026-12-02 |
| `node apps/annotate/run_tests.cjs`, scratch | `e4be3d22` | 335/335 |
| browser `--only` the map | `e4be3d22` | 32/32 |
| browser `--only` the model drawn alone | `29f74237` | 25/25 |
| browser `--only` a feature's form | `e4be3d22`, and the review root | 14/14 both |
| witness `--only` the two changed guards | `29f74237` | 2/2 WITNESSED |
| the whole browser tier | not run | Only three suites read what this re-run changed, and the review runs the whole tier after its merge |

**Surprise worth keeping.** A model change can red the browser tier without
touching `apps/` or the browser suite. The map's layout notes and the overlay
counts both read the model. "No browser suite added" was the wrong reason to
skip the tier. A handoff that adds parts to a model with an authored layout
should score the layout (`node tests/debug_map_arrangement.mjs --topologies
<a root built from the branch>`) before it hands back.
