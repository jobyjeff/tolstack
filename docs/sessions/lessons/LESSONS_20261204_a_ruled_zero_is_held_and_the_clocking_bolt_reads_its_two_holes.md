# LESSONS 2026-12-04 (run 2026-12-08) — a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes

## What landed

- `zone_rules._structural`: a citation that is `confidence: ruled` (`stack.RULED`,
  new, checked against `CONFIDENCES` at import) and quotes no callout goes to
  `_ruled`. A band that is zero on both sides becomes the new rule row `ruled_zero`:
  `Held` on the far feature's class freedoms, with the ruling as its citation
  and `ruled` as its confidence. A ruled band that is not zero stays a
  `no_callout_text` gap, and its detail says so. A far feature with no class
  is a `no_frame` gap, because a held zone has to name its freedoms.
- `zone_rules._pattern`: holes with no `pattern_radius` whose record is a
  cylinder in two or more pieces are read as `two_supports`
  (`_two_pieces(clearance / 2, …)`), the same reading as a pin in a bore of
  two pieces. Otherwise the `no_pattern_radius` detail now says what the holes
  are (`_what_the_holes_are`), never "its frame's source is …".
- Rule row and two paragraphs in `docs/DAG_TOPOLOGY.md` ("A callout is a
  zone"); SCOPE S8/S11 counts; PROVENANCE row for `stack.py`.
- Tests: five hand cases (the ruled zero, a ruled non-zero band, a pattern on
  two pieces, and a pattern with no radius in two variants), plus a `[real]`
  check that every ruled structural edge the study reaches is held. Two python
  witness specs, both WITNESSED.

## Before / after (scratch root `data/scratch/rz1204`, Jeff's log copied at 201 files)

Before = this branch's base (`1bd9a952`). After = the committed tree, rebuilt
end to end (`data/scratch/rz1204.build.log`).

| | before | after |
|---|---|---|
| composed header, both stops | 25 rows · 1 chain | **16 rows · 1 chain** |
| −7 composed | ±2.121 WC, ±1.008 RSS, 18 terms, 11 zero, 25 gaps (first cut ±0.432) | ±2.121, ±1.008, 18 terms, **20 zero, 16 gaps** (first cut ±0.432) |
| +72 composed | ±0.686 WC, ±0.245 RSS, 14 terms, 15 zero, 25 gaps (first cut ±0.312) | ±0.686, ±0.245, 14 terms, **24 zero, 16 gaps** (first cut ±0.312) |
| composed checks | both `incomplete`, 25 rows not derived | both `incomplete`, **16 rows** not derived; margins −0.129 / +1.314 unchanged |
| sensitivities summary | 29 derived, 25 gap (11 held); `no_callout_text` 9, `no_pattern_radius` 2 | 38 derived, 16 gap (20 held); `no_callout_text` 0, `no_pattern_radius` 1, `unresolved_loop` 1 |
| `debug_zone_rules.py` | 9 `no_callout_text` gaps | 0; 11 gaps in all (`no_pattern_radius` 1) |

**No total moved.** That is expected for the nine ruled rows, which add zero.
The clocking rows did not move a total either, because neither one
propagates yet (below). The first cut still carries both of them.

Screenshots: `shots/a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes/composed_head.png`
(the header, frame 2) and `composed_row.png` (`pitch_link_flanged_bushing_wall`
opened: ±0.000 at both stops, "zero, by ruling", "bound by Jeff"). That row's
heading reads "held by its fit", the page's word for any held qualifier, which
is wrong for a ruling. Filed as
`ISSUE_20261208_a_ruled_zero_row_reads_held_by_its_fit_on_the_page.md`
(`apps/` fenced).

## The clocking rows

**`pitch_arm_clocking_fastener_clearance` now has a zone, and the propagation
stops it.** The zone is `two_supports`, `axis_two_points` 0.0177 at each
piece, over a span of 66.81. The clearance is the arm's 2X Ø 6.35 ±0.01 max
(6.36) less the NAS6304U10D shank min (.2490 in = 6.3246), so 0.0354.

Hand check: 0.0354 / 66.81 = 5.30e-4 rad = **0.0304°** of turn, which is one
degree of pitch per degree. The same zone, put through the gradient of
`pitch_arm_bore_to_clocking_holes` (same record, frame and span; −57.2958 deg
per rad of `tilt_2` at both stops), gives **±0.03036° at −7 and at +72**. That
agrees with 0.0086° per 0.01 mm (the handoff's 0.0257° for the Ø0.03
position, scaled). Had the row propagated, each stop's worst case would rise
by about that much.

In the propagation the row is `unresolved_loop`: "clocking_bolts_nas6304u10d
is held by ['blade_root', 'pitch_arm'], in no shape the rules know". The bolts'
part has one pattern fit on each side, and `body_propagation`'s holding table
has no shape for that. Moving the zone onto the bolts' shank instead (how
`pin_in_bore` places it) gave the same gap, measured, then reverted.
`body_propagation.py` was fenced, so this is filed:
`ISSUE_20261204_the_clocking_bolts_held_by_two_patterns_stop_the_arms_clocking_row_in_the_propagation.md`.

