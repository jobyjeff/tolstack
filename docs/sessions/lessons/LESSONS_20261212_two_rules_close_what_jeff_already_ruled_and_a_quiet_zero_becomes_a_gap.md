# LESSONS 2026-12-12 — two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap

Three things are built:

- a face's ± and its orientation are one zone;
- a profile Jeff ruled radial is a disk;
- a fastener pattern held only in its clocking is a gap, never a quiet zero.

**The totals did not move, and the open count went from 9 to 10 at each
stop.** The piston body's rows did not move either. v2 carries the sheet's
∥ 0.05 A on no edge and on no node: it appears only in the top-face node's
`note`. The handoff fenced the topology files. With that edge added on a
scratch copy, the −7 worst case falls by 0.057.

## The study before and after

Both roots are under `C:/workspace/tolstack/data/scratch/tr1212/`:

- `before/data`: built from this branch's base, `9cb57a52`;
- `a/data`: built from this branch's last code commit, `adffd26b` (later commits touched specs, shots and docs only);
- `exp/data`: `a` with the experiment topologies (`exp_topologies/`, the one
  added edge below).

All three were built with `scripts/rebuild_projections.ps1 -DataRoot … -Tree
… -AllowOlderTree -Skip contacts`. For `exp`, the feature layer and the
kinematic projection were rebuilt with `--topologies-dir`.

| stop | composed WC | composed RSS | open |
|---|---:|---:|---:|
| −7 before | ±3.661216 | ±1.099303 | 9 |
| −7 after | ±3.661216 | ±1.099303 | **10** |
| +72 before | ±2.135303 | ±0.459203 | 9 |
| +72 after | ±2.135303 | ±0.459203 | **10** |
| −7, with ∥ 0.05 A carried (experiment) | ±3.603977 | ±1.087762 | 10 |
| +72, with ∥ 0.05 A carried (experiment) | ±2.093689 | ±0.444508 | 10 |

Open rows by reason, the same at both stops:

| reason | before | after |
|---|---:|---:|
| `no_rule` | 4 | 3 |
| `no_frame` | 1 | **3** |
| `unresolved_loop` | 2 | 2 |
| `contact_no_closed_form` | 1 | 1 |
| `no_value` | 1 | 1 |

The page reads "10 open: 3 your tick · 1 a drawing · 6 being built" at each
stop, ±2.135 and ±3.661 ([shot](shots/two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap/kinematic_header.png)).

**The open count rose by one, and that is the point.** The mount's clocking row
had been counted as closed at 0.000 while the one freedom it bounds was never
read. The two race rows moved from `no_rule` to `no_frame`: the rule now exists,
and each row waits on Jeff's click instead.

Every row that moved, with its figure:

| row | −7 before | −7 after | +72 before | +72 after |
|---|---:|---:|---:|---:|
| `hub_main_bearing_bore_to_tan_link_mount_fasteners` | 0.000000 | `no_rule` (datum C) | 0.000000 | `no_rule` |
| `blade_root_boss_to_inboard_bearing_race` | `no_rule` ×3 | `no_frame` | `no_rule` ×3 | `no_frame` |
| `blade_inboard_bearing_outer_race_od_to_raceway` | `no_rule` ×3 | `no_frame` | `no_rule` ×3 | `no_frame` |
| `piston_body_flange_seat_to_top` (experiment only) | 0.249108 | 0.191869 | 0.180367 | 0.138752 |

## Item 1: the faces it changed — none on the committed model

`fd.SlabAndOrientation` is one zone for a face's ± and its orientation. The
intersection's support is

    t |g_n| + m max(0, rho - |g_n|),  m = min(t, w / 2)

It is pinned against brute force (rectangle by vertex enumeration, round by
rays) and under a stop's contact.

`zone_rules` pairs a ± and an orientation in two cases:

- **on one callout** (`_intersect_shared`, now that the pair is in
  `fd.INTERSECTIONS`);
- **on two edges that both run from the same face to it** (`_pair_face_zones`).
  The ±'s row takes the intersection, and the orientation's row is `no_zone`
  naming it.

