// The viewer's one write: a sign-off on the model's hit-list (handoff
// every_feature_and_edge_is_on_a_hit_list, 2026-12-10).
//
// Every other method under storage/ reads (adapter.js's docstring). This one
// writes, and only into data/inbox/model-review/ (VA.CONFIG.modelReviewInbox)
// and the served copy of it (VA.CONFIG.modelReviewLog under projectionDir),
// through a File System Access grant on the repo root asked for from inside
// the click that signs -- the shape apps/annotate/storage/http.js gives its
// writer. A folder the annotator was already granted on this origin is tried
// first (its saved handle, read and never written), so Jeff is asked at most
// once per browser.
//
// Append-only: a taken file name is bumped, never overwritten. The served
// copy is rewritten whole from the inbox after each write, the bytes
// tolerance_stack.model_review.write_served_log writes from Python.
(function (VA) {
  "use strict";

  var RW = { mode: "readwrite" };
  // Where a grant is remembered: this page's own store, and the annotator's
  // (apps/annotate/storage/fsa.js's IDB_NAME / IDB_STORE / HANDLE_KEY), read only.
  VA.REVIEW_HANDLE_STORES = Object.freeze([
    { db: "tolstack-viewer-review", store: "handles", key: "repo-root" },
    { db: "tolstack-annotate", store: "handles", key: "repo-root" },
  ]);

  function idbGet(idb, where) {
    return new Promise(function (resolve) {
      if (!idb) return resolve(null);
      var open;
      try { open = idb.open(where.db); } catch (_) { return resolve(null); }
      open.onupgradeneeded = function () {
        if (!open.result.objectStoreNames.contains(where.store)) open.result.createObjectStore(where.store);
      };
      open.onerror = function () { resolve(null); };
      open.onsuccess = function () {
        var db = open.result;
        if (!db.objectStoreNames.contains(where.store)) { db.close(); return resolve(null); }
        var req = db.transaction(where.store, "readonly").objectStore(where.store).get(where.key);
        req.onsuccess = function () { db.close(); resolve(req.result || null); };
        req.onerror = function () { db.close(); resolve(null); };
      };
    });
  }

  function idbPut(idb, where, value) {
    return new Promise(function (resolve) {
      if (!idb) return resolve(false);
      var open;
      try { open = idb.open(where.db); } catch (_) { return resolve(false); }
      open.onupgradeneeded = function () {
        if (!open.result.objectStoreNames.contains(where.store)) open.result.createObjectStore(where.store);
      };
      open.onerror = function () { resolve(false); };
      open.onsuccess = function () {
        var db = open.result;
        // A handle the store cannot clone is not remembered; the write goes on.
        try {
          var tx = db.transaction(where.store, "readwrite");
          tx.objectStore(where.store).put(value, where.key);
          tx.oncomplete = function () { db.close(); resolve(true); };
          tx.onerror = function () { db.close(); resolve(false); };
        } catch (_) {
          db.close();
          resolve(false);
        }
      };
    });
  }

  async function dirOf(root, segments, create) {
    var dir = root;
    for (var i = 0; i < segments.length; i++) {
      try {
        dir = await dir.getDirectoryHandle(segments[i], { create: !!create });
      } catch (err) {
        if (!create && err && err.name === "NotFoundError") return null;
        throw err;
      }
    }
    return dir;
  }

  // opts: {indexedDB, showDirectoryPicker} -- the browser's, or a test's.
  function ReviewWriter(opts) {
    opts = opts || {};
    var w = typeof window !== "undefined" ? window : {};
    this._idb = opts.indexedDB !== undefined ? opts.indexedDB : w.indexedDB;
    this._picker = opts.showDirectoryPicker || w.showDirectoryPicker;
    this._root = null;
  }

  ReviewWriter.isSupported = function () {
    return typeof window !== "undefined" && typeof window.showDirectoryPicker === "function";
  };

  // The repo root, granted read-write: a remembered one first, else the
  // picker. Called from inside the click that signs.
  ReviewWriter.prototype.grant = async function () {
    if (this._root && (await this._root.queryPermission(RW)) === "granted") return this._root;
    var stores = VA.REVIEW_HANDLE_STORES;
    for (var i = 0; i < stores.length; i++) {
      var handle = await idbGet(this._idb, stores[i]);
      if (!handle || typeof handle.queryPermission !== "function") continue;
      var state = await handle.queryPermission(RW);
      if (state !== "granted") state = await handle.requestPermission(RW);
      if (state === "granted" && await dirOf(handle, ["data"], false)) {
        this._root = handle;
        if (i > 0) await idbPut(this._idb, stores[0], handle);
        return handle;
      }
    }
    if (typeof this._picker !== "function") throw new Error("this browser cannot write the folder");
    var picked = await this._picker.call(typeof window !== "undefined" ? window : null, RW);
    if (!(await dirOf(picked, ["data"], false))) throw new Error("choose the tolstack folder");
    this._root = picked;
    await idbPut(this._idb, stores[0], picked);
    return picked;
  };

  // Every sign-off in the inbox, in file-name order, with the names.
  ReviewWriter.prototype.readInbox = async function () {
    var root = await this.grant();
    var dir = await dirOf(root, VA.CONFIG.modelReviewInbox, false);
    var named = [];
    if (dir) {
      for await (var entry of dir.entries()) {
        if (entry[1].kind === "file" && /\.json$/i.test(entry[0])) named.push(entry);
      }
    }
    named.sort(function (a, b) { return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0; });
    var out = [];
    for (var i = 0; i < named.length; i++) {
      var text = await (await named[i][1].getFile()).text();
      out.push({ name: named[i][0], event: VA.parseJson(text) });
    }
    return out;
  };

  // Write one sign-off: `build(seq)` returns the event (VA.buildReviewEvent),
  // numbered past every one in the inbox. Resolves {filename, event, events}
  // -- `events` the whole inbox after the write, for the page's fold.
  ReviewWriter.prototype.write = async function (lineId, build) {
    var root = await this.grant();
    var inbox = await this.readInbox();
    var fileNo = 0, seq = 0;
    inbox.forEach(function (f) {
      var m = /^(\d{4})_/.exec(f.name);
      if (m) fileNo = Math.max(fileNo, parseInt(m[1], 10));
      if (f.event && typeof f.event.seq === "number") seq = Math.max(seq, f.event.seq);
    });
    var event = build(seq + 1);
    var dir = await dirOf(root, VA.CONFIG.modelReviewInbox, true);
    var filename = VA.reviewFilename(fileNo + 1, lineId);
    for (;;) {
      try {
        await dir.getFileHandle(filename, { create: false });
        fileNo += 1;
        filename = VA.reviewFilename(fileNo + 1, lineId);
      } catch (err) {
        if (err && err.name !== "NotFoundError") throw err;
        break;
      }
    }
    var fh = await dir.getFileHandle(filename, { create: true });
    var w = await fh.createWritable();
    await w.write(JSON.stringify(event, null, 2) + "\n");
    await w.close();
    var events = inbox.map(function (f) { return f.event; }).concat([event]);
    var served = VA.CONFIG.projectionDir.concat(VA.CONFIG.modelReviewLog);
    var leaf = served[served.length - 1];
    var sdir = await dirOf(root, served.slice(0, -1), true);
    var sh = await sdir.getFileHandle(leaf, { create: true });
    var sw = await sh.createWritable();
    await sw.write(JSON.stringify({ schema: VA.REVIEW_LOG_SCHEMA, events: events }, null, 2) + "\n");
    await sw.close();
    return { filename: filename, event: event, events: events };
  };

  VA.ReviewWriter = ReviewWriter;
})(window.ViewerApp = window.ViewerApp || {});
