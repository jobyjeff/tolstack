// Headless runner for the viewer's JS tests (the fast tier of forge
// CONVENTIONS.md §7). Loads the same classic scripts test.html loads into a vm
// sandbox that supplies a fake `window` and a minimal DOM shim, then runs
// ViewerApp.runTests(). Exits non-zero on any failure.
//
//   node apps/viewer/run_tests.cjs                     # this checkout
//   node apps/viewer/run_tests.cjs --repo C:\workspace\tolstack
//
// The --repo argument is the worktree escape hatch: data/ (and therefore
// data/projections/viewer/) exists only in the MAIN checkout, so from a worktree
// point the node-fs tier at the main checkout or it reports itself skipped.
// A BORROWED PROJECTION IS STILL PAIRED AGAINST THIS TREE -- see "is the
// projection this run will read built from THIS tree?" below and the module it
// points at; --repo says where the file is, never that its contents may be
// taken on trust.
//
// The DOM shim is forge apps/notes/run_tests.cjs's, extended with the few things
// the viewer's views touch (style, remove-by-tag queries, getAttribute defaults).
const vm = require("vm");
const fs = require("fs");
const path = require("path");
const http = require("http");

const here = __dirname;
// The wall time the closing summary prints runs from here: loading the
// sources and starting the stand-in servers are part of what a caller waits for.
const STARTED = Date.now();
const SLOWEST_SHOWN = 8;
const argv = process.argv.slice(2);
const repoFlag = argv.indexOf("--repo");
const repoRoot = repoFlag === -1
  ? path.resolve(here, "..", "..")
  : path.resolve(argv[repoFlag + 1]);
// The tree whose SOURCE is under test -- always this checkout, never --repo,
// for the same reason VIEWER_SRC is: `fixtures.js` is read from `here`, so the
// tree the projection has to be paired against is the one `here` sits in.
const sourceRoot = path.resolve(here, "..", "..");

// --- minimal DOM shim ---------------------------------------------------
function makeDocument() {
  function Node(tag) {
    this.tagName = (tag || "").toUpperCase();
    this.childNodes = [];
    this.attributes = {};
    // A plain bag, plus the two custom-property methods a real CSSStyleDeclaration
    // has: VA.cropFigure sets `--crop-ratio` on a crop's frame, and a `style`
    // object without setProperty throws rather than recording it. Stored under
    // the property's own name so a test can read it back the way it was written.
    this.style = {
      setProperty: function (name, value) { this[name] = value; },
      getPropertyValue: function (name) {
        return this[name] === undefined ? "" : this[name];
      },
    };
    this._className = "";
    this._text = "";
    this._html = null;
    this.value = "";
    this.nodeType = tag === undefined ? 3 : 1;
    var self = this;
    this.classList = {
      add: function (c) { var s = self._classSet(); s.add(c); self._className = Array.from(s).join(" "); },
      remove: function (c) { var s = self._classSet(); s.delete(c); self._className = Array.from(s).join(" "); },
      contains: function (c) { return self._classSet().has(c); },
    };
  }
  Node.prototype._classSet = function () {
    return new Set((this._className || "").split(/\s+/).filter(Boolean));
  };
  Object.defineProperty(Node.prototype, "className", {
    get: function () { return this._className; },
    set: function (v) { this._className = v || ""; },
  });
  Node.prototype.appendChild = function (c) { this.childNodes.push(c); c.parentNode = this; return c; };
  // `class` is set through setAttribute on SVG nodes (className is read-only
  // there), so the shim has to keep the two in step or querySelectorAll(".x")
  // would see an HTML row and miss the rail mark beside it.
  Node.prototype.setAttribute = function (k, v) {
    this.attributes[k] = v;
    if (k === "class") this._className = String(v);
  };
  Node.prototype.getAttribute = function (k) {
    return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null;
  };
  Object.defineProperty(Node.prototype, "textContent", {
    get: function () {
      if (this.nodeType === 3) return this._text;
      var s = this._text || "";
      this.childNodes.forEach(function (c) { s += c.textContent; });
      return s;
    },
    set: function (v) { this.childNodes = []; this._text = String(v); this._html = null; },
  });
  Object.defineProperty(Node.prototype, "innerHTML", {
    get: function () { return this._html == null ? "" : this._html; },
    set: function (v) { this.childNodes = []; this._text = ""; this._html = String(v); },
  });
  Node.prototype.click = function () {
    if (typeof this.onclick === "function") this.onclick({ preventDefault: function () {} });
  };
  Node.prototype.addEventListener = function (type, fn) {
    (this._listeners || (this._listeners = {}))[type] = fn;
  };
  Node.prototype._walk = function (fn) {
    this.childNodes.forEach(function (c) { fn(c); if (c._walk) c._walk(fn); });
  };
  // Supports "tag", ".class" and "tag.class" — the last is what lets a test say
  // querySelectorAll("tr.el-row") without matching a chip of the same class.
  function matcher(sel) {
    sel = sel.trim();
    var dot = sel.indexOf(".");
    var tag = dot === -1 ? sel : sel.slice(0, dot);
    var cls = dot === -1 ? null : sel.slice(dot + 1);
    return function (n) {
      if (tag && n.tagName !== tag.toUpperCase()) return false;
      if (cls && !(n._classSet && n._classSet().has(cls))) return false;
      return true;
    };
  }
  Node.prototype.querySelectorAll = function (sel) {
    var out = [], m = matcher(sel);
    this._walk(function (n) { if (n.nodeType === 1 && m(n)) out.push(n); });
    return out;
  };
  Node.prototype.querySelector = function (sel) { return this.querySelectorAll(sel)[0] || null; };

  return {
    createElement: function (tag) { return new Node(tag); },
    // The shim has no namespaces; an SVG node is a Node with a tag like any
    // other. What it DOES have to reproduce is the method existing, because
    // VA.svg falls back to createElement when it does not — and that fallback
    // is the browser-only bug the fast tier must not paper over.
    createElementNS: function (_ns, tag) { return new Node(tag); },
    createTextNode: function (t) { var n = new Node(); n.nodeType = 3; n._text = String(t); return n; },
  };
}

