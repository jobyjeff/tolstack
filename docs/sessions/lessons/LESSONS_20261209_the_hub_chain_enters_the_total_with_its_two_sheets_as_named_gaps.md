# LESSONS 2026-12-09 — the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps

**Short answer.** The hub's chain is now 18 rows of the composed study at both
stops, beside the 54. The declared gap is gone. Every sheet the handoff named
is cited:

- MS27642-52 for the outboard bearing, on Jeff's ruling;
- 212475-003-B for the inboard outer race;
- 214936-002-A for the countersunk bushing.

One hub row derives a figure: the boss's squareness to F, which tilts the mount
face. It adds **±0.0221° at −7 and ±0.0211° at +72**. Two rows are held zeros
(the shrink fits). The other 15 are gaps, each with its reason.

The rows that matter most do not derive. These are the hub's datum chain (A to
F, and A to the bore) and both bores' places. In v2's base body the blade
hinge hangs from the boss by one open edge, so nothing those dimensions move
reaches a joint. The first cut folds the chain's four axial leaves, ±0.432° at
−7. The composed study names them as gaps carrying that figure. This is a
solver and model design item, so I appended it to the strategy issue that
already owns the hinge's two supports rather than widen this handoff.

## Before and after

Study `vpa_end_stop_v2_blade_pitch_at_the_stops`, degrees of blade pitch.

