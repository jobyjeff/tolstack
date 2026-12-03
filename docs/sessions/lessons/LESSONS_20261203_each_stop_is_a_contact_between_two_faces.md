# Each stop is a contact between two faces (2026-12-03)

Handoff `each_stop_is_a_contact_between_two_faces`, scope row S9 of
`docs/SCOPE_end_stop_feature_solver.md`.

**The short answer.** Both stops are now read as two faces touching. Every
axial-stack row that sits on v2's faces derives, and each one equals the first
cut's number exactly. The rule allows a tilt to win, but on these faces it
never does: every stop face is at least as wide as the ring it meets, so a
slab's shift always reaches further than its tilt. The two v1 piston-body rows
cannot derive. v1's graph never attaches the piston body to the plate.

All numbers below come from a scratch root, `data/scratch/stop1203/data/`. It
is a copy of the main checkout's inbox, meshes and projections, with
Jeff's binding log through event 0181. The feature-identity, fits, frames,
kinematic and sensitivities steps were rebuilt there:

- first from this branch's base, `3ea8d2ed` (`sens.before.json`);
- then from this branch.

Jeff's own `data/` was read and never written. Files kept under
`data/scratch/stop1203/`:

- the tools: `tools/hand.py`, `tools/mkcases_stop.py`, `tools/faces_svg.py`;
- the hand output (`hand.txt`) and the re-solve (`resolve/`);
- the before and after projections, `sens.before.json` and `sens.after.json`
  (the copied root itself was removed at the end of the session);
- `run_real.py`, which runs `tests/test_body_propagation.py`'s `[real]`
  checks against the scratch root.

## The rule: which point of a tilted contact governs

- **The contact.** Each stop's contact is read off the study, never typed in
  (`body_propagation.stop_contacts`). The stop's `axial_stack` names chains;
  the last chain that meets the driver's two bodies names the contact.
  - A chain that `closes` a gap between the bodies sits on that gap. This is
    the −7 stop: `travel_between_end_stops`, the piston cover's end-stop
    shoulder against the upper head's step face.
  - Otherwise the chain sits on the node where it crosses from one body to
    the other. This is the +72 stop: `endstop_feather_contact`, the
    gas-spring mount's stop face against the lower head's lower face.
  - The ring is the overlap of the two faces' rings: the larger inner radius
    to the smaller outer one.
