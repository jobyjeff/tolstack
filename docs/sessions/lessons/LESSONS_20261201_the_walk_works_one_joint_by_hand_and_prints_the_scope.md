# LESSONS 2026-12-01 — the_walk_works_one_joint_by_hand_and_prints_the_scope

Run on 2026-12-02. The page is `REVIEW_20261202_one_joint_by_hand.md`, with
4 shots in `shots/the_walk_works_one_joint_by_hand_and_prints_the_scope/`.
Each shot was read before the page cited it, and the six that were not read
were deleted. The page also cites one shot from the proposals handoff
(`pitch_plate_link_flanged_bushing_bore.jpg`), which I read too.

## How the tree was served

- **The walked tree:** `integration` `674ede78`, this branch's base, with
  all seven 12-01 tolstack handoffs merged. linkage's re-solve handoff is
  merged into linkage `integration` `64aa201`, but **not into linkage
  master**: the main checkout has no `linkage/resolve.py`.
- **The scratch roots** (under `C:/workspace/tolstack/data/scratch/`, all gitignored):
  - `walk1202`: inbox, meshes and projections copied fresh from the main
    checkout, plus `pristine_fi` (an untouched copy of the log). All eleven
    builders were run from this worktree with `--data-root`
    (`walk1202_tools/build.sh`, log `walk1202.build.log`), every one exit 0
    and stamped `674ede786379`.
  - `walk1202_lug`: the same, plus one hypothetical `bound` copy of
    proposal 0128.
  - `walk1202_all`: the same, plus hypothetical `bound` copies of every open
    proposal on a study end (29: 0119–0144 by `feature_key`, and 0028–0030
    re-keyed from their v0 edge-end form).

  Only identity, fits, frames, kinematic and sensitivities were rebuilt for
  the two what-if roots. Each runs in about a second.
- **linkage:** `git archive integration | tar -x` into
  `data/scratch/walk1202_linkage`, then run as `python -m linkage.resolve`
  **from that directory**, with linkage's venv and without `-I`. The cwd
  then shadows the venv's editable install, which points at the main
  checkout. `--data-root C:/workspace/linkage/data`, `--sweeps-dir`
  tolstack's inbox. Its outputs (`resolve_mount.json`, `resolve_lug.json`)
  and case files are in `walk1202_tools/`.
- **The page:** `walk1202_tools/drive.mjs` (the previous walk's driver,
  retargeted) on port 8893 at 3840 × 2160, driven by `walk7.py` and `face.py`.
  8000 was not served, rebuilt from or Rebuilt.
- **Independent arithmetic:** `hand.py` (numpy, from linkage's venv; tolstack's
  venv has no numpy). It reads the mesh's triangles, `frames.json`,
  `fits.json` (for the placement) and the sweep. It never imports
  `tolerance_stack`. `intersect.py` brute-forces the two-zone intersection,
  and an SLSQP one-liner confirmed it.

## The binding log

145 files before and after, digest
`3406eae78720505861f39ac07db644d02d1acd0f6b4a3dff98ed5a3251d35f7c`, both
times. This is the same recipe as the chain lessons. It matches the
proposals lesson's 145 "after", so nobody wrote between that session and
this one.

## What the walk could not check, and why

- **The lug on the merged tree.** Its bore is only proposed. The page works
  it on a scratch copy with the proposal accepted, and says so on every
  line. Once Jeff accepts 0128, `test_real_the_lug_waits_on_its_binding`
  reddens, as already filed (`ISSUE_20261202_a_real_test_turns_the_suite_red_when_jeff_accepts_the_lug_binding.md`).
- **The mount bore's real number.** Its binding is the wrong face, so the
  row's 1.4958 is right for the face and wrong for the part. The real
  Ø 12.290 bore's length is unmeasured until it is rebound.
- **Frames for planes, by hand.** Only the two bores were re-measured off the
  mesh. No plane footprint was rechecked independently, so S1 is `built`, not
  `checked`.
