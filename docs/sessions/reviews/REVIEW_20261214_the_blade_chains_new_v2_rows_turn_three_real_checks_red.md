---
type: review
handoff: docs/sessions/active/HANDOFF_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md
reviewer: agent
date: 2026-12-14
verdict: APPROVE
blockers: 0
---

# Review 2026-12-14: the_blade_chains_new_v2_rows_turn_three_real_checks_red

Branch `handoff/the_blade_chains_new_v2_rows_turn_three_real_checks_red` (`10d0cf2a`, `72398e8e`),
merged into `review/the_blade_chains_new_v2_rows_turn_three_real_checks_red` at `60d88bb9`, on
integration `d220bf4b`. First run of this handoff; no prior review commits on the branch.

## What the work is

Three `[real]` reds from the blade's axial chain, each closed at its cause:

1. **Contact pin.** `hub_blade1_inboard_bearing_shoulder` joins `V2_NODES_WITH_NOTHING`
   (option (a): one 3D model). Nothing dropped.
2. **Map crossing.** The 212475-003 inboard race moved from [1, 8] to [0, 10], under the hub.
3. **Sheet page.** The rulings print in the side column under the method's exclusions, not as a
   band under the largest rows.

## Verified independently

- **(a) holds for the shoulder node.** `part_mesh_aliases.json` maps `hub` and
  `blade_inboard_bearing_outer_race_212475_003` to `asm217755_214373_002` (the race's row: solid
  49 at blade 1). No `data/meshes/*/provenance.json` names 212475 (0 hits).