const sandbox = { console };
sandbox.window = sandbox;
sandbox.document = makeDocument();
// The page's ORIGIN, which is a real input to the views now: whether a link to
// a local file can be followed at all is a property of it (VA.localFileUrl /
// VA.originOpensLocalFiles, measured 2026-09-15 -- an http page cannot open a
// file:// URL and the click silently does nothing). file:// is the viewer's
// own default origin, so that is what the shim reports; a test that wants the
// other answer sets `window.location.protocol` and restores it.
sandbox.location = { protocol: "file:", hostname: "", search: "" };
sandbox.URL = { createObjectURL: function () { return "blob:x"; } };
sandbox.setTimeout = setTimeout;
sandbox.clearTimeout = clearTimeout;

// --- is the projection this run will read built from THIS tree? -----------
//
// The [real] tier compares `apps/viewer/fixtures.js` -- read from `here`, this
// checkout -- against `data/projections/viewer/*`, which is gitignored, shared
// by every worktree and rebuilt by hand. Those two can come from different
// trees, and when they do the comparison is not a check at all: on 2026-09-24
// the batch merge's candidate ran this tier at 514/514 against a projection
// built BEFORE the merge, merged, rebuilt, and got 513/514 out of exactly the
// same code (ISSUE_20260924_fixture_shape_drift_is_invisible_until_the_
// gitignored_projection_is_rebuilt). The fixture-shape guard was comparing the
// new fixtures against the old projection and agreeing with itself.
//
// So the tier asks first, and WHAT IT ASKS lives in one module of its own --
// `scripts/projection_freshness.cjs`, whose header states the four questions it
// puts to git and, just as importantly, what is still outside them. It is a
// module rather than a function here for two reasons: three more readers trust
// the same shared projection without asking (ISSUE_20260924_other_real_tiers_
// still_read_the_shared_projection_untested_for_freshness), and the questions
// themselves needed widening on evidence -- an untracked file in a globbed
// input directory and a `dirty: true` stamp both read as fresh until 2026-09-30
// (ISSUE_20260924_the_projection_freshness_pairing_reads_tracked_head_content_
// only). Do not restate the claim here; read it there.
//
// WHAT A WORKTREE IS SUPPOSED TO DO, decided here rather than left to the
// caller (the handoff asked for the reasoning in the diff). `--repo` borrows
// the main checkout's projection; the borrowed projection is freshness-checked
// against THIS worktree's tree, and a borrow that fails is loud -- a failed
// check and a skipped tier, not a downgraded pass. The alternative considered
// was accepting the borrow and softening the verdict, and it was rejected
// because it makes the pre-merge candidate test unable to produce a trustworthy
// answer at all: the merge candidate is exactly the moment the pairing has to
// be falsifiable, and "this cannot be read as a pass" is not the same as "this
// would have caught it". A worktree must NOT rebuild the shared projection to
// clear the red -- `data/` is one directory shared by every live worktree -- so
// the remedy the message names is a rebuild in the checkout that owns it.
const { projectionFreshness } =
  require(path.join(here, "..", "..", "scripts", "projection_freshness.cjs"));