**Which case each face is in.** I surveyed every face of the study for a zone
from more than one edge. No face has both a slab and an orientation, so **no
committed row changed**.

- **`piston_body_top_face`** has two slabs: the 113.67 from datum A and the
  5.00 from the shoulder. It has no orientation, because ∥ 0.05 A is only in
  the node's note. With the edge carried (the experiment):
  - the 113.67's datum is the orientation's datum (A), so they intersect;
  - the 5.00 is measured from the shoulder, not from A, so its slab stands and
    its zone says so: "∥ 0.05 A (top face parallel to datum A) holds this face
    to the piston body flange face, not to the lower head seat face this ± is
    measured from…".
- **`hub_top_deck`** has two slabs and a flatness (a `band`, not an
  orientation). Nothing pairs.
- Every other orientation in the study is on a face that carries no ±.

**Why the −7 total falls by 0.057, not the issue's 0.115.** The issue's
estimate took the tilt down to the shift alone. The intersection keeps the
slab's leftover shift, 0.1 − 0.025 = 0.075, beside the ∥'s whole tilt. The
shoulder row does not move.

**Where the pairing's datum rule comes from.** The model writes no datum
letter against a node, so a letter cannot be matched to a face. An orientation
edge's ends are the two faces whose relative tilt it bounds. So the pair
intersects only where the orientation runs from the same face as the ±. Two
cases are left as they were, stated here rather than guessed:

- an orientation written from the face to its datum (as
  `piston_head_lower_face_flatness` is);
- a ± and an orientation on one callout whose datum letter is not the edge's
  near face.

**The ∥ 0.05 A is filed, not authored.** It is an addendum on
`ISSUE_20261209_the_piston_body_rows_read_their_tilt_off_the_top_face_and_the_sheets_parallelisms_are_carried_by_no_edge.md`,
which names the edge that would move the row: from
`piston_body_plate_flange_seat` to `piston_body_top_face`, ∥ 0.05 A, ±0.025.
That issue went from `deferred` to `open`: its option (b) is built, and what
is left is data. The shoulder's own ∥ is the strategy question that remains.
The model reaches the shoulder through the top face, so that ∥ is a modelling
change, not one edge.

## Hand cases, each to every digit

**1. The piston body's flange-to-top row, the intersected zone.** This is
pinned in `tests/test_feature_dof.py` on the −7 stop's numbers from the base
build. Its witness is spec `__3f6cdd9c`.

- slab alone: 0.1 / 19.000 × 27.392 × 1.727892 = **0.249108**, all tilt (the
  2026-12-10 hand case);
- with ∥ 0.05 A, the tilt may move the rim by w / 2 = 0.025:
  - shift: (0.1 − 0.025) × 1.727892 = **0.129592**;
  - tilt: 0.025 / 19.000 × 27.392 × 1.727892 = **0.062277**;
  - total: **0.191869**, 0.057239 below the slab's.

The experiment root's row prints exactly this: total ±0.192, shift ±0.130,
tilt ±0.062. Its zone column reads "the band's half-width 0.1; and ∥ 0.05 A
(top face parallel to datum A), the callout's width 0.05: the tilt within
0.025 of the 0.1" ([shot](shots/two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap/piston_row_with_the_parallelism_carried_experiment.png);
without the edge, [the slab alone](shots/two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap/piston_row.png)).
At +72: 0.075 × 1.248804 + 0.025 / 19.000 × 27.442 × 1.248804 = 0.138752.

**2. One profile row's disk.** 211395-007's ⌓ 0.04 B gives radius 0.04 / 2 =
**0.02** across the boss's axis, on the two shifts, with no tilt. This is
pinned on a synthetic race in
`test_rule_profile_radial_a_ruled_profile_of_a_race_to_its_axis_is_a_disk_of_half_its_width`,
and on the real rows in
`test_real_the_two_race_profiles_are_read_radial_and_stop_on_their_frame`:
whichever way each real row stands, as the disk or as a frame gap.