- **The handoff's premise that two entries gained faces was wrong, and the lesson says so
  correctly.** Both the tactical scratch projection and the main checkout's live
  `contact_suggestions.json` list four non-ok v2 nodes: `pitch_arm_bolt_head_seat` (`no_mesh`), the
  two `tan_link_upper_inner_race_*` seats (`no_contact`), and the shoulder ("both parts are one 3D
  model at one place"). So the two-line list in the issue was pytest's truncated repr, as the lesson
  says.
- **The map.** `tests/debug_map_arrangement.mjs --json` on the tactical root's topologies.json:
  integration's layout gives `notes 1, crossings 1, diagonals 8`; the branch's gives
  `notes 0, crossings 0, diagonals 6`, with the same bounds. The three duplicate cells in the
  layout are pre-existing outline/part pairs (unchanged from integration).
- **The sheet.** Only v2's study composes, so there is one sheet for the print check to measure. The
  rulings keep `data-group="rulings"` and `data-rule`, which is everything the fast tier asserts on.
  The heading moved from a section `h2`-level head to the side column's `h3` subhead, the same
  level as its neighbours. The lesson's arithmetic re-derives: 8.5 in − 2 × 0.4 in = 7.7 in = 739 px.
- **Shots** read: `map_after.png` has the race under the hub; `sheet_after.png` has the rulings
  under "Left out by the method", and the open rows unchanged.

## Tests

The tactical lesson records a whole default-tier run (worktree, `10d0cf2a`, 2 failed = the two
worktree-only JS wrappers, 3383 passed, 20 skipped, 715 s), both fast tiers armed, the two DoD
suites `--only`, and the witness runner `--only` on both guards. That is consistent with the diff,
so the benefit of the doubt holds.

**Scratch root:** `data/scratch/rv_bc1214/a`, a copy of the tactical root rebuilt from the merged
review tree `069e15da` (`rebuild_projections.ps1 -Tree <review worktree> -AllowOlderTree`, 15
steps, exit 0). All 16 stamps are `dirty: false`.

**Pre-merge risky subset** (diff rows: `apps/viewer/`, the map layout file, the contact test):
`tests/test_topology_map.py tests/test_topology_projection.py tests/test_app_type_scale.py
tests/test_js_python_vocabulary.py tests/test_viewer_readme_doc_facts.py
tests/test_viewer_deep_link_contract.py tests/test_topology.py tests/test_contact_suggestions.py`:
343 passed, 8 skipped. The skips were the contact `[real]` checks on a stale projection; they were
re-run armed below. `tests/debug_map_arrangement.mjs` scored the layout before and after (above).

**Post-merge, on the merged tree:**

| tier | command | result |
|---|---|---|
| contact pin, armed (worktree `data/projections/feature-identity` junctioned to the root) | `pytest tests/test_contact_suggestions.py` | **25 passed** |
| viewer fast | `node apps/viewer/run_tests.cjs --repo <root>` | **660/660**, `[real]` armed |
| annotate fast | `node apps/annotate/run_tests.cjs`, root's `topologies.json` copied in, then removed | **348/348** (346/346 with 2 SKIPs before arming) |
| browser, whole tier | `node scripts/run_viewer_browser_tests.mjs --repo <root>` | **54/56**, 4153 s; runner's own ledger row. `the map (the counts …)` **32/32**, `the study's one sheet` **11/11** |
| — red 1 | `--only "the tree holds still"` | **5/5** alone: a whole-tier flake (`afterSecond: 0, shutLateMs: 1365`) |
| — red 2 | `--only "crop lightbox"` | 19/20 on the merged tree; **20/20 at `10d0cf2a`** against the tactical root (detached worktree). Not this handoff's; see below |
| witness gate | `node scripts/run_mutation_witness_tests.mjs --repo <root> --changed-since integration --budget-min 10` | exit 0, **0 of 1230 entries reached**: no hunk lands within 30 lines of an anchor. The tactical run had already witnessed both DoD guards `--only` |
| default | `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider` | 2 failed (the two worktree-only JS wrappers; both tiers are green above), 3389 passed, 20 skipped, 5 deselected; **742 s, over by 2m22s**. Ledger row recorded, measurement appended to `ISSUE_20261022_…` |
| `[real]` propagation and zone rules, re-pointed at the root (scratchpad plugin) | `pytest -p repoint_data tests/test_body_propagation.py tests/test_zone_rules.py` | **195 passed, 0 skipped** (18 of the default tier's skips) |

The other 2 default-tier skips are the callout-link log (absent in a worktree) and the pitch-link
re-extraction (not installed). This repo's conftest prints no contention header lines. Nothing
else heavy ran beside the default tier.

**The crop lightbox red is integration's, not this branch's.** The suite takes the first
declared-region crop as its target. `a_rate_and_a_stack_line_show_their_own_crop` (`78a81022`)
turned `pitch_arm_clocking_bolt_shank_root_to_arm` into a declared region (654 × 1044, a tall
sliver), and it became the target. Its thumbnail is already 520 × 830, so the lightbox cannot be
an order of magnitude larger. That handoff landed with no whole-tier run on its tree. Filed:
`docs/issues/ISSUE_20261214_the_crop_lightbox_suite_now_drives_a_tall_narrow_crop_and_its_size_check_is_red.md`.

**Data hygiene:** every build and run wrote into `data/scratch/rv_bc1214/` only. The worktree's
two junctions and the copied viewer projection were removed afterwards.

## Findings

### Fixed inline

- **nit — `docs/topologies/map_vpa_end_stop_v2.json` `provenance.arrangement`** still said the
  inboard outer race stands "in the base's second column … above" the hub. The handoff appended the
  move to `authored_by` only. One sentence appended to `arrangement` naming the new place
  (`069e15da`). Prose only; `places` unchanged.

### Merge conflict resolved

`ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`: integration
(`a_rate_and_a_stack_line_show_their_own_crop`'s addendum) and the handoff (its 715 s row) both
appended at the end of the file. I kept both, integration's first, with a blank line between them.
No other file conflicted.

### Not fixed, already filed by the author

- The map clears the crossing only with 9–12 of its 12 repair tries, and the sheet has about one
  line of headroom (721 of 739 px).
  `ISSUE_20261214_v2s_map_clears_the_straight_bushing_crossing_only_on_its_last_repair_tries.md`
  (`audience: strategy`) carries both. It needs no new issue.

## Mandatory stack checks

Not a stack: no element value, band, sign, LMC/MMC, RSS or ratio changed. The topology diff is
the map layout file only (places, provenance prose). Checks 1–7 have nothing to act on, and the
traced ratio is unchanged.

## Universal checks

- Production data: untouched (scratch root only).
- Lesson audit: re-derived 739 px (7.7 in × 96), the four non-ok contact nodes, the scorer's
  before/after, and the ledger row it cites for the blade chain's dead tier
  (`2026-12-13T06:45:51Z`, `partial`, 264 s, tree `ddc9a009`). All hold.
- Lesson and issues arrive as `A`/appends; nothing earlier is overwritten. First run of the handoff.
- Count restated by hand: `V2_NODES_WITH_NOTHING` is a pin read against the live projection by its
  own test, with a reason line per entry.
- Design: the rulings now share the side column's `h3` subhead level. No new copy beyond the
  heading that was already there. No design finding.

## Overlay

Added a Recurring-bugs entry: a `[real]` browser suite that derives its target as the first
matching row moves when data grows. Baseline it at the handoff tip before charging it.

## Verdict

**APPROVE.** All three reds are fixed at their cause, the DoD suites are green on the merged tree,
and the one inline fix is prose. The handoff's two margin risks are filed by the author
(`audience: strategy`). The lightbox red belongs to an earlier landing and is filed.

## Landing

Landed on local `integration` as a fast-forward, `d220bf4b..a3751735`.

### Blocked actions

- `git push origin integration` was refused by the auto-mode classifier
  (`[Sensitive Information Leakage]`). It is not retried. The local `integration` carries the
  landing; the push waits for the operator or the next batch merge.
