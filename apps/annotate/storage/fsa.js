// File System Access adapter -- the real static-local backend. Modelled on
// apps/viewer/storage/fsa.js, with the one difference that module's own
// docstring calls out: THIS app writes. The directory handle points at the
// tolstack repo root and is requested `mode: "readwrite"`, because the one
// thing this app produces -- a feature-identity event -- lands under
// data/inbox/feature-identity/ inside that same tree.
//
// Static-transport reality (the handoff's own words): a `file://` page can
// neither `fetch()` a local binary (CORS; the step_tessellation spike hit
// this first) nor write one, so this adapter is only ever reachable from a
// page served over http(s) -- see this app's README for the one-line static
// server command. `FsaAdapter.isSupported()` is what index.html asks before
// offering "Connect folder" at all; a `file://` load or a browser with no
// File System Access API falls back to the in-memory adapter's demo, exactly
// like the viewer's `?mock=1`.
//
// Classic script; browser globals are touched only inside methods, so this
// file loads harmlessly under the node vm sandbox used by run_tests.cjs.
(function (AA) {
  "use strict";

  var IDB_NAME = "tolstack-annotate";
  var IDB_STORE = "handles";
  var HANDLE_KEY = "repo-root";
  var RW = { mode: "readwrite" };

  function FsaAdapter() {
    this._state = AA.STATE.DISCONNECTED;
    this._rootHandle = null;
    // What a write's reads keep (handoff a_bind_on_the_pitch_plate_writes_in_
    // seconds_and_says_so_while_it_waits): the inbox is append-only and one
    // file per event, never rewritten, so an event file read once is that
    // event for the rest of the page -- by name, as the folder lists it. A
    // write used to read the whole inbox three times (at the grant, for the
    // next seq, and again to publish), 2025 folder calls on Jeff's 101-file
    // log; now the listing is read each time and only a new name is opened.
    this._events = {};
    this._dirs = {};
  }

  // How many reads of an event folder run at once on a cold read (the
  // first after the grant): sequential awaits were most of that read's
  // seconds.
  var PARALLEL_READS = 16;

  // `work(item)` over `items`, `limit` at a time, results in order.
  async function inParallel(items, limit, work) {
    var out = new Array(items.length);
    var next = 0;
    async function lane() {
      while (next < items.length) {
        var i = next++;
        out[i] = await work(items[i]);
      }
    }
    var lanes = [];
    for (var k = 0; k < Math.min(limit, items.length); k++) lanes.push(lane());
    await Promise.all(lanes);
    return out;
  }

  FsaAdapter.isSupported = function () {
    return typeof window !== "undefined" &&
      typeof window.showDirectoryPicker === "function";
  };

  FsaAdapter.prototype.getState = function () { return this._state; };
  FsaAdapter.prototype.canWrite = function () { return this._state === AA.STATE.READY; };

  // How long the browser is given to answer about the saved folder, in ms
  // (handoff the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_
  // about_the_folder). Chrome was measured leaving `queryPermission` on a
  // saved handle unsettled for 45 s and more after a restart, and a promise
  // that never settles is not a rejection: the served pane waited on it and
  // never read its models. `query` bounds the look at boot and before a
  // write; an unanswered look reads as "ask again" (NEEDS_REGRANT), never as
  // granted. `request` bounds a gesture's ask, which may stand behind the
  // browser's own prompt -- long enough to answer one, short enough that a
  // tick with no prompt behind it ends. Writable, so a check can shorten it.
  FsaAdapter.PERMISSION_WAIT_MS = { query: 1500, request: 20000 };

  // `promise`'s answer, or `unanswered` once `ms` has passed without one (a
  // rejection reads as unanswered too).
  function answerWithin(promise, ms, unanswered) {
    return new Promise(function (resolve) {
      var timer = setTimeout(function () { resolve(unanswered); }, ms);
      Promise.resolve(promise).then(function (value) { clearTimeout(timer); resolve(value); },
        function () { clearTimeout(timer); resolve(unanswered); });
    });
  }
  var UNANSWERED = "unanswered";

  // A gesture's ask for the folder: the browser's answer, or a throw the
  // failed-write line reads as the no-grant class (AA.classifyBindFailure).
  async function askFor(handle) {
    var perm = await answerWithin(handle.requestPermission(RW),
      FsaAdapter.PERMISSION_WAIT_MS.request, UNANSWERED);
    if (perm === UNANSWERED) {
      throw new Error("the browser did not answer; read/write permission was not granted");
    }
    return perm;
  }

  // The saved folder handle, or null (the IndexedDB open has its own timer).
  FsaAdapter.prototype._savedHandle = function () {
    return idbGet(HANDLE_KEY);
  };

  // Always settles: no saved handle, an unreadable store and an unanswered
  // check each end in a state.
  FsaAdapter.prototype.init = async function () {
    this._rootHandle = await this._savedHandle().catch(function () { return null; });
    if (!this._rootHandle) {
      this._state = AA.STATE.DISCONNECTED;
    } else {
      var perm = await answerWithin(this._rootHandle.queryPermission(RW),
        FsaAdapter.PERMISSION_WAIT_MS.query, UNANSWERED);
      this._state = perm === "granted" ? AA.STATE.READY : AA.STATE.NEEDS_REGRANT;
    }
    return this._state;
  };

  // MUST be called from a user gesture (the "Connect folder" button click).
  FsaAdapter.prototype.connect = async function () {
    var handle = await window.showDirectoryPicker(RW);
    var perm = await askFor(handle);
    if (perm !== "granted") {
      this._state = AA.STATE.NEEDS_REGRANT;
      throw new Error("read/write permission was not granted");
    }
    this._rootHandle = handle;
    await idbSet(HANDLE_KEY, handle).catch(function () {});
    this._state = AA.STATE.READY;
    return this._state;
  };

  FsaAdapter.prototype.reconnect = async function () {
    if (!this._rootHandle) return this.connect();
    var perm = await askFor(this._rootHandle);
    this._state = perm === "granted" ? AA.STATE.READY : AA.STATE.NEEDS_REGRANT;
    if (this._state !== AA.STATE.READY) throw new Error("re-grant was declined");
    return this._state;
  };

  FsaAdapter.prototype.readTopologyProjection = function () {
    return this._readJson(AA.CONFIG.topologyProjection);
  };

  FsaAdapter.prototype.readFeatureIdentityProjection = function () {
    return this._readJson(AA.CONFIG.featureIdentityProjection);
  };

  FsaAdapter.prototype.readPartMeshAliases = function () {
    return this._readJson(AA.CONFIG.partMeshAliases);
  };

  FsaAdapter.prototype.readContactSuggestions = function () {
    return this._readJson(AA.CONFIG.contactSuggestions);
  };

  FsaAdapter.prototype.readPartNames = function () {
    return this._readJson(AA.CONFIG.partNamesProjection);
  };

  FsaAdapter.prototype.readKinematicProjection = function () {
    return this._readJson(AA.CONFIG.kinematicProjection);
  };

  // The installed meshes' checksums: the meshes folder's directory names,
  // listed with no file opened (listMeshes reads every provenance for its
  // label, which the log does not carry).
  FsaAdapter.prototype._meshShas = async function () {
    AA.requireReady(this);
    var dir = await this._dir(AA.CONFIG.meshesDir, false);
    if (!dir) return [];
    var out = [];
    for await (var entry of dir.entries()) {
      if (entry[1].kind === "directory") out.push(entry[0]);
    }
    return out.sort();
  };

  FsaAdapter.prototype.listMeshes = async function () {
    AA.requireReady(this);
    var dir = await this._dir(AA.CONFIG.meshesDir, false);
    if (!dir) return [];
    var out = [];
    for await (var entry of dir.entries()) {
      var name = entry[0], handle = entry[1];
      if (handle.kind !== "directory") continue;
      var provenance = await this._readJson(AA.CONFIG.meshesDir.concat([name, "provenance.json"]));
      out.push({
        sha256: name,
        label: provenance ? provenance.label : name,
        part_id: provenance ? provenance.part_id : null,
      });
    }
    return out;
  };

  // linkage's published sweep runs. READ-ONLY: there is deliberately no
  // writer for this directory on this adapter -- the inbox is linkage's to
  // write and append-only (data/inbox/ convention, repo CLAUDE.md), and sweep
  // mode is a viewer of a solver's output.
  FsaAdapter.prototype.listSweepRuns = async function () {
    AA.requireReady(this);
    var dir = await this._dir(AA.CONFIG.linkageSweepsDir, false);
    if (!dir) return [];
    var ids = [];
    for await (var entry of dir.entries()) {
      var name = entry[0], handle = entry[1];
      if (handle.kind !== "file" || !/\.json$/i.test(name)) continue;
      ids.push(name.replace(/\.json$/i, ""));
    }
    // Each run is read for its `ts`: "latest" means newest published, and
    // only the document knows that.
    var out = [];
    for (var i = 0; i < ids.length; i++) {
      var doc = null;
      try { doc = await this.readSweepRun(ids[i]); } catch (err) { doc = null; }
      out.push(AA.sweepRunEntry(ids[i], doc));
    }
    return AA.orderSweepRuns(out);
  };

  FsaAdapter.prototype.readSweepRun = function (runId) {
    return this._readJson(AA.CONFIG.linkageSweepsDir.concat([runId + ".json"]));
  };

  FsaAdapter.prototype.readMeshProvenance = function (sha256) {
    return this._readJson(AA.CONFIG.meshesDir.concat([sha256, "provenance.json"]));
  };

  FsaAdapter.prototype.readMeshManifest = function (sha256) {
    return this._readJson(AA.CONFIG.meshesDir.concat([sha256, "manifest.json"]));
  };

  FsaAdapter.prototype.readMeshBuffer = async function (sha256, filename) {
    AA.requireReady(this);
    var handle = await this._file(AA.CONFIG.meshesDir.concat([sha256, filename]));
    if (!handle) return null;
    return (await handle.getFile()).arrayBuffer();
  };

  // Every event file's own `seq`. A file that does not parse throws: a write
  // numbered past a log this page cannot read could collide with it.
  FsaAdapter.prototype.listFeatureIdentityEventSeqs = async function () {
    var seqs = [];
    (await this._readEventFiles()).forEach(function (event) {
      if (event && typeof event.seq === "number") seqs.push(event.seq);
    });
    return seqs;
  };

  // Every event file in the inbox, parsed, in the folder's listing order:
  // the listing is read every time (an agent may have proposed since), a
  // name already read is not opened again (this._events). A file that does
  // not parse throws, as it always has, and is not kept.
  FsaAdapter.prototype._readEventFiles = async function () {
    AA.requireReady(this);
    var segs = AA.CONFIG.featureIdentityEventsDir;
    var dir = await this._dir(segs, false);
    if (!dir) return [];
    if (!this._primed) {
      this._primed = true;
      await this._primeFromServedLog();
    }
    var names = [];
    for await (var entry of dir.entries()) {
      if (entry[1].kind === "file" && /\.json$/i.test(entry[0])) names.push(entry[0]);
    }
    var self = this;
    var fresh = names.filter(function (name) { return !Object.prototype.hasOwnProperty.call(self._events, name); });
    var read = await inParallel(fresh, PARALLEL_READS, function (name) {
      return self._readJson(segs.concat([name]));
    });
    fresh.forEach(function (name, i) { self._events[name] = read[i]; });
    this._listed = names;
    return names.map(function (name) { return self._events[name]; });
  };

  // The cold read's shortcut (handoff the_pane_answers_a_hover_while_it_
  // opens, option 1 of ISSUE_20261119_the_first_write_of_a_page_still_opens_
  // every_event_file_to_find_the_next_seq): the served log names the file
  // each of its events came from (AA.SERVED_LOG_FILES_FIELD), so the first
  // read after the grant opens that one file and takes those events as read
  // -- an event file is never rewritten, so its name is its event -- and
  // opens only the names the served log does not have. A served log that is
  // missing, unreadable or names no files leaves every file to be opened, as
  // before.
  FsaAdapter.prototype._primeFromServedLog = async function () {
    var doc = null;
    try { doc = await this._readJson(AA.CONFIG.servedIdentityLog); } catch (_) { doc = null; }
    var files = doc && doc[AA.SERVED_LOG_FILES_FIELD];
    if (!files || typeof files !== "object" || !Array.isArray(doc.events)) return;
    var byId = {};
    doc.events.forEach(function (event) { if (event && typeof event.event_id === "string") byId[event.event_id] = event; });
    var self = this;
    Object.keys(files).forEach(function (name) {
      var event = byId[files[name]];
      if (event && !Object.prototype.hasOwnProperty.call(self._events, name)) self._events[name] = event;
    });
  };

  // Append-only: never overwrites. A target that already exists is bumped to
  // the next free number, and the name actually written is returned.
  // The log, read off the folder itself: every event in the inbox (the
  // freshest source there is -- an agent's proposals land there with no
  // rebuild) and the installed meshes. The served log's shape.
  FsaAdapter.prototype.readFeatureIdentityLog = async function () {
    var events = (await this._readEventFiles()).filter(function (event) {
      return event && typeof event.event_id === "string";
    });
    // ...and the file each came from, which the served log carries on.
    var self = this;
    var files = {};
    (this._listed || []).forEach(function (name) {
      var event = self._events[name];
      if (event && typeof event.event_id === "string") files[name] = event.event_id;
    });
    var log = { schema: AA.SERVED_LOG_SCHEMA, events: events, installed_meshes: await this._meshShas() };
    log[AA.SERVED_LOG_FILES_FIELD] = files;
    return log;
  };

  // Rewrite the served log (AA.CONFIG.servedIdentityLog). A copy of the
  // inbox, not an event: it is replaced whole, and the next rebuild writes
  // the same bytes from Python.
  FsaAdapter.prototype.writeServedIdentityLog = async function (doc) {
    AA.requireReady(this);
    var segs = AA.CONFIG.servedIdentityLog.slice();
    var leaf = segs.pop();
    var dir = await this._dir(segs, /* create */ true);
    var fileHandle = await dir.getFileHandle(leaf, { create: true });
    var writable = await fileHandle.createWritable();
    await writable.write(JSON.stringify(doc, null, 2) + "\n");
    await writable.close();
    return leaf;
  };

  FsaAdapter.prototype.writeFeatureIdentityEvent = async function (filename, eventObject) {
    AA.requireReady(this);
    var dir = await this._dir(AA.CONFIG.featureIdentityEventsDir, /* create */ true);
    var exists = true;
    while (exists) {
      try {
        await dir.getFileHandle(filename, { create: false });
        filename = AA.bumpEventFilename(filename);
      } catch (err) {
        if (err && err.name !== "NotFoundError") throw err;
        exists = false;
      }
    }
    var fileHandle = await dir.getFileHandle(filename, { create: true });
    var writable = await fileHandle.createWritable();
    await writable.write(JSON.stringify(eventObject, null, 2) + "\n");
    await writable.close();
    return filename;
  };

  // A feature's views (handoff a_suggestion_opens_on_its_own_view): their own
  // inbox, read whole every time -- it is small, and an agent may have
  // written since. A missing folder is no views yet.
  FsaAdapter.prototype.readFeatureViewLog = async function () {
    AA.requireReady(this);
    var segs = AA.CONFIG.featureViewEventsDir;
    var dir = await this._dir(segs, false);
    var events = [];
    if (dir) {
      var names = [];
      for await (var entry of dir.entries()) {
        if (entry[1].kind === "file" && /\.json$/i.test(entry[0])) names.push(entry[0]);
      }
      names.sort();
      var self = this;
      events = await inParallel(names, PARALLEL_READS, function (name) { return self._readJson(segs.concat([name])); });
    }
    return { schema: AA.FEATURE_VIEW_LOG_SCHEMA, events: events.filter(Boolean) };
  };

  // Append-only, as an identity event is: a taken name is bumped.
  FsaAdapter.prototype.writeFeatureViewEvent = async function (filename, eventObject) {
    AA.requireReady(this);
    var dir = await this._dir(AA.CONFIG.featureViewEventsDir, /* create */ true);
    for (;;) {
      try {
        await dir.getFileHandle(filename, { create: false });
        filename = AA.bumpEventFilename(filename);
      } catch (err) {
        if (err && err.name !== "NotFoundError") throw err;
        break;
      }
    }
    var fileHandle = await dir.getFileHandle(filename, { create: true });
    var writable = await fileHandle.createWritable();
    await writable.write(JSON.stringify(eventObject, null, 2) + "\n");
    await writable.close();
    return filename;
  };

  // The served copy of the views (AA.CONFIG.servedViewLog), replaced whole.
  FsaAdapter.prototype.writeServedViewLog = async function (doc) {
    AA.requireReady(this);
    var segs = AA.CONFIG.servedViewLog.slice();
    var leaf = segs.pop();
    var dir = await this._dir(segs, /* create */ true);
    var fileHandle = await dir.getFileHandle(leaf, { create: true });
    var writable = await fileHandle.createWritable();
    await writable.write(JSON.stringify(doc, null, 2) + "\n");
    await writable.close();
    return leaf;
  };

  FsaAdapter.prototype._readJson = async function (segments) {
    AA.requireReady(this);
    var handle = await this._file(segments);
    if (!handle) return null;
    return AA.parseJson(await (await handle.getFile()).text());
  };

  // Walk from the root handle down a path; null if any segment is missing.
  FsaAdapter.prototype._file = async function (segments) {
    var parts = segments.slice();
    var leaf = parts.pop();
    var dir = await this._dir(parts, false);
    if (!dir) return null;
    try {
      return await dir.getFileHandle(leaf);
    } catch (_) {
      return null;
    }
  };

  // A directory handle stays good for the page, so one found is kept by its
  // path (this._dirs): every file read walked from the root, three or four
  // folder calls before the one that mattered. A missing directory is not
  // kept -- it may be created by the next write.
  FsaAdapter.prototype._dir = async function (segments, create) {
    var dirs = this._dirs || (this._dirs = {});
    var key = segments.join("/");
    if (dirs[key] && dirs[key].root === this._rootHandle) return dirs[key].handle;
    var dir = this._rootHandle;
    for (var i = 0; i < segments.length; i++) {
      try {
        dir = await dir.getDirectoryHandle(segments[i], { create: !!create });
      } catch (_) {
        return null;
      }
    }
    dirs[key] = { root: this._rootHandle, handle: dir };
    return dir;
  };

  // --- tiny IndexedDB key/value (handles survive restart) -----------------
  // Identical to apps/viewer/storage/fsa.js's own copy -- not shared because
  // classic scripts have no import, and forking one tiny helper is cheaper
  // than inventing a load-order dependency between two independent apps.

  function idbOpen() {
    return new Promise(function (resolve, reject) {
      if (typeof indexedDB === "undefined") { reject(new Error("no IndexedDB")); return; }
      var settled = false;
      var done = function (fn, arg) { if (!settled) { settled = true; fn(arg); } };
      var timer = setTimeout(function () { done(reject, new Error("IndexedDB open timed out")); }, 2500);
      var req = indexedDB.open(IDB_NAME, 1);
      req.onupgradeneeded = function () { req.result.createObjectStore(IDB_STORE); };
      req.onsuccess = function () { clearTimeout(timer); done(resolve, req.result); };
      req.onerror = function () { clearTimeout(timer); done(reject, req.error); };
      req.onblocked = function () { clearTimeout(timer); done(reject, new Error("IndexedDB blocked")); };
    });
  }

  function idbGet(key) {
    return idbOpen().then(function (db) {
      return new Promise(function (resolve, reject) {
        var req = db.transaction(IDB_STORE, "readonly").objectStore(IDB_STORE).get(key);
        req.onsuccess = function () { resolve(req.result || null); };
        req.onerror = function () { reject(req.error); };
      });
    });
  }

  function idbSet(key, value) {
    return idbOpen().then(function (db) {
      return new Promise(function (resolve, reject) {
        var tx = db.transaction(IDB_STORE, "readwrite");
        tx.objectStore(IDB_STORE).put(value, key);
        tx.oncomplete = function () { resolve(); };
        tx.onerror = function () { reject(tx.error); };
      });
    });
  }

  AA.FsaAdapter = FsaAdapter;
})(window.AnnotateApp = window.AnnotateApp || {});