On the model both rows stop on their frame: "the inboard bearing race's frame
is not about the pitch arm locating boss's axis: its axis is 73.4 deg off it
and its centre 168.9 mm from it". The race is bound on another blade's
outboard seat, which is
`ISSUE_20261211_blade_1s_inboard_race_is_bound_on_the_outboard_seats_faces.md`.
The raceway's frame is its mate's, so it stops on the same miss
([race](shots/two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap/profile_row.png),
[raceway](shots/two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap/raceway_row.png)).

**3. The clocking row's gap.** This is pinned in
`test_real_the_mounts_clocking_row_is_a_gap_naming_datum_c`, re-pointed at
`a/data`.

`zr.edge_zones` gives a `position` `axis_tube` of diameter 0.10. Its freedoms
are `shift_1 shift_2 tilt_1 tilt_2` on one hole's frame, with no turn among
them.

The propagation turns that into `no_rule`: "the pattern holds the 215175-001
tangential link mount on the propeller hub only in its clocking (a seat and a
pilot hold the rest); ⌖ Ø0.10Ⓜ A B C bounds that clocking from datum C, which
the model does not draw, and this zone on one hole has no turn: no rule reads a
pattern's clocking from a position yet"
([shot](shots/two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap/clocking_row.png)).

On the page:

- the state line reads "being built · no rule for this callout yet";
- the words naming datum C are its hover title, as every open row's detail
  is. The page can name it no other way without an `apps/` change, and
  `apps/` was fenced.

## The three issues

- **`ISSUE_20261212_the_mounts_fastener_pattern_row_derives_zero_with_its_clocking_unread_and_says_nothing.md`**:
  **resolved.** The row is a gap naming datum C. The rule that would read the
  clocking, and datum C in v2, are filed as
  `ISSUE_20261212_no_rule_reads_a_fastener_patterns_clocking_from_its_position_and_v2_draws_no_datum_c.md`.
- **`ISSUE_20261211_a_races_profile_to_its_axis_has_no_rule_and_jeff_ruled_it_a_radial_band.md`**:
  **resolved, the rows half-done.** The rule is `profile_radial`. Both rows
  now stop on their frame, which waits on Jeff's click on blade 1's inboard
  race.
- **`ISSUE_20261209_the_piston_body_rows_read_their_tilt_off_the_top_face_and_the_sheets_parallelisms_are_carried_by_no_edge.md`**:
  **half-done, reopened.** Option (b), the rule, is built. The rows wait on the
  ∥ 0.05 A edge, which is a topology change, and the shoulder's ∥ is the
  modelling question.

## Decisions not in the handoff

- **Jeff's ruling is declared in code, not read off the edge.** Neither
  profile edge has a `ruled` field or a `ruled` confidence (both are
  `inferred`, derived from a traced callout). The ruling is only quoted in
  their notes, and prose is never matched here.
  `zone_rules.RADIAL_PROFILE_RULINGS` names the sheet, the width and the datums
  (211395-007 and 212475-003, ⌓ 0.04 B), with the forge note as its citation.
  Any other profile stays `no_rule` (O3).
- **The rule is reached only from a cylinder to a cylinder.** The same callout
  sits on the two axial rows (race → datum A, raceway → face), where the
  0.05 B A is the band read. A first cut let the ruled 0.04 B reach the rule
  there and turned their 0.05 B A into `no_zone`. Those rows are back to
  three `no_rule`.
- **"A surface of revolution about it" is checked geometrically.** The far
  frame must be within 0.1° and 0.05 mm of the near axis
  (`COAXIAL_TOLERANCES`). A miss is `no_frame` with the angle and the offset,
  never a disk in the wrong place.
- **No new gap word.** The page's reason table throws on a word it has not
  placed, and `apps/` was fenced, so the clocking row is `no_rule` with datum
  C in its detail, as the handoff allowed. Nothing in `apps/viewer/vocab.gen.js`
  changed; the rail regenerated it byte-identical.
- **The clocking gap fires only on a quiet zero.** The first version made every
  "pattern keeps only the turn, zone has no turn" row a gap. That broke
  `test_a_feature_that_holds_its_own_part_turns_the_part_by_its_inverse`: a hole
  that holds its own part turns it by the inverse and derives a real number.
  The gap now replaces a row only where it would derive 0.000 at every stop.
