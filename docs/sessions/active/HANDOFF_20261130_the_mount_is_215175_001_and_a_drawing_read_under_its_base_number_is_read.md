---
priority: high
depends_on: [the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder]   # that handoff and this one both add to scripts/run_viewer_browser_tests.mjs
model: opus   # touches the topology JSON (Jeff, 2026-11-08: opus for tolstack apps/ and topology work)
hitl: false
---

# HANDOFF 2026-11-30 — the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read: the tangential link mount in both models is the CW part, and a drawing whose run carries the bare base number counts as read for every dash on it

Source: Jeff, 2026-11-30, reading the v2 grid: "215175-002 says 'other dash
read'. 215175 is a multi-detail drawing with CW/CCW, and this model should
have the -001 (CW) config anyways." Checked by the strategy session the same
day against drawing-checker's runs. Baseline: trunk plus the handoff in
`depends_on`. Scope: `docs/topologies/` (both topologies, the map layout, the
alias table), `scripts/build_topology_projection.py` (the run join and the
status), the viewer code and words that read `drawing_runs` /
`other_dash_runs` (`apps/viewer/element_record.js`, `apps/viewer/topology.js`,
`apps/viewer/views/topology.js`), the tests and fixtures that pin the part's name or drawing,
`docs/DAG_TOPOLOGY.md` and `apps/viewer/README.md` where they state either
fact. Do NOT touch: any edge's `dimension` (the next handoff,
`v2_cites_the_sheets_already_read`, owns values); `apps/annotate/`; Jeff's
binding log `C:\workspace\tolstack\data\inbox\feature-identity\` (never
written; before/after file count and hash in the lesson).

## What was measured (2026-11-30)

- **215175 is one drawing for both hands.** drawing-checker run
  `C:\workspace\drawing-checker\data\runs\20260904_181347_215175-A`
  (`215175_A_p01.json`): title block drawing number `215175`, rev A,
  "TANGENTIAL LINK MOUNT ASSEMBLY, PROPELLER", one sheet, parts list with two
  quantity columns `QTY-001` and `QTY-002`. Find 1 is `215198-001 MOUNT,
  TANGENTIAL LINK, PROPELLER, CW` (1 / -); find 7 is `215198-002 … CCW`
  (- / 1); finds 2-6 are the same in both columns.
- **The model is the CW propeller.** Run
  `20260909_174538_217755_A.1_PROPULSION_ASSEMBLY,_PROPELLER`, sheet 1: find 41
  `215175-001 TANGENTIAL LINK MOUNT ASSEMBLY, PROPELLER, CW` qty 1; find 73
  `215175-002 … CCW` qty `-`. Every mesh in the store was extracted from the
  CW assembly's STEP, including `215175-001` and `215198-001`.
- **The topologies say -002.** Part `tan_link_mount_215175_002`, name
  "215175-002 tangential link mount", drawing `215175-002`, in
  `topology_vpa_end_stop_v2.json` and `topology_vpa_pitch_linkage.json`. The
  alias row maps it to mesh `asm217755_215175_001` and explains the mismatch
  at length. The id occurs 78 times in 19 tracked files outside
  `docs/sessions/` and `docs/issues/` (count again before editing). **Nine of
  Jeff's binding events name it** (`"part": "tan_link_mount_215175_002"` in
  `0101` to `0109` under `C:\workspace\tolstack\data\inbox\feature-identity\`),
  and so do 11 solver runs under `C:\workspace\tolstack\data\inbox\linkage-sweeps\`.
  Both are immutable. No edge id carries the dash. (An earlier version of this
  handoff said the log did not name it; that search had skipped the
  gitignored folder.)
- **Every other v2 part's dash matches the CW assembly.** Compared by drawing
  number against the product names extracted from the CW STEP: 214373-002,
  216332-001, 215071-001, 215177-001, 215735-001, 214820-002, 214700-002,
  213862-002, 213861-002, 212956-005, 213863-004, 214699-002, 214698-002,
  214958-002 all appear as written. 213668-002's mesh came from its own STEP
  and was not compared.
- **The status rule today.** `scripts/build_topology_projection.py` (the join
  about :1540-1553, the status about :1571-1600) puts a run of the bare base
  number in `other_dash_runs`, so the grid says "other dash read". On v2 that
  is 10 open dimensions: 215175 (5, run drawing `215175`), 215071-001 (2, run
  drawing `215071`), 214373-002 (3, run drawing `214373-003`). On v1 it is 8:
  215071 (1), 215177 (3), 215175 (1), 214373 (3).

## Deliverables

1. **The mount is 215175-001 everywhere a person reads it; its id stays.**
   The part's name and drawing say -001 in both topologies, and so does every
   surface that prints them (the grid, the map, the tree, the Preview, the 3D
   pane's rows). The id `tan_link_mount_215175_002` does not change: nine of
   Jeff's events and 11 solver runs name it, and an id is a key, not a label.
   Say that once, on the part, in a note a reader of the JSON will see (the id
   predates the correction and names the wrong hand). The alias row's
   evidence shrinks to the two parts-list finds above. Check that no surface
   prints the raw id where a person reads it; where one does, it prints the
   name instead. Edge and node ids do not change.
2. **A run whose drawing number is the bare base is that part's own drawing.**
   A part `NNNNNN-DDD` whose only run is drawing `NNNNNN` reads "drawing
   read", links to that run as its own, and its open dimensions join the
   list of dimensions waiting on a drawing already read. A run that names a
   different dash (`214373-003` for a `214373-002` part) stays "other dash
   read". Reaches: the grid chip, the Preview, the part's drawing link, the
   per-model counts, the waiting list. Expected on v2: read 16 → 23, other
   dash 10 → 3. State v1's numbers in the lesson.
3. **The words stay as they are.** No new chip, no new sentence. If a comment
   or a document says a base-number run is "another dash", correct it.

## Definition of done

- Rebuild the projections in the main checkout
  (`scripts/rebuild_projections.ps1`), then the test tiers the repo's table
  gives a tactical session. Value-level tests for both rules: a base-number
  run reads `read`; a different-dash run reads `other_dash_read`.
- The served page, looked at before the lesson is written, at two widths:
  the v2 grid's mount rows read "215175-001" and "drawing read"; the hub's
  three rows still read "other dash read"; the 3D pane still draws the mount
  (its alias resolves). Shots in `docs/sessions/lessons/shots/<slug>/`.
- Jeff's binding log: the same file count and the same listing hash before
  and after.
- Lesson
  (`docs/sessions/lessons/LESSONS_20261130_the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read.md`):
  every surface that printed the raw id and what it prints now; that Jeff's
  events 0101 to 0109 still fold onto the mount; v1's and v2's status counts
  before and after; any other part whose
  dash the CW parts list contradicts (name it, change nothing, file an issue).