// The node-fs shim the real-data tier reads through. POSIX, repo-root-relative,
// absence is null/false — never a throw.
sandbox.NODE_FS = {
  root: repoRoot.replace(/\\/g, "/"),
  // The verdict above, computed here because the suite runs in a vm sandbox
  // with no `require` and so can no more run git than it can read a file.
  freshness: projectionFreshness(repoRoot, sourceRoot),
  io: {
    readText: function (relPath) {
      const full = path.join(repoRoot, relPath);
      try { return fs.readFileSync(full, "utf8"); } catch (_) { return null; }
    },
    exists: function (relPath) {
      try { return fs.existsSync(path.join(repoRoot, relPath)); } catch (_) { return false; }
    },
  },
};

// Reads apps/viewer's OWN source files — always from `here` (this worktree),
// never through `--repo`. NODE_FS above is deliberately re-pointable at the
// main checkout to reach gitignored data/; a structural test asserting on
// index.html/app.js must NOT go through that seam, or `--repo` (needed to
// reach data/projections/viewer/) would silently check trunk's HTML against
// this branch's script logic.
sandbox.VIEWER_SRC = {
  readText: function (relPath) {
    try { return fs.readFileSync(path.join(here, relPath), "utf8"); } catch (_) { return null; }
  },
};
// --- a real local static server, for storage/http.js's node tier -----------
//
// The http adapter's whole job is deciding WHICH real URL shape it is served
// under, so its tests need a real server, not a fetch mock -- a fake that
// only ever answers what the adapter expects would never catch the adapter
// asking the wrong question. Fixed routes, not a filesystem tree: these tests
// are about the TRANSPORT (probing, content-type checking, 404-vs-network-
// failure), not about any one projection's shape.
const SAMPLE_TOPOLOGIES = JSON.stringify({ topologies: [{ id: "demo" }] });
const SAMPLE_RESULTS = JSON.stringify({ stacks: [] });
const SAMPLE_CROPS = JSON.stringify({ by_stack: {} });
const SAMPLE_PNG = Buffer.from([0x89, 0x50, 0x4e, 0x47]);
const SAMPLE_WORKSHEET = "# Demo worksheet\n\nHTTP tier fixture.\n";

// Both mount shapes' absolute paths coexist on one server without collision
// (one is nested under data/projections/viewer/, the other is not), so a
// single server can prove both candidates at once. The sibling-data-mount
// paths are under /tolstack/data/ -- ../data relative to a page at
// /tolstack/viewer/ steps up ONE level, to /tolstack/, not to the server
// root, exactly matching drawing-checker's own VIEWER_MOUNT/DATA_MOUNT pair
// (webui/analyses.py::mount_tolstack).
const DATA_ROUTES = {
  "/tolstack/data/topologies.json": { contentType: "application/json", body: SAMPLE_TOPOLOGIES },
  "/tolstack/data/results.json": { contentType: "application/json", body: SAMPLE_RESULTS },
  "/tolstack/data/crops.json": { contentType: "application/json", body: SAMPLE_CROPS },
  "/tolstack/data/crops/sample.png": { contentType: "image/png", body: SAMPLE_PNG },
  "/data/projections/viewer/topologies.json": { contentType: "application/json", body: SAMPLE_TOPOLOGIES },
  "/data/projections/viewer/results.json": { contentType: "application/json", body: SAMPLE_RESULTS },
  "/data/projections/viewer/crops.json": { contentType: "application/json", body: SAMPLE_CROPS },
  "/data/projections/viewer/crops/sample.png": { contentType: "image/png", body: SAMPLE_PNG },
  "/docs/tolerance_stacks/WORKSHEET_demo.md": { contentType: "text/markdown", body: SAMPLE_WORKSHEET },
};