- **Roots.** `C:\workspace\tolstack\data\scratch\hcg1209\` (gitignored): copies
  of the main checkout's `inbox/`, `meshes/` and `projections/`.
  - `before/` was built from the branch base `0c6f1ec0`, clean.
  - `after/` was built from `f982a1c8`, clean. Later commits touch docs,
    issues and tests only.

    > **Correction (review, 2026-12-10).** They also touch
    > `docs/topologies/topology_vpa_end_stop_v2.json`, a projection input:
    > four edge `note`s lost their dates, and no value or band changed. The
    > review rebuilt every projection from the merged tree (`5491ba8f`) and
    > every figure in the tables below reproduced to the digit.
- **Tools** (under `tools/`): `build.sh`, which runs every builder, crops
  included; `table.py`, which prints the tables below; `probe.py`, which runs
  `edge_results` on named edges; `edit_model.py`, the model edit as run.
- **Not touched:** nothing was built or served on 8000, and Jeff's `data/` was
  only read.

| | −7 worst / RSS | −7 margin | +72 worst / RSS | +72 margin | rows (term / zero / gap) | declared gaps |
|---|---|---|---|---|---|---|
| composed, before | ±2.7949 / ±1.0587 | −0.8032 marginal | ±1.2786 / ±0.3575 | +0.7220 pass | 54 (−7: 29/20/5; +72: 25/24/5) | 1 per stop |
| composed, after | **±2.8170 / ±1.0589** | **−0.8253** marginal | **±1.2997 / ±0.3581** | **+0.7009** pass | 72 (−7: 30/22/20; +72: 26/26/20) | 0 |
| first cut, before | ±2.434 / ±1.039 | −0.442 | ±0.861 / ±0.299 | +1.140 | | |
| first cut, after | ±2.866 / ±1.064 | −0.874 | ±1.173 / ±0.342 | +0.828 | | |

- **The handoff's "before" is not this branch's base.** Its −7 ±2.1208 /
  ±1.0076 / −0.1291 and +72 ±0.6862 / ±0.2452 are trunk's 2026-12-09T03:54
  build. The four-rules and piston-body handoffs landed on integration after
  it. The base measured here, ±2.7949 at −7, is theirs (the piston lesson's
  "after" to the digit).
- **The composed stop is incomplete at both stops,** and so are both composed
  checks. 20 gap rows; the first cut's figure for them folds to ±0.432 at −7
  and ±0.312 at +72.

### What the hub rows that derived add

| stop | worst case | RSS |
|---|---:|---:|
| −7 | +0.0221 (±2.7949 → ±2.8170) | +0.0002 |
| +72 | +0.0211 (±1.2786 → ±1.2997) | +0.0006 |

All of it is `hub_spindle_to_tan_link_mount_face`; the two held fits add zero.

### The 18 hub rows

Shift + tilt = total at −7 and +72; "fc" is the first cut's figure where it
has one. Direction: whose binding the feature's frame stands on
(`direction_from`).

| row | sheet | −7 | +72 | direction |
|---|---|---|---|---|
| **The chain's line** (first-cut leaves) | | | | |
| `hub_main_bearing_seat_face_to_blade1_outboard_bearing_bore` | 212966-006 ⌖ Ø0.10Ⓛ A B C, ±0.05 | gap `locates_no_joint` (fc 0.0864) | gap (fc 0.0624) | agent |
| `hub_main_bearing_seat_face_to_top_bearing_flange` | 103.35 ±0.10 | gap `locates_no_joint` (fc 0.1728) | gap (fc 0.1249) | agent |
| `hub_top_flange_to_top_deck` | 18.00 ±0.05 | gap `locates_no_joint` (fc 0.0864) | gap (fc 0.0624) | agent |
| `hub_tan_link_mount_seat_to_top_deck` | 12.05 ±0.05 | gap `locates_no_joint` (fc 0.0864) | gap (fc 0.0624) | agent |
| **Beside the line** | | | | |
| `blade_root_outboard_seat_in_bearing_bore` | 213399-016-A Ø 82.515 ±0.010 in MS27642-52 Ø 3.2500 +0/−.0005 in: 0.012 to 0.045 loose | gap `no_pin` | gap `no_pin` | — |
| `blade_outboard_bearing_od_to_bore` | MS27642-52, ruled ±0.09017 | gap `no_callout_text` | gap | — |
| `blade_outboard_bearing_shrink_fit` | MS27642-52 OD in 212966-006 Ø 106.310: 0.027 to 0.078 tight | **zero** (held) | **zero** | agent |
| `blade_root_boss_to_inboard_bearing_race` | 211395-007 ⌓ 0.04 B, ±0.02 | gap `no_rule` (profile) | gap | — |
| `blade_root_inboard_race_on_outer_raceway` | Jeff's ruled zero | gap `no_pin` | gap | — |
| `blade_inboard_bearing_outer_race_od_to_raceway` | 212475-003-B ⌓ 0.040 B, ±0.020 | gap `no_rule` (profile) | gap | — |
| `blade_inboard_bearing_outer_race_shrink_fit` | 212475-003-B Ø 92.075 +0.020/−0.005 in Ø 92.030: 0.040 to 0.087 tight | **zero** (held) | **zero** | agent |
| `hub_main_bearing_seat_face_to_blade1_inboard_bearing_bore` | ⌖ Ø0.10Ⓛ A B C, ±0.05 | gap `locates_no_joint` | gap | agent |
| `hub_main_bearing_bore_to_blade1_outboard_bearing_bore` | the same, from B | gap `locates_no_joint` | gap | agent |
| `hub_main_bearing_bore_to_blade1_inboard_bearing_bore` | the same, from B | gap `locates_no_joint` | gap | agent |
| `hub_blade_axis_offset` | **named gap**: 212966-006 ties the Ø 215.900 boss to none of its datums | gap `no_value` | gap | — |
| `hub_spindle_to_tan_link_mount_face` | 212966-006 ⊥ Ø0.05 F | **0 + 0.022108 = 0.022108** | **0 + 0.021097 = 0.021097** | **Jeff** |
| `hub_boss_in_tan_link_mount_pilot` | boss Ø 215.900 0/−0.050 in pilot Ø 215.95 +0.03/0: 0.050 to 0.130 loose | gap `no_pin` | gap | — |
| `hub_main_bearing_bore_to_tan_link_mount_fasteners` | ⌖ Ø0.10Ⓜ A B C, ±0.05 | gap `locates_no_joint` | gap | agent |

**Count, per stop.** Hub rows: 1 term, 2 zeros, 15 gaps. Whole study: −7 has
30 terms, 22 zeros and 20 gaps; +72 has 26, 26 and 20.

**Which hub rows stand on an unchecked agent proposal.**

- The two held shrink fits: their faces are proposals 0182–0198, high ones
  standing, not yet ticked by Jeff.
- The eight `locates_no_joint` rows also stand on proposals (the hub's bores
  and the bore floor, 0199/0200), but they carry no figure.
- The one row with a figure, the boss's squareness, stands on Jeff's own
  binding of the mount's hub face.

### One hub row by hand: `hub_spindle_to_tan_link_mount_face` at −7

- **The zone.** ⊥ Ø0.05 F on the boss, read (rule `square_to_bore`) as an
  orientation zone on F: width 0.05 over F's footprint. The footprint is
  round at its smallest reach, radius 154.89962 mm (the mount face is a ring
  with cut-outs).
  - So F's largest tilt is 0.025 / 154.89962 = **1.6139485e-4 rad**, in any
    azimuth.
- **The gradient.** F tilting tilts everything the base holds above it. The
  layer gives the pitch gradient on F's two tilts: tilt_1 129.66600, tilt_2
  −44.16521 deg/rad. These come mostly through the plate slide's axis and the
  tangential link's lower ball, whose `moves` the layer prints.
  - Its magnitude is √(129.66600² + 44.16521²) = 136.98115 deg/rad.
- **The worst case** over the zone's azimuths is 136.98115 × 1.6139485e-4 =
  **0.0221081°**, all tilt. The layer prints 0.022108052. The stop contact
  closes by 4.2e-10 mm, nothing.
- **At +72** the same arithmetic gives 0.0210969° (gradient 125.84219,
  −35.36202).

## The sheets: what each one supplied, and what is still missing

**MS27642G, the −52 row, on Jeff's ruling.** The KP52BFS428 is MS27642-52G;
see `data/inbox/specs/MS27642G.pdf`, sha256 `9b86fd81…6ff5`. I read page 2
off the text layer and off 300 dpi renders, taking the merged cells by their
ruled lines.

- **Table I, −52 row:**
  - bore 3.2500, its tolerance without suffix S +.0000/−.0005, taken from the
    box −21 thru −96 (−16 has its own box, with the same value);
  - outside diameter 4.1875 +.0000/−.0010;
  - widths W .531 and H .469, from the box **−47 thru −64**, which is *not*
    note 3/'s grouping;
  - radial internal clearance without suffix S, .0003 TO .0015, from the box
    **−52 thru −96** (−16 thru −49 is .0003 TO .0010).
- **Table II, the box −52 thru −72:** radial eccentricity inner .0012 and
  outer .0016; lateral inner .0010 and outer .0016.
- Requirement 2 on page 3 confirms the G suffix is the MIL-G-23827 grease.
  Note 3/'s out-of-round allowances are not read.
- The bore and OD are now the two rings' sizes. The bore settles
  214373-003's "2-5/16" BORE, 3-1/16" OD" line: the bearing is 3-1/4" by
  4-3/16".
- **A reading for Jeff.** `blade_outboard_bearing_od_to_bore` is ruled
  ±0.09017 mm, which is .0012 + .0016 + .0015/2 in. I took "eccentricity" as
  written, a distance between centres, which is the larger of the two
  readings. If MIL-B-7949 means a runout's full indicator reading, each
  eccentricity halves and the band becomes ±0.0546. The band also adds three
  cells into one, so an RSS of the study reads them as one. Nothing folds it
  today: the row is a gap.

**212475-003-B** (released 15/JAN/2026, run `20261209_144251_212475-003-B`):

- the outside, Ø 92.075 +0.020/−0.005, datum B, ⊥ Ø0.05 A (sheet 1,
  SECTION A-A);
- the raceway's three profile frames, ⌓ 0.050 B A / ⌓ 0.040 B /
  ⌓ 0.024 J↔K, on R 5.417 ±0.025 (sheet 2, DETAIL B);
- I read ⌓ 0.040 B as a radial ±0.020, `inferred`. That is the reading
  211395-007's mating fillet already takes on Jeff's 2026-12-02 ruling.

**214936-002-A** (released 18/JUL/2025, run `20261209_144316_214936-002-A`):

- the outside Ø 8.995 ±0.015, datum A;
- the bore Ø 4.826 ±0.013 with ⌖ Ø0.02Ⓜ A, read as the wall edge, ±0.01;
- ⊥ 0.03 A on the plain end, the end the race seats on, read as ±0.015,
  `inferred`. Its datum is the outside, not the bore.
- The fit in the cheek runs from 0.010 tight to 0.035 loose. No sheet calls
  it a press fit, so it stays `pin_in_bore`.
- **No composed row reads the bushing.** Its edges are on the mount's other
  cheek, which no chain of the study walks. The citations close the model's
  five `size_gap`s and nothing in the total moves.

**What each missing sheet would supply now: nothing.**

- The KP52BFS428 datasheet is superseded by the ruling. If it arrived, it
  could only confirm or narrow the −52 row.
- Deliverable 3's gap is not a missing sheet. 212966-006 was re-read for a
  frame on the boss. Its nearest frames are ↗ 0.025 A B on the Ø 132.073 bore
  and ↗ 0.050 A B on the Ø 190.500 diameter; the boss carries ⊥ Ø0.05 F alone.
  The named gap row is `hub_blade_axis_offset`, and its words come from the
  edge's new `open` field. A frame from 212966-007, or a ruling, would close
  it; that is option 1 or 2 of the existing issue.

## Decisions not in the handoff (each reversible)

1. **`beside` on a stack entry** (`tolerance_stack/kinematic.py`).
   - **Why it was needed.** A chain study is one line of cited bands. The fits
     carry no band, so a chain cannot walk them, and the blade root sits on two
     supports. So the chain is the hub's four valued edges: the outboard bore
     from A, then A to F. The other 14 edges are named `beside` it.
   - **What reads it.** `zone_rules.study_edges` lists them once, after the
     chain, so they become rows of the sensitivities layer and the composed
     study. The first cut folds none of them, says so on every check at that
     stop, and marks the check incomplete.
   - **Refusals.** It is refused on a contributor, on a declared gap, on an
     edge the chain walks, on an edge the model lacks, on a repeat, and when
     two stops name different sets.
2. **The first cut folds the hub chain too,** because the declared gap became
   a real stack entry, and a declared gap is refused once its study exists.
   - Its four leaves enter both stops at the driver's |J|, the way the feather
     chain's do. That is Jeff's 2026-10-29 reading: a hinge shifted along z
     reads like the plate shifted the other way.
   - The first-cut margins move: −0.442 → −0.874 at −7, and +1.140 → +0.828
     at +72.
   - The range between the stops moves 1.836 → 1.956, because the shared
     leaves enter once at the difference of their two weights.
3. **An edge's `open`** (`zone_rules._structural`): the words of an open
   edge's `no_value` gap. It is documented in `docs/DAG_TOPOLOGY.md`, "Where
   an edge's value comes from".
4. **The callout reader widened, narrowly:**
   - an unsigned upper limit, `Ø 106.310 0.000/-0.025`, with the minus sign
     then required;
   - `(CC)` as filler;
   - a between indicator `J↔K` as filler, never a datum.

   The `[real]` pinned-texts test needs every callout the study cites read in
   full, and the hub's bore callouts had been half-read since 12-03 (their
   size part was an `unread_callout` statement on each bore row).
5. **`scripts/build_feature_frames.py`'s own copy of `study_edges` now calls
   `zone_rules.study_edges`.** The copy did not read `beside`, so the frames
   covered 58 edges against the layer's 72.
6. **The composed `locates_no_joint` detail** lost "the contact's own row
   supplies it". That was true of the faces near a stop and false of the hub's
   rows.

## For `the_page_counts_what_the_features_leave_open`: a projection key

`composed.stops[].rows[].beside` is the id of the chain a row is named beside,
and `null` on every other row. The grid draws the first cut's stack, so the 14
beside rows have no line there; the header's hover counts and names them with
the other gaps. One `[real]` viewer check allowed them off the grid, and one
number pin moved (`apps/viewer/tests.js`). Neither is app code. The grid group
is filed: `ISSUE_20261209_the_kinematic_grid_shows_no_row_for_the_edges_beside_the_hub_chain.md`.

## Filed and appended

- **Appended** to
  `ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md`:
  the base side, measured. The hinge hangs from the boss, so the datum chain
  moves no joint, at a stake of 0.432° at −7. Each bore is reached from both A
  and B, so domination cannot split it. A ruled band with width has no rule.
- **Appended** to `ISSUE_20261209_a_fits_pin_is_read_off_…`: three more fits
  read `no_pin`.
- **Appended** to `ISSUE_20261203_212966_006_…`: the re-read of the boss.
- **Filed:** the grid's beside rows (above).
- The profile rows (`no_rule`) are scope O3 in `docs/DAG_TOPOLOGY.md` (a
  profile of a surface that is not a plane, cylinder or sphere). Not refiled.

## Sites

- **Reaches:**
  - the v2 model, its two stack chains and its kinematic study;
  - both projections that list the study's edges (frames and sensitivities);
  - the composed block and its checks;
  - the first cut's stops, range and checks;
  - the page, through the numbers it prints and the composed header's counts.
- **Does not reach:**
  - v1's study, whose stacks never named the hub chain;
  - the kinematic grid, which has no line for a beside row (filed);
  - v1's three hub workbook edges, already filed as
    `ISSUE_20261203_v1s_three_hub_workbook_edges_can_cite_212966_006.md`.

## Found on arrival

The main checkout's `git status --porcelain=v1 --untracked-files=all` was
empty.

## Blocked actions

None.

## Test record

- **Default tier, in this worktree, at `84d40f0c`** (the commit after it
  touches only an issue and this lesson):
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rs --no-header`.
  - **Result: 2 failed, 3190 passed, 23 skipped, 4 deselected in 600 s**
    (601 s wall).
  - The two failures are `test_viewer_js_suite_is_green` and
    `test_annotate_js_suite_is_green`, red in a worktree by design.
  - The run is on the ledger, OVER BUDGET by 1 s. It is appended to
    `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - **Skips (23):**
    - 10 `[real]` frames/sensitivities readers in `test_body_propagation.py`
      and `test_zone_rules.py`, because the main checkout's projections are
      master's (`815efeeb`);
    - 8 contact-suggestion checks, for the same reason;
    - 1 mesh not installed.
  - **An earlier run at `f982a1c8`** went 8 failed. Six of those were this
    branch's, all fixed:
    - dated notes on the reading surface;
    - the frames pairing test, which did not know `beside`;
    - one witness anchor on the line `check_at_stop` grew.
- **The skipped `[real]` checks, against the scratch root** built from
  `f982a1c8`, re-pointed by plugins in `tools/`:
  - `test_body_propagation.py`: **16 passed**;
  - `test_zone_rules.py`: **30 passed**;
  - `test_feature_frames.py`'s loader pairing: **1 passed**.
- **Fast node tiers, in this worktree:**
  - viewer: 528/528, its `[real]` tier not run (worktree);
  - annotate: 333/333.
- **The viewer armed with `--repo` at the scratch root: 625/630.** The 5 reds
  are the worksheet checks, which read `docs/` worksheets a scratch root does
  not carry; the four-rules and piston sessions saw the same five.
- **Witness runner, once**, `--repo C:/workspace/tolstack --only
  "test_kinematic_py_combines_no_element_values_outside_fold"`, the one spec
  this branch changed (its anchor was re-pointed): **1/1 witnessed in 18 s**.
  - No JS guard was added or retitled, so there was nothing to enroll.
- **Not run here (the review's):** the whole browser tier, and the witness
  gate `--changed-since`. No browser suite was added or changed.
