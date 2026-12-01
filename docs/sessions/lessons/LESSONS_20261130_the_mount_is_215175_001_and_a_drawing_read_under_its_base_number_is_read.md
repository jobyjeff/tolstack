# LESSONS 2026-11-30 — the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read

## What changed

- **The mount is 215175-001 where a person reads it.** In both topologies the
  part's `name` and `drawing` say -001. The id `tan_link_mount_215175_002`
  stays, and a `naming_note` on the part says why (the id came before the
  correction and names the CCW hand). The v1 part's long note now says less.
  The v2 edge notes that said "Value to come from 215175-002's drawing" now
  say -001 (5 notes, plus 3 more naming its bores and lug). Two node notes
  said "the alias row's other hand". That wording is gone. The alias row's
  evidence now holds only the two parts-list finds (41 and 73) and the mesh.
  No edge id or node id changed. `map_vpa_end_stop_v2.json` names only the
  id, so it is unchanged.
- **A run filed under the bare base number is the part's own drawing**
  (`scripts/build_topology_projection.py::part_drawing_runs`). Runs of the
  exact number and runs of the bare base both go into `drawing_runs`, newest
  first. `other_dash_runs` holds only runs of a different dash number of the
  same base. The `DRAWING_STATUSES` comment, the `element_record.js` comment
  and the viewer README's chip row say the same thing now. No word changed and
  no chip was added.

## Surfaces that printed the raw id

None. The probe (`tests/debug_mount_is_cw_20261130.mjs`) read every frame's
visible text, at 1440 and 2560 wide and again with the 3D pane open. Nothing
printed `tan_link_mount_215175_002`, `215175_002` or `215175-002`. Before
this change, the 215175-002 a reader saw came from the part's `name` and
`drawing`, not from its id.

## What the page shows now (real projection, rebuilt from this branch)

- Grid, v2: the mount group's part cell reads `215175-001` / tangential link
  mount. Each of its five open rows reads `drawing read` and links to
  `20260904_181347_215175-A`. The hover says "drawing 215175 rev A", which is
  the number of the run.
- The hub's three open rows still read `other dash read` and link to the
  214373-003 run.
- Preview: "a dimension of 215175-001 tangential link mount rev A", and
  `215175-001` links to the 215175 run.
- 3D pane: the tree reads "215175-001 tangential link mount 7 of 7". The
  mesh `asm217755_215175_001` is open and visible, so the alias still
  resolves. The 7 bound features are Jeff's events 0101 to 0109, still
  folded onto the mount.
- Shots: `shots/the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read/`.

## Status counts, before → after

The "before" is the main checkout's projection built at 2026-12-01T00:26Z
from trunk's tree. The "after" is that projection rebuilt from this branch.
drawing-checker's runs are the same in both.

| model | read | other dash read | not read | no drawing |
|---|---:|---:|---:|---:|
| v2 `vpa_end_stop_v2` | 21 → 31 | 13 → 3 | 0 → 0 | 18 → 18 |
| v1 `vpa_pitch_linkage` | 3 → 9 | 9 → 3 | 0 → 0 | 6 → 6 |

The handoff expected v2 to go from 16 → 23 read and 10 → 3 other dash. The
"other dash" count is 3 as expected: the hub's 3 rows, the one real other
dash (214373-003 against 214373-002). The read count went up by 10, not 7:

- 215175-001 (5) and 215071-001 (2) moved from other dash to read, as the
  handoff measured.
- 216332-001 (blade root, 3 dimensions) moved too. Its bare-base run arrived
  after the handoff was written: `20261130_161409_216332_C.1_...`, at 16:14
  on 2026-11-30.
- The "before" read count was already 21, not 16. I did not trace which runs
  made up the extra 5. They are exact-number reads, and this change does not
  move them.

