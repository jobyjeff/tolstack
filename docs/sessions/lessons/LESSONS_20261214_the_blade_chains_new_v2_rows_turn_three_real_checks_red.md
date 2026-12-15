# LESSONS 2026-12-14 — the_blade_chains_new_v2_rows_turn_three_real_checks_red

The three `[real]` reds the blade's axial chain (`632ffcaa`) brought are green on
a projection rebuilt from this branch (`10d0cf2a`). Data root:
`C:/workspace/tolstack/data/scratch/bc1214/a/` (copied from the main checkout's
`data/` on 2026-12-14, built twice by `scripts/rebuild_projections.ps1 -Tree
<worktree> -DataRoot ... -AllowOlderTree`: once at the base `ba3e870d`, once at
the fix).

| red | fix | after |
|---|---|---|
| the contact pin | `hub_blade1_inboard_bearing_shoulder` added to `V2_NODES_WITH_NOTHING` | `tests/test_contact_suggestions.py` 25 passed |
| the map's crossing | the 212475-003 race moved from [1, 8] to [0, 10], under the hub | "the map (the counts …)" 32/32 |
| the sheet's second page | the rulings print in the side column, under the method's list | "the study's one sheet" 11/11 |

## 1. The shoulder node: (a) holds — it really is one 3D model

- `part_mesh_aliases.json` maps both `hub` and
  `blade_inboard_bearing_outer_race_212475_003` to `asm217755_214373_002`, the
  whole hub assembly's mesh (sha `e28285d1…`, 286 solids). The race's row
  says it is solid 49 at blade 1; the shoulder's face 118 is solid 0.
- **No 212475-003 mesh is installed.** Every `data/meshes/*/provenance.json`
  `product_name` was listed: there is no 212475 among them. So (b) has no
  mesh to alias to, and there is no missing install to name; the race reaches
  a mesh only inside the hub's.