- **The +72 joint for a blade-body point.** Neither hand joint is on the
  blade, so the 0°-pitch trap in `geometry.values` was not exercised.
- **Real Chrome and a real folder grant.** The page's context had no folder,
  so nothing it did could write.
- **The whole browser tier and the witness gate.** Both are the review's.
  This diff is `docs/` only.

## Traps for the next walk

- **A plate-body (or blade-body) joint's lever arm comes off the sweep's
  geometry, not `points[i].joints`.** At −7 the plate is 64.466 up and turned
  1.63°. Its sensitivities are to body-fixed coordinates, so the arm must be
  body-fixed too. My first lug run used the world joint and got a wrong arm.
- **`build_feature_identity_projection.py` refuses a `bound` event carrying
  `confidence`, `basis`, `contact_rank` or `surface_class`.** Strip them when
  turning a proposal into a hypothetical bind.
- **A v0 proposal (0028–0030) has `stack_key` and `direction`, not
  `feature_key`.** A scan by `feature_key` must use `.get`.
- **The form opens on the first editable feature of the part**, which for
  `tan_link_mount` was the base face, not the bore. Pick a feature by its
  full id when it matters.
- **`linkage.resolve`'s result** is `stops[i].cases` as a dict keyed by case
  name, and each case is `measures.blade_pitch.{nominal, resolved,
  difference, predicted, gap}`.

## Decisions taken in the walk

- **The lug as a what-if, not a substitution.** The handoff allows the
  propagation lesson's edge when the lug has no frame. I worked that edge (part 3) and
  added the lug on a scratch log (part 3b), because the lug is the night's
  named target.
- **The scope file's header now reads "Status 2026-12-02".** Only the Status
  cells and that header changed.
- **Table 5 shows one zone per edge**, the larger at −7, since only the lug
  (a gap tonight) has two.

## Issues

- **New:** `ISSUE_20261202_with_every_proposal_accepted_ten_of_the_seventeen_unframed_edges_still_stop_in_the_propagation.md`
  (feature, high, strategy).
- **Addenda:**
  - `ISSUE_20261201_feature_zones_leave_three_rules_to_the_next_link.md`:
    the "take the smaller" stop-gap undercounts tube plus orientation by
    19%. The intersection is 0.4250.
  - `ISSUE_20261202_eight_of_the_eleven_…`: the first-order flag measures
    tilt, but re-solving shows the joint's travel is what matters.
  - `ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`:
    the mount bore is bound to r 2.415, the form suggests r 6.145, and the
    BIND list does not carry it.
- **Cited, not refiled:** the node-size loader, the clocking holes, the five
  joints the reduction does not know, held-by-the-feature, the NAS8703 sheet,
  the 0115 and 0112 bindings, the lug's red test.

## Found on arrival

Nothing. The worktree was clean at `674ede78`, and the main checkout's
`git status` was clean. Every write outside this worktree went under
`data/scratch/walk1202*` (gitignored): the three roots, `walk1202_tools`,
`walk1202_linkage`, `walk1202.build.log` and `walk1202.driver.log`. All of
them are safe to delete after the review.

## Blocked actions

None.

## Test record

Every run was in this worktree, on `515d7e7a` (the page, the lesson, the
issues and the scope's Status column). The diff is `docs/` only. No suite,
guard or spec changed, so neither the browser runner nor the witness runner
was run.

- **`node apps/annotate/run_tests.cjs`:** 335/335.
- **`node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/walk1202`:**
  623/623, with `[real]` armed against this tree's rebuilt projection.
- **Default tier:**
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`
  gave **1 failed, 2875 passed, 1 skipped, 4 deselected in 490.94 s**,
  single process. It is on the ledger (492 s, inside budget).
  - The failure is `tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green`,
    the documented worktree red. Its tier was run armed (above).
  - The skip is `test_fit_bound_features.py:433`, the re-extraction that is
    not installed.
