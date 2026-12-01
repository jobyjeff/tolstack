# LESSONS 2026-11-30 — the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder

## What changed

- `apps/annotate/app.js` `main()`, served branch: the saved grant's look
  (`writer.init()`) runs beside `loadAll()`, no longer before it. The status is
  redrawn when the look settles.
- Both `storage/fsa.js`: `queryPermission` and `requestPermission` are raced
  against `FsaAdapter.PERMISSION_WAIT_MS` (`query` and `request`). An
  unanswered or rejected look gives `NEEDS_REGRANT`, never `READY`. An
  unanswered ask throws a message containing "not granted", so
  `AA.classifyBindFailure` puts it in the no-grant class. The failed-write
  line is then the existing "… failed · folder access was not granted".
  This adds no new sentence to the page. `init()` reads its handle through
  `_savedHandle()`, so the fast tier can supply one.
- `apps/annotate/storage/http.js` `ensureWriter`: a writer already in
  `NEEDS_REGRANT` goes straight to `reconnect()`. A second look would wait out
  the query timer inside the click and spend its user activation before
  `requestPermission` runs.
- `apps/viewer/topology.css`: `.tv--view-3d` hides only `#topopane`. With the
  DAG's region gone, `#side-divider` sits on the seam between the pane and the
  grid. It is the same control and sets the same `state.sideWidth`, so the
  three views share one grid width. The witness spec that anchored on the old
  rule (`…region-is-hidden-the-map-with-it__5043a12f`) was re-pointed. So was
  `annotate__http-the-first-write-asks…__9bd30ed1`, whose anchor was the
  `ensureWriter` line.

## What the unanswered check stood on

The handle is real: the page context's own origin-private folder
(`navigator.storage.getDirectory()`), stored under `repo-root` in both
`tolstack-annotate` and `tolstack-viewer` IndexedDB, the way a grant stores
it. It is put there by visiting a static file on the same origin first
(`saveOriginFolderAsGrant`). An init script then replaces
`FileSystemHandle.prototype.queryPermission` / `requestPermission` in every
frame with versions that never settle, counts the calls, and switches to
answering on `window.__answerPermission(word)`. Each `browser.newPage()` is
its own context, so the folder and the store are discarded with the page.
The "granted" half of the tick check writes its event into that private
folder, never into the repo. Headless Chrome 158 has `queryPermission` on
OPFS handles, and the suite's premise check reports when it does not.

## Chrome's `requestPermission` on such a handle, from a click

This could not be observed. Headless Chrome shows no prompt, and in the
checks the method is replaced. Whether real Chrome, after a restart, shows its
prompt for a handle whose `queryPermission` never answers is still unknown.
The code covers both outcomes: if a prompt appears and Jeff answers within
`request` (20 s), the tick writes. Otherwise the tick ends in the no-grant
line, and a second tick asks again.

## Other awaits on either app's boot that can hang this way

None was fixed. All are in `docs/issues/ISSUE_20261130_boot_awaits_that_can_still_wait_for_ever.md`:
HTTP probe `fetch`es (`HttpAdapter.init`, `_probeRebuild`), every served read
under `loadAll` (data JSON, meshes), the IndexedDB `get` after the open, which
has its own timer, and File System Access reads through a granted handle on
the folder-only page.

## Click-around (real projection, worktree apps on drawing-checker's mounts)

Shots are in `shots/the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder/`:
three views × {before, hover on the handle, dragged 120 px}, at 2560×1300 and
1440×900. In every view the handle is present, and the grid's width carries
across views with no jump (2560: 1148→1268 side by side, →1388 in 3D, →1508
in DAG). The page never scrolls sideways, there are no page errors, and 21
parts are open. One thing seen that the handoff did not ask about: at 2560
the switch to 3D keeps the side-by-side camera framing, so the model sits
small in the left third. Filed as
`ISSUE_20261130_the_3d_view_keeps_the_side_by_side_framing_so_the_model_sits_in_a_corner.md`.

## Jeff's binding log

`C:\workspace\tolstack\data\inbox\feature-identity\` listed 116 entries before
the session and 116 after. Nothing wrote there.

## Gotchas

- The shared projection carried a dirty 11-25 build stamp, so
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` failed its
  pairing check. `scripts/rebuild_projections.ps1` in the main checkout (on
  master, clean, about 10 min) fixed it, and 618/618 followed. This branch
  changes no builder input, so a master-built projection pairs with it.
- `pytest -n 16 --dist loadfile` is not available in this venv (no xdist).
  The default tier was run serially.
- I started the witness batch before pytest found the rotted `ensureWriter`
  anchor, so that one spec was run in a second `--only` invocation.
