# The study is composed from the features, and a row opens (2026-12-04)

Handoff `the_study_is_composed_from_features_and_a_row_opens`, scope rows S8,
S13 and S14 of `docs/SCOPE_end_stop_feature_solver.md`.

**The short answer.** "Blade pitch at the end stops" now totals from the
feature layer, through the one `fold()`, beside the first cut. Nothing in the
composed total is attached by hand. It is smaller than the first cut at both
stops, because three of the first cut's stack rows cannot be derived yet; the
six rows the first cut never valued add back about a tenth of a degree at −7.
The low stop's check moves from −0.442 to −0.129, still marginal; the feather
stop's from +1.140 to +1.314, a pass. Both are budgets: 25 rows and the hub
chain are missing from the composed total.

All numbers come from a scratch root, `data/scratch/comp1204/data/` (a copy of
the last review's root, `hub1204`, with Jeff's log through event 0200),
rebuilt from this branch. Jeff's own `data/` was read and never written.

## The two totals and the two checks

Degrees of blade pitch about the sweep's nominal (72.001 and −6.992).

| stop | first cut, worst / RSS | from the features, worst / RSS | rows derived (term + zero) / gap | gap rows' first-cut figure | S461-261 check, first cut | S461-261 check, from the features |
|---|---:|---:|---|---:|---|---|
| +72 (feather) | ±0.861 / ±0.299 | **±0.686 / ±0.245** | 29 (14 + 15) / 25, and the hub chain | ±0.312 (3 of the 25 have one) | at least +70: pass, margin +1.140 (RSS +1.701), budget | **pass, margin +1.314** (RSS +1.755), budget |
| −7 (low) | ±2.434 / ±1.039 | **±2.121 / ±1.008** | 29 (18 + 11) / 25, and the hub chain | ±0.432 (3 of the 25 have one) | at most −5: marginal, margin −0.442 (RSS +0.953), budget | **marginal, margin −0.129** (RSS +0.984), budget |

"Zero" is a derived row whose worst case there is nought: 11 held fits (a
press fit, a ball joint with no play) at both stops, plus the four travel-stack
rows at +72, whose faces do not meet the feather contact. No row is
`locates_no_joint` without a contact, so the composition's own gap word for
it is unused today.

## Which rows moved the total, largest first

Composed minus first cut, degrees, worst case.

| row | −7 | +72 | why |
|---|---:|---:|---|
| `tan_link_mount_overall_height` | −0.1728 | −0.1249 | gap `no_footprint`: the face is a ring that does not fill its rectangle |
| `piston_body_flange_to_top` | −0.1728 | −0.1249 | gap `unreached`: a v1 edge; v1 never attaches the piston body to the plate |
| `piston_body_shoulder_to_top` | −0.0864 | −0.0624 | gap `unreached`, the same |
| `pitch_arm_bolt_in_link_bore` | +0.0279 | +0.0273 | new: the bolt's clearance in the arm's link bore, a fit the first cut folds no band for |
| `pitch_arm_bore_to_clocking_holes` | +0.0257 | +0.0257 | new: ⌖ Ø0.03 A B turns the arm, all tilt, over a 50.98 mm lever |
| `tan_link_mount_height` | +0.0138 | +0.0246 | ⌖ Ø0.2 A B is a disk across the bore; the first cut took its Z component alone |
| `pitch_link_lower_inner_race_on_bolt` | +0.0200 | +0.0196 | new: the race's clearance on the bolt |
| `pitch_link_upper_inner_race_on_bolt` | +0.0200 | +0.0196 | new, the same |
| `tan_link_lower_inner_race_on_mount` | +0.0059 | +0.0093 | new |
| `tan_link_upper_inner_race_on_bolt` | +0.0041 | +0.0065 | new, all tilt |
| `pitch_plate_link_flanged_bushing_height` | +0.0018 | +0.0053 | one support of the bolt held at two places: its shift alone, both components |
| `pitch_plate_tan_link_flanged_bushing_radius` | −0.0002 | −0.0002 | |
| `pitch_arm_bore_to_link_bore` | −0.0000 | −0.0000 | |

