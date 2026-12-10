// In-memory adapter -- ?mock=1 demo and the fast-tier tests. Modelled on
// apps/viewer/storage/memory.js's role, extended with a captured `written`
// list (there is nothing to persist a write to in memory, so a test reads
// what WOULD have been written instead) and a `writable` fixture flag, so the
// "a transport that can't write must hide the write controls" rule has
// something to exercise without a real read-only FSA grant.
(function (AA) {
  "use strict";

  function MemoryAdapter(fixtures) {
    this._state = AA.STATE.DISCONNECTED;
    this._fixtures = fixtures || {};
    this._writable = this._fixtures.writable !== false; // default true
    this.written = [];
  }

  MemoryAdapter.prototype.getState = function () { return this._state; };
  MemoryAdapter.prototype.canWrite = function () {
    return this._state === AA.STATE.READY && this._writable;
  };

  MemoryAdapter.prototype.init = async function () {
    this._state = AA.STATE.READY;
    return this._state;
  };
  MemoryAdapter.prototype.connect = MemoryAdapter.prototype.init;
  MemoryAdapter.prototype.reconnect = MemoryAdapter.prototype.init;

  MemoryAdapter.prototype.readTopologyProjection = async function () {
    return this._fixtures.topologyProjection || null;
  };
  MemoryAdapter.prototype.readFeatureIdentityProjection = async function () {
    return this._fixtures.featureIdentityProjection || null;
  };
  MemoryAdapter.prototype.readPartMeshAliases = async function () {
    return this._fixtures.partMeshAliases || null;
  };
  MemoryAdapter.prototype.readContactSuggestions = async function () {
    return this._fixtures.contactSuggestions || null;
  };
  MemoryAdapter.prototype.readPartNames = async function () {
    return this._fixtures.partNames || null;
  };
  MemoryAdapter.prototype.readKinematicProjection = async function () {
    return this._fixtures.kinematicProjection || null;
  };
  MemoryAdapter.prototype.listMeshes = async function () {
    var manifests = this._fixtures.meshManifests || {};
    var provenance = this._fixtures.meshProvenance || {};
    return Object.keys(manifests).map(function (sha256) {
      var p = provenance[sha256];
      return { sha256: sha256, label: p ? p.label : sha256, part_id: p ? p.part_id : null };
    });
  };

  MemoryAdapter.prototype.listSweepRuns = async function () {
    var runs = this._fixtures.sweepRuns || {};
    return AA.orderSweepRuns(Object.keys(runs).map(function (runId) {
      return AA.sweepRunEntry(runId, runs[runId]);
    }));
  };
  MemoryAdapter.prototype.readSweepRun = async function (runId) {
    return (this._fixtures.sweepRuns || {})[runId] || null;
  };

  MemoryAdapter.prototype.readMeshProvenance = async function (sha256) {
    return (this._fixtures.meshProvenance || {})[sha256] || null;
  };

  MemoryAdapter.prototype.readMeshManifest = async function (sha256) {
    var manifests = this._fixtures.meshManifests || {};
    return manifests[sha256] || null;
  };
  MemoryAdapter.prototype.readMeshBuffer = async function (sha256, filename) {
    var byPart = (this._fixtures.meshBuffers || {})[sha256];
    return (byPart && byPart[filename]) || null;
  };

  // The folder, in memory: the fixture's events (`featureIdentityEvents`, as
  // they would sit on disk) plus everything written since.
  MemoryAdapter.prototype.listFeatureIdentityEventSeqs = async function () {
    return (this._fixtures.featureIdentityEvents || []).concat(
      this.written.map(function (w) { return w.event; }))
      .map(function (e) { return e && e.seq; })
      .filter(function (seq) { return typeof seq === "number"; });
  };

  MemoryAdapter.prototype.writeFeatureIdentityEvent = async function (filename, eventObject) {
    if (!this.canWrite()) {
      throw new Error("storage cannot write (read-only transport, or not ready)");
    }
    while (this.written.some(function (w) { return w.filename === filename; })) {
      filename = AA.bumpEventFilename(filename);
    }
    this.written.push({ filename: filename, event: eventObject });
    return filename;
  };

  // The views, in memory: the fixture's (`featureViewEvents`) plus those
  // written since (`viewsWritten`).
  MemoryAdapter.prototype.readFeatureViewLog = async function () {
    var written = (this.viewsWritten || []).map(function (w) { return w.event; });
    return { schema: AA.FEATURE_VIEW_LOG_SCHEMA, events: (this._fixtures.featureViewEvents || []).concat(written) };
  };

  MemoryAdapter.prototype.writeFeatureViewEvent = async function (filename, eventObject) {
    if (!this.canWrite()) throw new Error("storage cannot write (read-only transport, or not ready)");
    this.viewsWritten = this.viewsWritten || [];
    while (this.viewsWritten.some(function (w) { return w.filename === filename; })) {
      filename = AA.bumpEventFilename(filename);
    }
    this.viewsWritten.push({ filename: filename, event: eventObject });
    return filename;
  };

  MemoryAdapter.prototype.writeServedViewLog = async function () { return null; };

  AA.MemoryAdapter = MemoryAdapter;
})(window.AnnotateApp = window.AnnotateApp || {});
