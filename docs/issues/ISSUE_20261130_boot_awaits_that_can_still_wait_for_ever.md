---
type: bug
priority: low
status: deferred
area: apps/viewer storage, apps/annotate storage
reporter: agent
class: unbounded_boot_await
found_by: docs/sessions/HANDOFF_20261130_the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder.md
defer_until: 2026-12-31
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# Boot awaits in both apps that can still wait for ever

The 2026-11-30 handoff bounded the one await that was seen to hang (the saved
folder's `queryPermission`, and the gesture's `requestPermission`, in both
apps' `storage/fsa.js`). Its lesson was asked to list the other awaits on
either app's boot path that would hang the same way: a promise that never
settles is not a rejection, so a `.catch` beside it does nothing. None of
these was seen to hang; each one could, and none is fixed:

| Site | What it awaits | Bounded? |
|---|---|---|
| `apps/viewer/storage/http.js`, `HttpAdapter.prototype.init` (`_fetchQuiet` of each candidate's `topologies.json`) | `fetch` | no timer: a server that accepts the connection and never answers holds both apps' `chooseTransport` |
| `apps/viewer/storage/http.js`, `_probeRebuild` (awaited inside `init`) | `fetch` | no timer, same shape |
| every served read after that (`readDataJson`, `readMeshJson`, `readMeshBytes`) under the annotator's `loadAll` | `fetch` | no timer; a stalled mesh holds `loadAll`, and the exec queue behind it (`ISSUE_20260911_annotate_queued_commands_hang_if_loadall_throws` covers the throw, not the stall) |
| both `storage/fsa.js` `idbGet` | the `get` request after `idbOpen` | `idbOpen` has a 2.5 s timer; the transaction's request has none |
| both `storage/fsa.js`, the folder-only page's reads through a granted handle (`getDirectoryHandle`, `getFile`) | File System Access | no timer |

A shape that would cover the fetches at once: an `AbortSignal.timeout(...)`
passed by `HttpAdapter._fetch`, reading as the same "absent" a failed fetch
already reads as. The idb request could take the same timer `idbOpen` has.
Whether a stalled mesh should fail the whole load or only that part is a
design call for whoever takes this.
