---
type: review
handoff: docs/sessions/active/HANDOFF_20261211_the_blade_root_is_a_line_through_its_two_bearings.md
reviewer: agent
date: 2026-12-12
verdict: APPROVE (round 2)
blockers: 0
---

# Review: the_blade_root_is_a_line_through_its_two_bearings

Reviewed `handoff/the_blade_root_is_a_line_through_its_two_bearings` at
`a269ebd7` (11 commits on `b8b84e67`). `integration` was `b8b84e67`, so the
merge was a fast-forward and the pre-merge subset ran on the same tree as the
post-merge tiers. No prior attempt on this review branch.

## What I verified

**Provenance (checks 1, 3, 5, 7).** Two values moved or were added:

- `blade_root_shoulder_to_pitch_arm_boss`, new, ±0.005 from 211395-007-A
  sheet 1 zone H8: `Ø 64.000 -0.025/-0.051` with `⊥ Ø0.01 A`, datum B. Rendered
  the sheet myself. The frame is there, B is the Ø 64 journal, and A is the
  flange face (`⏥ 0.025`) that the journal rises from, which is the shoulder
  the arm's face A sits on. A Ø0.01 orientation zone read as a 0.005 radius is
  the same reading as its neighbours. `traced` is honest. The PDF re-hashes to
  `073a4f0d…`. `runs` lists exactly the one run whose input sha matches
  (`data/runs.jsonl`).
- `blade_root_boss_to_outboard_bearing_seat` now carries 216332's ⌖ Ø0.08 A B
  as ±0.04, `traced`. Its source_ref is the retired
  `blade_root_bearing_to_pitch_arm_boss`'s, byte for byte. The PDF re-hashes to
  `e17fb141…`. It is cited once: the inferred twin
  (`blade_root_bearing_to_pitch_arm_shoulder`) is gone.
- No invented numbers. No standard-part dimension was added. Both exports still
  point into drawing-checker's inbox, the known repo-wide pattern.
- The lesson says the inboard bearing seats in the Ø 92.030 bore and that the
  Ø 79.55 / Ø 76.05 faces belong to the 214508-003 seal ring (item 3). That
  agrees with the node's own citation (212966-006 sheet 4 DETAIL F) and with
  the SECTION A-A shot: item 3 sits between item 2 and the KP52. No gap was
  entered for the seal ring, which is right: it is no term.
- Check 2 (signs): no new stack terms. The fold is the propagation's, and I
  re-derived its outputs (below). Check 4: the composed study reports WC and
  RSS per stop, and no verdict reads them. Check 6: n/a, no castellated
  hardware.

**The arithmetic, re-derived on my own scratch root** (`data/scratch/rvbl1211/a`,
all eleven builders from `a269ebd7`, every stamp `dirty: false`):

- −7 is ±3.661216 / ±1.099303 and +72 is ±2.135303 / ±0.459203, 5 open at each.
  This matches the lesson.
- Every per-row figure the lesson tabulates matches to 6 dp at both stops.
- `gaps_by_reason`: no_rule 2, unresolved_loop 1, contact_no_closed_form 1,
  no_value 1, as the lesson says.
- `joint_lines.blade_hinge` is framed by `blade_outboard_bearing_bore` (x 176.20)
  and `blade_inboard_bearing_outer_race_od` (x 105.37), span 70.8345.
- Hit list: 264 → 261 v2 lines. The signed count (192 → 190) was not
  re-derived.
- Hand checks: `0.031863 ≈ 57.2958·2·0.01858/66.81` and
  `0.020588 = 0.011581·0.04/0.0225` both hold.
- `JointLine.twists`: the tilt is `n×(Δ)/span`. The cross-product identity
  makes it carry the far support's perpendicular shift exactly.

**Handoff deliverables.**

- (1) The bearing nodes already existed, so no binding was needed.
- (2) There are two fits, and the inboard one is held by the new `ruled_zero`
  fit reading.
- (3) The hinge is a line on both sides. The base side is read per datum.
- (4) The joint node is out of v2. No binding was retracted because v1 still
  draws it, and the lesson says so.