**`blade_root_clocking_fastener_clearance` stays a gap**, now honestly
worded: "the holes are framed from their mate, which carries no pieces:
neither a pattern's radius nor two supports' span is measured". The root's
holes are framed across the fit from the arm's (`source: mate`, `size: null`).
Its clearance is cited (6.365 − 6.3246 = 0.0404). A binding of the root's own
holes that fits as one cylinder in two pieces would derive it with no change
here. Recorded as an addendum on
`ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`.

## Ruled edges that did not fit the zero case

None fell into the non-zero branch: every ruled v2 edge is 0 / 0 / 0. Of the
19 edges whose citation is `ruled`, 14 are structural (all `ruled_zero`), 4 are
ball joints (`_spherical`, already held), and 1 is a fit:
`blade_root_inboard_race_on_outer_raceway` (`pin_in_bore`). That fit reads its
clearance from its two nodes' sizes and never reaches `_structural`, so this
change does not touch it. Five of the 14 are not in the composed study's gap
list: the other inner-race rows already derive, or the study does not reach
them. The `[real]` check covers every one the study reaches.

## Gotchas

- The one-fold walker (`test_zone_rules_combines_no_element_values_outside_fold`)
  flags `dimension.max - dimension.nominal` even inside an f-string detail.
  Print the band's ends instead.
- A change to `tolerance_stack/stack.py` reddens `test_provenance.py` until the
  PROVENANCE row gets an "Amended again" clause.
- `filmstrip.mjs`: frame 0 is the state **before** the trigger, so
  `--frames 1` never shows what the trigger did. Use `--frames 2 --interval
  3000 --real-time`. A hover on a grid row that is out of the grid's scroll
  does nothing; scroll it into view and click it.
- The `fx1204` build script ran `build_kinematic_projection` before
  `build_feature_sensitivities`, the reverse of the rail's order since 12-04.
  Mine runs them in rail order.

## Verification record

- Default tier, worktree:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -rs --durations=15`
  took 600 s and gave **4 failed, 3129 passed, 22 skipped, 4 deselected**.
  - Two failures were the expected worktree reds:
    `test_viewer_js_suite_is_green` (no projection in the worktree) and
    `test_annotate_js_suite_is_green` (main checkout `topologies.json` built
    from master).
  - The other two were mine: `test_provenance` (fixed in `PROVENANCE.md`,
    10/10 since) and `test_the_issue_each_mutation_cites_is_in_the_tree`
    (this lesson, which the specs cite).
  - The 22 skips are `[real]` tests reading the main checkout's
    master-built projections, plus one install-dependent skip.
- The re-pointed `[real]` checks on the scratch root
  (`tests/test_zone_rules.py tests/test_body_propagation.py`, a plugin that
  re-points `FRAMES`/`DATA`) gave **136 passed, 0 skipped**.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/rz1204`
  gave **628/628 passed, 0 SKIP**.
- `node apps/annotate/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/rz1204`
  gave **333/333 passed**.

  > **Correction (review, 2026-12-08):** that total is not fully armed. The
  > annotate runner takes no `--repo` flag, so its two `[real]` checks
  > (`planStudyTrace over the real projection`, `face suggestions over the
  > live pitch-link joint`) read the main checkout's master-built
  > `topologies.json` and print `SKIP`; the total stays green. With the
  > scratch root's `topologies.json` copied into the worktree's gitignored
  > `data/projections/viewer/` for one run, the review measured **335/335**.
- `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack --only <both guards>`
  gave **2/2 witnessed** in 12 s.
- Not run: the browser tier (no browser suite added or changed) and the
  witness `--changed-since` gate (the review's).