- **The new words name things by name.** Part, node and edge names appear in
  the zone sizes and details, never ids. A first build printed
  `tan_link_mount_215175_002`, `piston_body_flange_seat_to_top_parallelism`
  and freedom labels in the hover.

## Sites

This reaches:

- every face with a ± and an orientation from the same face: none on the
  committed model; the experiment shows the one it will reach;
- the two ruled race rows;
- every fastener-pattern position held only in its clocking that would derive
  zero: in the study, the mount's row alone. The arm's and the root's clocking
  rows are held `two_patterns`, so the pattern keeps its shifts too;
- the header's counts, the one-page sheet (which reads the same composed
  rows), the rule table in `docs/DAG_TOPOLOGY.md` and the scope's S4/S5.

It does not reach:

- the topology files, the annotator, or any fit's zone;
- a ± and an orientation whose orientation runs from the face to its datum
  (stated above);
- the hover-only reading of datum C on the page.

## Test record

- **Default tier, whole, in this worktree, at `e3b2c04f`:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider`.
  Result: **2 failed, 3351 passed, 28 skipped, 5 deselected in 723 s**.
  - The two failures are the documented worktree reds,
    `test_viewer_js_suite_is_green` and `test_annotate_js_suite_is_green`.
  - It ran over budget by 2m03s. A ledger row is recorded, and the measurement
    is appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  - The 28 skips:
    - 12 `[real]` propagation checks and 4 `[real]` zone-rule checks, all
      refusing the main checkout's frames (built from `64acd2a3`);
    - 8 contact-suggestion checks, stale for this tree;
    - the callout-link log, absent in a worktree;
    - the 2026-10-01 bearing re-extraction, not installed;
    - and the rest of the same projection-freshness kind.
- **The 16 propagation and zone-rule skips, re-pointed** at `tr1212/a/data`
  with the scratchpad plugin (`-p repoint_data`, the batch 2 recipe):
  `tests/test_body_propagation.py tests/test_zone_rules.py` gave **195 passed,
  0 skipped**.
- **Fast node tiers:**
  - `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/tr1212/a`
    gave **652/652**, with the `[real]` tier armed;
  - `node apps/annotate/run_tests.cjs` gave **344/344**.
- **Witness:** one run, the six new specs by `--only`, with `--repo
  C:/workspace/tolstack`. Result: **6/6 witnessed** in 1m40s.
  `tests/test_mutation_witnesses.py` gave 49 passed.
- **Not run here (the review's):** the whole browser tier, and the witness gate
  `--changed-since`. No browser suite or JS file changed.
  `apps/viewer/vocab.gen.js` was regenerated by the rail and is byte-identical.
- **Projections:** the main checkout's are not rebuilt. They stay as they are
  until the batch merge.

## Gotchas

- **The witness runner from a worktree needs `--repo C:/workspace/tolstack`
  for a `python` spec.** Without it the interpreter is looked up in the
  worktree's missing `venv-win` and every spec is "NOT WITNESSED (the tier's
  process could not be started)", exit 1. The shadow is still this tree's.
- **Python guards are not listed by `--unenrolled`.** Their spec names come
  from `guard_enumeration.specFileName`: `sha256("python\0<test name>")[:8]`
  and the 56-character slug. I computed them in Python.
- **The kinematic grid is virtual.** A row that is not on screen has no
  `tr.tvrow` to click. `?kinematic=<study>&edge=<edge id>` opens the row's
  Preview directly.
- **Every shot carries "Data is older than the latest code".** The scratch
  stamps record that this branch is 38 commits behind `master`; the shots of
  the lane's earlier handoffs carry it too. It is not this change's.
- **A bash heredoc holding an f-string with nested quotes failed to parse**
  ("unexpected EOF while looking for matching `''"). Edit scripts went through
  the Write tool after that.

## Found on arrival

Nothing. The worktree was clean at `9cb57a52`. Writes outside it:
`C:/workspace/tolstack/data/scratch/tr1212/` (three roots, the experiment
topologies, logs, the shot script).
