# A part held by several resolves, and two zones intersect (2026-12-02)

Handoff `a_part_held_by_several_resolves_and_two_zones_intersect`: scope rows S5,
S6 and S7 of `docs/SCOPE_end_stop_feature_solver.md`. Measured on a scratch data
root, `data/scratch/part1202/data/`, copied from the main checkout with Jeff's
binding log as it is tonight (180 files, events through 0179). The rail's feature
steps (identity, fits, frames, sensitivities) were rebuilt into it, before from
`6157922a` (this branch's base) and after from this branch. Jeff's own `data/`
was read, never written.

## The study's 50 edges, before and after

| | before (`6157922a`) | after (this branch) |
|---|---:|---:|
| derived | 18 | 21 |
| … held (a `none` fit) | – | 7 |
| … locates no joint | – | 6 |
| … past first order | – | 2 |
| … first order | – | 6 |
| gap | 32 | 29 |

The derived rows had no qualifier before; the four words are new tonight.

| gap reason | before | after |
|---|---:|---:|
| `no_value` | 10 | 10 |
| `unresolved_loop` | 5 | 0 |
| `no_diameter` | 4 | 4 |
| `no_play` | 4 | 4 |
| `no_length` | 3 | 1 |
| `no_pin` | 2 | 2 |
| `held_by_the_feature` | 2 | 2 |
| `no_frame` | 1 | 1 |
| `class_mismatch` | 1 | 1 |
| `second_pilot` (new) | – | 2 |
| `faces_disagree` (new) | – | 1 |
| `no_footprint` | 0 | 1 |

Every row that moved, and why:

| edge | before | after |
|---|---|---|
| `pitch_arm_bore_to_link_bore` | loop | **derived** 0.1023 / 0.1002 (the bolt by seat + pilot, then the race clamped on it) |
| `pitch_link_upper_inner_race_on_bolt` | loop | **derived** 0.0200 / 0.0196 (clamped race on its bolt) |
| `piston_head_lower_thickness` | loop | **derived** 0, locates no joint (upper head seated on one part, located on another) |
| `pitch_link_bolt_in_flanged_bushing` | loop | stops, `second_pilot`: the bolt is held by the flanged and the straight bushing |
| `tan_link_flanged_bushing_flange_thickness` | loop | stops, `faces_disagree`: the race is clamped between the flange, which moved, and the straight bushing, which did not |
| `tan_link_upper_inner_race_on_bolt` | `no_length` | **derived** 0.0041 / 0.0065 (the bore's length, then the clamped race) |
| `tan_link_bolt_in_flanged_bushing` | `no_length` | stops, `second_pilot` (its length is now the bore's; the bolt is held at two places) |
| `pitch_plate_link_flanged_bushing_height` | two rows, 0.6927 and 0.3463 | **one row, 0.425025 / 0.416455**: the lug's two zones intersected |
| `tan_link_mount_overall_height` | derived 0.1189 / 0.0888 | stops, `no_footprint` (see "The footprint" below) |

The handoff's third `no_length` row, `pitch_arm_bore_to_clocking_holes`, is
`no_frame` on Jeff's real log: its binding is the one of the 29 proposals that
waits on a fix, so it never reached the length rule.

The lug's row is **0.4250 / 0.4165** to four places (0.425025299 / 0.416454836),
the strategy session's own 0.425025 / 0.416455.

## Each rule, and the joint it is tested on

- **press**: a press fit holds its part in every freedom; a seat or a clamp on the same part adds none. `flanged_bushing_nas77a3_015a` in `pitch_plate_215735_001`.
- **seat_pilot** (and its siblings on one part): the compound joint holds its part, and the part's other interfaces are it holding others. `bolt_nas8703du8`, head on the pitch arm, shank in the arm's link bore; the race's pilot does not hold it.
- **clamped**: two faces hold the normal shift and both tilts, a pilot on a third part the two shifts. `pitch_link_upper_inner_race`, `pitch_link_lower_inner_race` (the arm's two tabs), `tan_link_upper_inner_race`.
- **seated_and_located**: a seat on one part, a pilot and a pattern on another. `piston_head_upper_214698_002`.
- **a second pilot** is counted and flagged, never reduced as the first: `bolt_nas6403u11d` (flanged + straight bushing), `bushing_214820_002` (plate + bolt).
- **claims**: an interface one part's shape takes as holding it does not hold the part on its other side (the race on the bolt is the race's).
- **a fit's moving end** is the end whose part the fit holds: `pitch_link_upper_inner_race_on_bolt` moves the race, never the bolt.
- **a pin framed from its bore across that fit takes the bore's length**: `tan_link_upper_inner_race_on_bolt`, `tan_link_bolt_in_flanged_bushing`.
- **two zones on one feature intersect**: `pitch_plate_link_flanged_bushing_height`, ⌖ Ø0.2 A B C over Ø0.1 A.
- **a footprint is the points the face reaches**: round for a disc or ring, a rectangle only where the face reaches its corners, else no footprint.

## Every row that still stops on the propagation

| edge | reason | which parts hold what |
|---|---|---|
| `pitch_link_bolt_in_flanged_bushing` | `second_pilot` | `bolt_nas6403u11d`: pilot in `flanged_bushing_nas77a3_015a` (moved), pilot in `bushing_214820_002` (still) |
| `tan_link_bolt_in_flanged_bushing` | `second_pilot` | `bolt_nas6403u14d`: pilot in `flanged_bushing_nas77a3_015a_tan_link` (moved), pilot in `straight_bushing_214820_002` (still) |
| `tan_link_flanged_bushing_flange_thickness` | `faces_disagree` | `tan_link_upper_inner_race` clamped: flange seat on the flanged bushing (moved), clamp seat on the straight bushing (still), pilot on `bolt_nas6403u14d` (still) |
| `piston_body_flange_to_top`, `piston_body_shoulder_to_top` | `held_by_the_feature` | unchanged: routed to `each_stop_is_a_contact_between_two_faces` |

The first two are the two-support shape the next handoff,
`a_shaft_held_at_two_places_takes_its_axis_from_both`, owns. The third is a
clamped stack whose far face (the straight bushing) is held only by a
transition fit and its bolt, so which face gives way is a reading about the
clamp's preload, not a rule this file could take: filed as
`ISSUE_20261202_a_clamped_race_whose_flange_moves_stops_because_its_far_face_floats.md`.

## The closed form differs from what the file suggested

The addendum on the feature-zones issue guessed "one end at the centre and the
other at radius t_o along the tilt's gradient". That is the lug's case, not the
general one. The intersection's support is an infimal convolution: (t/4)·min
over w of ‖w − A‖ + ‖w + B‖ + k‖w‖, with A = g_d + g_φ, B = g_d − g_φ and
k = 2t_o/t. That is a weighted Fermat point of A, −B and the origin. It is exact
in two cases. Either a vertex is optimal, which is the lug at both stops: g_d and
g_φ are parallel there, so the point is −B and the answer is (t/4)(‖A + B‖ + k‖B‖).
Or it lies inside, where Launhardt's construction (an isosceles triangle on A,
−B with legs ‖A + B‖/k) places it. The worst deviation is read off the
subgradient balance. Pinned against a brute force that sweeps one end over its
disk and takes the other end's best exactly (a lens of two disks), at k = 0.3,
1, 1.7 and 4. About half of 600 random functionals take the interior branch.

## Past first order: the threshold and what it was measured on

`linkage.resolve` (linkage master `64aa201`, run `vpa-pitch-p2-20261105-204957`,
reproduction exact) on six rows at their worst deviation and at 2× and 4×. The
cases came from the projection's own joint moves, carried into each body's
frame, 36 cases, all converged on the nominal branch (`data/scratch/part1202/resolve/`).

| row | joint | travel mm | linear | re-solved | gap |
|---|---|---:|---:|---:|---:|
| `pitch_link_upper_inner_race_on_bolt` −7 | pitch_link.point_a | 0.013 | 0.019984 | 0.019979 | 0.02% |
| `tan_link_upper_inner_race_on_bolt` −7 | tan_link.point_b | 0.013 | 0.004135 | 0.004133 | 0.05% |
| `pitch_arm_bore_to_link_bore` −7 | pitch_link.point_b | 0.065 | 0.102290 | 0.102176 | 0.11% |
| `pitch_arm_bore_to_link_bore` +72 | | 0.065 | 0.100216 | 0.100270 | 0.05% |
| lug (both zones) −7 | pitch_link.point_a | 0.270 | 0.425025 | 0.423087 | 0.46% |
| lug +72 | | 0.270 | 0.416455 | 0.417391 | 0.22% |
| `tan_link_mount_height` −7 (rebound bore) | tan_link.point_a | 0.332 | 0.103255 | 0.102031 | 1.20% |
| `tan_link_mount_height` +72 | | 0.332 | 0.161796 | 0.160053 | 1.09% |
| `pitch_plate_tan_link_flanged_bushing_radius` −7 | tan_link.point_b | 0.562 | 0.173451 | 0.170125 | 1.95% |
| … +72 | | 0.562 | 0.272404 | 0.267629 | 1.78% |
| lug ×2 −7 | | 0.540 | 0.850051 | 0.842397 | 0.91% |
| `tan_link_mount_height` ×4 −7 | | 1.330 | 0.413020 | 0.393520 | 4.96% |
| `pitch_plate_tan_link_flanged_bushing_radius` ×4 −7 | | 2.247 | 0.693802 | 0.640529 | 8.32% |

The gap grows with the travel and depends on the joint: 3.3 to 3.7% per mm on
the tangential link's two ends and about 1.7% per mm on the pitch link's. So the
linear answer is 1% off at 0.27 to 0.31 mm on the first and about 0.6 mm on the
second. **`FIRST_ORDER_TRAVEL` = 0.3 mm.** At their own zones it puts every
measured row on the right side of 1%: the lug at 0.27 mm (0.46%) is under, and
the rebound mount bore at 0.33 mm (1.2%) and the tangential lug's radius at
0.56 mm (1.9%) are over. A tangential-link row just under 0.3 mm can still be up
to about 1.1% off. One threshold for both links is that much coarse. The note
now prints the tilt's magnitude, never its largest component.

Each new shape's row is re-solved above, with the linear answer beside it: the
clamped race, seat + pilot then clamped, the bore's length and the
intersection. Two shapes carry nothing to re-solve: the press rows are `held`
(0), and the seated-and-located row locates no joint (0).

## The footprint (deliverable 6), and the row it turned into a gap

`feature_geometry.plane_footprint` now records `corner_miss`, the distance from
the rectangle's farthest corner to the face. The frames builder writes a
rectangle only when that miss is within `corner_fraction` (2% of the
half-diagonal, the rim test's float noise). Measured over every bound planar
face: no face that is not round reaches its corners. The nearest miss is 2.06%
(the tangential flanged bushing's plate seat, a lug); the rest miss by 40% or
more. So every face that is not round now has no footprint.

That turned `tan_link_mount_overall_height` (0.1189 / 0.0888 last night) into a
`no_footprint` gap. The review called its base face "a ring". Its rim is a
circle of R 128.0, every hull node on it to 4e-6, but with four cut-outs of 47°.
The round test allows 20°, so it is not a ring by that test, and it is not a
rectangle (a corner is 65 mm off the face). The handoff's rule gives it no
footprint. **Decision, reversible:** I followed the rule and filed
`ISSUE_20261202_a_ring_seat_with_cut_outs_has_no_footprint_under_the_points_it_reaches_rule.md`.
That issue carries two options for a strategy session: a conservative round at
the face's smallest reach (R 117.4), or the hull itself as a polygon footprint.

## Decisions taken without Jeff (each reversible)

1. A part's holders are read over its interfaces with the parts nearer the root
   (the old `upstream` reachability). A part outside the edge's body, such as
   the gas-spring mount reached through the stop contact, is not held there.
2. Where two parts of no shape hold each other (the bolt and the straight
   bushing, two pilots each way), they are read first, so a shaped part that
   waits on them is reached after them.
3. A part is reached by the deviation itself or through what holds it, never
   through a node it shares with a part it holds.
4. A clamp whose two faces the deviation moves apart stops the row. Taking the
   moved face would have been plausible, and it would be wrong whenever the
   still face is the datum.
5. The [real] hand-worked test moved from the mount bore to the lug. Jeff
   rebound the mount bore tonight (events 0178/0179, r 6.145), so last night's
   values were for the wrong face. Only the mount bore's structure is pinned now.

## Not done here, filed

- The two-support shape (2 rows): the next handoff's, named in its slug.
- `faces_disagree` on the tangential flange: the issue above.
- The notched ring's footprint: the issue above.

## Gotchas

- `git ls-files --eol`: the tree is CRLF in the worktree and LF in the index. A
  mutation spec's `find` must be one line, or it matches nothing.
- `dispatch`'s main-checkout guard refuses `New-Item -ItemType Junction` whose
  target is under the main checkout, even a gitignored `data/` path, because it
  reads the target as the touched path. I copied the inputs I needed instead and
  left `data/inbox/specs` out of the scratch root, since nothing in the feature
  steps reads it.

## Verification

- Default tier, in the worktree:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider --deselect tests/test_viewer_js_suite.py --deselect tests/test_annotate_js_suite.py`.
  Result: **2901 passed, 16 skipped, 6 deselected in 543 s**, recorded on the
  suite-time ledger. The two JS-suite wrappers are red in any worktree by design,
  because their [real] tiers need projections built from this tree. The 16 skips
  are the [real] readers of the main checkout's projections, which master built.
- The [real] sensitivity checks of `tests/test_body_propagation.py` (the lug
  value by value, the mount bore, every edge a word, the link lengths), run
  against this branch's scratch projection: all pass.
- `node apps/viewer/run_tests.cjs`: 522/522, its [real] tier skipped (worktree).
  `node apps/annotate/run_tests.cjs`: 333/333. Nothing under `apps/` changed, and
  no browser suite was added or changed.
- The witness runner, once, with the nine new python specs `--only`: **9/9
  witnessed** in 1 m 25 s.
- Not run here: the default tier in the main checkout after
  `scripts/rebuild_projections.ps1`. The main checkout is on master, so a
  rebuild there builds master's code, not this branch's. Rebuilding Jeff's
  shared projections from an unreviewed branch would also change what his page
  serves. That run is the review's, after the merge.

## Blocked actions

- `git merge --no-edit integration` on this branch, to pick up integration's
  newer commits before handing back, was refused by the auto-mode classifier
  ("Destructive or Unwanted Actions"). Nothing depends on it: integration's new
  commits touch none of this branch's files (`git diff --stat HEAD...integration`
  over them is empty), and the review merges anyway.
