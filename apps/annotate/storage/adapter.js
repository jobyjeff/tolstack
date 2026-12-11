// The storage-adapter contract -- apps/viewer/storage/adapter.js's precedent,
// with one deliberate difference: this app WRITES. Every event file this app
// produces goes through `writeFeatureIdentityEvent`, never a direct FSA call
// from app.js or scene.js, so there is exactly one place a write happens and
// exactly one place `canWrite()` has to be honest.
//
// Connection states -- same three as the viewer's:
//   "disconnected"  -- no directory handle; user must connect() (picker).
//   "needs-regrant" -- a persisted handle exists but permission is "prompt";
//                      reconnect() re-grants it (must run from a click handler).
//   "ready"         -- connected and permitted; reads work.
//
// Contract (every adapter implements these):
//   getState(): "disconnected" | "needs-regrant" | "ready"
//   init(): Promise<state>
//   connect(): Promise<state>
//   reconnect(): Promise<state>
//   canWrite(): bool
//        -- true only when this transport can actually create a file under
//           data/inbox/feature-identity/. A `file://` page cannot (fetch() of
//           local binaries is CORS-blocked, per the step_tessellation spike's
//           own finding, and there is no write API at all without FSA) --
//           the app's write controls must be HIDDEN, not disabled-and-silent,
//           when this is false. See index.html's binding panel. The HTTP
//           adapter (storage/http.js) answers true: its write asks for the
//           folder at the first bind, or says in one line why it cannot.
//   readTopologyProjection(): Promise<object|null>
//        -- data/projections/viewer/topologies.json. null if absent.
//   readFeatureIdentityProjection(): Promise<object|null>
//        -- data/projections/feature-identity/bindings.json. null if absent
//           (nobody has rebuilt it, or nothing has ever been bound).
//   readPartMeshAliases(): Promise<object|null>
//        -- docs/topologies/part_mesh_aliases.json, the tracked topology-part
//           -> mesh part_id alias table. null if absent (an empty or missing
//           table just means no aliases resolve -- never an error).
//   readPartNames(): Promise<object|null>
//        -- data/projections/parts/names.json, the part number -> everyday
//           name projection (scripts/build_part_names_projection.py). null if
//           absent: a row then shows its number alone.
//   readContactSuggestions(): Promise<object|null>
//        -- data/projections/feature-identity/contact_suggestions.json, which
//           faces could be each gap edge's interface
//           (scripts/build_contact_suggestions.py). Over HTTP, the read set's
//           copy. null if absent: the bar lists no touching faces.
//   readKinematicProjection(): Promise<object|null>
//        -- data/projections/viewer/kinematic/kinematic_studies.json, the
//           projection the viewer's kinematic page renders. Sweep mode reads a
//           study's ranked contributor rows out of it. null if absent: the
//           sweep rail's contributor group is then absent too.
//   listMeshes(): Promise<Array<{sha256, label, part_id}>>
//        -- every data/meshes/<sha256>/ subdirectory that has a
//           provenance.json, read for its human label. This is how the app
//           offers a part picker with no hand-maintained catalog file to go
//           stale against data/meshes/'s own contents.
//   readMeshProvenance(sha256): Promise<object|null>
//        -- data/meshes/<sha256>/provenance.json, whole. `listMeshes` reads
//           the same file for a label; sweep mode needs
//           `extraction.instances[]`, which carries each occurrence's
//           `instance_name`, `instance_path` and `placement_world` -- the
//           3x4 row-major matrix a body pose is composed onto.
//   readMeshManifest(sha256): Promise<object|null>
//        -- data/meshes/<sha256>/manifest.json.
//   readMeshBuffer(sha256, filename): Promise<ArrayBuffer|null>
//        -- data/meshes/<sha256>/<filename> (positions.f32 / indices.u32 /
//           face_ids.u32), as raw bytes for a typed-array view.
//   listSweepRuns(): Promise<Array<{runId, ts, mechanism}>>
//        -- every data/inbox/linkage-sweeps/<run-id>.json, newest first BY
//           THE RUN'S OWN `ts` (AA.orderSweepRuns -- every adapter answers
//           through it). Not by run id: ids sort alphabetically, and
//           `vpa-pitch-s-...` beat a P1 run published two seconds later.
//           [] when the directory is absent -- a repo with no published
//           sweep is the ordinary first-run state, never an error.
//   readSweepRun(runId): Promise<object|null>
//        -- data/inbox/linkage-sweeps/<run-id>.json. The schema is checked by
//           AA.readSweepArtifact, not here: a transport's job is bytes.
//   listFeatureIdentityEventSeqs(): Promise<number[]>
//        -- the `seq` of every event in data/inbox/feature-identity/, read off
//           each file's CONTENTS (names and seqs disagree on the live log).
//           What the next event is numbered past (AA.nextEventSeq), so a new
//           event never takes a seq an event on disk already holds. [] when
//           the directory is absent.
//   writeFeatureIdentityEvent(filename, eventObject): Promise<string>
//        -- data/inbox/feature-identity/<filename>, JSON.stringify'd; resolves
//           to the name written. Throws if canWrite() is false. Append-only: a
//           write never overwrites -- an existing name is bumped to the next
//           free number (AA.bumpEventFilename).
(function (AA) {
  "use strict";

  AA.STATE = Object.freeze({
    DISCONNECTED: "disconnected",
    NEEDS_REGRANT: "needs-regrant",
    READY: "ready",
  });

  AA.NotReadyError = function (state) {
    var e = new Error("storage not ready (state: " + state + ")");
    e.name = "NotReadyError";
    e.state = state;
    return e;
  };

  // --- which transport this page boots on -----------------------------------
  //
  // NOT a second decision procedure: apps/viewer/storage/adapter.js's
  // `chooseTransport` owns it for the whole app family, and index.html loads
  // that file as a sibling so this one can call it (handoff
  // surfaces_that_state_something_false, applying viewer_transport_honest_
  // hosted's posture here).
  //
  // Annotate hands it its HTTP read adapter (storage/http.js, since handoff
  // the_scene_pane_is_one_flyout_that_reads_over_http) as the `http`
  // candidate, tried first: a served origin that publishes the projections is
  // read with no grant at all, local or hosted. Only when that probe finds
  // nothing does the old question decide -- *is this page local to the
  // reader?*: a loopback server gets the picker, a hosted origin gets
  // AA.HOSTED_NOTICE and no control. The hostname IS passed, unlike the
  // viewer's page: this app has no file:// story at all (File System Access
  // and a mesh-binary fetch both need a real origin -- see storage/fsa.js and
  // the README's "Run it"), so a loopback server is its ONLY legitimate local
  // page, and the protocol alone would leave it with no way in on any origin.
  AA.chooseTransport = function (opts) {
    opts = opts || {};
    var viewer = window.ViewerApp;
    if (!viewer || !viewer.chooseTransport) {
      throw new Error(
        "the shared transport decision did not load: this app is served " +
        "beside apps/viewer/ (its index.html loads ../viewer/storage/" +
        "adapter.js), so serve the apps/ directory, not apps/annotate/ alone"
      );
    }
    return viewer.chooseTransport({
      protocol: opts.protocol,
      hostname: opts.hostname,
      http: opts.http || null,
      fsa: opts.fsa,
    });
  };

  // Did that decision come back "hosted, so no transport at all"? The word is
  // read out of the shared frozen vocabulary (VA.TRANSPORT.UNPUBLISHED), never
  // re-spelled here, and it is read in exactly this one place so app.js does
  // not reach across into the viewer's namespace to ask.
  AA.isHosted = function (picked) {
    return !!picked && picked.kind === window.ViewerApp.TRANSPORT.UNPUBLISHED;
  };

  // What a HOSTED annotate page says instead of offering **Connect folder**.
  //
  // It states this app's own fact, not the viewer's ("the data is not
  // published on this site yet"), and deliberately so: the viewer's sentence
  // goes stale the moment drawing-checker bakes the projections, whereas this
  // one stays true either way, because what a hosted visitor cannot do is
  // WRITE. No control, no path, no command -- a reader off-machine has no
  // move here, and inventing one for them is the defect this replaces.
  AA.HOSTED_NOTICE =
    "Annotating is not available on this site — it records what it learns by " +
    "writing into the tolerance-stack repository, which only a copy of that " +
    "repository on your own machine can do.";

  // What the banner says when the connected folder holds no topology
  // projection -- this app's most likely first-run condition on a machine that
  // has never built one, and it should never look like a bug.
  //
  // PLAIN WORDS, and deliberately nothing to paste. It used to read "No
  // topology projection found. Build it: " with the build command
  // concatenated on, which put an interpreter and a backslash path on screen
  // for the reader to copy (ISSUE_20260915_annotate_banner_renders_a_terminal_
  // command_for_the_user_to_copy; apps/viewer/views/banner.js's docstring
  // records the 2026-09-10 sighting that made this a standing rule across
  // every web surface in the workspace). A BUTTON would be better still and
  // is not available: this app has no transport that could ask anything to
  // rebuild anything (ISSUE_20260910_annotate_has_no_http_read_transport), so
  // the honest interim is to say where the work happens and stop.
  //
  // It lives here, beside AA.HOSTED_NOTICE, because both are sentences this
  // app says INSTEAD of offering a way forward, and because app.js cannot be
  // loaded by the fast tier (ES module, document, WebGL) -- a constant is
  // what lets run_tests.cjs assert on the copy at all.
  //
  // It ended ", not from this page." until 2026-11-19: a page never describes
  // itself (the_viewer_says_nothing_about_itself).
  AA.NO_PROJECTION_NOTICE =
    "No topology projection to read yet. It is built in the " +
    "tolerance-stack repository.";

  // What a bind says on a page that reads over HTTP and has no folder to
  // write to -- a hosted origin, or a browser with no File System Access API
  // (storage/http.js throws it). One line, said when the reader presses the
  // control, never standing on the surface beforehand.
  AA.READ_ONLY_WRITE =
    "Binding is not available here — it writes into a copy of the " +
    "tolerance-stack repository on your own machine.";

  // What a failed bind says, by failure class: the reader gets one fixed
  // line and the storage layer's own text stays in the console and on hover.
  // `noGrant` is the viewer's own refusal (VA.FOLDER_NOT_GRANTED_NOTHING_WRITTEN,
  // apps/viewer/viewer.js), so a cancelled pick reads alike wherever the page
  // asks for the folder; apps/viewer/tests.js pairs the two.
  AA.BIND_FAILURE_CLASSES = Object.freeze(["noGrant", "readOnly", "collision", "other"]);
  AA.BIND_FAILURE_WORDS = Object.freeze({
    noGrant: "no folder was granted, so nothing was written",
    readOnly: "binding is not available here",
    collision: "this was just recorded, try again",
    other: "it could not be saved",
  });

  // Which class a storage error is: the browser's declined-grant names, the
  // adapters' own sentences (fsa.js, memory.js, http.js) and a not-ready
  // state; anything else is "other".
  AA.classifyBindFailure = function (err) {
    var name = err && err.name ? String(err.name) : "";
    var text = err && err.message ? String(err.message) : "";
    if (name === "AbortError" || name === "NotAllowedError" || name === "SecurityError" ||
        name === "NotReadyError" || /not granted|declined/.test(text)) return AA.BIND_FAILURE_CLASSES[0];
    if (text === AA.READ_ONLY_WRITE || /read-only transport/.test(text)) return AA.BIND_FAILURE_CLASSES[1];
    if (/already exists/.test(text)) return AA.BIND_FAILURE_CLASSES[2];
    return AA.BIND_FAILURE_CLASSES[3];
  };

  // "<Verb> failed · <reason>" for a write that threw `err`.
  AA.bindFailureWords = function (err, verb) {
    return (verb || "Bind") + " failed · " + AA.BIND_FAILURE_WORDS[AA.classifyBindFailure(err)];
  };

  // The pane's status: a dot and one word in the viewer's pane header, the
  // sentence on hover (handoff the_scene_pane_is_one_flyout_that_reads_over_
  // http, deliverable 2). The shell prints `word` and `sentence` verbatim and
  // colours the dot by `tone` -- one of AA.PANE_STATUS_TONES, each of which
  // apps/viewer/topology.css styles (run_tests.cjs pairs the two) -- so it
  // keeps no copy of any of them. Chosen by AA.paneStatus below.
  AA.PANE_STATUS_TONES = Object.freeze(["ok", "warn", "quiet"]);
  AA.PANE_STATUS = Object.freeze({
    live: Object.freeze({ word: "live", tone: "ok",
      sentence: "Reading the published data; binds are written to the folder you connected." }),
    folderNeeded: Object.freeze({ word: "folder needed", tone: "warn",
      sentence: "Reading the published data; the first bind asks for the tolerance-stack folder." }),
    readOnly: Object.freeze({ word: "read-only", tone: "quiet",
      sentence: "Reading the published data; binding needs the repository on your own machine." }),
    folder: Object.freeze({ word: "live", tone: "ok",
      sentence: "Reading and writing the tolerance-stack folder you connected." }),
    unread: Object.freeze({ word: "folder needed", tone: "warn",
      sentence: "Nothing is read until the tolerance-stack folder is connected." }),
  });

  // Which of those a page is in: `served` -- it reads over HTTP; `canWrite`
  // -- a folder could be granted here; `granted` -- one has been.
  AA.paneStatus = function (served, canWrite, granted) {
    if (granted) return served ? AA.PANE_STATUS.live : AA.PANE_STATUS.folder;
    if (!served) return AA.PANE_STATUS.unread;
    return canWrite ? AA.PANE_STATUS.folderNeeded : AA.PANE_STATUS.readOnly;
  };

  // Whether the shell shows that status at all (handoff the_demo_path_reads_
  // cleanly_on_a_projector): only once the reader has begun a write -- picked
  // a face to bind, armed a pick, or pressed a write. Until then the pane
  // wears no chip in either mode: a reader who only watches a sweep never
  // needs the folder, and an amber word on screen through a whole demo reads
  // as a fault. The first write asks for the folder itself (app.js,
  // nextEventSeq), and the chip is there from that moment on.
  AA.paneStatusShown = function (status, writeBegun) {
    return writeBegun ? status : null;
  };

  // Did the decision come back "read over HTTP"? Read off the shared
  // vocabulary in one place, like AA.isHosted.
  AA.isServed = function (picked) {
    return !!picked && picked.kind === window.ViewerApp.TRANSPORT.HTTP;
  };

  AA.requireReady = function (adapter) {
    if (adapter.getState() !== AA.STATE.READY) {
      throw AA.NotReadyError(adapter.getState());
    }
  };

  AA.parseJson = function (text) {
    if (!text) return null;
    try {
      return JSON.parse(text);
    } catch (_) {
      return null;
    }
  };
})(window.AnnotateApp = window.AnnotateApp || {});