Every other derived row equals the first cut to 1e-6, including the six stop
rows S9 derived.

**Rows that differ by more than a factor of two.**

- `tan_link_mount_height` at +72: 0.0487 against 0.0241 (2.02x). At −7 it
  is 1.80x. The callout is a position of an axis, ⌖ Ø0.2 A B: a disk of
  radius 0.1 across the bore. The first cut folded one coordinate of it (the
  CAD Z component of the mount's ball centre) as a band; the layer folds the
  disk, whose worst azimuth reaches further. The first cut's note already
  said its second in-plane component was left out.
- The six "new" rows above: the first cut has no figure, so the ratio is
  unbounded. Each is a fit or a callout the first cut could not attach to one
  sweep column (a clearance, a turn of the arm).
- The three gaps: the layer has no figure.

## What is past first order, re-solved (deliverable 3)

**No row of the composed study is past first order** (0 of 29 derived; the
largest joint travel is the tangential link mount bore's 0.10 mm, the
largest driver change the general profile's 0.5 mm). So no row prints a re-solved figure, and the total
uses the linear figures throughout. That is a measured fact of today's data,
not a skipped step; the work of printing one when a row is flagged is filed
(see "Filed").

As a check on the composition itself, five of its largest rows were
re-solved by hand through `python -m linkage.resolve` (linkage master
`64aa201`, run `vpa-pitch-p2-20261105-204957`), each at its worst deviation
at 1x and 2x. linkage's own linear prediction equals the layer's figure to
every printed digit, and the re-solve agrees:

| row | stop | linear | re-solved | gap |
|---|---|---:|---:|---:|
| `pitch_plate_link_flanged_bushing_height` | −7 | 0.157368 | 0.157101 | −0.17 % |
| | +72 | 0.154195 | 0.154323 | +0.08 % |
| `pitch_arm_bore_to_link_bore` | −7 | 0.102290 | 0.102176 | −0.11 % |
| | +72 | 0.100216 | 0.100270 | +0.05 % |
| `tan_link_mount_height` | −7 | 0.031066 | 0.030955 | −0.36 % |
| | +72 | 0.048679 | 0.048521 | −0.32 % |
| `pitch_arm_bolt_in_link_bore` | −7 | 0.027854 | 0.027846 | −0.03 % |
| | +72 | 0.027290 | 0.027294 | +0.01 % |
| `pitch_link_lower_inner_race_on_bolt` | −7 | 0.019986 | 0.019982 | −0.02 % |
| | +72 | 0.019584 | 0.019586 | +0.01 % |

Tools kept under `data/scratch/comp1204/`: `tools/mkcases.py`,
`resolve/cases.json`, `resolve/out.json`.

**Gotcha, cost one false alarm.** A lever's `moves` are in the as-modelled
(CAD) frame. linkage's parameters are in the sweep's own frame, and the
blade's is 72 degrees about X from CAD (`body_maps.blade.rotation`). Sent
as-modelled, the bolt row "re-solved" to 0.0086 against 0.0279, every case
`ok`. Rotated by the body map's transpose, the two agree. The S7 tools did
this; mine did not at first.

## The cells that read "no value" and "no band on file" (deliverable 5)

Counted on the merged grid, per stop (the counts are the same at both). Of the
45 linkage rows, **26 read "no value"** in each of nominal, min and max (78
cells), and the same 26 carry the "no band on file" mark. None is a figure the
first cut has and fails to print: each is a row the first cut cannot fold.

| first cut's reason, as the row says it | rows | the features |
|---|---:|---|
| a fit between two cited diameters: its zone is the fit rule's | 9 | 5 derived (the bolt's and four races' clearances); 4 gap: `other_occurrence`, `no_frame`, `unframed_support` twice |
| a press fit by Jeff's 2026-12-02 ruling | 6 | held (zero) |
| a fit between two cited diameters, and it turns the arm | 2 | gap `no_pattern_radius` |
| not yet read from its drawing or datasheet | 2 | gap `no_frame`, `faces_disagree` |
| a press fit (215175-A note 3) | 1 | held |
| a fastener's straightness per inch (NAS6304U10D, NAS8703DU8, NAS1153E14D) | 3 | gap `no_value` |
| banded on 215071-C, but it turns the arm | 1 | **derived, 0.0257** |
| 215735-A gives this edge a squareness, not a place along the bolt | 1 | gap `class_mismatch` |
| the slide's tilt is the two-support rule's | 1 | gap `no_ring_span` |

**The fix.** Six of the 26 hold a figure from the features that the page did
not show (`pitch_arm_bore_to_clocking_holes` and the five clearances). Their
contribution cell now prints it, muted and italic, with "from the features:
the first cut has no band for it" on hover, and the "no band on file" mark is
gone from them. The seven held rows print ±0.000 the same way. The
nominal/min/max cells keep "no value": a zone is not a band about a nominal,
and printing one there would read as the first cut's.

## The page (deliverable 4)

Looked at with vision at 3840 x 2160 on port 8871, serving this tree's apps
and the scratch root (`tools/drive.mjs`, copied from S9's).
`shots/the_study_is_composed_from_features_and_a_row_opens/`:

- `1_page_header.png`: the strip carries the first cut's two checks and,
  under them, the two from the features. The table under it reads: stop,
  first cut, from the features, not derived yet ("25 rows · 1 chain (first
  cut ±0.312)"). Hover on a figure gives its RSS. Hover on the last cell lists
  every missing row by name with its reason in words.
- `2_tilt_led_row.png`: `pitch_arm_bore_to_clocking_holes`. Its total
  is ±0.026 at both stops: shift ±0.000, tilt ±0.026, first cut none. The
  callout is ⌖ Ø0.03Ⓛ A B, its zone "0.015 at each piece", bound by Jeff, over
  a 50.98 mm lever.
- `3_two_support_row.png`: `pitch_arm_bore_to_link_bore`, rule `two_supports`.
  It reads ±0.102 / ±0.100, all shift, first cut the same, bound by Jeff.
- `4_stop_row.png`: `gas_spring_mount_flange_to_end_stop`, the general
  profile. It reads ±0.864 at −7 and zero at +72. Its lever is the contact
  ring's radius, 27.392 mm.
- `5_hover_gap_row.png`: a gap row under the pointer. The Preview follows the
  hover. It shows the reason ("its surface is not bound") and the first cut
  only, not a table of dashes.

**Click-around, before the checks.** I opened and closed the stop-position
groups, clicked rows in each body, hovered gap rows, and let the Preview
return to the frozen row. The page logged no console errors. Three things
were changed on the way:

- The composed checks first printed −7 before +72, against the strip's +72,
  −7. They now follow the first cut's order, and so does the totals table.
- A shift of −9e−21 printed as "±−0.000".
- The figures table first sat below the drawing crop, a screen down. It now
  sits above it.

"The callout as a crop on hover": the Preview already shows the row's crop
under the figures and follows the pointer. No second crop was added.

## Decisions taken without Jeff (each reversible)

1. **The rail order is swapped**: the sensitivities build first, folding the
   first cut themselves from this tree, and the kinematic projection composes
   the study from them. The first cut, read in-process, was identical to the
   one read from the projection on every edge.
2. **A zone's worst case is one unit-zone `Term`.** The layer states one
   number for worst case and RSS over a zone, and so does the fold.
3. **A gap's first-cut figure is folded too**, the same way, so "the first
   cut's ±0.312 for them" is a fold and not a sum.
4. **"Where its direction came from"** is read from the binding log's
   projection. "Bound by Jeff" means any event behind the frame's fit is a
   person's. "Chosen by an agent" means every event is a standing proposal.
   "From its mate" and "no surface" are the frame's own source. Today: 37
   statements Jeff's, 1 an agent's, 16 from a mate, 2 none.
5. The lever arm printed is the longest arm from the feature to a joint it
   moves, or the stop contact's radius. For a two-support bore it is near
   zero (the joint sits in the bore). The span that bounds its tilt is in the
   zone's words.

## Filed

`docs/issues/ISSUE_20261204_a_past_first_order_row_has_no_resolved_figure_on_the_rail_and_the_sheet_needs_three_things_the_page_lacks.md`.
It covers the re-solve onto the rail for a flagged row, and what the sendable
sheet needs: the 25 gaps in words, grouped; the exclusions by name; one line
of provenance.

## Sites

- **Reaches:** the v2 study's kinematic projection (`composed`), its header,
  its grid's contribution cells and the Preview of any of its rows.
- **Does not reach:** v1's study. Its feature layer is not built, so it reads
  `composed.status: absent` and the page shows nothing new. The range between
  the stops is also left out: the composition has no range yet.
- **A pose off a stop:** the grid's features figures are hidden there (they
  are a stop's), the same as the stop-position rows.

## Verification

- **Default tier, in the worktree, on the final code** (`8c76c9a9`; the one
  later commit changes only `tests/test_kinematic.py`'s fixture):
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider --deselect tests/test_viewer_js_suite.py --deselect tests/test_annotate_js_suite.py -rs`.
  **3126 passed, 20 skipped, 6 deselected in 585 s**, recorded on the
  suite-time ledger (inside budget). The two JS-suite wrappers are
  deselected, red in a worktree by design. The skips: 11 `[real]` frames and
  sensitivities readers and 8 contact-suggestion checks, all reading the main
  checkout's projections, which master built (`151443f7`); and 1 mesh not
  installed.
- **Those `[real]` readers, against the scratch root built from this branch**
  (a pytest plugin re-points `tests/test_body_propagation.py`'s and
  `tests/test_zone_rules.py`'s data paths): **129 passed, none skipped.**
- **The scratch root** `data/scratch/comp1204/` was rebuilt from this branch:
  every builder with `--data-root`, contact suggestions included. The
  projections the tiers read are stamped `8c76c9a9`, clean.
- `node apps/viewer/run_tests.cjs`: **526/526**, `[real]` tier skipped
  (worktree). With `--repo C:/workspace/tolstack/data/scratch/comp1204`:
  **625/627**. The two reds are the fixture-shape pairings for crops'
  `by_topology_node` and topology nodes' `size*` keys. Neither is this
  branch's: both are open on integration as
  `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`
  and `ISSUE_20261202_the_viewer_fixtures_lack_the_node_size_keys_the_size_handoff_added.md`.
- `node apps/annotate/run_tests.cjs`: **333/333**.
- **Browser tier:** no browser suite was added or changed, so none was run.
  The page was walked by hand instead (above).
- **Witnesses.** The runner was run with `--repo <scratch root>` and an
  `--only` for each of the four Python specs: **5/5 witnessed in 19 s**,
  after one test fixture was fixed. The first run found the builder test
  could not tell "gaps with a first-cut figure" from "all gaps".
  - The three fast specs read "red before the mutation" there: the root's
    `[real]` tier is red from the two drifts above, so the clean run is red.
  - Each fast spec was proved by hand instead: its find/replace applied, the
    fast tier run, the file restored. **3/3 witnessed**, each by exactly
    its own test going red.
  - The review's `--changed-since` gate will see the same "red before" on
    those three until the two fixture issues land.
- **Not run here:** the default tier in the main checkout after
  `scripts/rebuild_projections.ps1`. The main checkout is on master, so a
  rebuild there would build master's code into the projections Jeff's page
  serves. That run is the review's, after the merge, when the rail runs in
  its new order (sensitivities, then kinematic).

## Re-run 2026-12-04: review round 1

`REVIEW_20261204_the_study_is_composed_from_features_and_a_row_opens.md`
(review branch) asked for one blocker and two should-fixes.

1. **Blocker: the composed checks read PASS and MARGINAL with 25 rows and a
   chain missing.**
   - `VA.kinematicComposedVerdicts` now marks a composed stop `incomplete`
     whenever it has gap rows or declared gaps. The hover starts "25 rows and
     1 chain not derived yet — …", in the same shape as the first cut's.
   - All four lines of the strip now read incomplete
     (`shots/…/6_round1_header_and_stop_row.png`).
   - A fast assertion pins it both ways: holes give `incomplete`, and a stop
     with none reads its check's own verdict.
   - The lesson's opening is wrong to call +72 "a pass": it is a budget with
     a positive margin.
2. **A first-cut figure of exactly 0 read "none".**
   - `_composed_row` keeps 0 as 0, and `gap_first_cut_count` counts any row
     whose figure is not absent. A fixture row and a mutation pin it.
   - The review's example is a different case. `gas_spring_mount_flange_to_end_stop`
     at +72 has no first-cut entry at all: the travel stack is the −7 stop's
     only. So its "none" is true, and it still reads so.
   - The rows the fix does change are the ruled-zero ones, whose first-cut
     contribution is 0.0. They now print ±0.000.
3. **Nothing paired the `composed` block with the page.** Two `[real]` checks
   now do:
   - **Viewer:** the header's cells and the composed verdicts come from the
     live block, a verdict is incomplete exactly when its stop misses
     something, every grid row has its composed row, every reason and
     direction has words, and every derived row carries a shift and a tilt.
     A composed row the grid does not show must be a zero there (the four
     travel rows at +72).
   - **Python** (`test_body_propagation.py`): every first-cut edge is a
     composed row, and the stop's worst case and RSS are the sum and the
     quadrature of its rows'. The gaps' first-cut figure is the fold of theirs.

**Not done: the two nits.** One is a `locates_no_joint` statement dropped
beside other derived statements; the other is the gap word for "no result at
this stop". The reviewer checked that neither occurs on today's data. They
remain as noted in the review.

**A guard that cannot be witnessed.** The Python `[real]` composition check
has no mutation spec. Any mutation of `tolerance_stack/kinematic.py` makes the
frames projection read as built from another tree, so the check skips instead
of going red. That was measured by hand, with a re-pointing plugin. Python
guards are not censused, so nothing else needed changing.

### Verification, round 1

- **Default tier, worktree, at `befa5738`:** the same command as above.
  **3126 passed, 21 skipped, 6 deselected in 658 s**, OVER BUDGET by 0m58s.
  - It is recorded on the ledger and appended to
    `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - The extra skip is the new `[real]` Python check, which reads the main
    checkout's master-built frames.
- **The scratch root, rebuilt from `279fd479`.** It skips contact
  suggestions, whose inputs are unchanged.
  - Python `[real]` readers, re-pointed: **130 passed**.
  - `node apps/viewer/run_tests.cjs --repo <root>`: **626/628**. The two reds
    are the same two fixture drifts filed on integration.
  - Plain fast tier: **526/526** (the new check is in the `[real]` tier it skips). Annotate: **333/333**.
- **Witnesses.**
  - The runner witnessed the two changed Python specs
    (`…composed-stop-folds…`, now with the zero mutation, and
    `…builder-carries…`): **4/4 mutations**.
  - The four fast specs, the new `[real]` one included, were proved by hand
    against the root: each mutation reddened its own test alone. **4/4.**
  - The fast census pin is now 628.
- **Page:** a new header shot was taken. It logged no console errors.
