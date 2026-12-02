# Lessons — every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason (2026-12-02)

Row S12 of `docs/SCOPE_end_stop_feature_solver.md`. Jeff's list is
`docs/sessions/lessons/BIND_20261202_end_stop_surfaces.md`.

## The counts

The frames projection's coverage table (`frames.json`, built 2026-12-02 07:55Z
from the log as it stood) had 34 feature ends with no frame. After mate
inheritance (the table's `bind` column) they come to **30 distinct surfaces**.
The four ends that collapse are the shanks of two bolts with no mesh. Each takes
its frame from the bore it sits in.

| outcome | surfaces |
|---|---:|
| proposal written this session (events 0119 to 0144) | 26 |
| proposal already open since 2026-10-28, looked at again and kept (0028, 0029, 0030) | 3 |
| reason, no proposal: bound already (0117), but the fitter cannot read its frame | 1 |
| **total** | **30** |

On Jeff's list: 29 accepts (3 of them marked *look first*, at medium
confidence), 0 picks, 0 waiting on a mesh, 1 waiting on a fitter fix. The
pitch arm's link bore has two open proposals: the old one names face 78 alone,
and the new one names all four faces. Ticking the new one ratifies both (the
fold accepts proposed ⊆ bound).

**No surface on the work list lacks a mesh.** The parts with no mesh are the
NAS6403U14D tangential link bolt and the NAS8703DU8 pitch arm bolt. Their four
shank features read their frames from the tangential link bushing bore, the
MS14103-3 inner race bore, the pitch arm link bore and the arm-end MS14101-3
inner race bore. All four of those bores are proposed.

## The binding log, before and after