function startStaticServer(routes) {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const route = routes[(req.url || "/").split("?")[0]];
      if (!route) { res.writeHead(404, { "content-type": "text/plain" }); res.end("not found"); return; }
      res.writeHead(route.status || 200, { "content-type": route.contentType });
      if (req.method === "HEAD") { res.end(); return; }
      res.end(route.body);
    });
    server.listen(0, "127.0.0.1", () => resolve(server));
  });
}

// The trap the probe has to survive: a catch-all that answers EVERY path with
// 200 + HTML (an nginx default page, an SPA fallback) -- drawing-checker's own
// nginx lesson, cited in the handoff this adapter was built for. A candidate
// must fail here even though the status is ok.
function startHtmlCatchAllServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      res.writeHead(200, { "content-type": "text/html" });
      res.end("<html>not a projection</html>");
    });
    server.listen(0, "127.0.0.1", () => resolve(server));
  });
}

// A server that starts DATALESS and is given the projection mid-session --
// the mid-session-stop fixture below, inverted. This is what proves an
// unpublished origin latches NOTHING (viewer_transport_honest_hosted,
// deliverable 3): probe it before publishing and the page is UNPUBLISHED;
// publish, re-probe exactly the way a browser reload does, and the same URL
// is in served mode with no user action in between.
function startPublishableServer() {
  return new Promise((resolve) => {
    let published = false;
    const server = http.createServer((req, res) => {
      const route = published ? DATA_ROUTES[(req.url || "/").split("?")[0]] : null;
      if (!route) { res.writeHead(404, { "content-type": "text/plain" }); res.end("not found"); return; }
      res.writeHead(route.status || 200, { "content-type": route.contentType });
      if (req.method === "HEAD") { res.end(); return; }
      res.end(route.body);
    });
    server.listen(0, "127.0.0.1", () => resolve({
      server,
      publish: () => { published = true; },
    }));
  });
}

// --- a stub tolstack_mount_rebuild_endpoint, for storage/http.js's rebuild
// capability probe and its two rebuild methods (viewer_rebuild_affordance) --
//
// Not the real drawing-checker endpoint (staged the same day, not owned by
// this handoff) -- a stand-in that answers the same shape this adapter
// consumes (`busy`, `state`), so the click path (POST, then poll GET .../status
// until it stops being busy) is exercised end to end without depending on
// that other handoff having shipped. Serves the ordinary DATA_ROUTES too, so
// one server can prove both the data candidate AND the rebuild candidate at
// once, the same "one server proves both shapes" trick DATA_ROUTES itself uses.
function startRebuildOrigin() {
  return new Promise((resolve) => {
    let busy = false;
    const server = http.createServer((req, res) => {
      const u = (req.url || "/").split("?")[0];
      if (u === "/tolstack/rebuild/status" && req.method === "GET") {
        res.writeHead(200, { "content-type": "application/json" });
        res.end(JSON.stringify({ busy, state: busy ? "running" : "done" }));
        return;
      }
      if (u === "/tolstack/rebuild" && req.method === "POST") {
        busy = true;
        // Goes idle shortly after -- long enough for a test to observe
        // `busy: true` on the immediate response, short enough not to slow
        // the suite down waiting for it.
        setTimeout(() => { busy = false; }, 20);
        res.writeHead(200, { "content-type": "application/json" });
        res.end(JSON.stringify({ busy: true, state: "running" }));
        return;
      }
      const route = DATA_ROUTES[u];
      if (!route) { res.writeHead(404, { "content-type": "text/plain" }); res.end("not found"); return; }
      res.writeHead(route.status || 200, { "content-type": route.contentType });
      if (req.method === "HEAD") { res.end(); return; }
      res.end(route.body);
    });
    server.listen(0, "127.0.0.1", () => resolve(server));
  });
}