> **Review addendum, 2026-11-30.** Traced: the extra 5 are two exact-number
> runs that arrived the same afternoon as 216332's, after the handoff was
> measured — `20261130_161251_213861-002_A.1_PITCH_LINK,_PROPELLER` (1 open
> v2 dimension) and `20261130_161352_214820-002_A.1_BUSHING,...` (4). With
> those and 216332 (3), the handoff's 16 / 10 become this table's 21 / 13
> before the change, and every row of the table re-derives from the rebuilt
> projection (`REVIEW_20261130_<slug>.md`).

On v1, these moved to read: 215177-001 (3), 215175-001 (1), 215071-001 (1)
and 216332-001 (1). The hub's 3 rows stay other dash read.

## Other parts' dash numbers against the CW parts list

I found nothing new. 213668-002 (the one part the handoff did not compare) is
not on 217755-001 A.1's parts list at all. A search of all nine pages of run
`20260909_174538` finds no 213668 and no 215176, its sub-assembly. So the
list can neither confirm nor contradict it. No issue filed.

There are still -002 mentions in `docs/tolerance_stacks/`
(`stack_rotor_fastener_length.json`, `WORKSHEET_rotor_fastener_length.md`,
`WORKSHEET_vpa_output_to_pitch_plate.md`). They are not about this model's
mount. They transcribe a drawing that balloons the CCW 215175-002 (item 72),
so they are correct as written and I left them alone. The fixtures from
before the fold (`tests/fixtures/topology_pitch_system_before_the_fold.json`)
are history and stay as they were.

## Jeff's binding log

`C:\workspace\tolstack\data\inbox\feature-identity\` had 116 files before
and after. I hashed the sha256 of each file's sha256 in sorted order:
`fd4f2255ca4a614e3cefecead2858a1cdd7a40f640b469c7619cf9c694be4044` before,
and the same after (recorded in the run record below). Nothing wrote there.

## Gotchas

- **`rebuild_projections.ps1` can only run its own checkout's scripts**, and
  it needs `venv-win` from the main checkout. So "rebuild in the main
  checkout" builds trunk's code. That is wrong for a branch that changes a
  builder. I ran the same nine steps from the worktree, each with
  `--data-root C:/workspace/tolstack/data`, using a scratch shell script. The
  provenance gate accepted this because the branch contains trunk. The shared
  projection now carries this branch's stamp (`8a5a8b99`, clean). The review
  will rebuild after its merge.
- **The nav is a `<select>` now.** Older probes wait for
  `[data-nav-kind="topology"]` to be *visible*, and an `<option>` never is.
  Wait for `state: "attached"`, and open the 3D pane with `#pane-handle`.
- **The grid row text does not include the part number.** The number sits in
  the group's part cell, and in the `title` of the row's first cells. Pick
  rows by `data-id` and not by their text.
- **`scene-view` names meshes, not topology parts.** Look for the mount as
  `asm217755_215175_001`.
- A `cat > file` with no heredoc in a Bash call waits on stdin until the
  timeout. Write edit scripts with the Write tool.

## The run record

| what | where | result |
|---|---|---|
| projections: the nine steps of `rebuild_projections.ps1`, run from this worktree with `--data-root` set to the main checkout | worktree code at `8a5a8b99`, main checkout's `data/` | all steps exit 0, kinematic 2 of 2 built, provenance clean |
| default pytest, serial (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`) | worktree, at `cf6023e3` | 2623 passed, 1 failed, 1 skipped, 4 deselected. 504 s, inside budget, ledger row recorded. The failure is `test_viewer_js_suite` (the known worktree red: it has no projection). The skip is `test_fit_bound_features.py:433`: the re-extraction is not installed. |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | worktree source, projection rebuilt from this branch | 618/618 |
| `node apps/annotate/run_tests.cjs` | worktree | 331/331 |
| browser runner `--only` | not run | this branch adds or changes no browser suite |
| witness runner `--only` | not run | this branch adds or changes no guard or spec |
| binding log after | `C:\workspace\tolstack\data\inbox\feature-identity\` | 116 files, `fd4f2255…4044`, the same as before |