- (5) `FIT_ROLES` is a module constant, refused on a two-part node, and
  projected.
- (6) The boss row and the clocking clearance both derive.
- (7) The 13 rows each have a value. The four named issues carry `handoff:` and
  dated addenda. The axial-route issue is reopened, with its `handoff:` removed.

**Pictures (DoD).**

- The section with both supports and the line.
- −7 and +72 charts before and after.
- The page header and four opened rows.
- Renders of the two sheets.

The DoD asked for all thirteen rows open to their evidence on the page; four are
shot (nit).

## Tests

- **Pre-merge risky subset** (same tree as the merge, a fast-forward), 16 files,
  `1029 passed, 16 skipped`. The files: topology, body_propagation, zone_rules,
  kinematic, model_view, topology_projection, topology_map, feature_dof,
  rebuild_projections_script, architecture_inventory, js_vocabulary_is_generated,
  js_python_vocabulary, claims_registry, tolerance_stack,
  viewer_readme_doc_facts and viewer_projection. The skips are `[real]` checks
  on master's projections.
- **`[real]` propagation re-pointed** at the scratch root with a pytest plugin:
  `tests/test_body_propagation.py tests/test_zone_rules.py` gave **184 passed,
  0 skipped**, including the new `test_real_the_blade_hinge_…`.
- **Fast tiers:**
  - `node apps/viewer/run_tests.cjs --repo …/rvbl1211/a` gave **645/645**, `[real]` armed.
  - `node apps/annotate/run_tests.cjs`, with the scratch `topologies.json`
    copied into the worktree and then removed, gave **346/346**. Both `[real]`
    checks ran; the tactical's 344 had skipped them.