// A mount that DOES answer the status probe (so capability reads true) but
// whose POST fails -- proves requestRebuild() rejects on a real transport
// failure instead of resolving as if nothing were wrong, same contract as
// _readProjection's own non-404 failures.
function startRebuildFailOrigin() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const u = (req.url || "/").split("?")[0];
      if (u === "/tolstack/rebuild/status" && req.method === "GET") {
        res.writeHead(200, { "content-type": "application/json" });
        res.end(JSON.stringify({ busy: false, state: "done" }));
        return;
      }
      if (u === "/tolstack/rebuild" && req.method === "POST") {
        res.writeHead(500, { "content-type": "text/plain" });
        res.end("boom");
        return;
      }
      const route = DATA_ROUTES[u];
      if (!route) { res.writeHead(404, { "content-type": "text/plain" }); res.end("not found"); return; }
      res.writeHead(route.status || 200, { "content-type": route.contentType });
      if (req.method === "HEAD") { res.end(); return; }
      res.end(route.body);
    });
    server.listen(0, "127.0.0.1", () => resolve(server));
  });
}

vm.createContext(sandbox);

const files = [
  "vocab.gen.js",
  "reader_facing_bans.js",
  "config.js",
  "viewer.js",
  "topology.js",
  "model.js",
  "map.js",
  "identity_fold.js",
  "element_record.js",
  "sweep_export.js",
  "fixtures.js",
  "topology_fixtures.js",
  "vendor/markdown.js",
  "storage/adapter.js",
  "storage/memory.js",
  "storage/node_fs.js",
  "storage/http.js",
  "storage/review_writer.js",
  "warning_icon.js",
  "views/dom.js",
  "views/banner.js",
  "views/nav.js",
  "views/stack.js",
  "views/crop.js",
  "views/cards.js",
  "views/lightbox.js",
  "views/worksheet.js",
  "views/detail.js",
  "views/topology.js",
  "views/map.js",
  "views/kinematic.js",
  "views/checklist.js",
  "views/sheet.js",
  // The pane's refusal words, paired with the viewer's own (tests.js).
  "../annotate/storage/adapter.js",
  "tests.js",
];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(here, f), "utf8"), sandbox, { filename: f });
}