- Both ends resolve to the same occurrence (the race's
  `217755-001/prd-e-03478612.1/214373-001.1`; the hub's one instance), and
  `scripts/build_contact_suggestions.py` never compares an occurrence with
  itself — the same rule that leaves a bearing's two races uncompared. The
  note says exactly that. The data is right; the pin was behind.
- The pin's comment now names the race as solid 49 of the hub's mesh.

### The other two did NOT gain faces — the handoff's premise was a truncated message

`tan_link_upper_inner_race_clamp_seat` and `pitch_arm_bolt_head_seat` are
still empty on every rebuilt projection: this branch's (both builds), the
`sfp` root the issue cites, and the main checkout's own post-merge build
(master `80590bf5`). The bolt still has no mesh (`no_mesh`), and the clamp
seat still fails the angle margin (`no_contact`). Nothing was dropped from the
pin; one entry was added.

The issue's two-line list came from the assertion message. pytest's repr
truncates the long list in the middle — the base run here printed
`[('hub_blade1_…', 'both parts are one 3D model … not compared with ea...es
the margins'), ('tan_link_upper_inner_race_flange_seat', …)]`, where `ea...es`
swallowed the two middle entries. Read like that, it looks like a two-item
list. **When an assertion message is a list, count it with `-vv` or from the
projection, not from the default repr.**

Why the blade-chain session missed it: its scratch roots (`ax1212/build.sh`)
ran ten builders and **not contact suggestions**, so its
`contact_suggestions.json` was master's of 2026-12-11, and the eight contact
`[real]` checks skipped as stale (its lesson lists them among the 26 skips).
The review's default run skipped them the same way.

## 2. The map: a repair budget spent elsewhere, not a new crossing

`VA.mapLayout` lays out once, then repairs defects by trying other pin sides,
in the defects' id order, at most `VA.MAP.budget.repairs` (12) whole layouts.
Scored in node (`VA.mapLayout` on the projection's model and the layout file,
repairs varied):

| tree | repairs 0–8 | repairs 12 |
|---|---|---|
| before the blade chain (`ax1212/before`) | the straight-bushing crossing | clean |
| after it, race at [1, 8] | + `blade_inboard_bearing_outer_race_shrink_fit` / `hub_blade1_inboard_bearing_shoulder` share a run | the crossing left |
| this branch, race at [0, 10] | the crossing only | clean |

- **The crossing** (`pitch_link_bolt_in_straight_bushing` ×
  `pitch_link_straight_bushing_transition_fit`) was always in the first pass:
  the NAS6403U11D bolt's route drops from [7, 4] to the top of the 214820-002
  bushing at [6, 5], across the channel x 2935 where the bushing's transition
  fit runs up to the plate. The repair moves the bolt onto the bushing's right
  side, under the fit's pin, and that took the full twelve tries before.
  The 2026-12-04 provenance line ("a crossing beside the pitch link's straight
  bushing went unrepaired") is the same crossing.
- **What broke it**: the new shoulder seat is a second race→hub interface
  beside the shrink fit. With the race at [1, 8] both ran one line to the hub
  and shared a run; `blade_…` sorts before `pitch_link_…`, so its repair went
  first and used the budget.
- **The fix** puts the race directly under the hub, the bore it is pressed
  into: its two routes to the hub are apart from the first pass, and the
  crossing gets the whole budget, as before the blade chain. [1, 10] was also
  clean, but its shared run still took two repairs; nothing nearer the bushing
  (one-cell moves and swaps of six parts) clears the crossing in the first
  pass.
- **Still fragile**: the crossing needs between 9 and 12 of the 12 tries. One
  more defect that sorts before `pitch_link_…` and costs a try will bring it
  back. Filed: `ISSUE_20261214_v2s_map_clears_the_straight_bushing_crossing_only_on_its_last_repair_tries.md`.

Shot: `shots/the_blade_chains_new_v2_rows_turn_three_real_checks_red/map_after.png`.

## 3. The sheet: before 794 px of 739, after 721

Measured on screen at the printed width (the sheet is 11 in wide with 0.4 in
padding; the printable height is 8.5 − 0.8 = 7.7 in = 739 px), sheet height
less the screen-only controls and padding:

| | content height | pages |
|---|---:|---:|
| before (`sheet_before.png`, main checkout's projection) | 794 px | 2 |
| after (`sheet_after.png`, this branch's) | 721 px | 1 |

The new rows lengthened the open list to ten (six under "a rule being built",
each two lines in its column). The rulings were a band of their own under the
largest rows (74 px plus its margin). They now print in the side column, under
"Left out by the method", where the open rows' two columns left room. No row
dropped, no type size changed. The side column (method + rulings, 264 px) is
now the taller of the two, so there is about one line of headroom; the same
filed issue names it.

Tried and dropped: letting an open group break across its two columns (no
change — the side column sets the height now), and wider side splits (1.7/1.3,
1.6/1.4: taller, not shorter).

## Why the blade chain's own review caught none of the three

- Its whole browser tier, the review's post-merge run on tree `ddc9a009`,
  **died after 264 s** with `ENOENT … -review\docs\topologies\part_mesh_aliases.json`
  inside "3D pane follows the selection" (ledger row 2026-12-13T06:45:51Z,
  tier `partial`). It never reached 35 suites, the map and the sheet among
  them.
- The review agent then could not land, and dispatch merged the review branch
  at Complete (`9cb57a52`, "approved review the review agent could not land").
  There is no review report on any branch.
- The contact pin skipped as stale in both the tactical and review default
  runs (above).

## Test record

- Contact: `tests/test_contact_suggestions.py`, with the worktree's
  `data/projections/feature-identity` junctioned to the scratch root:
  base 1 failed 24 passed; after **25 passed**.
- Browser, `--repo` the scratch root: `--only "the map (the counts on both
  models"` **32/32**; `--only "the study's one sheet"` **11/11**.
- Fast tiers: `node apps/viewer/run_tests.cjs --repo <root>` **659/659**
  (`[real]` armed); `node apps/annotate/run_tests.cjs` **346/346**.
- Witness, `--repo <root>`, `--only` the two guards this change turned green:
  the sheet's print check WITNESSED; the map's counts check "red before the
  mutation" on the first run — a later hover sub-check of the same suite
  timed out (`locator.hover` 5 s, the pane settled after 37 s), while the
  counts check itself passed in that run. Re-run alone: **WITNESSED**. No guard
  body or spec anchor changed, so nothing new is enrolled.
- Default tier: whole, in this worktree, at `10d0cf2a`, `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`: **2 failed, 3383 passed, 20 skipped, 5 deselected**, 715 s (over the 10-minute budget by 1m55s; ledger row recorded, measurement appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`).
  - The 2 failures are the documented worktree reds, `test_viewer_js_suite_is_green` and `test_annotate_js_suite_is_green`. Their two tiers are green above.
  - 18 of the 20 skips are `[real]` propagation and zone-rule checks. They read the main checkout's `frames.json`, which is stale for this tree because the map file is one of its inputs. Re-pointed at the scratch root with a scratchpad plugin (`-p repoint_data`), `tests/test_body_propagation.py tests/test_zone_rules.py` gives **195 passed, 0 skipped**.
  - The other 2 skips: the callout-link log, which is absent in a worktree, and the pitch-link bearing re-extraction, which is not installed.
  - The contact checks ran (not skipped) through the `feature-identity` junction.

## Found on arrival

Nothing. The worktree was clean at `ba3e870d`. Writes outside it:
`data/scratch/bc1214/` (the root, two build logs, the suite logs, a prototype
copy of `apps/`). Two junctions in the worktree (`node_modules`,
`data/projections/feature-identity`), both gitignored, removed at the end.