- **Default tier, post-merge, review worktree, run alone:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rs`.
  - `2 failed, 3294 passed, 26 skipped, 5 deselected` in 736 s.
  - The two failures are the documented worktree wrappers
    (`test_viewer_js_suite_is_green`, `test_annotate_js_suite_is_green`), both
    green armed above.
  - The 26 skips are the `[real]` checks on master's projections, which the
    re-pointed run covers, plus the callout-link log and one uninstalled fixture.
  - The run was **over budget by 2m16s**. The ledger row is recorded and
    appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - This repo's conftest prints no contention header lines.
- **Whole browser tier and witness gate:** see "Post-merge tiers" below (one suite red: the blocker).

The tactical record is consistent with the diff: a full run with counts,
fixes, and re-runs of the touched files. Its witness run was 16/16 `--only`.

## Post-merge tiers

- **Whole browser tier**, `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/rvbl1211/a`:
  **55/56 suites, exit 1**, slot wait 0 s, `node_modules` armed. The runner
  recorded its own ledger row for tree `706ed1ca`; it notes HEAD moved to
  `186192d8`, which was my docs-only commit. The red suite is
  `the map (the counts on both models, the one selection on four surfaces, the view)`
  at 30/32. The previous review's whole tier, on this branch's base
  `b8b84e67`, was 56/56
  (`REVIEW_20261211_the_pitch_plate_is_worked_down_the_hit_list.md`). Both red
  sub-checks name the node this handoff retired, so they belong to this diff.
  See the blocker.
- **Witness gate**, `node scripts/run_mutation_witness_tests.mjs --repo …/rvbl1211/a --changed-since b8b84e67 --budget-min 10`:
  **30/30 witnessed, 0 left to the sweep**, 2m10s, exit 0.

## Findings

### Blocker

1. **Two `[real]` map checks go red, because the map no longer draws a joint
   between the hub and the blade.**
   - *Location:* `scripts/run_viewer_browser_tests.mjs:4239-4316` and `:4373-4378`.
   - *What fails:*
     - "the hub to blade joint is the model's rotary joint: the map draws its
       rotary symbol, its hover says so, and the tree's joint row reads rotary"
       measured `{"symbol":null,"title":null,"tree":null}`.
     - "a part's row hovered in the tree lights … the interfaces to its
       neighbours as touching" expects `interface:hub_blade1_root_bearing_bore`
       to be hot.
   - *What's wrong:* both checks read `hub_blade1_root_bearing_bore`, which v2
     no longer has.
     - Since this merge, v2's map and tree show no rotary joint between the hub
       and the blade at all. The hinge exists only as `joint_lines` in the
       sensitivities projection.
     - The tactical fixed the fast-tier pin that named the node (the resolver
       check in `apps/viewer/tests.js`). It did not grep the browser runner:
       `git grep -n hub_blade1_root_bearing_bore -- scripts` finds both checks.
     - It ran no browser suite. Its record says "No browser suite was added or
       changed", but a suite reading the model it changed was broken.
   - *Why it is not an inline fix:* what replaces these checks is a decision
     about designed behaviour. One option is to assert the two bearing fits
     stand for the joint. The other is that the map should draw the hinge as
     the line through them, which is page work the handoff fenced to the page
     handoffs. A renamed guard also moves `DECLARED_GUARDS` and its witness
     specs.
   - *Fix:*
     - Re-point both checks at what v2 now draws for the hub-to-blade joint,
       for example the two fits
       `blade_root_outboard_seat_in_bearing_bore` and
       `blade_root_inboard_race_on_outer_raceway`. Move their specs and the
       browser pin with them.
     - If the map should draw the hinge itself, file that as an issue for the
       page handoffs.
     - Run `--only "the map (the counts on both models"` against a root built
       from the branch.
   - *Also check:* the other hits of that grep read v1, where the node still
     exists, and their suites were green: the sweep-tree Pick at `:10121` and
     annotate's `run_tests.cjs:7430`. The `tests/debug_*.mjs` hits are hand
     tools.

### Should-fix (filed, not fixed)

1. **`hub_main_bearing_bore_to_tan_link_mount_fasteners` closes as a silent
   0.000.**
   - *Location:* `tolerance_stack/body_propagation.py` `datum_placed`
     (second loop), and the row in `sensitivities.json`.
   - *What's wrong:* the row was open (`locates_no_joint`). It now derives
     `first_order` 0 at both stops, with only the MMC note. The pattern's zone
     is one hole's tube, so the pilot and the seat hold every freedom in it.
     The pattern's clocking about the hub's axis (what ⌖ A B C bounds against
     C, and the one freedom the pattern holds in `seat_pilot_pattern`) is
     never read. The lesson states this ("the row says zero, not a gap"), but
     the row does not, and the open count fell by one for it.
   - *Why it is not a blocker:* no number was invented. The zero is right for
     every freedom the zone carries, and the limit is the long-standing
     one-hole reading of a pattern, which the lesson declares.
   - *Fix:* a gap naming datum C, or a note or qualifier on the row. Filed with
     `audience: strategy`:
     `ISSUE_20261212_the_mounts_fastener_pattern_row_derives_zero_with_its_clocking_unread_and_says_nothing.md`.

### Nits

- **The scope fence was crossed, for forced reasons.**
  - *Location:* `apps/viewer/` (`tests.js`, `topology_fixtures.js`,
    `README.md`, and a comment in `views/topology.js`).
  - *What's wrong:* the handoff fenced `apps/viewer/` off. Each of these edits
    is a pin that pairs against the builder (`fit_role`, the 190-node total,
    the renamed resolver check). The lesson lists them and warns they may
    conflict textually with the two page handoffs.
  - *Fix:* none needed. Whoever merges those handoffs takes both sides.
- **The `ruled_zero` fit only applies when an end's diameter is missing**
  (`zone_rules._fit`, `if missing and ruled`). A fit that Jeff ruled zero
  whose two ends both cite a diameter would fold the clearance and ignore the
  ruling. No such fit exists today.
- **The DoD's "thirteen rows, each open to its evidence"**: four were
  screenshotted.

## Checklist maintenance

`docs/prompts/REVIEW_AGENT.md`: a second shape is added under "A `derived`
status whose number the next reader must not fold". It covers a row closed to
zero because the freedom its callout bounds is no freedom of its zone.

## Found on arrival

Nothing. The review worktree was clean.

## Verdict

**REQUEST CHANGES.** There is one blocker: the merged tree reddens the map's
browser suite. Everything else holds up:

- provenance is honest and nothing was invented;
- every figure in the lesson re-derives to 6 dp;
- the default tier, both armed fast tiers, the re-pointed `[real]` propagation
  tests and the witness gate are green.

`integration` was **not** moved. The review branch carries the fast-forwarded
handoff plus this report, the issue and the overlay entry. The should-fix is
filed. Rework is the blocker alone. The re-review needs only
`--only "the map (the counts on both models"` on a rebuilt root, plus the
witness `--only` for any moved spec.

## Note for the next reviewer

- **Before trusting "no browser suite was added or changed"**, run
  `git grep` over `scripts/run_viewer_browser_tests.mjs` for every id the diff
  removes. A retired node is read by the `[real]` browser checks too.
- **My scratch root** is `C:/workspace/tolstack/data/scratch/rvbl1211/a`. It
  was built from `a269ebd7`, has every stamp clean, and the contacts were
  rebuilt. It is reusable with `--allow-older-tree`.

## Re-run 2026-12-12 (round 2)

Round 1 was REQUEST CHANGES with 1 blocker. It is closed below.

I reviewed `fe7f3120`, one commit on `a269ebd7`, and merged it into the review
branch as `a0d27f6f` with no conflicts. `integration` had not moved.

**The blocker is closed.**

- The rotary-joint check is renamed "[real] the blade's hinge is its two
  bearing fits…". It asserts four things:
  - no interface joins `hub` to `blade_root`;
  - both fits join `base`+`blade`;
  - each wears `pin_in_bore` with "a boss in a bore" on hover;
  - each reads "pin in bore" in the tree's joint row.
- The hub-row hover check now expects the hub's two shrink fits to light as
  touching.
- The old spec is removed and a new one written. Its two mutations are ones
  the new check can see. The old ones could not reach an edge-stated fit, and
  the lesson explains why.
- `DECLARED_GUARDS.browser` keeps 861 / 834, and its names digest moved.
- The page question, whether the map should draw the hinge itself, is filed
  with `audience: strategy`:
  `ISSUE_20261212_the_map_draws_no_hinge_between_the_hub_and_the_blade.md`.
  The frontmatter is complete. The lesson's round-1 section is appended as
  `M`, and the earlier text is intact.

**Runs, on the round-1 scratch root.** The rework changes no projection
input.

- `node scripts/run_viewer_browser_tests.mjs --repo …/rvbl1211/a --only "the map (the counts on both models"`
  gave **32/32**. The hinge reads
  `{"symbol":"pin_in_bore","title":"… — a boss in a bore","tree":"pin in bore"}`
  on both fits.
- `pytest -q tests/test_mutation_witnesses.py tests/test_claims_registry.py`
  gave **89 passed**.
- Witness gate,
  `node scripts/run_mutation_witness_tests.mjs --repo …/rvbl1211/a --changed-since a269ebd7 --budget-min 15`,
  gave **4/4 witnessed**, 0 left to the sweep, in 11m02s.
- The other 55 browser suites were green in round 1's whole tier, and the
  rework touches only the map suite's code. The default tier was not re-run:
  the rework changes test tooling and docs only, and
  `tests/test_mutation_witnesses.py` covers the guard digest it moved.

**Unchanged from round 1:**

- the should-fix (the fastener row's silent zero), already filed;
- the nits: four of the thirteen rows shot, and the `ruled_zero` scope.

**Verdict: APPROVE (round 2).**

## Landing

`integration` was fast-forwarded locally, `b8b84e67..7f7405f4`, with
`git fetch . review/<slug>:integration`, and contains `handoff/<slug>`.

### Blocked actions

- `git push origin integration` was refused by the auto-mode classifier
  (`[Sensitive Information Leakage]`) and not retried. The local fast-forward
  is the landing. The push is left to the operator.