(async () => {
  const dataServer = await startStaticServer(DATA_ROUTES);
  const htmlServer = await startHtmlCatchAllServer();
  const emptyServer = await startStaticServer({});
  const publishable = await startPublishableServer();
  const rebuildServer = await startRebuildOrigin();
  const rebuildFailServer = await startRebuildFailOrigin();
  let dataServerClosed = false;
  sandbox.fetch = fetch;
  sandbox.HTTP_FIXTURE = {
    dataOrigin: `http://127.0.0.1:${dataServer.address().port}`,
    htmlOrigin: `http://127.0.0.1:${htmlServer.address().port}`,
    // A server that 404s everything -- proves neither candidate resolving is
    // read as DISCONNECTED, not an error.
    emptyOrigin: `http://127.0.0.1:${emptyServer.address().port}`,
    // Starts dataless, gains the projection when publishData() is called --
    // the reload-recovers proof (viewer_transport_honest_hosted).
    publishableOrigin: `http://127.0.0.1:${publishable.server.address().port}`,
    publishData: () => publishable.publish(),
    // tolstack_mount_rebuild_endpoint stand-ins (viewer_rebuild_affordance):
    // rebuildOrigin answers both the data candidate and a live rebuild
    // endpoint; rebuildFailOrigin's status route says "capable" but its POST
    // 500s, for the request-rejects-on-failure case.
    rebuildOrigin: `http://127.0.0.1:${rebuildServer.address().port}`,
    rebuildFailOrigin: `http://127.0.0.1:${rebuildFailServer.address().port}`,
    // Simulates a mid-session server stop for exactly one test -- forced
    // through closeAllConnections() first so a kept-alive fetch socket can't
    // leave this hanging.
    stopDataServer: () => new Promise((resolve) => {
      if (dataServerClosed) { resolve(); return; }
      dataServerClosed = true;
      dataServer.closeAllConnections();
      dataServer.close(() => resolve());
    }),
  };

  console.log(`repo root for the node-fs tier: ${repoRoot}`);
  // Printed before the checks rather than only inside the failure, because
  // "which projection did this run actually read, and does it match the tree
  // I am testing?" is the question the 2026-09-24 merge could not answer from
  // its own log afterwards.
  const freshness = sandbox.NODE_FS.freshness;
  console.log(freshness.fresh
    ? `projection paired with this tree: ${(freshness.paired || []).join(", ") || "(none on disk)"}`
    : "projection NOT paired with this tree -- the [real] tier is stale");
  let results;
  try {
    results = await sandbox.ViewerApp.runTests();
  } finally {
    if (!dataServerClosed) dataServer.closeAllConnections();
    dataServer.close();
    htmlServer.closeAllConnections();
    htmlServer.close();
    emptyServer.closeAllConnections();
    emptyServer.close();
    publishable.server.closeAllConnections();
    publishable.server.close();
    rebuildServer.closeAllConnections();
    rebuildServer.close();
    rebuildFailServer.closeAllConnections();
    rebuildFailServer.close();
  }
  let failed = 0;
  let skipped = 0;
  for (const r of results) {
    if (r.skipped) {
      skipped++;
      console.log(`SKIP  ${r.name}\n      ${r.skipped}`);
    } else if (r.ok) {
      console.log(`PASS  ${r.name}`);
    } else {
      failed++;
      console.log(`FAIL  ${r.name}\n      ${r.error}`);
    }
  }
  // The run's own wall time and its slowest checks, printed by every run for
  // the reason the projection pairing line above is: the [real] tier skips in
  // every worktree, so a render that took the suite from 19 s to 278 s
  // passed eleven handoffs before a batch merge's timeout found it
  // (the_viewer_node_suite_runs_inside_its_default_tier_timeout, 2026-11-21).
  // An armed run's lesson copies these lines. CPU seconds sit beside the
  // wall clock because on this shared box the wall time is partly other
  // sessions' load, and the CPU time is the suite's own cost.
  const slowest = results.filter((r) => !r.skipped && typeof r.ms === "number")
    .sort((a, b) => b.ms - a.ms).slice(0, SLOWEST_SHOWN);
  const cpu = process.cpuUsage();
  console.log(`\nwall time: ${((Date.now() - STARTED) / 1000).toFixed(1)} s, ` +
    `cpu ${((cpu.user + cpu.system) / 1e6).toFixed(1)} s; slowest checks:`);
  for (const r of slowest) {
    console.log(`  ${(r.ms / 1000).toFixed(2).padStart(7)} s  ${r.name}`);
  }
  // A SKIPPED TIER BELONGS IN THE TOTAL LINE, because the total line is the
  // only line a caller reliably reads. This printed `368/368 passed` and
  // exited 0 from a worktree until 2026-09-18 -- counting the node-fs tier's
  // skip marker as a pass while the 85 [real] checks behind it did not exist
  // -- and a batch merge read exactly that as a green suite
  // (ISSUE_20260918_real_tier_red_on_trunk_after_the_batch_merge_and_
  // projection_rebuild). The skip leaves the numerator AND the denominator: a
  // tier that could not run did not pass, and it was never among the checks
  // that ran either.
  const ran = results.length - skipped;
  console.log(`\n${ran - failed}/${ran} passed` + (skipped
    ? `, ${skipped} TIER${skipped === 1 ? "" : "S"} SKIPPED -- NOT RUN, NOT PASSED`
    : ""));
  // The exit code still reports FAILURES only. `tests/test_viewer_js_suite.py`
  // is what turns a skipped tier red, so the mutation-witness harness and the
  // browser runner keep the exit code's existing meaning.
  process.exit(failed ? 1 : 0);
})();