- **What a deviation does to it.** A deviation moves either face, or moves
  the slide.
  - **The slide re-poses the plate.** It holds the plate across its axis and
    in tilt, so the plate follows the difference between the slide's two
    sides, projected onto the slide's four freedoms.
  - That is why a tilt both faces share does not reach the ring. When the
    mount tilts the rings and the stop face together, the plate tilts with
    them and the ring closes by the axial shift alone
    (`test_a_tilt_the_faces_share_through_the_slide_closes_by_its_shift_alone`).
  - What is left is a closure of the ring's centre along the plate's approach
    `d` (the base face's normal, reversed), plus a tilt of one face against
    the other.
- **Which point governs.** The faces meet first on the **outer rim of the
  overlap**, at `p* = c + r (t × d)`, where `t` is the unit relative tilt
  across `d`. That is the side the tilt brings together. The plate slides by
  `(closure · x − r ‖tilt(x)‖) / (a_slide · d)`.
- **What the measure sees.** The measure moves by the driver's sensitivity
  times the driver's change. At a stop the driver's own geometry is not read,
  because the contact replaces it.
  - The sweep confirms this: `actuator.point_a`'s sensitivity along the axis
    is the value's own, −1.7279 and −1.2488 deg/mm. So the driver's points
    cancel and only the contact's travel counts.
- **Worst case.** `feature_dof.contact_worst_case` is a closed form. The
  function is convex, so its largest value is at an extreme point of the
  zone. On a round rim it is `(t/R)(‖g_tilt‖ + |k| r)` when the contact's
  tilt columns are square and of one length. Any other rim is refused, never
  approximated.
- **What it was checked against:**
  - a brute force over the ring: 360 azimuths, against the zone's sampled
    boundary, for slabs and orientations, round and rectangular, with the
    ring inside the face and wider than it
    (`test_a_contacts_closed_form_is_its_brute_force_over_the_ring`);
  - the real feather ring by hand, below;
  - `linkage.resolve`.

## Rows 5 to 7 and 13 to 17 of the review's table 5, before and after

Degrees of blade pitch, worst case, at −7 / +72.

| # | edge | before | after | first cut |
|---:|---|---|---|---|
| 5 | `gas_spring_mount_datum_a_to_end_stop` | 0 / 0 (`locates_no_joint`) | **0.1728 / 0.1249** | 0.1728 / 0.1249 |
| 6 | `gas_spring_mount_flange_to_end_stop` | 0 / 0 | **0.8639 / 0** | 0.8639 / — |
| 7 | `piston_cover_flange_to_end_stop` | 0 / 0 | **0.0346 / 0** | 0.0346 / — |
| 13 | `piston_body_flange_to_top` | gap `held_by_the_feature` | gap **`unreached`** | 0.1728 / 0.1249 |
| 14 | `piston_body_shoulder_to_top` | gap `held_by_the_feature` | gap **`unreached`** | 0.0864 / 0.0624 |
| 15 | `piston_head_lower_face_flatness` | 0 / 0 | **0.0432 / 0.0312** | 0.0432 / 0.0312 |
| 16 | `piston_head_lower_thickness` | 0 / 0 | **0.0864 / 0** | 0.0864 / — |
| 17 | `piston_head_upper_thickness` | 0 / 0 | **0.4320 / 0** | 0.4320 / — |

All six derived rows are `first_order`.

- **Rows 13 and 14** are v1 edges that v2 does not carry, so they are
  propagated in v1. In v1 the plate body's root reaches 7 of its 35 nodes.
  The piston body, and even the old plate's own lugs, are islands.
  - The old `held_by_the_feature` came from `dominated()` treating every
    unreached node as moved, which included the plate's.
  - Now the row says no path reaches it.
  - What v2 must carry is in the addendum to
    `ISSUE_20261123_the_v2_blade_pitch_study_leaves_out_edges_that_need_a_ruling_before_they_carry_values.md`
    (item 5).
- **Row 15** needed one change: a feature that holds its own part now carries
  every part it holds, through their holdings. The lower head moves by the
  inverse of its seat zone, and the upper head seats on it while being piloted
  on the body. Before, the upper head stayed put and −7 read 0.
- **Every other edge of the 50 is unchanged.** `tools/hand.py` diffs every
  edge, and only these eight moved.

## Side by side with the first cut, every edge of both stacks

The shift part and the tilt part are the two halves of the feature layer's
worst case.

| stack | edge | stop | first cut coef / contribution | feature layer | shift part | tilt part |
|---|---|---|---|---:|---:|---:|
| feather | `tan_link_mount_overall_height` | −7 | 1.7279 / 0.1728 | gap `no_footprint` | | |
| feather | `tan_link_mount_overall_height` | +72 | 1.2488 / 0.1249 | gap `no_footprint` | | |
| feather | `gas_spring_mount_datum_a_to_end_stop` | −7 | 1.7279 / 0.1728 | 0.1728 | 0.1728 | 0 |
| feather | `gas_spring_mount_datum_a_to_end_stop` | +72 | 1.2488 / 0.1249 | 0.1249 | 0.1249 | 0 |
| feather | `piston_head_lower_face_flatness` | −7 | 1.7279 / 0.0432 | 0.0432 | 0.0432 | 0 |
| feather | `piston_head_lower_face_flatness` | +72 | 1.2488 / 0.0312 | 0.0312 | 0.0312 | 0 |
| feather | `piston_body_shoulder_to_top` | both | 0.0864 / 0.0624 | gap `unreached` | | |
| feather | `piston_body_flange_to_top` | both | 0.1728 / 0.1249 | gap `unreached` | | |
| travel | `piston_head_upper_thickness` | −7 | 1.7279 / 0.4320 | 0.4320 | 0.4320 | 0 |
| travel | `piston_head_lower_thickness` | −7 | 1.7279 / 0.0864 | 0.0864 | 0.0864 | 0 |
| travel | `piston_cover_flange_to_end_stop` | −7 | 1.7279 / 0.0346 | 0.0346 | 0.0346 | 0 |
| travel | `gas_spring_mount_flange_to_end_stop` | −7 | 1.7279 / 0.8639 | 0.8639 | 0.8639 | 0 |

The travel rows are 0 at +72, where the first cut has no row either.

**Where they differ.** Nowhere by more than the tilt term. The tilt term is
zero at the worst point of every row, for this reason:

- A slab bounds every point of the face.
- The contact ring lies inside the face. Every ring here has the smaller
  outer radius of its pair, so it is at most the face's own radius.
- So `(t/R) · r ≤ t`, and the shift always reaches at least as far as the
  tilt.
- The upper step face is the one where they tie: its own rim is the ring's.
  A tie reads as the shift.

A tilt would govern in three cases, none of them in today's stacks:

- an orientation callout (tilt only) on a stop face;
- a face narrower than the ring it meets (`test_a_slab_on_its_own_ring_meets_by_its_shift_and_a_wider_ring_by_its_tilt`);
- a face tilted against the slide, such as the rings tilting alone.

Row 2 (`tan_link_mount_overall_height`) stays `no_footprint`. Its face is a
ring that does not fill its bounding rectangle (zone-rules question 7). With a
footprint it would reach the contact through the mount, and the slide's
re-posing would leave only its shift.

## One stop by hand: `gas_spring_mount_datum_a_to_end_stop` at +72

Every input is printed by `tools/hand.py` from the scratch projection. Shot
`shots/each_stop_is_a_contact_between_two_faces/1_plus72_the_two_faces.png` is
the two faces (`2_minus7_the_two_faces.png` the low stop's), drawn from their own bound triangles: 213668-002 face 1080
and 214699-002 face 7.

**Inputs:**

- **Zone:** `50.00 ±0.10`, a slab of t = 0.1 on the mount's stop face. Its
  footprint is round, R = 28.4790 (the face's own outer radius).
- **Contact:** the feather ring, centre (0, 0, 210.86).
  - The approach is `d = (0, 0, −1)`: the plate comes down onto the face.
  - The overlap runs from r = 24.7212 (the mount face's inner radius) to
    r = 27.4420 (the lower head's outer radius).
- **Driver:** the sensitivity at the +72 point (index 79) is −1.2488 deg/mm.
  The slide axis and the driver axis are both +Z, so
  `k = −1.2488 × 1 / (Z · d) = +1.2488` per mm of closure.
- **Columns:**
  - The closure per unit shift of the face is −1: the face moves +Z, and +Z
    dotted with `d` is −1.
  - Its tilts turn the ring by unit amounts across `d`, `(1, 0)` and
    `(0, −1)`.
  - The joints' own gradient is zero, since the face locates no joint.

**Arithmetic:**

- The tips (all shift): 0.1 × 1.2488 = **0.12488**.
- The rim (all tilt): 0.1 / 28.479 × 1.2488 × 27.442 = 0.12033.
- The worst is the shift, **0.12488°**. At that deviation the face sits 0.1
  lower, the plate follows it 0.1 down the slide (the driver changes by
  −0.1), and the pitch rises by 0.12488.
- Brute force over the real ring: 290 deviations on the slab's boundary,
  × 720 azimuths × 5 radii across the overlap. It gives **0.124880** at a
  shift of 0.1. The closed form gives 0.124880.

## Re-solved through `linkage.resolve`

Linkage master `64aa201`, run `vpa-pitch-p2-20261105-204957`. The cases are
the projection's own driver change at 1×, 2× and 4×. No joint moves, because
these faces locate none. Every case converged (`ok`).

| row | stop | driver mm | linear | re-solved | gap |
|---|---|---:|---:|---:|---:|
| `gas_spring_mount_datum_a_to_end_stop` | −7 | −0.1 | 0.172789 | 0.172489 | 0.17 % |
| | −7 | −0.4 | 0.691157 | 0.686411 | 0.69 % |
| | +72 | −0.1 | 0.124880 | 0.124947 | 0.05 % |
| | +72 | −0.4 | 0.499522 | 0.500595 | 0.21 % |
| `piston_head_upper_thickness` | −7 | −0.25 | 0.431973 | 0.430107 | 0.43 % |
| `gas_spring_mount_flange_to_end_stop` | −7 | −0.5 | 0.863946 | 0.856562 | 0.86 % |
| | −7 | −1.0 | 1.727892 | 1.698963 | 1.67 % |

The gap grows with the driver's travel along the sweep's own path: about
1.7 % per mm at −7 and 0.53 % per mm at +72. `FIRST_ORDER_TRAVEL` reads joint
travel off the path, so it never saw this. That is why
`FIRST_ORDER_DRIVER = 0.5` mm was added: a stop row that slides the plate
further says it is past first order. Every study row is at or under it. The
largest is the general profile's 0.5 mm, at 0.86 %.

## The lower head's flatness edge (deliverable 5)

Read in full: the addendum to
`ISSUE_20261201_the_lower_heads_flatness_edge_cites_datum_a_which_is_its_upper_face.md`.

The ends are not the wrong way round for the contact. The propagation takes
the moving end from the graph, and the magnitude is the same either way.
Under the corrected `// 0.05 A` (an orientation), the row reaches the same
0.025 through its tilt, because the face's own rim is the feather ring's.
**Nothing is filed for the model.**

## What the hub's chain must supply for both stops to be anchored to the blade bores

For `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`, which is
authoring tonight:

1. **A path in v2's base graph** from the blade-root bearing seats on the
   hub to `tan_link_mount_hub_face`. Each step is a structural edge of the
   hub with a band, cited from 212966-006 on its datums A, B and C. Today v2's
   hub has only `hub_spindle_to_tan_link_mount_face` and
   `hub_blade_axis_offset`, both from the spindle axis.
2. **A frame for every face and bore on that path.** That means bound faces,
   or proposals Jeff accepts. A row whose face has no footprint stops the way
   row 2 does.
3. **The stops need nothing else.**
   - A hub deviation that moves the mount's hub face moves the whole mount
     stack: the rings, the stop face and the cover.
   - The contact then sees only the axial shift at the slide, because the
     slide re-poses the plate. The −7 and +72 rows of each hub edge come out
     of the same arithmetic as row 5.
   - Its tilt reaches the measure through the slide's joint parameters, as
     row 2's did before it lost its footprint.
4. **The base root is the open decision.** It is the hub's spindle axis
   today (`BODY_ROOTS`).
   - Jeff's 2026-10-29 reading is that both stops are indexed to the blade
     bores. In the graph that means the chain's far end is the blade root's
     bearing node, which the blade body roots on.
   - A deviation along the chain then moves either the stops' side or the
     blade's side, depending on which end is nearer the root.
   - The rigid-motion check is the guard. A base turn about the pitch axis is
     worth a degree per degree, so a hub edge that turns the blade bores
     against the mount must read that, and the projection's `rigid_motion`
     residuals show whether it does.
   - The two-bearing node
     (`ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_so_the_pitch_axis_is_not_a_line_through_two_supports.md`)
     must land first, or the blade's root is one point.

## Decisions taken without Jeff (each reversible)

1. **The contact is the last chain of the stop's stack that meets both
   bodies.** For the low stop that is the travel's gap, not the feather face
   the feather chain crosses.
2. **The ring is the overlap's outer rim, not the base face's.** The plate's
   face can be the narrower one; at the feather stop it is (27.442 against
   28.479).
3. **The slide holds four freedoms (a cylinder's) when it re-poses the
   plate.** The plate's spin is set by the tangential link, and a coaxial
   ring is indifferent to it.
4. **`FIRST_ORDER_DRIVER = 0.5` mm**, measured above.
5. **A tie between shift and tilt reads as the shift**, so a face whose rim
   is its ring does not print as all tilt.

## Gotchas

- **The driven browser.** The walk tools (`drive.mjs`) still work against a
  copied root.
  - The pane's marks list is every bound face in the scene, so a "lit face"
    shot of an internal face is unreadable at any zoom.
  - The faces were drawn from their own mesh triangles instead
    (`tools/faces_svg.py`) and rendered through the same driven browser.
  - Feeding `AnnotateApp.exec` through the driver's `eval` needs an async
    wrapper. A command that returns synchronously has no `.then`, and the
    eval fails with a bare HTTP 500.
- **A test helper `stop()` already existed** in `tests/test_body_propagation.py`
  for `StopResult`s. The stop fixture's names avoid it (`stop_ctx`,
  `stop_model`).
- **Python witness specs are not censused**, so `--unenrolled` lists no python
  guards. Add one per new test by hand. The file name comes from
  `guard_enumeration.specFileName`.
- **This branch moved an existing spec's anchor.** The shaft session's
  `held = _feature_holds_its_part(...)` is now `seeded = ...`, and its spec is
  re-pointed here.

## Sites

- **Reaches:** every caller of `body_propagation.edge_results` given a
  `Context` with `drive` and `contacts`, which today is only
  `scripts/build_feature_sensitivities.py`. The projection gains `drive`,
  `contacts`, and a per-stop `contact` block on each row the contact reaches.
- **Does not reach:** the first cut (`kinematic.py`), which keeps its axial
  stacks, and anything under `apps/`. No page reads the new blocks yet; that
  is S14's.
- A row on a body that the driver does not join (the blade, the links) never
  meets a contact.

## Verification

- **Default tier, in the worktree, on the final code:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider --deselect tests/test_viewer_js_suite.py --deselect tests/test_annotate_js_suite.py -rs`.
  Result: **2945 passed, 20 skipped, 6 deselected in 567 s**, recorded on the
  suite-time ledger (inside budget).
  - The two JS-suite wrappers are deselected. They are red in a worktree by
    design.
  - The skips:
    - 8 contact-suggestion checks (the main checkout's projection is
      master's, `151443f7`);
    - 11 `[real]` frames and sensitivities readers, 10 in
      `test_body_propagation.py` and 1 in `test_zone_rules.py` (not built from this
      tree);
    - one mesh that is not installed.
- **`tests/test_body_propagation.py`'s `[real]` checks against the scratch
  root**, built from this branch (`run_real.py`): **14 passed**. That includes
  the new `test_real_each_stop_row_moves_its_stops_contact_by_the_first_cuts_number`.
- `node apps/viewer/run_tests.cjs`: 523/523, its `[real]` tier skipped
  (worktree). `node apps/annotate/run_tests.cjs`: 333/333. Nothing under
  `apps/` changed, and no browser suite was added or changed.
- **The witness runner, once**, with `--repo C:/workspace/tolstack` and an
  `--only` for each of the 12 new python specs plus the one re-pointed
  (`test_a_feature_that_holds_its_own_part_turns_the_part_by_its_inverse`).
  Result: **13/13 witnessed in 3 m 21 s**. No new `tmp/mutation-witness-*`
  directory was left behind; the three there predate this session.
- **Not run here:** the default tier in the main checkout after
  `scripts/rebuild_projections.ps1`. The main checkout is on master, so a
  rebuild there would build master's code and change what Jeff's page serves.
  That run is the review's, after the merge. The rebuilt projection will show
  the six stop rows derived at the first cut's numbers, and rows 13 and 14
  `unreached`.
