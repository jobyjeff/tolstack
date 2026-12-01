---
priority: high
depends_on: [the_pane_opening_browser_suites_are_green_every_run]   # both edit apps/annotate/app.js and the browser runner; that handoff is running now and is about the same moment (the pane's first load)
model: opus   # tolstack apps/ work; the done check is a look at the merged page
hitl: false
---

# HANDOFF 2026-11-30 — the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder: a saved folder grant the browser never answers about no longer leaves the 3D scene empty, and 3D-only mode keeps a drag handle between the pane and the grid

Source: Jeff, 2026-11-30, on his first look at the page after the 11-23/11-24
binding chain: "the 3d view is missing all the 3d geometry (it says 0 of 10
parts placed, no 3D model installed for this part — stick figure only for
each)" and "when viewing 3d only mode, the handle to drag the divider between
3d view and the grid/preview is missing". Both reproduced by the strategy
session the same day in Jeff's own Chrome. Baseline: trunk plus
`the_pane_opening_browser_suites_are_green_every_run`. Scope:
`apps/annotate/app.js` (`main()`'s served branch only),
`apps/annotate/storage/fsa.js`, `apps/annotate/storage/http.js`
(`ensureWriter`), `apps/viewer/storage/fsa.js`, `apps/viewer/topology.css`
and the shell code behind `#side-divider`, the two fast node suites, new
checks in the browser runner, `docs/ANNOTATION_SURFACE.md` where it describes
the grant. Do NOT touch: the form, the row menus or `runMenuItem` / `formPress`
(handoff `a_write_from_the_form_or_the_menu_never_vanishes_without_a_word`);
`installRealAnnotatorReads`, `testContextMenus`'s gating or
`apps/annotate/run_browser_check.mjs`'s harness (handoff
`the_real_browser_checks_hold_their_premise_by_construction`); Jeff's binding
log under `C:\workspace\tolstack\data\inbox\feature-identity\` (never written;
the lesson carries a before/after file count).

## What was measured (2026-11-30, Chrome on the workstation)

| | `http://127.0.0.1:8000/tolstack/viewer/topology.html?view=3d` | the same page on `http://localhost:8000` |
|---|---|---|
| Saved folder handle (IndexedDB `tolstack-annotate` and `tolstack-viewer`, store `handles`, key `repo-root`, a directory named `tolstack`) | present | none |
| `handle.queryPermission({mode: "read"})` and `{mode: "readwrite"}` | neither settled in 4 s; an unbounded await was still pending at 45 s | not applicable |
| What the pane fetched | `annotate/index.html`, one `data/topologies.json`, then nothing: no `data/kinematic/annotate.json`, no `feature-identity/log.json`, no mesh file | the read set, the log, every mesh |
| Scene | empty; `__scene.listOpenParts()` is `[]`; the parts rail has no rows; no banner | the model |
| After pressing play on the sweep | "0 of 10 parts placed", every row "no 3D model installed for this part — stick figure only" | "22 of 24 parts placed" |

The PC had been shut down for a week (a power outage on 11-24) and rebooted
that day; the tab was restored from the earlier session and hard-refreshed.
Why Chrome does not answer is not known and is not this handoff's question.

Where the pane waits: `apps/annotate/app.js`, `main()`, the served branch
(about :7698-7706) does `if (writer) await writer.init().catch(() => null);`
before `await loadAll()`. `FsaAdapter.prototype.init`
(`apps/annotate/storage/fsa.js`, about :70-79) awaits
`this._rootHandle.queryPermission(RW)` with nothing beside it. A promise that
never settles is not a rejection, so the `.catch` never runs and `loadAll()` is
never reached. `apps/viewer/storage/fsa.js` (about :43-52) has the same await
under a comment that says "init() always resolves". `ensureWriter`
(`apps/annotate/storage/http.js`, about :142-149) awaits `init()` again on the
first write. Re-check every line number before editing.

## Deliverables

1. **The pane reads and draws first; the grant is looked at beside it.** On a
   served page the models, the tree and the bindings load without waiting for
   any answer about the folder. When the answer arrives the status word
   changes, as it does today. Reaches: the embedded pane on drawing-checker's
   mount (both `127.0.0.1` and `localhost`), the dev serve on 8843. Left alone:
   the folder-only path (a page with no served projection), which cannot read
   anything until the folder is granted.
2. **A grant check always ends.** Both `init()`s settle whether or not the
   browser answers. An unanswered check reads as "ask again" (the state a
   restarted browser normally reports), never as granted. Suggestion, not
   binding: race the check against a short timer inside `init()`, so every
   caller is covered at once, `ensureWriter` included.
3. **A write on a page whose check went unanswered still ends.** Pressing the
   form's tick there either opens the browser's own permission prompt and
   writes, or says in the existing failed-write line that the folder could not
   be reached. It never hangs with nothing on screen. The wording of that line
   belongs to `a_write_from_the_form_or_the_menu_never_vanishes_without_a_word`;
   use what it left, add no new sentence.
4. **3D-only mode keeps the handle between the pane and the grid.**
   `apps/viewer/topology.css` (about :1199-1201) hides `#side-divider` and
   `.flyout__divider` under `.tv--view-3d`, so nothing can be dragged between
   the 3D pane and the grid (measured: at a 3359 px window the pane ends at
   x=1943 and the only tall separator on the page is the nav's, at x=401). In
   3D-only mode a handle sits on that seam, looks and behaves like the one in
   side-by-side, and sets the same saved grid width, so switching between the
   three modes never jumps the grid. DAG-only mode already has its handle;
   check it still does.

## Definition of done

- A browser check opens the served page with a saved handle whose permission
  check never settles and holds: the read set is fetched, parts are open in
  the scene, and the sweep's count is not "0 of". A second check holds
  deliverable 3. A third drags the seam in 3D-only mode and reads the grid's
  width before and after, then switches to side-by-side and reads it again.
  How the never-settling handle is put in place is the session's call; say in
  the lesson what it stood on.
- No new guard, gate or refusal. Each new browser check gets its mutation spec
  in the same change, as the repo requires.
- Before the definition-of-done checks, the click-around the repo asks for, on
  the real projection in the main checkout: the page in all three modes at a
  wide and a narrow window, the handle dragged in each, shots in
  `docs/sessions/lessons/shots/<slug>/`. Look at the shots.
- Default pytest once, the two fast node tiers, the browser runner with
  `--only` for each suite added or changed, the witness runner once with
  `--only` for each new spec.
- Lesson
  (`docs/sessions/lessons/LESSONS_20261130_the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder.md`):
  what the session stood the unanswered check on; what Chrome does with
  `requestPermission` from a click on such a handle if that could be observed,
  or that it could not; whether any other await in either app's boot can hang
  the same way (list them, fix none outside the scope above, file an issue for
  each); the before/after file count of Jeff's binding log.