`C:\workspace\tolstack\data\inbox\feature-identity\`, `sha256sum *` piped through
`sha256sum`:

| | files | digest of the files that existed before |
|---|---:|---|
| before (session start) | 119 | `d0907ef2fc86e969b22b939cd34a27bd74b01e5e2ca558d6b13d4c9e7f057362` |
| after the write | 145 | `d0907ef2fc86e969b22b939cd34a27bd74b01e5e2ca558d6b13d4c9e7f057362` |

`sha256sum -c` passed on all 119. The 26 new files all have `verdict: proposed`,
`recorded_by: agent:every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason`.

## Where the contact engine gave nothing, and why

- **Three bores whose mate has no mesh** (`status: no_mesh`): the arm-end
  MS14101-3 inner race bore, the MS14103-3 inner race bore and the tangential
  link flanged bushing bore. In each case the
  bolt on the other side is not tessellated. Proposed from the shape alone: both
  halves of the only bore of that radius on the part.
- **MS14103-3 inner race end ↔ bushing flange top** (`no_contact`): the bearing
  mesh is one solid placed with the link, so its faces lean on the lug's axis and
  fail the plane-on-plane angle test. Both sides were proposed from the model's
  own note (race face 11, flange face 18). Race face 11 is at medium confidence.
- **Piston body top face**: it touches nothing (0.100 below the upper head's
  recess floor), by design. Proposed from the model note (face 1).
- **Piston body flange face (v1 datum A)**: v1 declares it a datum feature, not an
  interface, so no contact row exists in v1. The v2 seat node
  `piston_body_plate_flange_seat` pairs the same face 109 with the plate.
- **Upper head step face**: the travel edge is a clearance by design
  (`no_contact`). The proposal from 2026-10-28 (face 110, the face Jeff named)
  stands.
- **Wrong rather than empty, `pitch_arm_clocking_fastener_clearance`**: its rank-1
  row is the locating boss in its bore. Two edges between the same two parts get
  one list. This is the class
  `ISSUE_20261201_two_seats_between_the_same_two_parts_get_the_same_contact_list…`
  already names, so I appended an addendum there. The blade root's clocking holes
  were proposed from the model's note and the hole geometry: all 12 faces through
  solids 17, 19 and 15 fit one cylinder.
- Where the engine grouped more faces than the feature has, the proposal left them
  out, and its note says so. Body shoulder 168 plus 27, 29 and 31: those three are
  inside the top boss and the head cannot reach them. Bolt shank 36 and 37 plus 7
  and 9: faces 7 and 9 are the cotter-pin end, past both bores.

## Rules added to the proposer (`scripts/propose_bindings.py`)

1. **A proposal names the whole feature.** A row's `face_ids` (with `--face` taking
   several) must all be on one mesh, each must be the shape the end asks for, and
   `fit_face_set` must read them together as one surface or one pattern. Anything
   else is `wrong_shape`. A set larger than an open proposal is a new proposal.
   One no larger is `already_there`. Any face that was rejected refuses the whole
   set.

   > **Correction (review, 2026-12-02):** the rule is a subset test, not a size
   > test. A set whose every face is already in one open proposal is
   > `already_there`. A set of the same size with a different face is a new
   > proposal. The module docstring said "no larger" too and was corrected
   > in `7b10e5ed`. The annotator and the fold already handled multi-face proposals, so only
   the writer lacked the rule.
2. **At a node two parts share, the face must be on the end's own part.** The old
   part check accepted either part's mesh, while the event was keyed to the edge's
   part. A face on the wrong side of a seat would have been filed under the other
   part's feature. Tested red without the rule.

## Things the next agent should know

- **Rendering a proposal to look at it.** The recipe that read well: serve the
  worktree's `apps/` with `data/` from the main checkout, and open
  `apps/annotate/index.html?embedded=1`. Then `transparency off`;
  `__scene.setPartTints(new Map([[sha, "#8c8c8c"]]))`, because the part palette
  includes orange and swallows the mark; `__scene.markFace(sha, f, "picked")` for
  orange marks. Frame ONE occurrence: `camera face` frames every occurrence, so a
  bearing drawn at both link ends comes out as two dots. Use the face box through
  `_occurrenceNodes(sha)[0].matrix` into `_frameBox`, and look along the face's
  own axis or normal turned by that matrix. A mark on a duplicated solid is
  z-fought: the blade root's boss exists twice in its mesh (solids 2 and 17).
- **The viewer's links**: `topology=<model>&node=<node>&pane=1`. A shared seat
  opens as the interface, with both parts' features. Never add
  `study=vpa_end_stop_v2_blade_pitch_at_the_stops`: it is a kinematic study, a
  `study` param does not find it, and a `kinematic` param ignores `node`. All 30
  links were opened on the live page at 127.0.0.1:8000, and each selected its
  feature's pin. I read three by eye
  (`shots/<slug>/link_pitch_link_upper_race_bore.jpg`,
  `link_tan_link_flanged_bushing_plate_seat.jpg`, `link_piston_body_top_face.jpg`):
  the Preview names the feature and the pane opens.
- **The live page shows "Data is older than the latest code — needs a rebuild".**
  That is the main checkout's tree against its projections. It predates this
  session and is not caused by it. The batch merge's rebuild clears it.
- **Two standing bindings give the solver a wrong radius.** 0115 binds the
  pitch link's arm-end race bore to the outside of the eye (r 9.000). Filed as
  `ISSUE_20261202_the_pitch_links_arm_end_race_bore_is_bound_to_the_eyes_outside.md`,
  `needs: jeff`. 0112 binds the mount-end inner race bore to the outer race's OD.
  It was already filed in 2026-11-23 and is on Jeff's list. Both are also in the
  last table of the BIND file.
- **Already filed, not re-filed:** the pitch arm's clocking holes have no fit
  (`ISSUE_20261201_the_pitch_arms_clocking_holes_are_two_coaxial_holes_no_fit_reads.md`).

## Projections I rebuilt in the main checkout

From this branch at `4d8fb40e`, clean, through the provenance gate:
`feature-identity/bindings.json`, the served `viewer/feature-identity/log.json`
(the annotator reads proposals from this one), `feature-geometry/fits.json` and
`feature-geometry/frames.json`. The coverage table now marks all 29 surfaces that
needed one as proposed.

## Found on arrival

The main checkout's `git status --porcelain=v1 --untracked-files=all` was empty.

## Blocked actions

None.

## Verification record

- Default tier, in this worktree, at `c7c51e57`:
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider -rfEs`.
  Result: **1 failed, 2789 passed, 1 skipped, 4 deselected in 559.7 s**. The one
  failure is `tests/test_viewer_js_suite.py`, the deliberate worktree red: the
  viewer's `[real]` tier has no projection here. The skip is
  `test_fit_bound_features.py:433` (a 2026-10-01 re-extraction that is not
  installed). The suite-time ledger has the row; it is inside budget. `-n 16` is
  refused here because xdist is not installed.
- After the run I changed `docs/ANNOTATION_SURFACE.md` and these docs, then re-ran
  the tests that read them: `tests/test_mesh_route_doc_facts.py`,
  `tests/test_propose_bindings.py` and the claims tests. 65 passed.
- `node apps/viewer/run_tests.cjs`: 521/521, with the `[real]` tier skipped (no
  projection in a worktree). `node apps/annotate/run_tests.cjs`: 335/335.
- No browser suite and no witness spec was added or changed. `apps/` is untouched,
  and python tests are not censused as guards, so the witness runner had nothing to
  run. The new shared-seat test was shown red with its rule disabled.
