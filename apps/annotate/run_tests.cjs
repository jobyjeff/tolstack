// Fast-tier runner (forge CONVENTIONS.md §7) for the annotate app's pure
// logic -- binding_state.js has no DOM and no fetch, so unlike apps/viewer's
// run_tests.cjs this needs no DOM shim at all, just a `window` object for the
// classic-script IIFE pattern to attach to.
//
//   node apps/annotate/run_tests.cjs
//
// scene.js (three.js, WebGL, raycasting) is NOT exercised here -- there is no
// WebGL in Node, and this repo's own step_tessellation lesson documents why
// real browser click automation is not run on this machine (it would hijack
// Jeff's live session). scene.js's own docstring and this app's README carry
// that decision; the ?autotest=1 aim-at-bbox-center path (scene.js's
// `autotestPick`, the spike's own technique) is the manual verification step
// instead.
const vm = require("vm");
const fs = require("fs");
const path = require("path");

const here = __dirname;

// The `[real]` checks below compare this tree's alias table and planners with
// `data/projections/viewer/topologies.json`, which is gitignored, shared by
// every worktree and rebuilt by hand. They ask the one question the viewer's
// fast tier asks (scripts/projection_freshness.cjs) and SKIP, naming the stamp's
// sha and the inputs that moved, when the projection was built from another tree
// -- never a failure, never a silent pass
// (ISSUE_20260924_other_real_tiers_still_read_the_shared_projection_untested_for_freshness).
const { projectionFreshness } =
  require(path.join(here, "..", "..", "scripts", "projection_freshness.cjs"));
function staleProjectionReason(projectionPath) {
  // <data root>/data/projections/viewer/topologies.json -> <data root>
  const dataRoot = path.resolve(projectionPath, "..", "..", "..", "..");
  const verdict = projectionFreshness(dataRoot, path.resolve(here, "..", ".."),
    { files: ["viewer/topologies.json"] });
  return verdict.fresh ? null : verdict.stale.join("; ");
}

const sandbox = { console };
sandbox.window = sandbox;
vm.createContext(sandbox);

// The SIBLING app's adapter contract, loaded first for exactly the reason
// index.html loads it first: VA.chooseTransport is the shared "may this page
// ask for a folder grant?" decision, and AA.chooseTransport delegates to it
// rather than keeping a second copy (handoff surfaces_that_state_something_
// false). It is a classic script that only defines -- no DOM, no fetch.
const VIEWER_ADAPTER = path.join(here, "..", "viewer", "storage", "adapter.js");
vm.runInContext(fs.readFileSync(VIEWER_ADAPTER, "utf8"), sandbox,
  { filename: "../viewer/storage/adapter.js" });

// ...and the shared list of strings NEITHER app may print at a reader, loaded
// across the same app boundary and for the same reason: a second copy of a
// vocabulary is this repo's most-repeated defect. It lived inside
// apps/viewer/tests.js until 2026-09-18 and therefore covered one of two apps,
// while THIS one shipped `command, e.g. isolate machined_213668
// (window.AnnotateApp.exec)` and `parts (data/meshes/)` on its two
// always-visible surfaces. See apps/viewer/reader_facing_bans.js.
const BANS = path.join(here, "..", "viewer", "reader_facing_bans.js");
vm.runInContext(fs.readFileSync(BANS, "utf8"), sandbox,
  { filename: "../viewer/reader_facing_bans.js" });

// ...and the shared ALERT MARK, the third file loaded across that boundary and
// the third instance of the same rule: the rail's badge and the viewer's wear
// ONE triangle, drawn rather than typed, defined in
// apps/viewer/warning_icon.js. Loaded here so the check below pins the geometry
// the badge actually renders rather than a copy of it -- AA.warningIcon
// (binding_state.js) delegates straight to it. It only DEFINES at load; the
// node is built at render time, which is why this runner still needs no DOM.
const MARK = path.join(here, "..", "viewer", "warning_icon.js");
vm.runInContext(fs.readFileSync(MARK, "utf8"), sandbox,
  { filename: "../viewer/warning_icon.js" });

// ...and the GENERATED vocabularies, the fourth file loaded across that
// boundary and the reason the other three's argument now has a mechanism:
// binding_state.js's five word-lists were a hand copy of
// tolerance_stack/feature_identity.py's until 2026-09-23 and are read out of
// this module now. It lives under apps/viewer/ rather than an apps/shared/ of
// its own because the browser tier serves apps/viewer as a server root and
// 403s anything above it -- scripts/generate_js_vocabulary.py's docstring
// carries that. Defines only; no DOM, no fetch.
const VOCAB_GEN = path.join(here, "..", "viewer", "vocab.gen.js");
vm.runInContext(fs.readFileSync(VOCAB_GEN, "utf8"), sandbox,
  { filename: "../viewer/vocab.gen.js" });

// ...and the feature-identity fold, one module for both apps: AA.addEventToRecord
// and AA.foldEvents (binding_state.js) delegate straight to it.
vm.runInContext(fs.readFileSync(path.join(here, "..", "viewer", "identity_fold.js"), "utf8"), sandbox,
  { filename: "../viewer/identity_fold.js" });

const files = ["config.js", "storage/adapter.js", "storage/memory.js", "binding_state.js",
  "commands.js", "face_geometry.js", "suggestions.js", "sweep.js", "feature_view.js", "model_layer.js",
  "exec_queue.js", "fixtures.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(here, f), "utf8"), sandbox, { filename: f });
}

const AA = sandbox.AnnotateApp;
const VA = sandbox.ViewerApp;
const BANNED = sandbox.ReaderFacingBans;
let failed = 0;
let passed = 0;

const checks = [];
function check(name, fn) {
  checks.push(async () => {
    try {
      await fn();
      passed++;
      console.log(`PASS  ${name}`);
    } catch (err) {
      failed++;
      console.log(`FAIL  ${name}\n      ${err.stack || err}`);
    }
  });
}

function assertEqual(actual, expected, msg) {
  const a = JSON.stringify(actual);
  const e = JSON.stringify(expected);
  if (a !== e) throw new Error(`${msg || "mismatch"}: got ${a}, expected ${e}`);
}

// Jeff's standing web-UI rule, recorded across every repo's web surface: a
// terminal command is NEVER rendered for a user to copy. apps/viewer/tests.js
// states it as an assertion on the TEXT rather than the absence of one known
// string, so a NEW way of leaking one in later still fails -- same shape here,
// and shared by every sentence this app can put on its banner. A vocabulary
// like this is a module-level constant, never an inline literal (CLAUDE.md).
const COMMANDISH = [".py", "venv-win", "python", "\\", "scripts/"];

// The shared list, over one piece of reader-facing text. Every entry is a
// literal OR a shape, and the failure names what was FOUND, never the pattern.
function assertNothingBanned(text, what) {
  for (const entry of BANNED.BANNED) {
    const hit = BANNED.found(text, entry);
    if (hit !== null) {
      throw new Error(`${what} renders ${JSON.stringify(hit)} (${entry[1]}): ${text}`);
    }
  }
}

function assertNoCommandOrPath(text, what) {
  if (typeof text !== "string" || text.length === 0) {
    throw new Error(`${what} is not a non-empty string: ${JSON.stringify(text)}`);
  }
  for (const banned of COMMANDISH) {
    if (text.includes(banned)) {
      throw new Error(`${what} names ${JSON.stringify(banned)}: ${text}`);
    }
  }
  // ...and the list the viewer's surfaces are held to. COMMANDISH stays: it is
  // about a terminal command specifically and catches three shapes the shared
  // list does not (`.py`, `python`, a bare backslash), so this is a widening,
  // not a replacement.
  assertNothingBanned(text, what);
}

function assertThrows(fn, msg) {
  try {
    fn();
  } catch (_) {
    return;
  }
  throw new Error(msg || "expected a throw");
}

// A hang is awkward to assert directly -- race the promise under test against
// a short timeout so a regression back to "never settles" fails loudly here
// instead of wedging the whole runner.
function withTimeout(promise, ms, msg) {
  let timer;
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error(msg || `timed out after ${ms}ms`)), ms);
  });
  return Promise.race([promise, timeout]).finally(() => clearTimeout(timer));
}

// --- the reader-facing copy this app SHIPS IN ITS MARKUP -------------------
//
// index.html is this app's only static surface and the one a reader meets
// with nothing selected: two `<select>` labels, a parts-panel label, a
// command box and a detail-pane prompt. Nothing scanned it until 2026-09-18,
// which is how `parts (data/meshes/)` and `command, e.g. isolate
// machined_213668 (window.AnnotateApp.exec)` stayed on screen -- a repo path
// into a gitignored directory as a label, and an internal module path plus a
// backend id a reader cannot know, in a placeholder
// (ISSUE_20260917_the_annotators_console_and_parts_label_print_code_at_the_
// reader).
//
// THE HONEST LIMIT, because a guard read as more than it is becomes a licence:
// this scans the MARKUP, not the rendered page. Most of this app's words are
// written by app.js at runtime into a real DOM, and app.js is an ES module
// that needs three.js and a document -- neither of which exists in this
// sandbox, which is why this runner has no DOM shim at all. So a sentence
// app.js builds is covered only where it passes through `assertNoCommandOrPath`
// (the banner) or through one of the AA tables below. A DOM tier for this app
// is filed, not built.
const ANNOTATE_HTML = fs.readFileSync(path.join(here, "index.html"), "utf8");

// Reader-facing text out of HTML: the element text, plus the attributes that
// are text a reader meets (a placeholder and a title are copy, and the
// placeholder is exactly where this app's defect was). Comments, <script> and
// <style> bodies are NOT copy -- the argument for a string belongs beside it,
// and a scan that read comments would make writing that argument impossible.
function htmlReaderText(html) {
  const attrs = [];
  const ATTR_RE = /(?:placeholder|title|aria-label|alt)\s*=\s*("([^"]*)"|'([^']*)')/g;
  let m;
  while ((m = ATTR_RE.exec(html)) !== null) {
    attrs.push(m[2] !== undefined ? m[2] : m[3]);
  }
  const body = html
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/<script[\s\S]*?<\/script>/gi, " ")
    .replace(/<style[\s\S]*?<\/style>/gi, " ")
    .replace(/<[^>]*>/g, " ");
  return { attrs: attrs, body: body };
}

check("the annotator's own markup prints no repo path, module path, id or " +
  "command at the reader", () => {
    const text = htmlReaderText(ANNOTATE_HTML);
    // Anti-vacuity, both halves: a stripper that returned "" would pass this
    // scan against anything.
    if (text.attrs.length < 1) {
      throw new Error("no reader-facing attributes found -- the extractor has " +
        "drifted from the markup and this check now passes against anything");
    }
    if (!/parts with a 3D model/.test(text.body)) {
      throw new Error(`the body extractor found no known label: ${text.body}`);
    }
    assertNothingBanned(text.body, "apps/annotate/index.html body text");
    text.attrs.forEach((value, i) => {
      assertNothingBanned(value, `apps/annotate/index.html attribute #${i + 1} ` +
        `(${JSON.stringify(value)})`);
    });
  });

check("the pane's markup carries no standalone furniture: no dropdowns, no " +
  "arrival menu, no command box, no rail handle, no title", () => {
    // The page is the shell's embedded pane and nothing else (handoff
    // the_annotator_has_no_front_door): opened bare it redirects, so there is
    // no second UI for these to belong to.
    ["topology-select", "study-select", "auto-setup", "console-input",
      "console-run", "rail-handle", "transport-sub"].forEach((id) => {
      if (ANNOTATE_HTML.indexOf('id="' + id + '"') !== -1) {
        throw new Error("apps/annotate/index.html still has #" + id +
          " -- the standalone page's furniture was deleted, not hidden");
      }
    });
    if (/<h1[ >]/.test(ANNOTATE_HTML)) {
      throw new Error("apps/annotate/index.html has a page title -- the pane has none");
    }
  });

check("a page opened outside the shell is sent to it with the selection it " +
  "names and the pane open; the pane itself is left alone", () => {
    assertEqual(AA.shellUrl("?embedded=1&topology=t"), null);
    assertEqual(AA.shellUrl("?topology=vpa_pitch_linkage"),
      "../viewer/topology.html?topology=vpa_pitch_linkage&pane=1");
    assertEqual(AA.shellUrl("?topology=t&study=s&edge=e&isolate=p&trace=1"),
      "../viewer/topology.html?topology=t&study=s&edge=e&pane=1");
    assertEqual(AA.shellUrl("?mock=1&sweep=run&kinematic=k"),
      "../viewer/topology.html?kinematic=k&mock=1&pane=1");
    assertEqual(AA.shellUrl(""), "../viewer/topology.html?pane=1");
    assertEqual(AA.shellUrl("?topology=a%20b"),
      "../viewer/topology.html?topology=a%20b&pane=1");
  });

check("every word table this app renders survives the shared ban list", () => {
  // AA.BINDING_STATES / AA.BINDING_STATE_ALERTS are the sentences a rail row
  // and its alert popup print. They are in `AA` and so, unlike app.js's
  // inline strings, they are reachable from this sandbox -- which is the
  // argument for a word table over an inline literal, one more time.
  let scanned = 0;
  [["AA.BINDING_STATES", AA.BINDING_STATES],
   ["AA.BINDING_STATE_ALERTS", AA.BINDING_STATE_ALERTS],
  ].forEach(([name, table]) => {
    Object.keys(table || {}).forEach((key) => {
      const row = table[key];
      Object.keys(row || {}).forEach((field) => {
        if (typeof row[field] !== "string") return;
        assertNothingBanned(row[field], `${name}.${key}.${field}`);
        scanned++;
      });
    });
  });
  if (scanned < 4) {
    throw new Error(`the table scan read ${scanned} strings -- it has drifted ` +
      `from the tables' shape and now passes against anything`);
  }
});

// --- the generated vocabularies -------------------------------------------
//
// Four checks here spelled out the Python tuples they were pairing --
// `assertEqual(AA.VERDICTS, ["bound", "owner_not_in_set"])` -- which made them
// a THIRD copy of each vocabulary, in a file nothing compares against Python
// at all. They went on 2026-09-23 with the hand copies in binding_state.js:
// this app's five word-lists are read out of ../viewer/vocab.gen.js, generated
// from tolerance_stack/feature_identity.py and compared byte for byte by
// tests/test_js_vocabulary_is_generated.py.
//
// What is worth a check here is the refusal that replaced them, because it is
// the thing running code depends on. Synthetic tables, not the live lists: if
// a live one had drifted this runner would have thrown while loading
// binding_state.js and no check in it would have run.
check("the generated vocabulary module refuses a table whose keys have " +
  "drifted from it, and freezes the one it returns", () => {
    const VOCAB = sandbox.TolstackVocab.annotate;
    const words = VOCAB.list("PATH_KINDS");
    if (words.length < 2) throw new Error("the fixture below needs two words");

    const entriesFor = (names) =>
      Object.fromEntries(names.map((name) => [name, { note: name }]));

    // Python emits a word this app has no branch for.
    assertThrows(() => VOCAB.table("PATH_KINDS", entriesFor([words[0]])),
      "a table missing a word must be refused");
    // ...and a branch for a word Python cannot emit.
    assertThrows(
      () => VOCAB.table("PATH_KINDS", entriesFor([...words, "guessed"])),
      "a table with an impossible word must be refused");
    // A vocabulary this module does not carry -- what a rename leaves behind.
    assertThrows(() => VOCAB.list("NO_SUCH_VOCABULARY"),
      "an unknown vocabulary must be refused");

    // The returned table is frozen, which closes the hole the retired Python
    // scanner documented and could not see: a key attached from outside the
    // literal, by assignment or by Object.assign.
    const table = VOCAB.table("PATH_KINDS", entriesFor([...words]));
    // The directive is not decoration: this runner is a sloppy-mode CommonJS
    // module, where an assignment to a frozen object fails SILENTLY. Every
    // file it loads is strict and throws; the check has to opt in to say so.
    assertThrows(() => { "use strict"; table.sneaky = {}; },
      "a frozen table must refuse a key");
    assertThrows(() => Object.assign(table, { sneaky2: {} }),
      "a frozen table must refuse Object.assign");
    if (table.sneaky !== undefined) throw new Error("a key was added");

    // ...and so is the word list itself.
    assertThrows(() => words.push("sneaky"), "a frozen list must refuse a push");
    if (words.indexOf("sneaky") !== -1) throw new Error("a word was added");
  });

// --- stack keys ---
check("topologyEdgeKey and stackElementKey are not equal for the same names", () => {
  const a = AA.topologyEdgeKey("p", "e");
  const b = AA.stackElementKey("p", "e");
  if (AA.stackKeyEquals(a, b)) throw new Error("keys of different kinds compared equal");
});
check("stackKeyEquals is field-wise, not reference", () => {
  const a = AA.topologyEdgeKey("pitch_system", "end_stop_clearance");
  const b = AA.topologyEdgeKey("pitch_system", "end_stop_clearance");
  if (!AA.stackKeyEquals(a, b)) throw new Error("expected equal");
});

// --- binding state derivation, against the fixture projection ---
const identity = AA.FIXTURES.featureIdentityProjection;

check("a bound edge's state is bound", () => {
  const key = AA.topologyEdgeKey("demo_system", "demo_edge_untraced");
  const record = AA.findBindingRecord(identity, key);
  assertEqual(AA.elementBindingState(record), "bound");
});
check("an owner-not-in-set edge's state is owner_not_in_set", () => {
  const key = AA.topologyEdgeKey("demo_system", "demo_edge_no_owner");
  const record = AA.findBindingRecord(identity, key);
  assertEqual(AA.elementBindingState(record), "owner_not_in_set");
});
check("an edge with no record at all is unbound -- never a default the fold writes", () => {
  const key = AA.topologyEdgeKey("demo_system", "demo_edge_traced");
  const record = AA.findBindingRecord(identity, key);
  if (record !== null) throw new Error("fixture unexpectedly has a record for demo_edge_traced");
  assertEqual(AA.elementBindingState(record), "unbound");
});
check("a staleness map flips a bound edge to needs_re_confirmation", () => {
  const key = AA.topologyEdgeKey("demo_system", "demo_edge_untraced");
  const record = AA.findBindingRecord(identity, key);
  const staleness = { "demo-bound-1": "needs_re_confirmation" };
  assertEqual(AA.elementBindingState(record, staleness), "needs_re_confirmation");
});
check("a staleness map naming a DIFFERENT event id leaves the state bound", () => {
  const key = AA.topologyEdgeKey("demo_system", "demo_edge_untraced");
  const record = AA.findBindingRecord(identity, key);
  const staleness = { "some-other-event": "needs_re_confirmation" };
  assertEqual(AA.elementBindingState(record, staleness), "bound");
});

// --- event construction ---
check("buildBoundEvent rejects an unknown direction", () => {
  assertThrows(() => AA.buildBoundEvent({
    eventId: "x", seq: 1, createdAt: "t", recordedBy: "r",
    stackKey: AA.topologyEdgeKey("p", "e"), direction: "sideways",
    geometryKey: { sourceStepSha256: "a".repeat(64), faceId: 0, areaNative2: 1, centroidNative: [0, 0, 0] },
  }));
});
check("buildBoundEvent rejects a missing geometryKey", () => {
  assertThrows(() => AA.buildBoundEvent({
    eventId: "x", seq: 1, createdAt: "t", recordedBy: "r",
    stackKey: AA.topologyEdgeKey("p", "e"), direction: "to",
  }));
});
check("buildBoundEvent round-trips the required fields", () => {
  const event = AA.buildBoundEvent({
    eventId: "x", seq: 1, createdAt: "t", recordedBy: "r",
    stackKey: AA.topologyEdgeKey("p", "e"), direction: "to",
    geometryKey: { sourceStepSha256: "a".repeat(64), faceId: 3, areaNative2: 1.5, centroidNative: [1, 2, 3] },
  });
  assertEqual(event.schema, "joby.tolerance_stack/feature-identity/v0");
  assertEqual(event.verdict, "bound");
  assertEqual(event.geometry_key.face_id, 3);
  assertEqual(event.direction, "to");
});
// --- correcting a binding: a later event names the one it corrects ---
function boundFixture(id, seq, face, direction, extra) {
  return AA.buildBoundEvent(Object.assign({
    eventId: id, seq: seq, createdAt: "2026-10-21T10:00:00Z", recordedBy: "r",
    stackKey: AA.topologyEdgeKey("p", "e"), direction: direction, ownerPart: "head",
    geometryKey: { sourceStepSha256: "a".repeat(64), faceId: face, areaNative2: 1.5, centroidNative: [1, 2, 3] },
  }, extra || {}));
}
check("buildBoundEvent writes supersedes only when given", () => {
  assertEqual(boundFixture("a", 1, 110, "from").supersedes, undefined);
  assertEqual(boundFixture("b", 2, 110, "to", { supersedes: "a" }).supersedes, "a");
});
check("a flip is the same face at the other end, naming the event it corrects, keeping what was recorded", () => {
  const first = boundFixture("a", 1, 110, "from");
  const flipped = AA.buildCorrectionEvent(first, {
    eventId: "b", seq: 2, createdAt: "t2", recordedBy: "r", direction: AA.otherDirection("from"),
  });
  assertEqual(flipped.direction, "to");
  assertEqual(flipped.geometry_key.face_id, 110);
  assertEqual(flipped.supersedes, "a");
  assertEqual(flipped.owner_part, "head");
});
check("a session correction leaves one standing binding, the corrected one, and one earlier", () => {
  const row = { stack_key: AA.topologyEdgeKey("p", "e"), bindings: [], owner_not_in_set: [], history: [] };
  AA.addEventToRecord(row, boundFixture("a", 1, 110, "from"));
  AA.addEventToRecord(row, AA.buildCorrectionEvent(row.bindings[0], {
    eventId: "b", seq: 2, createdAt: "2026-10-26T09:00:00Z", recordedBy: "r", direction: "to",
  }));
  assertEqual(row.bindings.length, 1);
  assertEqual(row.bindings[0].direction, "to");
  assertEqual(row.superseded.length, 1);
  assertEqual(row.history.length, 2);
  const shown = AA.describeBindings(row, { from: "Piston", to: "Step" });
  assertEqual(shown.current[0].end, "Step");
  assertEqual(shown.earlier[0].end, "Piston");
  assertEqual(shown.earlier[0].date, "2026-10-21");
});
check("two independent bindings on one key both stand", () => {
  const row = { stack_key: AA.topologyEdgeKey("p", "e"), bindings: [], owner_not_in_set: [], history: [] };
  AA.addEventToRecord(row, boundFixture("a", 1, 110, "from"));
  AA.addEventToRecord(row, boundFixture("b", 2, 111, "to"));
  assertEqual(row.bindings.length, 2);
  assertEqual(row.superseded.length, 0);
});
// --- an unbind, the bound marks, the served log (handoff a_binding_shows_the_
// moment_it_is_made_and_is_corrected_where_it_is_shown) ------------------------
check("an unbind is a retracted event naming the binding it takes back, carrying no face, and folds it away", () => {
  const row = { stack_key: AA.topologyEdgeKey("p", "e"), bindings: [], owner_not_in_set: [], history: [] };
  AA.addEventToRecord(row, boundFixture("a", 1, 110, "from"));
  const unbind = AA.buildRetractEvent(row.bindings[0], { eventId: "u", seq: 2, createdAt: "t2",
    recordedBy: AA.humanActor("tester") });
  assertEqual([unbind.verdict, unbind.retracts, unbind.geometry_key, unbind.direction],
    ["retracted", "a", undefined, undefined]);
  assertEqual(unbind.stack_key, row.bindings[0].stack_key);
  AA.addEventToRecord(row, unbind);
  assertEqual([row.bindings.length, row.retracted.map((b) => b.event_id), row.state], [0, ["a"], "unbound"]);
  assertEqual(row.history, ["a", "u"]);
  let refused = null;
  try { AA.buildRetractEvent(boundFixture("b", 3, 1, "to"), { eventId: "x", seq: 4, createdAt: "t",
    recordedBy: "agent:someone" }); } catch (err) { refused = err.message; }
  assertEqual(/an agent only proposes/.test(refused || ""), true, "an agent cannot unbind: " + refused);
  refused = null;
  try { AA.buildRetractEvent({ verdict: "proposed" }, { recordedBy: "annotate-app:r" }); } catch (err) { refused = err.message; }
  assertEqual(/only a binding/.test(refused || ""), true, "only a binding is taken back: " + refused);
});
// --- Keep settles, Unbind lets go, Add a face leaves one (handoff a_
// disagreement_is_settled_by_keep_or_let_go): Jeff's events 0093-0100 --------
const BORE_KEY = { topology_id: "vpa_pitch_linkage", part: "pitch_plate_215177_001",
  node: "pitch_plate_link_attach_bore" };
const BORE_SHA = "37e9f606341bfd194c2c51ae7517861ecdf1221bd4d262697f4d732b194d5801";
const BORE_TOPOLOGIES = [{ id: "vpa_pitch_linkage", edges: [], nodes: [] }];
function boreFaces(ids) {
  return ids.map((faceId) => ({ sourceStepSha256: BORE_SHA, faceId, areaNative2: 29.4, centroidNative: [0, 0, faceId] }));
}
function boreBind(id, seq, faces, at) {
  return AA.buildBoundEvent({ eventId: id, seq, createdAt: at || "2026-11-18T06:37:" + String(seq).padStart(2, "0") + "Z",
    recordedBy: AA.humanActor("jeff"), featureKey: BORE_KEY, geometryKeys: boreFaces(faces) });
}
// The log's shape: one bind written twice (same seq, same second), Add a
// face as a plain bind, then five Keeps that each bound the four faces again.
function boreLog() {
  const two = [1380, 1381], four = [1380, 1381, 1509, 1510];
  return [boreBind("e93", 93, two, "2026-11-18T06:37:08Z"), boreBind("e94", 93, two, "2026-11-18T06:37:08Z"),
    boreBind("e95", 95, four)].concat([96, 97, 98, 99, 100].map((s) => boreBind("e" + s, s, four)));
}
function boreRecord(events) {
  return VA.featureRecordOf(AA.foldEvents(events, { topologies: BORE_TOPOLOGIES }), BORE_KEY);
}
check("Jeff's pitch plate bore: two sets disagree, and ONE Keep event superseding every standing binding " +
  "leaves the kept set bound and nothing disagreeing", () => {
  const log = boreLog();
  const before = boreRecord(log);
  assertEqual([before.state, before.disagreement.map((g) => g.faces.map((f) => f.face_id))],
    ["disagreement", [[1380, 1381], [1380, 1381, 1509, 1510]]]);
  const kept = before.disagreement[0];
  const keep = AA.buildFeatureSetEvent(before.bindings, { eventId: "keep", seq: 101, createdAt: "t",
    recordedBy: AA.humanActor("jeff"), featureKey: BORE_KEY,
    geometryKeys: kept.faces.map((f) => ({ sourceStepSha256: f.source_step_sha256, faceId: f.face_id })) });
  assertEqual(keep.supersedes, ["e93", "e94", "e95", "e96", "e97", "e98", "e99", "e100"],
    "the Keep names every standing binding");
  const after = boreRecord(log.concat([keep]));
  assertEqual([after.state, after.outcome, after.bindings.map((b) => b.event_id), after.disagreement.length],
    ["bound", "set", ["keep"], 0]);
  assertEqual(after.faces.map((f) => f.face_id), [1380, 1381]);
  assertEqual(after.superseded.length, 8, "the earlier events stay, as history");
  // Keeping the other set, likewise.
  const other = AA.buildFeatureSetEvent(before.bindings, { eventId: "keep4", seq: 101, createdAt: "t",
    recordedBy: AA.humanActor("jeff"), featureKey: BORE_KEY, geometryKeys: boreFaces([1380, 1381, 1509, 1510]) });
  assertEqual(boreRecord(log.concat([other])).faces.map((f) => f.face_id), [1380, 1381, 1509, 1510]);
});
check("Unbind lets a feature whose faces disagree go: one retracted event naming every binding, and " +
  "the feature reads unbound", () => {
  const log = boreLog();
  const before = boreRecord(log);
  const go = AA.buildLetGoEvent(BORE_KEY, before.bindings, { eventId: "go", seq: 101, createdAt: "t",
    recordedBy: AA.humanActor("jeff") });
  assertEqual([go.verdict, go.retracts.length, go.geometry_keys, go.feature_key.node],
    ["retracted", 8, undefined, BORE_KEY.node]);
  const after = boreRecord(log.concat([go]));
  assertEqual([after.state, after.bindings.length, after.retracted.length, after.faces.length],
    ["unbound", 0, 8, 0]);
  // One binding: `retracts` is that id, as before 2026-11-18.
  const one = [boreBind("b1", 1, [7])];
  const single = AA.buildLetGoEvent(BORE_KEY, boreRecord(one).bindings, { eventId: "u", seq: 2, createdAt: "t",
    recordedBy: AA.humanActor("jeff") });
  assertEqual(single.retracts, "b1");
  assertEqual(boreRecord(one.concat([single])).state, "unbound");
  let refused = null;
  try { AA.buildLetGoEvent(BORE_KEY, [], { recordedBy: AA.humanActor("jeff") }); } catch (err) { refused = err.message; }
  assertEqual(/nothing is bound/.test(refused || ""), true, refused);
  refused = null;
  try { AA.buildLetGoEvent(BORE_KEY, before.bindings, { recordedBy: "agent:x" }); } catch (err) { refused = err.message; }
  assertEqual(/an agent only proposes/.test(refused || ""), true, refused);
});
// --- the feature's form: the set held until the tick (handoff editing_a_
// feature_opens_its_form_where_the_tree_was, 2026-11-23) ------------------------
check("a click puts a surface in the set or takes it out; a hole of a pattern line comes out alone, " +
  "and a suggestion taken is one line of its faces", () => {
  const S = AA.EDIT_LINE_KINDS;
  let lines = AA.editToggle([], [12, 11, 13]);
  assertEqual(lines, [{ kind: S[0], faces: [11, 12, 13] }], "one surface, its segments, one line");
  lines = AA.editToggle(lines, [40, 41]);
  assertEqual(AA.editFaces(lines), [11, 12, 13, 40, 41], "a second surface joins: Jeff's two shoulders");
  assertEqual(AA.editToggle(lines, [12, 11, 13]), [{ kind: S[0], faces: [40, 41] }], "the same surface again comes out");
  const pattern = [{ kind: S[1], faces: [1, 2, 3, 4, 5, 6, 7, 8], holes: 4 }];
  assertEqual(AA.editToggle(pattern, [3, 4]), [{ kind: S[1], faces: [1, 2, 5, 6, 7, 8], holes: 3 }]);
  assertEqual(AA.editToggle([{ kind: S[1], faces: [1, 2, 3, 4], holes: 2 }], [3, 4]), [{ kind: S[0], faces: [1, 2] }],
    "a pattern of one hole is a surface");
  assertEqual(AA.editAdd([{ kind: S[0], faces: [1] }], [1, 9, 7], 0), [{ kind: S[0], faces: [1] }, { kind: S[0], faces: [7, 9] }]);
  assertEqual(AA.editAdd([{ kind: S[0], faces: [1] }], [1], 0), [{ kind: S[0], faces: [1] }], "nothing new, nothing changes");
  assertEqual(AA.editAdd([], [5, 6, 7], 3)[0].kind, S[1]);
});
check("the faces a feature holds open as surfaces and patterns, and a line says itself in words a " +
  "reader can check against the scene", () => {
  const sib = { 1: { swept: [2], pattern: [3, 4, 5, 6] }, 2: { swept: [1], pattern: [] },
    3: { swept: [4], pattern: [1, 2, 5, 6] }, 5: { swept: [6], pattern: [1, 2, 3, 4] }, 9: { swept: [], pattern: [] } };
  const lines = AA.editLinesOf([9, 1, 2, 3, 4, 5, 6], (f) => sib[f] || null);
  assertEqual(lines, [{ kind: "pattern", faces: [1, 2, 3, 4, 5, 6], holes: 3 }, { kind: "surface", faces: [9] }]);
  assertEqual(AA.editLinesOf([4, 5], null), [{ kind: "surface", faces: [4] }, { kind: "surface", faces: [5] }],
    "before the part is read, a face a line");
  const classes = { 1: { surface: "cylindrical", radius: 6.35 }, 9: { surface: "planar", radius: 0 } };
  assertEqual(AA.editLineText({ kind: "surface", faces: [1, 2, 3] }, classes), "round · r 6.3500 mm · 3 segments");
  assertEqual(AA.editLineText({ kind: "surface", faces: [9] }, classes), "flat");
  assertEqual(AA.editLineText({ kind: "pattern", faces: [1, 2], holes: 4 }, classes), "4 holes · r 6.3500 mm");
  assertEqual(AA.editLineText({ kind: "surface", faces: [7] }, null), "face 7");
  assertEqual(AA.editLineIds({ faces: [7, 8] }), "faces 7, 8", "the ids, on demand");
});
function boreProposal(id, seq, faces, confidence) {
  return { schema: AA.EVENT_SCHEMA_V1, event_id: id, seq, created_at: "2026-11-20T00:00:" + String(seq).padStart(2, "0") + "Z",
    recorded_by: "agent:propose_bindings", feature_key: BORE_KEY, verdict: "proposed",
    geometry_keys: boreFaces(faces).map((g) => ({ source_step_sha256: g.sourceStepSha256, face_id: g.faceId,
      area_native2: g.areaNative2, centroid_native: g.centroidNative })),
    confidence: confidence || "high", basis: "fits the bushing" };
}
function tick(record, faces, dismissed) {
  return AA.planEditCommit({ featureKey: BORE_KEY, standing: record ? record.bindings : [],
    proposals: record ? record.proposals : [], dismissed: dismissed || [], faces: boreFaces(faces),
    fields: { eventId: "tick", seq: 200, createdAt: "t", recordedBy: AA.humanActor("jeff") } });
}
check("THE TICK: one event holding the whole set, superseding what is bound; nothing when nothing changed; " +
  "an empty set lets the feature go", () => {
  const log = [boreBind("b1", 1, [1380, 1381])];
  const record = boreRecord(log);
  assertEqual(tick(record, [1380, 1381]), [], "an unchanged set writes nothing");
  const two = tick(record, [1380, 1381, 1509, 1510]);
  assertEqual([two.length, two[0].verdict, two[0].supersedes, two[0].geometry_keys.map((g) => g.face_id)],
    [1, "bound", "b1", [1380, 1381, 1509, 1510]], "Jeff's two shoulders: one event, the union");
  const after = boreRecord(log.concat(two));
  assertEqual([after.state, after.faces.length, after.bindings.length], ["bound", 4, 1]);
  const first = tick(null, [7, 8]);
  assertEqual([first.length, first[0].supersedes], [1, undefined], "a first bind supersedes nothing");
  const go = tick(record, []);
  assertEqual([go.length, go[0].verdict, go[0].retracts], [1, "retracted", "b1"]);
  assertEqual(tick(null, []), [], "an empty set over nothing is nothing");
});
check("the tick answers every open proposal its set holds -- the same face proposed twice, on a sibling " +
  "edge, too -- and records a dismissed one as rejected; the log folds with none left open", () => {
  const log = [boreProposal("p1", 1, [1380], "high"), boreProposal("p2", 2, [1380], "medium"),
    boreProposal("p3", 3, [44], "low")];
  const record = boreRecord(log);
  assertEqual(record.proposals.map((p) => p.event_id), ["p1", "p2", "p3"]);
  const events = tick(record, [1380, 1381], ["p3"]);
  assertEqual(events.map((e) => [e.verdict, e.ratifies || e.rejects || null]),
    [["rejected", "p3"], ["bound", "p1"], ["bound", "p2"]]);
  assertEqual(events[2].supersedes, events[1].event_id, "the second answer replaces the first: one binding stands");
  assertEqual(events.map((e) => e.seq), [200, 201, 202]);
  const after = boreRecord(log.concat(events));
  assertEqual([after.state, after.proposals.length, after.bindings.length, after.faces.map((f) => f.face_id)],
    ["bound", 0, 1, [1380, 1381]]);
  // Unchanged, but a proposal the bound set holds is still open: the tick answers it.
  const bound = [boreBind("b1", 1, [1380]), boreProposal("p9", 2, [1380])];
  const again = tick(boreRecord(bound), [1380]);
  assertEqual(again.map((e) => [e.verdict, e.ratifies, e.supersedes]), [["bound", "p9", "b1"]]);
  assertEqual(boreRecord(bound.concat(again)).proposals.length, 0);
});
// The same surfaces, on another mesh of the part (2026-12-09): faces 20 and
// 21 on OTHER_SHA carry faces 1380 and 1381's fingerprints.
const OTHER_SHA = "ab".repeat(32);
function otherProposal(id, seq, pairs, confidence) {
  const p = boreProposal(id, seq, [], confidence);
  p.geometry_keys = pairs.map(([faceId, like, nudge]) => ({ source_step_sha256: OTHER_SHA, face_id: faceId,
    area_native2: 29.4 + (nudge || 0), centroid_native: [0, 0, like] }));
  return p;
}
check("the same faces on another mesh are not a correction: the agent's restatement stands beside Jeff's " +
  "binding, the feature reads checked, an unchanged tick writes nothing, and an emptied one lets both go", () => {
  const log = [boreBind("b1", 1, [1380, 1381]), otherProposal("p1", 2, [[20, 1380], [21, 1381]])];
  const record = boreRecord(log);
  assertEqual([record.state, record.standing, record.restating, record.bindings.map((b) => b.event_id),
    record.faces.map((f) => [f.source_step_sha256 === OTHER_SHA, f.face_id])],
  ["bound", null, "p1", ["p1", "b1"], [[true, 20], [true, 21]]]);
  const tickOn = (faces) => AA.planEditCommit({ featureKey: BORE_KEY, standing: record.bindings,
    proposals: record.proposals, dismissed: [], faces: faces.map((faceId) => ({ sourceStepSha256: OTHER_SHA, faceId })),
    fields: { eventId: "tick", seq: 200, createdAt: "t", recordedBy: AA.humanActor("jeff") } });
  assertEqual(tickOn([20, 21]), [], "the surface Jeff checked is the surface used: nothing to tick");
  // Review round 1, blocker 2: the page draws the mesh the part names --
  // his -- so the feature is drawn on his faces too, and his set unchanged
  // there is not a change either.
  assertEqual(VA.drawnFaces(record).map((f) => [f.source_step_sha256 === OTHER_SHA, f.face_id]),
    [[true, 20], [true, 21], [false, 1380], [false, 1381]]);
  assertEqual(tick(record, [1380, 1381]), [], "his own set, on the mesh the page draws, is unchanged too");
  const go = tickOn([]);
  assertEqual(go.map((e) => [e.verdict, e.retracts || e.rejects]), [["retracted", "b1"], ["rejected", "p1"]]);
  assertEqual(boreRecord(log.concat(go)).state, "unbound");
  const changed = tickOn([20]);
  assertEqual(changed.map((e) => [e.verdict, e.supersedes]), [["bound", "b1"]], "a changed set supersedes Jeff's");
  // Not the same surfaces: one face off by more than the tolerance, a face
  // fewer, a medium proposal, a proposal older than the binding -- each a
  // suggested correction, as before.
  [[otherProposal("p2", 2, [[20, 1380], [21, 1381, 0.01]])], [otherProposal("p3", 2, [[20, 1380]])],
    [otherProposal("p4", 2, [[20, 1380], [21, 1381]], "medium")]].forEach((more) => {
    const r = boreRecord([boreBind("b1", 1, [1380, 1381])].concat(more));
    assertEqual([r.restating, r.bindings.map((b) => b.event_id)], [null, ["b1"]], more[0].event_id);
  });
  const older = boreRecord([otherProposal("p5", 1, [[20, 1380], [21, 1381]]), boreBind("b1", 2, [1380, 1381])]);
  assertEqual(older.restating, null, "a proposal written before the binding does not restate it");
  // 0193 on the clocking holes: a correction naming 4 of the 12 faces bound.
  // His unchanged set does not accept it; the proposal's own set does.
  const subset = boreRecord([boreBind("b1", 1, [1380, 1381, 1509]), boreProposal("p6", 2, [1380], "medium")]);
  assertEqual(tick(subset, [1380, 1381, 1509]), [], "an unchanged set accepts no correction it merely holds");
  assertEqual(tick(subset, [1380]).map((e) => [e.verdict, e.ratifies, e.supersedes]), [["bound", "p6", "b1"]]);
});
check("a proposal on another mesh of the part is found on the mesh the page draws: each face's twin by " +
  "the restating rule's fingerprint, its own id first among coincident twins, and paired only when every " +
  "face is", () => {
  const records = [];
  [1380, 1381, 1509, 6413].forEach((f) => { records[f] = { area_native2: 29.4, centroid_native: [0, 0, f === 6413 ? 1381 : f] }; });
  const p = otherProposal("p1", 1, [[20, 1380], [21, 1381]]);
  const t = AA.twinFaces(p.geometry_keys, records, VA.faceMatches);
  assertEqual([t.paired, t.faces, Object.keys(t.twins).map(Number), t.twins[1380].face_id], [true, [1380, 1381], [1380, 1381], 20]);
  // 0190/0194 on the design blade: two coincident solids, so two twins; the
  // one with the face's own id wins, else the lowest.
  const own = Object.assign({}, p.geometry_keys[1], { face_id: 6413 });
  assertEqual(AA.twinFaces([own], records, VA.faceMatches).faces, [6413], "its own id");
  assertEqual(AA.twinFaces([p.geometry_keys[1]], records, VA.faceMatches).faces, [1381], "else the lowest");
  const off = otherProposal("p2", 1, [[20, 1380], [21, 1381, 0.01]]);
  assertEqual(AA.twinFaces(off.geometry_keys, records, VA.faceMatches).paired, false, "one face off: not paired");
  assertEqual(AA.twinFaces([], records, VA.faceMatches).paired, false);
  assertEqual(AA.twinFaces(p.geometry_keys, null, VA.faceMatches).paired, false, "the part not open");
});
check("AN ACCEPTED TWIN STAYS ON THE BOUND MESH: a correction every face of which twins the mesh the feature " +
  "is bound on is written there, the accept names its pairs, and the old proposals the set holds agree", () => {
  const p = otherProposal("p1", 3, [[20, 1380], [21, 1381]]);
  const map = { 1380: p.geometry_keys[0], 1381: p.geometry_keys[1] };
  const twins = { sha256: OTHER_SHA, map };
  const tok = (sha, f) => sha + ":" + f;
  // Bound on the drawn mesh: the set stays there; the pairs read other -> drawn.
  assertEqual(AA.twinPlan(BORE_SHA, [1380, 1381], twins, BORE_SHA),
    { onTwins: false, twins: { [tok(OTHER_SHA, 20)]: tok(BORE_SHA, 1380), [tok(OTHER_SHA, 21)]: tok(BORE_SHA, 1381) } });
  // Bound nowhere, or on the other mesh: as before, the faces they twin.
  [null, OTHER_SHA].forEach((home) => assertEqual(AA.twinPlan(BORE_SHA, [1380, 1381], twins, home).onTwins, true, home));
  // Some faces twin: the set is the drawn mesh's, the one pair kept for answering.
  assertEqual(AA.twinPlan(BORE_SHA, [1380, 1509], twins, null),
    { onTwins: false, twins: { [tok(OTHER_SHA, 20)]: tok(BORE_SHA, 1380) } });
  assertEqual(AA.twinPlan(BORE_SHA, [1380], null, BORE_SHA), { onTwins: false, twins: null }, "no twins");
  const log = [boreProposal("old", 1, [1380]), boreBind("b1", 2, [1380]), p];
  const record = boreRecord(log);
  const plan = AA.twinPlan(BORE_SHA, [1380, 1381], twins, BORE_SHA);
  const events = AA.planEditCommit({ featureKey: BORE_KEY, standing: record.bindings, proposals: record.proposals,
    dismissed: [], faces: boreFaces([1380, 1381]), twins: plan.twins,
    fields: { eventId: "tick", seq: 200, createdAt: "t", recordedBy: AA.humanActor("jeff") } });
  assertEqual(events.map((e) => [e.ratifies, e.twins || null]).sort(),
    [["old", null], ["p1", plan.twins]], "one tick: the twinned correction by its pairs, the old one as it is");
  const after = boreRecord(log.concat(events));
  assertEqual([after.state, after.proposals.length, after.faces.map((f) => [f.source_step_sha256 === BORE_SHA, f.face_id])],
    ["bound", 0, [[true, 1380], [true, 1381]]]);
  // Half a pairing answers nothing through it.
  const half = AA.planEditCommit({ featureKey: BORE_KEY, standing: record.bindings, proposals: record.proposals,
    dismissed: [], faces: boreFaces([1380, 1381]), twins: { [tok(OTHER_SHA, 20)]: tok(BORE_SHA, 1380) },
    fields: { eventId: "tick", seq: 200, createdAt: "t", recordedBy: AA.humanActor("jeff") } });
  assertEqual(half.map((e) => e.ratifies), ["old"]);
  // A twin the set does not hold holds nothing.
  const without = AA.planEditCommit({ featureKey: BORE_KEY, standing: record.bindings, proposals: record.proposals,
    dismissed: [], faces: boreFaces([1380, 1509]), twins: plan.twins,
    fields: { eventId: "tick", seq: 200, createdAt: "t", recordedBy: AA.humanActor("jeff") } });
  assertEqual(without.map((e) => e.ratifies), ["old"], "1381 is not in the set");
});
check("THE TICK NEVER LETS GO OF WHAT THE FORM DID NOT SHOW: a feature standing on an agent's proposal on " +
  "another mesh is accepted on that mesh's faces, and an empty or untouched set over faces the form could " +
  "not show writes nothing but what was dismissed", () => {
  const p = otherProposal("p1", 1, [[20, 1380], [21, 1381]]);
  const record = boreRecord([p]);
  assertEqual([record.standing, record.faces.map((f) => f.face_id)], ["p1", [20, 21]]);
  const tickOn = (faces, more) => AA.planEditCommit(Object.assign({ featureKey: BORE_KEY, standing: record.bindings,
    proposals: record.proposals, dismissed: [], faces,
    fields: { eventId: "tick", seq: 200, createdAt: "t", recordedBy: AA.humanActor("jeff") } }, more || {}));
  // Shown on its twins, the tick writes the faces they twin: an accept.
  const twinned = p.geometry_keys.map((d) => ({ sourceStepSha256: d.source_step_sha256, faceId: d.face_id,
    areaNative2: d.area_native2, centroidNative: d.centroid_native }));
  const accept = tickOn(twinned, { untouched: true });
  assertEqual(accept.map((e) => [e.verdict, e.ratifies]), [["bound", "p1"]]);
  const after = boreRecord([p].concat(accept));
  assertEqual([after.state, after.standing, after.proposals.length], ["bound", null, 0]);
  // Not shown: neither the emptied nor the untouched set lets it go.
  assertEqual(tickOn([]).map((e) => [e.verdict, e.rejects]), [["rejected", "p1"]], "shown and emptied: the let-go");
  assertEqual(tickOn([], { unshown: true, untouched: true }), [], "empty because unshown: nothing");
  assertEqual(tickOn(boreFaces([1509]), { unshown: true, untouched: true }), [], "untouched: nothing");
  assertEqual(tickOn([], { unshown: true, dismissed: ["p1"] }).map((e) => [e.verdict, e.rejects]), [["rejected", "p1"]],
    "turned down by name: that is said, and only that");
  const changed = tickOn(boreFaces([1509]), { unshown: true, untouched: false });
  assertEqual(changed.map((e) => [e.verdict, e.ratifies || null]), [["bound", null]], "a set the reader made is written");
});
check("a suggested correction says what it changes, a line names its solid, and the drop faces ride the " +
  "hover", () => {
  assertEqual(AA.editChangeWords(2, 4), "adds 2 · takes out 4");
  assertEqual(AA.editChangeWords(0, 1), "takes out 1");
  assertEqual(AA.editChangeWords(3, 0), "adds 3");
  const solids = []; solids[1060] = 2; solids[1061] = 2; solids[6439] = 17;
  assertEqual(AA.editSolidWords([1060, 1061], solids), "solid 2");
  assertEqual(AA.editSolidWords([6439, 1060, 1061], solids), "solids 2, 17");
  assertEqual(AA.editSolidWords([5], solids), "");
  assertEqual(AA.parseHover("face", "hub", "1", "2", "drop", "3", "4"),
    { kind: "face", name: "hub", faceIds: [1, 2], dropIds: [3, 4], faceId: 1 });
  let threw = 0;
  try { AA.parseHover("face", "hub", "drop", "3"); } catch (_) { threw++; }
  assertEqual(threw, 1, "a drop names the faces beside a face, never alone");
});
check("a tick answering several proposals leaves the standing binding the note, modifier and owner the " +
  "first recorded -- each further answer corrects the one before, not a bare bind", () => {
  const kept = AA.buildBoundEvent({ eventId: "b1", seq: 1, createdAt: "2026-11-18T06:37:01Z",
    recordedBy: AA.humanActor("jeff"), featureKey: BORE_KEY, geometryKeys: boreFaces([1380]),
    note: "from the drawing", gdtModifier: "M", ownerPart: "bushing" });
  const log = [kept, boreProposal("p1", 2, [1380], "high"), boreProposal("p2", 3, [1380], "medium"),
    boreProposal("p3", 4, [1380], "low")];
  const events = tick(boreRecord(log), [1380, 1381]);
  assertEqual(events.map((e) => e.event_id), ["tick", "tick-ratifies-2", "tick-ratifies-3"]);
  events.forEach((e) => assertEqual([e.note, e.gdt_modifier, e.owner_part], ["from the drawing", "M", "bushing"], e.event_id));
  const after = boreRecord(log.concat(events));
  assertEqual([after.bindings.map((b) => b.event_id), after.bindings[0].note, after.bindings[0].gdt_modifier],
    [["tick-ratifies-3"], "from the drawing", "M"]);
});
check("Add a face over a feature holding the same bind twice writes one event that leaves one binding, " +
  "the union -- where it used to leave three standing and two sets disagreeing", () => {
  const log = boreLog().slice(0, 2);
  const before = boreRecord(log);
  assertEqual([before.state, before.bindings.length], ["bound", 2]);
  const add = AA.buildFeatureSetEvent(before.bindings, { eventId: "add", seq: 95, createdAt: "t",
    recordedBy: AA.humanActor("jeff"), featureKey: BORE_KEY, geometryKeys: boreFaces([1380, 1381, 1509, 1510]) });
  assertEqual(add.supersedes, ["e93", "e94"]);
  const after = boreRecord(log.concat([add]));
  assertEqual([after.state, after.bindings.map((b) => b.event_id), after.faces.length], ["bound", ["add"], 4]);
  // One standing: a plain correction, `supersedes` the one id.
  const once = AA.buildFeatureSetEvent([log[0]], { eventId: "c", seq: 95, createdAt: "t",
    recordedBy: AA.humanActor("jeff"), featureKey: BORE_KEY, geometryKeys: boreFaces([1380]) });
  assertEqual(once.supersedes, "e93");
  // None feature-keyed: a fresh binding, no pointer.
  assertEqual(AA.buildFeatureSetEvent([], { eventId: "f", seq: 1, createdAt: "t", recordedBy: AA.humanActor("jeff"),
    featureKey: BORE_KEY, geometryKeys: boreFaces([1]) }).supersedes, undefined);
});
check("the bound marks are every standing binding on an open part, each face once", () => {
  const identity = { stack_keys: [
    { bindings: [boundFixture("a", 1, 110, "from"), boundFixture("b", 2, 110, "to")] },
    { bindings: [Object.assign(boundFixture("c", 3, 7, "to"), { geometry_key: { source_step_sha256: "closed", face_id: 7 } })] },
    { bindings: [] },
  ] };
  const open = (sha) => sha !== "closed";
  assertEqual(AA.planBoundMarks(identity, open), [{ sha256: "a".repeat(64), faceId: 110 }]);
  assertEqual(AA.planBoundMarks(null, open), []);
  // A restated feature is marked on the mesh the page draws (his), and on
  // the restatement's own mesh where that one is open (review round 2).
  const restated = boreRecord([boreBind("b1", 1, [1380, 1381]), otherProposal("p1", 2, [[20, 1380], [21, 1381]])]);
  assertEqual(restated.restating, "p1");
  assertEqual(AA.planBoundMarks({ features: [restated] }, (sha) => sha === BORE_SHA),
    [{ sha256: BORE_SHA, faceId: 1380 }, { sha256: BORE_SHA, faceId: 1381 }]);
  assertEqual(AA.planBoundMarks({ features: [restated] }, (sha) => sha === OTHER_SHA),
    [{ sha256: OTHER_SHA, faceId: 20 }, { sha256: OTHER_SHA, faceId: 21 }]);
});
check("the served log the page writes is Python's shape: events in log order, meshes sorted", () => {
  const doc = AA.servedLogDoc([boundFixture("b", 2, 1, "to"), boundFixture("a", 1, 1, "from"),
    boundFixture("c", 2, 1, "from", { createdAt: "2026-10-21T09:00:00Z" })], ["z", "a"]);
  assertEqual(doc.schema, AA.SERVED_LOG_SCHEMA);
  assertEqual(doc.events.map((e) => e.event_id), ["a", "c", "b"], "seq, then when it was written");
  assertEqual(doc.installed_meshes, ["a", "z"]);
});
check("Bound faces is on by default, remembered, and a store that throws is the default", () => {
  const store = (() => { const m = {}; return { getItem: (k) => m[k] || null, setItem: (k, v) => { m[k] = v; } }; })();
  assertEqual(AA.readStoredBoundFaces(store), true);
  AA.writeStoredBoundFaces(store, false);
  assertEqual(AA.readStoredBoundFaces(store), false);
  assertEqual(AA.readStoredBoundFaces({ getItem: () => { throw new Error("blocked"); } }), true);
});
check("the identity message is the viewer's word for it", () => {
  assertEqual(AA.IDENTITY_MESSAGE, "annotate:identity");
});
check("a still right-click is the viewer's menu: where it was, the face under it and the parts " +
  "its model is drawn for -- and the bar's one disclosure is the display settings", () => {
  assertEqual(AA.CONTEXT_MESSAGE, "annotate:context");
  assertEqual(AA.contextMessage({ x: 10.4, y: 20.6 }, { sha256: "s", faceId: 3, record: {} }, ["p1", "p2"], true),
    { type: "annotate:context", x: 10, y: 21, face: { sha256: "s", faceId: 3 }, parts: ["p1", "p2"], onPart: true });
  assertEqual(AA.contextMessage({ x: 1, y: 2 }, null, [], true),
    { type: "annotate:context", x: 1, y: 2, face: null, parts: [], onPart: false }, "empty space");
  assertEqual(AA.DISPLAY_WORD, "Display");
  assertNothingBanned(AA.DISPLAY_WORD, "AA.DISPLAY_WORD");
});
check("recordWithout opens the end the corrected binding held", () => {
  const row = { bindings: [boundFixture("a", 1, 110, "from")] };
  assertEqual(AA.bindingDirectionsNeeded(AA.recordWithout(row, "a")).length, 2);
  assertEqual(row.bindings.length, 1);
});

check("buildOwnerNotInSetEvent carries no geometry_key or direction", () => {
  const event = AA.buildOwnerNotInSetEvent({
    eventId: "x", seq: 1, createdAt: "t", recordedBy: "r",
    stackKey: AA.stackElementKey("s", "el"),
  });
  assertEqual(event.verdict, "owner_not_in_set");
  if ("geometry_key" in event) throw new Error("owner_not_in_set event must carry no geometry_key");
  if ("direction" in event) throw new Error("owner_not_in_set event must carry no direction");
});

check("nextEventSeq numbers from seq when built_from_events are ids", () => {
  const proj = {
    built_from_events: ["proposal-0001-a-from", "proposal-0002-a-to", "annotate-9-a"],
    stack_keys: [
      { history: ["annotate-9-a"], bindings: [{ event_id: "annotate-9-a", seq: 56 }],
        proposals: [{ event_id: "proposal-0001-a-from", seq: 62 }] },
    ],
  };
  assertEqual(AA.nextEventSeq(proj, []), 63);
  assertEqual(AA.nextEventSeq(proj, [{ event_id: "x", seq: 63 }]), 64);
  assertEqual(AA.nextEventSeq({ built_from_events: ["a", "b", "c"], stack_keys: [] }, []), 4);
  assertEqual(AA.nextEventSeq(null, []), 1);
  assertEqual(AA.eventFilename(63, "c"), "0063_c.json");
});
check("two sessions answering the same end get distinct filenames", async () => {
  const proj = { built_from_events: ["proposal-0001-a-from"], stack_keys: [
    { proposals: [{ event_id: "proposal-0001-a-from", seq: 62 }] }] };
  const adapter = new AA.MemoryAdapter({});
  await adapter.connect();
  // session A numbers from the projection; session B has the same stale
  // projection and so asks for the very same filename.
  const name = AA.eventFilename(AA.nextEventSeq(proj, []), "end");
  const first = await adapter.writeFeatureIdentityEvent(name, { a: 1 });
  const second = await adapter.writeFeatureIdentityEvent(name, { a: 2 });
  assertEqual(first, "0063_end.json");
  assertEqual(second, "0064_end.json");
  assertEqual(adapter.written.length, 2);
});

// --- storage/memory.js: the write-capable mock, and the "hide the write
// controls" contract a read-only transport must honour ---
check("MemoryAdapter captures a write rather than persisting it", async () => {
  const adapter = new AA.MemoryAdapter({});
  await adapter.connect();
  if (!adapter.canWrite()) throw new Error("default memory adapter should be writable");
  await adapter.writeFeatureIdentityEvent("0001_x.json", { a: 1 });
  assertEqual(adapter.written.length, 1);
  assertEqual(adapter.written[0].filename, "0001_x.json");
});
check("MemoryAdapter never overwrites: an existing filename is bumped to the next number", async () => {
  const adapter = new AA.MemoryAdapter({});
  await adapter.connect();
  await adapter.writeFeatureIdentityEvent("0001_x.json", { a: 1 });
  assertEqual(await adapter.writeFeatureIdentityEvent("0001_x.json", { a: 2 }), "0002_x.json");
  assertEqual(adapter.written[0].event.a, 1);
});
check("MemoryAdapter with writable:false cannot write -- canWrite() is false", async () => {
  const adapter = new AA.MemoryAdapter({ writable: false });
  await adapter.connect();
  if (adapter.canWrite()) throw new Error("expected canWrite() false");
  let threw = false;
  try { await adapter.writeFeatureIdentityEvent("0001_x.json", {}); } catch (_) { threw = true; }
  if (!threw) throw new Error("expected write to throw when canWrite() is false");
});
check("MemoryAdapter.listMeshes reads labels from the fixture provenance", async () => {
  const adapter = new AA.MemoryAdapter(AA.FIXTURES);
  await adapter.connect();
  const meshes = await adapter.listMeshes();
  // the demo triangle, plus the two parts the panel's context filter has to
  // sort (a bracket and a plate no demo topology names)
  assertEqual(meshes.length, 3);
  assertEqual(meshes.filter((m) => m.sha256 === AA.FIXTURES.demoSha).length, 1);
});

// --- commands.js: parsing/dispatch and pure state transitions (handoff
// annotate_deep_link_and_part_filter's command layer) ---
check("tokenizeCommand splits on whitespace and keeps quoted args whole", () => {
  assertEqual(AA.tokenizeCommand('isolate machined_213668'), ["isolate", "machined_213668"]);
  assertEqual(AA.tokenizeCommand('goto pitch_system end_stop_clearance "a study"'),
    ["goto", "pitch_system", "end_stop_clearance", "a study"]);
});
check("tokenizeCommand on an empty string is an empty array", () => {
  assertEqual(AA.tokenizeCommand(""), []);
});

check("CommandLayer.exec dispatches a string command to its registered handler", () => {
  const layer = new AA.CommandLayer();
  let seen = null;
  layer.register("open-part", (id) => { seen = id; return "opened:" + id; });
  const result = layer.exec("open-part abc123");
  assertEqual(seen, "abc123");
  assertEqual(result, "opened:abc123");
});
check("CommandLayer.exec also takes an already-tokenized array -- the deep-link path's shape", () => {
  const layer = new AA.CommandLayer();
  layer.register("goto", (topo, edge) => [topo, edge]);
  assertEqual(layer.exec(["goto", "pitch_system", "end_stop_clearance"]), ["pitch_system", "end_stop_clearance"]);
});
check("CommandLayer.exec on an unknown verb throws, naming the known verbs", () => {
  const layer = new AA.CommandLayer();
  layer.register("show", () => {});
  layer.register("hide", () => {});
  assertThrows(() => layer.exec("nonsense"), "expected a throw for an unknown verb");
  try {
    layer.exec("nonsense");
  } catch (err) {
    if (err.message.indexOf("hide") === -1 || err.message.indexOf("show") === -1) {
      throw new Error("expected the error to name the known verbs, got: " + err.message);
    }
  }
});
check("CommandLayer.exec on an empty command throws", () => {
  const layer = new AA.CommandLayer();
  assertThrows(() => layer.exec(""));
  assertThrows(() => layer.exec([]));
});

// --- exec_queue.js: the flyout's "queue behind loadAll()" gate (handoff
// annotate_load_gate_settles_on_failure) -- a load failure must settle the
// gate with that error, not leave a queued command awaiting a promise that
// never resolves. ---
check("ExecQueue: a command queued before markLoaded() runs once the gate opens", async () => {
  const queue = new AA.ExecQueue();
  const pending = queue.enqueue(() => "ran");
  queue.markLoaded();
  const outcome = await withTimeout(pending, 500, "queued command hung after markLoaded()");
  assertEqual(outcome, { ok: true, result: "ran" });
});
check("ExecQueue: markLoadFailed() settles the gate -- a queued command fails loudly " +
  "instead of hanging forever (the bug this handoff fixes)", async () => {
  const queue = new AA.ExecQueue();
  const pending = queue.enqueue(() => "should never run");
  queue.markLoadFailed(new Error("load failed: boom"));
  const outcome = await withTimeout(pending, 500,
    "queued command hung on the gate after a load failure instead of failing loudly");
  assertEqual(outcome.ok, false);
  assertEqual(outcome.error.message, "load failed: boom");
});
check("ExecQueue: a command queued AFTER markLoadFailed() also fails loudly, never hangs", async () => {
  const queue = new AA.ExecQueue();
  queue.markLoadFailed(new Error("load failed: boom"));
  const pending = queue.enqueue(() => "should never run");
  const outcome = await withTimeout(pending, 500, "late-queued command hung on a failed gate");
  assertEqual(outcome.ok, false);
  assertEqual(outcome.error.message, "load failed: boom");
});
check("ExecQueue: commands still run in arrival order behind a successful gate", async () => {
  const queue = new AA.ExecQueue();
  const seen = [];
  const first = queue.enqueue(async () => { seen.push("first"); return 1; });
  const second = queue.enqueue(async () => { seen.push("second"); return 2; });
  queue.markLoaded();
  const outcomes = await withTimeout(Promise.all([first, second]), 500, "queue hung");
  assertEqual(seen, ["first", "second"]);
  assertEqual(outcomes, [{ ok: true, result: 1 }, { ok: true, result: 2 }]);
});
check("the opening loads take a part the page's light names first, a face's part as much as a " +
  "part's, and keep their order otherwise; the light is a verb the queue does not hold", () => {
  const layers = [{ role: "hover", tier: "own", occurrences: [], faces: [{ sha256: "c", faceId: 4 }] },
    { role: "select", tier: "own", occurrences: [{ sha256: "d", key: null }], faces: [] }];
  assertEqual(AA.nextToLoad(["a", "b", "c", "d"], layers), 2, "the hovered face's part first");
  assertEqual(AA.nextToLoad(["a", "b", "d"], layers), 2, "then the selected part");
  assertEqual(AA.nextToLoad(["a", "b"], layers), 0, "nothing lit: in order");
  assertEqual(AA.nextToLoad(["a"], []), 0);
  assertEqual(Object.keys(AA.litShas(layers)).sort(), ["c", "d"]);
  assertEqual([AA.UNQUEUED_VERBS.indexOf("light") !== -1, AA.UNQUEUED_VERBS.indexOf("isolate") === -1], [true, true]);
});
check("ExecQueue: whenIdle waits for every queued command, failed ones too, and is at once " +
  "when nothing is queued (the context parts give way to the page's posts)", async () => {
  const queue = new AA.ExecQueue();
  assertEqual(queue.busy(), false);
  await withTimeout(queue.whenIdle(), 500, "an empty queue is idle at once");
  const seen = [];
  let release;
  queue.enqueue(() => new Promise((r) => { release = r; }));
  queue.enqueue(() => { throw new Error("no"); });
  const idle = queue.whenIdle().then(() => seen.push("idle"));
  queue.markLoaded();
  await new Promise((r) => setTimeout(r, 20));
  assertEqual([queue.busy(), seen], [true, []], "a command still running keeps it busy");
  release("done");
  await withTimeout(idle, 500, "whenIdle hung after the queue drained");
  assertEqual([queue.busy(), seen], [false, ["idle"]]);
});

// --- the transport decision: which pages may ask for a folder grant -------
//
// (handoff surfaces_that_state_something_false, applying apps/viewer's
// viewer_transport_honest_hosted posture here.) These drive the DELEGATION --
// AA.chooseTransport hands the viewer's VA.chooseTransport an `http: null`
// candidate, because this app has no HTTP read transport at all -- so what
// they pin is this app's whole decision: hosted means no control, local means
// the picker.
//
// The FSA side is a SPY rather than a working stub, the same choice the
// viewer's own tier makes for the same reason: there is no File System Access
// API in node, and on a hosted origin what has to be true is that FSA is
// never REACHED.
function fsaSpy() {
  const spy = {
    booted: false,
    init: () => { spy.booted = true; return Promise.resolve(AA.STATE.DISCONNECTED); },
  };
  return spy;
}

check("a hosted annotate page offers no folder grant, and never boots FSA", async () => {
  // A named host, a bare intranet name, and no hostname at all (the strictest
  // answer, for a caller that cannot say where it is).
  for (const hostname of ["tolstack.joby.aero", "kibot", ""]) {
    const spy = fsaSpy();
    const picked = await AA.chooseTransport({
      protocol: "https:", hostname, fsa: spy,
    });
    assertEqual(AA.isHosted(picked), true, `hostname ${JSON.stringify(hostname)}`);
    assertEqual(picked.adapter, null, `hostname ${JSON.stringify(hostname)}`);
    assertEqual(spy.booted, false, "the FSA adapter must never be initialised");
  }
});

check("a LOOPBACK annotate page still gets the picker -- its only way in", async () => {
  // This is the half the viewer does not need and this app cannot live
  // without: drawing-checker serves /tolstack/annotate/ from 127.0.0.1:8000
  // in dev, and ops.toml's serve verb from 127.0.0.1:8843, so a protocol-only
  // rule would leave this app with no way in on ANY origin.
  assertEqual(VA.LOCAL_HOSTNAMES.length > 0, true);
  for (const hostname of VA.LOCAL_HOSTNAMES) {
    const spy = fsaSpy();
    const picked = await AA.chooseTransport({
      protocol: "http:", hostname, fsa: spy,
    });
    assertEqual(AA.isHosted(picked), false, hostname);
    assertEqual(picked.kind, VA.TRANSPORT.FSA, hostname);
    assertEqual(picked.adapter === spy, true, hostname);
    assertEqual(spy.booted, true, hostname);
  }
});

check("a file:// annotate page is the honest dead end, not a hosted page", async () => {
  // Unchanged by this handoff: FSA has no file:// story (storage/fsa.js) so a
  // real browser hands over a null candidate, and the page says so as an
  // ERROR rather than as the hosted notice -- two different facts.
  const picked = await AA.chooseTransport({
    protocol: "file:", hostname: "", fsa: null,
  });
  assertEqual(AA.isHosted(picked), false);
  assertEqual(picked.kind, null);
  assertEqual(picked.adapter, null);
});

check("a loopback page in a browser with no FSA is that same dead end", async () => {
  const picked = await AA.chooseTransport({
    protocol: "http:", hostname: "localhost", fsa: null,
  });
  assertEqual(AA.isHosted(picked), false);
  assertEqual(picked.kind, null);
});

check("the hosted notice offers no control, no path and no command", () => {
  // Jeff's standing web-UI rules: a feature that is absent shows NOTHING
  // about itself, and a terminal command is never rendered for a user to
  // copy. A reader off-machine has no move here, so the sentence states the
  // fact and stops.
  const notice = AA.HOSTED_NOTICE;
  assertNoCommandOrPath(notice, "the hosted notice");
  // ...and, this sentence only: no offer of the control it stands in for, and
  // no URL to go and try instead.
  for (const banned of ["Connect", "connect", "http"]) {
    if (notice.includes(banned)) {
      throw new Error(`the hosted notice mentions ${JSON.stringify(banned)}: ${notice}`);
    }
  }
});

check("the no-projection banner is plain words, with nothing to paste", () => {
  // The other sentence this app says instead of offering a way forward
  // (ISSUE_20260915_annotate_banner_renders_a_terminal_command_for_the_user_
  // to_copy). It used to read "Build it: " with an interpreter and a
  // backslash path concatenated on. A button would be better and needs a
  // transport this app has not got, so plain words are the honest interim --
  // what is asserted here is only that they stay plain.
  assertNoCommandOrPath(AA.NO_PROJECTION_NOTICE, "the no-projection notice");
});

check("this app holds no terminal command for a banner to render", () => {
  // The copy is half of it; the SUPPLY is the other half. The defect was a
  // concatenation at the call site -- AA.CONFIG.rebuild held two build
  // commands as strings and loadAll() pasted one of them onto the banner --
  // so a check on the sentence alone would pass again the moment somebody
  // re-added "Build it: " + a command. Nothing on this page can run one, so
  // the app carries none at all.
  if (AA.CONFIG.rebuild !== undefined) {
    throw new Error("AA.CONFIG.rebuild is back -- a command string this app could render");
  }
  // Read STATICALLY, for the same reason the index.html check above is:
  // app.js is an ES module that touches document and WebGL at load time and
  // cannot be booted in this sandbox.
  const appSource = fs.readFileSync(path.join(here, "app.js"), "utf8");
  if (appSource.includes("CONFIG.rebuild")) {
    throw new Error("app.js reads CONFIG.rebuild -- the banner concatenation is back");
  }
});

check("loadAll's no-projection branch renders that constant, not a sentence of its own", () => {
  // The two checks above certify the CONSTANT and the CONFIG supply route.
  // Neither pairs the constant to the one surface that renders it, so both
  // stay green through the cheapest possible return of the original defect:
  // a bare string literal typed straight into setBanner() at the call site,
  // one character CHEAPER to write than the AA.CONFIG.rebuild concatenation
  // was. Measured -- app.js's no-projection branch restored to the
  // pre-handoff shape with the command inlined, and this tier returned
  // 65/65 (ISSUE_20260915_the_no_projection_banner_guard_pins_the_constant_
  // _not_the_call_site).
  //
  // The RENDERED banner text is the assertion this wants and is out of
  // reach: no tier reaches the connected-folder-with-no-projection state,
  // which needs a real File System Access grant. The call site is not out
  // of reach, and is read statically for the same reason the check above
  // is -- app.js is an ES module that touches document and WebGL at load.
  //
  // The general shape, worth carrying: a guard on a named constant
  // certifies the constant, never that the surface still reads it. Lifting
  // copy into a constant so a testable tier can see it is exactly what
  // moves the assertion away from the defect.
  const appSource = fs.readFileSync(path.join(here, "app.js"), "utf8");
  if (!appSource.includes("setBanner(AA.NO_PROJECTION_NOTICE")) {
    throw new Error("loadAll()'s no-projection banner no longer renders AA.NO_PROJECTION_NOTICE");
  }
});

check("index.html loads the shared decision before this app's own adapter", () => {
  // app.js cannot be booted in this sandbox (ES module, `document`, WebGL --
  // see the verb-table check below for the same constraint), so the one thing
  // the whole posture stands on is read STATICALLY: without this script tag
  // AA.chooseTransport throws, and the page never boots at all.
  const html = fs.readFileSync(path.join(here, "index.html"), "utf8");
  const shared = html.indexOf('src="../viewer/storage/adapter.js"');
  const own = html.indexOf('src="./storage/adapter.js"');
  if (shared === -1) throw new Error("index.html does not load ../viewer/storage/adapter.js");
  if (own === -1) throw new Error("index.html does not load ./storage/adapter.js");
  if (shared > own) throw new Error("the shared decision must load BEFORE this app's adapter");
  // ...and the viewer's HTTP adapter before this app's, which wraps it.
  const sharedHttp = html.indexOf('src="../viewer/storage/http.js"');
  const ownHttp = html.indexOf('src="./storage/http.js"');
  if (sharedHttp === -1 || ownHttp === -1 || sharedHttp > ownHttp) {
    throw new Error("index.html must load ../viewer/storage/http.js, then ./storage/http.js");
  }
});

// --- the HTTP read transport (handoff the_scene_pane_is_one_flyout_that_
// reads_over_http, closing ISSUE_20260910_annotate_has_no_http_read_transport)
//
// The viewer's own HttpAdapter is the probe and the fetch; this app's
// storage/http.js maps the annotator's reads onto it and onto the read set
// scripts/build_kinematic_projection.py publishes. Driven here against a
// fake origin -- a map of path -> response -- shaped like drawing-checker's
// mounts (the page under /tolstack/annotate/, data at /tolstack/data/).
vm.runInContext(fs.readFileSync(path.join(here, "..", "viewer", "storage", "http.js"), "utf8"),
  sandbox, { filename: "../viewer/storage/http.js" });
vm.runInContext(fs.readFileSync(path.join(here, "storage", "http.js"), "utf8"),
  sandbox, { filename: "storage/http.js" });

function fakeOrigin(files) {
  const seen = [];
  const fetchImpl = (url) => {
    seen.push(url);
    const hit = Object.prototype.hasOwnProperty.call(files, url) ? files[url] : undefined;
    if (hit === undefined) {
      return Promise.resolve({ ok: false, status: 404, headers: { get: () => "text/plain" },
        text: async () => "", arrayBuffer: async () => new ArrayBuffer(0) });
    }
    const isBytes = hit instanceof Uint8Array;
    const type = hit && hit.__html ? "text/html" : (isBytes ? "application/octet-stream" : "application/json");
    const body = hit && hit.__html ? "<html></html>" : (isBytes ? "" : JSON.stringify(hit));
    return Promise.resolve({ ok: true, status: 200, headers: { get: () => type },
      text: async () => body,
      arrayBuffer: async () => (isBytes ? hit.buffer : new ArrayBuffer(0)) });
  };
  return { fetchImpl, seen };
}

const SERVED = "/tolstack/data/";
function servedFiles(extra) {
  return Object.assign({
    [SERVED + "topologies.json"]: { topologies: [] },
    [SERVED + "kinematic/kinematic_studies.json"]: { studies: [] },
    [SERVED + "kinematic/annotate.json"]: {
      schema: "joby.tolerance_stack/annotate_read_set/v0",
      meshes: [{ sha256: "aa", label: "Bolt", part_id: "bolt_1" }],
      mesh_aliases: { aliases: [{ topology_part: "x", part_id: "bolt_1" }] },
      part_names: { parts: { "123": "bolt" } },
      contact_suggestions: { topologies: [{ id: "t", edges: [] }] },
      sweep_runs: [
        { run_id: "run-old", ts: "2026-10-01T00:00:00Z", mechanism: "m" },
        { run_id: "run-new", ts: "2026-10-16T00:00:00Z", mechanism: "m" },
      ],
    },
    [SERVED + "kinematic/sweeps/run-new.json"]: { schema: "linkage-sweep/v1", run_id: "run-new" },
    [SERVED + "meshes/aa/manifest.json"]: { faces: [] },
    [SERVED + "meshes/aa/provenance.json"]: { label: "Bolt" },
    [SERVED + "meshes/aa/positions.f32"]: new Uint8Array([1, 2, 3, 4]),
    [SERVED + "meshes/aa/html.u32"]: { __html: true },
  }, extra || {});
}

async function servedAdapter(files, writer) {
  const origin = fakeOrigin(files);
  const va = new VA.HttpAdapter({ pathname: "/tolstack/annotate/index.html",
    fetchImpl: origin.fetchImpl });
  const adapter = new AA.HttpAdapter({ va, writer: writer || null });
  return { adapter, origin, state: await adapter.init() };
}

check("http: every read a folder grant makes is answered from the served origin", async () => {
  const { adapter, state } = await servedAdapter(servedFiles());
  assertEqual(state, AA.STATE.READY);
  assertEqual((await adapter.readTopologyProjection()).topologies, []);
  assertEqual((await adapter.readKinematicProjection()).studies, []);
  assertEqual(await adapter.listMeshes(), [{ sha256: "aa", label: "Bolt", part_id: "bolt_1" }]);
  assertEqual((await adapter.readPartMeshAliases()).aliases.length, 1);
  assertEqual((await adapter.readPartNames()).parts["123"], "bolt");
  assertEqual((await adapter.readContactSuggestions()).topologies[0].id, "t");
  // Newest first by the run's own ts, through the one ordering every adapter uses.
  assertEqual((await adapter.listSweepRuns()).map((r) => r.runId), ["run-new", "run-old"]);
  assertEqual((await adapter.readSweepRun("run-new")).run_id, "run-new");
  assertEqual(await adapter.readSweepRun("run-gone"), null);
  assertEqual((await adapter.readMeshManifest("aa")).faces, []);
  assertEqual((await adapter.readMeshProvenance("aa")).label, "Bolt");
  assertEqual(new Uint8Array(await adapter.readMeshBuffer("aa", "positions.f32"))[3], 4);
  // drawing-checker serves no feature-identity projection: absent, not an error.
  assertEqual(await adapter.readFeatureIdentityProjection(), null);
  // ...but it serves the log's copy, read with no grant through THIS app's
  // config (the viewer's VA.CONFIG is not loaded on this page).
  assertEqual(await adapter.readFeatureIdentityLog(), null, "no log served: absent");
  const withLog = await servedAdapter(servedFiles({
    [SERVED + "feature-identity/log.json"]: { events: [{ event_id: "e" }], installed_meshes: ["aa"] } }));
  assertEqual((await withLog.adapter.readFeatureIdentityLog()).installed_meshes, ["aa"]);
  // A catch-all's HTML is never read as a mesh's bytes.
  assertEqual(await adapter.readMeshBuffer("aa", "html.u32"), null);
  // Every served path is derived from the config, under the served data dir:
  // a config path outside it would be a file no mount reaches.
  for (const key of ["topologyProjection", "kinematicProjection", "annotateReadSet", "annotateSweepsDir"]) {
    assertEqual(AA.CONFIG[key].slice(0, AA.CONFIG.servedDataDir.length), AA.CONFIG.servedDataDir, key);
  }
});

check("http: no read set yet is no meshes and no runs, never an error", async () => {
  const files = servedFiles();
  delete files[SERVED + "kinematic/annotate.json"];
  const { adapter } = await servedAdapter(files);
  assertEqual(await adapter.listMeshes(), []);
  assertEqual(await adapter.listSweepRuns(), []);
  assertEqual(await adapter.readPartMeshAliases(), null);
  assertEqual(await adapter.readPartNames(), null);
  assertEqual(await adapter.readContactSuggestions(), null);
});

function writerSpy(initial) {
  const spy = {
    state: initial, inits: 0, connects: 0, reconnects: 0, writes: [],
    getState: () => spy.state,
    init: async () => { spy.inits++; return spy.state; },
    connect: async () => { spy.connects++; spy.state = AA.STATE.READY; return spy.state; },
    reconnect: async () => { spy.reconnects++; spy.state = AA.STATE.READY; return spy.state; },
    writeFeatureIdentityEvent: async (name, ev) => { spy.writes.push(name); },
    readFeatureIdentityProjection: async () => ({ built_from_events: ["from-the-folder"] }),
  };
  return spy;
}

check("http: the first write asks for the folder once, and the next one does not", async () => {
  const spy = writerSpy(AA.STATE.DISCONNECTED);
  const { adapter } = await servedAdapter(servedFiles(), spy);
  assertEqual(adapter.canWrite(), true);
  assertEqual(adapter.writeGranted(), false);
  await adapter.writeFeatureIdentityEvent("a.json", {});
  await adapter.writeFeatureIdentityEvent("b.json", {});
  assertEqual(spy.connects, 1, "the picker opened more than once");
  assertEqual(spy.writes, ["a.json", "b.json"]);
  assertEqual(adapter.writeGranted(), true);
  // Granted, the projection a filename is counted off comes from the folder.
  assertEqual((await adapter.readFeatureIdentityProjection()).built_from_events, ["from-the-folder"]);
  // A remembered grant that needs re-granting is re-granted, not re-picked.
  const regrant = writerSpy(AA.STATE.NEEDS_REGRANT);
  const again = (await servedAdapter(servedFiles(), regrant)).adapter;
  await again.writeFeatureIdentityEvent("a.json", {});
  assertEqual([regrant.reconnects, regrant.connects], [1, 0]);
});

check("http: with no folder to grant, a write says so in one plain line", async () => {
  const { adapter } = await servedAdapter(servedFiles(), null);
  // The controls still show (canWrite) -- the hosted read-only scene says it
  // cannot bind when the reader presses, never as standing copy.
  assertEqual(adapter.canWrite(), true);
  assertEqual(adapter.hasWriter(), false);
  let message = null;
  try { await adapter.writeFeatureIdentityEvent("a.json", {}); } catch (err) { message = err.message; }
  assertEqual(message, AA.READ_ONLY_WRITE);
  assertNoCommandOrPath(AA.READ_ONLY_WRITE, "the read-only write line");
  assertNothingBanned(AA.READ_ONLY_WRITE, "the read-only write line");
});

check("a failed bind says its class in fixed words, and never the storage layer's own text", () => {
  const abort = new Error("The user aborted a request."); abort.name = "AbortError";
  const cases = [
    [abort, "noGrant", "Bind failed · no folder was granted, so nothing was written"],
    [new Error("read/write permission was not granted"), "noGrant", "Bind failed · no folder was granted, so nothing was written"],
    [new Error("re-grant was declined"), "noGrant", "Bind failed · no folder was granted, so nothing was written"],
    [AA.NotReadyError("needs-regrant"), "noGrant", "Bind failed · no folder was granted, so nothing was written"],
    [new Error(AA.READ_ONLY_WRITE), "readOnly", "Bind failed · binding is not available here"],
    [new Error("storage cannot write (read-only transport, or not ready)"), "readOnly",
      "Bind failed · binding is not available here"],
    [new Error("feature-identity event 0007_bind_hub.json already exists -- append-only, refusing to overwrite"),
      "collision", "Bind failed · this was just recorded, try again"],
    [new Error("disk exploded: C:\\somewhere\\0007.json"), "other", "Bind failed · it could not be saved"],
    [null, "other", "Bind failed · it could not be saved"],
  ];
  for (const [err, cls, words] of cases) {
    assertEqual(AA.classifyBindFailure(err), cls);
    assertEqual(AA.bindFailureWords(err), words);
    if (/\.json|\\|append-only|permission/.test(AA.bindFailureWords(err))) {
      throw new Error("a bind failure line carries internal text: " + AA.bindFailureWords(err));
    }
  }
  assertEqual(AA.bindFailureWords(abort, "Accept"), "Accept failed · no folder was granted, so nothing was written");
  // Every write verb's failed banner leads with its own word (the pane's exec listener).
  assertEqual(Object.keys(AA.WRITE_FAILURE_VERBS).sort(), AA.IDENTITY_WRITE_VERBS.slice().sort());
  assertEqual(AA.bindFailureWords(new Error(AA.READ_ONLY_WRITE), AA.WRITE_FAILURE_VERBS.edit),
    "Bind failed · binding is not available here");
  assertEqual(Object.keys(AA.BIND_FAILURE_WORDS).sort(), AA.BIND_FAILURE_CLASSES.slice().sort());
  Object.keys(AA.BIND_FAILURE_WORDS).forEach((k) => assertNothingBanned(AA.BIND_FAILURE_WORDS[k], "bind failure words"));
});

check("the armed row's part switch words fill their part and carry nothing banned", () => {
  assertEqual(AA.armedWords("onPart", { part: "hub" }), "picking on hub");
  assertEqual(AA.armedWords("switchTo", { part: "blade root" }), "Pick on blade root");
  [AA.ARMED_PICK_WORDS.onPart, AA.ARMED_PICK_WORDS.switchTo, AA.ARMED_PICK_WORDS.switchTitle]
    .forEach((t) => assertNothingBanned(t, "armed part switch words"));
});

check("a served origin is read with no grant, hosted or local, and FSA is never booted", async () => {
  for (const hostname of ["tolstack.joby.aero", "127.0.0.1"]) {
    const spy = fsaSpy();
    const { adapter } = await servedAdapter(servedFiles());
    const fresh = new AA.HttpAdapter({ va: adapter._va });
    const picked = await AA.chooseTransport({ protocol: "http:", hostname, http: fresh, fsa: spy });
    assertEqual(AA.isServed(picked), true, hostname);
    assertEqual(AA.isHosted(picked), false, hostname);
    assertEqual(picked.adapter === fresh, true, hostname);
    assertEqual(spy.booted, false, hostname + ": the folder adapter was booted on a served page");
  }
  // ...and an origin that serves nothing falls back exactly as before.
  const empty = fakeOrigin({});
  const http = new AA.HttpAdapter({ va: new VA.HttpAdapter({
    pathname: "/tolstack/annotate/index.html", fetchImpl: empty.fetchImpl }) });
  const hosted = await AA.chooseTransport({ protocol: "https:", hostname: "kibot", http, fsa: fsaSpy() });
  assertEqual(AA.isHosted(hosted), true);
  const spy = fsaSpy();
  const local = await AA.chooseTransport({ protocol: "http:", hostname: "localhost", http, fsa: spy });
  assertEqual(local.kind, VA.TRANSPORT.FSA);
  assertEqual(spy.booted, true);
});

check("the pane's status: one word per state, and the shell styles every tone", () => {
  assertEqual(AA.paneStatus(true, true, true), AA.PANE_STATUS.live);
  assertEqual(AA.paneStatus(true, true, false), AA.PANE_STATUS.folderNeeded);
  assertEqual(AA.paneStatus(true, false, false), AA.PANE_STATUS.readOnly);
  assertEqual(AA.paneStatus(false, true, true), AA.PANE_STATUS.folder);
  assertEqual(AA.paneStatus(false, true, false), AA.PANE_STATUS.unread);
  // The shell prints these verbatim and colours the dot by tone, so every
  // tone a status carries must be one topology.css has a rule for.
  const css = fs.readFileSync(path.join(here, "..", "viewer", "topology.css"), "utf8");
  for (const key of Object.keys(AA.PANE_STATUS)) {
    const status = AA.PANE_STATUS[key];
    if (AA.PANE_STATUS_TONES.indexOf(status.tone) === -1) {
      throw new Error(`status ${key} carries tone ${status.tone}, not one of AA.PANE_STATUS_TONES`);
    }
    if (status.word.split(" ").length > 2) throw new Error(`status ${key}'s word is not a word: ${status.word}`);
    assertNoCommandOrPath(status.sentence, `status ${key}'s sentence`);
    assertNothingBanned(status.sentence, `status ${key}'s sentence`);
  }
  for (const tone of AA.PANE_STATUS_TONES) {
    if (css.indexOf(`.flyout__status[data-tone="${tone}"]`) === -1) {
      throw new Error(`apps/viewer/topology.css has no rule for status tone "${tone}"`);
    }
  }
});

check("the pane's status is shown only once a write begins, in either mode", () => {
  // the_demo_path_reads_cleanly_on_a_projector: an amber "folder needed" sat
  // in the pane's head through a whole demo that never wrote anything.
  for (const key of Object.keys(AA.PANE_STATUS)) {
    assertEqual(AA.paneStatusShown(AA.PANE_STATUS[key], false), null);
    assertEqual(AA.paneStatusShown(AA.PANE_STATUS[key], true), AA.PANE_STATUS[key]);
  }
  assertEqual(AA.paneStatusShown(null, true), null);
  // The three gestures that begin one each say so before anything is drawn
  // or written (app.js's beginWrite): a face picked, a pick armed, a write.
  const app = fs.readFileSync(path.join(here, "app.js"), "utf8");
  const body = (name) => {
    const at = app.search(new RegExp("^(async )?function " + name + "\\b", "m"));
    if (at === -1) throw new Error("app.js has no function " + name);
    return app.slice(at, app.indexOf("\n}\n", at));
  };
  for (const name of ["cmdSelectFace", "cmdArm", "nextEventSeq"]) {
    if (body(name).indexOf("beginWrite();") === -1) {
      throw new Error(name + " no longer begins a write, so the status never appears after it");
    }
  }
});

check("sweep: the folded bar's two figures and the scrubber chip are one composition", () => {
  const art = AA.readSweepArtifact(sweepFixture());
  const values = AA.sweepDriverValues(art);
  const frame = AA.sweepFrameAt(art, 0);
  const figures = AA.sweepHeadlineFigures(art, values, 0, frame);
  assertEqual(figures.driver.text,
    AA.formatSweepNumber(AA.indexToDriver(values, 0), art.driverUnit) + " " + (art.driverUnit || ""));
  assertEqual(figures.driver.label, art.driverLabel || "");
  const referenced = art.reference && art.reference.measure;
  if (referenced && frame.nearer.measures[referenced] != null) {
    assertEqual(figures.measure.label, AA.measureLabel(referenced));
  } else {
    assertEqual(figures.measure, null);
  }
});

// --- README's verb table <-> app.js's commands.register(...) calls -------
// (issue command_vocabulary_table_has_no_pairing_test, following the same-shape
// fix annotate_vocab_pairing_test made for binding_state.js's arrays). The
// verbs are hand-documented in three places -- this README table, the
// annotate_deep_link_and_part_filter lesson, and the register(...) calls in
// app.js -- and nothing paired any of them: CommandLayer.prototype.verbs()
// exists and is called exactly once, inside the "unknown command" error
// message, never by a test.
//
// app.js cannot be booted in this sandbox to call verbs() at runtime -- it is
// an ES module that queries `document` and imports scene.js's three.js/WebGL
// at load time, and this runner (see the top-of-file docstring) has no DOM
// shim at all. So both sides are read STATICALLY, as text, the same choice
// test_js_python_vocabulary.py and test_sop_vocabulary.py make one repo layer
// down for their own JS-vs-prose pairings: never execute the source to learn
// its vocabulary, read the literals themselves.

// Every `commands.register("verb", ...)` call's first argument. A verb
// registered twice (a copy-paste of the line, not "show" aliasing cmdOpenPart
// -- that is one register() call, not two) would go undetected by a set
// comparison, so the anti-vacuity check below also asserts no duplicates.
function registeredVerbsFromAppJs(text) {
  const verbs = [...text.matchAll(/commands\.register\(\s*"([^"]+)"/g)].map((m) => m[1]);
  if (!verbs.length) {
    throw new Error(
      "found zero commands.register(...) calls in app.js -- the extractor is " +
      "reading the wrong file or the pattern moved"
    );
  }
  return verbs;
}

// The README's table is one row per USAGE, not per verb -- `camera reset` and
// `camera frame <part...>` are two rows naming the same verb, and the
// select-* row lists three verbs separated by " / ". So the unit read out of
// a row is every backtick span in its first column, and a verb is that
// span's first whitespace-delimited token (`open-part <mesh-id|part>` ->
// `open-part`).
function verbsFromReadmeTable(text) {
  const start = text.indexOf("## The command layer");
  if (start < 0) {
    throw new Error("README.md has no '## The command layer' section -- the anchor moved");
  }
  const next = text.indexOf("\n## ", start + 1);
  const section = text.slice(start, next < 0 ? text.length : next);
  const rows = section.split("\n").map((l) => l.trim()).filter((l) => l.startsWith("| `"));
  if (!rows.length) {
    throw new Error(
      "found zero verb-table rows under '## The command layer' in README.md -- " +
      "the table moved or its shape changed"
    );
  }
  const verbs = [];
  for (const row of rows) {
    // The first column, respecting a `\|` escaped INSIDE a cell
    // (`<mesh-id\|part>`) -- splitting the row naively on `|` breaks exactly
    // that cell.
    const col = row.match(/^\|((?:\\.|[^|\\])*)\|/);
    if (!col) {
      throw new Error(`could not read the first column of README table row: ${row}`);
    }
    for (const m of col[1].matchAll(/`([^`]+)`/g)) {
      verbs.push(m[1].trim().split(/\s+/)[0]);
    }
  }
  return verbs;
}

check("the app.js verb extractor finds every commands.register(...) call, none twice", () => {
  const appJsText = fs.readFileSync(path.join(here, "app.js"), "utf8");
  const verbs = registeredVerbsFromAppJs(appJsText);
  if (verbs.length !== new Set(verbs).size) {
    throw new Error(`app.js registers a verb twice: ${JSON.stringify(verbs)}`);
  }
});

check("the README verb-table extractor finds every row and none of them is empty", () => {
  const readmeText = fs.readFileSync(path.join(here, "README.md"), "utf8");
  if (!verbsFromReadmeTable(readmeText).length) {
    throw new Error("expected at least one verb out of README.md's table");
  }
});

check("README.md's verb table names exactly the verbs commands.register(...) wires up in app.js", () => {
  const appJsText = fs.readFileSync(path.join(here, "app.js"), "utf8");
  const readmeText = fs.readFileSync(path.join(here, "README.md"), "utf8");
  const coded = new Set(registeredVerbsFromAppJs(appJsText));
  const documented = new Set(verbsFromReadmeTable(readmeText));
  const missing = [...coded].filter((v) => !documented.has(v)).sort();
  const extra = [...documented].filter((v) => !coded.has(v)).sort();
  if (missing.length || extra.length) {
    throw new Error(
      "apps/annotate/README.md's verb table has drifted from app.js's " +
      "commands.register(...) calls:\n" +
      (missing.length ? `  app.js registers, the README doesn't document: ${JSON.stringify(missing)}\n` : "") +
      (extra.length ? `  the README documents, app.js doesn't register: ${JSON.stringify(extra)}\n` : "")
    );
  }
});

check("the pairing above can fail -- a verb added to app.js with no doc update is caught", () => {
  const appJsText = fs.readFileSync(path.join(here, "app.js"), "utf8");
  const readmeText = fs.readFileSync(path.join(here, "README.md"), "utf8");
  const anchor = 'commands.register("goto", announced(cmdGoto));';
  const withFakeVerb = appJsText.replace(anchor, `${anchor}\ncommands.register("teleport", cmdGoto);`);
  if (withFakeVerb === appJsText) {
    throw new Error(`the anchor line this test mutates is not in app.js: ${anchor}`);
  }
  const coded = new Set(registeredVerbsFromAppJs(withFakeVerb));
  const documented = new Set(verbsFromReadmeTable(readmeText));
  const missing = [...coded].filter((v) => !documented.has(v));
  if (missing.length !== 1 || missing[0] !== "teleport") {
    throw new Error(
      `expected the pairing to catch exactly the synthetic verb "teleport", got: ${JSON.stringify(missing)}`
    );
  }
});

const MESHES = [
  { sha256: "aaaa", label: "Part A", part_id: "part_a" },
  { sha256: "bbbb", label: "Part B", part_id: "part_b" },
];
check("resolveMeshIdentifier matches by sha256", () => {
  assertEqual(AA.resolveMeshIdentifier(MESHES, "bbbb"), MESHES[1]);
});
check("resolveMeshIdentifier matches by part_id", () => {
  assertEqual(AA.resolveMeshIdentifier(MESHES, "part_a"), MESHES[0]);
});
check("resolveMeshIdentifier returns null rather than throwing on a miss", () => {
  if (AA.resolveMeshIdentifier(MESHES, "no_such_part") !== null) {
    throw new Error("expected null for an unmatched identifier");
  }
});

// --- the alias table (handoff mesh_part_alias_table): resolution precedence.
// Direct sha256/part_id matches win; the alias table is consulted second;
// unmapped stays null (the caller's empty state) -- and never a fuzzy match.
const ALIASES = [
  // Deliberately maps identifiers that ALSO exist directly, so the precedence
  // tests below can tell "direct match won" from "alias won": if the alias
  // pass ran first, "aaaa"/"part_a" would land on Part B.
  { topology_part: "aaaa", mesh_part_id: "part_b" },
  { topology_part: "part_a", mesh_part_id: "part_b" },
  { topology_part: "topology_name_for_part_a", mesh_part_id: "part_a" },
  { topology_part: "ghost_part", mesh_part_id: "not_installed" },
];
check("resolveMeshIdentifier: a direct sha256 match wins over an alias with the same key", () => {
  assertEqual(AA.resolveMeshIdentifier(MESHES, "aaaa", ALIASES), MESHES[0]);
});
check("resolveMeshIdentifier: a direct part_id match wins over an alias with the same key", () => {
  assertEqual(AA.resolveMeshIdentifier(MESHES, "part_a", ALIASES), MESHES[0]);
});
check("resolveMeshIdentifier: an alias resolves a topology part id to its declared mesh", () => {
  assertEqual(AA.resolveMeshIdentifier(MESHES, "topology_name_for_part_a", ALIASES), MESHES[0]);
});
check("resolveMeshIdentifier: an alias to a mesh that is not installed is still null", () => {
  if (AA.resolveMeshIdentifier(MESHES, "ghost_part", ALIASES) !== null) {
    throw new Error("expected null when the alias's mesh_part_id has no installed mesh");
  }
});
check("resolveMeshIdentifier: an unmapped identifier stays null with the table present -- the existing empty state", () => {
  if (AA.resolveMeshIdentifier(MESHES, "still_no_such_part", ALIASES) !== null) {
    throw new Error("expected null for an identifier no alias declares");
  }
});
check("resolveMeshIdentifier: aliases match exactly, never by substring", () => {
  // A prefix of a declared key, and a key that is a prefix of the identifier:
  // both must miss -- the strategy brief rejected fuzzy matching by name.
  if (AA.resolveMeshIdentifier(MESHES, "topology_name_for", ALIASES) !== null) {
    throw new Error("a prefix of an alias key matched -- substring leniency crept in");
  }
  if (AA.resolveMeshIdentifier(MESHES, "topology_name_for_part_a_extra", ALIASES) !== null) {
    throw new Error("an identifier extending an alias key matched -- substring leniency crept in");
  }
});

check("planIsolate: nothing open yet -- everything named needs to open", () => {
  assertEqual(AA.planIsolate([], ["aaaa", "bbbb"]),
    { toOpen: ["aaaa", "bbbb"], toShow: [], toHide: [] });
});
check("planIsolate: some already open -- those just show, the rest open, others hide", () => {
  assertEqual(AA.planIsolate(["aaaa", "cccc"], ["aaaa", "bbbb"]),
    { toOpen: ["bbbb"], toShow: ["aaaa"], toHide: ["cccc"] });
});
check("planIsolate: isolating everything already open hides nothing and opens nothing", () => {
  assertEqual(AA.planIsolate(["aaaa", "bbbb"], ["aaaa", "bbbb"]),
    { toOpen: [], toShow: ["aaaa", "bbbb"], toHide: [] });
});

// --- context and view (handoff a_context_filter_and_a_view_filter) ----------
//
// Isolate was a trap: it hid everything else and nothing could bring it back.
// These pin the pure transitions app.js's verbs are built from -- the snapshot
// is taken ONCE, so isolating a second part and then turning it off still
// lands on what was drawn before the first.
function viewAfter(rows) {
  const out = {};
  rows.forEach((r) => { out[r.sha] = { visible: r.visible, ghost: r.ghost }; });
  return out;
}

check("isolate then isolate off restores the prior view exactly, ghosts included", () => {
  // before: a drawn, b hidden, c drawn and ghosted
  const before = [
    { sha: "a", visible: true, ghost: false },
    { sha: "b", visible: false, ghost: false },
    { sha: "c", visible: true, ghost: true },
  ];
  // isolate b (not open drawn): d opens, a and c hide, b shows
  const plan = AA.planIsolate(["a", "b", "c"], ["b", "d"]);
  assertEqual(plan.toHide, ["a", "c"]);
  // `isolate off`, with d opened meanwhile and so absent from the snapshot
  const restored = AA.planViewRestore(before, ["a", "b", "c", "d"]);
  assertEqual(viewAfter(restored), {
    a: { visible: true, ghost: false },
    b: { visible: false, ghost: false },
    c: { visible: true, ghost: true },
    d: { visible: false, ghost: false },
  });
});

check("the Isolate button toggles its part in the isolated set, and an empty set means off", () => {
  assertEqual(AA.planIsolateToggle([], "a"), ["a"]);
  assertEqual(AA.planIsolateToggle(["a"], "b"), ["a", "b"]);
  assertEqual(AA.planIsolateToggle(["a", "b"], "a"), ["b"]);
  assertEqual(AA.planIsolateToggle(["b"], "b"), []);
});

check("the show-all header is checked when all are drawn, empty when none, mixed otherwise, " +
  "and disabled with nothing to control", () => {
  assertEqual(AA.planShowAllHeader([true, true, true]),
    { disabled: false, checked: true, indeterminate: false });
  assertEqual(AA.planShowAllHeader([false, false]),
    { disabled: false, checked: false, indeterminate: false });
  assertEqual(AA.planShowAllHeader([true, false, true]),
    { disabled: false, checked: false, indeterminate: true });
  assertEqual(AA.planShowAllHeader([]),
    { disabled: true, checked: false, indeterminate: false });
});

check("leaving a context draws every open part of the new one and none outside it", () => {
  assertEqual(viewAfter(AA.planViewReset(["a", "b", "c"], ["b", "c"], true)), {
    a: { visible: false, ghost: false },
    b: { visible: true, ghost: true },
    c: { visible: true, ghost: true },
  });
  // the see-through setting off: drawn solid
  assertEqual(AA.planViewReset(["b"], ["b"], false), [{ sha: "b", visible: true, ghost: false }]);
});

check("context membership is the scope plus what the reader added minus what they removed, " +
  "and takes no view as input", () => {
  const meshes = ["a", "b", "c", "d"].map((s) => ({ sha256: s }));
  const names = (p) => ({ inModel: p.inModel.map((m) => m.sha256), other: p.other.map((m) => m.sha256) });
  assertEqual(names(AA.planContext(meshes, ["a", "b"], [], [])),
    { inModel: ["a", "b"], other: ["c", "d"] });
  assertEqual(names(AA.planContext(meshes, ["a", "b"], ["d"], ["a"])),
    { inModel: ["b", "d"], other: ["a", "c"] });
  // nothing scopes the model: every mesh is in it
  assertEqual(names(AA.planContext(meshes, null, [], [])),
    { inModel: ["a", "b", "c", "d"], other: [] });
  // add then remove the same part, and the reverse: the later action wins
  let edit = AA.planContextEdit({ added: [], removed: [] }, "add", ["d"]);
  edit = AA.planContextEdit(edit, "remove", ["d"]);
  assertEqual(edit, { added: [], removed: ["d"] });
  edit = AA.planContextEdit(edit, "add", ["d"]);
  assertEqual(edit, { added: ["d"], removed: [] });
});

check("the panel's words survive the shared ban list", () => {
  Object.keys(AA.PARTS_COPY).forEach((k) => assertNothingBanned(AA.PARTS_COPY[k], "AA.PARTS_COPY." + k));
});

// --- faceSubGeometry (handoff study_3d_flyout): the mark-face overlay's
// geometry extraction, pure over plain arrays. Two faces: face 0 is one
// triangle over vertices 0..2, face 1 is two triangles over vertices 3..6.
const SUB_POSITIONS = [
  0, 0, 0, 1, 0, 0, 0, 1, 0,          // face 0's run (vertices 0..2)
  0, 0, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, // face 1's run (vertices 3..6)
];
const SUB_INDICES = [0, 1, 2, 3, 4, 5, 4, 6, 5];
const SUB_FIDS = [0, 1, 1];

check("faceSubGeometry copies one face's vertex run and remaps its indices to it", () => {
  const sub = AA.faceSubGeometry(SUB_POSITIONS, SUB_INDICES, SUB_FIDS,
    { start: 3, count: 4 }, 1);
  assertEqual(sub.positions, SUB_POSITIONS.slice(9));
  assertEqual(sub.indices, [0, 1, 2, 1, 3, 2]);
});
check("faceSubGeometry on the first face uses only its own run", () => {
  const sub = AA.faceSubGeometry(SUB_POSITIONS, SUB_INDICES, SUB_FIDS,
    { start: 0, count: 3 }, 0);
  assertEqual(sub.positions, SUB_POSITIONS.slice(0, 9));
  assertEqual(sub.indices, [0, 1, 2]);
});
check("faceSubGeometry throws on a triangle outside the face's own vertex run -- " +
  "the contiguous-run contract, violated, must not draw something wrong", () => {
  assertThrows(() => AA.faceSubGeometry(SUB_POSITIONS, SUB_INDICES, SUB_FIDS,
    { start: 0, count: 2 }, 0));
});
check("faceSubGeometry throws for a face with no triangles", () => {
  assertThrows(() => AA.faceSubGeometry(SUB_POSITIONS, SUB_INDICES, SUB_FIDS,
    { start: 0, count: 3 }, 7));
});

// --- an agent proposes, a human ratifies (handoff an_agent_proposes_a_face_
// binding_and_a_human_ratifies_it) ------------------------------------------

const PROPOSAL_SHA = "c".repeat(64);
const PROPOSAL = Object.freeze({
  schema: "joby.tolerance_stack/feature-identity/v0",
  event_id: "proposal-0001-rod_len-from", seq: 1, created_at: "2026-10-28T00:00:00Z",
  recorded_by: "agent:an_agent_proposes_a_face_binding_and_a_human_ratifies_it",
  stack_key: { kind: "topology_edge", topology_id: "rail_topo", edge_id: "rod_len" },
  verdict: "proposed",
  geometry_key: { source_step_sha256: PROPOSAL_SHA, face_id: 7, area_native2: 12.5,
    centroid_native: [1, 2, 3] },
  direction: "from", confidence: "high", surface_class: "cylindrical",
  basis: "round face; the contact engine's one clear pair",
});
const emptyRow = () => ({ stack_key: PROPOSAL.stack_key, bindings: [], owner_not_in_set: [],
  history: [], superseded: [] });

check("faceBoundaryEdges: a face's outline is the edges only one of its triangles uses", () => {
  // Two triangles sharing the diagonal 1-2: four outline edges, the diagonal not one.
  const edges = AA.faceBoundaryEdges([0, 1, 2, 1, 3, 2]).map((e) => e.join("-")).sort();
  assertEqual(edges, ["0-1", "0-2", "1-3", "2-3"]);
  assertEqual(AA.faceBoundaryEdges([0, 1, 2]).length, 3);
});

check("a proposal never stands: the row's state is `proposed`, with no binding and no " +
  "alert, and a rejected-only record is `unbound`", () => {
  const row = AA.addEventToRecord(emptyRow(), PROPOSAL);
  assertEqual(row.bindings, []);
  assertEqual(row.proposals.map((p) => p.event_id), [PROPOSAL.event_id]);
  assertEqual(AA.elementBindingState(row, null), AA.BINDING_STATES.PROPOSED);
  assertEqual(AA.elementAlerts(AA.BINDING_STATES.PROPOSED), []);
  const reject = AA.buildRejectEvent(PROPOSAL, { eventId: "r1", seq: 2,
    createdAt: "2026-10-28T01:00:00Z", recordedBy: AA.humanActor("jeff") });
  AA.addEventToRecord(row, reject);
  assertEqual(row.proposals, []);
  assertEqual(row.rejected_proposals.map((p) => p.event_id), [PROPOSAL.event_id]);
  assertEqual(AA.elementBindingState(row, null), AA.BINDING_STATES.UNBOUND);
});

check("Accept writes the proposed face, at the proposed end, as a `bound` event naming " +
  "the proposal and recorded as the reviewer", () => {
  const event = AA.buildAcceptEvent(PROPOSAL, { eventId: "a1", seq: 2,
    createdAt: "2026-10-28T01:00:00Z", recordedBy: AA.humanActor("jeff") });
  assertEqual(event.verdict, "bound");
  assertEqual(event.ratifies, PROPOSAL.event_id);
  assertEqual(event.recorded_by, "annotate-app:jeff");
  assertEqual(event.direction, "from");
  assertEqual(event.geometry_key, PROPOSAL.geometry_key);
  assertEqual(event.supersedes, undefined, "an accept with nothing to replace superseded something");
  const row = AA.addEventToRecord(AA.addEventToRecord(emptyRow(), PROPOSAL), event);
  assertEqual(row.bindings.map((b) => b.event_id), ["a1"]);
  assertEqual(row.proposals, []);
  assertEqual(row.accepted_proposals, [PROPOSAL.event_id]);
  assertEqual(AA.elementBindingState(row, null), AA.BINDING_STATES.BOUND);
});

check("a bound end's leftover proposal raises no suggestion chip; the open end's still does", () => {
  // A proposal follows its feature (2026-11-12): a feature bound through one
  // edge still lists proposals other edges' ends were read through to it.
  const row = AA.addEventToRecord(emptyRow(), PROPOSAL);
  AA.addEventToRecord(row, Object.assign({}, PROPOSAL, {
    event_id: "proposal-0002-rod_len-to", direction: "to", confidence: "medium" }));
  row.bindings.push({ event_id: "b1", verdict: "bound", direction: "from",
    geometry_key: PROPOSAL.geometry_key });
  assertEqual(AA.proposalChip(row), "suggested · medium");
  row.bindings.push({ event_id: "b2", verdict: "bound", direction: "to",
    geometry_key: PROPOSAL.geometry_key });
  assertEqual(AA.proposalChip(row), null, "a bound end still read suggested");
});

check("an agent cannot accept or reject, and nothing but a proposal can be answered", () => {
  const agent = { eventId: "x", seq: 2, createdAt: "t", recordedBy: PROPOSAL.recorded_by };
  assertThrows(() => AA.buildAcceptEvent(PROPOSAL, agent));
  assertThrows(() => AA.buildRejectEvent(PROPOSAL, agent));
  const human = Object.assign({}, agent, { recordedBy: AA.humanActor("jeff") });
  assertThrows(() => AA.buildAcceptEvent(Object.assign({}, PROPOSAL, { verdict: "bound" }), human));
  assertThrows(() => AA.humanActor(""));
});

check("the rail's suggestion line says how sure in reader words, and the hover says who and why", () => {
  const row = AA.addEventToRecord(emptyRow(), PROPOSAL);
  AA.addEventToRecord(row, Object.assign({}, PROPOSAL, {
    event_id: "proposal-0002-rod_len-to", direction: "to", confidence: "medium" }));
  assertEqual(AA.proposalChip(row), "suggested · high");
  assertEqual(AA.proposalChip(emptyRow()), null);
  const rows = AA.describeProposals(row, { from: "rod top", to: "rod bottom" });
  assertEqual(rows.map((r) => [r.end, r.face, r.confidence, r.actor]),
    [["rod top", 7, "high", "agent"], ["rod bottom", 7, "medium", "agent"]]);
  assertEqual(AA.proposalHoverText(rows[0]),
    "Proposed by agent (high): round face; the contact engine's one clear pair");
  assertEqual(AA.actorWords("annotate-app:jeff"), "jeff");
  assertEqual(AA.actorWords("annotate-app"), "annotate-app", "a pre-prefix event lost its words");
});

// --- the rail row answers a proposal in place (handoff a_rail_row_with_a_
// proposal_says_so_and_accepts_it_in_place) ----------------------------------

const HUMAN = Object.freeze({ eventId: "annotate-1-rod_len", seq: 10,
  createdAt: "2026-10-29T00:00:00Z", recordedBy: "annotate-app:jeff" });
const PROPOSAL_TO = Object.freeze(Object.assign({}, PROPOSAL, {
  event_id: "proposal-0002-rod_len-to", direction: "to", confidence: "medium",
  geometry_key: Object.assign({}, PROPOSAL.geometry_key, { face_id: 9 }) }));
const pickOf = (faceId, direction) => ({
  geometryKey: { sourceStepSha256: PROPOSAL_SHA, faceId, areaNative2: 1, centroidNative: [0, 0, 0] },
  direction: direction || "from", stackKey: PROPOSAL.stack_key });

check("an end's proposals are its own, surest first; the other end's are not this end's", () => {
  const row = AA.addEventToRecord(AA.addEventToRecord(emptyRow(), PROPOSAL_TO), PROPOSAL);
  assertEqual(AA.endProposals(row, "from").map((p) => p.event_id), [PROPOSAL.event_id]);
  assertEqual(AA.endProposals(row, "to").map((p) => p.event_id), [PROPOSAL_TO.event_id]);
  assertEqual(AA.endProposals(row, null).map((p) => p.confidence), ["high", "medium"],
    "surest first");
  assertEqual(AA.endProposals(null, "from"), []);
});

check("Accept plans one `bound` event that ratifies the proposal and replaces the end's one " +
  "standing binding", () => {
  const standing = [{ event_id: "old-bind", direction: "from" }];
  const plan = AA.planAnswer("accept", { proposal: PROPOSAL, standing });
  const events = AA.buildAnswerEvents(plan, HUMAN);
  assertEqual(events.map((e) => e.verdict), ["bound"]);
  assertEqual(events[0].ratifies, PROPOSAL.event_id);
  assertEqual(events[0].supersedes, "old-bind");
  assertEqual(events[0].event_id, HUMAN.eventId);
  assertEqual(AA.planAnswer("accept", { proposal: PROPOSAL, standing: [] }).supersedes, null);
  assertEqual(AA.planAnswer("accept", { proposal: PROPOSAL,
    standing: standing.concat([{ event_id: "two", direction: "from" }]) }).supersedes, null,
    "two faces at one end are not guessed between");
});

check("Pick a different face: the click writes `rejected` for the proposal FIRST, then `bound` " +
  "for the picked face, both as the reviewer, numbered in that order", () => {
  const plan = AA.planAnswer("pick", { pick: pickOf(42), open: [PROPOSAL], standing: [] });
  assertEqual(plan.accept, null);
  assertEqual(plan.reject.map((p) => p.event_id), [PROPOSAL.event_id]);
  const events = AA.buildAnswerEvents(plan, HUMAN);
  assertEqual(events.map((e) => e.verdict), ["rejected", "bound"]);
  assertEqual(events[0].rejects, PROPOSAL.event_id);
  assertEqual(events[1].geometry_key.face_id, 42);
  assertEqual(events[1].direction, "from");
  assertEqual(events[1].ratifies, undefined, "a different face ratified the proposal it turned down");
  assertEqual(events.map((e) => e.seq), [10, 11]);
  assertEqual(events.map((e) => e.recorded_by), ["annotate-app:jeff", "annotate-app:jeff"]);
  assertEqual(new Set(events.map((e) => e.event_id)).size, 2, "one gesture wrote two events under one id");
  // ...and folded, the proposal has left the open list for good and the face stands.
  const row = AA.addEventToRecord(emptyRow(), PROPOSAL);
  events.forEach((e) => AA.addEventToRecord(row, e));
  assertEqual(row.proposals, []);
  assertEqual(row.rejected_proposals.map((p) => p.event_id), [PROPOSAL.event_id]);
  assertEqual(row.bindings.map((b) => b.geometry_key.face_id), [42]);
});

check("an armed click on the proposed face itself is an Accept, and on an end with no " +
  "proposal it is a plain bind", () => {
  const same = AA.buildAnswerEvents(AA.planAnswer("pick",
    { pick: pickOf(7), open: [PROPOSAL], standing: [] }), HUMAN);
  assertEqual(same.map((e) => [e.verdict, e.ratifies]), [["bound", PROPOSAL.event_id]]);
  const plain = AA.buildAnswerEvents(AA.planAnswer("pick",
    { pick: pickOf(3, "to"), open: [], standing: [{ event_id: "was", direction: "to" }] }), HUMAN);
  assertEqual(plain.map((e) => [e.verdict, e.direction, e.supersedes]), [["bound", "to", "was"]]);
});

check("Reject plans one `rejected` event and no binding; an unknown answer and an agent are refused", () => {
  const events = AA.buildAnswerEvents(AA.planAnswer("reject", { proposal: PROPOSAL }), HUMAN);
  assertEqual(events.map((e) => e.verdict), ["rejected"]);
  assertThrows(() => AA.planAnswer("maybe", { proposal: PROPOSAL }));
  assertThrows(() => AA.planAnswer("accept", {}));
  assertThrows(() => AA.buildAnswerEvents(AA.planAnswer("pick", { pick: pickOf(1), open: [] }),
    Object.assign({}, HUMAN, { recordedBy: PROPOSAL.recorded_by })));
});

check("a feature row's suggestion: an open proposal at its end, else the contact engine's " +
  "candidates with the top one's face at this end, and nothing once the end is bound", () => {
  const record = AA.addEventToRecord(emptyRow(), PROPOSAL);
  const identity = { stack_keys: [record] };
  const contact = { topologies: [{ id: "rail_topo", edges: [{ edge: "rod_len", status: "ok",
    candidates: [
      { rank: 2, from: { sha256: "a", faces: [5] }, to: { sha256: "b", faces: [6] } },
      { rank: 1, from: { sha256: "a", faces: [1, 2] }, to: { sha256: "b", faces: [3] } },
    ] }] }] };
  const from = AA.endSuggestion(identity, contact, "rail_topo", { edgeId: "rod_len", direction: "from" });
  assertEqual([from.kind, from.proposals.map((p) => p.event_id)], ["proposed", [PROPOSAL.event_id]]);
  assertEqual(AA.suggestionWords(from), "suggested · high");
  const to = AA.endSuggestion(identity, contact, "rail_topo", { edgeId: "rod_len", direction: "to" });
  assertEqual([to.kind, to.n, to.face], ["candidates", 2, { sha256: "b", faceId: 3 }]);
  assertEqual(AA.suggestionWords(to), "candidates · 2");
  assertEqual(AA.endSuggestion(identity, null, "rail_topo", { edgeId: "rod_len", direction: "to" }), null);
  // Bound wins: a binding at the end takes its suggestion away, as the fold does.
  AA.addEventToRecord(record, AA.buildAcceptEvent(PROPOSAL, HUMAN));
  assertEqual(AA.endSuggestion(identity, contact, "rail_topo", { edgeId: "rod_len", direction: "from" }), null);
});

// --- the rail's marks (the_rail_reads_as_a_tree_of_bodies_joints_and_faces) --

check("a rail row's mark: a binding this session wrote is `picked`, an older one `bound`; an " +
  "unbound end says what it has to go on -- a proposal, contact faces, a declared face -- else `open`", () => {
  const M = AA.RAIL_MARKS;
  const S = AA.BINDING_STATES;
  const mine = [{ event_id: "e2" }];
  assertEqual(AA.railMark(S.BOUND, mine, ["e2"], null, false), M.picked);
  assertEqual(AA.railMark(S.BOUND, mine, ["e9"], null, true), M.bound);
  assertEqual(AA.railMark(S.OWNER_NOT_IN_SET, [], [], null, false), M.recheck);
  assertEqual(AA.railMark(S.NEEDS_RECONFIRMATION, mine, ["e2"], null, false), M.recheck);
  assertEqual(AA.railMark(S.PROPOSED, [], [], null, true), M.proposed);
  assertEqual(AA.railMark(S.UNBOUND, [], [], { kind: AA.SUGGESTION_KINDS[0] }, true), M.proposed);
  assertEqual(AA.railMark(S.UNBOUND, [], [], { kind: AA.SUGGESTION_KINDS[1], n: 2 }, true), M.contact);
  assertEqual(AA.railMark(S.UNBOUND, [], [], null, true), M.declared);
  assertEqual(AA.railMark(S.UNBOUND, [], [], null, false), M.open);
  assertEqual(AA.candidateMark({ kind: AA.CANDIDATE_ROW_KINDS[0], bound: false }), M.proposed);
  assertEqual(AA.candidateMark({ kind: AA.CANDIDATE_ROW_KINDS[1], bound: false }), M.contact);
  assertEqual(AA.candidateMark({ kind: AA.CANDIDATE_ROW_KINDS[1], bound: true }), M.bound);
});

check("an end declares its face when ITS node names a face part; the other end, an edge " +
  "feature and an unknown edge do not", () => {
  const topology = { edges: [{ id: "len", from: "a", to: "b" }],
    nodes: [{ id: "a", face: { part: "p1", surface: "cylindrical" } }, { id: "b" }] };
  assertEqual(AA.endDeclaresFace(topology, { edgeId: "len", direction: AA.DIRECTIONS[0] }), true);
  assertEqual(AA.endDeclaresFace(topology, { edgeId: "len", direction: AA.DIRECTIONS[1] }), false);
  assertEqual(AA.endDeclaresFace(topology, { edgeId: "len", direction: null }), false);
  assertEqual(AA.endDeclaresFace(topology, { edgeId: "nope", direction: AA.DIRECTIONS[0] }), false);
});

check("the rail's legend names every mark, once, in the words table's order", () => {
  const legend = AA.railLegend();
  assertEqual(legend.map((l) => l.mark).slice().sort(), Object.values(AA.RAIL_MARKS).slice().sort());
  assertEqual(legend.map((l) => l.mark), Object.keys(AA.RAIL_MARK_WORDS));
  assertEqual(legend.every((l) => l.text && l.title), true);
});

// --- a joint end's candidate list (a_joint_end_lists_its_candidate_faces_and_
// says_why_each_is_there) -----------------------------------------------------
const CAND_CONTACT = { topologies: [{ id: "rail_topo", edges: [{ edge: "rod_len", status: "ok",
  pairing: "cylinder_in_cylinder", candidates: [
    // Listed out of rank order, and sharing the `to` end's faces: ten pairs
    // over one mating bore are that bore's faces, once each.
    { rank: 2, relation: "coaxial", from: { sha256: PROPOSAL_SHA, surface: "cylindrical", faces: [8, 7] },
      to: { sha256: "b", surface: "cylindrical", faces: [3, 4] },
      evidence: { axis_offset_mm: 0.01, angle_deg: 0, from_radius_mm: 6, to_radius_mm: 9 } },
    { rank: 1, relation: "contact", from: { sha256: PROPOSAL_SHA, surface: "cylindrical", faces: [5] },
      to: { sha256: "b", surface: "cylindrical", faces: [3, 4] },
      evidence: { bore: "to", pin_radius_mm: 4.99, bore_radius_mm: 5, clearance_mm: 0.01,
        axial_overlap_mm: 2 } },
  ] }] }] };

check("an end's candidate list: the proposal first, then the engine's faces in rank order, " +
  "each face once, with why it is there and the one already bound marked", () => {
  const record = AA.addEventToRecord(emptyRow(), PROPOSAL);
  const identity = { stack_keys: [record] };
  const from = AA.endCandidates(identity, CAND_CONTACT, "rail_topo", { edgeId: "rod_len", direction: "from" });
  assertEqual(from.map((r) => [r.kind, r.faceId]), [["proposed", 7], ["contact", 5], ["contact", 8]],
    "face 7 is the proposal's row, not a second contact row");
  assertEqual(from[0].reason, "agent suggested · high");
  assertEqual(from[0].proposal.event_id, PROPOSAL.event_id);
  assertEqual(/coaxial with the mating round face/.test(from[0].detail), true,
    "the engine's reason for a proposed face it also ranked rides on the proposal's hover");
  assertEqual(from[1].reason, "fits the mating bore");
  assertEqual(from[1].radius, 4.99);
  assertEqual(AA.candidateRowWords(from[1]), "face 5 · round · r " + AA.formatSweepNumber(4.99, "mm") + " mm");
  const to = AA.endCandidates(identity, CAND_CONTACT, "rail_topo", { edgeId: "rod_len", direction: "to" });
  assertEqual(to.map((r) => [r.faceId, r.reason]), [[3, "fits the mating pin"], [4, "fits the mating pin"]]);
  assertEqual(AA.suggestionWords(AA.endSuggestion(identity, CAND_CONTACT, "rail_topo",
    { edgeId: "rod_len", direction: "to" })), "candidates · 2", "the closed row counts faces, not pairs");
  assertEqual(AA.endCandidates(identity, CAND_CONTACT, "rail_topo", { edgeId: "rod_len", direction: null }), [],
    "an edge feature has no one end to list");
  // Bound: the list stays, the standing face is marked, and the proposal is gone.
  AA.addEventToRecord(record, AA.buildBoundEvent({ eventId: "b1", seq: 2, createdAt: "2026-11-03T00:00:00Z",
    recordedBy: "annotate-app:jeff", stackKey: PROPOSAL.stack_key, direction: "from",
    geometryKey: { sourceStepSha256: PROPOSAL_SHA, faceId: 5, areaNative2: 1, centroidNative: [0, 0, 0] } }));
  const bound = AA.endCandidates(identity, CAND_CONTACT, "rail_topo", { edgeId: "rod_len", direction: "from" });
  assertEqual(bound.filter((r) => r.bound).map((r) => r.faceId), [5]);
});

check("an end's contact candidates as sets: one row per candidate, its faces together, " +
  "the same set once, in rank order, the words naming the count", () => {
  const from = AA.endContactSets(CAND_CONTACT, "rail_topo", { edgeId: "rod_len", direction: "from" });
  assertEqual(from.map((r) => [r.faceId, r.faces || null, r.rank]), [[5, null, 1], [8, [8, 7], 2]]);
  assertEqual(from[0].reason, "fits the mating bore");
  assertEqual(AA.candidateRowWords(from[0]), "face 5 · round · r " + AA.formatSweepNumber(4.99, "mm") + " mm");
  assertEqual(AA.candidateRowWords(from[1]).indexOf("2 faces · round"), 0);
  const to = AA.endContactSets(CAND_CONTACT, "rail_topo", { edgeId: "rod_len", direction: "to" });
  assertEqual(to.map((r) => r.faces), [[3, 4]], "two pairs over the same bore faces are one row");
  assertEqual(AA.endContactSets(CAND_CONTACT, "rail_topo", { edgeId: "rod_len", direction: null }), []);
  assertEqual(AA.endContactSets(null, "rail_topo", { edgeId: "rod_len", direction: "to" }), []);
});

check("a contact row whose part's place is not known is listed, says so, and offers no Take; " +
  "a row from an older projection, with no `placed`, reads as placed", () => {
  const unplaced = JSON.parse(JSON.stringify(CAND_CONTACT));
  const row = unplaced.topologies[0].edges[0];
  // The unplaced part at the `to` end: the `from` end's faces are still not
  // a Take, since they were matched against a slot that may be another part's.
  row.from = { part: "plate", placed: true };
  row.to = { part: "lug_b_bushing", placed: false };
  assertEqual(AA.contactRowPlaced(row), false);
  assertEqual(AA.contactRowPlaced(Object.assign({}, row, { from: row.to, to: row.from })), false);
  assertEqual(AA.contactRowPlaced(CAND_CONTACT.topologies[0].edges[0]), true, "no field: placed");
  for (const direction of ["from", "to"]) {
    const sets = AA.endContactSets(unplaced, "rail_topo", { edgeId: "rod_len", direction });
    assertEqual(sets.length > 0 && sets.every((r) => r.placed === false), true,
      "both ends: the faces at the placed end were matched against a slot that may be the other lug's");
    const faces = AA.endCandidates(null, unplaced, "rail_topo", { edgeId: "rod_len", direction });
    assertEqual(faces.length > 0 && faces.every((r) => r.placed === false), true);
  }
  assertEqual(AA.endContactSets(CAND_CONTACT, "rail_topo", { edgeId: "rod_len", direction: "from" })
    .every((r) => r.placed === true), true);
  assertEqual(AA.CANDIDATE_LIST_WORDS.unplaced.length <= 30, true, "one short phrase");
});

// A node two parts share (handoff a_seat_and_a_pattern_get_contact_suggestions_too):
// its row lists, per side, the edge ends that ARE that side's feature.
const NODE_CONTACT = { topologies: [{ id: "rail_topo", edges: [], nodes: [
  { node: "flange_holes", status: "ok", pairing: "hole_pattern",
    from: { part: "body", placed: true, ends: [{ edge: "body_holes_to_bore", direction: "to" }] },
    to: { part: "plate", placed: true, ends: [{ edge: "plate_pilot_to_holes", direction: "to" }] },
    candidates: [{ rank: 1, relation: "coaxial",
      from: { sha256: "a", surface: "cylindrical", faces: [110, 111, 112, 113, 114] },
      to: { sha256: "b", surface: "cylindrical", faces: [2, 3, 553, 554, 559] },
      evidence: { holes: 5, axis_offset_mm: 0.002, angle_deg: 0, from_radius_mm: 2.45,
        to_radius_mm: 2.6 } }] },
  { node: "far_seat", status: "no_contact", pairing: "plane_on_plane", candidates: [],
    from: { part: "body", ends: [{ edge: "body_holes_to_bore", direction: "to" }] },
    to: { part: "plate", ends: [] } }] }] };

check("a seat's or a pattern's row reaches each side's feature through the edge ends it lists, " +
  "as one set with its words, and an end it does not list gets nothing", () => {
  const body = AA.endContactSets(NODE_CONTACT, "rail_topo", { edgeId: "body_holes_to_bore", direction: "to" });
  assertEqual(body.map((r) => [r.faceId, r.faces]), [[110, [110, 111, 112, 113, 114]]]);
  assertEqual(body[0].reason, "lines up with the mating holes");
  assertEqual(body[0].radius, 2.45);
  assertEqual(body[0].detail, "5 holes, each on the mating hole's axis within 0.002 mm");
  assertEqual(AA.describeContact("ball_in_seat", { relation: "contact", evidence: { ball: "from",
    seat: "spherical", centre_mm: 0, seat_modelled: false } }), "the bearing's one ball");
  const plate = AA.endContactFaces(NODE_CONTACT, "rail_topo", { edgeId: "plate_pilot_to_holes", direction: "to" });
  assertEqual(plate.map((f) => f.faceId), [2, 3, 553, 554, 559]);
  assertEqual(plate[0].radius, 2.6);
  assertEqual(AA.endContactSets(NODE_CONTACT, "rail_topo", { edgeId: "plate_pilot_to_holes", direction: "from" }), [],
    "the other end of the same edge is another feature");
  assertEqual(AA.endContactSets(NODE_CONTACT, "rail_topo", { edgeId: "body_holes_to_bore", direction: "from" }), []);
  assertEqual(AA.suggestionWords(AA.endSuggestion(null, NODE_CONTACT, "rail_topo",
    { edgeId: "body_holes_to_bore", direction: "to" })), "candidates · 5");
});

check("a candidate's reason names what the face is to the mating feature, for every relation " +
  "and pairing the engine emits", () => {
  const say = (pairing, relation, evidence, direction, mateSurface) => AA.candidateReason(
    { pairing }, { relation, evidence, from: { surface: "planar" }, to: { surface: mateSurface || "planar" } },
    direction || "from");
  assertEqual(say("plane_on_plane", "contact", {}), "coincident with the mating face");
  assertEqual(say("cylinder_in_cylinder", "contact", { bore: "from" }), "fits the mating pin");
  assertEqual(say("cylinder_in_cylinder", "coaxial", { bore: "to" }), "coaxial with the mating bore");
  assertEqual(say("cylinder_in_cylinder", "coaxial", {}, "from", "cylindrical"), "coaxial with the mating round face");
  assertEqual(say("ball_in_seat", "contact", { ball: "from", seat: "spherical" }), "seated against the mating race");
  assertEqual(say("ball_in_seat", "contact", { ball: "from", seat: "cylindrical" }), "seated against the mating bore");
  assertEqual(say("ball_in_seat", "contact", { ball: "to", seat: "planar" }), "seated against the mating ball");
  assertEqual(say("plane_across_axis", "across", { plane: "from" }), "square to the mating axis");
  assertEqual(say("plane_across_axis", "across", { plane: "to" }), "square to the mating face");
  assertEqual(AA.candidateReason({ pairing: "plane_on_plane" }, { relation: "parallel", evidence: {} }, "from"),
    null, "a relation the engine does not emit says nothing rather than a guess");
  // The radius is the end's own: the bore's for the bore end, the ball's for the ball.
  assertEqual(AA.candidateRadius({ evidence: { bore: "to", bore_radius_mm: 5, pin_radius_mm: 4 } }, "to"), 5);
  assertEqual(AA.candidateRadius({ evidence: { bore: "to", bore_radius_mm: 5, pin_radius_mm: 4 } }, "from"), 4);
  assertEqual(AA.candidateRadius({ evidence: { ball: "from", ball_radius_mm: 5.1, seat_radius_mm: 5.2 } }, "to"), 5.2);
  assertEqual(AA.candidateRadius({ evidence: { plane: "from", cylinder_radius_mm: 3 } }, "from"), null);
  assertEqual(AA.candidateRadius({ evidence: { from_radius_mm: 6 } }, "from"), 6);
  // Reader words only: no engine field name on the list.
  for (const words of [AA.CANDIDATE_RELATION_REASONS, AA.CANDIDATE_CONTACT_REASONS]) {
    for (const k of Object.keys(words)) {
      if (words[k] && /_|evidence|relation|pairing|rank/.test(words[k])) throw new Error("engine word in " + words[k]);
    }
  }
});

check("hover face takes a mesh and a whole face id, and the pane's candidate debounce is the " +
  "shell's pane-hover value", () => {
  assertEqual(AA.parseHover("face", "hub", "3460"), { kind: "face", name: "hub", faceIds: [3460], faceId: 3460 });
  assertEqual(AA.parseHover("face", "hub", "3460", "3461"),
    { kind: "face", name: "hub", faceIds: [3460, 3461], faceId: 3460 });
  let threw = 0;
  try { AA.parseHover("face", "hub"); } catch (_) { threw++; }
  try { AA.parseHover("face", "hub", "3.5"); } catch (_) { threw++; }
  assertEqual(threw, 2);
  const viewer = fs.readFileSync(path.join(here, "..", "viewer", "viewer.js"), "utf8");
  const m = /VA\.PANE_HOVER_DEBOUNCE_MS = (\d+);/.exec(viewer);
  assertEqual(m && Number(m[1]), AA.CANDIDATE_HOVER_DEBOUNCE_MS);
});

check("a node feature's state is ITS end's: a proposal at the other end leaves it unbound", () => {
  const record = AA.addEventToRecord(emptyRow(), PROPOSAL);
  const identity = { stack_keys: [record] };
  assertEqual(AA.sweepFeatureState(identity, null, "rail_topo", { edgeId: "rod_len", direction: "from" }),
    AA.BINDING_STATES.PROPOSED);
  assertEqual(AA.sweepFeatureState(identity, null, "rail_topo", { edgeId: "rod_len", direction: "to" }),
    AA.BINDING_STATES.UNBOUND);
});

check("inspect feature <edge> [from|to] selects one feature row; a wrong end is refused", () => {
  assertEqual(AA.parseInspect("feature", "rod_len", "to"), { kind: "feature", name: "rod_len", direction: "to" });
  assertEqual(AA.parseInspect("feature", "rod_len"), { kind: "feature", name: "rod_len", direction: null });
  assertThrows(() => AA.parseInspect("feature", "rod_len", "middle"));
  assertThrows(() => AA.parseInspect("feature"));
});

check("a proposed anchor is a hollow marker BESIDE the node's anchor -- never for a node " +
  "already anchored at a joint or a binding, and never moving the anchor", () => {
  const anchors = {
    a: { source: "section", subject: "body1", point: [0, 0, 0] },
    b: { source: "bound", subject: "body1", point: [1, 1, 1] },
    c: { source: "joint", subject: null, point: null },
  };
  const proposed = AA.modelProposedAnchors(anchors, { a: [5, 5, 5], b: [9, 9, 9], c: [7, 7, 7] });
  assertEqual(proposed, { a: { subject: "body1", point: [5, 5, 5] } });
  assertEqual(anchors.a.point, [0, 0, 0], "the proposal moved the anchor");
});

// --- planStudyTrace (handoff study_3d_flyout): the per-study 3D trace as
// data. Fixture-shaped plain objects; the identity projection reuses the
// mock fixture's own (demo_edge_untraced bound to face 0 of the demo mesh).
const TRACE_TOPO = {
  id: "demo_system",
  edges: [
    { id: "e_solid", part: "part_a" },
    { id: "e_alias", part: "topology_name_for_part_a" },
    { id: "e_missing", part: "no_such_part" },
    { id: "e_gap", part: null },
    { id: "e_dup", part: "part_a" },
  ],
};
const TRACE_IDENTITY = {
  stack_keys: [
    {
      stack_key: { kind: "topology_edge", topology_id: "demo_system", edge_id: "e_solid" },
      bindings: [{ event_id: "x1", geometry_key: { source_step_sha256: "bbbb", face_id: 4 } }],
    },
    {
      stack_key: { kind: "topology_edge", topology_id: "demo_system", edge_id: "e_missing" },
      bindings: [{ event_id: "x2", geometry_key: { source_step_sha256: "f".repeat(64), face_id: 0 } }],
    },
  ],
};
check("planStudyTrace resolves parts in selection order, once each, through the alias table", () => {
  const plan = AA.planStudyTrace(TRACE_TOPO,
    { selection: ["e_solid", "e_alias", "e_missing", "e_gap", "e_dup"] },
    null, MESHES, ALIASES);
  assertEqual(plan.parts, [
    { part: "part_a", sha256: "aaaa" },
    { part: "topology_name_for_part_a", sha256: "aaaa" },
    { part: "no_such_part", sha256: null },
  ]);
  assertEqual(plan.ghosts, ["aaaa"]);
  assertEqual(plan.missingParts, ["no_such_part"]);
});
check("planStudyTrace with no identity projection reports every edge unbound -- never an error", () => {
  const plan = AA.planStudyTrace(TRACE_TOPO, { selection: ["e_solid", "e_gap"] },
    null, MESHES, ALIASES);
  assertEqual(plan.marks, []);
  assertEqual(plan.unboundEdges, ["e_solid", "e_gap"]);
});
check("planStudyTrace marks a bound face, and pulls its mesh into the ghosts even " +
  "when the part list missed it", () => {
  const plan = AA.planStudyTrace(TRACE_TOPO, { selection: ["e_solid"] },
    TRACE_IDENTITY, MESHES, ALIASES);
  // e_solid's part resolves to aaaa, but its binding lives on bbbb: both ghost.
  assertEqual(plan.ghosts, ["aaaa", "bbbb"]);
  assertEqual(plan.marks, [{ edgeId: "e_solid", sha256: "bbbb", faceId: 4 }]);
  assertEqual(plan.unboundEdges, []);
});
check("planStudyTrace reports a binding to an uninstalled mesh as unresolved, not a mark", () => {
  const plan = AA.planStudyTrace(TRACE_TOPO, { selection: ["e_missing"] },
    TRACE_IDENTITY, MESHES, ALIASES);
  assertEqual(plan.marks, []);
  assertEqual(plan.unresolvedMarks, [{ edgeId: "e_missing", sha256: "f".repeat(64) }]);
  assertEqual(plan.missingParts, ["no_such_part"]);
});

// --- embedded in the viewer's 3D pane (the_3d_pane_opens_in_the_mode_the_
// study_wants): the hover highlight, and the state reply's one line.
check("planHighlight tints a bound face only where its part is open, and an unbound " +
  "edge is a note, never an error", () => {
  const open = (sha) => sha === "bbbb";
  assertEqual(AA.planHighlight(TRACE_IDENTITY, "demo_system", "e_solid", open),
    { face: { sha256: "bbbb", faceId: 4 }, note: null });
  const closed = AA.planHighlight(TRACE_IDENTITY, "demo_system", "e_solid", () => false);
  assertEqual(closed.face, null);
  assertEqual(/not open/.test(closed.note), true, closed.note);
  const unbound = AA.planHighlight(TRACE_IDENTITY, "demo_system", "e_gap", open);
  assertEqual(unbound.face, null);
  assertEqual(/no binding/.test(unbound.note), true, unbound.note);
  // Another topology's edge of the same id is not this one's binding.
  assertEqual(AA.planHighlight(TRACE_IDENTITY, "other", "e_solid", open).face, null);
  assertEqual(AA.planHighlight(null, "demo_system", "e_solid", open).face, null);
});
check("embedState names the subject and never the mode -- the run's mechanism " +
  "in sweep mode, the study (or the topology) in bind mode", () => {
  const sweep = { runId: "run-1", topologyId: "vpa_pitch_linkage",
    mechanismName: "vpa_pitch_chunk2_p2" };
  const topology = { id: "vpa_pitch_linkage", title: "Propeller pitch linkage" };
  const study = { id: "travel", title: "Travel between end stops" };
  assertEqual(AA.embedState(sweep, topology, study), {
    type: "annotate:state", mode: "sweep", topology: "vpa_pitch_linkage",
    study: null, run: "run-1", title: "vpa pitch chunk2 p2",
  });
  assertEqual(AA.embedState(null, topology, study), {
    type: "annotate:state", mode: "bind", topology: "vpa_pitch_linkage",
    study: "travel", run: null, title: "Travel between end stops",
  });
  assertEqual(AA.embedState(null, topology, null).title, "Propeller pitch linkage");
  assertEqual(AA.embedState(null, null, null).title, "");
});
check("embedPose tells the page where the pane's transport is: the run it is on, the " +
  "point index, the driver there and whether it plays", () => {
  const artifact = { runId: "run-1" };
  assertEqual(AA.embedPose(artifact, { driver: 41.25 }, 3.5, true), {
    type: "annotate:pose", run: "run-1", index: 3.5, driver: 41.25, playing: true,
  });
  assertEqual(AA.embedPose(artifact, null, 0, false), {
    type: "annotate:pose", run: "run-1", index: 0, driver: null, playing: false,
  });
  assertEqual(AA.embedPose(null, null, "x", 0).run, null);
});
check("isolate parts: the named parts are ghost and every other installed part faint, " +
  "or hidden under the unlit word hide, and none is solid -- and a scope with no mesh says so in the head line", () => {
  assertEqual(AA.ISOLATE_PARTS_WORD, "parts");
  assertEqual(AA.planPartScope(["a", "b", "c"], ["b"], false),
    { ghost: ["b"], faint: ["a", "c"], hide: [] });
  assertEqual(AA.planPartScope(["a", "b", "c"], ["b"], true),
    { ghost: ["b"], faint: [], hide: ["a", "c"] });
  assertEqual(AA.planPartScope(["a"], ["a"], false), { ghost: ["a"], faint: [], hide: [] });
  const topology = { id: "t", title: "Linkage" };
  assertEqual(AA.embedState(null, topology, null, true).title,
    "Linkage — no 3D model for these parts yet");
  assertEqual(AA.embedState(null, topology, null, false).title, "Linkage");
});
check("an action's looks: the parts it is about keep their resting look and never go opaque on their " +
  "own, their neighbours ghost, the rest faint", () => {
  assertEqual(AA.PART_LOOKS, ["solid", "ghost", "faint"]);
  // Resting ghost (See-through on): about stays ghost.
  assertEqual(AA.planActionLooks(["a", "b", "c", "d"], ["b"], ["c", "b"]),
    { a: "faint", b: "ghost", c: "ghost", d: "faint" });
  // Resting solid is the reader's own See-through control, the one way to a
  // solid part: about keeps it; nothing else is solid.
  assertEqual(AA.planActionLooks(["a", "b"], ["b"], [], () => "solid"), { a: "faint", b: "solid" });
  // A part resting faint (outside the scope) comes up to ghost when pointed at.
  assertEqual(AA.planActionLooks(["a", "b"], ["b"], [], (sha) => (sha === "b" ? "faint" : "ghost")),
    { a: "faint", b: "ghost" });
  assertEqual(AA.planActionLooks(["a"], [], []), { a: "faint" });
});

check("the page's light: its grammar takes {hover, select} tiers of ids and refuses the rest; its looks " +
  "make both roles' own parts about and their touching parts near; its layers draw own parts and every " +
  "face; its emphasis is the own edges and nodes", () => {
  assertEqual(AA.LIGHT_ROLES, ["hover", "select"]);
  assertEqual(AA.LIGHT_TIERS, ["own", "touching"]);
  assertEqual(AA.parseLight("clear"), null, "clear is no light");
  const empty = { parts: [], nodes: [], edges: [], faces: [] };
  const light = AA.parseLight(JSON.stringify({
    hover: { own: { parts: ["hub"], nodes: ["n1"], faces: [{ sha256: "H", faceId: 3 }] },
      touching: { parts: ["mount"], edges: ["g1"], faces: [{ sha256: "M", faceId: 9 }] } },
    select: { own: { parts: ["arm"], edges: ["d1"] } },
  }));
  assertEqual(light.hover.own, { parts: ["hub"], nodes: ["n1"], edges: [], faces: [{ sha256: "H", faceId: 3 }] });
  assertEqual(light.hover.touching, { parts: ["mount"], nodes: [], edges: ["g1"], faces: [{ sha256: "M", faceId: 9 }] });
  assertEqual(light.select.touching, empty, "a tier left out is empty");
  assertEqual(AA.parseLight(JSON.stringify({ hover: null, select: null })), null, "two nulls are no light");
  let threw = 0;
  for (const bad of ["not json", JSON.stringify([1]), JSON.stringify({ hover: 3 }),
    JSON.stringify({ hover: { own: { parts: "hub" } } }),
    JSON.stringify({ hover: { own: { faces: [{ sha256: "H" }] } } })]) {
    try { AA.parseLight(bad); } catch (_) { threw++; }
  }
  assertEqual(threw, 5, "every malformed word is refused by name");
  const resolve = (id) => ({ hub: "H", mount: "M", arm: "A" })[id] || null;
  assertEqual(AA.planLightLooks(light, resolve), { about: ["H", "A"], near: ["M"] },
    "own parts of both roles about, touching near, a face's part about");
  assertEqual(AA.planLightLooks(null, resolve), null);
  const layers = AA.planLightLayers(light, resolve);
  assertEqual(layers.map((l) => [l.role, l.tier, l.occurrences.length, l.faces.length]),
    [["hover", "own", 1, 1], ["hover", "touching", 0, 1], ["select", "own", 1, 0]],
    "a layer per role and tier with anything in it; a touching part draws no glow");
  assertEqual(layers[0].occurrences, [{ sha256: "H", key: null }], "every occurrence of an own part");
  assertEqual(AA.planLightEmphasis(light), { edges: ["d1"], nodes: ["n1"] }, "the selection's first");
  assertEqual(AA.planLightEmphasis(null), { edges: [], nodes: [] });
});
check("two occurrence keys overlap when one is installed inside the other, never as siblings", () => {
  const mount = "217755-001/prd-e-03300520.1/215175-001.1";
  const overlap = (a, b) => AA.assemblyPathsOverlap(a, b);
  assertEqual([overlap(mount, mount), overlap(mount, mount + "/213667-001.1"),
    overlap(mount + "/213667-001.1", mount)], [true, true, true],
    "the same occurrence, and a detail inside its installation either way round");
  assertEqual([overlap("p/213862-002.1", "p/213862-002.12"), overlap("p/213862-002.1", "p/213862-002.1x/a"),
    overlap(null, mount), overlap(mount, null)], [false, false, false, false],
    "sibling instances, a longer name, an unrecorded key");
});
// --- the sweep rail shows the mechanism (handoff the_sweep_rail_shows_the_
// mechanism): the tree, the feature bindings, the stop and the contributors.
// One synthetic run, small enough to read: a ground body and one moving body,
// a hinge, a two-force rod with its feature joins, a driver, and one joint
// whose rows match no linkage type.
function railDoc() {
  const still = { translation: [0, 0, 0], rotvec: [0, 0, 0] };
  const at = (a, b) => ({ point_a_world: a, point_b_world: b, axis_world: null });
  return {
    schema: AA.SWEEP_SCHEMA, run_id: "rail-run",
    mechanism: { name: "rail_demo", driver: { label: "travel", unit: "mm" },
      row_labels: ["hinge.dx", "hinge.dy", "hinge.dz", "hinge.tilt_u", "hinge.tilt_w",
        "rod.gap", "drive.position", "odd.dx"] },
    geometry: { features: [
      { label: "rod.point_a[0]", topology: "rail_topo", node: "n_top", component: "x", body: "arm" },
      { label: "rod.point_a[1]", topology: "rail_topo", node: "n_top", component: "y", body: "arm" },
      { label: "rod.point_b[0]", topology: "rail_topo", node: "n_bot", component: "x", body: "base" },
      { label: "rod.length", topology: "rail_topo", edge: "rod_len", component: null, body: null },
      { label: "drive.value", kind: "driver", component: null, body: null },
    ] },
    bodies: [{ name: "base", ground: true, parts: ["p1", "p2"] },
      { name: "arm", ground: false, parts: ["p3"] }],
    links: [{ joint: "rod", parts: ["rod_part"] }],
    points: [{ index: 0, driver_value: 0, measures: {}, poses: { base: still, arm: still },
      joints: { hinge: at([0, 0, 0], [0, 0, 0]), rod: at([1, 0, 0], [0, 1, 0]),
        drive: at([0, 0, 1], [0, 0, 2]), odd: at([2, 0, 0], [2, 0, 0]) } }],
  };
}
const RAIL_TOPOLOGY = {
  id: "rail_topo",
  nodes: [{ id: "n_top", name: "rod top ball centre" }, { id: "n_bot", name: "rod foot ball centre" },
    { id: "n_other", name: "a bore" }, { id: "n_alone", name: "a face nothing ends on" }],
  edges: [{ id: "other_edge", name: "bore to rod top", from: "n_other", to: "n_top" },
    { id: "rod_len", name: "rod length between ball centres", from: "n_bot", to: "n_top" }],
};

check("a joint's type is read off its own residual rows, and a row set no linkage " +
  "type has is null rather than a guess", () => {
  const art = AA.readSweepArtifact(railDoc());
  assertEqual(AA.sweepJointTypes(art),
    { hinge: "revolute", rod: "distance", drive: "axial_position", odd: null });
  // Every type word, and every rail word, is reader-facing copy.
  AA.LINKAGE_JOINT_TYPES.forEach((type) => {
    assertNothingBanned(AA.SWEEP_JOINT_TYPE_WORDS[type], "the word for " + type);
  });
  Object.keys(AA.SWEEP_RAIL_WORDS).forEach((key) => {
    assertNothingBanned(AA.SWEEP_RAIL_WORDS[key], "the rail word " + key);
  });
  // A run with no row labels at all types nothing.
  assertEqual(AA.sweepJointTypes({ rowLabels: [] }), {});
});

check("the mechanism tree lists the run's bodies with their parts, opens the moving " +
  "ones, and takes a joint's two bodies from its feature joins before its measured ends", () => {
  const tree = AA.sweepMechanismTree(AA.readSweepArtifact(railDoc()));
  assertEqual(tree.bodies.map((b) => [b.name, b.parts, b.open]),
    [["base", ["p1", "p2"], false], ["arm", ["p3"], true]]);
  assertEqual(tree.joints.map((j) => j.name), ["hinge", "rod", "drive", "odd"]);
  const rod = tree.joints[1];
  assertEqual(rod.bodies, ["arm", "base"], "the rod's ends, as its joins declare them");
  assertEqual(rod.parts, ["rod_part"]);
  assertEqual(rod.features, [
    { topology: "rail_topo", kind: "node", id: "n_top" },
    { topology: "rail_topo", kind: "node", id: "n_bot" },
    { topology: "rail_topo", kind: "edge", id: "rod_len" }]);
  // No joins: the measured ends answer, and ground wins the tie for a still point.
  assertEqual(tree.joints[0].bodies, ["base", "base"]);
  assertEqual(rod.endNodes, ["n_top", "n_bot"], "the node each end's point is declared on");
  assertEqual(tree.joints[0].endNodes, [null, null]);
  // A row names the two parts it joins; an end with no part named is its body.
  assertEqual(AA.sweepJointRowWords(rod, ["213668-002", "214700-002"]),
    "213668-002 ball-ended link 214700-002");
  assertEqual(AA.sweepJointRowWords(rod), "arm ball-ended link base");
  assertEqual(AA.sweepJointRowWords(tree.joints[0]), "base hinge base");
  // A joint with no type word: its own name stands between its ends.
  assertEqual(AA.sweepJointRowWords(tree.joints[3]), "base odd base");
  assertEqual(AA.sweepBodyRowWords(tree.bodies[1]), "arm · 1 part");
});

check("a joint end's part is its node's part on the end's body, else the part on that " +
  "body one topology edge away; nothing on the body is null", () => {
  const tree = AA.sweepMechanismTree(AA.readSweepArtifact(railDoc()));
  const rod = tree.joints[1];
  const topology = {
    nodes: [{ id: "n_top", parts: ["rod_part"] }, { id: "n_bot", face: { part: "p1" }, parts: ["rod_part", "p1"] },
      { id: "n_seat", parts: ["p3"] }],
    edges: [{ id: "len", from: "n_bot", to: "n_top" }, { id: "seat", from: "n_seat", to: "n_top" }],
  };
  // n_top is on the rod, not on the arm: across `seat`, the arm's p3.
  assertEqual(AA.sweepJointEndParts(rod, topology, AA.sweepTreeSubjects(tree)), ["p3", "p1"]);
  assertEqual(AA.sweepJointEndParts(rod, { nodes: [], edges: [] }, AA.sweepTreeSubjects(tree)), [null, null]);
});

check("a run's links are bodies of their own, after the bodies, named by their joint", () => {
  const tree = AA.sweepMechanismTree(AA.readSweepArtifact(railDoc()));
  assertEqual(AA.sweepTreeSubjects(tree).map((b) => [b.name, b.parts, !!b.link]),
    [["base", ["p1", "p2"], false], ["arm", ["p3"], false], ["rod", ["rod_part"], true]]);
});

check("the Bodies list reads the model's bodies: a folded part under its body, in the " +
  "model's order, links among the bodies; a subject the model does not declare keeps the run's", () => {
  const tree = AA.sweepMechanismTree(AA.readSweepArtifact(railDoc()));
  const topology = { bodies: [
    { id: "rod", kind: "link", parts: ["rod_part", "rod_bearing"] },
    { id: "base", kind: "body", parts: ["p1", "cover", "p2"] },
  ] };
  const model = AA.sweepModelTree(tree, topology);
  assertEqual(AA.sweepTreeSubjects(model).map((b) => [b.name, b.parts, !!b.link]),
    [["rod", ["rod_part", "rod_bearing"], true], ["base", ["p1", "cover", "p2"], false],
      ["arm", ["p3"], false]]);
  // The run's own tree is untouched, and no declared bodies is the run's tree.
  assertEqual(tree.bodies[0].parts, ["p1", "p2"], "the run's tree is not mutated");
  if (AA.sweepModelTree(tree, { bodies: [] }) !== tree) throw new Error("no bodies is not the run's tree");
  if (AA.sweepModelTree(tree, null) !== tree) throw new Error("no topology is not the run's tree");
});

check("a folded part rides its own body's subject, a rider body's parts ride the host's, " +
  "and a link hosts nothing", () => {
  assertEqual(AA.sweepRidingParts({ bodies: [
    { id: "base", kind: "body", parts: ["hub", "cover"] },
    { id: "plate", kind: "body", parts: ["plate", "head"] },
    { id: "rider", kind: "body", parts: ["head_2"], rides_with: "plate" },
    { id: "link", kind: "link", parts: ["link", "bearing"] },
  ] }), { base: ["hub", "cover"], plate: ["plate", "head", "head_2"] });
  assertEqual(AA.sweepRidingParts(null), {}, "no topology");
});

check("a node feature is bound through the edge to its joint's other node, at its own " +
  "end; an edge feature is its whole edge; a node nothing ends on is bound nowhere", () => {
  const rod = AA.sweepMechanismTree(AA.readSweepArtifact(railDoc())).joints[1];
  const via = (f) => AA.sweepFeatureEdge(RAIL_TOPOLOGY, f, rod.features);
  // n_top's FIRST edge is other_edge; the rod's own length wins because it
  // ends on the rod's other node.
  assertEqual(via(rod.features[0]), { edgeId: "rod_len", direction: "to" });
  assertEqual(via(rod.features[1]), { edgeId: "rod_len", direction: "from" });
  assertEqual(via(rod.features[2]), { edgeId: "rod_len", direction: null });
  // With no sibling to aim at, the first edge that ends on the node.
  assertEqual(AA.sweepFeatureEdge(RAIL_TOPOLOGY, { kind: "node", id: "n_top" }, []),
    { edgeId: "other_edge", direction: "to" });
  assertEqual(AA.sweepFeatureEdge(RAIL_TOPOLOGY, { kind: "node", id: "n_alone" }, []),
    { edgeId: null, direction: null });
  assertEqual(AA.sweepFeatureName(RAIL_TOPOLOGY, rod.features[0]), "rod top ball centre");
  assertEqual(AA.sweepFeatureName(null, { kind: "node", id: "a_b" }), "a b");
});

check("a joint lists an edge feature only when its two ends are not already the " +
  "joint's own end rows", () => {
  const rod = AA.sweepMechanismTree(AA.readSweepArtifact(railDoc())).joints[1];
  // n_top and n_bot are both bound through rod_len, one per end: the length row goes.
  assertEqual(AA.sweepJointRowFeatures(RAIL_TOPOLOGY, rod).map((f) => f.id), ["n_top", "n_bot"]);
  // With only one of its ends a row, the edge is still listed.
  const half = Object.assign({}, rod, { features: rod.features.filter((f) => f.id !== "n_bot") });
  assertEqual(AA.sweepJointRowFeatures(RAIL_TOPOLOGY, half).map((f) => f.id), ["n_top", "rod_len"]);
});

check("one pane selection: a node is its first joint row's end, an end row is its node, " +
  "and a node no joint row names is no end", () => {
  const joints = AA.sweepMechanismTree(AA.readSweepArtifact(railDoc())).joints;
  // n_top's own joint row is bound through the rod's length, at its to end.
  assertEqual(AA.sweepNodeEnd(RAIL_TOPOLOGY, joints, "n_top"), { edgeId: "rod_len", direction: "to" });
  assertEqual(AA.sweepNodeEnd(RAIL_TOPOLOGY, joints, "n_bot"), { edgeId: "rod_len", direction: "from" });
  assertEqual(AA.sweepNodeEnd(RAIL_TOPOLOGY, joints, "n_alone"), null);
  assertEqual(AA.sweepNodeEnd(RAIL_TOPOLOGY, null, "n_top"), null);
  // Round trip: the end row's node is the node that selected it.
  const end = AA.sweepNodeEnd(RAIL_TOPOLOGY, joints, "n_top");
  assertEqual(AA.sweepEndNode(RAIL_TOPOLOGY, end.edgeId, end.direction), "n_top");
  assertEqual(AA.sweepEndNode(RAIL_TOPOLOGY, "rod_len", null), null, "an edge feature is no one node");
  assertEqual(AA.sweepEndNode(RAIL_TOPOLOGY, "no_such_edge", "from"), null);
});

check("a node feature's colour is the binding at its own end of the edge, and a " +
  "length's is its whole edge's", () => {
  const identity = { stack_keys: [{
    stack_key: { kind: "topology_edge", topology_id: "rail_topo", edge_id: "rod_len" },
    bindings: [{ event_id: "e1", direction: "from",
      geometry_key: { source_step_sha256: "aa", face_id: 2 } }] }] };
  const state = (direction, staleness) => AA.sweepFeatureState(identity, staleness || null,
    "rail_topo", { edgeId: "rod_len", direction });
  assertEqual(state("from"), AA.BINDING_STATES.BOUND);
  assertEqual(state("to"), AA.BINDING_STATES.UNBOUND, "the other end is not bound");
  // ...and with an open proposal of its own it is still suggested, never an
  // alert because its partner was taken first (Jeff, 2026-11-05: "turned orange").
  const half = JSON.parse(JSON.stringify(identity));
  half.stack_keys[0].proposals = [{ event_id: "p-to", verdict: "proposed", direction: "to",
    confidence: "high", geometry_key: { source_step_sha256: "aa", face_id: 9 } }];
  assertEqual(AA.sweepFeatureState(half, null, "rail_topo", { edgeId: "rod_len", direction: "to" }),
    AA.BINDING_STATES.PROPOSED);
  assertEqual(state(null), AA.BINDING_STATES.BOUND);
  assertEqual(state("from", { e1: "needs_re_confirmation" }), AA.BINDING_STATES.NEEDS_RECONFIRMATION);
  // The fold's own shape for an owner-not-in-set key: no binding, one finding.
  const owner = { stack_keys: [{ stack_key: identity.stack_keys[0].stack_key, bindings: [],
    owner_not_in_set: [{ event_id: "n1", verdict: "owner_not_in_set" }] }] };
  assertEqual(AA.sweepFeatureState(owner, null, "rail_topo", { edgeId: "rod_len", direction: "to" }),
    AA.BINDING_STATES.OWNER_NOT_IN_SET);
  assertEqual(AA.sweepFeatureState(identity, null, "rail_topo", { edgeId: null, direction: null }),
    AA.BINDING_STATES.UNBOUND);
});

check("highlight narrows to one end of an edge, and a selected length tints both of " +
  "its ends on open parts only", () => {
  const identity = { stack_keys: [{
    stack_key: { kind: "topology_edge", topology_id: "rail_topo", edge_id: "rod_len" },
    bindings: [
      { event_id: "e1", direction: "from", geometry_key: { source_step_sha256: "aa", face_id: 2 } },
      { event_id: "e2", direction: "to", geometry_key: { source_step_sha256: "bb", face_id: 5 } }] }] };
  const open = () => true;
  assertEqual(AA.planHighlight(identity, "rail_topo", "rod_len", open, "to").face,
    { sha256: "bb", faceId: 5 });
  assertEqual(AA.planHighlight(identity, "rail_topo", "rod_len", open).face,
    { sha256: "aa", faceId: 2 }, "no direction is the first binding, as before");
  const tree = AA.sweepMechanismTree(AA.readSweepArtifact(railDoc()));
  const length = { feature: { kind: "edge", id: "rod_len" } };
  const reads = AA.contributorHighlightReads(RAIL_TOPOLOGY, length, tree);
  assertEqual(AA.planHighlightFaces(identity, "rail_topo", reads, open),
    [{ sha256: "aa", faceId: 2 }, { sha256: "bb", faceId: 5 }]);
  assertEqual(AA.planHighlightFaces(identity, "rail_topo", reads, (sha) => sha === "bb"),
    [{ sha256: "bb", faceId: 5 }]);
  // A node contributor reads through the edge its joint's feature row uses.
  const top = { feature: { kind: "node", id: "n_top" } };
  assertEqual(AA.contributorHighlightReads(RAIL_TOPOLOGY, top, tree),
    [{ edgeId: "rod_len", direction: "to" }]);
  assertEqual(AA.planHighlightFaces(identity, "rail_topo",
    AA.contributorHighlightReads(RAIL_TOPOLOGY, top, tree), open), [{ sha256: "bb", faceId: 5 }]);
});

check("the contributor group reads the stop nearest the frame by the study's own " +
  "measure, and its head names that stop with a sign and its unit", () => {
  const study = { measure: "blade_pitch", units: "deg", stops: [
    { id: "lo", target: -7, index: 0, rows: [
      { edge: "rod_len", magnitude: 0.15554689, gap: null, feature: { edge: "rod_len" } },
      { edge: "no_such_edge", magnitude: null, gap: "No band is cited.",
        feature: { node: "n_top", body: "arm" } }] },
    { id: "hi", target: 72, index: 79, rows: [] }] };
  const at = (value, index) => ({ index, nearer: { measures: { blade_pitch: value } } });
  assertEqual(AA.kinematicStopAt(study, at(-6.99, 0)).id, "lo");
  assertEqual(AA.kinematicStopAt(study, at(32, 50)).id, "lo", "32 deg is nearer -7 than 72");
  assertEqual(AA.kinematicStopAt(study, at(33, 10)).id, "hi", "by value, never by index");
  assertEqual(AA.kinematicStopAt(study, { index: 60, nearer: { measures: {} } }).id, "hi",
    "with no measure on the frame, by index");
  assertEqual(AA.kinematicStopAt({ stops: [] }, at(0, 0)), null);
  assertEqual(AA.kinematicStopWords(study.stops[0], "deg"), "at the −7° stop");
  assertEqual(AA.kinematicStopWords(study.stops[1], "deg"), "at the +72° stop");
  assertEqual(AA.kinematicStopWords({ target: 1.5 }, "mm"), "at the +1.5 mm stop");
  assertEqual(AA.kinematicContributorRows(study, study.stops[0], RAIL_TOPOLOGY, 3), [
    { edge: "rod_len", name: "rod length between ball centres", magnitude: "0.156 deg",
      gap: null, feature: { kind: "edge", id: "rod_len" } },
    { edge: "no_such_edge", name: "no such edge", magnitude: null,
      gap: "No band is cited.", feature: { kind: "node", id: "n_top" } }]);
});

check("a kinematic study lists its contributors only on the run it folded, and " +
  "a mismatched pair says why instead", () => {
  const study = { id: "k1", title: "Blade pitch at the end stops",
    sweep: { run_id: "p2-new" }, stops: [] };
  assertEqual(AA.sweepStudyFor(study, "p2-new"), { study, refusal: null });
  const other = AA.sweepStudyFor(study, "p2-old");
  assertEqual(other.study, null, "the other run's animation gets no contributor group");
  assertEqual(other.refusal, "Contributors left out: Blade pitch at the end stops " +
    "was folded on run p2-new, not on p2-old.");
  const broken = AA.sweepStudyFor({ id: "k2", status: "error" }, "p2-new");
  assertEqual(broken.study, null);
  assertEqual(broken.refusal, "Contributors left out: k2 did not build, so it has " +
    "none for p2-new.");
  assertEqual(AA.sweepStudyFor(null, "p2-new"), { study: null, refusal: null },
    "no study asked for is no group and nothing to say");
});

check("a sweep link carries its kinematic study onto the sweep verb, and inspect's " +
  "grammar refuses what it does not take", () => {
  assertEqual(AA.planEntryCommands({ sweep: "r1", kinematic: "k1" }), [["sweep", "r1", "k1"]]);
  assertEqual(AA.planEntryCommands({ sweep: "r1", kinematic: "k1", t: "12" }),
    [["sweep", "r1", "k1"], ["seek", "12"]]);
  assertEqual(AA.planEntryCommands({ sweep: "r1" }), [["sweep", "r1"]]);
  assertEqual(AA.parseInspect("joint", "rod"), { kind: "joint", name: "rod" });
  assertEqual(AA.parseInspect("contributor", "rod_len"), { kind: "contributor", name: "rod_len" });
  assertEqual(AA.parseInspect("clear"), { kind: null, name: null });
  let threw = 0;
  try { AA.parseInspect("body", "base"); } catch (_) { threw++; }
  try { AA.parseInspect("joint"); } catch (_) { threw++; }
  assertEqual(threw, 2, "an unknown target and a missing name both refuse");
});

// --- the rail and the scene point at each other (handoff the_rail_and_the_
// scene_point_at_each_other) -------------------------------------------------

// The anchoring rows' shape (app.js's anchorSweepBodies): the pitch arm is
// placed at blade 1's occurrence only, and drawn at five.
const ANCHOR_ROWS = [
  { subject: "base", part: "hub", sha256: "h", state: "ground",
    placements: [{ key: "A/hub.1" }] },
  { subject: "blade", part: "pitch_arm", sha256: "arm", state: "matched",
    placements: [{ key: "A/arm.2" }] },
  { subject: "blade", part: "blade_root", sha256: "root", state: "matched",
    placements: [{ key: "A/root.3" }, { key: "A/root.3" }] },
  { subject: "pitch_plate", part: "bushing", sha256: "bush", state: "carried",
    placements: [{ key: "A/plate.1/bush.1" }] },
  { subject: "pitch_link", part: "bushing", sha256: "bush", state: "matched",
    placements: [{ key: "A/plate.1/bush.1" }] },
  { subject: "blade", part: "missing", state: "no-mesh" },
];

check("a body's drawn occurrences are the anchoring rows' placements, keyed, each once", () => {
  const by = AA.sweepSubjectOccurrences(ANCHOR_ROWS);
  assertEqual(by.blade, [{ sha256: "arm", key: "A/arm.2" }, { sha256: "root", key: "A/root.3" }]);
  assertEqual(by.base, [{ sha256: "h", key: "A/hub.1" }]);
  assertEqual(AA.sweepPartOccurrences(by, "blade", "arm"), [{ sha256: "arm", key: "A/arm.2" }]);
  assertEqual(AA.sweepPartOccurrences(by, null, "arm"), null,
    "outside any body a part row is every occurrence of its mesh");
});

check("a picked occurrence finds its body; a listed part beats one carried inside another; " +
  "an occurrence no body was placed at finds none", () => {
  assertEqual(AA.sweepOccurrenceSubject(ANCHOR_ROWS, "arm", "A/arm.2"), "blade");
  assertEqual(AA.sweepOccurrenceSubject(ANCHOR_ROWS, "arm", "A/arm.4"), null);
  assertEqual(AA.sweepOccurrenceSubject(ANCHOR_ROWS, "bush", "A/plate.1/bush.1"), "pitch_link");
  assertEqual(AA.sweepOccurrenceSubject(ANCHOR_ROWS.filter((r) => r.subject !== "pitch_link"),
    "bush", "A/plate.1/bush.1"), "pitch_plate");
});

const FACE_IDENTITY = { stack_keys: [
  { stack_key: AA.topologyEdgeKey("t", "len"), bindings: [
    { direction: "from", geometry_key: { source_step_sha256: "arm", face_id: 110 } },
    { direction: "to", geometry_key: { source_step_sha256: "zzz9", face_id: 4 } }] },
  { stack_key: AA.topologyEdgeKey("other", "len"), bindings: [
    { direction: "from", geometry_key: { source_step_sha256: "arm", face_id: 110 } }] },
] };

check("a face finds the feature rows it is bound to, by edge and end, in its own topology only", () => {
  const found = AA.bindingsOfFace(FACE_IDENTITY, "t", "arm", 110);
  assertEqual(found, [{ edgeId: "len", direction: "from" }]);
  assertEqual(AA.bindingsOfFace(FACE_IDENTITY, "t", "arm", 111), []);
  assertEqual(AA.featureReadMatches({ edgeId: "len", direction: "from" }, found), true);
  assertEqual(AA.featureReadMatches({ edgeId: "len", direction: "to" }, found), false);
  assertEqual(AA.featureReadMatches({ edgeId: "len", direction: null }, found), true,
    "an edge feature is either end");
  assertEqual(AA.featureReadMatches({ edgeId: null }, found), false);
});

check("a feature row names its bound face by face id and drawing number, or says none is bound", () => {
  const meshes = [{ sha256: "arm", label: "214698-002 (extracted from asm.stp)" }];
  const rows = AA.boundFaceRows(FACE_IDENTITY, "t", { edgeId: "len", direction: null }, meshes);
  assertEqual(rows.map((r) => r.text), ["face 110 of 214698-002", "face 4 of zzz9"]);
  assertEqual(AA.boundFaceRows(FACE_IDENTITY, "t", { edgeId: "len", direction: "to" }, meshes)
    .map((r) => r.text), ["face 4 of zzz9"], "a node feature reads only its own end");
  assertEqual(AA.boundFaceRows(FACE_IDENTITY, "t", { edgeId: "nope", direction: null }, meshes), []);
  assertEqual(AA.BOUND_FACE_WORDS.none, "no face bound");
});

const ALERT_TOPOLOGY = {
  parts: [
    { id: "tan", name: "212956-005 pitch anti-rotation link assembly", drawing: "212956-005" },
    { id: "plate", name: "pitch plate", drawing: "215177-001" },
    { id: "bearing", name: "tangential-link bearing", drawing: null },
  ],
  nodes: [{ id: "a", parts: ["bearing"] }, { id: "b", parts: ["plate", "tan"] }],
  edges: [{ id: "tan_len", part: "tan", from: "a", to: "b" }],
};

check("a gap contributor's alert is the badge's {state, text} with its gap and the drawings " +
  "to read", () => {
  assertEqual(AA.edgePartIds(ALERT_TOPOLOGY, "tan_len"), ["tan", "bearing", "plate"]);
  const alerts = AA.contributorAlerts({ edge: "tan_len", gap: "No band is cited." }, ALERT_TOPOLOGY);
  assertEqual(alerts.length, 1);
  assertEqual(alerts[0].state, AA.CONTRIBUTOR_ALERT_STATE);
  assertEqual(alerts[0].text, "No band is cited. Drawings to read: " +
    "212956-005 pitch anti-rotation link assembly; 215177-001 pitch plate.");
  assertEqual(AA.contributorAlerts({ edge: "tan_len", gap: null }, ALERT_TOPOLOGY), []);
  assertNothingBanned(alerts[0].text, "a contributor alert");
});

check("the type chips: the tree's own row kinds, toggled one at a time, remembered, and " +
  "anything unreadable is nothing hidden", () => {
  assertEqual(AA.SWEEP_ROW_KINDS.filter((k) => !AA.SWEEP_ROW_KIND_WORDS[k]), []);
  assertEqual(AA.toggleRowKind([], "features"), ["features"]);
  assertEqual(AA.toggleRowKind(["contributors", "features"], "features"), ["contributors"]);
  let threw = false;
  try { AA.toggleRowKind([], "faces"); } catch (_) { threw = true; }
  assertEqual(threw, true, "a kind the tree does not have refuses");
  const store = { data: {}, getItem(k) { return this.data[k] === undefined ? null : this.data[k]; },
    setItem(k, v) { this.data[k] = v; } };
  assertEqual(AA.readHiddenRowKinds(store), []);
  AA.writeHiddenRowKinds(store, ["joints", "bogus", "bodies"]);
  assertEqual(AA.readHiddenRowKinds(store), ["bodies", "joints"]);
  store.data[AA.PREF_KEYS.sweepRowKinds] = "{not json";
  assertEqual(AA.readHiddenRowKinds(store), []);
  AA.SWEEP_ROW_KINDS.forEach((k) => assertNothingBanned(AA.SWEEP_ROW_KIND_WORDS[k], "chip " + k));
});

// --- an armed pick (handoff a_face_is_picked_the_way_cad_picks_it) -----------

check("an armed pick's parts are the end node's own, in the order it names them, else the " +
  "edge's -- the hub bore is picked on the hub, whichever edge it is bound through", () => {
  const topology = {
    nodes: [
      { id: "spindle", parts: ["hub"] },
      { id: "bore", parts: ["hub", "blade_root"] },
      { id: "seat" },
    ],
    edges: [
      { id: "offset", part: "hub", from: "spindle", to: "bore" },
      { id: "arm", part: "blade_root", from: "bore", to: "seat" },
    ],
  };
  assertEqual(AA.pickEndPartIds(topology, "offset", "to"), ["hub", "blade_root"]);
  assertEqual(AA.pickEndPartIds(topology, "arm", "from"), ["hub", "blade_root"],
    "bound through the blade root's edge, the bore is still the hub's first");
  assertEqual(AA.pickEndPartIds(topology, "offset", "from"), ["hub"]);
  assertEqual(AA.pickEndPartIds(topology, "arm", "to"), ["blade_root"], "a node naming no part: the edge's");
  assertEqual(AA.pickEndPartIds(topology, "nope", "to"), []);
});

check("an armed pick arms on a node's declared face part alone, ahead of its named parts", () => {
  const topology = {
    nodes: [
      { id: "slot", parts: ["gas_spring", "pitch_plate"], face: { part: "pitch_plate", surface: "cylindrical" } },
      { id: "other", parts: ["gas_spring", "pitch_plate"] },
    ],
    edges: [{ id: "e", part: "pitch_plate", from: "slot", to: "other" }],
  };
  assertEqual(AA.pickEndPartIds(topology, "e", "from"), ["pitch_plate"]);
  assertEqual(AA.pickEndPartIds(topology, "e", "to"), ["gas_spring", "pitch_plate"], "undeclared: unchanged");
});

check("one click while armed: empty space keeps the arm, another part is refused, the bound " +
  "face is not written twice, any other face binds and a re-pick supersedes", () => {
  const acts = AA.ARMED_CLICK_ACTIONS;
  const standing = [{ event_id: "e1", geometry_key: { source_step_sha256: "S", face_id: 4 } }];
  assertEqual(AA.planArmedClick(null, null, standing).action, acts[3]);
  assertEqual(AA.planArmedClick(null, { sha256: "T", faceId: 1 }, standing).action, acts[1]);
  assertEqual(AA.planArmedClick({ sha256: "S", faceId: 4 }, null, standing).action, acts[2]);
  const bind = AA.planArmedClick({ sha256: "S", faceId: 5 }, null, standing);
  assertEqual([bind.action, bind.supersedes], [acts[0], "e1"]);
  const fresh = AA.planArmedClick({ sha256: "S", faceId: 5 }, null, []);
  assertEqual([fresh.action, fresh.supersedes], [acts[0], null]);
  const two = standing.concat([{ event_id: "e2", geometry_key: { source_step_sha256: "S", face_id: 6 } }]);
  assertEqual(AA.planArmedClick({ sha256: "S", faceId: 5 }, null, two).supersedes, null,
    "two faces at one end: no single binding to replace");
  assertEqual(AA.endBindings({ bindings: [{ direction: "to" }, { direction: "from" }] }, "to"),
    [{ direction: "to" }]);
});

check("the pre-selection line names the face, its class in everyday words and the fitted " +
  "radius; the others toggle is remembered and anything unreadable is ghost", () => {
  assertEqual(AA.preselectWords(104, { surface: "spherical", radius: 5.1472 }),
    "face 104 · " + AA.SURFACE_WORDS.spherical + " · r " + AA.formatSweepNumber(5.1472, "mm") + " mm");
  assertEqual(AA.preselectWords(7, { surface: "planar" }), "face 7 · " + AA.SURFACE_WORDS.planar);
  assertEqual(AA.preselectWords(7, { surface: "other" }), "face 7");
  assertEqual(AA.preselectWords(7, null), "face 7");
  assertEqual(AA.armedWords("toast", { end: "bore", face: 3, part: "hub" }), "Bound bore to face 3 of hub");
  const store = { data: {}, getItem(k) { return this.data[k] === undefined ? null : this.data[k]; },
    setItem(k, v) { this.data[k] = v; } };
  assertEqual(AA.readArmOthers(store), AA.ARM_OTHERS_MODES[0]);
  AA.writeArmOthers(store, "hide");
  assertEqual(AA.readArmOthers(store), "hide");
  store.data[AA.PREF_KEYS.armOthers] = "translucent";
  assertEqual(AA.readArmOthers(store), "ghost");
  assertThrows(() => AA.writeArmOthers(store, "translucent"));
  const words = AA.ARMED_PICK_WORDS;
  [words.armed, words.notOn, words.sameFace, words.bound, words.toast, words.noPart, words.noPose,
    words.cancel, words.cancelTitle, words.pickTitle, words.back, words.othersTitle,
    words.others.ghost, words.others.hide].forEach((t) => assertNothingBanned(t, "armed pick words"));
  assertEqual(Object.keys(words.others).sort(), AA.ARM_OTHERS_MODES.slice().sort());
});

check("hover's and inspect part's grammar take what the rail sends and refuse the rest", () => {
  assertEqual(AA.parseHover("body", "blade"), { kind: "body", name: "blade" });
  assertEqual(AA.parseHover("part", "arm", "blade"), { kind: "part", name: "arm", subject: "blade" });
  assertEqual(AA.parseHover("part", "arm"), { kind: "part", name: "arm", subject: null });
  assertEqual(AA.parseHover("feature", "len", "to"), { kind: "feature", name: "len", direction: "to" });
  assertEqual(AA.parseHover("clear"), { kind: null });
  assertEqual(AA.parseInspect("part", "arm", "110", "blade"),
    { kind: "part", name: "arm", faceId: 110, subject: "blade" });
  assertEqual(AA.parseInspect("part", "arm", "7"), { kind: "part", name: "arm", faceId: 7, subject: null });
  let threw = 0;
  try { AA.parseHover("surface", "x"); } catch (_) { threw++; }
  try { AA.parseHover("body"); } catch (_) { threw++; }
  try { AA.parseHover("feature", "len", "up"); } catch (_) { threw++; }
  try { AA.parseInspect("part", "arm", "1.5"); } catch (_) { threw++; }
  try { AA.parseInspect("part", "arm"); } catch (_) { threw++; }
  assertEqual(threw, 5);
});

check("planStudyTrace over the mock fixture's own study matches its data end to end", () => {
  const topo = AA.FIXTURES.topologyProjection.topologies[0];
  const meshes = [{ sha256: AA.FIXTURES.demoSha, label: "demo", part_id: "demo_triangle" }];
  const plan = AA.planStudyTrace(topo, topo.studies[0],
    AA.FIXTURES.featureIdentityProjection, meshes, []);
  assertEqual(plan.ghosts, [AA.FIXTURES.demoSha]);
  assertEqual(plan.marks, [{ edgeId: "demo_edge_untraced", sha256: AA.FIXTURES.demoSha, faceId: 0 }]);
  assertEqual(plan.missingParts, ["no_such_part"]);
  assertEqual(plan.unboundEdges, ["demo_edge_traced", "demo_edge_no_owner"]);
});

// --- planPanelFilter: the left rail scoped to ONE element (handoff
// flyout_resize_annotator_filter_and_deselect, deliverable 2) ---------------
//
// Jeff: "it should also auto-filter the left side menu to just the features
// that are in the element (node or edge) it was entered from." The gap this
// closes is specific and was measurable: cmdTrace/cmdGoto already scoped the
// ELEMENT list to a study, and the PARTS panel was scoped by nothing at all.
const FILTER_TOPO = AA.FIXTURES.topologyProjection.topologies[0];
const FILTER_MESHES = [{ sha256: AA.FIXTURES.demoSha, label: "demo", part_id: "demo_triangle" }];

check("planPanelFilter on an edge keeps that one element and resolves its own part", () => {
  const plan = AA.planPanelFilter(FILTER_TOPO, "demo_edge_untraced", FILTER_MESHES, []);
  assertEqual(plan.kind, "edge");
  assertEqual(plan.target, "demo_edge_untraced");
  assertEqual(plan.edgeIds, ["demo_edge_untraced"]);
  assertEqual(plan.parts, [{ part: "demo_triangle", sha256: AA.FIXTURES.demoSha }]);
  assertEqual(plan.missingParts, []);
});

check("planPanelFilter reports a named part with no installed mesh rather than " +
  "silently showing every mesh again", () => {
  // The honest-absence posture the rest of this app takes: the rail says which
  // part has no 3D, and the parts panel is empty because it IS empty.
  const plan = AA.planPanelFilter(FILTER_TOPO, "demo_edge_no_owner", FILTER_MESHES, []);
  assertEqual(plan.kind, "edge");
  assertEqual(plan.parts, [{ part: "no_such_part", sha256: null }]);
  assertEqual(plan.missingParts, ["no_such_part"]);
});

check("planPanelFilter on a gap edge that names no part at all filters the " +
  "element list and leaves nothing to show in 3D", () => {
  const plan = AA.planPanelFilter(FILTER_TOPO, "demo_edge_traced", FILTER_MESHES, []);
  assertEqual(plan.kind, "edge");
  assertEqual(plan.edgeIds, ["demo_edge_traced"]);
  assertEqual(plan.parts, []);
  assertEqual(plan.missingParts, []);
});

// --- a pick that can show nothing changes nothing (handoff a_pick_on_an_element_
// that_names_no_part_leaves_the_scene_standing). app.js cannot boot in this
// sandbox, so the verb's decision is the pure planner it asks first; the
// state-level half (mode, loaded parts, filter untouched) is the browser spec.
check("planGotoRefusal: a gap edge with part null is refused, with the row's words " +
  "and both end nodes to link", () => {
  const refusal = AA.planGotoRefusal(FILTER_TOPO, "demo_edge_traced", FILTER_MESHES, []);
  assertEqual(refusal.kind, "no-part");
  assertEqual(refusal.text, AA.GOTO_REFUSAL_WORDS.noPart);
  const edge = FILTER_TOPO.edges.find((e) => e.id === "demo_edge_traced");
  assertEqual(refusal.nodeIds, [edge.from, edge.to].filter(Boolean));
  assertEqual(refusal.edgeId, "demo_edge_traced");
});

check("planGotoRefusal: a part with no installed mesh is refused, naming the part", () => {
  const refusal = AA.planGotoRefusal(FILTER_TOPO, "demo_edge_no_owner", FILTER_MESHES, []);
  assertEqual(refusal.kind, "no-mesh");
  assertEqual(refusal.missingParts, ["no_such_part"]);
  if (refusal.text.indexOf("no_such_part") === -1) {
    throw new Error("the refusal does not name the part: " + refusal.text);
  }
});

check("planGotoRefusal: an edge with an installed mesh, a node, no edge and an " +
  "unknown edge are never refused", () => {
  assertEqual(AA.planGotoRefusal(FILTER_TOPO, "demo_edge_untraced", FILTER_MESHES, []), null);
  assertEqual(AA.planGotoRefusal(FILTER_TOPO, null, FILTER_MESHES, []), null);
  assertEqual(AA.planGotoRefusal(FILTER_TOPO, "no_such_edge", FILTER_MESHES, []), null);
  const withNodes = JSON.parse(JSON.stringify(FILTER_TOPO));
  withNodes.nodes = [{ id: "b", name: "interface b", parts: ["demo_triangle"] }];
  assertEqual(AA.planGotoRefusal(withNodes, "b", FILTER_MESHES, []), null);
});

check("planSweepReturn keeps the run, the study and the SAME opened-by-sweep set, " +
  "as a copy", () => {
  const sweep = { artifact: { runId: "run-1" }, study: { id: "study-1" },
    openedBySweep: ["aaaa", "bbbb"] };
  const back = AA.planSweepReturn(sweep);
  assertEqual(back, { runId: "run-1", studyId: "study-1", parts: ["aaaa", "bbbb"] });
  sweep.openedBySweep.push("cccc");
  assertEqual(back.parts, ["aaaa", "bbbb"]);
  assertEqual(AA.planSweepReturn(null), null);
  assertEqual(AA.planSweepReturn({ artifact: { runId: "r" }, openedBySweep: [] }),
    { runId: "r", studyId: null, parts: [] });
});

check("planPanelFilter on a NODE keeps every element touching it -- a node is " +
  "an element of a topology too", () => {
  const withNodes = JSON.parse(JSON.stringify(FILTER_TOPO));
  withNodes.nodes = [{ id: "b", name: "interface b", parts: ["demo_triangle"] }];
  const plan = AA.planPanelFilter(withNodes, "b", FILTER_MESHES, []);
  assertEqual(plan.kind, "node");
  // "b" is the `to` of the traced edge and the `from` of the untraced one.
  assertEqual(plan.edgeIds, ["demo_edge_traced", "demo_edge_untraced"]);
  assertEqual(plan.parts, [{ part: "demo_triangle", sha256: AA.FIXTURES.demoSha }]);
});

check("planPanelFilter on a topology with NO node table at all still filters " +
  "by edge -- a node id simply matches nothing", () => {
  // This was carried by the fixture itself until 2026-09-21, when it gained a
  // node table (handoff annotate_face_suggestions: the suggestion rules ask an
  // interface for its name). An assertion that rode on a fixture's shape is an
  // assertion that disappears the day the fixture grows, so it is written out.
  const bare = JSON.parse(JSON.stringify(FILTER_TOPO));
  delete bare.nodes;
  assertEqual(AA.planPanelFilter(bare, "demo_edge_untraced", FILTER_MESHES, []).kind,
    "edge", "an edge stopped resolving without a node table");
  assertEqual(AA.planPanelFilter(bare, "b", FILTER_MESHES, []).kind, null,
    "a node id resolved against a topology that has no nodes");
});

check("planPanelFilter on an id nothing in the topology carries reports kind " +
  "null -- the caller decides how loudly to say so", () => {
  const plan = AA.planPanelFilter(FILTER_TOPO, "not_a_thing", FILTER_MESHES, []);
  assertEqual(plan.kind, null);
  assertEqual(plan.edgeIds, []);
  assertEqual(plan.parts, []);
});

check("planPanelFilter resolves a part through the alias table, the same way " +
  "every other part lookup in this app does", () => {
  const aliased = JSON.parse(JSON.stringify(FILTER_TOPO));
  aliased.edges[1].part = "topology_side_name";
  const plan = AA.planPanelFilter(aliased, "demo_edge_untraced", FILTER_MESHES,
    [{ topology_part: "topology_side_name", mesh_part_id: "demo_triangle" }]);
  assertEqual(plan.parts, [{ part: "topology_side_name", sha256: AA.FIXTURES.demoSha }]);
});

// --- planPickToggle: a face can be DESELECTED (deliverable 3) ---------------
//
// Jeff: "I accidentally clicked a face … but there's no way to deselect a
// surface." Three surfaces, one decision -- a click into empty space and a
// click back onto the already-picked face both clear. Pure so it can be
// checked with no WebGL at all (see this file's header on why real click
// automation is not run on this machine).
const PICK_A = { sha256: "a".repeat(64), faceId: 3, record: {} };
const PICK_B = { sha256: "a".repeat(64), faceId: 4, record: {} };
const PICK_C = { sha256: "b".repeat(64), faceId: 3, record: {} };

check("planPickToggle: a click into empty space clears the pick", () => {
  assertEqual(AA.planPickToggle(PICK_A, null), { action: "clear", pick: null });
  // ...and clearing when nothing is picked is still a clear, not an error:
  // this is the undo of a mis-click.
  assertEqual(AA.planPickToggle(null, null), { action: "clear", pick: null });
});

check("planPickToggle: re-clicking the SAME face toggles it off", () => {
  assertEqual(AA.planPickToggle(PICK_A, { sha256: PICK_A.sha256, faceId: PICK_A.faceId }),
    { action: "clear", pick: null });
});

check("planPickToggle: another face on the same part, and the same face id on " +
  "another part, both SELECT -- the toggle is per (part, face), not per id", () => {
  assertEqual(AA.planPickToggle(PICK_A, PICK_B).action, "select");
  assertEqual(AA.planPickToggle(PICK_A, PICK_C).action, "select");
  assertEqual(AA.planPickToggle(null, PICK_A), { action: "select", pick: PICK_A });
});

// --- a pick is a click, not a press ----------------------------------------
//
// Jeff, 2026-10-21: "as soon as I went to rotate the view it deselected it."
// The scene raycasts on RELEASE, and only when AA.planPointerRelease says the
// pointer did not travel; the toggle above is unchanged.
check("planPointerRelease: a release where the press was picks, one just under " +
  "the slop picks, one at or over it is a drag, and a release with no press is " +
  "nothing", () => {
  const slop = AA.PICK_CLICK_SLOP_PX;
  if (!(typeof slop === "number" && slop > 0 && slop <= 8)) {
    throw new Error("PICK_CLICK_SLOP_PX is not a small positive pixel count: " + slop);
  }
  const down = { x: 100, y: 200 };
  assertEqual(AA.planPointerRelease({ down, up: { x: 100, y: 200, inside: true }, slopPx: slop }),
    { x: 100, y: 200 });
  assertEqual(AA.planPointerRelease({ down, up: { x: 100 + slop - 0.5, y: 200, inside: true } }),
    { x: 100 + slop - 0.5, y: 200 }, "a release just under the slop did not pick");
  assertEqual(AA.planPointerRelease({ down, up: { x: 100 + slop, y: 200, inside: true } }),
    null, "a release AT the slop picked -- the smallest orbit would clear the pick");
  // Diagonal: the distance is Euclidean, not per-axis.
  assertEqual(AA.planPointerRelease({ down, up: { x: 100 + slop * 0.8, y: 200 + slop * 0.8,
    inside: true } }), null, "a diagonal drag over the slop picked");
  assertEqual(AA.planPointerRelease({ down, up: { x: 100 + 40, y: 200 - 300, inside: true } }),
    null, "a long drag picked");
  assertEqual(AA.planPointerRelease({ down: null, up: { x: 100, y: 200, inside: true } }),
    null, "a release with no recorded press picked");
  assertEqual(AA.planPointerRelease({ down, up: { x: 100, y: 200, inside: false } }),
    null, "a release off the canvas picked");
});

check("DESELECT_TARGETS is a closed set whose FIRST value is the default the " +
  "UI's own paths use", () => {
  assertEqual(AA.DESELECT_TARGETS, ["face", "element", "all"]);
  // "face" first is load-bearing: cmdDeselect defaults to DESELECT_TARGETS[0],
  // and defaulting to "all" would take the bind form down with a mis-click.
  assertEqual(AA.DESELECT_TARGETS[0], "face");
});

// --- one alert badge per row (deliverable 5) --------------------------------
//
// Jeff: "roll all the alert badges into one single alert badge (something like
// a triangle ! icon). Mouse over the icon has a popup that lists out the
// actual alerts." The row keeps the COLOUR (a class per state, style.css);
// the words move into this table and out of the badge's text, where they used
// to be the raw schema value.
check("every binding state except the quiet ones (`bound`, `proposed`) has an " +
  "alert sentence, and the quiet ones deliberately have none", () => {
  const states = Object.keys(AA.BINDING_STATES).map((k) => AA.BINDING_STATES[k]);
  const alerted = Object.keys(AA.BINDING_STATE_ALERTS).sort();
  const expected = states.filter((s) => AA.QUIET_BINDING_STATES.indexOf(s) === -1).sort();
  assertEqual(AA.QUIET_BINDING_STATES.slice().sort(), ["bound", "proposed"]);
  // The pairing, so a state added to AA.BINDING_STATES without a decision
  // about whether it is an alert fails HERE rather than rendering a silent row.
  assertEqual(alerted, expected);
  if (AA.BINDING_STATE_ALERTS[AA.BINDING_STATES.BOUND] !== undefined) {
    throw new Error("`bound` must carry no alert -- a row with nothing wrong shows NOTHING");
  }
});

check("the alert sentences are everyday words -- no schema value, no " +
  "underscored identifier, on a surface a reader reads", () => {
  // This is the defect the consolidation actually fixed: the badge used to
  // print `needs_re_confirmation` on the row.
  for (const [state, text] of Object.entries(AA.BINDING_STATE_ALERTS)) {
    if (text.indexOf(state) !== -1) {
      throw new Error(`the alert for ${state} prints the state VALUE: ${text}`);
    }
    if (/[a-z]_[a-z]/.test(text)) {
      throw new Error(`the alert for ${state} carries an underscored identifier: ${text}`);
    }
    if (text.length < 20) {
      throw new Error(`the alert for ${state} is too short to be a sentence: ${text}`);
    }
  }
});

check("elementAlerts returns a LIST -- none for a bound row, one per alerting " +
  "state -- because the badge showing it is one badge either way", () => {
  assertEqual(AA.elementAlerts(AA.BINDING_STATES.BOUND), []);
  assertEqual(AA.elementAlerts(AA.BINDING_STATES.UNBOUND), [{
    state: "unbound", text: AA.BINDING_STATE_ALERTS.unbound,
  }]);
  assertEqual(AA.elementAlerts(AA.BINDING_STATES.NEEDS_RECONFIRMATION), [{
    state: "needs_re_confirmation",
    text: AA.BINDING_STATE_ALERTS.needs_re_confirmation,
  }]);
  // A state this app has never heard of gets no alert rather than an invented
  // one -- the same posture elementBindingState takes toward an absent record.
  assertEqual(AA.elementAlerts("something_else"), []);
  assertEqual(AA.elementAlerts(undefined), []);
});

check("the three fixture edges are three different binding states -- two that " +
  "alert and one that is silent", () => {
  // Anti-vacuity for the rail: the mock topology is what ?mock=1 renders and
  // what the browser tier screenshots, so it has to actually contain a bound
  // row (no badge), an unbound one and an owner-not-in-set one.
  //
  // NOT "every branch", which is what this check claimed until review:
  // AA.BINDING_STATE_ALERTS has THREE alerting states and the fixture reaches
  // two. `needs_re_confirmation` needs a staleness map, which no fixture
  // carries, so it is covered by elementAlerts' own unit check above and not
  // here. (Same class as this branch's own "a check whose claim was wider than
  // the node it read".)
  const states = FILTER_TOPO.studies[0].selection.map((edgeId) => {
    const record = AA.findBindingRecord(AA.FIXTURES.featureIdentityProjection,
      AA.topologyEdgeKey(FILTER_TOPO.id, edgeId));
    return AA.elementBindingState(record);
  });
  assertEqual(states, ["unbound", "bound", "owner_not_in_set"]);
  const badged = states.filter((st) => AA.elementAlerts(st).length > 0);
  assertEqual(badged, ["unbound", "owner_not_in_set"]);
});

// This check was `ALERT_ICON is one glyph and is not a word` from 2026-09-16
// until 2026-09-22 -- a real guard, written against a CHARACTER
// (`AA.ALERT_ICON = "\u26A0"`, set on `badge.textContent`). The character is
// gone (ISSUE_20260922_the_alert_glyph_is_still_a_character_on_two_rails) and
// the guard is not: what it was protecting is that the badge carries no text to
// read, which is the whole point of the popup, and that claim is now a claim
// about a drawn icon. So it is REWRITTEN to the shape the viewer's own mark is
// pinned by -- a single path, sized in pixels -- rather than dropped with the
// thing it was phrased against.
//
// Geometry only, no node: this runner has no DOM (see the header), so what is
// asserted here is the definition. That the rendered badge really contains one
// sized `<path>` and no character is asserted where a layout engine can see it:
// scripts/run_viewer_browser_tests.mjs, over the live rail.
check("the rail's alert mark is DRAWN, not typed -- one path, sized in " +
  "pixels, and the viewer's definition rather than a second copy of it", () => {
  // ONE definition, asserted by DELEGATION rather than by identity: AA's entry
  // point is a wrapper (it turns a missing sibling file into a sentence naming
  // the file, the way AA.chooseTransport does), so what has to be true is that
  // every call lands on the viewer's function and nothing of the mark is
  // written down on this side.
  const real = VA.warningIcon;
  try {
    VA.warningIcon = function (className) { return { delegated: className }; };
    assertEqual(AA.warningIcon("alertbadge__mark"),
      { delegated: "alertbadge__mark" },
      "AA.warningIcon must call the shared mark, not draw its own");
    // ...and when the sibling file did not load, the failure says which file.
    delete VA.warningIcon;
    let message = "";
    try { AA.warningIcon(); } catch (err) { message = err.message; }
    if (!/warning_icon\.js/.test(message)) {
      throw new Error("expected the missing-sibling error to name the file, " +
        "got " + JSON.stringify(message));
    }
  } finally {
    VA.warningIcon = real;
  }
  for (const key of ["ALERT_ICON", "WARNING_ICON_PATH", "WARNING_ICON_PX"]) {
    if (key in AA) {
      throw new Error("a second definition of the mark on this side: AA." +
        key + " = " + JSON.stringify(AA[key]));
    }
  }
  // A PIXEL size, and a number rather than a CSS length, because the point of
  // drawing the mark is that its size is not a step on the type scale
  // (tests/test_app_type_scale.py owns those, and owns the ban on a bare px
  // font-size that this deliberately is not one of).
  if (typeof VA.WARNING_ICON_PX !== "number" || VA.WARNING_ICON_PX < 14) {
    throw new Error("expected a pixel size legible at row height, got " +
      JSON.stringify(VA.WARNING_ICON_PX));
  }
  // SVG path data and nothing else: a `d` starting at a moveto, built only out
  // of path commands and numbers. A character would fail on the first test and
  // a word on the second.
  if (!/^M[\d.\-]/.test(VA.WARNING_ICON_PATH)) {
    throw new Error("expected path data starting at a moveto, got " +
      JSON.stringify(VA.WARNING_ICON_PATH));
  }
  if (/[^MmLlHhVvCcSsQqTtAaZz0-9.,\s-]/.test(VA.WARNING_ICON_PATH)) {
    throw new Error("the mark must be path data, not text: " +
      JSON.stringify(VA.WARNING_ICON_PATH));
  }
});

// --- scope-level entry: a whole study, or a whole topology ------------------
//
// (handoff annotate_hint_bar_and_context_autofilter, deliverable 4. Jeff:
// "when an entire study or topology is selected, there should be a way to
// enter the 3d view, pre-filtered to just the parts included in that
// study/topology".) The difference between the two scopes is which edges are
// in scope and NOTHING else, which is what `scopeSelection` is for -- so the
// trace and the panel filter both read it and cannot disagree about what
// "topology scope" means.
check("scopeSelection: a study is its own lassoed selection; no study is every " +
  "edge in the topology", () => {
  assertEqual(AA.scopeSelection(TRACE_TOPO, { selection: ["e_gap", "e_solid"] }),
    ["e_gap", "e_solid"]);
  assertEqual(AA.scopeSelection(TRACE_TOPO, null),
    ["e_solid", "e_alias", "e_missing", "e_gap", "e_dup"]);
  // A study with no selection is an EMPTY scope, not the whole topology: it
  // says "these elements", and it named none.
  assertEqual(AA.scopeSelection(TRACE_TOPO, { selection: [] }), []);
});

check("planStudyTrace with no study traces the WHOLE topology -- the same " +
  "ghosts and marks, over every edge", () => {
  const plan = AA.planStudyTrace(TRACE_TOPO, null, TRACE_IDENTITY, MESHES, ALIASES);
  assertEqual(plan.parts, [
    { part: "part_a", sha256: "aaaa" },
    { part: "topology_name_for_part_a", sha256: "aaaa" },
    { part: "no_such_part", sha256: null },
  ]);
  assertEqual(plan.marks, [{ edgeId: "e_solid", sha256: "bbbb", faceId: 4 }]);
  assertEqual(plan.unresolvedMarks, [{ edgeId: "e_missing", sha256: "f".repeat(64) }]);
});

check("planScopeFilter returns the SAME shape planPanelFilter does, so the " +
  "rail's two renderers and its scope bar need no second kind of scope", () => {
  const study = { id: "s1", title: "A study", selection: ["e_solid", "e_missing"] };
  const plan = AA.planScopeFilter(TRACE_TOPO, study, MESHES, ALIASES);
  assertEqual(plan.kind, "study");
  assertEqual(plan.target, "s1");
  assertEqual(plan.name, "A study");
  assertEqual(plan.edgeIds, ["e_solid", "e_missing"]);
  assertEqual(plan.parts, [
    { part: "part_a", sha256: "aaaa" },
    { part: "no_such_part", sha256: null },
  ]);
  assertEqual(plan.missingParts, ["no_such_part"]);
  // Every key planPanelFilter's plan carries, so a renderer reading one can
  // read the other -- `name` is the one field only a scope has.
  const element = AA.planPanelFilter(FILTER_TOPO, "demo_edge_untraced", FILTER_MESHES, []);
  const missing = Object.keys(element).filter((k) => !(k in plan));
  if (missing.length) {
    throw new Error("a scope plan is missing planPanelFilter's " +
      JSON.stringify(missing) + " -- the rail's renderers read both");
  }
});

check("planScopeFilter with no study scopes the whole topology, naming it", () => {
  const topology = { id: "t1", title: "A mechanism", edges: TRACE_TOPO.edges };
  const plan = AA.planScopeFilter(topology, null, MESHES, ALIASES);
  assertEqual(plan.kind, "topology");
  assertEqual(plan.target, "t1");
  assertEqual(plan.name, "A mechanism");
  assertEqual(plan.edgeIds, ["e_solid", "e_alias", "e_missing", "e_gap", "e_dup"]);
  // Each part once, in first-mention order, even though two edges name part_a.
  assertEqual(plan.parts.map((p) => p.part),
    ["part_a", "topology_name_for_part_a", "no_such_part"]);
});

// --- on/off, one vocabulary ------------------------------------------------
check("parseOnOff takes exactly the two words in AA.ON_OFF and nothing else", () => {
  assertEqual(AA.ON_OFF, ["on", "off"]);
  assertEqual(AA.parseOnOff("on"), true);
  assertEqual(AA.parseOnOff("off"), false);
  // The near-misses that would otherwise become a second, undocumented
  // vocabulary the moment one of them was accepted.
  ["1", "0", "true", "false", "yes", "", undefined].forEach((bad) => {
    assertThrows(() => AA.parseOnOff(bad),
      "expected parseOnOff to refuse " + JSON.stringify(bad));
  });
  assertEqual(AA.onOff(true), "on");
  assertEqual(AA.onOff(false), "off");
});

// --- the auto-filter switches (deliverable 3) ------------------------------
check("AUTO_STEPS names the three steps Jeff asked for, in everyday words " +
  "with no algorithm name on a checkbox", () => {
  assertEqual(AA.AUTO_STEP_KEYS, ["topology", "study", "part"]);
  if (AA.AUTO_STEPS.length !== AA.AUTO_STEP_KEYS.length) {
    throw new Error("AUTO_STEPS and AUTO_STEP_KEYS have drifted");
  }
  AA.AUTO_STEPS.forEach((step) => {
    assertNothingBanned(step.label, `AA.AUTO_STEPS.${step.key}.label`);
    assertNothingBanned(step.hint, `AA.AUTO_STEPS.${step.key}.hint`);
    if (/[a-z]_[a-z]/.test(step.label) || /filter|algorithm/i.test(step.label)) {
      throw new Error(`the ${step.key} checkbox's label is not everyday words: ${step.label}`);
    }
    if (step.hint.length < 20) {
      throw new Error(`the ${step.key} checkbox's hint is too short to be a sentence`);
    }
  });
});

check("normalizeAutoSteps: everything on by default, an unknown key dropped, " +
  "a non-boolean read as 'not set' rather than as off", () => {
  assertEqual(AA.normalizeAutoSteps(null), { topology: true, study: true, part: true });
  assertEqual(AA.normalizeAutoSteps({ study: false }),
    { topology: true, study: false, part: true });
  assertEqual(AA.normalizeAutoSteps({ nonsense: false, part: "no" }),
    { topology: true, study: true, part: true });
});

check("planArrival: every step on is the behaviour this app had before the " +
  "checkboxes existed", () => {
  assertEqual(AA.planArrival({
    auto: AA.defaultAutoSteps(), currentTopologyId: "other", topologyId: "t1",
  }), {
    applies: true, keptTopologyId: null,
    selectTopology: true, selectStudy: true, scopeParts: true,
  });
});

check("planArrival: each switch turns off its own step and disturbs no other", () => {
  const base = { currentTopologyId: "t1", topologyId: "t1" };
  const off = (key) => {
    const auto = AA.defaultAutoSteps();
    auto[key] = false;
    return AA.planArrival(Object.assign({ auto }, base));
  };
  assertEqual(off("study"), {
    applies: true, keptTopologyId: null,
    selectTopology: true, selectStudy: false, scopeParts: true,
  });
  assertEqual(off("part"), {
    applies: true, keptTopologyId: null,
    selectTopology: true, selectStudy: true, scopeParts: false,
  });
  // Topology off, same topology already open: there is nothing to select, and
  // everything below still applies.
  assertEqual(off("topology"), {
    applies: true, keptTopologyId: null,
    selectTopology: false, selectStudy: true, scopeParts: true,
  });
});

check("planArrival: topology off with a DIFFERENT topology open keeps the " +
  "reader's own pick -- and says so rather than half-applying", () => {
  const auto = AA.defaultAutoSteps();
  auto.topology = false;
  const plan = AA.planArrival({ auto, currentTopologyId: "other", topologyId: "t1" });
  assertEqual(plan.applies, false);
  assertEqual(plan.keptTopologyId, "other");
  // Nothing below it runs: a study id and an edge id from t1 name nothing in
  // `other`, so a partial application would be an error, not a courtesy.
  assertEqual(plan.selectStudy, false);
  assertEqual(plan.scopeParts, false);
});

check("planArrival: topology off with NOTHING open still selects -- there is " +
  "no reader's pick to keep", () => {
  const auto = AA.defaultAutoSteps();
  auto.topology = false;
  const plan = AA.planArrival({ auto, currentTopologyId: null, topologyId: "t1" });
  assertEqual(plan.applies, true);
  assertEqual(plan.selectTopology, true);
});

// --- the URL params as a command list (deliverable 2) ----------------------
check("planEntryCommands: a plain element link is goto, with the empty " +
  "positional args the tokenizer would have produced", () => {
  assertEqual(AA.planEntryCommands({ topology: "t1", edge: "e1", study: "s1" }),
    [["goto", "t1", "e1", "s1"]]);
  assertEqual(AA.planEntryCommands({ topology: "t1" }), [["goto", "t1", "", ""]]);
});

check("planEntryCommands: an explicit isolate= runs AFTER goto, so a named " +
  "part beats the one the element derived", () => {
  assertEqual(AA.planEntryCommands({ topology: "t1", edge: "e1", isolate: "part_a, part_b" }),
    [["goto", "t1", "e1", ""], ["isolate", "part_a", "part_b"]]);
  // An isolate with nothing in it is not a command at all.
  assertEqual(AA.planEntryCommands({ topology: "t1", isolate: " , " }),
    [["goto", "t1", "", ""]]);
});

check("planEntryCommands: trace owns the whole scene -- it drops edge and " +
  "isolate rather than half-undoing itself", () => {
  assertEqual(AA.planEntryCommands({ trace: true, topology: "t1", study: "s1",
    edge: "e1", isolate: "part_a" }), [["trace", "t1", "s1"]]);
  // ...and trace with no study is the topology-scope entry (deliverable 4).
  assertEqual(AA.planEntryCommands({ trace: true, topology: "t1" }),
    [["trace", "t1", ""]]);
});

check("planEntryCommands: no params at all is no commands -- an app opened " +
  "cold runs nothing", () => {
  assertEqual(AA.planEntryCommands({}), []);
  assertEqual(AA.planEntryCommands(null), []);
  // trace=1 with no topology names no scope, so there is nothing to trace.
  assertEqual(AA.planEntryCommands({ trace: true }), []);
  // ...and an isolate on its own still works, as it always has.
  assertEqual(AA.planEntryCommands({ isolate: "part_a" }), [["isolate", "part_a"]]);
});

// --- the one-line task instruction (deliverable 2) -------------------------
//
// Jeff: "user can just be given simple instructions (ie select the two faces
// that define the bushing length…)". Singular/plural comes from what the
// binding still needs, which is what `bindingDirectionsNeeded` reads off the
// record -- never from a guess about the element's kind.
check("bindingDirectionsNeeded: nothing bound needs both directions; one " +
  "bound leaves the other", () => {
  assertEqual(AA.bindingDirectionsNeeded(null), ["from", "to"]);
  assertEqual(AA.bindingDirectionsNeeded({ bindings: [] }), ["from", "to"]);
  assertEqual(AA.bindingDirectionsNeeded({ bindings: [{ direction: "from" }] }), ["to"]);
  assertEqual(AA.bindingDirectionsNeeded({
    bindings: [{ direction: "from" }, { direction: "to" }],
  }), []);
  // Two faces recorded for the SAME direction still leave the other open.
  assertEqual(AA.bindingDirectionsNeeded({
    bindings: [{ direction: "to" }, { direction: "to" }],
  }), ["from"]);
});

// The two ends of the fixture element, by the names the form shows.
const END_NAMES = { from: "bushing face against the plate", to: "plate far face" };

check("edgeEndNames: each end is its interface node's own name, keyed by the " +
  "stored word", () => {
  const topo = { nodes: [{ id: "a", name: "seat face" }, { id: "b" }],
    edges: [{ id: "e", from: "a", to: "b" }] };
  assertEqual(AA.edgeEndNames(topo, topo.edges[0]), { from: "seat face", to: "b" });
  assertEqual(AA.edgeEndNames(topo, null), {});
});

// --- remembered settings ----------------------------------------------------
//
// Both persist, the viewer's own remembered-pane-width shape: `store`
// injected so both directions are checkable with no browser, every access
// wrapped, and an unreadable value read as "not set" rather than as off.
function memoryStore(initial) {
  const data = Object.assign({}, initial);
  return {
    data,
    getItem: (k) => (k in data ? data[k] : null),
    setItem: (k, v) => { data[k] = String(v); },
  };
}

function throwingStore() {
  return {
    getItem: () => { throw new Error("storage is disabled"); },
    setItem: () => { throw new Error("storage is disabled"); },
  };
}

check("the auto-filter settings round-trip through a store", () => {
  const store = memoryStore();
  AA.writeStoredAutoSteps(store, { topology: true, study: false, part: true });
  assertEqual(AA.readStoredAutoSteps(store),
    { topology: true, study: false, part: true });
  assertEqual(store.data[AA.PREF_KEYS.autoSteps] !== undefined, true);
});

check("an unreadable or absent settings value is 'not set', never a step " +
  "silently turned off", () => {
  assertEqual(AA.readStoredAutoSteps(null), AA.defaultAutoSteps());
  assertEqual(AA.readStoredAutoSteps(memoryStore()), AA.defaultAutoSteps());
  assertEqual(AA.readStoredAutoSteps(memoryStore({
    [AA.PREF_KEYS.autoSteps]: "{not json",
  })), AA.defaultAutoSteps());
  // A browser that throws on the very access still boots with the defaults --
  // a preference is never worth a crash.
  assertEqual(AA.readStoredAutoSteps(throwingStore()), AA.defaultAutoSteps());
  AA.writeStoredAutoSteps(throwingStore(), AA.defaultAutoSteps()); // must not throw
});

check("transparency round-trips, defaults to on, and survives a store that " +
  "throws", () => {
  assertEqual(AA.DEFAULT_TRANSPARENT_PARTS, true);
  const store = memoryStore();
  assertEqual(AA.readStoredTransparency(store), true);
  AA.writeStoredTransparency(store, false);
  assertEqual(store.data[AA.PREF_KEYS.transparentParts], "off");
  assertEqual(AA.readStoredTransparency(store), false);
  AA.writeStoredTransparency(store, true);
  assertEqual(AA.readStoredTransparency(store), true);
  assertEqual(AA.readStoredTransparency(throwingStore()), AA.DEFAULT_TRANSPARENT_PARTS);
  assertEqual(AA.readStoredTransparency(memoryStore({
    [AA.PREF_KEYS.transparentParts]: "maybe",
  })), AA.DEFAULT_TRANSPARENT_PARTS);
  AA.writeStoredTransparency(throwingStore(), true); // must not throw
});

check("the two preference keys are distinct and namespaced to this app", () => {
  const keys = Object.keys(AA.PREF_KEYS).map((k) => AA.PREF_KEYS[k]);
  if (new Set(keys).size !== keys.length) {
    throw new Error("two settings share a storage key: " + JSON.stringify(keys));
  }
  keys.forEach((key) => {
    if (key.indexOf("tolstack.annotate.") !== 0) {
      throw new Error("a settings key is not namespaced to this app: " + key);
    }
  });
});

// --- the markup the top bar and the auto-filter menu need -------------------
//
// app.js writes both of them, and app.js cannot be booted in this sandbox (ES
// module, `document`, WebGL -- see the verb-table checks above for the same
// constraint). What IS readable is that the nodes it writes into exist and
// that the old three-column layout is really gone, which is the deliverable.
check("the detail/hint pane is a BAR above the canvas, not a column beside " +
  "it -- the deliverable, read off the markup and the stylesheet", () => {
  const css = fs.readFileSync(path.join(here, "style.css"), "utf8");
  const grid = /\.an\s*\{[^}]*grid-template-columns:\s*([^;]+);/.exec(css);
  if (!grid) throw new Error("`.an`'s grid-template-columns is gone -- the extractor moved");
  // `var(--rail-w, 260px)` is ONE column (the resizable rail's width).
  const columns = grid[1].replace(/var\([^)]*\)/g, "RAIL").trim().split(/\s+/);
  if (columns.length !== 2) {
    throw new Error("the workspace still has " + columns.length + " columns (" +
      grid[1].trim() + ") -- the hint pane was a third column eating the canvas");
  }
  // ...and #detail really is inside the scene column now, above the stage.
  const detail = ANNOTATE_HTML.indexOf('id="detail"');
  const scene = ANNOTATE_HTML.indexOf('class="an__scene"');
  const stage = ANNOTATE_HTML.indexOf('class="an__stage"');
  if (scene === -1 || stage === -1 || detail === -1) {
    throw new Error("the scene column, the stage or #detail is missing from the markup");
  }
  if (!(scene < detail && detail < stage)) {
    throw new Error("#detail is no longer the bar at the top of the scene column");
  }
});

// --- face classification (face_geometry.js) ---------------------------------
//
// Synthetic meshes, built to be exactly the surfaces whose names the classes
// wear -- a plane, a full cylinder, a cone, a spherical patch, a narrow arc.
// The [real] tier at the foot of this file is what measures the classifier
// against actual tessellated parts; these are what say what it MEANS, so a
// threshold change that starts calling a cone a cylinder fails here with the
// shape named rather than as a hit-rate drop nobody can localise.

// One mesh out of per-face vertex lists and LOCAL triangle indices. Lays the
// faces out in face_id order with each face's vertices in one contiguous run,
// which is the tessellation contract AA.faceVertexRanges and the classifier
// both depend on -- so a builder that broke it would be testing nothing.
function buildMesh(faces) {
  const positions = [];
  const indices = [];
  const faceIds = [];
  const manifestFaces = [];
  let offset = 0;
  faces.forEach((face, faceId) => {
    face.verts.forEach((v) => positions.push(v[0], v[1], v[2]));
    let area = 0;
    face.tris.forEach((t) => {
      indices.push(offset + t[0], offset + t[1], offset + t[2]);
      faceIds.push(faceId);
      const a = face.verts[t[0]], b = face.verts[t[1]], c = face.verts[t[2]];
      const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
      const e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
      const x = e1[1] * e2[2] - e1[2] * e2[1];
      const y = e1[2] * e2[0] - e1[0] * e2[2];
      const z = e1[0] * e2[1] - e1[1] * e2[0];
      area += Math.sqrt(x * x + y * y + z * z) / 2;
    });
    manifestFaces.push({
      face_id: faceId, solid_id: 0, n_vertices: face.verts.length,
      n_triangles: face.tris.length, area_native2: area,
    });
    offset += face.verts.length;
  });
  return {
    manifestFaces,
    positions: new Float32Array(positions),
    indices: new Uint32Array(indices),
    faceIds: new Uint32Array(faceIds),
  };
}

function classify(faces) {
  const mesh = buildMesh(faces);
  return AA.classifyPartFaces(mesh.manifestFaces, mesh.positions, mesh.indices, mesh.faceIds);
}

// A flat n-by-n grid at height `z`, normal +Z. More than two triangles on
// purpose: a two-triangle plane passes a normal-spread test trivially.
function planeFace(z, half, n) {
  const verts = [];
  for (let i = 0; i <= n; i++) {
    for (let j = 0; j <= n; j++) {
      verts.push([-half + (2 * half * i) / n, -half + (2 * half * j) / n, z]);
    }
  }
  const tris = [];
  const at = (i, j) => i * (n + 1) + j;
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      tris.push([at(i, j), at(i + 1, j), at(i + 1, j + 1)]);
      tris.push([at(i, j), at(i + 1, j + 1), at(i, j + 1)]);
    }
  }
  return { verts, tris };
}

// A surface of revolution about +Z, as the quad grid OCC itself lays down:
// `radiusAt(t)` is the radius at parameter t in [0, 1] up the height, so a
// constant returns a cylinder and a ramp returns a cone. `arcDeg` is how much
// of the turn the face covers, `cx`/`cy` where its axis stands.
function revolvedFace(radiusAt, height, arcDeg, segments, cx, cy, z0) {
  const verts = [];
  const span = (arcDeg * Math.PI) / 180;
  for (let i = 0; i <= segments; i++) {
    const theta = (span * i) / segments;
    for (let k = 0; k < 2; k++) {
      const r = radiusAt(k);
      verts.push([(cx || 0) + r * Math.cos(theta), (cy || 0) + r * Math.sin(theta),
        (z0 || 0) + k * height]);
    }
  }
  const tris = [];
  for (let i = 0; i < segments; i++) {
    const a = i * 2, b = i * 2 + 1, c = (i + 1) * 2, d = (i + 1) * 2 + 1;
    tris.push([a, c, d]);
    tris.push([a, d, b]);
  }
  return { verts, tris };
}

const CYL = (radius, height, arcDeg, segments, cx, cy, z0) =>
  revolvedFace(() => radius, height, arcDeg, segments, cx, cy, z0);

// A latitude/longitude patch of a sphere: normals that span all three axes,
// which is the "other" case with no plane and no axis in it.
function spherePatch(radius, segments) {
  const verts = [];
  for (let i = 0; i <= segments; i++) {
    const phi = (Math.PI / 3) * (i / segments) + Math.PI / 6;
    for (let j = 0; j <= segments; j++) {
      const theta = (Math.PI / 2) * (j / segments);
      verts.push([
        radius * Math.sin(phi) * Math.cos(theta),
        radius * Math.sin(phi) * Math.sin(theta),
        radius * Math.cos(phi),
      ]);
    }
  }
  const tris = [];
  const at = (i, j) => i * (segments + 1) + j;
  for (let i = 0; i < segments; i++) {
    for (let j = 0; j < segments; j++) {
      tris.push([at(i, j), at(i + 1, j), at(i + 1, j + 1)]);
      tris.push([at(i, j), at(i + 1, j + 1), at(i, j + 1)]);
    }
  }
  return { verts, tris };
}

// A band of quads that closes all the way round: S segments, 2S nodes, 2S
// triangles -- so triangles/nodes is exactly 1.0, the value an OPEN band sits
// BELOW. `radiusAt(k)` is the radius at row k, so a constant gives a closed
// cylinder band and a ramp a closed cone band. This is the shape the patch
// gate accepted until 2026-09-30, when the comparison was `>=`.
function closedBand(radiusAt, height, segments) {
  const verts = [];
  for (let i = 0; i < segments; i++) {
    const theta = (2 * Math.PI * i) / segments;
    for (let k = 0; k < 2; k++) {
      const r = radiusAt(k);
      verts.push([r * Math.cos(theta), r * Math.sin(theta), k * height]);
    }
  }
  const tris = [];
  for (let i = 0; i < segments; i++) {
    const a = i * 2, b = i * 2 + 1;
    const c = ((i + 1) % segments) * 2, d = ((i + 1) % segments) * 2 + 1;
    tris.push([a, c, d]);
    tris.push([a, d, b]);
  }
  return { verts, tris };
}

// A single band of a sphere -- nodes in exactly TWO latitude rows, which is
// what OCC lays down for a narrow spherical band and what makes a sphere fit
// vacuous: two coaxial circles lie on one sphere whatever surface joins them.
// `phi0`/`phi1` are in degrees from the +Z pole.
function sphereBand(radius, phi0Deg, phi1Deg, segments) {
  const verts = [];
  for (let i = 0; i <= segments; i++) {
    const theta = (Math.PI * i) / segments;
    for (const phiDeg of [phi0Deg, phi1Deg]) {
      const phi = (phiDeg * Math.PI) / 180;
      verts.push([radius * Math.sin(phi) * Math.cos(theta),
        radius * Math.sin(phi) * Math.sin(theta),
        radius * Math.cos(phi)]);
    }
  }
  const tris = [];
  for (let i = 0; i < segments; i++) {
    const a = i * 2, b = i * 2 + 1, c = (i + 1) * 2, d = (i + 1) * 2 + 1;
    tris.push([a, c, d]);
    tris.push([a, d, b]);
  }
  return { verts, tris };
}

check("SURFACE_CLASSES is the GENERATED set, the classifier answers nothing " +
  "else, and it is asked in the order the more constrained shape wins", () => {
  // Not a literal: the words come from tolerance_stack/feature_geometry.py
  // through apps/viewer/vocab.gen.js, so this reads the generated module
  // rather than restating the list a third time.
  assertEqual(AA.SURFACE_CLASSES, sandbox.TolstackVocab.annotate.list("SURFACE_CLASSES"),
    "the classifier's vocabulary is not the generated one");
  assertEqual(AA.FITTED_SURFACE_CLASSES, ["planar", "cylindrical", "spherical"],
    "the fit order moved -- a sphere asked before a cylinder answers for a bore, " +
    "because a band of quads lies on a sphere whatever shape it is");
  if (AA.FITTED_SURFACE_CLASSES.indexOf("other") !== -1) {
    throw new Error('"other" is what is LEFT, not something that is fitted');
  }
  const classes = classify([planeFace(5, 10, 3), CYL(3, 8, 360, 24), spherePatch(4, 6),
    revolvedFace((k) => 3 + k * 2, 2, 360, 24)]);
  classes.forEach((c) => {
    if (AA.SURFACE_CLASSES.indexOf(c.surface) === -1) {
      throw new Error(`classifyPartFaces answered "${c.surface}", which is not in SURFACE_CLASSES`);
    }
  });
  assertEqual(classes.map((c) => c.surface),
    ["planar", "cylindrical", "spherical", "other"],
    "each of the four classes was not answered by the shape built for it");
});

check("a plane classifies as planar, with its own normal and offset", () => {
  const [plane] = classify([planeFace(5, 10, 4)]);
  assertEqual(plane.surface, "planar", "a flat grid is not planar");
  // Normal along +/-Z either way round: the winding decides the sign and
  // nothing downstream depends on it (facesParallel treats a flip as the same
  // direction on purpose).
  if (Math.abs(Math.abs(plane.normal[2]) - 1) > 1e-6) {
    throw new Error("a +Z plane's normal is not along Z: " + JSON.stringify(plane.normal));
  }
  if (Math.abs(Math.abs(plane.offset) - 5) > 1e-4) {
    throw new Error("a plane at z=5 has offset " + plane.offset);
  }
});

check("a full cylinder classifies as cylindrical, with its axis, radius and " +
  "a full turn of arc", () => {
  const [cyl] = classify([CYL(3, 8, 360, 24)]);
  assertEqual(cyl.surface, "cylindrical", "a revolved constant radius is not cylindrical");
  if (Math.abs(Math.abs(cyl.axis[2]) - 1) > 1e-4) {
    throw new Error("a Z-axis cylinder's axis is not along Z: " + JSON.stringify(cyl.axis));
  }
  if (Math.abs(cyl.radius - 3) > 1e-3) {
    throw new Error("radius read as " + cyl.radius + ", not 3");
  }
  // 360 minus one station spacing (24 segments -> 345): a closed loop has no
  // duplicate station at the seam, so the wrap-around gap is a gap as far as
  // angularSpreadDeg can tell. See its own comment on why that is left alone.
  if (cyl.arcDeg < 340) throw new Error("a full cylinder's arc read as " + cyl.arcDeg);
});

check("a half cylinder is still cylindrical -- OCC splits a bore in two and " +
  "each half is a face", () => {
  const [half] = classify([CYL(2.413, 4.76, 180, 13)]);
  assertEqual(half.surface, "cylindrical", "a 180-degree bore half is not cylindrical");
  if (Math.abs(half.radius - 2.413) > 1e-3) {
    throw new Error("a half bore's radius read as " + half.radius);
  }
  if (Math.abs(half.arcDeg - 180) > 1) {
    throw new Error("a half bore's arc read as " + half.arcDeg);
  }
});

check("a cone is OTHER, not a cylinder -- the chamfers on every bushing in " +
  "the mesh store are cones", () => {
  const [cone] = classify([revolvedFace((k) => 3 + k * 2, 2, 360, 24)]);
  assertEqual(cone.surface, "other", "a cone classified as something else");
});

check("a spherical patch is SPHERICAL, and it recovers the CENTRE -- which is " +
  "the whole reason a joint wants one read", () => {
  const [sphere] = classify([spherePatch(5, 6)]);
  assertEqual(sphere.surface, "spherical", "a spherical patch classified as something else");
  if (Math.abs(sphere.radius - 5) > 1e-4) {
    throw new Error("radius read as " + sphere.radius + ", not 5");
  }
  // spherePatch is built about the origin, so the centre is known by
  // construction -- and a centre is the one thing a sphere has that a cylinder
  // and a plane do not.
  sphere.centre.forEach((c, i) => {
    if (Math.abs(c) > 1e-4) {
      throw new Error("the centre is off the origin: " + JSON.stringify(sphere.centre) +
        " (component " + i + ")");
    }
  });
});

check("a CLOSED band of quads is OTHER too -- it lands exactly ON the patch " +
  "threshold, which is why that comparison is strict", () => {
  // The case the gate was written to refuse and, until 2026-09-30, accepted:
  // an open band is two rows over S+1 stations and lands BELOW 1.0, a closed
  // band is two rows over S stations and lands exactly ON it. A `>=` there let
  // 139 faces store-wide answer "sphere", 18 of them fillet bands on the hub
  // offering 62-65 mm "ball" radii to a solver.
  const cone = closedBand((k) => 3 + k * 1.1547, 2, 24);
  const fit = AA.fitSphere(cone.verts);
  if (!fit || Math.abs(fit.r - 4.2891) > 1e-3) {
    throw new Error("the closed cone band did not fit a sphere: " + JSON.stringify(fit));
  }
  assertEqual(cone.tris.length / cone.verts.length, 1,
    "the fixture is not a closed band -- its triangles/nodes must be exactly 1");
  const [classified] = classify([cone]);
  assertEqual(classified.surface, "other", "a CLOSED band of quads answered sphere");
  if (classified.why.indexOf("one band of quads") === -1) {
    throw new Error("a closed band was refused for the wrong reason: " + classified.why);
  }
  // ...and three rows ARE a patch, at the same segment count, so the strict
  // comparison has not simply refused everything round.
  const patch = spherePatch(5, 3);
  if (classify([patch])[0].surface !== "spherical") {
    throw new Error("a three-row patch was refused along with the bands");
  }
});

check("a sphere read from ONE BAND of quads is OTHER, and says which refusal " +
  "it is -- two coaxial circles lie on a sphere whatever shape they bound", () => {
  // The measurement the whole ordering rests on: a cylinder band, a cone band
  // and a spherical band all fit a sphere to machine precision, because two
  // coaxial circles determine one exactly. So a band is refused on its SHAPE
  // (nodes in two rows), not on a residual -- no residual could tell them apart.
  const band = sphereBand(5.147, 50, 90, 13);
  const fit = AA.fitSphere(band.verts);
  if (Math.abs(fit.r - 5.147) > 1e-6) {
    throw new Error("the band's own sphere fit is not exact: r = " + fit.r);
  }
  const [classified] = classify([band]);
  assertEqual(classified.surface, "other", "a single band of quads answered sphere");
  if (classified.why.indexOf("one band of quads") === -1) {
    throw new Error("a band was refused for the wrong reason: " + classified.why);
  }
  // ...and a CONE band, which is not a sphere at all, fits one just as well.
  const cone = revolvedFace((k) => 3 + k * 1.1547, 2, 180, 13);
  const coneFit = AA.fitSphere(cone.verts);
  if (!coneFit || Math.abs(coneFit.r - 4.2891) > 1e-3) {
    throw new Error("the cone band did not fit a sphere: " + JSON.stringify(coneFit));
  }
  assertEqual(classify([cone])[0].surface, "other", "a cone band classified as a sphere");
});

// One band of quads whose top row sits half a step round from its bottom row
// -- how the pitch plate's pilot boss (faces 487/521) is tessellated, and
// tests/test_feature_geometry.py's staggered_band. Every triangle has two nodes
// on one row, so over a short band its normal tilts off the axis by degrees.
function staggeredBand(rowRadius, rowZ, segments, arcDeg, z0) {
  const step = (arcDeg * Math.PI / 180) / segments;
  const base = z0 === undefined ? 100 : z0;
  const verts = [];
  for (let i = 0; i <= segments; i++) {
    verts.push([rowRadius(0) * Math.cos(i * step), rowRadius(0) * Math.sin(i * step), base + rowZ(0)]);
  }
  const t = verts.length;
  for (let i = 0; i < segments; i++) {
    verts.push([rowRadius(1) * Math.cos((i + 0.5) * step), rowRadius(1) * Math.sin((i + 0.5) * step),
      base + rowZ(1)]);
  }
  const tris = [];
  for (let i = 0; i < segments; i++) tris.push([i, i + 1, t + i]);
  for (let i = 0; i < segments - 1; i++) tris.push([t + i, i + 1, t + i + 1]);
  return { verts, tris };
}

check("a ONE-BAND cylinder whose facets tilt past cylinderAxisDeg is a cylinder " +
  "by its nodes, at its own radius and axis", () => {
  const [c] = classify([staggeredBand(() => 20.52, (k) => 0.5 * k, 10, 73)]);
  assertEqual(c.surface, "cylindrical", "a staggered cylinder band answered " + c.why);
  if (!(c.axisSpreadDeg > AA.FACE_CLASSIFY.cylinderAxisDeg)) {
    throw new Error("the fixture's facets pass the facet-axis test, so this proves nothing");
  }
  if (Math.abs(c.radius - 20.52) > 1e-4) throw new Error("radius read as " + c.radius);
  if (Math.abs(Math.abs(c.axis[2]) - 1) > 1e-9) throw new Error("axis read as " + c.axis);
});

check("a ONE-BAND sphere is still OTHER, with the band reason -- the node test " +
  "refuses two circles of different radii", () => {
  const polar = [80 * Math.PI / 180, 82 * Math.PI / 180];
  const [c] = classify([staggeredBand((k) => 20 * Math.sin(polar[k]),
    (k) => 20 * Math.cos(polar[k]), 10, 73)]);
  assertEqual(c.surface, "other", "a one-band sphere answered " + c.surface);
  assertEqual(c.why, "one band of quads, which lies on a sphere whatever shape it is",
    "a one-band sphere was refused for another reason");
});

check("six nodes are too few to prove a cylinder by its nodes alone", () => {
  const band = staggeredBand(() => 20.52, (k) => 0.5 * k, 3, 21.9);
  if (!(band.verts.length < AA.FACE_CLASSIFY.cylinderNodeMinVertices)) {
    throw new Error("the fixture has enough nodes");
  }
  assertEqual(classify([band])[0].surface, "other", "a six-node band answered cylindrical");
});

check("fitSphere recovers a sphere exactly, and refuses a plane rather than " +
  "guessing a centre somewhere behind it", () => {
  const points = [];
  for (let i = 0; i < 6; i++) {
    for (let j = 0; j < 6; j++) {
      const phi = 0.3 + (i * 1.2) / 5, theta = (j * 2.4) / 5;
      points.push([2 + 7 * Math.sin(phi) * Math.cos(theta),
        -3 + 7 * Math.sin(phi) * Math.sin(theta),
        11 + 7 * Math.cos(phi)]);
    }
  }
  const fit = AA.fitSphere(points);
  if (Math.abs(fit.r - 7) > 1e-6 || Math.abs(fit.centre[0] - 2) > 1e-6 ||
      Math.abs(fit.centre[1] + 3) > 1e-6 || Math.abs(fit.centre[2] - 11) > 1e-6) {
    throw new Error("sphere fit off: " + JSON.stringify(fit));
  }
  const flat = [];
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) flat.push([i, j, 5]);
  if (AA.fitSphere(flat) !== null) {
    throw new Error("a flat point set was fitted to a sphere");
  }
  if (AA.fitSphere([[0, 0, 0], [1, 0, 0], [0, 1, 0]]) !== null) {
    throw new Error("three points were fitted to a sphere");
  }
});

check("a too-narrow arc is OTHER, and says so -- the axis POSITION is what " +
  "cannot be placed, and the coaxial test is what needs it", () => {
  const [sliver] = classify([CYL(50, 10, 6, 8)]);
  assertEqual(sliver.surface, "other", "a 6-degree arc classified as a cylinder");
  if (sliver.why.indexOf("too narrow an arc") === -1) {
    throw new Error("unexpected reason for a narrow arc: " + sliver.why);
  }
  // ...and the same arc is a cylinder once the threshold is relaxed, which is
  // what makes this a threshold and not a shape the classifier cannot read.
  const mesh = buildMesh([CYL(50, 10, 6, 8)]);
  const relaxed = AA.classifyPartFaces(mesh.manifestFaces, mesh.positions, mesh.indices,
    mesh.faceIds, { cylinderMinArcDeg: 1 });
  assertEqual(relaxed[0].surface, "cylindrical", "the arc threshold does nothing");
});

check("a face too small to be a feature is OTHER -- the NAS6403U11D bolt " +
  "carries two of them", () => {
  const classes = classify([planeFace(0, 100, 4), planeFace(1, 0.001, 2)]);
  assertEqual(classes[0].surface, "planar", "the big face should still classify");
  assertEqual(classes[1].surface, "other", "a sliver face was offered as a candidate");
  if (classes[1].why.indexOf("sliver") === -1) {
    throw new Error("unexpected reason for a sliver: " + classes[1].why);
  }
});

check("eigenSymmetric3 sorts descending and returns the matching vectors", () => {
  // Diagonal, so the answer is known by inspection: the LEAST eigenvector is
  // the one the cylinder test reads as the axis.
  const e = AA.eigenSymmetric3([3, 0, 0, 1, 0, 2]);
  assertEqual(e.values.map((v) => Math.round(v * 1e6) / 1e6), [3, 2, 1],
    "eigenvalues are not sorted descending");
  if (Math.abs(Math.abs(e.vectors[2][1]) - 1) > 1e-9) {
    throw new Error("the least eigenvector is not the y axis: " + JSON.stringify(e.vectors[2]));
  }
});

check("fitCircle2 recovers a circle exactly, and refuses collinear points " +
  "rather than guessing a centre", () => {
  const xs = [], ys = [];
  for (let i = 0; i < 12; i++) {
    const t = (2 * Math.PI * i) / 12;
    xs.push(4 + 7 * Math.cos(t));
    ys.push(-2 + 7 * Math.sin(t));
  }
  const fit = AA.fitCircle2(xs, ys);
  if (Math.abs(fit.r - 7) > 1e-9 || Math.abs(fit.cx - 4) > 1e-9 || Math.abs(fit.cy + 2) > 1e-9) {
    throw new Error("circle fit off: " + JSON.stringify(fit));
  }
  if (AA.fitCircle2([0, 1, 2, 3], [0, 1, 2, 3]) !== null) {
    throw new Error("a collinear set was fitted to a circle");
  }
});

check("angularSpreadDeg measures the turn covered, not max-minus-min -- an " +
  "arc across the branch cut is not a full circle", () => {
  // Five angles clustered around +/-pi: max-minus-min would read ~360.
  const around = [-3.1, -3.0, 3.0, 3.1, 3.14];
  const spread = AA.angularSpreadDeg(around);
  if (spread > 30) {
    throw new Error("an arc straddling the branch cut read as " + spread + " degrees");
  }
  // A closed loop of 16 stations: 360 less the one 22.5-degree seam gap.
  const full = [];
  for (let i = 0; i < 16; i++) full.push((2 * Math.PI * i) / 16);
  if (Math.abs(AA.angularSpreadDeg(full) - (360 - 360 / 16)) > 1e-6) {
    throw new Error("a full turn read as " + AA.angularSpreadDeg(full));
  }
});

// --- relations between two classified faces ---------------------------------

check("facesParallel: a flip counts as parallel (a thickness is measured " +
  "between exactly that pair), a tilt does not, and a cylinder never does", () => {
  const [top] = classify([planeFace(5, 10, 3)]);
  const [bottom] = classify([planeFace(-5, 10, 3)]);
  if (!AA.facesParallel(top, bottom)) throw new Error("two Z planes are not parallel");
  const tilted = { surface: "planar", normal: [0, Math.sin(0.5), Math.cos(0.5)], offset: 0 };
  if (AA.facesParallel(top, tilted)) throw new Error("a 28-degree tilt read as parallel");
  const [cyl] = classify([CYL(3, 8, 360, 24)]);
  if (AA.facesParallel(top, cyl)) throw new Error("a plane and a cylinder read as parallel");
});

check("facesCoaxial: concentric cylinders of DIFFERENT radius are coaxial, an " +
  "offset one is not", () => {
  const [inner] = classify([CYL(2, 8, 360, 24)]);
  const [outer] = classify([CYL(4, 8, 360, 24)]);
  if (!AA.facesCoaxial(inner, outer)) {
    throw new Error("a bore and the OD around it are not coaxial");
  }
  const [beside] = classify([CYL(2, 8, 360, 24, 20, 0)]);
  if (AA.facesCoaxial(inner, beside)) {
    throw new Error("a cylinder 20 away read as coaxial");
  }
});

check("radiiMatch is the ONE relation that needs no shared frame: it compares " +
  "two radii and nothing else", () => {
  const [bore] = classify([CYL(2.413, 4.76, 180, 13)]);
  // The same radius, elsewhere entirely, on another axis: a fit is a fit.
  const [shank] = classify([CYL(2.4065, 20, 180, 13, 500, -300, 99)]);
  if (!AA.radiiMatch(bore, shank)) {
    throw new Error("2.4130 and 2.4065 are 0.27% apart and did not match");
  }
  const [cotterHole] = classify([CYL(0.9525, 3, 180, 13)]);
  if (AA.radiiMatch(bore, cotterHole)) {
    throw new Error("a 1.9 mm hole matched a 4.8 mm bore");
  }
});

check("a picked face sweeps in the like faces it touches and offers the like faces it does not " +
  "(a split cylinder, two seats of one bore)", () => {
  // Four faces of one mesh, three nodes each, in AA.faceVertexRanges' layout.
  // 0 and 1 share a node (a split boss); 2 is the same surface further along
  // its axis (the other seat); 3 touches 0 but is another radius.
  const nodes = [
    [20, 0, 0], [0, 20, 0], [0, 20, 5],
    [0, 20, 5], [-20, 0, 0], [-20, 0, 5],
    [20, 0, 40], [0, 20, 40], [0, 20, 45],
    [0, 20, 5], [9, 0, 0], [0, 9, 0],
  ];
  const positions = new Float32Array([].concat(...nodes));
  const ranges = AA.faceVertexRanges([0, 1, 2, 3].map((id) => ({ face_id: id, n_vertices: 3 })));
  const cyl = (radius) => ({ surface: "cylindrical", axis: [0, 0, 1], axisPoint: [0, 0, 0], radius });
  const classes = [cyl(20), cyl(20), cyl(20), cyl(9)];
  const touch = (a, b) => AA.facesTouch(positions, ranges, a, b);
  if (!touch(0, 1) || touch(0, 2)) throw new Error("touch: 0-1 share a node, 0-2 do not");
  assertEqual({ swept: [1], offered: [2], pattern: [], holes: 0 }, AA.surfaceSiblings(classes, 0, touch),
    "the split half is swept and the other seat offered");
  assertEqual({ swept: [], offered: [], pattern: [], holes: 0 }, AA.surfaceSiblings(classes, 3, touch),
    "a face alone on its surface brings nothing, whatever it touches");
});

// --- a hole pattern (handoff a_pattern_is_bound_as_its_like_faces_and_a_
// face_can_be_added): the faces tests/test_hole_pattern.py answers on --------
const HOLE_CASES = JSON.parse(fs.readFileSync(path.join(here, "..", "..", "tests", "fixtures",
  "hole_pattern_cases.json"), "utf8"));
// The fixture is feature_geometry.surface_record's shape; the classifier's
// own field names, by face id.
const HOLE_CLASSES = (() => {
  const out = {};
  Object.keys(HOLE_CASES.records).forEach((id) => {
    const r = HOLE_CASES.records[id];
    out[id] = r.surface === "cylindrical"
      ? { surface: r.surface, axis: r.axis, axisPoint: r.axis_point, radius: r.radius, arcDeg: r.arc_deg }
      : { surface: r.surface, normal: r.normal, point: r.point, extent: r.extent };
  });
  return out;
})();

check("a picked hole offers its pattern -- the other holes of one size on one plane, each " +
  "whole -- the same faces feature_geometry.pattern_siblings offers", () => {
  // Each hole's two halves share no node here: touch says nothing joins, so
  // the pick's other half is `offered` and the pattern is the rest.
  const touch = () => false;
  HOLE_CASES.siblings.forEach((c) => {
    const s = AA.surfaceSiblings(HOLE_CLASSES, c.pick, touch);
    assertEqual({ faces: c.faces, holes: c.holes }, { faces: s.pattern, holes: s.holes },
      "pick " + c.pick + ": " + c.why);
  });
});

check("a set of holes fits as a pattern -- count, size, axis and the circle the centres are on " +
  "-- and says it in one line; a set that is no pattern is null (feature_geometry.hole_pattern)", () => {
  HOLE_CASES.patterns.forEach((c) => {
    const got = AA.holePattern(c.faces.map((f) => HOLE_CLASSES[f]));
    const e = c.expect;
    if (e === null) {
      if (got !== null) throw new Error("faces " + c.faces + ": " + c.why + ", got " + JSON.stringify(got));
      return;
    }
    const near = (a, b, tol) => Math.abs(a - b) <= tol;
    if (got.holes !== e.holes || !near(got.radius, e.radius, 1e-12) || got.onCircle !== e.on_circle ||
        got.centres.length !== e.holes || !got.axis.every((v, i) => near(Math.abs(v), e.axis[i], 1e-12))) {
      throw new Error("faces " + c.faces + ": " + JSON.stringify(got));
    }
    if (e.on_circle && (!near(got.circleRadius, e.circle_radius, 1e-9) ||
        !got.circleCentre.every((v, i) => near(v, e.circle_centre[i], 1e-9)))) {
      throw new Error("faces " + c.faces + ": circle " + JSON.stringify(got));
    }
    assertEqual(c.words, AA.patternWords(got), "the line for faces " + c.faces);
  });
});

// --- the rule table (suggestions.js) ----------------------------------------

check("SUGGESTION_RULES: every row names a class the classifier can actually " +
  "answer, and no word appears in two rows", () => {
  assertEqual(AA.SUGGESTION_RULE_KEYS, AA.SUGGESTION_RULES.map((r) => r.key),
    "SUGGESTION_RULE_KEYS has drifted from the table");
  const seen = {};
  AA.SUGGESTION_RULES.forEach((rule) => {
    if (AA.SURFACE_CLASSES.indexOf(rule.surface) === -1) {
      throw new Error(`rule "${rule.key}" wants surface "${rule.surface}", which ` +
        "face_geometry.js never answers -- it would suggest nothing, forever");
    }
    if (rule.surface === "other") {
      throw new Error(`rule "${rule.key}" wants "other", which is the class that ` +
        "means no feature was read");
    }
    if (!rule.words.length) throw new Error(`rule "${rule.key}" has no words`);
    rule.words.forEach((word) => {
      if (word !== word.toLowerCase()) {
        throw new Error(`rule word ${JSON.stringify(word)} is not lowercase -- the ` +
          "match is case-insensitive and a capital here reads as a second spelling");
      }
      // A word in two rows makes TABLE ORDER decide the class silently, which
      // is the one way this table can be wrong without looking wrong.
      if (seen[word]) {
        throw new Error(`the word ${JSON.stringify(word)} is in both "${seen[word]}" ` +
          `and "${rule.key}" -- table order would decide the class silently`);
      }
      seen[word] = rule.key;
    });
  });
});

check("requiredSurfaceClass: the live names in docs/topologies read as the " +
  "surfaces they are", () => {
  const cases = [
    ["cotter-pin hole centreline", "cylindrical"],
    ["end of the bolt's full cylindrical shank", "cylindrical"],
    ["hub lower bearing-seat bore, M1 hub 212966-004", "cylindrical"],
    ["lower bearing outer-ring OD (214589-002, ID 160 / OD 200)", "cylindrical"],
    ["bolt-head bearing face against the plain bushing", "planar"],
    ["plain bushing length (214820-002)", "planar"],
    ["flanged bushing flange thickness (NAS77A3-015A)", "planar"],
    ["pitch plate lug thickness (5X group)", "planar"],
    ["washer thickness, NAS1149V0332H (.032 in)", "planar"],
  ];
  cases.forEach(([text, want]) => {
    const got = AA.requiredSurfaceClass(text);
    if (!got || got.surface !== want) {
      throw new Error(`"${text}" read as ${got ? got.surface : "nothing"}, wanted ${want}`);
    }
  });
});

check("requiredSurfaceClass matches WORDS, not substrings -- and a name that " +
  "says nothing gets nothing", () => {
  // "dia" inside "diagonal" and "id" inside "rigid" are the two this is for:
  // a substring match would classify half the repo's prose by accident.
  ["diagonal brace", "rigid mount", "the grid", "pinion"].forEach((text) => {
    const got = AA.requiredSurfaceClass(text);
    if (got) {
      throw new Error(`"${text}" matched ${JSON.stringify(got.word)} as a substring`);
    }
  });
  if (AA.requiredSurfaceClass("") !== null) throw new Error("an empty name matched a rule");
  if (AA.requiredSurfaceClass(null) !== null) throw new Error("a null name matched a rule");
  // "spherical bearing ball" READS as a sphere since 2026-09-30 -- but only
  // because nothing more specific answered first. The rows below are the live
  // interface names that contain "spherical" and are NOT spheres (two flat
  // faces, a width and a bore), and the rule ORDER is what keeps them right.
  assertEqual(AA.requiredSurfaceClass("spherical bearing ball").surface, "spherical",
    "a ball did not read as a ball");
  [["plain bushing face against the pitch-link eye (spherical bearing ball)", "planar"],
    ["spherical bearing face against the flanged bushing's flange", "planar"],
    ["spherical bearing width", "planar"],
    ["pitch-link spherical bearing housing bore", "cylindrical"],
  ].forEach(([text, want]) => {
    const got = AA.requiredSurfaceClass(text);
    if (!got || got.surface !== want) {
      throw new Error(`"${text}" read as ${got ? got.surface : "nothing"}, wanted ` +
        `${want} -- the rule ORDER decides this, and it moved`);
    }
  });
  // "centre" must not fire on "centreline", which three live interfaces carry.
  assertEqual(AA.requiredSurfaceClass("cotter-pin hole centreline").surface, "cylindrical",
    "a centreline read as a centre");
});

check("requiredSurfaceClass reads tests/fixtures/suggestion_rule_cases.json as " +
  "Python's required_surface_class does -- one list of answers, two readers", () => {
  const cases = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "..", "tests",
    "fixtures", "suggestion_rule_cases.json"), "utf8")).cases;
  cases.forEach(([text, want]) => {
    const got = AA.requiredSurfaceClass(text);
    if ((got ? got.surface : null) !== want) {
      throw new Error(`"${text}" read as ${got ? got.surface : "nothing"}, wanted ${want}`);
    }
  });
});

check("endSurfaceClass asks the INTERFACE first: one dimension's two ends can " +
  "want different surfaces, and the dimension name cannot tell them apart", () => {
  const edge = { id: "cotter_hole_from_point",
    name: "cotter-hole centreline to bolt point (dimension M)" };
  const hole = { id: "cotter_hole_centerline", name: "cotter-pin hole centreline" };
  const face = { id: "head_bearing_face", name: "bolt-head bearing face against the bushing" };
  assertEqual(AA.endSurfaceClass(edge, hole).surface, "cylindrical",
    "the hole end did not read as round");
  assertEqual(AA.endSurfaceClass(edge, hole).where, "interface",
    "the hole end was not answered by its interface");
  assertEqual(AA.endSurfaceClass(edge, face).surface, "planar",
    "a bearing-face interface was overruled by the dimension's name");
  // With no interface to ask, the dimension's own words answer -- and `where`
  // records that it was the coarser of the two sources.
  assertEqual(AA.endSurfaceClass(edge, null).where, "dimension",
    "a nameless interface did not fall back to the dimension");
  assertEqual(AA.endSurfaceClass(null, null), null, "nothing answered something");
});

check("endSurfaceClass reads a node's declared face before its words; an undeclared node keeps the words", () => {
  const edge = { id: "e", name: "link hole to pivot" };
  const boss = { id: "pitch_plate_spindle_bore_axis", name: "pitch plate pilot boss axis",
    face: { part: "pitch_plate", surface: "cylindrical" } };
  assertEqual(AA.requiredSurfaceClass(boss.name), null, "the worked name must carry no shape word");
  const got = AA.endSurfaceClass(edge, boss);
  assertEqual(got.surface, "cylindrical");
  assertEqual(got.where, "declared");
  const overruled = { id: "n", name: "bolt-head bearing face", face: { part: "p", surface: "cylindrical" } };
  assertEqual(AA.endSurfaceClass(edge, overruled).surface, "cylindrical", "a word overruled the declaration");
  assertEqual(AA.endSurfaceClass(edge, { id: "n", name: "bolt-head bearing face" }).where, "interface");
  assertEqual(AA.endSurfaceClass(edge, { id: "n", name: "pilot boss axis" }).where, "dimension",
    "undeclared, wordless: the dimension answers as before");
});

check("endSurfaceClass reads a shared node's stated joint kind after its declared face: a rotary " +
  "joint and a fastener pattern ask for a cylinder, whatever the name says", () => {
  const edge = { id: "e", name: "mount flange face to pilot" };
  // The two worked names: neither says a shape the cylinder rule reads.
  const clocking = { id: "tan_link_mount_fastener_clocking", name: "pitch arm clocked to the blade root",
    parts: ["a", "b"], interface: "fastener_pattern" };
  const bearing = { id: "b", name: "blade root seat face", parts: ["a", "b"], interface: "revolute" };
  assertEqual(AA.requiredSurfaceClass(clocking.name), null, "the worked name must carry no shape word");
  const pattern = AA.endSurfaceClass(edge, clocking);
  assertEqual([pattern.surface, pattern.where, pattern.word], ["cylindrical", "joint", "fastener_pattern"]);
  assertEqual(typeof pattern.says === "string" && pattern.says.length > 0, true, "a reader's sentence for the rule");
  const rotary = AA.endSurfaceClass(edge, bearing);
  assertEqual([rotary.surface, rotary.where], ["cylindrical", "joint"], "a seat's word 'face' is overruled");
  const declared = Object.assign({ face: { part: "a", surface: "planar" } }, bearing);
  assertEqual(AA.endSurfaceClass(edge, declared).where, "declared", "a declared face still answers first");
  const older = Object.assign({}, bearing, { interface: "spherical" });
  assertEqual(AA.endSurfaceClass(edge, older).where, "interface", "an older word leaves it to the name");
  const seat = Object.assign({}, bearing, { interface: null });
  assertEqual(AA.endSurfaceClass(edge, seat).surface, "planar", "a seat is asked by its name, as before");
});

check("the narrowing stages and the relations they may assert are one table, " +
  "and the cross-part plane null is written out rather than missing", () => {
  assertEqual(AA.NARROWING_STAGE_KEYS, AA.NARROWING_STAGES.map((s) => s.key),
    "NARROWING_STAGE_KEYS has drifted from the table");
  assertEqual(AA.NARROWING_STAGE_KEYS[0], "surface_class",
    "the first stage must be the one that needs nothing bound");
  Object.keys(AA.NARROWING_RELATIONS).forEach((stage) => {
    if (AA.NARROWING_STAGE_KEYS.indexOf(stage) === -1) {
      throw new Error(`NARROWING_RELATIONS names a stage that is not in the table: ${stage}`);
    }
    const perClass = AA.NARROWING_RELATIONS[stage];
    // Every class the rule table can ask for must have an ENTRY -- a null is a
    // decision with a reason (AA.NO_MATING_PLANE_RELATION); a missing key is a
    // hole for the next reader to fill in without noticing there was one.
    AA.SUGGESTION_RULES.forEach((rule) => {
      if (!Object.prototype.hasOwnProperty.call(perClass, rule.surface)) {
        throw new Error(`stage "${stage}" says nothing at all about ` +
          `"${rule.surface}", which rule "${rule.key}" asks for`);
      }
      const relation = perClass[rule.surface];
      if (relation !== null && AA.NARROWING_RELATION_NAMES.indexOf(relation) === -1) {
        throw new Error(`stage "${stage}" asserts "${relation}", which is not in ` +
          "NARROWING_RELATION_NAMES");
      }
    });
  });
  assertEqual(AA.NARROWING_RELATIONS.mating_fit.planar, null,
    "mating_fit claims a relation between two flat faces on different parts -- " +
    "the engine compares faces in one part's own frame, so it cannot have one");
  assertEqual(AA.NARROWING_RELATIONS.same_part_relation.spherical, null,
    "same_part_relation claims a relation between two centres on ONE part -- " +
    "a binding names the part's face at every position, so its two centres " +
    "are one face");
});

check("every null in the relations table carries a reason, and no reason " +
  "stands for a relation that exists", () => {
  // A null is a DECISION, and a decision a reader is shown has a sentence
  // attached. Paired in both directions, because the failure that matters is
  // the quiet one: a null added with no reason prints `undefined` where a
  // sentence should be, which a reader reads as the app being broken rather
  // than as the narrowing being impossible.
  // Over the classes a RULE can ask for, which is the set the planner can
  // actually reach a null of. `other` is in the table because it is keyed by
  // the whole generated vocabulary (a key omitted because it "cannot happen" is
  // how the next class arrives silently) and it is null in both stages, but no
  // rule may name it -- the check two above refuses a rule row that does -- so
  // the planner never asks, and requiring a reader-facing sentence for it would
  // be requiring copy nobody can be shown.
  const askable = AA.SUGGESTION_RULES.map((rule) => rule.surface);
  const missing = [];
  const spare = [];
  Object.keys(AA.NARROWING_RELATIONS).forEach((stage) => {
    const perClass = AA.NARROWING_RELATIONS[stage];
    const reasons = AA.NO_RELATION_REASONS[stage] || {};
    AA.SURFACE_CLASSES.forEach((surface) => {
      if (!Object.prototype.hasOwnProperty.call(perClass, surface)) {
        throw new Error(`stage "${stage}" has no entry for "${surface}" -- the ` +
          "table is keyed by the generated vocabulary and should not be able to");
      }
      const hasReason = typeof reasons[surface] === "string" && reasons[surface].length;
      const reachable = askable.indexOf(surface) !== -1;
      if (perClass[surface] === null && reachable && !hasReason) {
        missing.push(`${stage}.${surface}`);
      }
      if (perClass[surface] !== null && hasReason) spare.push(`${stage}.${surface}`);
    });
  });
  Object.keys(AA.NO_RELATION_REASONS).forEach((stage) => {
    if (!AA.NARROWING_RELATIONS[stage]) spare.push(stage);
  });
  assertEqual(missing, [], "a null in NARROWING_RELATIONS with no reason to print");
  assertEqual(spare, [], "a reason written for a narrowing that is not refused");
});

// --- the planner ------------------------------------------------------------
//
// One fixture topology, built to be the pitch-link joint's own shape: a
// thickness between two flat interfaces on one part, a diametral interface, and
// a gap edge naming no part at all. The face classifications are handed in as
// data (the planner is pure), so each stage can be driven exactly.

const SUGGEST_MESHES = [
  { sha256: "a".repeat(64), label: "plate", part_id: "plate_part" },
  { sha256: "b".repeat(64), label: "bolt", part_id: "bolt_part" },
];

const SUGGEST_TOPOLOGY = {
  id: "fixture_joint",
  nodes: [
    { id: "near_face", name: "plate near face against the washer", kind: "mating_surface" },
    { id: "far_face", name: "plate far face", kind: "datum_feature" },
    { id: "bolt_hole", name: "plate bolt hole", kind: "mating_surface" },
    { id: "shank_end", name: "end of the bolt's full cylindrical shank", kind: "datum_feature" },
  ],
  edges: [
    { id: "plate_thickness", name: "plate thickness", kind: "structural",
      part: "plate_part", from: "near_face", to: "far_face" },
    { id: "hole_depth", name: "plate bolt hole depth", kind: "structural",
      part: "plate_part", from: "bolt_hole", to: "far_face" },
    { id: "bolt_grip", name: "fastener grip", kind: "structural",
      part: "bolt_part", from: "bolt_hole", to: "shank_end" },
    // A second bolt-side dimension meeting the plate at a FLAT interface --
    // the shape every cross-part interface in the live pitch-link joint has,
    // and the one the mating_fit fence is about.
    { id: "bolt_head_height", name: "bolt head height", kind: "structural",
      part: "bolt_part", from: "near_face", to: "shank_end" },
    { id: "stand_off", name: "stand off beyond the stack", kind: "gap",
      from: "far_face", to: "shank_end" },
  ],
};

// Plate: two parallel flats (0, 1), one tilted flat (2), a bore (3) and the
// bore's mate one radius up (4). Bolt: a shank at the bore's radius (5) and a
// cotter hole nowhere near it (6).
function fixtureClasses() {
  const plate = [];
  plate[0] = { faceId: 0, surface: "planar", normal: [0, 0, 1], offset: 0 };
  plate[1] = { faceId: 1, surface: "planar", normal: [0, 0, -1], offset: -4.06 };
  plate[2] = { faceId: 2, surface: "planar", normal: [1, 0, 0], offset: 12 };
  plate[3] = { faceId: 3, surface: "cylindrical", axis: [0, 0, 1], axisPoint: [0, 0, 0],
    radius: 2.413, arcDeg: 180 };
  plate[4] = { faceId: 4, surface: "cylindrical", axis: [0, 0, 1], axisPoint: [40, 0, 0],
    radius: 6, arcDeg: 360 };
  const bolt = [];
  bolt[0] = { faceId: 0, surface: "cylindrical", axis: [1, 0, 0], axisPoint: [0, 0, 0],
    radius: 2.4065, arcDeg: 180 };
  bolt[1] = { faceId: 1, surface: "cylindrical", axis: [1, 0, 0], axisPoint: [0, 0, 0],
    radius: 0.9525, arcDeg: 180 };
  const out = {};
  out[SUGGEST_MESHES[0].sha256] = plate;
  out[SUGGEST_MESHES[1].sha256] = bolt;
  return out;
}

function boundAt(edgeId, direction, sha256, faceId) {
  return {
    schema: "joby.tolerance_stack/feature-identity-projection/v0",
    stack_keys: [{
      stack_key: AA.topologyEdgeKey(SUGGEST_TOPOLOGY.id, edgeId),
      state: "bound",
      bindings: [{ event_id: "fixture-1", direction: direction,
        geometry_key: { source_step_sha256: sha256, face_id: faceId } }],
      owner_not_in_set: [], history: ["fixture-1"],
    }],
  };
}

function plan(edgeId, identity) {
  return AA.planFaceSuggestions({
    topology: SUGGEST_TOPOLOGY, edgeId: edgeId, identityProjection: identity,
    meshes: SUGGEST_MESHES, aliases: [], faceClasses: fixtureClasses(),
  });
}

check("stage 1: a thickness suggests only the FLAT faces of its own part, and " +
  "a hole only the ROUND ones", () => {
  const thickness = plan("plate_thickness", null);
  assertEqual(thickness.ends.map((e) => e.surface), ["planar", "planar"],
    "a thickness asked for something other than flat faces at both ends");
  assertEqual(thickness.ends[0].candidates, [0, 1, 2],
    "a thickness was offered a face that is not flat");
  assertEqual(thickness.ends.map((e) => e.stage), ["surface_class", "surface_class"],
    "stage 1 reported a narrowing nothing supplied");
  const hole = plan("hole_depth", null);
  // `from` is the hole interface (round); `to` is the plate's far face (flat).
  assertEqual(hole.ends.map((e) => e.surface), ["cylindrical", "planar"],
    "the two ends of a hole depth read as the same surface");
  assertEqual(hole.ends[0].candidates, [3, 4], "a bore was offered a flat face");
});

check("stage 2: one end bound narrows the other to the faces PARALLEL to it -- " +
  "and the bound face is not offered again", () => {
  const narrowed = plan("plate_thickness", boundAt("plate_thickness", "from",
    SUGGEST_MESHES[0].sha256, 0));
  assertEqual(narrowed.ends.map((e) => e.direction), ["to"],
    "the end that is already bound is still being asked for");
  const end = narrowed.ends[0];
  assertEqual(end.stage, "same_part_relation", "the stage did not advance");
  assertEqual(end.relation, "parallel", "the wrong relation was asserted");
  // Face 0 is bound, face 2 is the tilted flat: only the far face survives.
  assertEqual(end.candidates, [1],
    "the parallel narrowing kept a face that is not parallel, or dropped the one that is");
  assertEqual(end.considered, 2, "the pool before narrowing is wrong");
});

check("stage 2: a round end bound on the SAME part narrows to the coaxial " +
  "faces, dropping the bore beside it", () => {
  const narrowed = plan("hole_depth", boundAt("bolt_grip", "from",
    SUGGEST_MESHES[0].sha256, 3));
  const end = narrowed.ends.filter((e) => e.direction === "from")[0];
  assertEqual(end.stage, "same_part_relation", "the stage did not advance");
  assertEqual(end.relation, "coaxial", "the wrong relation was asserted");
  assertEqual(end.candidates, [3],
    "the coaxial narrowing kept the bore 40 away, or dropped the one on the axis");
});

check("stage 3: a ROUND face bound on the ADJACENT part narrows by radius -- " +
  "the one relation that survives having no placement transform", () => {
  // The bolt's grip is bound at the plate's bolt hole; the plate's own hole
  // depth at that same interface now has a reference on another mesh.
  const narrowed = plan("hole_depth", boundAt("bolt_grip", "from",
    SUGGEST_MESHES[1].sha256, 0));
  const end = narrowed.ends.filter((e) => e.direction === "from")[0];
  assertEqual(end.stage, "mating_fit", "the cross-part stage was not reached");
  assertEqual(end.relation, "same_radius", "the wrong relation was asserted");
  assertEqual(end.references.map((r) => r.sameMesh), [false],
    "the reference was read as being on the same mesh");
  // 2.413 matches the bolt's 2.4065; the 6 mm bore does not.
  assertEqual(end.candidates, [3], "the radius narrowing kept the wrong bore");
});

check("stage 3: a FLAT face bound on the adjacent part narrows nothing, says " +
  "why, and does not claim a stage it did not reach", () => {
  // (a) A reference of the WRONG class is not comparable at all. A flat face
  //     bound at a round interface says nothing about which bore this is, so
  //     stage 1's list stands untouched and there is nothing to say about it.
  const mismatch = plan("bolt_grip", boundAt("hole_depth", "from",
    SUGGEST_MESHES[0].sha256, 0));
  const round = mismatch.ends.filter((e) => e.direction === "from")[0];
  assertEqual(round.stage, "surface_class", "a stage was credited with no narrowing");
  assertEqual(round.relation, null, "a relation was asserted across two classes");
  assertEqual(round.candidates, [0, 1], "the candidate list was narrowed by a guess");
  assertEqual(round.note, null, "a non-comparable reference produced a sentence");

  // (b) The fence itself: a FLAT reference for a FLAT end, on another mesh.
  //     Class and reference agree, so the only thing stopping the narrowing is
  //     that the two meshes share no frame -- and that is said out loud.
  const classes = fixtureClasses();
  classes[SUGGEST_MESHES[1].sha256][1] = { faceId: 1, surface: "planar",
    normal: [0, 0, 1], offset: 3 };
  const flat = AA.planFaceSuggestions({
    topology: SUGGEST_TOPOLOGY, edgeId: "plate_thickness",
    identityProjection: boundAt("bolt_head_height", "from", SUGGEST_MESHES[1].sha256, 1),
    meshes: SUGGEST_MESHES, aliases: [], faceClasses: classes,
  });
  const end = flat.ends.filter((e) => e.direction === "from")[0];
  assertEqual(end.references.map((r) => r.sameMesh), [false],
    "the reference was read as being on the same mesh");
  assertEqual(end.stage, "surface_class",
    "the flat cross-part case claimed a narrowing it cannot do");
  assertEqual(end.relation, null, "a relation was asserted between two frames");
  assertEqual(end.note, AA.NO_MATING_PLANE_RELATION,
    "the flat cross-part case did not say why it narrowed nothing");
  assertEqual(end.candidates, [0, 1, 2], "the candidate list was narrowed anyway");
});

// --- the mate, where the assembly puts both parts (handoff a_suggestion_
// names_its_face_and_the_mating_side_ranks_the_candidates, 2026-11-15) ------
//
// The numbers are the real meshes' (face_geometry.js's fits of the hub
// 214373-002 and the blade bonded assembly, and their placement_world as model
// v2 draws them), rounded to 6 places: Jeff's case, by value.
const MATE_HUB = "e".repeat(64);
const MATE_BLADE = "f".repeat(64);
const MATE_HUB_AT = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
const MATE_BLADE_1 = [1, 0, 0, 0, 0, 0.309017, -0.951057, 0, 0, 0.951057, 0.309017, 0];
function mateHubFaces() {
  return [
    { faceId: 2356, surface: "cylindrical", axis: [1, -0.000036, 0.000045], axisPoint: [176.203589, 0.000012, 0], radius: 41.275036 },
    { faceId: 2358, surface: "cylindrical", axis: [1, 0.000036, -0.000045], axisPoint: [176.203589, -0.000012, 0], radius: 41.275036 },
    // Another blade's root bore: the face Jeff had wrongly bound. Same radius.
    { faceId: 2564, surface: "cylindrical", axis: [-0.286475, 0.958088, 0.000045], axisPoint: [50.471911, -168.820295, 0], radius: 41.275036 },
    // On blade 1's axis, one size up: coaxial, ranked below.
    { faceId: 2427, surface: "cylindrical", axis: [1, 0, 0], axisPoint: [101.482651, -0.000006, 0.000017], radius: 42.085982 },
    // Parallel to it, 3.99 mm off: the nearest face that is not on the axis.
    { faceId: 1985, surface: "cylindrical", axis: [1, 0.000003, -0.000007], axisPoint: [-114.964528, -0.000001, -3.993366], radius: 1.759996 },
  ];
}
function mateBladeSeat(placements) {
  const seat = (faceId) => ({ sha256: MATE_BLADE, faceId, placements,
    record: { faceId, surface: "cylindrical", axis: [1, 0, 0], axisPoint: [176.317253, 0, 0], radius: 41.257301 } });
  return [seat(4034), seat(4033)];
}
// Blade 1's placement turned about the rotor axis onto the bore 2564 is on.
function mateBladeTurnedOnto2564() {
  const t = Math.atan2(-0.958088, 0.286475);
  const c = Math.cos(t), s = Math.sin(t);
  const m = MATE_BLADE_1;
  const row = (r0, r1) => [r0 * m[0] + r1 * m[4], r0 * m[1] + r1 * m[5], r0 * m[2] + r1 * m[6], 0];
  return [].concat(row(c, -s), row(s, c), [m[8], m[9], m[10], 0]);
}

check("the mate: with the blade's seat bound, the hub's faces coaxial with it are ranked " +
  "nearest radius first -- 2356 and 2358 head the list, and 2564 is not on it", () => {
  const rows = AA.rankMatingFaces({ sha256: MATE_HUB, classes: mateHubFaces(), placements: [MATE_HUB_AT],
    references: mateBladeSeat([MATE_BLADE_1]) });
  assertEqual(rows.map((r) => r.faceId), [2356, 2358, 2427],
    "the hub's bores coaxial with the blade's seat, nearest radius first");
  assertEqual(rows.map((r) => r.relation), ["coaxial", "coaxial", "coaxial"], "the relation");
  assertEqual(rows[0].radiusDiffMm.toFixed(4), "0.0177", "the radius difference read off the fits");
  assertEqual(rows[0].offsetMm < 0.01 && rows[0].angleDeg < 0.01, true, "the true mate's axis is the seat's");
  assertEqual(AA.mateReason(rows[0], "blade bonded assembly"),
    "coaxial with blade bonded assembly, Ø82.55 vs Ø82.51", "the reason a reader sees");
  assertEqual(AA.mateDetail(rows[0]), "axes 0.003° and 0.000 mm apart", "the evidence on hover");
});

check("the mate: every pair of occurrences is asked, so a blade drawn at two places makes " +
  "both bores mate -- the model's one declared occurrence is what tells blade 1's from blade 2's", () => {
  const both = AA.rankMatingFaces({ sha256: MATE_HUB, classes: mateHubFaces(), placements: [MATE_HUB_AT],
    references: mateBladeSeat([MATE_BLADE_1, mateBladeTurnedOnto2564()]) });
  assertEqual(both.map((r) => r.faceId).sort(), [2356, 2358, 2427, 2564],
    "with the blade at both places, the other blade's bore mates too");
  const one = AA.rankMatingFaces({ sha256: MATE_HUB, classes: mateHubFaces(), placements: [MATE_HUB_AT],
    references: mateBladeSeat([MATE_BLADE_1]) });
  assertEqual(one.some((r) => r.faceId === 2564), false, "at blade 1's place alone, 2564 does not mate");
  // No place for either part: nothing is ranked, rather than a guess at one.
  assertEqual(AA.rankMatingFaces({ sha256: MATE_HUB, classes: mateHubFaces(), placements: [],
    references: mateBladeSeat([MATE_BLADE_1]) }), [], "a part with no place ranked anyway");
});

check("the mate: the measured tolerances sit between the true mate and the nearest wrong face", () => {
  const T = AA.MATE_TOLERANCES;
  // v2's bound pairs, 2026-11-15: true 0.0033 deg / 0.000 mm; nearest wrong
  // 0.50 deg and 0.53 mm (the blade side), 3.99 mm (face 1985 above).
  assertEqual(T.axisDeg > 0.0033 && T.axisDeg < 0.50, true, "axisDeg is outside the measured gap");
  assertEqual(T.axisOffsetMm > 0.001 && T.axisOffsetMm < 0.53, true, "axisOffsetMm is outside the measured gap");
  // The flats: true gap 0.05 mm, nearest wrong 7.1 mm; true tilt 0, nearest wrong 45 deg.
  assertEqual(T.planeGapMm > 0.05 && T.planeGapMm < 7.1, true, "planeGapMm is outside the measured gap");
  assertEqual(T.planeDeg > 0 && T.planeDeg < 45, true, "planeDeg is outside the measured gap");
});

check("the mate: a flat bound opposite ranks the flats that face it, within reach, smallest gap first", () => {
  const P = "9".repeat(64);
  const at = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
  const up = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 10];
  const faces = [
    // Facing down at z 10.05 once placed: against the bound face (up at z 10), 0.05 apart.
    { faceId: 1, surface: "planar", normal: [0, 0, -1], point: [0, 0, 0.05], extent: 50 },
    // Same plane, facing up: it does not face the bound one.
    { faceId: 2, surface: "planar", normal: [0, 0, 1], point: [0, 0, 0.05], extent: 50 },
    // Facing it, 7.1 mm off.
    { faceId: 3, surface: "planar", normal: [0, 0, -1], point: [0, 0, 7.1], extent: 50 },
    // Facing it, in the plane, but 178 mm along it: out of reach.
    { faceId: 4, surface: "planar", normal: [0, 0, -1], point: [178, 0, 0], extent: 20 },
    // Facing it exactly in the plane, nearer than face 1.
    { faceId: 5, surface: "planar", normal: [0, 0, -1], point: [10, 0, 0], extent: 20 },
  ];
  const rows = AA.rankMatingFaces({ sha256: P, classes: faces, placements: [up],
    references: [{ sha256: "8".repeat(64), faceId: 9, placements: [at],
      record: { faceId: 9, surface: "planar", normal: [0, 0, 1], point: [0, 0, 10], extent: 120 } }] });
  assertEqual(rows.map((r) => r.faceId), [5, 1], "the flats against the bound one, smallest gap first");
  assertEqual(AA.mateReason(rows[1], "the hub"), "against the hub, 0.050 mm apart", "the reason a reader sees");
});

// --- the whole pattern on the other part (handoff a_bound_pattern_offers_
// the_whole_pattern_on_the_other_part, 2026-11-18): real v2 records ---------
const OPPOSITE = JSON.parse(fs.readFileSync(path.join(here, "..", "..", "tests", "fixtures",
  "opposite_pattern_cases.json"), "utf8"));
function oppositeCase(node, opts) {
  const c = OPPOSITE.cases.find((x) => x.node === node);
  const o = opts || {};
  const drop = new Set(o.drop || []);
  const classes = [];
  c.other.faces.forEach((r) => { if (!drop.has(r.faceId)) classes[r.faceId] = r; });
  const bound = c.bound.faces.map((r) => ({ sha256: "b".repeat(64), faceId: r.faceId, record: r,
    placements: c.bound.placements }));
  return { c, classes, p: AA.rankOppositePattern({ sha256: "a".repeat(64), classes,
    placements: c.other.placements, bound, solids: o.solids || null }) };
}
// The faces of the other part on the axes of the first `k` bound holes, of
// the given diameter (null: every size), from a full run.
function facesOnAxes(full, k, diameter, classes) {
  const out = [];
  const bound = full.c.bound.faces;
  const holes = AA.surfaceGroups(bound);
  holes.slice(0, k).forEach((hole) => {
    const rows = AA.rankMatingFaces({ sha256: "a".repeat(64), classes, placements: full.c.other.placements,
      references: hole.map((r) => ({ sha256: "b".repeat(64), faceId: r.faceId, record: r,
        placements: full.c.bound.placements })) });
    rows.forEach((m) => {
      if (diameter === null || (2 * classes[m.faceId].radius).toFixed(3) === diameter) out.push(m.faceId);
    });
  });
  return out;
}

check("the opposite pattern: the gas-spring mount's ten bound holes offer the tan link mount's " +
  "ten, one row -- Ø5 taken from the five sizes on each axis, the nearest the bound Ø5", () => {
  const { p, classes } = oppositeCase("gas_spring_mount_fastener_clocking");
  assertEqual([p.holes, p.of, p.faces.length], [10, 10, 20], "holes answered, bound, faces taken");
  assertEqual((2 * p.radius).toFixed(3), "5.000", "the size taken");
  assertEqual(p.others.map((r) => (2 * r).toFixed(3)), ["6.693", "6.299", "5.800", "3.307"],
    "the sizes left on the same axes, largest first");
  assertEqual(p.axes.every((a) => a.faces && a.faces.length === 2 && a.sizes.length === 5), true,
    "every bound hole answered by one hole of two halves, out of five sizes");
  assertEqual(AA.oppositePatternLine(p), "10 of 10 holes Ø5, coaxial within 0.000 mm", "the row's line");
  assertEqual(AA.oppositePatternReason(p, "gas-spring mount", 40),
    "the whole pattern bound on gas-spring mount · Ø6.69, Ø6.3, Ø5.8, Ø3.31 on the same axes, each its own row",
    "why it is there");
  // The taken set fits as a pattern: one size, so feature_geometry's fit
  // reads it as the holes it is.
  assertEqual(AA.patternWords(AA.holePattern(p.faces.map((f) => classes[f]))), "10 holes Ø5 on a Ø240 circle",
    "the taken set's fit");
});

check("the opposite pattern: the cover's bound Ø5 holes offer the gas-spring mount's Ø4.75 -- " +
  "another diameter is taken, whatever it is", () => {
  const { p } = oppositeCase("piston_cover_fastener_clocking");
  assertEqual(AA.oppositePatternLine(p), "5 of 5 holes Ø4.75, coaxial within 0.001 mm", "the row's line");
  assertEqual(p.others, [], "one size on those axes");
  assertEqual(p.faces, [6, 27, 32, 33, 38, 39, 571, 586, 591, 592, 597, 598],
    "the mount's faces Jeff bound by hand (event 0088)");
});

check("the opposite pattern: holes the other part lacks are left out and counted -- 7 of 10, " +
  "never filled -- and a size missing on some axes loses to one on all of them", () => {
  const full = oppositeCase("gas_spring_mount_fastener_clocking");
  // Every size gone from three axes: seven holes answer.
  const seven = oppositeCase("gas_spring_mount_fastener_clocking",
    { drop: facesOnAxes(full, 3, null, full.classes) });
  assertEqual([seven.p.holes, seven.p.of, seven.p.faces.length], [7, 10, 14], "seven of ten, two halves each");
  assertEqual(AA.oppositePatternLine(seven.p), "7 of 10 holes Ø5, coaxial within 0.000 mm", "the row says it");
  assertEqual(seven.p.axes.filter((a) => a.faces === null).length, 3, "three bound holes unanswered");
  // Only the Ø5 gone from three axes: the Ø5.8 answers all ten, so it is
  // the size taken (the most holes first, then the nearest size).
  const sized = oppositeCase("gas_spring_mount_fastener_clocking",
    { drop: facesOnAxes(full, 3, "5.000", full.classes) });
  assertEqual([sized.p.holes, (2 * sized.p.radius).toFixed(3)], [10, "5.800"], "the size on every axis wins");
  // One bound hole is no pattern: no row.
  const c = OPPOSITE.cases[0];
  const one = AA.surfaceGroups(c.bound.faces)[0];
  assertEqual(AA.rankOppositePattern({ sha256: "a".repeat(64), classes: full.classes,
    placements: c.other.placements, bound: one.map((r) => ({ sha256: "b".repeat(64), faceId: r.faceId,
      record: r, placements: c.bound.placements })) }), null, "a single bound hole offered a pattern");
});

check("the opposite pattern: a cylinder on another solid of the mesh is taken like any other, " +
  "and the row names the solid", () => {
  const full = oppositeCase("gas_spring_mount_fastener_clocking");
  // Two of the taken holes moved onto solid 6 (bushings, say); every other
  // face on the part's own solid 0.
  const solids = [];
  full.c.other.faces.forEach((r) => { solids[r.faceId] = 0; });
  const bushed = full.p.axes[0].faces.concat(full.p.axes[1].faces);
  bushed.forEach((f) => { solids[f] = 6; });
  const { p } = oppositeCase("gas_spring_mount_fastener_clocking", { solids });
  assertEqual([p.holes, p.solids], [10, [6]], "every hole taken, the other solid named");
  assertEqual(AA.oppositePatternReason(p, "gas-spring mount", 8).split(" · ")[1], "in solid 7 of 8",
    "the solid, counted from one");
  assertEqual(full.p.solids, [], "no solids known, none named");
});

check("the mate stage runs before anything the part says about itself, and with no placements " +
  "the planner answers as it always has", () => {
  // The bolt's shank is bound at the plate's bolt hole; placed, it runs along
  // the plate's z axis through the origin -- bore 3's axis, not bore 4's.
  const classes = fixtureClasses();
  classes[SUGGEST_MESHES[0].sha256][5] = { faceId: 5, surface: "cylindrical", axis: [0, 0, 1],
    axisPoint: [0, 0, 9], radius: 6, arcDeg: 360 };
  const placements = {};
  placements[SUGGEST_MESHES[0].sha256] = [[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]];
  placements[SUGGEST_MESHES[1].sha256] = [[0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0]];
  const mated = AA.planFaceSuggestions({
    topology: SUGGEST_TOPOLOGY, edgeId: "hole_depth",
    identityProjection: boundAt("bolt_grip", "from", SUGGEST_MESHES[1].sha256, 0),
    meshes: SUGGEST_MESHES, aliases: [], faceClasses: classes, placements,
  });
  const end = mated.ends.filter((e) => e.direction === "from")[0];
  assertEqual(end.stage, "mating_pose", "the mate stage did not run first");
  assertEqual(end.relation, "coaxial", "the relation");
  assertEqual(end.candidates, [3, 5], "the bores on the shank's axis, nearest radius first");
  const unplaced = AA.planFaceSuggestions({
    topology: SUGGEST_TOPOLOGY, edgeId: "hole_depth",
    identityProjection: boundAt("bolt_grip", "from", SUGGEST_MESHES[1].sha256, 0),
    meshes: SUGGEST_MESHES, aliases: [], faceClasses: classes,
  });
  assertEqual(unplaced.ends.filter((e) => e.direction === "from")[0].stage, "mating_fit",
    "without placements the radius stage did not answer");
});

check("a joint centre suggests only the BALL faces, and a second centre on " +
  "the same part narrows nothing and says why", () => {
  const sha = SUGGEST_MESHES[0].sha256;
  const classes = fixtureClasses();
  classes[sha][0] = { faceId: 0, surface: "spherical", centre: [0, 0, 0], radius: 5 };
  classes[sha][1] = { faceId: 1, surface: "spherical", centre: [0, 0, 20], radius: 5 };
  // The same topology ID the fixture binding helper writes, so a binding made
  // with boundAt is actually found for this edge.
  const sphereTopology = {
    id: SUGGEST_TOPOLOGY.id, parts: [{ id: "plate_part" }],
    nodes: [{ id: "lower", name: "link lower spherical-bearing centre" },
      { id: "upper", name: "link upper spherical-bearing centre" }],
    edges: [{ id: "link_length", part: "plate_part", from: "lower", to: "upper",
      name: "link length between centres" }],
  };
  const plan = AA.planFaceSuggestions({
    topology: sphereTopology, edgeId: "link_length", identityProjection: null,
    meshes: SUGGEST_MESHES, aliases: [], faceClasses: classes,
  });
  assertEqual(plan.faces.map((f) => f.faceId).sort(), [0, 1],
    "a joint centre did not suggest the part's ball-shaped faces");
  plan.ends.forEach((end) => {
    assertEqual(end.surface, "spherical", "an end of a centre-to-centre dimension " +
      "did not ask for a ball-shaped face");
  });

  // ...and with the other end bound, on THIS part: the relation is refused,
  // the stage stays where it was, and the list is not narrowed by a guess.
  const bound = AA.planFaceSuggestions({
    topology: sphereTopology, edgeId: "link_length",
    identityProjection: boundAt("link_length", "from", sha, 0),
    meshes: SUGGEST_MESHES, aliases: [], faceClasses: classes,
    directions: ["to"],
  });
  const end = bound.ends[0];
  assertEqual(end.stage, "surface_class",
    "the same-part sphere case claimed a narrowing it cannot do");
  assertEqual(end.relation, null, "a relation was asserted between two centres " +
    "of one part drawn once");
  assertEqual(end.note, AA.NO_SAME_PART_SPHERE_RELATION,
    "the same-part sphere case did not say why it narrowed nothing");
  assertEqual(end.candidates, [1], "the candidate list was narrowed anyway");
});

check("an element that names no part, and one whose words say nothing, both " +
  "suggest NOTHING and say so -- never a guessed surface", () => {
  const gap = plan("stand_off", null);
  assertEqual(gap.faces, [], "a gap edge with no part suggested faces");
  if (!gap.note || gap.note.indexOf("names no part") === -1) {
    throw new Error("a gap edge did not say why it has nothing to suggest: " + gap.note);
  }
  const mute = AA.planFaceSuggestions({
    topology: {
      id: "t", nodes: [{ id: "n1", name: "the first place" }, { id: "n2", name: "the second" }],
      edges: [{ id: "e", name: "a quantity", kind: "structural", part: "plate_part",
        from: "n1", to: "n2" }],
    },
    edgeId: "e", identityProjection: null, meshes: SUGGEST_MESHES, aliases: [],
    faceClasses: fixtureClasses(),
  });
  assertEqual(mute.faces, [], "an element whose words say nothing suggested faces");
  mute.ends.forEach((end) => {
    assertEqual(end.surface, null, "a class was invented for an element with no rule");
    if (!end.note) throw new Error("an unreadable element end said nothing at all");
  });
});

check("a part with no installed mesh, and a part whose shapes are unread, are " +
  "two different absences", () => {
  const noMesh = AA.planFaceSuggestions({
    topology: SUGGEST_TOPOLOGY, edgeId: "plate_thickness", identityProjection: null,
    meshes: [], aliases: [], faceClasses: {},
  });
  // The rail already says "No installed 3D part for ..." -- this must not say
  // it a second time in different words.
  assertEqual(noMesh.faces, [], "a part with no mesh suggested faces");
  assertEqual(noMesh.note, null, "the no-mesh case duplicates the rail's own sentence");
  const unread = AA.planFaceSuggestions({
    topology: SUGGEST_TOPOLOGY, edgeId: "plate_thickness", identityProjection: null,
    meshes: SUGGEST_MESHES, aliases: [], faceClasses: {},
  });
  if (!unread.note || unread.note.indexOf("not been read") === -1) {
    throw new Error("an unread mesh did not say so: " + unread.note);
  }
});

check("the same face suggested for both ends is ONE face to paint, not two", () => {
  const thickness = plan("plate_thickness", null);
  const tokens = thickness.faces.map((f) => f.sha256 + ":" + f.faceId);
  assertEqual(tokens.length, new Set(tokens).size,
    "the paint list carries a face twice -- two opaque overlays on one face");
  assertEqual(thickness.faces.length, 3, "the paint list is not the union of the ends");
});

check("gatherFaceReferences names both kinds of neighbour, and never the " +
  "binding it was asked about", () => {
  const identity = boundAt("plate_thickness", "to", SUGGEST_MESHES[0].sha256, 1);
  const otherEnd = AA.gatherFaceReferences(SUGGEST_TOPOLOGY, "plate_thickness", "from", identity);
  assertEqual(otherEnd.map((r) => r.source), ["other_end"],
    "the same dimension's opposite end was not found");
  const otherHalf = AA.gatherFaceReferences(SUGGEST_TOPOLOGY, "hole_depth", "to", identity);
  assertEqual(otherHalf.map((r) => r.source), ["other_half"],
    "the other dimension at this interface was not found");
  // Asked about the very direction that IS bound: its own binding is not a
  // reference for itself.
  const itself = AA.gatherFaceReferences(SUGGEST_TOPOLOGY, "plate_thickness", "to", identity);
  assertEqual(itself.filter((r) => r.source === "other_end").length, 0,
    "a binding was offered as a reference for its own end");
});

check("every sentence the suggestion surface can print survives the shared " +
  "ban list, and carries no schema word", () => {
  const sentences = [AA.NO_MATING_PLANE_RELATION, AA.NO_SAME_PART_SPHERE_RELATION,
    AA.SUGGEST_SETTING_LABEL, AA.SUGGEST_SETTING_HINT]
    .concat(AA.SURFACE_CLASSES.map((w) => AA.SURFACE_WORDS[w]))
    .concat(AA.SUGGESTION_RULES.map((r) => r.says))
    .concat(AA.NARROWING_STAGES.map((s) => s.says))
    .concat(AA.NARROWING_STAGES.map((s) => s.needs))
    .concat(plan("stand_off", null).ends.map((e) => e.note))
    .concat(plan("hole_depth", null).ends.map((e) => e.note))
    .filter(Boolean);
  if (sentences.length < 12) {
    throw new Error("the suggestion sentence scan collected " + sentences.length +
      " strings -- it has drifted and now passes against anything");
  }
  sentences.forEach((text, i) => {
    assertNoCommandOrPath(text, `suggestion sentence #${i + 1}`);
    if (/[a-z]_[a-z]/.test(text)) {
      throw new Error(`suggestion sentence #${i + 1} carries an underscored identifier: ${text}`);
    }
  });
});

// --- the display, read statically out of scene.js and app.js ----------------
//
// Neither file can be booted in this sandbox (scene.js imports three.js and
// app.js is an ES module that touches `document` at load), so both are read as
// TEXT -- the same choice the verb-table and no-projection-banner guards above
// make, for the same reason.

const SCENE_SOURCE = fs.readFileSync(path.join(here, "scene.js"), "utf8");
const APP_SOURCE = fs.readFileSync(path.join(here, "app.js"), "utf8");

// --- contact suggestions (handoff an_interface_suggests_the_faces_that_touch)
//
// The rows and the words. Which faces touch is decided in Python
// (tolerance_stack/interface_contact.py, pinned value by value in
// tests/test_interface_contact.py); this half finds an element's rows in the
// projection and says them. The browser tier owns what is on screen.

const CONTACT_TOPOLOGY = {
  id: "t",
  nodes: [{ id: "n1" }, { id: "n2" }, { id: "n3" }, { id: "n4" }],
  edges: [
    { id: "joint", from: "n1", to: "n2" },
    { id: "length", from: "n2", to: "n3" },
    { id: "elsewhere", from: "n3", to: "n4" },
  ],
};

function contactRow(edge, from, to, extra) {
  return Object.assign({
    edge, name: edge + " name", pairing: "ball_in_seat", status: "ok",
    from: { node: from }, to: { node: to }, ambiguous_with: [],
    candidates: [{ rank: 1, relation: "contact",
      from: { sha256: "a", faces: [3, 4] }, to: { sha256: "b", faces: [9] },
      evidence: { seat: "spherical", centre_mm: 0 }, box: { min: [0, 0, 0], max: [1, 1, 1] } }],
  }, extra || {});
}

const CONTACT_DOC = { topologies: [{ id: "t", edges: [
  contactRow("joint", "n1", "n2"),
  contactRow("empty_joint", "n3", "n4", { status: "no_contact", candidates: [] }),
] }] };

check("contact rows: a gap edge gets its own row, an element beside it gets " +
  "the rows at its two ends, and a row with no candidate is never listed", () => {
  const own = AA.contactRowsFor(CONTACT_DOC, CONTACT_TOPOLOGY, "joint");
  assertEqual(own.map((r) => [r.row.edge, r.via === null]), [["joint", true]]);
  const beside = AA.contactRowsFor(CONTACT_DOC, CONTACT_TOPOLOGY, "length");
  assertEqual(beside.map((r) => r.row.edge), ["joint"],
    "a length ending at a joint did not find that joint's touching faces");
  if (beside[0].via === null) throw new Error("a neighbour's row was not marked as one");
  // n3-n4's joint has no candidate: an element ending there lists nothing,
  // and neither does that joint itself, though `length` touches it AND the
  // joint that does have a pair.
  assertEqual(AA.contactRowsFor(CONTACT_DOC, CONTACT_TOPOLOGY, "elsewhere"), []);
  const emptyJoint = { id: "t", nodes: CONTACT_TOPOLOGY.nodes,
    edges: CONTACT_TOPOLOGY.edges.concat([{ id: "empty_joint", from: "n2", to: "n4" }]) };
  assertEqual(AA.contactRowsFor(CONTACT_DOC, emptyJoint, "empty_joint"), [],
    "a gap edge with nothing touching listed a neighbour's pair as its own");
  assertEqual(AA.contactRowsFor(null, CONTACT_TOPOLOGY, "joint"), []);
  assertEqual(AA.contactRowsFor(CONTACT_DOC, { id: "other", edges: [] }, "joint"), []);
  // Both features' faces are what gets coloured, each on its own part.
  assertEqual(AA.contactFaces(own[0].row.candidates[0]),
    [{ sha256: "a", faceId: 3 }, { sha256: "a", faceId: 4 }, { sha256: "b", faceId: 9 }]);
  assertEqual(AA.findContact(CONTACT_DOC, "t", "joint", 1).candidate.rank, 1);
  assertEqual(AA.findContact(CONTACT_DOC, "t", "joint", 2), null);
});

check("contact words: each pairing, relation and seat says what it is in " +
  "everyday words, with its evidence rounded for reading", () => {
  const say = (pairing, relation, evidence) =>
    AA.describeContact(pairing, { relation, evidence });
  assertEqual(say("plane_on_plane", "contact",
    { gap_mm: 0.0169, overlap_mm2: 340.4, overlap_fraction: 0.9 }),
    "flat on flat, gap 0.017 mm, overlap 340 mm²");
  assertEqual(say("cylinder_in_cylinder", "contact",
    { clearance_mm: 0.003, axial_overlap_mm: 2.1995, axis_offset_mm: 0 }),
    "pin in bore, clearance 0.003 mm, 2.20 mm shared");
  assertEqual(say("cylinder_in_cylinder", "contact",
    { clearance_mm: -0.02, axial_overlap_mm: 7.157, axis_offset_mm: 0 }),
    "pin in bore, press fit 0.020 mm, 7.16 mm shared");
  assertEqual(say("cylinder_in_cylinder", "coaxial", { axis_offset_mm: 0.0123 }),
    "on one axis, 0.012 mm apart");
  assertEqual(say("ball_in_seat", "contact", { seat: "spherical", centre_mm: 0 }),
    "ball in its race, off by 0.000 mm");
  assertEqual(say("ball_in_seat", "contact", { seat: "cylindrical", centre_mm: 0.0501 }),
    "ball on a bore's axis, off by 0.050 mm");
  assertEqual(say("ball_in_seat", "contact", { seat: "planar", seat_gap_mm: -0.0186 }),
    "ball against a flat, gap -0.019 mm");
  // A washer's far face and the shank through it (2026-10-29): the measured
  // pitch-link and VPA-output values.
  assertEqual(say("plane_across_axis", "across", { end_mm: 0.0234, axis_offset_mm: 0.0011 }),
    "flat across the axis, ends 0.023 mm past it");
  assertEqual(say("plane_across_axis", "across", { end_mm: -0.0109, axis_offset_mm: 0.0012 }),
    "flat across the axis, ends 0.011 mm short of it");
});

check("the suggestion colour IS the shared accent -- one declaration in " +
  "apps/viewer/style.css, not a hex typed twice", () => {
  const viewerCss = fs.readFileSync(path.join(here, "..", "viewer", "style.css"), "utf8");
  const declared = /--accent:\s*(#[0-9a-fA-F]{6})/.exec(viewerCss);
  if (!declared) {
    throw new Error("apps/viewer/style.css declares no --accent -- the token moved");
  }
  const roles = /const MARK_COLORS = \{([^}]*)\}/.exec(SCENE_SOURCE);
  if (!roles) throw new Error("scene.js has no MARK_COLORS block -- the anchor moved");
  const suggested = /suggested:\s*0x([0-9a-fA-F]{6})/.exec(roles[1]);
  if (!suggested) throw new Error("MARK_COLORS has no `suggested` role");
  assertEqual("#" + suggested[1].toLowerCase(), declared[1].toLowerCase(),
    "the suggestion colour has drifted from apps/viewer/style.css's --accent");
  // Four roles and four claims (the fourth, `contact`, since
  // an_interface_suggests_the_faces_that_touch): a colour added with no claim
  // behind it is the emphasis budget being spent without a decision.
  ["bound", "suggested", "picked", "contact"].forEach((role) => {
    if (roles[1].indexOf(role + ":") === -1) {
      throw new Error(`MARK_COLORS lost the "${role}" role`);
    }
  });
});

check("the mark overlays are one implementation with a ROLE, so clearing the " +
  "suggestions cannot take the bound-face marks down with them", () => {
  if (!/clearMarks\(role\)/.test(SCENE_SOURCE)) {
    throw new Error("scene.js's clearMarks takes no role -- clearing suggestions " +
      "would clear every overlay, bound faces included");
  }
  if (!/markFace\(sha256, faceId, role\)/.test(SCENE_SOURCE)) {
    throw new Error("scene.js's markFace takes no role");
  }
  // The suggest path must clear ONLY its own two layers.
  ['clearMarks("suggested")', 'clearMarks("picked")'].forEach((call) => {
    if (APP_SOURCE.indexOf(call) === -1) {
      throw new Error(`app.js never calls scene.${call}`);
    }
  });
  if (/clearMarks\(\)\s*;/.test(APP_SOURCE) === false) {
    throw new Error("app.js no longer clears every mark anywhere -- `trace` needs that");
  }
});

check("THE FENCE: the suggestion path colours faces and does nothing else -- " +
  "it never selects, never highlights, never builds an event", () => {
  // The two handlers, as text, from the verb that starts them to the next
  // top-level function after them.
  const start = APP_SOURCE.indexOf("async function cmdSuggest()");
  const end = APP_SOURCE.indexOf("async function refreshSuggestions()");
  if (start < 0 || end < 0 || end < start) {
    throw new Error("could not find the suggestion handlers in app.js -- the anchors moved");
  }
  const body = APP_SOURCE.slice(start, end);
  // `markFace(..., "picked")` is a COLOUR for a pick that already happened;
  // the pick itself is `select-face`'s, and the suggestion path must not make
  // one.
  ["select-face", "highlightFace", "buildBoundEvent", "buildOwnerNotInSetEvent",
    "writeEvent", "sessionEvents.push"].forEach((forbidden) => {
    if (body.indexOf(forbidden) !== -1) {
      throw new Error(`the suggestion path references ${JSON.stringify(forbidden)} -- ` +
        "a suggestion is a proposal in the UI and never a binding");
    }
  });
  if (body.indexOf('markFace') === -1) {
    throw new Error("the suggestion path draws nothing at all -- the guard above is vacuous");
  }
});

check("index.html loads the geometry before the rules, and both before the " +
  "module that uses them", () => {
  const geometry = ANNOTATE_HTML.indexOf('src="./face_geometry.js"');
  const rules = ANNOTATE_HTML.indexOf('src="./suggestions.js"');
  const app = ANNOTATE_HTML.indexOf('src="./app.js"');
  if (geometry === -1) throw new Error("index.html does not load face_geometry.js");
  if (rules === -1) throw new Error("index.html does not load suggestions.js");
  if (geometry > rules) {
    throw new Error("suggestions.js loads before face_geometry.js, whose relations it calls");
  }
  if (rules > app) throw new Error("app.js loads before the rules it dispatches to");
});

check("the face-suggestion setting round-trips through a store, defaults to " +
  "on, and survives a store that throws", () => {
  const store = memoryStore({});
  assertEqual(AA.readStoredSuggestions(store), AA.DEFAULT_FACE_SUGGESTIONS,
    "an unset preference is not the default");
  AA.writeStoredSuggestions(store, false);
  assertEqual(AA.readStoredSuggestions(store), false, "off did not round-trip");
  AA.writeStoredSuggestions(store, true);
  assertEqual(AA.readStoredSuggestions(store), true, "on did not round-trip");
  const hostile = { getItem() { throw new Error("nope"); }, setItem() { throw new Error("nope"); } };
  assertEqual(AA.readStoredSuggestions(hostile), AA.DEFAULT_FACE_SUGGESTIONS,
    "a store that throws is not read as 'not set'");
  AA.writeStoredSuggestions(hostile, false); // must not throw
  // Three preferences now, three distinct keys.
  const keys = Object.keys(AA.PREF_KEYS).map((k) => AA.PREF_KEYS[k]);
  assertEqual(keys.length, new Set(keys).size, "two preferences share a key");
});

// --- sweep mode (handoff kinematic_sweep_animation) ------------------------
//
// Every number sweep mode puts on screen is computed in sweep.js, which has
// no DOM, no fetch and no three.js for exactly this reason. The browser half
// (scene.js's lines, spheres and anchored groups) is screenshot-verified --
// real click automation is not run on this machine, see this file's header --
// so the arithmetic under it is pinned here instead, value by value.

// A synthetic two-body artifact: ground, plus a body that rotates 90 degrees
// about +X between the two points while sliding 10 mm along +Z, and one
// distance link between them. Hand-written so every expected number below can
// be derived with a pen.
function sweepFixture(overrides) {
  const doc = {
    schema: "linkage-sweep/v1",
    run_id: "fixture-run",
    source: "sheet",
    frame: "poses are relative to the as-modelled pose",
    mechanism: { name: "fixture_mech", driver: { label: "actuator travel", unit: "mm" } },
    measures: { names: ["blade_pitch", "actuator_travel"],
      units: { blade_pitch: "deg", actuator_travel: "mm" } },
    bodies: [{ name: "base", ground: true, parts: ["hub"] },
      { name: "arm", ground: false, parts: ["pitch_arm"] }],
    links: [{ joint: "pitch_link", parts: ["pitch_link"] }],
    reference: { measure: "blade_pitch", values: [-7, 72] },
    points: [
      { index: 0, driver_value: 64.466, converged: true, residual_norm: 1e-25,
        measures: { blade_pitch: -6.4, actuator_travel: 64.466 },
        poses: { base: { translation: [0, 0, 0], rotvec: [0, 0, 0] },
          arm: { translation: [0, 0, 0], rotvec: [0, 0, 0] } },
        joints: { pitch_link: { point_a_world: [0, 0, 0], point_b_world: [0, 0, 100],
          axis_world: null } },
        links: { pitch_link: { translation: [0, 0, 0], rotvec: [0, 0, 0], length: 100,
          convention: "spin-free" } } },
      { index: 1, driver_value: 0, converged: true, residual_norm: 2e-25,
        measures: { blade_pitch: 72, actuator_travel: 0 },
        poses: { base: { translation: [0, 0, 0], rotvec: [0, 0, 0] },
          arm: { translation: [0, 0, 10], rotvec: [Math.PI / 2, 0, 0] } },
        joints: { pitch_link: { point_a_world: [0, 0, 0], point_b_world: [0, -100, 0],
          axis_world: null } },
        links: { pitch_link: { translation: [0, 0, 0], rotvec: [Math.PI / 2, 0, 0],
          length: 100, convention: "spin-free" } } },
    ],
  };
  return Object.assign(doc, overrides || {});
}

function assertClose(actual, expected, tol, msg) {
  if (!(Math.abs(actual - expected) <= tol)) {
    throw new Error((msg || "not close") + ": got " + actual + ", expected " +
      expected + " +/- " + tol);
  }
}

function assertVecClose(actual, expected, tol, msg) {
  for (let i = 0; i < expected.length; i++) {
    assertClose(actual[i], expected[i], tol, (msg || "vector") + "[" + i + "]");
  }
}

check("sweep: the schema is read literally, and a v0 run is refused naming " +
  "what it found and why it cannot be animated", () => {
  const v0 = sweepFixture({ schema: "linkage-sweep/v0" });
  let message = null;
  try { AA.readSweepArtifact(v0); } catch (err) { message = err.message; }
  if (message === null) throw new Error("a v0 artifact was accepted");
  if (message.indexOf("linkage-sweep/v0") === -1) {
    throw new Error("the refusal does not name the schema it found: " + message);
  }
  if (message.indexOf(AA.SWEEP_SCHEMA) === -1) {
    throw new Error("the refusal does not name the schema it wanted: " + message);
  }
  // ...and v0's own reason, which is the one a reader needs: the file is a
  // real sweep, it just has no poses in it.
  if (message.indexOf("no body poses") === -1) {
    throw new Error("the v0 refusal does not say why v0 cannot be animated: " + message);
  }
  assertNoCommandOrPath(message, "the schema refusal");
  assertNothingBanned(message, "the schema refusal");

  // A file with no schema at all, and a non-document, each get their own
  // sentence rather than a TypeError out of the reader.
  let noSchema = null;
  try { AA.readSweepArtifact({ points: [] }); } catch (err) { noSchema = err.message; }
  if (!noSchema || noSchema.indexOf("no schema") === -1) {
    throw new Error("a schemaless file did not say so: " + noSchema);
  }
  let notADoc = null;
  try { AA.readSweepArtifact(null); } catch (err) { notADoc = err.message; }
  if (!notADoc) throw new Error("null was accepted as an artifact");
});

check("sweep: a v1 artifact is normalised, and the summary line carries the " +
  "source in words a reader can act on", () => {
  const art = AA.readSweepArtifact(sweepFixture());
  assertEqual(art.runId, "fixture-run", "run id");
  assertEqual(art.source, "sheet", "source");
  assertEqual(art.points.length, 2, "point count");
  assertEqual(art.notConverged, 0, "converged count");
  assertEqual(art.bodies.length, 2, "bodies");
  const parts = AA.sweepSummaryParts(art);
  if (parts.indexOf("sheet") !== -1) {
    throw new Error("the summary renders the raw source token at the reader");
  }
  if (parts.indexOf(AA.SWEEP_SOURCE_WORDS.sheet) === -1) {
    throw new Error("the summary does not say where the geometry came from: " +
      parts.join(" | "));
  }
  assertNoCommandOrPath(parts.join(" "), "the sweep summary");
  assertNothingBanned(parts.join(" "), "the sweep summary");
  // Every source the vocabulary admits has words; a token with none would
  // render as itself, which is the drift this pairing exists to catch.
  for (const source of AA.SWEEP_SOURCES) {
    if (!AA.SWEEP_SOURCE_WORDS[source]) {
      throw new Error("source \"" + source + "\" has no reader-facing words");
    }
  }
  // A run with an unconverged point says so in the one line.
  const bad = sweepFixture();
  bad.points[0].converged = false;
  const warned = AA.sweepSummaryParts(AA.readSweepArtifact(bad));
  if (!warned.some((p) => p.indexOf("did not converge") !== -1)) {
    throw new Error("an unconverged point is not on the summary line: " + warned.join(" | "));
  }
});

check("sweep: interpolation is exact at both endpoints, and the midpoint of " +
  "a 90-degree rotation is 45 degrees", () => {
  const art = AA.readSweepArtifact(sweepFixture());

  const start = AA.sweepFrameAt(art, 0);
  assertVecClose(start.poses.arm.translation, [0, 0, 0], 1e-12, "start translation");
  assertVecClose(AA.quatToRotvec(start.poses.arm.quaternion), [0, 0, 0], 1e-12, "start rotation");
  assertEqual(start.nearerIndex, 0, "start nearer index");

  const end = AA.sweepFrameAt(art, 1);
  assertVecClose(end.poses.arm.translation, [0, 0, 10], 1e-12, "end translation");
  assertVecClose(AA.quatToRotvec(end.poses.arm.quaternion), [Math.PI / 2, 0, 0], 1e-12,
    "end rotation");
  assertEqual(end.nearerIndex, 1, "end nearer index");

  const mid = AA.sweepFrameAt(art, 0.5);
  assertVecClose(mid.poses.arm.translation, [0, 0, 5], 1e-12, "midpoint translation");
  const rv = AA.quatToRotvec(mid.poses.arm.quaternion);
  assertClose(rv[0] * 180 / Math.PI, 45, 1e-9, "midpoint rotation about X, in degrees");
  assertClose(rv[1], 0, 1e-12, "midpoint rotation leaked into Y");
  assertClose(rv[2], 0, 1e-12, "midpoint rotation leaked into Z");

  // Past both ends is clamped, not extrapolated -- a solver's output has no
  // frames outside its own sweep, and inventing one is this app's own version
  // of inventing a number.
  assertVecClose(AA.sweepFrameAt(art, -5).poses.arm.translation, [0, 0, 0], 1e-12, "clamped low");
  assertVecClose(AA.sweepFrameAt(art, 99).poses.arm.translation, [0, 0, 10], 1e-12, "clamped high");
});

check("sweep: the READOUTS do not interpolate -- they are the nearer point's " +
  "own solved numbers, carried with its index", () => {
  const art = AA.readSweepArtifact(sweepFixture());
  const justPastStart = AA.sweepFrameAt(art, 0.4);
  assertEqual(justPastStart.nearerIndex, 0, "0.4 should round to point 0");
  const rows = AA.sweepReadouts(art, justPastStart);
  const pitch = rows.filter((r) => r.key === "blade_pitch")[0];
  assertEqual(pitch.value, -6.4, "blade pitch was interpolated instead of quoted");
  const justBeforeEnd = AA.sweepFrameAt(art, 0.6);
  assertEqual(justBeforeEnd.nearerIndex, 1, "0.6 should round to point 1");
  assertEqual(AA.sweepReadouts(art, justBeforeEnd).filter((r) => r.key === "blade_pitch")[0].value,
    72, "blade pitch at the other side of the midpoint");
});

check("sweep: the four verification numbers are all there, the reference " +
  "difference is a subtraction, and every label is derived from the " +
  "artifact's own measure name", () => {
  const art = AA.readSweepArtifact(sweepFixture());
  const rows = AA.sweepReadouts(art, AA.sweepFrameAt(art, 0));
  const byKey = {};
  rows.forEach((r) => { byKey[r.key] = r; });
  for (const key of ["blade_pitch", "blade_pitch:reference", "blade_pitch:difference",
    "actuator_travel", "link:pitch_link", "residual_norm"]) {
    if (!byKey[key]) throw new Error("the readouts are missing " + key);
  }
  assertEqual(byKey["blade_pitch:reference"].value, -7, "the reference value");
  assertClose(byKey["blade_pitch:difference"].value, -6.4 - -7, 1e-12,
    "the difference is not solved minus reference");
  // |A - B| against the link's declared length, measured off the joint points
  // rather than copied from the artifact.
  assertClose(byKey["link:pitch_link"].value, 100, 1e-12, "the measured link length");
  assertEqual(byKey["link:pitch_link"].expected, 100, "the declared link length");

  // No underscore reaches a reader, and no label is a hand-written copy of a
  // measure name -- the derivation is the whole point.
  rows.forEach((r) => {
    if (/_/.test(r.label)) throw new Error("readout label renders an id: " + r.label);
    assertNoCommandOrPath(r.label, "a sweep readout label");
    assertNothingBanned(r.label, "a sweep readout label");
  });
  assertEqual(AA.measureLabel("some_new_measure"), "some new measure",
    "a measure this app has never seen does not render as an id");

  // A run with no reference block carries no reference rows at all, rather
  // than a row saying nothing.
  const noRefDoc = sweepFixture();
  delete noRefDoc.reference;
  const noRef = AA.readSweepArtifact(noRefDoc);
  const bare = AA.sweepReadouts(noRef, AA.sweepFrameAt(noRef, 0));
  if (bare.some((r) => /reference|difference/.test(r.key))) {
    throw new Error("a run with no reference still rendered reference rows");
  }
});

check("sweep: the scrubber maps to the driver both ways, is exact at both " +
  "ends, and is monotone down a DESCENDING sweep", () => {
  const art = AA.readSweepArtifact(sweepFixture());
  const values = AA.sweepDriverValues(art);
  assertEqual(values, [64.466, 0], "driver values");

  assertClose(AA.driverToIndex(values, 64.466), 0, 1e-12, "the high end is index 0");
  assertClose(AA.driverToIndex(values, 0), 1, 1e-12, "the low end is the last index");
  assertClose(AA.driverToIndex(values, 32.233), 0.5, 1e-12, "the midpoint");
  assertClose(AA.indexToDriver(values, 0), 64.466, 1e-12, "index 0 -> mm");
  assertClose(AA.indexToDriver(values, 1), 0, 1e-12, "last index -> mm");
  assertClose(AA.indexToDriver(values, 0.25), 64.466 * 0.75, 1e-9, "a fractional index -> mm");

  // Round trip, and monotone: as the driver falls the index must only rise.
  let previous = -1;
  for (let step = 0; step <= 32; step++) {
    const mm = 64.466 * (1 - step / 32);
    const index = AA.driverToIndex(values, mm);
    if (index < previous) throw new Error("the index went backwards at " + mm + " mm");
    previous = index;
    assertClose(AA.indexToDriver(values, index), mm, 1e-9, "round trip at " + mm + " mm");
  }
  // Past either end clamps rather than extrapolating.
  assertEqual(AA.driverToIndex(values, 999), 0, "past the high end");
  assertEqual(AA.driverToIndex(values, -999), 1, "past the low end");

  // ...and the same holds for an ASCENDING driver, which neither function may
  // assume away. A three-point ramp, so there is an interior point to land on.
  const up = [0, 10, 20];
  assertClose(AA.driverToIndex(up, 0), 0, 1e-12, "ascending: low end");
  assertClose(AA.driverToIndex(up, 20), 2, 1e-12, "ascending: high end");
  assertClose(AA.driverToIndex(up, 15), 1.5, 1e-12, "ascending: interior");
  assertEqual(AA.driverToIndex(up, -1), 0, "ascending: past the low end");
  assertEqual(AA.driverToIndex(up, 99), 2, "ascending: past the high end");
});

check("sweep: pose composition is pose(t) o placement_world, against a " +
  "hand-computed matrix", () => {
  // A quarter turn about +X, then 10 mm along +Z:
  //   R = [[1,0,0],[0,0,-1],[0,1,0]],  t = (0,0,10)
  const pose = { translation: [0, 0, 10], rotvec: [Math.PI / 2, 0, 0] };
  // ...onto a mesh instance placed 5 mm along +Y with no rotation.
  const placement = [1, 0, 0, 0, 0, 1, 0, 5, 0, 0, 1, 0];
  const composed = AA.anchorPlacement(pose, placement);
  // By hand: pose o placement has the pose's rotation, and a translation of
  // R @ (0,5,0) + (0,0,10) = (0,0,5) + (0,0,10) = (0,0,15).
  assertVecClose(composed, [1, 0, 0, 0,
    0, 0, -1, 0,
    0, 1, 0, 15], 1e-12, "the composed 3x4");

  // The point check the composition is actually for: a mesh vertex at the
  // instance origin lands where the instance's own placement puts it, carried
  // by the pose. (0,0,0) local -> (0,5,0) as-modelled -> (0,0,15) now.
  assertVecClose(AA.applyPlacement(composed, [0, 0, 0]), [0, 0, 15], 1e-12,
    "the instance origin");
  // ...and a vertex 1 mm along local +Y: (0,6,0) as-modelled -> (0,0,16).
  assertVecClose(AA.applyPlacement(composed, [0, 1, 0]), [0, 0, 16], 1e-12,
    "a vertex 1 mm along local +Y");

  // An identity pose leaves the instance exactly where provenance.json put it
  // -- the as-modelled frame, which is the frame the whole rest of this app
  // is about.
  const unmoved = AA.anchorPlacement({ translation: [0, 0, 0], rotvec: [0, 0, 0] }, placement);
  assertVecClose(unmoved, placement, 1e-15, "an identity pose moved the instance");

  // Order matters, and this is the check that it is the right way round:
  // placement o pose would leave the 5 mm in Y, not carry it into Z.
  const wrongWayRound = AA.composePlacement(placement, AA.poseToPlacement(pose));
  if (Math.abs(wrongWayRound[7] - composed[7]) < 1e-9) {
    throw new Error("composition is symmetric here, so this fixture cannot tell the order apart");
  }
});

check("sweep: which occurrence a body is, is decided by distance -- nearest " +
  "wins, a tie refuses, and too far refuses", () => {
  const target = [10, 0, 0];
  const candidates = [
    { instance_name: "215071-001.1", points: [[10.0004, 0, 0], [200, 0, 0]] },
    { instance_name: "215071-001.2", points: [[110, 0, 0]] },
    { instance_name: "215071-001.3", points: [[-90, 0, 0]] },
  ];
  const won = AA.chooseSweepInstance(candidates, target);
  assertEqual(won.refused, false, "the nearest occurrence was refused");
  assertEqual(won.chosen, "215071-001.1", "the wrong occurrence won");
  assertClose(won.residual, 0.0004, 1e-9, "the reported residual");
  assertEqual(won.runnerUp.instance_name, "215071-001.2", "the runner-up");

  // A tie: two occurrences the same distance away. Nothing is chosen, and the
  // reason says what happened rather than naming a winner at random.
  const tied = AA.chooseSweepInstance([
    { instance_name: "a", points: [[10.1, 0, 0]] },
    { instance_name: "b", points: [[9.9, 0, 0]] },
  ], target);
  assertEqual(tied.refused, true, "a tie was resolved anyway");
  assertEqual(tied.chosen, null, "a tie named a winner");
  if (tied.reason.indexOf("same distance") === -1) {
    throw new Error("the tie refusal does not say it is a tie: " + tied.reason);
  }

  // Too far: the nearest is 2 mm out, past the 1 mm this surface accepts.
  const far = AA.chooseSweepInstance([{ instance_name: "a", points: [[12, 0, 0]] }], target);
  assertEqual(far.refused, true, "a 2 mm miss was accepted");
  if (far.reason.indexOf("2.000") === -1) {
    throw new Error("the distance refusal does not quote the distance: " + far.reason);
  }
  // ...and 0.999 mm, just inside, is not refused -- the threshold is a
  // threshold and not a vibe.
  assertEqual(AA.chooseSweepInstance([{ instance_name: "a", points: [[10.999, 0, 0]] }],
    target).refused, false, "a miss just inside the limit was refused");

  // Nothing to match against at all is its own refusal, not a crash.
  const nothing = AA.chooseSweepInstance([], target);
  assertEqual(nothing.refused, true, "an empty candidate list was not refused");
  [won, tied, far, nothing].forEach((r) => {
    if (r.reason) {
      assertNoCommandOrPath(r.reason, "an instance-choice refusal");
      assertNothingBanned(r.reason, "an instance-choice refusal");
    }
  });
});

check("sweep: playback advances, loops, ping-pongs and stops at the end", () => {
  const count = 81; // 80 intervals, so a second at 1x covers 24 of them
  const base = { index: 0, playing: true, speed: 1, loop: "off", direction: 1 };
  // A tenth of a second, so even 4x stays well inside the sweep and these
  // three are measuring the speed rather than the end-of-sweep behaviour
  // (which is what the loop-mode checks below are for).
  const tick = 0.1;
  assertClose(AA.sweepAdvance(base, tick, count).index,
    AA.SWEEP_POINTS_PER_SECOND * tick, 1e-12, "a tenth of a second at 1x");
  assertClose(AA.sweepAdvance(Object.assign({}, base, { speed: 4 }), tick, count).index,
    AA.SWEEP_POINTS_PER_SECOND * 4 * tick, 1e-12, "a tenth of a second at 4x");
  assertClose(AA.sweepAdvance(Object.assign({}, base, { speed: 0.25 }), tick, count).index,
    AA.SWEEP_POINTS_PER_SECOND * 0.25 * tick, 1e-12, "a tenth of a second at 0.25x");
  // Speed is a multiplier, and 4x covers exactly sixteen times what 0.25x does.
  assertClose(AA.sweepAdvance(Object.assign({}, base, { speed: 4 }), tick, count).index,
    16 * AA.sweepAdvance(Object.assign({}, base, { speed: 0.25 }), tick, count).index,
    1e-12, "the speeds are not a multiplier on one clock");

  // Paused is paused, whatever the clock does.
  assertEqual(AA.sweepAdvance(Object.assign({}, base, { playing: false }), 10, count).index, 0,
    "a paused sweep moved");

  // loop off: stops ON the last point and clears `playing`, so the button
  // flips back by itself rather than lying.
  const ran = AA.sweepAdvance(Object.assign({}, base, { index: 79.5 }), 1, count);
  assertEqual(ran.index, count - 1, "loop off did not stop on the last point");
  assertEqual(ran.playing, false, "loop off kept playing past the end");

  // loop on: wraps round, still playing.
  const wrapped = AA.sweepAdvance(Object.assign({}, base, { index: 79.5, loop: "on" }), 1, count);
  assertEqual(wrapped.playing, true, "loop on stopped");
  if (!(wrapped.index >= 0 && wrapped.index < count - 1)) {
    throw new Error("loop on left the index outside the sweep: " + wrapped.index);
  }

  // ping-pong: reverses, and the overshoot is reflected rather than dropped.
  const bounced = AA.sweepAdvance(
    Object.assign({}, base, { index: 79.5, loop: "pingpong" }), 1, count);
  assertEqual(bounced.direction, -1, "ping-pong did not reverse");
  assertEqual(bounced.playing, true, "ping-pong stopped");
  assertClose(bounced.index, (count - 1) - ((79.5 + 24) - (count - 1)), 1e-12,
    "ping-pong dropped the overshoot instead of reflecting it");
  // ...and back off the bottom end too.
  const bouncedBack = AA.sweepAdvance(
    { index: 0.5, playing: true, speed: 1, loop: "pingpong", direction: -1 }, 1, count);
  assertEqual(bouncedBack.direction, 1, "ping-pong did not reverse at the low end");
  if (bouncedBack.index < 0) throw new Error("ping-pong left the index below zero");

  // Whole-point stepping, clamped -- the arrow keys and reduced motion.
  assertEqual(AA.sweepStepIndex(3.4, 1, count), 4, "step forward from a fractional index");
  assertEqual(AA.sweepStepIndex(3.6, -1, count), 3, "step back from a fractional index");
  assertEqual(AA.sweepStepIndex(0, -1, count), 0, "step back off the start");
  assertEqual(AA.sweepStepIndex(count - 1, 1, count), count - 1, "step forward off the end");
});

check("sweep: the frame rule -- the as-modelled pose is recognised, and any " +
  "moved body turns picking off", () => {
  const art = AA.readSweepArtifact(sweepFixture());
  // This fixture's point 0 is the identity pose for every body.
  if (!AA.sweepIsAsModelled(AA.sweepFrameAt(art, 0))) {
    throw new Error("the identity frame was not read as the as-modelled one");
  }
  if (AA.sweepIsAsModelled(AA.sweepFrameAt(art, 1))) {
    throw new Error("a rotated, translated frame was read as the as-modelled one");
  }
  // A hair off identity is still off: the artifact writes the as-modelled
  // point's poses as exact identity, so there is no tolerance to spend here.
  if (AA.sweepIsAsModelled(AA.sweepFrameAt(art, 1e-6))) {
    throw new Error("a frame a millionth of the way in was read as as-modelled");
  }
  assertNoCommandOrPath(AA.sweepGateWords(art, AA.sweepAsModelledIndex(art)), "the picking-disabled reason");
  assertNothingBanned(AA.sweepGateWords(art, AA.sweepAsModelledIndex(art)), "the picking-disabled reason");
});

check("sweep: the gate line says WHERE the as-modelled frame is, once per run, " +
  "and nothing when no frame qualifies", () => {
  const art = AA.readSweepArtifact(sweepFixture());
  assertEqual(AA.sweepAsModelledIndex(art), 0, "the fixture's identity frame");
  const words = AA.sweepGateWords(art, 0);
  if (words.indexOf("frame 1 of 2") === -1) throw new Error("no frame position in: " + words);
  // The run whose as-modelled pose is the LAST frame (the published P2's shape).
  const doc = sweepFixture();
  doc.points.reverse();
  const last = AA.readSweepArtifact(doc);
  assertEqual(AA.sweepAsModelledIndex(last), 1, "an as-modelled frame at the end");
  if (AA.sweepGateWords(last, 1).indexOf("frame 2 of 2") === -1) {
    throw new Error("the end frame is not named: " + AA.sweepGateWords(last, 1));
  }
  if (AA.sweepGateWords(last, 1).indexOf("start") !== -1) {
    throw new Error("the gate line still sends the reader to the start");
  }
  assertEqual(AA.sweepAsModelledIndex(Object.assign({}, art, { points: [art.points[1]] })),
    null, "no frame qualifies");
  assertEqual(AA.sweepGateWords(art, null), "", "the no-frame gate line");
});

check("sweep: the topology a run is about is read off its feature joins, and " +
  "absent when it has none", () => {
  const doc = sweepFixture();
  assertEqual(AA.readSweepArtifact(doc).topologyId, null, "a run with no features");
  doc.geometry = { features: [
    { label: "driver", topology: null },
    { label: "a", topology: "vpa_pitch_linkage" },
    { label: "b", topology: "vpa_pitch_linkage" },
  ] };
  assertEqual(AA.readSweepArtifact(doc).topologyId, "vpa_pitch_linkage", "the named one");
});

check("parts: a row reads `<number> <name>`, the id is on the hover, and a number " +
  "with no name shows alone and says so", () => {
  const names = { names: {
    "214698-002": { name: "GAS SPRING PISTON HEAD, PROPELLER, UPR", source: "drawing: x" },
    "215735": { name: "PITCH PLATE, PROPELLER", source: "drawing: y" },
  } };
  const sha = "a".repeat(64);
  const named = AA.partRowWords({ label: "214698-002 (extracted from 217755-001 A.1 ...stp)", sha256: sha }, names);
  assertEqual(named.text, "214698-002 gas spring piston head, propeller, upr", "the row");
  if (named.title.indexOf(sha.slice(0, 12)) === -1) throw new Error("the id is not on the hover");
  if (named.text.indexOf(sha.slice(0, 12)) !== -1) throw new Error("the id is in the row");
  if (named.title.indexOf("extracted from") === -1) throw new Error("the full label is not on the hover");
  assertEqual(AA.partRowWords({ label: "215735-001 (extracted ...)", sha256: sha }, names).text,
    "215735-001 pitch plate, propeller", "a dash number under a bare drawing number");
  const bare = AA.partRowWords({ label: "217970-001 (extracted ...)", sha256: sha }, names);
  assertEqual(bare.text, "217970-001", "no name on file");
  if (bare.title.indexOf(AA.PARTS_COPY.noName) === -1) throw new Error("no 'no name on file' on hover");
  assertEqual(AA.partRowWords({ label: "217970-001 (x)", sha256: sha }, null).text, "217970-001",
    "an absent projection");
  assertEqual(AA.partRowWords({ label: "M1 blade, clean OML (single solid)", sha256: sha }, names).text,
    "M1 blade, clean OML (single solid)", "a label with no number");
  const fastener = AA.partRowWords({ label: "MS14101-3 (extracted from 217755-001 A.1 PROPULSION ASSEMBLY, " +
    "PROPELLER, CW Released.stp)", sha256: sha }, names);
  assertEqual(fastener.text, "MS14101-3", "a label with no number is its own name, not the STEP file");
  if (fastener.title.indexOf("extracted from 217755-001") === -1) throw new Error("the STEP file is not on the hover");
  assertEqual(AA.partNumberOf("216332-001_41 (extracted ...)"), "216332-001", "a suffixed instance");
  assertEqual(AA.partNumberOf("NAS6404U13D (extracted ...)"), null, "a fastener");
});

check("rail: a studyless topology's head says how many interfaces it lists", () => {
  assertEqual(AA.studylessHead(29), "all 29 interfaces \u2014 no study scopes them", "plural");
  assertEqual(AA.studylessHead(1), "all 1 interface \u2014 no study scopes them", "singular");
});

check("sweep: every verb argument is parsed here, and a bad one answers with " +
  "the set it had to be in", () => {
  assertEqual(AA.parseSweepSpeed("2"), 2, "a bare number");
  assertEqual(AA.parseSweepSpeed("0.25x"), 0.25, "a trailing x");
  assertEqual(AA.parseSweepSpeed("4X"), 4, "a trailing capital X");
  let speedErr = null;
  try { AA.parseSweepSpeed("3"); } catch (err) { speedErr = err.message; }
  if (!speedErr || AA.SWEEP_SPEEDS.some((s) => speedErr.indexOf(String(s)) === -1)) {
    throw new Error("a bad speed does not list the speeds: " + speedErr);
  }

  assertEqual(AA.parseSweepLoop("pingpong"), "pingpong", "ping-pong");
  assertEqual(AA.parseSweepLoop("ON"), "on", "case");
  let loopErr = null;
  try { AA.parseSweepLoop("bounce"); } catch (err) { loopErr = err.message; }
  if (!loopErr || loopErr.indexOf("pingpong") === -1) {
    throw new Error("a bad loop mode does not list the modes: " + loopErr);
  }

  const values = [64.466, 32.233, 0];
  assertEqual(AA.parseSweepSeek("#1", values), 1, "seek by index");
  assertEqual(AA.parseSweepSeek("#99", values), 2, "seek by index, clamped");
  assertClose(AA.parseSweepSeek("32.233", values), 1, 1e-12, "seek by driver value");
  let seekErr = null;
  try { AA.parseSweepSeek("", values); } catch (err) { seekErr = err.message; }
  if (!seekErr) throw new Error("an empty seek was accepted");

  assertEqual(AA.parseSweepLayer("trail"), "trail", "a layer name");
  let layerErr = null;
  try { AA.parseSweepLayer("wireframe"); } catch (err) { layerErr = err.message; }
  if (!layerErr || AA.SWEEP_LAYERS.some((l) => layerErr.indexOf(l) === -1)) {
    throw new Error("a bad layer does not list the layers: " + layerErr);
  }
  // Every layer the vocabulary admits has a default; a layer with none would
  // render as undefined on the first paint.
  for (const layer of AA.SWEEP_LAYERS) {
    if (typeof AA.SWEEP_DEFAULT_LAYERS[layer] !== "boolean") {
      throw new Error("layer \"" + layer + "\" has no default");
    }
  }
});

check("sweep: a feature is a point or an AXIS, and an axis is measured " +
  "perpendicular -- which is the difference between placing the pitch arm " +
  "and refusing it", () => {
  // A ball centre: the plain distance, and nothing clever.
  assertClose(AA.sweepFeatureDistance({ p: [0, 0, 0] }, [3, 4, 0]), 5, 1e-12, "a point feature");
  assertClose(AA.sweepFeatureDistance([0, 0, 0], [3, 4, 0]), 5, 1e-12,
    "a bare [x,y,z] is read as a point feature");

  // A bore along +Z through the origin: a target 5 mm off the axis is 5 mm
  // away however far along the axis it sits. That is the whole claim -- a
  // bore locates a joint in two degrees of freedom and says nothing about
  // the third, and the fitted axis point sits at the bore's mid-length
  // rather than at the joint.
  const bore = { p: [0, 0, 0], d: [0, 0, 1] };
  assertClose(AA.sweepFeatureDistance(bore, [5, 0, 0]), 5, 1e-12, "beside the axis");
  assertClose(AA.sweepFeatureDistance(bore, [5, 0, 1000]), 5, 1e-12, "beside it, far along");
  assertClose(AA.sweepFeatureDistance(bore, [0, 0, 1000]), 0, 1e-12, "on the axis, far along");
  // A point measurement of that same pair would have been 1000.
  if (AA.sweepFeatureDistance({ p: bore.p }, [0, 0, 1000]) < 999) {
    throw new Error("the point reading of an on-axis target is not the distance along it");
  }
  // An un-normalised direction is fine, and a zero one degrades to a point.
  assertClose(AA.sweepFeatureDistance({ p: [0, 0, 0], d: [0, 0, 7] }, [5, 0, 3]), 5, 1e-12,
    "an un-normalised axis");
  assertClose(AA.sweepFeatureDistance({ p: [0, 0, 0], d: [0, 0, 0] }, [3, 4, 0]), 5, 1e-12,
    "a zero-length axis is a point");

  // Placing a feature carries the POINT through the whole placement and the
  // DIRECTION through the rotation only.
  const quarterTurnAboutX = [1, 0, 0, 10, 0, 0, -1, 20, 0, 1, 0, 30];
  const placed = AA.placeSweepFeature(quarterTurnAboutX, bore);
  assertVecClose(placed.p, [10, 20, 30], 1e-12, "the placed axis point");
  assertVecClose(placed.d, [0, -1, 0], 1e-12, "the placed axis direction");
  const placedPoint = AA.placeSweepFeature(quarterTurnAboutX, { p: [0, 0, 0] });
  if (placedPoint.d !== undefined) throw new Error("a point feature grew a direction");

  // ...and the choice reads both kinds. A bore 4.57 mm along its own axis
  // from the solved joint point -- the real pitch arm's own number -- is
  // accepted as an axis and refused as a point.
  const alongTheAxis = [{ instance_name: "arm", key: "arm",
    points: [{ p: [0, 0, 4.57], d: [0, 0, 1] }] }];
  assertEqual(AA.chooseSweepInstance(alongTheAxis, [0, 0, 0]).refused, false,
    "an axis 4.57 mm along itself from the target was refused");
  const asAPoint = [{ instance_name: "arm", key: "arm", points: [{ p: [0, 0, 4.57] }] }];
  assertEqual(AA.chooseSweepInstance(asAPoint, [0, 0, 0]).refused, true,
    "the same offset read as a point was accepted");
});

check("sweep: which occurrences are even candidates is EXACT -- the mesh's " +
  "own, the ones sharing a slot name, and the ones named for its product", () => {
  const own = [
    { instance_name: "213862-002.2", key: "a/213862-002.2" },
    { instance_name: "213862-002.3", key: "a/213862-002.3" },
  ];
  const all = own.concat([
    // The INSTRUMENTED variant at blade 1's slot: a different product, named
    // for the design part. This is the row the whole rule exists for.
    { instance_name: "213862-002.1", key: "a/213862-002.1" },
    // A different part's occurrence INSIDE one of ours -- the pitch link's
    // own bearings. It must NOT be a candidate for the link: its placement
    // also puts a feature on the joint, and it tied with the right answer
    // until this rule narrowed the set.
    { instance_name: "MS14101-3.1", key: "a/213862-002.1/MS14101-3.1" },
    { instance_name: "NAS6403U11D.1", key: "a/NAS6403U11D.1" },
  ]);
  const chosen = AA.sweepCandidateOccurrences(own, all, "213862-002");
  assertEqual(chosen.map((o) => o.key).sort(),
    ["a/213862-002.1", "a/213862-002.2", "a/213862-002.3"],
    "the candidate set");

  // The OTHER half of the rule: three installed blade geometries all record
  // the same `instance_name` and differ only in path, so a design mesh whose
  // own instance is blade 2's still has blade 1's slot in the running.
  const blades = AA.sweepCandidateOccurrences(
    [{ instance_name: "211587-001.3", key: "x/37.2/211587-001.3" }],
    [{ instance_name: "211587-001.3", key: "x/37.1/211587-001.3" },
      { instance_name: "211587-001.3", key: "x/37.3/211587-001.3" },
      { instance_name: "215071-001.2", key: "x/37.1/215071-001.2" }],
    "216332-001_36");
  assertEqual(blades.length, 3, "all three blade slots are candidates");
  if (blades.some((o) => o.instance_name === "215071-001.2")) {
    throw new Error("a different part's occurrence became a blade candidate");
  }
  // Nothing in the store, and no product name, are both just the own set.
  assertEqual(AA.sweepCandidateOccurrences(own, [], null).length, 2, "no other occurrences");
  assertEqual(AA.sweepCandidateOccurrences([], all, null).length, 0, "no own occurrences");
});

check("sweep: an occurrence is NAMED by what tells it apart from the other " +
  "candidates, because `instance_name` does not", () => {
  // The five pitch arms: one name, five paths, differing three segments from
  // the end. A fixed tail of two would have said the same thing for all five.
  const arms = [1, 2, 3, 4, 5].map(
    (n) => `217755-001/prd-e-03478612.1/prd-e-03372837.${n}/prd-e-03262343.1/215071-001.2`);
  const label = AA.sweepOccurrenceLabel(arms[0], arms);
  assertEqual(label, "prd-e-03372837.1 / prd-e-03262343.1 / 215071-001.2",
    "the arm's distinguishing label");
  for (const other of arms.slice(1)) {
    if (AA.sweepOccurrenceLabel(other, arms) === label) {
      throw new Error("two of the five pitch arms label identically");
    }
  }
  // The pitch links differ in the LAST segment, so that is all the label is.
  const links = [1, 2, 3].map((n) => `217755-001/prd-e-03478612.1/213862-002.${n}`);
  assertEqual(AA.sweepOccurrenceLabel(links[0], links), "213862-002.1", "the link's label");
  // One candidate has nothing to be distinguished from: the last segment.
  assertEqual(AA.sweepOccurrenceLabel(links[0], [links[0]]), "213862-002.1", "a sole candidate");
  assertEqual(AA.sweepOccurrenceLabel(links[0], []), "213862-002.1", "no candidate list at all");
});

check("sweep: a joint's kind is DERIVED from what the artifact carries, and " +
  "both ends of every joint are assigned to a body by measurement", () => {
  // The ?mock=1 run, because this is the one claim that needs a CONSISTENT
  // mechanism rather than two hand-written points: a joint end rides a body
  // when that body's pose reproduces it, and `sweepFixture` above is a pair
  // of poses chosen to exercise interpolation, not a linkage that closes.
  const art = AA.readSweepArtifact(AA.FIXTURES.sweepRuns["synthetic-demo-sweep"]);
  // distance: linkage listed it under `links`. axial: it carries an axis.
  // point: it carries neither. No fourth word, and no joint-type vocabulary
  // for this app to keep in step with a solver in another repo.
  const kinds = {};
  AA.sweepStructure(art).joints.forEach((j) => { kinds[j.name] = j.kind; });
  assertEqual(kinds.pitch_link, "distance", "a distance constraint");
  assertEqual(kinds.blade_hinge, "axial", "a joint with an axis");
  for (const kind of Object.keys(kinds)) {
    if (AA.SWEEP_JOINT_KINDS.indexOf(kinds[kind]) === -1) {
      throw new Error(`joint kind "${kinds[kind]}" is outside the vocabulary`);
    }
  }
  for (const kind of AA.SWEEP_JOINT_KINDS) {
    if (!AA.SWEEP_JOINT_KIND_WORDS[kind]) throw new Error(`kind "${kind}" has no words`);
    assertNoCommandOrPath(AA.SWEEP_JOINT_KIND_WORDS[kind], "a joint-kind tooltip");
    assertNothingBanned(AA.SWEEP_JOINT_KIND_WORDS[kind], "a joint-kind tooltip");
  }
  // A joint with no axis that nothing lists as a link is the third kind.
  const spherical = sweepFixture();
  spherical.links = [];
  assertEqual(AA.sweepJointKind(AA.readSweepArtifact(spherical), "pitch_link",
    { axis_world: null }), "point", "a joint with neither");

  // BOTH ENDS, separately. The fixture's hinge sits at the origin and never
  // moves; its `a` end and the arm's rotation about the origin agree
  // trivially, so an a-end-only reading hands a ground joint to a moving
  // body -- which is what it did to the real run's pitch plate.
  const riders = AA.sweepBodyJoints(art);
  const ends = {};
  Object.keys(riders).forEach((body) => {
    riders[body].forEach((r) => { ends[r.joint + "." + r.end] = body; });
  });
  assertEqual(ends["blade_hinge.point_a_world"], "base",
    "a stationary joint end belongs to ground");
  assertEqual(ends["pitch_link.point_a_world"], "arm", "the crank tip rides the crank");
  assertEqual(ends["pitch_link.point_b_world"], "plate", "the slider end rides the slider");
  assertEqual(ends["plate_slide.point_b_world"], "plate", "the slide's moving end");
  // THE DEFECT THIS REPLACES, stated as a check: the hinge sits at the
  // origin and never moves, and the arm turns about the origin, so an
  // a-end-only reading hands a ground joint to a moving body. It did exactly
  // that to the real P1 run's pitch plate.
  if (ends["blade_hinge.point_a_world"] === "arm") {
    throw new Error("a stationary joint was handed to the body that turns through it");
  }

  // ...and the anchors that come out of it: ground at the assembly origin,
  // every other body at the centroid of the ends it actually carries.
  const bodies = {};
  AA.sweepStructure(art).bodies.forEach((b) => { bodies[b.name] = b; });
  void sweepFixture;
  assertVecClose(bodies.base.anchor, [0, 0, 0], 1e-12, "ground's triad is at the origin");
  if (!bodies.arm.anchor || !bodies.plate.anchor) {
    throw new Error("a moving body came out with no triad anchor");
  }
  if (bodies.arm.anchor[1] === bodies.plate.anchor[1] &&
      bodies.arm.anchor[2] === bodies.plate.anchor[2]) {
    throw new Error("two bodies' triads landed in the same place");
  }
});

check("sweep: the ?mock=1 run is a REAL mechanism, solved in closed form -- " +
  "so the surface demonstrates the verification rather than miming it", () => {
  const art = AA.readSweepArtifact(AA.FIXTURES.sweepRuns["synthetic-demo-sweep"]);
  assertEqual(art.points.length, 80, "point count");
  assertEqual(art.notConverged, 1, "one point is deliberately marked unconverged");

  // The driver is strictly monotone, which the scrubber depends on and which
  // an inline crank straddling its own top centre is NOT.
  const values = AA.sweepDriverValues(art);
  for (let i = 1; i < values.length; i++) {
    if (values[i] >= values[i - 1]) {
      throw new Error(`the demo driver is not strictly decreasing at point ${i}`);
    }
  }

  // |A - B| really holds: the slider position is the root that keeps it.
  let worstLength = 0, worstPose = 0, worstBody = 0;
  const home = art.points[art.points.length - 1];
  const homeA = home.joints.pitch_link.point_a_world;
  const homeB = home.joints.pitch_link.point_b_world;
  for (const point of art.points) {
    const a = point.joints.pitch_link.point_a_world;
    const b = point.joints.pitch_link.point_b_world;
    worstLength = Math.max(worstLength, Math.abs(Math.sqrt(
      Math.pow(a[0] - b[0], 2) + Math.pow(a[1] - b[1], 2) + Math.pow(a[2] - b[2], 2)
    ) - point.links.pitch_link.length));
    // The link's reconstructed pose maps the AS-MODELLED far end onto the
    // current one -- the artifact's own stated convention.
    const mappedB = AA.applyPlacement(AA.poseToPlacement(point.links.pitch_link), homeB);
    worstPose = Math.max(worstPose, Math.sqrt(
      Math.pow(mappedB[0] - b[0], 2) + Math.pow(mappedB[1] - b[1], 2) +
      Math.pow(mappedB[2] - b[2], 2)));
    // ...and the arm's pose maps the as-modelled near end onto the current one.
    const mappedA = AA.applyPlacement(AA.poseToPlacement(point.poses.arm), homeA);
    worstBody = Math.max(worstBody, Math.sqrt(
      Math.pow(mappedA[0] - a[0], 2) + Math.pow(mappedA[1] - a[1], 2) +
      Math.pow(mappedA[2] - a[2], 2)));
  }
  if (worstLength > 1e-9) throw new Error(`the demo link does not hold its length: ${worstLength}`);
  if (worstPose > 1e-9) throw new Error(`the demo link pose does not map B onto B: ${worstPose}`);
  if (worstBody > 1e-9) throw new Error(`the demo arm pose does not map A onto A: ${worstBody}`);

  // The LAST point is the as-modelled one, which is where picking is allowed
  // and nowhere else.
  if (!AA.sweepIsAsModelled(AA.sweepFrameAt(art, art.points.length - 1))) {
    throw new Error("the demo run's last point is not its as-modelled pose");
  }
  if (AA.sweepIsAsModelled(AA.sweepFrameAt(art, 0))) {
    throw new Error("the demo run's first point reads as as-modelled");
  }
  // A reader must be able to tell in one glance that none of this is a
  // measurement of anything.
  if (art.runId.indexOf("synthetic") === -1 ||
      art.mechanismName.indexOf("not a measurement") === -1) {
    throw new Error("the demo run does not say it is synthetic where a reader will see it");
  }
});

check("sweep: index.html loads sweep.js before the module that uses it, and " +
  "this runner loads it at all", () => {
  const sweep = ANNOTATE_HTML.indexOf('src="./sweep.js"');
  const app = ANNOTATE_HTML.indexOf('src="./app.js"');
  if (sweep === -1) throw new Error("index.html does not load sweep.js");
  if (sweep > app) throw new Error("app.js loads before sweep.js, whose verbs it registers");
  const runner = fs.readFileSync(path.join(here, "run_tests.cjs"), "utf8");
  if (runner.indexOf("\"sweep.js\"") === -1) {
    throw new Error("this runner does not load sweep.js");
  }
});

check("sweep: the point export is loaded before app.js, and the run's pipeline " +
  "commit survives the artifact reader into the file's header", () => {
  const exp = ANNOTATE_HTML.indexOf('src="../viewer/sweep_export.js"');
  const app = ANNOTATE_HTML.indexOf('src="./app.js"');
  if (exp === -1) throw new Error("index.html does not load the point export");
  if (exp > app) throw new Error("app.js loads before the point export it renders");
  const doc = sweepFixture();
  doc.pipeline_commit = "0123456789abcdef";
  if (AA.readSweepArtifact(doc).pipelineCommit !== "0123456789abcdef") {
    throw new Error("readSweepArtifact dropped pipeline_commit");
  }
});

check("an accept numbered against a folder ahead of the projection takes a seq no " +
  "event on disk holds, on every adapter that writes", async () => {
  // The 2026-11-06 shape: the page's projection was built when the log ended
  // at 55; an agent has since proposed up to 62. Numbering off the projection
  // alone handed Jeff's accept seq 56, which a proposal already held.
  const proj = { built_from_events: [], stack_keys: [
    { proposals: [{ event_id: "proposal-0055-a-to", seq: 55 }] }] };
  for (let i = 1; i <= 55; i++) proj.built_from_events.push("e" + i);
  const proposal = { schema: "joby.tolerance_stack/feature-identity/v0", event_id: "proposal-0062-a-to",
    seq: 62, verdict: "proposed", direction: "to",
    stack_key: AA.topologyEdgeKey("t", "a"), geometry_key: { source_step_sha256: "f".repeat(64),
      face_id: 7, area_native2: 1, centroid_native: [0, 0, 0] } };
  // 56 is on disk too, so numbering off the projection alone collides here.
  const onDiskEvents = [{ event_id: "e55", seq: 55 }, { event_id: "proposal-0056-b-from", seq: 56 }, proposal];
  if (!AA.FsaAdapter) {
    vm.runInContext(fs.readFileSync(path.join(here, "storage", "fsa.js"), "utf8"), sandbox,
      { filename: "storage/fsa.js" });
  }
  if (!AA.HttpAdapter) {
    vm.runInContext(fs.readFileSync(path.join(here, "storage", "http.js"), "utf8"), sandbox,
      { filename: "storage/http.js" });
  }
  const memory = new AA.MemoryAdapter({ featureIdentityEvents: onDiskEvents });
  await memory.connect();
  // A file's name is not its seq: the live log has 0001_... holding seq 56.
  const files = { "README.md": { __file: true, text: "# not an event" },
    "0001_a_accepted.json": { __file: true, text: JSON.stringify(onDiskEvents[0]) },
    "0056_b_proposed.json": { __file: true, text: JSON.stringify(onDiskEvents[1]) },
    "0062_a_proposed.json": { __file: true, text: JSON.stringify(proposal) } };
  const fsa = new AA.FsaAdapter();
  fsa._state = AA.STATE.READY;
  fsa._rootHandle = fakeDirHandle({ data: { inbox: { "feature-identity": files } } });
  const http = new AA.HttpAdapter({ va: {}, writer: fsa });
  for (const [name, adapter] of [["memory", memory], ["fsa", fsa], ["http, folder granted", http]]) {
    const onDisk = await adapter.listFeatureIdentityEventSeqs();
    assertEqual(onDisk.slice().sort((a, b) => a - b), [55, 56, 62], name + " lists the folder's seqs");
    const plan = { accept: proposal, reject: [], supersedes: null };
    const events = AA.buildAnswerEvents(plan, { eventId: "annotate-1-a",
      seq: AA.nextEventSeq(proj, [], onDisk), createdAt: "2026-11-08T00:00:00Z",
      recordedBy: AA.humanActor("tester") });
    const taken = events.map((e) => e.seq).filter((seq) => onDisk.indexOf(seq) !== -1);
    assertEqual(taken, [], name + ": the accept took a seq the folder already holds");
    assertEqual(events.map((e) => e.seq), [63], name);
  }
  // The session's own write is on disk too, so a second answer goes past it.
  await memory.writeFeatureIdentityEvent("0063_a_accepted.json", { seq: 63 });
  assertEqual(AA.nextEventSeq(proj, [], await memory.listFeatureIdentityEventSeqs()), 64);
  // An absent folder lists nothing, rather than failing the write.
  const bare = new AA.FsaAdapter();
  bare._state = AA.STATE.READY;
  bare._rootHandle = fakeDirHandle({});
  assertEqual(await bare.listFeatureIdentityEventSeqs(), []);
});

check("a write reads the identity inbox once per page: the next seq, the log and the next " +
  "write's reads open only a file that is new since, and the installed meshes open no file", async () => {
  // Jeff's 101-file log was read three times per write -- at the grant, for
  // the next seq and to publish -- 2025 folder calls and 15-30 s on the pitch
  // plate (handoff a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_
  // while_it_waits). Event files are append-only and never rewritten.
  if (!AA.FsaAdapter) {
    vm.runInContext(fs.readFileSync(path.join(here, "storage", "fsa.js"), "utf8"), sandbox,
      { filename: "storage/fsa.js" });
  }
  let opened = 0;
  const counting = (tree) => ({
    kind: "directory",
    async getDirectoryHandle(name) {
      const sub = tree[name];
      if (!sub || typeof sub !== "object" || sub.__file) throw new Error("NotFoundError");
      return counting(sub);
    },
    async getFileHandle(name) {
      const leaf = tree[name];
      if (!leaf || !leaf.__file) throw new Error("NotFoundError");
      return { kind: "file", getFile: async () => { opened += 1; return { text: async () => leaf.text }; } };
    },
    async *entries() {
      for (const name of Object.keys(tree)) yield [name, tree[name].__file ? { kind: "file" } : { kind: "directory" }];
    },
  });
  const event = (seq) => ({ __file: true, text: JSON.stringify({ event_id: "e" + seq, seq }) });
  const inbox = { "README.md": { __file: true, text: "# not an event" } };
  for (let seq = 1; seq <= 5; seq++) inbox[String(seq).padStart(4, "0") + "_e.json"] = event(seq);
  const fsa = new AA.FsaAdapter();
  fsa._state = AA.STATE.READY;
  fsa._rootHandle = counting({ data: { inbox: { "feature-identity": inbox },
    meshes: { bb: { "provenance.json": { __file: true, text: "{}" } }, aa: {} } } });
  assertEqual((await fsa.listFeatureIdentityEventSeqs()).sort(), [1, 2, 3, 4, 5]);
  assertEqual(opened, 5, "the first read opens each event once");
  const log = await fsa.readFeatureIdentityLog();
  assertEqual([log.events.length, log.installed_meshes, opened], [5, ["aa", "bb"], 5],
    "the log after it opens nothing: not an event again, not a mesh's provenance");
  inbox["0006_e.json"] = event(6);
  assertEqual((await fsa.listFeatureIdentityEventSeqs()).sort(), [1, 2, 3, 4, 5, 6]);
  assertEqual(opened, 6, "an event written since is read, and only it");
  assertEqual((await fsa.readFeatureIdentityLog()).events.map((e) => e.seq), [1, 2, 3, 4, 5, 6]);

  // The served log names the files its events came from: the first read
  // opens it and the one file it does not name, and the log read back names
  // every file, for the page to carry on into the log it rewrites.
  opened = 0;
  const served = AA.servedLogDoc([1, 2, 3, 4, 5].map((seq) => ({ event_id: "e" + seq, seq })), [], null,
    Object.fromEntries([1, 2, 3, 4, 5].map((seq) => [String(seq).padStart(4, "0") + "_e.json", "e" + seq])));
  const primed = new AA.FsaAdapter();
  primed._state = AA.STATE.READY;
  primed._rootHandle = counting({ data: { inbox: { "feature-identity": inbox },
    projections: { viewer: { "feature-identity": { "log.json": { __file: true, text: JSON.stringify(served) } } } },
    meshes: {} } });
  assertEqual((await primed.listFeatureIdentityEventSeqs()).sort(), [1, 2, 3, 4, 5, 6]);
  assertEqual(opened, 2, "the served log, and the one event it does not name");
  const back = await primed.readFeatureIdentityLog();
  assertEqual([Object.keys(back[AA.SERVED_LOG_FILES_FIELD]).length, back[AA.SERVED_LOG_FILES_FIELD]["0006_e.json"]],
    [6, "e6"]);
  assertEqual(Object.keys(AA.servedLogDoc(back.events, [], null, back[AA.SERVED_LOG_FILES_FIELD])
    [AA.SERVED_LOG_FILES_FIELD]), ["0001_e.json", "0002_e.json", "0003_e.json", "0004_e.json", "0005_e.json", "0006_e.json"]);
});

check("a saved folder the browser never answers about: both apps' grant checks end as 'ask " +
  "again', a gesture's ask ends in the no-grant failure, and a write asks at once", async () => {
  // Measured 2026-11-30 in Jeff's Chrome after a restart: queryPermission on
  // the saved handle was still pending at 45 s, and the served pane, which
  // awaited it before reading anything, drew no part (handoff the_3d_pane_
  // loads_its_models_whether_or_not_the_browser_answers_about_the_folder).
  if (!AA.FsaAdapter) {
    vm.runInContext(fs.readFileSync(path.join(here, "storage", "fsa.js"), "utf8"), sandbox,
      { filename: "storage/fsa.js" });
  }
  if (!AA.HttpAdapter) {
    vm.runInContext(fs.readFileSync(path.join(here, "storage", "http.js"), "utf8"), sandbox,
      { filename: "storage/http.js" });
  }
  if (!VA.FsaAdapter) {
    vm.runInContext(fs.readFileSync(path.join(here, "..", "viewer", "storage", "fsa.js"), "utf8"), sandbox,
      { filename: "../viewer/storage/fsa.js" });
  }
  const hadTimers = [sandbox.setTimeout, sandbox.clearTimeout];
  sandbox.setTimeout = setTimeout;
  sandbox.clearTimeout = clearTimeout;
  const never = () => new Promise(() => {});
  let asked = 0;
  const silent = { kind: "directory", queryPermission: never,
    requestPermission: () => { asked += 1; return never(); } };
  const waits = [AA.FsaAdapter.PERMISSION_WAIT_MS, VA.FsaAdapter.PERMISSION_WAIT_MS];
  const kept = waits.map((w) => Object.assign({}, w));
  waits.forEach((w) => { w.query = 40; w.request = 60; });
  try {
    for (const [name, Fsa, S] of [["annotate", AA.FsaAdapter, AA.STATE], ["viewer", VA.FsaAdapter, VA.STATE]]) {
      const fsa = new Fsa();
      fsa._savedHandle = async () => silent;
      const state = await withTimeout(fsa.init(), 1000, name + ": init() waited on a check that never settles");
      assertEqual(state, S.NEEDS_REGRANT, name + ": an unanswered check is 'ask again', never granted");
      let thrown = null;
      await withTimeout(fsa.reconnect().catch((err) => { thrown = err; }), 1000,
        name + ": the gesture's ask waited on an answer that never comes");
      assertEqual([!!thrown, fsa.getState()], [true, S.NEEDS_REGRANT], name);
      if (name === "annotate") {
        assertEqual(AA.classifyBindFailure(thrown), AA.BIND_FAILURE_CLASSES[0],
          "the failed-write line reads an unanswered ask as the no-grant class");
      }
      // A check that is refused outright ends the same way.
      const refused = new Fsa();
      refused._savedHandle = async () => ({ queryPermission: () => Promise.reject(new Error("x")) });
      assertEqual(await refused.init(), S.NEEDS_REGRANT, name + ": a rejected check");
      const none = new Fsa();
      none._savedHandle = async () => null;
      assertEqual(await none.init(), S.DISCONNECTED, name + ": no saved handle");
    }
    // The write: a handle already known to need asking is asked at once (no
    // second look spending the click's activation), and the write ends.
    const writer = new AA.FsaAdapter();
    let looked = 0;
    writer._savedHandle = async () => { looked += 1; return silent; };
    await writer.init();
    const http = new AA.HttpAdapter({ va: {}, writer });
    asked = 0;
    let failed = null;
    await withTimeout(http.writeFeatureIdentityEvent("0001_x.json", { seq: 1 }).catch((err) => { failed = err; }),
      1000, "a write behind an unanswered grant never ended");
    assertEqual([looked, asked, AA.classifyBindFailure(failed)], [1, 1, AA.BIND_FAILURE_CLASSES[0]]);
  } finally {
    waits.forEach((w, i) => Object.assign(w, kept[i]));
    // The sandbox had no timers before this check; later checks keep that.
    if (hadTimers[0] === undefined) delete sandbox.setTimeout; else sandbox.setTimeout = hadTimers[0];
    if (hadTimers[1] === undefined) delete sandbox.clearTimeout; else sandbox.clearTimeout = hadTimers[1];
  }
});

check("ExecQueue: a write runs once the gate opens, never behind a command queued before it " +
  "that has not finished", async () => {
  // The pane opening its model (`isolate`) is one queue entry of 5-30 s; a
  // Keep posted meanwhile waited the whole of it before it began.
  const queue = new AA.ExecQueue();
  const early = queue.runAfterLoad(() => "kept");
  queue.enqueue(() => new Promise(() => {}));
  queue.markLoaded();
  const out = await Promise.race([early, new Promise((r) => setTimeout(() => r("waited"), 500))]);
  assertEqual(out, { ok: true, result: "kept" });
  const later = await Promise.race([queue.runAfterLoad(() => { throw new Error("no"); }),
    new Promise((r) => setTimeout(() => r("waited"), 500))]);
  assertEqual([later.ok, later.error && later.error.message], [false, "no"]);
  const failed = new AA.ExecQueue();
  const behind = failed.runAfterLoad(() => "ran");
  failed.markLoadFailed(new Error("load failed: x"));
  assertEqual((await behind).ok, false, "a load that failed fails the write loudly too");
});

// --- parts sit where the assembly puts them (handoff 2026-10-14) -------------

// A directory handle in memory, shaped like the File System Access one the
// FSA adapter walks -- so the listing below runs FsaAdapter's real code
// rather than a restatement of it.
function fakeDirHandle(tree) {
  return {
    kind: "directory",
    async getDirectoryHandle(name) {
      const sub = tree[name];
      if (!sub || typeof sub !== "object" || sub.__file) throw new Error("NotFoundError");
      return fakeDirHandle(sub);
    },
    async getFileHandle(name) {
      const leaf = tree[name];
      if (!leaf || !leaf.__file) throw new Error("NotFoundError");
      return { kind: "file", getFile: async () => ({ text: async () => leaf.text }) };
    },
    async *entries() {
      for (const name of Object.keys(tree)) {
        yield [name, tree[name].__file ? { kind: "file" } : { kind: "directory" }];
      }
    },
  };
}

function runDoc(runId, ts, mechanism) {
  const doc = { schema: "linkage-sweep/v1", run_id: runId, mechanism: { name: mechanism } };
  if (ts !== undefined) doc.ts = ts;
  return doc;
}

check("sweep latest is the newest run by its OWN ts, tie-broken by run id, on " +
  "every adapter that lists runs", async () => {
  // The case Jeff hit: two runs whose ids sort the other way round from when
  // they were published -- `s` beats `p1` alphabetically, P1 is newer.
  const unequal = {
    "vpa-pitch-s-20261001-203656": runDoc("vpa-pitch-s-20261001-203656", "2026-10-01T20:36:56Z", "vpa_pitch_chunk0_s"),
    "vpa-pitch-p1-20261001-203656": runDoc("vpa-pitch-p1-20261001-203656", "2026-10-01T20:36:58Z", "vpa_pitch_chunk0_p1"),
  };
  // ...and two published in the same second, where the run id decides.
  const equal = {
    "run-a": runDoc("run-a", "2026-10-02T00:00:00Z", "m_a"),
    "run-b": runDoc("run-b", "2026-10-02T00:00:00Z", "m_b"),
  };
  // A run with no readable `ts` is listed, last, rather than dropped.
  const undated = { "zz-undated": runDoc("zz-undated", undefined, "m_z") };
  const cases = [
    [unequal, ["vpa-pitch-p1-20261001-203656", "vpa-pitch-s-20261001-203656"]],
    [equal, ["run-b", "run-a"]],
    [Object.assign({}, unequal, equal, undated),
      ["run-b", "run-a", "vpa-pitch-p1-20261001-203656", "vpa-pitch-s-20261001-203656", "zz-undated"]],
  ];

  // The FSA adapter is not one of this runner's default files (it needs a
  // browser to do anything real), so it is loaded here, for its listing.
  if (!AA.FsaAdapter) {
    vm.runInContext(fs.readFileSync(path.join(here, "storage", "fsa.js"), "utf8"), sandbox,
      { filename: "storage/fsa.js" });
  }
  for (const [runs, want] of cases) {
    const entries = Object.keys(runs).map((id) => AA.sweepRunEntry(id, runs[id]));
    assertEqual(AA.orderSweepRuns(entries).map((r) => r.runId), want, "AA.orderSweepRuns");

    const memory = new AA.MemoryAdapter({ sweepRuns: runs });
    await memory.connect();
    const listed = await memory.listSweepRuns();
    assertEqual(listed.map((r) => r.runId), want, "the in-memory adapter");

    const files = {};
    for (const id of Object.keys(runs)) {
      files[id + ".json"] = { __file: true, text: JSON.stringify(runs[id]) };
    }
    files["notes.txt"] = { __file: true, text: "not a run" };
    const fsa = new AA.FsaAdapter();
    fsa._state = AA.STATE.READY;
    fsa._rootHandle = fakeDirHandle({ data: { inbox: { "linkage-sweeps": files } } });
    const fsaListed = await fsa.listSweepRuns();
    assertEqual(fsaListed.map((r) => r.runId), want, "the FSA adapter");
    // What the bar's picker names a run by comes with the listing.
    if (fsaListed.some((r) => r.runId.indexOf("vpa-pitch-p1") === 0 &&
        r.mechanism !== "vpa_pitch_chunk0_p1")) {
      throw new Error("the listing does not carry the run's mechanism: " + JSON.stringify(fsaListed));
    }
  }

  // The browser check's read harness lists runs too, and answers through the
  // same ordering rather than a copy of it.
  const harness = fs.readFileSync(path.join(here, "run_browser_check.mjs"), "utf8");
  const line = harness.split("\n").filter((l) => l.indexOf("P.listSweepRuns") !== -1)[0] || "";
  if (line.indexOf("AA.orderSweepRuns") === -1) {
    throw new Error("run_browser_check.mjs's listSweepRuns does not order through " +
      "AA.orderSweepRuns: " + line.trim());
  }
});

check("the placement rule: every recorded occurrence is drawn, a pathological " +
  "count is capped and says so, and a part with none says it is at its own origin", () => {
  const P = (tx) => [1, 0, 0, tx, 0, 1, 0, 0, 0, 0, 1, 0];
  const occ = AA.readMeshOccurrences(
    [{ sha256: "link" }, { sha256: "standalone" }, { sha256: "rivet" }],
    {
      link: { extraction: { product_name: "212956-005", instances: [
        { instance_name: "prd.1", instance_path: ["217755-001", "prd.1"], placement_world: P(1) },
        { instance_name: "prd.2", instance_path: ["217755-001", "prd.2"], placement_world: P(2) },
        { instance_name: "prd.3", instance_path: ["217755-001", "prd.3"], placement_world: P(3) },
        // A malformed placement is not an occurrence -- drawn nowhere rather
        // than drawn wrong.
        { instance_name: "prd.4", instance_path: ["217755-001", "prd.4"], placement_world: [1, 0, 0] },
      ] } },
      standalone: { extraction: {} },
      rivet: { extraction: { instances: Array.from({ length: AA.OCCURRENCE_DRAW_LIMIT + 6 }, (_, i) => (
        { instance_name: "r." + i, placement_world: P(i) })) } },
    });
  const link = AA.restPlacements(occ.byMesh.link);
  assertEqual(link.placements, [P(1), P(2), P(3)], "the tangential link is drawn at all three");
  assertEqual(link.keys, ["217755-001/prd.1", "217755-001/prd.2", "217755-001/prd.3"], "keyed by path");
  assertEqual(AA.assemblyPositionNote(link), null, "a part drawn everywhere it sits needs no note");

  const none = AA.restPlacements(occ.byMesh.standalone);
  assertEqual(none.placements.length, 0, "a standalone STEP records nothing");
  assertEqual(AA.assemblyPositionNote(none), AA.ASSEMBLY_POSITION_WORDS.none,
    "a part with no position says it is at its own origin");

  const rivet = AA.restPlacements(occ.byMesh.rivet);
  assertEqual([rivet.placements.length, rivet.total, rivet.capped],
    [AA.OCCURRENCE_DRAW_LIMIT, AA.OCCURRENCE_DRAW_LIMIT + 6, true], "a pathological count is capped");
  const capped = AA.assemblyPositionNote(rivet);
  if (capped.indexOf(String(AA.OCCURRENCE_DRAW_LIMIT)) === -1 || capped.indexOf(String(AA.OCCURRENCE_DRAW_LIMIT + 6)) === -1) {
    throw new Error("the capped note does not say how many of how many: " + capped);
  }
  for (const words of [AA.ASSEMBLY_POSITION_WORDS.none, capped]) {
    assertNoCommandOrPath(words, "a part's position note");
    assertNothingBanned(words, "a part's position note");
  }
});

check("sweep: a body carries what is recorded INSIDE its matched occurrence -- " +
  "the deepest enclosing claim wins, a listed claim beats an inherited one, " +
  "and a sibling path is not inside", () => {
  const I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
  const o = (mesh, key) => ({ mesh, key, instance_name: key.split("/").pop(), placement: I });
  const all = [
    o("plate", "r/plate.3"),
    o("bushing", "r/plate.3/bushing.1"),
    o("bushing", "r/plate.3/bushing.2"),
    // `plate.30` is a sibling whose name merely starts the same way.
    o("decoy", "r/plate.30/x.1"),
    o("link", "r/plate.3/link.1"),
    o("bearing", "r/plate.3/link.1/bearing.1"),
    o("listed", "r/plate.3/listed.1"),
    // A DIFFERENT mesh at exactly the plate's own path: the same occurrence.
    o("variant", "r/plate.3"),
  ];
  const claims = [
    { sha256: "plate", key: "r/plate.3", subject: "pitch_plate", part: "plate" },
    { sha256: "link", key: "r/plate.3/link.1", subject: "pitch_link", part: "link" },
    { sha256: "listed", key: "r/plate.3/listed.1", subject: "blade", part: "listed" },
  ];
  const carried = AA.sweepCarriedOccurrences(all, claims);
  const got = carried.map((c) => [c.sha256, c.key, c.subject, c.inside]);
  assertEqual(got, [
    ["bushing", "r/plate.3/bushing.1", "pitch_plate", true],
    ["bushing", "r/plate.3/bushing.2", "pitch_plate", true],
    ["bearing", "r/plate.3/link.1/bearing.1", "pitch_link", true],
    ["variant", "r/plate.3", "pitch_plate", false],
  ], "what each body carries");
  if (!AA.occurrenceWithin("a/b.3/c", "a/b.3") || AA.occurrenceWithin("a/b.30", "a/b.3")) {
    throw new Error("occurrenceWithin reads a name prefix instead of a path");
  }
});

check("sweep: a part the topology puts in a body rides it -- one recorded position " +
  "needs no choosing, several are narrowed by the deepest shared path and a tie is " +
  "a refusal, and a riding row moves with its body's pose", () => {
  const o = (key) => ({ key, instance_name: key.split("/").pop() });
  const claims = [{ key: "r/p/asm.3/P1.1/piston.1" }];
  assertEqual(AA.sweepRideChoice([o("r/asm.3/head.1")], claims).chosen.map((c) => c.key),
    ["r/asm.3/head.1"], "one position needs no choosing");
  assertEqual(AA.sweepRideChoice([o("r/asm.3/head.1")], []).chosen, [],
    "a body with nothing placed has nothing to ride");
  const several = AA.sweepRideChoice([o("r/p/asm.3/bolt.1"), o("r/p/other.7/bolt.2")], claims);
  assertEqual(several.chosen.map((c) => c.key), ["r/p/asm.3/bolt.1"],
    "the one recorded beside the body's own part wins");
  const tie = AA.sweepRideChoice([o("r/a.1/bolt.1"), o("r/b.2/bolt.2")], claims);
  assertEqual([tie.chosen.length, typeof tie.reason], [0, "string"], "no shared path is a refusal, said in words");
  const P = (tx) => [1, 0, 0, tx, 0, 1, 0, 0, 0, 0, 1, 0];
  const occ = AA.readMeshOccurrences([{ sha256: "head" }], { head: { extraction: { instances: [
    { instance_name: "head.1", instance_path: ["r", "asm.3", "head.1"], placement_world: P(5) }] } } });
  const drawn = AA.sweepDrawPlan([{ subject: "pitch_plate", part: "head", sha256: "head", state: "rides",
    placements: [{ key: "r/asm.3/head.1", placement: P(5) }] }], occ);
  const m = AA.sweepMeshMatrices(drawn.plan.head,
    { poses: { pitch_plate: { quaternion: [0, 0, 0, 1], translation: [0, 0, 9] } } });
  assertEqual([m[0][3], m[0][11]], [5, 9], "a riding part carries the body's pose");
});

check("sweep: the draw plan moves only what the run owns -- a mesh moved at one " +
  "occurrence keeps its others still, and a matched occurrence the mesh does " +
  "not record is drawn too", () => {
  const P = (tx) => [1, 0, 0, tx, 0, 1, 0, 0, 0, 0, 1, 0];
  const occ = AA.readMeshOccurrences([{ sha256: "arm" }, { sha256: "link" }, { sha256: "hub" }], {
    arm: { extraction: { instances: [
      { instance_name: "arm.1", instance_path: ["r", "arm.1"], placement_world: P(10) },
      { instance_name: "arm.2", instance_path: ["r", "arm.2"], placement_world: P(20) },
    ] } },
    link: { extraction: { instances: [
      { instance_name: "link.2", instance_path: ["r", "link.2"], placement_world: P(40) },
    ] } },
    hub: { extraction: { instances: [
      { instance_name: "hub.1", instance_path: ["r", "hub.1"], placement_world: P(0) },
    ] } },
  });
  const rows = [
    { subject: "base", part: "hub", sha256: "hub", state: "ground",
      placements: [{ key: "r/hub.1", placement: P(0) }] },
    { subject: "blade", part: "pitch_arm", sha256: "arm", state: "matched",
      placements: [{ key: "r/arm.1", placement: P(10) }] },
    // Blade 1's link: recorded on ANOTHER mesh's provenance, matched by
    // geometry -- so it is not one of this mesh's own occurrences.
    { subject: "pitch_link", part: "pitch_link", sha256: "link", state: "matched",
      placements: [{ key: "r/link.1", placement: P(30) }] },
    { subject: "blade", part: "blade_root", sha256: "nothing", state: "refused" },
  ];
  const drawn = AA.sweepDrawPlan(rows, occ);
  assertEqual(Object.keys(drawn.plan).sort(), ["arm", "link"], "only meshes something moves are planned");
  assertEqual(drawn.plan.arm.map((e) => [e.key, e.subject]),
    [["r/arm.1", "blade"], ["r/arm.2", null]], "the arm moves at blade 1 and stays put at blade 2");
  assertEqual(drawn.plan.link.map((e) => [e.key, e.subject]),
    [["r/link.2", null], ["r/link.1", "pitch_link"]], "the link's own slot stays, the matched one moves");

  const frame = {
    poses: { blade: { quaternion: [0, 0, 0, 1], translation: [0, 5, 0] } },
    links: { pitch_link: { quaternion: [0, 0, 0, 1], translation: [0, 0, 7] } },
  };
  const arm = AA.sweepMeshMatrices(drawn.plan.arm, frame);
  assertEqual([arm[0][3], arm[0][7], arm[1][3], arm[1][7]], [10, 5, 20, 0],
    "the moving occurrence carries the pose; the still one is its own placement");
  const link = AA.sweepMeshMatrices(drawn.plan.link, frame);
  assertEqual([link[0][11], link[1][3], link[1][11]], [0, 30, 7], "a link rides its reconstructed pose");
});

// --- one declared occurrence, and a model that reuses another's ids --------
// (handoff model_v2_is_the_end_stop_linkage_in_five_bodies_and_the_nav_
// switches_models, 2026-11-08)

check("a part that declares an occurrence is drawn there alone -- its own record, " +
  "or another mesh's record at that path -- and a part that declares none keeps " +
  "every occurrence", () => {
  const P = (tx) => [1, 0, 0, tx, 0, 1, 0, 0, 0, 0, 1, 0];
  const occ = AA.readMeshOccurrences(
    [{ sha256: "arm", part_id: "m_arm" }, { sha256: "link", part_id: "m_link" },
     { sha256: "instr", part_id: "m_instr" }, { sha256: "hub", part_id: "m_hub" }], {
    arm: { extraction: { instances: [
      { instance_name: "arm.1", instance_path: ["r", "b.1", "arm.1"], placement_world: P(10) },
      { instance_name: "arm.1", instance_path: ["r", "b.2", "arm.1"], placement_world: P(20) },
    ] } },
    link: { extraction: { instances: [
      { instance_name: "link.2", instance_path: ["r", "link.2"], placement_world: P(40) },
    ] } },
    instr: { extraction: { instances: [
      { instance_name: "link.1", instance_path: ["r", "link.1"], placement_world: P(30) },
    ] } },
    hub: { extraction: { instances: [
      { instance_name: "hub.1", instance_path: ["r", "hub.1"], placement_world: P(0) },
    ] } },
  });
  const meshes = [{ sha256: "arm", part_id: "m_arm" }, { sha256: "link", part_id: "m_link" },
    { sha256: "instr", part_id: "m_instr" }, { sha256: "hub", part_id: "m_hub" }];
  const aliases = [{ topology_part: "pitch_arm", mesh_part_id: "m_arm" },
    { topology_part: "pitch_link", mesh_part_id: "m_link" },
    { topology_part: "hub", mesh_part_id: "m_hub" }];
  const topology = { parts: [
    { id: "pitch_arm", occurrence: "r/b.1/arm.1" },
    { id: "pitch_link", occurrence: "r/link.1" },
    { id: "hub" },
  ] };
  const pins = AA.occurrencePins(topology, meshes, aliases);
  assertEqual(pins, { arm: ["r/b.1/arm.1"], link: ["r/link.1"] }, "each declared part, by its mesh");
  const pinned = AA.pinnedOccurrences(occ, pins);
  assertEqual(AA.restPlacements(pinned.byMesh.arm).placements, [P(10)], "the arm at blade 1 alone");
  assertEqual(AA.restPlacements(pinned.byMesh.link).placements, [P(30)],
    "the design link at the path the instrumented mesh records");
  assertEqual(pinned.byMesh.link[0].mesh, "link", "drawn with the design mesh");
  assertEqual(AA.restPlacements(pinned.byMesh.hub).placements, [P(0)], "an undeclared part keeps its own");
  assertEqual(pinned.all.map((o) => o.mesh + " " + o.key).sort(),
    ["arm r/b.1/arm.1", "hub r/hub.1", "instr r/link.1"],
    "the pinned meshes' other records are gone from the candidates; another mesh's stay");
  assertEqual(AA.pinnedOccurrences(occ, {}), occ, "no declaration, the table untouched");
  const lost = AA.pinnedOccurrences(occ, { arm: "r/b.9/arm.1" });
  assertEqual(AA.assemblyPositionNote(AA.restPlacements(lost.byMesh.arm)),
    AA.ASSEMBLY_POSITION_WORDS.none, "a path nothing records is said, not drawn somewhere");
  // Two parts that are one mesh at two places (v2's two NAS77A3 flanged
  // bushings): both are pinned and both drawn, not the last one read.
  const twins = { parts: [{ id: "arm_one", occurrence: "r/b.1/arm.1" },
    { id: "arm_two", occurrence: "r/b.2/arm.1" }] };
  const twinAliases = [{ topology_part: "arm_one", mesh_part_id: "m_arm" },
    { topology_part: "arm_two", mesh_part_id: "m_arm" }];
  const twinPins = AA.occurrencePins(twins, meshes, twinAliases);
  assertEqual(twinPins, { arm: ["r/b.1/arm.1", "r/b.2/arm.1"] }, "one mesh, both its declared places");
  assertEqual(AA.restPlacements(AA.pinnedOccurrences(occ, twinPins).byMesh.arm).placements,
    [P(10), P(20)], "and the mesh drawn at both");
  // ...and each PART at its own one (a_take_on_a_lug_feature_binds_that_
  // lugs_own_face): the mesh is drawn at both, a part is measured at its own.
  const lugs = { parts: [{ id: "arm_one", occurrence: "r/b.1/arm.1" },
    { id: "bearing_two", occurrence: "r/b.2/arm.1" },
    { id: "race_two", parent: "bearing_two" },
    { id: "loose_three" }, { id: "hub" }] };
  const lugAliases = twinAliases.concat([{ topology_part: "bearing_two", mesh_part_id: "m_arm" },
    { topology_part: "race_two", mesh_part_id: "m_arm" }, { topology_part: "loose_three", mesh_part_id: "m_arm" },
    { topology_part: "hub", mesh_part_id: "m_hub" }]);
  const lugOcc = AA.pinnedOccurrences(occ, AA.occurrencePins(lugs, meshes, lugAliases));
  assertEqual(AA.partOccurrence(lugs, "race_two", meshes, lugAliases), "r/b.2/arm.1",
    "a race is at its same-mesh bearing's place");
  assertEqual(AA.partPlacements(lugs, "arm_one", meshes, lugAliases, lugOcc), [P(10)]);
  assertEqual(AA.partPlacements(lugs, "race_two", meshes, lugAliases, lugOcc), [P(20)]);
  assertEqual(AA.partPlaced(lugs, "loose_three", meshes, lugAliases), false,
    "on a shared mesh with nothing declared: either slot could be its");
  assertEqual(AA.partPlacements(lugs, "loose_three", meshes, lugAliases, lugOcc), [],
    "and nothing is ranked against a slot that may be another part's");
  assertEqual(AA.partPlaced(lugs, "hub", meshes, lugAliases), true, "alone on its mesh");
  assertEqual(AA.partPlacements(lugs, "hub", meshes, lugAliases, lugOcc), [P(0)]);
  const otherMesh = { parts: [{ id: "link", occurrence: "r/link.1" }, { id: "arm_in_link", parent: "link" }] };
  const otherAliases = [{ topology_part: "link", mesh_part_id: "m_link" },
    { topology_part: "arm_in_link", mesh_part_id: "m_arm" }];
  assertEqual(AA.partOccurrence(otherMesh, "arm_in_link", meshes, otherAliases), null,
    "a parent on another mesh is not this part's place");
  const ref = { edgeId: "e", direction: "to", sha256: "arm" };
  const refTopology = { parts: lugs.parts, nodes: [{ id: "n", parts: ["hub", "race_two"] }],
    edges: [{ id: "e", from: "x", to: "n" }] };
  assertEqual(AA.referencePart(refTopology, ref, meshes, lugAliases), "race_two",
    "the reference's own part, by its end and its mesh");
  const dims = { nodes: [{ id: "axis", parts: ["plate"] }, { id: "lug", parts: ["plate"] },
    { id: "pin", parts: ["bushing"] }, { id: "holes", face: { part: "hub", surface: "cylindrical" }, parts: ["hub", "mount"] },
    { id: "studs", parts: ["mount"] }],
    edges: [{ id: "radius", from: "axis", to: "lug" }, { id: "fit", from: "pin", to: "lug" },
      { id: "clocking", from: "holes", to: "studs" }] };
  assertEqual(AA.edgeWithinOnePart(dims, "radius"), true, "a lug bore placed from its own spindle bore");
  assertEqual(AA.edgeWithinOnePart(dims, "fit"), false);
  assertEqual(AA.edgeWithinOnePart(dims, "clocking"), false, "a declared face part decides, as the pick does");
  assertEqual(AA.edgeWithinOnePart(dims, "nowhere"), false);
  // A dimension of one part ending on a node two parts share, the other part named first.
  const shared = { parts: [{ id: "plate" }, { id: "body" }, { id: "asm" }, { id: "kid", parent: "asm" }],
    nodes: [{ id: "axis", parts: ["plate"] }, { id: "pattern", parts: ["body", "plate"] }],
    edges: [{ id: "pilot_to_holes", kind: "structural", part: "plate", from: "axis", to: "pattern" },
      { id: "asm_dim", kind: "structural", part: "asm", from: "axis", to: "pattern" }] };
  assertEqual(AA.edgeWithinOnePart(shared, "pilot_to_holes"), true,
    "the plate's own dimension, though the pattern node names the body first");
  assertEqual(AA.edgeWithinOnePart(shared, "asm_dim"), false, "an assembly's dimension runs between its parts");
});

check("a topology that declares occurrences is drawn alone: its own parts' meshes, " +
  "and every other open mesh hidden; one that declares none keeps its context", () => {
  const meshes = [{ sha256: "arm", part_id: "m_arm" }, { sha256: "hub", part_id: "m_hub" },
    { sha256: "bolt", part_id: "m_bolt" }, { sha256: "blade2", part_id: "m_blade2" }];
  const aliases = [{ topology_part: "pitch_arm", mesh_part_id: "m_arm" },
    { topology_part: "hub", mesh_part_id: "m_hub" }];
  const model = { parts: [{ id: "pitch_arm", occurrence: "r/b.1/arm.1" }, { id: "hub" },
    { id: "no_mesh_part" }] };
  const alone = AA.modelAloneShas(model, meshes, aliases);
  assertEqual(alone, ["arm", "hub"], "every part with a mesh, declared or not");
  assertEqual(AA.modelAloneHides(["arm", "hub", "bolt", "blade2"], alone), ["bolt", "blade2"],
    "the context goes");
  const v1 = { parts: [{ id: "pitch_arm" }, { id: "hub" }] };
  assertEqual(AA.modelAloneShas(v1, meshes, aliases), null, "no declaration, not alone");
  assertEqual(AA.modelAloneHides(["arm", "bolt"], null), [], "and nothing hidden");
  assertEqual(AA.modelAloneShas(null, meshes, aliases), null, "no topology, not alone");
});

// An assembly whose members are drawn by meshes of their own is drawn by them
// (an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d): v2's
// pitch link is its machined link and two bearings, each race a solid of its
// bearing's mesh; the plate assembly's mesh holds more than its members.
function coveredFixture() {
  const meshes = ["link_asm", "link", "brg", "plate_asm", "plate", "bush", "arm"]
    .map((id) => ({ sha256: "s_" + id, part_id: "m_" + id }));
  const aliases = [
    { topology_part: "pitch_link", mesh_part_id: "m_link_asm" },
    { topology_part: "machined", mesh_part_id: "m_link" },
    { topology_part: "bearing_a", mesh_part_id: "m_brg" },
    { topology_part: "bearing_b", mesh_part_id: "m_brg" },
    { topology_part: "race_a_out", mesh_part_id: "m_brg" },
    { topology_part: "race_a_in", mesh_part_id: "m_brg" },
    { topology_part: "plate_asm", mesh_part_id: "m_plate_asm" },
    { topology_part: "plate", mesh_part_id: "m_plate" },
    { topology_part: "bush", mesh_part_id: "m_bush" },
    { topology_part: "arm", mesh_part_id: "m_arm" },
  ];
  const topology = { parts: [
    { id: "pitch_link", occurrence: "r/link.1" },
    { id: "machined", parent: "pitch_link", occurrence: "r/link.1" },
    { id: "bearing_a", parent: "pitch_link" }, { id: "bearing_b", parent: "pitch_link" },
    { id: "race_a_out", parent: "bearing_a" }, { id: "race_a_in", parent: "bearing_a" },
    { id: "plate_asm" }, { id: "plate", parent: "plate_asm" }, { id: "bush", parent: "plate_asm" },
    { id: "arm" },
  ] };
  const leavesOf = { s_link_asm: 3, s_link: 1, s_brg: 1, s_plate_asm: 10, s_plate: 1, s_bush: 1, s_arm: 1 };
  return { meshes, aliases, topology, leavesOf };
}

check("an assembly whose members' own meshes hold every leaf its mesh does is drawn by them " +
  "alone; one they cover in part, or a bearing whose races are its own solids, by its own", () => {
  const f = coveredFixture();
  assertEqual(AA.coveredAssemblies(f.topology, f.meshes, f.aliases, f.leavesOf), { pitch_link: true },
    "the link's three leaves are its link and two bearings; the plate's ten are not its two");
  assertEqual(AA.modelAloneShas(f.topology, f.meshes, f.aliases, f.leavesOf),
    ["s_link", "s_brg", "s_plate_asm", "s_plate", "s_bush", "s_arm"],
    "the model draws the link's members and not its mesh; the plate assembly keeps its own");
  assertEqual(AA.modelAloneShas(f.topology, f.meshes, f.aliases).indexOf("s_link_asm"), 0,
    "no leaf counts read yet: every mesh is drawn");
  const unknown = Object.assign({}, f.leavesOf, { s_brg: null });
  assertEqual(AA.coveredAssemblies(f.topology, f.meshes, f.aliases, unknown), {},
    "a member whose count nobody recorded drops nothing");
  const extra = JSON.parse(JSON.stringify(f.topology));
  extra.parts.push({ id: "pin", parent: "pitch_link" });
  assertEqual(AA.coveredAssemblies(extra, f.meshes, f.aliases, f.leavesOf), {},
    "a member with no mesh of its own leaves the assembly's mesh to draw it");
});

check("the meshes that draw a part: a covered assembly's are its members', by its id or its " +
  "mesh; every other part's, its own", () => {
  const f = coveredFixture();
  const shas = (id) => AA.drawnMeshesFor(f.topology, id, f.meshes, f.aliases, f.leavesOf)
    .map((m) => m.sha256);
  assertEqual(shas("pitch_link"), ["s_link", "s_brg"], "the machined link and the bearings' one mesh");
  assertEqual(shas("s_link_asm"), ["s_link", "s_brg"], "named by its sha, the same");
  assertEqual(shas("bearing_a"), ["s_brg"]);
  assertEqual(shas("race_a_in"), ["s_brg"], "a race is drawn by its bearing's mesh");
  assertEqual(shas("plate_asm"), ["s_plate_asm"], "covered in part: its own mesh");
  assertEqual(shas("s_arm"), ["s_arm"]);
  assertEqual(shas("nothing"), [], "nothing resolves, nothing drawn");
});

check("a sweep carries a member pinned at its assembly's own path with the assembly's pose, " +
  "though only the pinned table records it there", () => {
  const occ = AA.readMeshOccurrences([{ sha256: "asm" }, { sha256: "link" }, { sha256: "inst" }], {
    asm: { extraction: { product_is_assembly: true, n_leaf_descendants: 3, instances: [] } },
    link: { extraction: { instances: [
      { instance_name: "link.1", instance_path: ["r", "other.2", "link.1"], placement_world: AA.IDENTITY_PLACEMENT.slice() }] } },
    inst: { extraction: { instances: [
      { instance_name: "slot.1", instance_path: ["r", "slot.1"], placement_world: AA.IDENTITY_PLACEMENT.slice() }] } },
  });
  assertEqual(occ.leavesOf, { asm: 3, link: 1, inst: 1 },
    "an assembly's leaf count as recorded; a part's mesh is one leaf");
  const pinned = AA.pinnedOccurrences(occ, { asm: ["r/slot.1"], link: ["r/slot.1"] });
  assertEqual(pinned.leavesOf, occ.leavesOf, "the pinned table keeps the counts");
  const rows = [{ subject: "pitch_link", part: "pitch_link", sha256: "asm", state: "matched",
    placements: [{ key: "r/slot.1", placement: AA.IDENTITY_PLACEMENT.slice() }] }];
  const drawn = AA.sweepDrawPlan(rows, pinned);
  const link = drawn.carried.filter((c) => c.sha256 === "link");
  assertEqual(link.map((c) => [c.key, c.subject, c.inside]), [["r/slot.1", "pitch_link", false]],
    "the machined link rides the link's pose, at the link's own path");
  assertEqual(drawn.plan.link.map((e) => [e.key, e.subject]), [["r/slot.1", "pitch_link"]]);
});

check("under a topology that declares occurrences, a mesh only carried inside a " +
  "moving occurrence is drawn where it is carried; with none declared it keeps its " +
  "still places", () => {
  const P = (tx) => [1, 0, 0, tx, 0, 1, 0, 0, 0, 0, 1, 0];
  const occ = AA.readMeshOccurrences([{ sha256: "tl" }, { sha256: "inner" }], {
    tl: { extraction: { instances: [
      { instance_name: "tl.1", instance_path: ["r", "tl.1"], placement_world: P(1) },
      { instance_name: "tl.2", instance_path: ["r", "tl.2"], placement_world: P(2) },
    ] } },
    inner: { extraction: { instances: [
      { instance_name: "in.1", instance_path: ["r", "tl.1", "in.1"], placement_world: P(1) },
      { instance_name: "in.1", instance_path: ["r", "tl.2", "in.1"], placement_world: P(2) },
    ] } },
  });
  const rows = [{ subject: "tan_link", part: "tan_link", sha256: "tl", state: "matched",
    placements: [{ key: "r/tl.1", placement: P(1) }] }];
  const free = AA.sweepDrawPlan(rows, occ);
  assertEqual(free.plan.inner.map((e) => [e.key, e.subject]),
    [["r/tl.1/in.1", "tan_link"], ["r/tl.2/in.1", null]], "every recorded place, as before");
  const pinned = AA.sweepDrawPlan(rows, AA.pinnedOccurrences(occ, { tl: "r/tl.1" }));
  assertEqual(pinned.plan.tl.map((e) => [e.key, e.subject]), [["r/tl.1", "tan_link"]],
    "the declared link, once");
  assertEqual(pinned.plan.inner.map((e) => [e.key, e.subject]), [["r/tl.1/in.1", "tan_link"]],
    "what rides inside it, once");
});

check("a model that reuses another's ids reads that model's record on every edge " +
  "both have, under its own id, both ends and this session's events with it", () => {
  const key = (t, e) => AA.topologyEdgeKey(t, e);
  const projection = { staleness: {}, stack_keys: [
    { stack_key: key("v1", "shared"), bindings: [{ event_id: "a", direction: "from" },
      { event_id: "b", direction: "to" }] },
    { stack_key: key("v1", "only_v1"), bindings: [{ event_id: "c", direction: "from" }] },
    { stack_key: key("v2", "shared"), bindings: [{ event_id: "d", direction: "to" }] },
  ] };
  const v2 = { id: "v2", ids_from: "v1",
    edges: [{ id: "shared" }, { id: "new_edge" }] };
  const read = AA.identityReadThrough(projection, v2);
  const shared = AA.findBindingRecord(read, key("v2", "shared"));
  assertEqual(shared.bindings.map((b) => b.event_id), ["a", "b"],
    "v1's record answers for v2, both ends, and a stray v2 row on a shared id does not hide it");
  assertEqual(shared.read_from, "v1", "and says where from");
  assertEqual(AA.findBindingRecord(read, key("v2", "only_v1")), null, "an edge v2 lacks reads nothing");
  assertEqual(AA.findBindingRecord(read, key("v2", "new_edge")), null, "a new edge is unbound");
  assertEqual(projection.stack_keys.length, 3, "the projection itself is not edited");
  assertEqual(AA.identityReadThrough(projection, { id: "v1", edges: [] }), projection,
    "a topology with no ids_from gets the projection back");
  assertEqual(AA.topologyIdsFrom(v2), "v1");
});

check("an event on an id a model shares with the model it reuses ids from is written " +
  "on that model's key; an id only it has keeps its own", () => {
  const v1 = { id: "v1", ids_from: null, edges: [{ id: "shared" }] };
  const v2 = { id: "v2", ids_from: "v1", edges: [{ id: "shared" }, { id: "new_edge" }] };
  assertEqual(AA.identityKey(v2, "shared", [v2, v1]), AA.topologyEdgeKey("v1", "shared"));
  assertEqual(AA.identityKey(v2, "new_edge", [v2, v1]), AA.topologyEdgeKey("v2", "new_edge"));
  assertEqual(AA.identityKey(v1, "shared", [v2, v1]), AA.topologyEdgeKey("v1", "shared"),
    "a model with no ids_from writes its own");
  assertEqual(AA.identityKey(v2, "shared", [v2]), AA.topologyEdgeKey("v2", "shared"),
    "the source model absent from the projection: its own key, never a guess");
});

check("a run published against the model the open one reuses ids from plays on the " +
  "open one -- unless a kinematic study opened it", () => {
  const v2 = { id: "v2", ids_from: "v1" };
  assertEqual(AA.sweepPlaysOn("v1", false, v2), "v2", "plays on v2");
  assertEqual(AA.sweepPlaysOn("v1", true, v2), "v1", "a study's run stays on the study's model");
  assertEqual(AA.sweepPlaysOn("v1", false, { id: "other", ids_from: null }), "v1", "unrelated: unchanged");
  assertEqual(AA.sweepPlaysOn("v1", false, null), "v1", "nothing open: unchanged");
  assertEqual(AA.sweepPlaysOn(null, false, v2), null, "a run that names none stays none");
});

check("a pick resolves to the part's own (sha256, face id) whichever occurrence " +
  "it lands on, so the event it writes is the one it always wrote", () => {
  const sha = AA.FIXTURES.demoSha;
  const record = AA.FIXTURES.meshManifests[sha].faces[0];
  // What scene.pick returns on the part itself (occurrence 0, the only
  // answer before parts were placed) and on its second drawn occurrence.
  const onPart = { sha256: sha, faceId: 0, record, occurrence: 0 };
  const onRepeat = { sha256: sha, faceId: 0, record, occurrence: 1 };
  const build = (pick) => AA.buildBoundEvent({
    eventId: "e", seq: 1, createdAt: "2026-10-14T00:00:00Z", recordedBy: "test",
    stackKey: AA.topologyEdgeKey("demo_system", "demo_edge_untraced"),
    geometryKey: AA.geometryKeyOfPick(pick), direction: AA.DIRECTIONS[0],
  });
  assertEqual(build(onRepeat), build(onPart), "the event from a pick on a repeat");
  // ...and it is the key the fixture's existing binding already carries, i.e.
  // part-local -- the manifest's own centroid, not a placed one.
  const existing = AA.FIXTURES.featureIdentityProjection.stack_keys[0].bindings[0].geometry_key;
  assertEqual(build(onRepeat).geometry_key, existing, "the part-local key");
  // The same face on two occurrences is ONE face: clicking it on the other
  // occurrence toggles the pick off rather than selecting it again.
  assertEqual(AA.planPickToggle(onPart, onRepeat).action, "clear",
    "the same face, picked on another occurrence");
});

// --- the model layer (handoff the_model_is_drawn_in_the_scene) -------------
//
// model_layer.js decides where every node's dot is and which frame every line
// is drawn in; the scene only draws. So the rules are held here, on small
// hand-built inputs whose answers can be worked by hand.

// A tube about +Z: inner radius 40, outer 50, from z = 0 to z = 20, as quads
// split into triangles -- the shape of the tangential-link mount, a hollow ring
// round the spindle. Every wall is its own run of vertices (a mesh's vertices
// are per face), so a cut is connected only by position.
function modelRingMesh(segments) {
  const n = segments || 32;
  const positions = [];
  const indices = [];
  const wall = (r0, z0, r1, z1) => {
    const base = positions.length / 3;
    for (let i = 0; i <= n; i++) {
      const t = (i / n) * 2 * Math.PI;
      positions.push(r0 * Math.cos(t), r0 * Math.sin(t), z0, r1 * Math.cos(t), r1 * Math.sin(t), z1);
    }
    for (let i = 0; i < n; i++) {
      const a = base + i * 2, b = a + 1, c = a + 2, d = a + 3;
      indices.push(a, c, b, b, c, d);
    }
  };
  wall(40, 0, 40, 20);  // inner wall
  wall(50, 0, 50, 20);  // outer wall
  wall(40, 0, 50, 0);   // bottom
  wall(40, 20, 50, 20); // top
  return { positions: new Float32Array(positions), indices: new Uint32Array(indices) };
}

const MODEL_TOPOLOGY = {
  id: "model_demo",
  parts: [{ id: "ring" }, { id: "boss" }, { id: "rod" }, { id: "ghostpart" }],
  bodies: [
    { id: "ground", parts: ["ring", "ghostpart"] },
    { id: "carrier", parts: ["boss"] },
    { id: "rodlink", kind: "link", parts: ["rod"] },
  ],
  nodes: [
    { id: "ring_base", parts: ["ring"] },
    { id: "ring_seat", parts: ["ring"] },
    { id: "ring_top", parts: ["ring"] },
    { id: "boss_bore", parts: ["boss"] },
    { id: "rod_lower", parts: ["rod"] },
    { id: "rod_upper", parts: ["rod"] },
    { id: "unmeshed", parts: ["ghostpart"] },
  ],
  edges: [
    // Authored out of stack order on purpose: the ladder follows the edges.
    { id: "seat_to_top", kind: "structural", part: "ring", from: "ring_seat", to: "ring_top" },
    { id: "base_to_seat", kind: "structural", part: "ring", from: "ring_base", to: "ring_seat" },
    { id: "rod_length", kind: "structural", part: "rod", from: "rod_lower", to: "rod_upper" },
    { id: "rod_to_ring", kind: "gap", from: "ring_top", to: "rod_lower" },
    { id: "rod_to_boss", kind: "gap", from: "rod_upper", to: "boss_bore" },
    { id: "ghost_to_base", kind: "structural", part: "ghostpart", from: "unmeshed", to: "ring_base" },
  ],
};

function modelRingSection() {
  const ring = modelRingMesh();
  const bias = AA.readAnchorBias(MODEL_TOPOLOGY);
  return { bias, section: AA.modelPartSection(ring.positions, ring.indices, null, bias) };
}

function modelDemoAnchors(extra) {
  const { bias, section } = modelRingSection();
  return AA.modelAnchors(Object.assign({
    topology: MODEL_TOPOLOGY, bias,
    linkEnds: { rod_lower: { joint: "rodlink", end: "point_a_world" },
      rod_upper: { joint: "rodlink", end: "point_b_world" } },
    parts: {
      ring: { subject: "ground", section, origin: [0, 0, 0] },
      boss: { subject: "carrier", section: null, origin: [5, 5, 5], why: AA.MODEL_ORIGIN_WHY.noCut },
      rod: { subject: "rodlink", section: null, origin: [0, 0, 0] },
      ghostpart: { subject: null, section: null, origin: [0, 0, 0], why: AA.MODEL_ORIGIN_WHY.noMesh },
    },
    bound: { boss_bore: [10, 0, 30] },
  }, extra || {}));
}

check("model: a topology's anchor_bias is read, and an unreadable one is the default and says so", () => {
  const d = AA.readAnchorBias({ id: "t" });
  assertEqual([d.bias, d.stack, d.biasAxis, d.biasSign, d.stackAxis, d.normalAxis, d.problem],
    ["+x", "z", 0, 1, 2, 1, null], "the default is Jeff's +X bias over a Z stack, cut by XZ");
  const authored = AA.readAnchorBias({ topology: { anchor_bias: { bias: "-y", stack: "x" } } });
  assertEqual([authored.biasAxis, authored.biasSign, authored.stackAxis, authored.normalAxis],
    [1, -1, 0, 2], "an authored bias, read off the projection's verbatim document");
  const bad = AA.readAnchorBias({ anchor_bias: { bias: "+z", stack: "z" } });
  assertEqual([bad.bias, bad.stack], ["+x", "z"], "a bias along the stack axis falls back");
  if (!bad.problem || bad.problem.indexOf("anchor_bias") === -1) {
    throw new Error("an unreadable anchor_bias says nothing: " + bad.problem);
  }
});

check("model: a ring cut through its axis gives two regions, and the +X anchor is on the +X wall, not the ring's centre", () => {
  const { section } = modelRingSection();
  assertEqual(section.regions, 2, "a tube cut by the XZ plane through its axis is two walls");
  assertClose(section.at, 0, 1e-3, "the plane is through the box's centre along Y");
  const c = section.region.centroid;
  if (!(c[0] > 40 && c[0] < 50)) throw new Error("the anchor is not inside the +X wall: x = " + c[0]);
  assertClose(c[1], section.at, 1e-9, "the anchor is on the plane");
  assertClose(c[2], 10, 1e-6, "and half way up the wall");
  assertEqual(section.stackRange, [0, 20], "the ladder's span is the cut's height");
  // A bias toward -X takes the other wall: the choice is the authored bias.
  const minus = AA.modelPartSection(modelRingMesh().positions, modelRingMesh().indices, null,
    AA.readAnchorBias({ anchor_bias: { bias: "-x", stack: "z" } }));
  if (!(minus.region.centroid[0] < -40)) throw new Error("a -X bias did not take the -X wall");
  // ...and the placement moves the cut with the occurrence.
  const moved = AA.modelPartSection(modelRingMesh().positions, modelRingMesh().indices,
    [1, 0, 0, 100, 0, 1, 0, 7, 0, 0, 1, 0], AA.readAnchorBias({}));
  assertClose(moved.at, 7, 1e-3, "the plane follows the occurrence");
  if (!(moved.region.centroid[0] > 140)) throw new Error("the cut did not move with the placement");
});

check("model: a node anchors on its link's joint point, then its bound face, then its part's section, then its body's origin", () => {
  const anchors = modelDemoAnchors();
  const sources = {};
  for (const id of Object.keys(anchors)) sources[id] = anchors[id].source;
  assertEqual(sources, { ring_base: "section", ring_seat: "section", ring_top: "section",
    boss_bore: "bound", rod_lower: "joint", rod_upper: "joint", unmeshed: "origin" }, "the sources");
  assertEqual(anchors.boss_bore.point, [10, 0, 30], "a bound node sits on its fitted point");
  assertEqual(anchors.boss_bore.subject, "carrier", "and rides its own part's subject");
  assertEqual(anchors.unmeshed.why, AA.MODEL_ORIGIN_WHY.noMesh, "an origin anchor says why");
  if (AA.modelAnchorWords(anchors.unmeshed).indexOf(AA.MODEL_ORIGIN_WHY.noMesh) === -1) {
    throw new Error("the readout drops the reason: " + AA.modelAnchorWords(anchors.unmeshed));
  }
  // A binding beats the section: bind ring_top and it leaves the ladder.
  const bound = modelDemoAnchors({ bound: { ring_top: [1, 2, 3] } });
  assertEqual(bound.ring_top.source, "bound", "a bound node is not a section rung");
  assertEqual(bound.ring_top.point, [1, 2, 3], "...and sits on its face");
});

check("model: a part's section anchors spread up the stack axis in stack order, across the whole cut's height", () => {
  const anchors = modelDemoAnchors();
  assertEqual(AA.modelStackOrder(MODEL_TOPOLOGY, "ring", ["ring_top", "ring_seat", "ring_base"]),
    ["ring_base", "ring_seat", "ring_top"], "the order follows the part's own edges, from -> to");
  assertEqual(["ring_base", "ring_seat", "ring_top"].map((id) => anchors[id].point[2]),
    [5, 10, 15], "three rungs, evenly, inside the 0..20 cut");
  assertEqual(["ring_base", "ring_seat", "ring_top"].map((id) => anchors[id].rung),
    [[0, 3], [1, 3], [2, 3]], "each rung knows its place");
  const x = anchors.ring_base.point[0];
  if (!(x > 40) || anchors.ring_top.point[0] !== x) {
    throw new Error("the ladder is not one upright on the +X wall: " +
      JSON.stringify(["ring_base", "ring_top"].map((id) => anchors[id].point)));
  }
  if (AA.modelAnchorWords(anchors.ring_seat).indexOf("stack order") === -1) {
    throw new Error("a rung's readout does not say its height is its place in the stack");
  }
});

check("model: a joint anchor's world point is the frame's own joint end, bit for bit, and a body anchor rides its pose", () => {
  const anchors = modelDemoAnchors();
  const a = [83.00000000000001, -44.54964933003539, -22.699797236338412];
  const b = [84.972, -17.139000000000014, 79.666];
  const frame = {
    joints: { rodlink: { point_a_world: a, point_b_world: b } },
    // Carrier: turned 90 degrees about Z and lifted 2.
    poses: { carrier: { quaternion: [0, 0, Math.SQRT1_2, Math.SQRT1_2], translation: [0, 0, 2] } },
    links: {},
  };
  const world = AA.modelWorldPoints(anchors, frame);
  if (world.rod_lower !== a || world.rod_upper !== b) {
    throw new Error("a link end was copied or recomputed rather than read off the frame");
  }
  assertClose(world.boss_bore[0], 0, 1e-12, "x after the turn");
  assertClose(world.boss_bore[1], 10, 1e-12, "y after the turn");
  assertClose(world.boss_bore[2], 32, 1e-12, "z after the lift");
  assertEqual(world.ring_base, anchors.ring_base.point, "a still body's anchor stays put");
  // Bind mode: no frame, every body anchor at its as-modelled self, and a link
  // end -- which only a run can place -- has none.
  const still = AA.modelWorldPoints(anchors, null);
  assertEqual([still.boss_bore, still.rod_lower], [[10, 0, 30], null], "the as-modelled pose");
});

check("model: a structural line between two anchors on one body is drawn in that body's frame; a joint line is not", () => {
  const lines = AA.modelEdgeLines(MODEL_TOPOLOGY, modelDemoAnchors());
  assertEqual(lines.base_to_seat.body, "ground", "a ring stack line rides the ring's body");
  assertEqual(lines.rod_length.body, null, "the link's own length is between two solver points");
  assertEqual(lines.rod_to_boss.body, null, "a joint between two bodies is drawn in world");
  assertEqual(lines.ghost_to_base.body, null, "an edge whose ends ride two subjects is drawn in world");
  assertEqual(Object.keys(lines).sort(), MODEL_TOPOLOGY.edges.map((e) => e.id).sort(),
    "every edge has a line");
  const turned = AA.modelSubjectPlacement({ poses: { carrier: { quaternion: [0, 0, 0, 1],
    translation: [1, 2, 3] } } }, "carrier");
  assertEqual([turned[3], turned[7], turned[11]], [1, 2, 3], "a body group carries its pose");
  assertEqual(AA.modelSubjectPlacement(null, "carrier"), AA.IDENTITY_PLACEMENT.slice(),
    "and identity with no frame");
});

check("model: an unlit line is dim or hidden by the shell's word, and nothing lit means every line full", () => {
  const lit = { base_to_seat: true };
  assertEqual(AA.modelLineStrength("base_to_seat", lit, "dim"), "full", "a lit line");
  assertEqual(AA.modelLineStrength("rod_length", lit, "dim"), "dim", "an unlit line, dimmed");
  assertEqual(AA.modelLineStrength("rod_length", lit, "hide"), "hidden", "an unlit line, hidden");
  assertEqual(AA.modelLineStrength("rod_length", null, "hide"), "full", "nothing emphasised");
  assertEqual(AA.modelLitNodes(MODEL_TOPOLOGY, lit), { ring_base: true, ring_seat: true },
    "a lit edge lights both its nodes");
  assertEqual(AA.modelLitNodes(MODEL_TOPOLOGY, null), null, "and with nothing lit, every node is");
  assertEqual(AA.MODEL_DEFAULT_UNLIT, "dim", "dim is the default, as on the shell's toggle");
});

check("model: the anchor under the pointer and the anchor clicked go to the shell as its own element key", () => {
  // The literals the shell listens for (apps/viewer/topology.js's
  // VA.SCENE_HOVER_MESSAGE / VA.SCENE_PICK_MESSAGE, which the viewer's tier
  // asserts by the same two strings).
  assertEqual(AA.HOVER_MESSAGE, "annotate:hover", "the hover message type");
  assertEqual(AA.PICK_MESSAGE, "annotate:pick", "the pick message type");
  assertEqual(AA.modelHoverMessage("ring_base"),
    { type: "annotate:hover", kind: "node", id: "ring_base" }, "on an anchor: its node");
  assertEqual(AA.modelHoverMessage(null),
    { type: "annotate:hover", kind: null, id: null }, "off every anchor: nothing");
  assertEqual(AA.modelPickMessage("ring_seat"),
    { type: "annotate:pick", kind: "node", id: "ring_seat" }, "a click names its node");
});

check("model: the anchors message rounds to a tenth of a pixel, drops a hidden line and a line with an end off screen", () => {
  const lines = AA.modelEdgeLines(MODEL_TOPOLOGY, modelDemoAnchors());
  const screen = { ring_base: [10.04, 20.06], ring_seat: [30, 40], ring_top: [50.55, 60],
    boss_bore: null, rod_lower: [1, 2], rod_upper: [3, 4], unmeshed: null };
  const msg = AA.modelAnchorsMessage(lines, screen,
    { base_to_seat: "full", seat_to_top: "dim", rod_length: "hidden" });
  assertEqual(msg.type, "annotate:anchors", "the message type the shell listens for");
  assertEqual(msg.nodes.ring_base, [10, 20.1], "rounded to a tenth of a CSS pixel");
  assertEqual(msg.nodes.boss_bore, null, "an off-screen node is null, not left out");
  assertEqual(Object.keys(msg.nodes).length, 7, "every node is reported");
  assertEqual(Object.keys(msg.edges).sort(), ["base_to_seat", "rod_to_ring", "seat_to_top"],
    "a hidden line and lines with a null end are not reported");
  assertEqual(msg.edges.base_to_seat, [[10, 20.1], [30, 40]], "an edge is its two node points");
  assertEqual(JSON.stringify(AA.modelAnchorsMessage(lines, screen, {})),
    JSON.stringify(AA.modelAnchorsMessage(lines, Object.assign({}, screen), {})),
    "the same scene posts the same bytes, so a still scene posts once");
});

check("model: the model verb parses lit, unlit and select, and refuses anything else naming what it takes", () => {
  assertEqual(AA.parseModelVerb(["lit", "a", "b"]), { action: "lit", lit: { a: true, b: true } }, "a lit set");
  assertEqual(AA.parseModelVerb(["lit", "all"]), { action: "lit", lit: null }, "nothing emphasised");
  assertEqual(AA.parseModelVerb(["unlit", "hide"]), { action: "unlit", unlit: "hide" }, "hide the rest");
  assertEqual(AA.parseModelVerb(["select", "node", "n1"]),
    { action: "select", select: { kind: "node", id: "n1" } }, "a node selected");
  assertEqual(AA.parseModelVerb(["select", "clear"]), { action: "select", select: null }, "let go");
  assertEqual(AA.parseModelVerb(["anchors"]), { action: "anchors" }, "post the anchors again, now");
  const refusals = [["paint"], ["unlit", "fade"], ["lit"], ["select", "edge", "e"], ["select", "body"]];
  for (const args of refusals) {
    let err = null;
    try { AA.parseModelVerb(args); } catch (e) { err = e.message; }
    if (!err) throw new Error("accepted " + JSON.stringify(args));
  }
  let first = null;
  try { AA.parseModelVerb(["paint"]); } catch (e) { first = e.message; }
  if (AA.MODEL_VERB_ACTIONS.some((a) => first.indexOf(a) === -1)) {
    throw new Error("a bad action does not list the actions: " + first);
  }
});

check("model: the tint verb takes each part's body colour as part=#rrggbb, or off, and refuses a malformed pair", () => {
  assertEqual(AA.parseModelVerb(["tint", "pa=#5172B8", "pb=#41a87e"]),
    { action: "tint", tints: { pa: "#5172b8", pb: "#41a87e" } }, "two parts, the hex lower-cased");
  assertEqual(AA.parseModelVerb(["tint", "off"]), { action: "tint", tints: null }, "every part its own colour");
  for (const args of [["tint"], ["tint", "pa"], ["tint", "pa=red"], ["tint", "pa=#123"]]) {
    let err = null;
    try { AA.parseModelVerb(args); } catch (e) { err = e.message; }
    if (!err) throw new Error("accepted " + JSON.stringify(args));
  }
});

check("model: the link ends are read off the run's own geometry features, for links only", () => {
  const artifact = {
    links: [{ joint: "rodlink" }],
    features: [
      { label: "rodlink.point_a[0]", node: "rod_lower" },
      { label: "rodlink.point_a[1]", node: "rod_lower" },
      { label: "rodlink.point_b[2]", node: "rod_upper" },
      { label: "hinge.point_a[0]", node: "ring_base" },
      { label: "rodlink.length", edge: "rod_length" },
    ],
  };
  assertEqual(AA.modelLinkEnds(artifact), {
    rod_lower: { joint: "rodlink", end: "point_a_world" },
    rod_upper: { joint: "rodlink", end: "point_b_world" },
  }, "a link's two ends, and not a hinge's");
  assertEqual(AA.modelLinkEnds(null), {}, "no run, no link ends");
});

// --- a joint is one node (handoff coaxial_ends_share_one_3d_node) ----------
//
// Concentric ends of an edge merge: two parallel axes the same line, a point
// on an axis, two coincident points. Two axes that only cross are two joints.

check("model: concentric ends of an edge are one joint -- coaxial, on the axis, or coincident -- and nothing else is", () => {
  const z = [0, 0, 1], x = [1, 0, 0];
  const d = AA.MODEL_JOINT_DISTANCE_MM;
  const tilt = (deg) => [Math.sin(deg * Math.PI / 180), 0, Math.cos(deg * Math.PI / 180)];
  const m = (a, b) => AA.modelJointMeasure(a, b).merge;
  // The distance ALONG the axis is free: the plate slides up the spindle.
  if (!m({ point: [0, 0, 0], axis: z }, { point: [0, 0, 64.466], axis: z })) throw new Error("coaxial, 64 mm apart, did not merge");
  if (!m({ point: [0, 0, 0], axis: z }, { point: [d * 0.9, 0, 30], axis: z })) throw new Error("just inside the distance did not merge");
  if (m({ point: [0, 0, 0], axis: z }, { point: [d * 1.1, 0, 30], axis: z })) throw new Error("just outside the distance merged");
  if (!m({ point: [0, 0, 0], axis: z }, { point: [0, 0, 10], axis: tilt(AA.MODEL_JOINT_ANGLE_DEG * 0.9) })) {
    throw new Error("just inside the angle did not merge");
  }
  if (m({ point: [0, 0, 0], axis: z }, { point: [0, 0, 0], axis: tilt(AA.MODEL_JOINT_ANGLE_DEG * 1.1) })) {
    throw new Error("just outside the angle merged");
  }
  if (m({ point: [0, 0, 0], axis: z }, { point: [0, 0, 0], axis: x })) throw new Error("two crossing axes merged");
  if (!m({ point: [0, 0, 0], axis: z }, { point: [0, 0, 50], axis: null })) throw new Error("a point on the axis did not merge");
  if (!m({ point: [1, 2, 3], axis: null }, { point: [1, 2, 3 + d * 0.9], axis: null })) throw new Error("coincident points did not merge");
  if (m({ point: [1, 2, 3], axis: null }, { point: [1, 2, 3 + d * 1.1], axis: null })) throw new Error("two points apart merged");
});

const JOINT_TOPOLOGY = {
  nodes: [{ id: "spindle" }, { id: "plate" }, { id: "bushing" }, { id: "hinge" }, { id: "far" }, { id: "drawn" }],
  edges: [
    { id: "coax", from: "spindle", to: "plate" },
    { id: "bush", from: "plate", to: "bushing" },
    { id: "cross", from: "spindle", to: "hinge" },
    { id: "radius", from: "plate", to: "far" },
    { id: "section", from: "plate", to: "drawn" },
  ],
};

check("model: joints chain across edges, a crossing axis stays its own joint, and a node with no feature never merges", () => {
  const features = {
    spindle: { point: [0, 0, 0], axis: [0, 0, 1], from: "solver", joint: "slide", end: "point_a_world" },
    plate: { point: [0, 0, 64], axis: [0, 0, 1], from: "solver", joint: "slide", end: "point_b_world" },
    bushing: { point: [0, 0, 70], axis: null, from: "bound" },
    hinge: { point: [0, 0, 0], axis: [1, 0, 0], from: "solver", joint: "hinge", end: "point_a_world" },
    far: { point: [80, 0, 64], axis: null, from: "bound" },
  };
  const joints = AA.modelJointGroups(JOINT_TOPOLOGY, features);
  assertEqual(joints.groups.map((g) => [g.id, g.members]), [["spindle", ["spindle", "plate", "bushing"]]],
    "the spindle, the plate on it and the bushing in it are one joint; the hinge and the far bore are not");
  assertEqual(joints.of, { spindle: "spindle", plate: "spindle", bushing: "spindle" }, "every member names its joint");
  assertEqual(joints.measured.map((r) => [r.edge, r.merge]),
    [["coax", true], ["bush", true], ["cross", false], ["radius", false]],
    "every edge with a feature at both ends is measured; the drawn-only end is not");
  // The joint's point: the mean of its ends, each where the frame puts it --
  // a solver end off the frame, a bound one through its subject's pose.
  const anchors = { bushing: { subject: "plate_body" } };
  assertEqual(AA.modelJointWorldPoints(joints, features, anchors, null).spindle, [0, 0, 134 / 3],
    "as modelled: the mean of the three");
  const frame = { joints: { slide: { point_a_world: [0, 0, 0], point_b_world: [0, 0, 10] } },
    poses: { plate_body: { quaternion: [0, 0, 0, 1], translation: [0, 0, -54] } } };
  assertEqual(AA.modelJointWorldPoints(joints, features, anchors, frame).spindle, [0, 0, 26 / 3],
    "at a frame: the solver's two ends as it states them, the bushing carried by its body");
});

check("model: the drawn graph is one dot per joint, no line inside a joint, lines out of it renamed to it, and no unplaced node", () => {
  const anchors = {
    spindle: { source: "section", subject: "base", point: [9, 0, 0] },
    plate: { source: "section", subject: "plate_body", point: [9, 0, 1] },
    bushing: { source: "bound", subject: "plate_body", point: [0, 0, 70] },
    hinge: { source: "section", subject: "base", point: [9, 0, 2] },
    far: { source: "section", subject: "plate_body", point: [80, 0, 64] },
    drawn: { source: "origin", subject: "plate_body", point: [0, 0, 0], why: AA.MODEL_ORIGIN_WHY.noMesh },
  };
  const joints = { groups: [{ id: "spindle", members: ["spindle", "plate", "bushing"] }],
    of: { spindle: "spindle", plate: "spindle", bushing: "spindle" } };
  const g = AA.modelDrawnGraph(JOINT_TOPOLOGY, anchors, joints);
  assertEqual(g.dots, { spindle: { members: ["spindle", "plate", "bushing"] }, hinge: { members: null },
    far: { members: null } }, "one dot for the joint, one per other placed node, none for the unplaced");
  assertEqual(g.hidden, ["coax", "bush"], "a coaxiality and a bushing's thickness have no length in 3D");
  assertEqual(g.lines, { cross: { from: "spindle", to: "hinge", kind: undefined, body: null },
    radius: { from: "spindle", to: "far", kind: undefined, body: null } },
    "a line leaving the joint starts at the joint, in world; a line to an unplaced node is not drawn");
  assertEqual(g.unplaced, ["drawn"], "the unplaced nodes, for the head line's count");
  assertEqual(AA.modelHoverMessage("spindle", joints.groups[0].members),
    { type: "annotate:hover", kind: "node", id: "spindle", members: ["spindle", "plate", "bushing"] },
    "a joint's dot under the pointer names every end it stands for");
  if (!/3 concentric ends/.test(AA.modelAnchorWords(anchors.plate, joints.groups[0]))) {
    throw new Error("a joint member's readout does not say it is one joint: " +
      AA.modelAnchorWords(anchors.plate, joints.groups[0]));
  }
});

check("model: a grid row's emphasis names its edge's two ends, drawn or not", () => {
  // The coaxiality inside the joint draws no line, and its row must still
  // light the joint's dot: the scene resolves each end to its dot.
  assertEqual(AA.modelEmphasisNodes(JOINT_TOPOLOGY, "coax"), ["spindle", "plate"],
    "an edge inside a joint names its two ends");
  assertEqual(AA.modelEmphasisNodes(JOINT_TOPOLOGY, "cross"), ["spindle", "hinge"],
    "an edge leaving the joint names its two ends");
  assertEqual(AA.modelEmphasisNodes(JOINT_TOPOLOGY, null), [], "nothing emphasised names nothing");
  assertEqual(AA.modelEmphasisNodes(JOINT_TOPOLOGY, "no_such_edge"), [], "an unknown edge names nothing");
});

check("model: a bound round face is a feature in the assembly frame; a flat face is none", () => {
  // A quarter turn about Z and a shift: local +X becomes assembly +Y.
  const placement = [0, -1, 0, 10, 1, 0, 0, 20, 0, 0, 1, 30];
  const bore = AA.modelBoundFeature({ surface: "cylindrical", axisPoint: [1, 0, 0], axis: [1, 0, 0], radius: 4 }, placement);
  assertEqual([bore.point, bore.axis.map((v) => Math.round(v * 1e12) / 1e12), bore.from],
    [[10, 21, 30], [0, 1, 0], "bound"], "a bore: its axis point placed, its direction turned");
  const ball = AA.modelBoundFeature({ surface: "spherical", centre: [0, 0, 5], radius: 6 }, placement);
  assertEqual([ball.point, ball.axis], [[10, 20, 35], null], "a ball: its centre, no axis");
  assertEqual(AA.modelBoundFeature({ surface: "planar", point: [0, 0, 0], normal: [0, 0, 1] }, placement), null,
    "a flat face is a linear stack's, not a joint's");
});

// --- a feature's view (handoff a_suggestion_opens_on_its_own_view) ---------

// A cylinder's wall about +Z (axis through `c`), `n` facets, normals inward
// (a bore's: the material outside), as flat triangle corners.
function boreTris(c, r, h, n, outward) {
  const tris = [];
  for (let i = 0; i < n; i++) {
    const a0 = (i / n) * 2 * Math.PI, a1 = ((i + 1) / n) * 2 * Math.PI;
    const p = (a, z) => [c[0] + r * Math.cos(a), c[1] + r * Math.sin(a), c[2] + z];
    const q = [p(a0, 0), p(a1, 0), p(a1, h), p(a0, h)];
    // Inward-facing winding by default; `outward` turns it.
    const t1 = outward ? [q[0], q[1], q[2]] : [q[0], q[2], q[1]];
    const t2 = outward ? [q[0], q[2], q[3]] : [q[0], q[3], q[2]];
    tris.push(...t1.flat(), ...t2.flat());
  }
  return tris;
}

const VIEW_SHA = "ab".repeat(32);
const VIEW_KEY = { topology_id: "vpa_end_stop_v2", part: "blade_root", node: "boss" };
function viewEvent(seq, action, extra) {
  return AA.buildFeatureViewEvent(Object.assign({
    eventId: "view-" + seq, seq, createdAt: "2026-12-10T00:00:0" + (seq % 10) + "Z", recordedBy: "annotate-app:tester",
    featureKey: VIEW_KEY, action,
    view: action === "saved" ? { frame: { sha256: VIEW_SHA, occurrence: "blade1" },
      camera: { position: [seq, 0, 0], target: [0, 0, 0], up: [0, 0, 1] }, draw: { solids: { 29: "solid" } } } : undefined,
  }, extra || {}));
}

check("a feature's view is one event shape, folded latest-wins by seq: Save view replaces the last, Put back (cleared) returns the feature to its derived view, and an agent's view travels with the proposal it names", () => {
  const saved1 = viewEvent(1, "saved");
  assertEqual(saved1.schema, AA.FEATURE_VIEW_SCHEMA, "the schema");
  assertEqual(saved1.view.draw, { part: "transparent", solids: { 29: "solid" }, others: AA.ARM_OTHERS_MODES[0], parts: {} },
    "an unsaid look is the derived view's");
  const agent = viewEvent(2, "saved", { recordedBy: "agent:tests", proposal: "proposal-0209" });
  const saved3 = viewEvent(3, "saved");
  // Written out of order on disk: the fold reads the numbers, not the listing.
  let folded = AA.foldFeatureViews([saved3, agent, saved1]);
  const key = AA.featureViewKey(VIEW_KEY);
  assertEqual(folded.saved[key].event_id, "view-3", "the latest saved view stands");
  assertEqual(folded.proposed["proposal-0209"].event_id, "view-2", "the agent's view is its proposal's");
  assertEqual(AA.chooseFeatureView(folded, VIEW_KEY, ["proposal-0209"]).source, "saved", "the feature's own wins");
  folded = AA.foldFeatureViews([saved1, agent, saved3, viewEvent(4, "cleared")]);
  assertEqual(folded.saved[key], undefined, "cleared takes the feature's own away");
  assertEqual(AA.chooseFeatureView(folded, VIEW_KEY, ["proposal-0209"]).source, "proposed", "then the agent's");
  assertEqual(AA.chooseFeatureView(folded, VIEW_KEY, []).source, "derived", "then the faces'");
  // What the format refuses never half-reads.
  const bad = JSON.parse(JSON.stringify(saved3));
  bad.seq = 9; bad.view.draw.others = "translucent";
  assertEqual(AA.foldFeatureViews([saved1, bad]).saved[key].event_id, "view-1", "a refused event is skipped");
  let threw = null;
  try { viewEvent(5, "cleared", { view: saved1.view }); } catch (err) { threw = err.message; }
  if (!threw) throw new Error("a cleared view carrying a view was written");
  assertEqual(AA.featureViewFilename(7, "blade_root_pitch_arm_locating_boss"), "0007_blade_root_pitch_arm_locating_boss_view.json");
  assertEqual(AA.nextViewSeq([saved3, saved1]), 4, "numbered past the folder");
});

check("the derived view looks at a flat face along its normal, tilted up; into a bore along its axis from the end away from the part's middle, turned off it and cut through its middle; at a pattern of holes nearer its axis, uncut; and frames the faces whatever their size", () => {
  const flat = [0, 0, 0, 10, 0, 0, 10, 0, 10, 0, 0, 0, 10, 0, 10, 0, 0, 10]; // in y = 0, normal -y
  const f = AA.deriveFeatureView({ tris: flat, partCentre: [5, 20, 5], up: [0, 0, 1], fov: 45, aspect: 1.5 });
  assertEqual(f.kind, "facing", "a flat face faces one way");
  assertEqual(f.cut, null, "a face open to the camera is not cut");
  const fd = f.camera.position.map((x, i) => x - f.camera.target[i]);
  const len = Math.hypot(...fd);
  const along = -fd[1] / len;
  const tilt = Math.asin(fd[2] / len) * 180 / Math.PI;
  if (!(along > 0.9)) throw new Error("the camera is not on the side the face is open to: " + JSON.stringify(fd));
  if (Math.abs(tilt - AA.VIEW_RULE.tilt) > 1) throw new Error("the tilt is " + tilt);
  assertEqual(f.camera.target.map((x) => Math.round(x * 1e6) / 1e6), [5, 0, 5], "aimed at the faces' middle");
  const bore = AA.deriveFeatureView({ tris: boreTris([0, 0, 2], 3, 6, 48), partCentre: [0, 0, -20], up: [0, 0, 1], fov: 45 });
  assertEqual(bore.kind, "axial", "a bore wraps an axis");
  assertEqual(bore.cut.point.map((x) => Math.round(x * 1e6) / 1e6), [0, 0, 5], "a bore is cut through its middle");
  assertEqual(bore.cut.normal.map((x) => Math.round(x * 1e9)), bore.camera.position.map((x, i) => x - bore.camera.target[i])
    .map((x, i, v) => Math.round(x / Math.hypot(...v) * 1e9)), "...facing the camera");
  const bd = bore.camera.position.map((x, i) => x - bore.camera.target[i]);
  const off = Math.acos(bd[2] / Math.hypot(...bd)) * 180 / Math.PI;
  if (Math.abs(off - AA.VIEW_RULE.offAxis) > 1) throw new Error("the bore is looked at " + off + " degrees off its axis");
  // The part's middle is below the bore: the camera is above it.
  if (!(bd[2] > 0)) throw new Error("the bore is looked at from the part's middle: " + JSON.stringify(bd));
  // Five holes round a circle: one direction, five axes -- a pattern, uncut.
  const holes = [];
  for (let k = 0; k < 5; k++) holes.push(...boreTris([40 * Math.cos(k * 1.2566), 40 * Math.sin(k * 1.2566), 0], 2.6, 4, 24));
  const pattern = AA.deriveFeatureView({ tris: holes, partCentre: [0, 0, -10], up: [0, 0, 1], fov: 45 });
  assertEqual([pattern.kind, pattern.cut], ["pattern", null], "a pattern of holes is not cut through its middle");
  const pd = pattern.camera.position.map((x, i) => x - pattern.camera.target[i]);
  const poff = Math.acos(pd[2] / Math.hypot(...pd)) * 180 / Math.PI;
  if (Math.abs(poff - AA.VIEW_RULE.offPattern) > 1) throw new Error("the pattern is looked at " + poff + " degrees off its axis");
  const small = AA.deriveFeatureView({ tris: boreTris([0, 0, 0], 0.5, 0.2, 24), partCentre: [0, 0, -5], up: [0, 0, 1] });
  const big = AA.deriveFeatureView({ tris: boreTris([0, 0, 0], 60, 10, 24), partCentre: [0, 0, -5], up: [0, 0, 1] });
  const dist = (v) => Math.hypot(...v.camera.position.map((x, i) => x - v.camera.target[i]));
  if (!(dist(small) > 0 && dist(big) > 10 * dist(small))) throw new Error("the distance does not follow the faces' size");
  const ball = AA.deriveFeatureView({ tris: (() => {
    const t = []; // an octahedron, normals out: no one side, no axis
    const v = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
    for (const [a, b] of [[0, 2], [2, 1], [1, 3], [3, 0]]) for (const c of [4, 5]) {
      t.push(...(c === 4 ? [v[a], v[b], v[c]] : [v[b], v[a], v[c]]).flat());
    }
    return t;
  })(), partCentre: [0, 0, 0], up: [0, 0, 1], fallback: [0, -1, 0.5] });
  assertEqual(ball.kind, "round", "a ball has no side and no axis");
  const bb = ball.camera.position.map((x) => x / Math.hypot(...ball.camera.position));
  if (!(bb[1] < -0.8)) throw new Error("a ball at its part's middle is not looked at from the fallback: " + JSON.stringify(bb));
  assertEqual(AA.deriveFeatureView({ tris: [], partCentre: [0, 0, 0] }), null, "no faces, no view");
});

check("a view is stored in its part's frame: through the occurrence's placement it lands on the part wherever that occurrence is, and Save view takes the screen's camera back into the frame", () => {
  // A quarter turn about z, then a move: blade 3's root, say.
  const m = [0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0, 100, 50, 7, 1];
  const local = { position: [10, 0, 0], target: [0, 0, 0], up: [0, 0, 1], fov: 45, zoom: 1 };
  const world = AA.viewCameraToWorld(local, m);
  assertEqual(world.position.map(Math.round), [100, 60, 7], "the camera on the placed part");
  assertEqual(world.target, [100, 50, 7], "the target on the placed part");
  const back = AA.viewCameraToLocal(world, m);
  assertEqual(back.position.map((x) => Math.round(x * 1e9) / 1e9), [10, 0, 0], "the round trip");
  const cut = AA.viewCutToWorld({ point: [1, 0, 0], normal: [1, 0, 0] }, m);
  assertEqual([cut.point.map(Math.round), cut.normal.map(Math.round)], [[100, 51, 7], [0, 1, 0]], "the section turns with it");
});

check("a view draws the solids its faces are on solid and the rest of their part see-through, and the other parts as Other parts says: ghost keeps a neighbour above the rest, only this part hides them, wireframe draws their edges; a part the view names is drawn as named", () => {
  const draw = AA.derivedViewDraw([29, 2], AA.ARM_OTHERS_MODES[0]);
  assertEqual(draw.solids, { 29: "solid", 2: "solid" }, "the faces' solids");
  const open = ["own", "near", "far"];
  const plan = (d) => AA.planViewDisplay(d, open, ["own"], ["near"]);
  assertEqual(plan(draw), {
    own: { look: "ghost", visible: true, wire: false },
    near: { look: "ghost", visible: true, wire: false },
    far: { look: "faint", visible: true, wire: false },
  }, "others transparent");
  assertEqual(plan(AA.derivedViewDraw([], "hide")).near.visible, false, "only this part");
  assertEqual(plan(AA.derivedViewDraw([], "wireframe")).far, { look: "faint", visible: true, wire: true }, "others wireframe");
  const named = Object.assign(AA.derivedViewDraw([], "hide"), { parts: { far: "solid" } });
  assertEqual(plan(named).far, { look: "solid", visible: true, wire: false }, "a named part");
  assertEqual(Object.keys(AA.VIEW_OTHERS_WORDS).sort(), AA.ARM_OTHERS_MODES.slice().sort(), "a word for every mode");
});

check("a feature's view has two layers of one set of controls: the Display panel's defaults, and a feature's own settings (an `adjusted` event, whole) that stand in for them -- a changed default never reaches a setting of the feature's own, and `default` takes one back", () => {
  assertEqual(AA.VIEW_SETTING_KEYS, ["snap", "others", "cut"], "Snap, Other parts, Section, in that order");
  const defaults = { snap: false, others: "ghost", cut: false };
  // Two features; one has its own Other parts and Section.
  const own = viewEvent(5, "adjusted", { settings: { others: "hide", cut: true } });
  assertEqual(own.settings, { others: "hide", cut: true }, "the settings, as written");
  assertEqual(own.view, undefined, "an adjusted event carries no view");
  const saved = viewEvent(6, "saved");
  let folded = AA.foldFeatureViews([own, saved]);
  assertEqual(AA.viewSettingsOf(folded, VIEW_KEY), { others: "hide", cut: true }, "the feature's own settings");
  assertEqual(folded.saved[AA.featureViewKey(VIEW_KEY)].event_id, "view-6", "...folded apart from its view");
  const other = { topology_id: "vpa_end_stop_v2", part: "pitch_plate", node: "lug" };
  assertEqual(AA.viewSettingsOf(folded, other), {}, "the next feature has none: it follows the defaults");
  assertEqual(AA.effectiveViewSettings(defaults, AA.viewSettingsOf(folded, VIEW_KEY)),
    { snap: false, others: "hide", cut: true }, "its own stand in for the defaults");
  // A changed default: the feature's own Other parts holds; its Snap follows.
  const changed = { snap: true, others: "wireframe", cut: false };
  assertEqual(AA.effectiveViewSettings(changed, AA.viewSettingsOf(folded, VIEW_KEY)),
    { snap: true, others: "hide", cut: true }, "a changed default never rewrites a feature's own");
  assertEqual(AA.effectiveViewSettings(changed, {}), changed, "...and reaches every feature with none");
  // Cleared takes the view away and leaves the settings; a later adjusted with
  // Section taken back leaves Other parts.
  folded = AA.foldFeatureViews([own, saved, viewEvent(7, "cleared"), viewEvent(8, "adjusted", { settings: { others: "hide" } })]);
  assertEqual([folded.saved[AA.featureViewKey(VIEW_KEY)], AA.viewSettingsOf(folded, VIEW_KEY)], [undefined, { others: "hide" }],
    "cleared leaves the settings; the latest adjusted is the whole set");
  // The rows both layers draw: the same words, the same order; the feature's
  // own marked, with the way back saying what the default is.
  const rows = AA.viewSettingRows(defaults, { others: "hide" });
  assertEqual(rows.map((r) => [r.key, r.label, r.value, r.own]), [
    ["snap", AA.VIEW_SNAP_SETTING_LABEL, false, false],
    ["others", AA.VIEW_OTHERS_SETTING_LABEL, "hide", true],
    ["cut", AA.VIEW_CUT_SETTING_LABEL, false, false],
  ], "the form's rows");
  assertEqual(rows[1].back, "back to the default: " + AA.VIEW_OTHERS_WORDS.ghost, "the way back names the default");
  assertEqual(rows[1].options.map((o) => o[0]), AA.ARM_OTHERS_MODES, "Other parts offers every mode");
  assertEqual(AA.viewSettingRows(defaults, {}).map((r) => [r.label, r.own]),
    rows.map((r) => [r.label, false]), "the Display panel's rows are the same controls");
  assertEqual([AA.parseViewSetting("snap", "on"), AA.parseViewSetting("others", "wireframe")], [true, "wireframe"]);
  // What the format refuses.
  for (const bad of [{ snap: "yes" }, { others: "translucent" }, { zoom: true }]) {
    let threw = null;
    try { viewEvent(9, "adjusted", { settings: bad }); } catch (err) { threw = err.message; }
    if (!threw) throw new Error("settings " + JSON.stringify(bad) + " were written");
  }
  let threw = null;
  try { viewEvent(9, "adjusted", { settings: {}, proposal: "proposal-0209" }); } catch (err) { threw = err.message; }
  if (!threw) throw new Error("a proposal's settings were written");
  threw = null;
  try { viewEvent(9, "saved", { settings: {} }); } catch (err) { threw = err.message; }
  if (!threw) throw new Error("a saved view carrying settings, even none, was written");
  const badOnDisk = JSON.parse(JSON.stringify(viewEvent(10, "adjusted", { settings: { cut: true } })));
  badOnDisk.settings.cut = "yes";
  assertEqual(AA.viewSettingsOf(AA.foldFeatureViews([own, badOnDisk]), VIEW_KEY), { others: "hide", cut: true },
    "a refused adjusted event is skipped");
});

check("Save view keeps each other part's look where it is not the one Other parts gives it -- hidden, solid, wireframe or see-through -- and nothing for a part drawn as Other parts says", () => {
  const draw = AA.derivedViewDraw([29], "ghost");
  const onScreen = {
    own: { visible: true, wire: false, look: "solid" },
    near: { visible: true, wire: false, look: "ghost" },
    far: { visible: false, wire: false, look: "faint" },
    hub: { visible: true, wire: false, look: "solid" },
    bolt: { visible: true, wire: true, look: "faint" },
  };
  assertEqual(AA.viewPartLooks(draw, onScreen, ["own"], ["near"]),
    { far: "hidden", hub: "solid", bolt: "wireframe" }, "the looks that differ, the feature's own part never");
  const hide = AA.derivedViewDraw([29], "hide");
  assertEqual(AA.viewPartLooks(hide, { own: onScreen.own, far: onScreen.far, hub: { visible: true, wire: false, look: "ghost" } },
    ["own"], []), { hub: "transparent" }, "under only this part, a part shown see-through is kept as such");
  // ...and the look is drawn back as saved.
  const saved = Object.assign({}, draw, { parts: { hub: "solid", far: "hidden" } });
  const plan = AA.planViewDisplay(saved, ["own", "hub", "far"], ["own"], []);
  assertEqual([AA.viewLookOnScreen(plan.hub), AA.viewLookOnScreen(plan.far)], ["solid", "hidden"], "drawn as saved");
});

// --- [real] the published sweep runs ---------------------------------------
//
// `data/inbox/linkage-sweeps/` is gitignored and lives only in the main
// checkout (repo CLAUDE.md), so this resolves the repo-relative path first
// and falls back to the main checkout, and SKIPS honestly when neither holds
// a run -- the same posture every other [real] tier in this file takes.
//
// What it is for: the consistency pins the `linkage` repo asserts on its own
// side are value-level facts about these files, and this app READS those
// files. If the producer changes shape, or a run is published that does not
// close, this is what says so from the consumer's side rather than a
// screenshot somebody has to look at.
const SWEEPS_DIR = [
  path.join(here, "..", "..", "data", "inbox", "linkage-sweeps"),
  "C:/workspace/tolstack/data/inbox/linkage-sweeps",
].find((candidate) => {
  try { return fs.existsSync(candidate) && fs.readdirSync(candidate).some((f) => /\.json$/i.test(f)); }
  catch (_) { return false; }
});

// --- [real] the part-names projection ---------------------------------------
const PART_NAMES_PATH = [
  path.join(here, "..", "..", "data", "projections", "parts", "names.json"),
  "C:/workspace/tolstack/data/projections/parts/names.json",
].find((candidate) => fs.existsSync(candidate));

if (!PART_NAMES_PATH) {
  console.log("SKIP  [real] the part-names projection -- data/projections/parts/names.json " +
    "is not built, here or in the main checkout");
} else {
  check("[real] the part-names projection names the six drawn parts and the topology's own", () => {
    const doc = JSON.parse(fs.readFileSync(PART_NAMES_PATH, "utf8"));
    for (const number of ["213668-002", "214698-002", "214699-002", "214958-002",
      "214955-004", "214959-002"]) {
      const row = AA.partNameFor(doc, number);
      if (!row) throw new Error(number + " has no name in the projection");
      if (doc.names[number].source.indexOf("drawing:") !== 0) {
        throw new Error(number + " is not named from its drawing: " + doc.names[number].source);
      }
    }
    const fromTopology = Object.keys(doc.names)
      .filter((n) => doc.names[n].source.indexOf("topology:") === 0);
    if (!fromTopology.length) throw new Error("no part is named from a topology");
    assertEqual(AA.partNameFor(doc, "214698-002"), "gas spring piston head, propeller, upr",
      "the drawing's nomenclature, in one casing");
    console.log("      " + Object.keys(doc.names).length + " names: " + doc.counts.drawing +
      " from a drawing, " + doc.counts.topology + " from a topology");
  });
}

if (!SWEEPS_DIR) {
  console.log("SKIP  [real] the published sweep runs -- no data/inbox/linkage-sweeps/ " +
    "with a run in it, here or in the main checkout");
} else {
  const SWEEP_RUNS = fs.readdirSync(SWEEPS_DIR).filter((f) => /\.json$/i.test(f));

  check("[real] every published run reads, and the one thing a reader must " +
    "not have to guess -- where its geometry came from -- is a word this app " +
    "has", () => {
    const seen = [];
    for (const file of SWEEP_RUNS) {
      const doc = JSON.parse(fs.readFileSync(path.join(SWEEPS_DIR, file), "utf8"));
      // A v0 run in the inbox is legitimate (they were published before the
      // schema carried poses) and is NOT a failure here -- the surface
      // refuses it with a reason, which the fast tier already pins.
      if (doc.schema !== AA.SWEEP_SCHEMA) { seen.push(`${file}: ${doc.schema}`); continue; }
      const art = AA.readSweepArtifact(doc);
      if (AA.SWEEP_SOURCES.indexOf(art.source) === -1) {
        throw new Error(`${file} declares source ${JSON.stringify(art.source)}, ` +
          `which is outside ${AA.SWEEP_SOURCES.join("/")} -- this surface would ` +
          `render the raw token at a reader`);
      }
      const line = AA.sweepSummaryParts(art).join(" · ");
      assertNoCommandOrPath(line, `the summary line for ${file}`);
      assertNothingBanned(line, `the summary line for ${file}`);
      seen.push(`${file}: ${art.points.length} points, ${art.bodies.length} bodies, ` +
        `${art.notConverged} unconverged`);
    }
    console.log("      " + seen.join("\n      "));
  });

  check("[real] every v1 run closes: its as-modelled pose is the identity, " +
    "each two-force member holds its length, and every body pose carries the " +
    "joint ends measured to ride on it", () => {
    let checked = 0;
    for (const file of SWEEP_RUNS) {
      const doc = JSON.parse(fs.readFileSync(path.join(SWEEPS_DIR, file), "utf8"));
      if (doc.schema !== AA.SWEEP_SCHEMA) continue;
      const art = AA.readSweepArtifact(doc);
      checked++;

      // Exactly one point is the as-modelled pose, and the artifact's frame
      // statement says it is where every binding in this repo sits.
      const atHome = art.points
        .map((_, i) => i)
        .filter((i) => AA.sweepIsAsModelled(AA.sweepFrameAt(art, i)));
      if (atHome.length !== 1) {
        throw new Error(`${file} has ${atHome.length} points at the as-modelled ` +
          `pose, not exactly one`);
      }
      const home = art.points[atHome[0]];

      // |A - B| against the declared length, at every point, for every
      // distance-constraint member.
      let worstLength = 0;
      for (const point of art.points) {
        for (const link of art.links) {
          const joint = point.joints[link.joint];
          const declared = point.links[link.joint];
          if (!joint || !declared) {
            throw new Error(`${file} lists ${link.joint} under links but a point ` +
              `carries no pose or no joint for it`);
          }
          const a = joint.point_a_world, b = joint.point_b_world;
          const measured = Math.sqrt(Math.pow(a[0] - b[0], 2) +
            Math.pow(a[1] - b[1], 2) + Math.pow(a[2] - b[2], 2));
          worstLength = Math.max(worstLength, Math.abs(measured - declared.length));
          // ...and the link's own reconstructed pose maps the as-modelled far
          // end onto the current one, which is the convention it declares.
          const mapped = AA.applyPlacement(AA.poseToPlacement(declared),
            home.joints[link.joint].point_b_world);
          const slip = Math.sqrt(Math.pow(mapped[0] - b[0], 2) +
            Math.pow(mapped[1] - b[1], 2) + Math.pow(mapped[2] - b[2], 2));
          if (slip > 1e-6) {
            throw new Error(`${file}: ${link.joint}'s reconstructed pose misses its ` +
              `own far end by ${slip} mm at point ${point.index}`);
          }
        }
      }
      if (worstLength > 1e-6) {
        throw new Error(`${file}: a two-force member's |A - B| drifts ${worstLength} mm ` +
          `from its declared length`);
      }

      // Every joint end this app measured as riding a body really does ride
      // it, across the WHOLE sweep -- AA.sweepBodyJoints only samples three
      // instants, and this is what says three was enough.
      const riders = AA.sweepBodyJoints(art);
      let worstRide = 0;
      for (const body of Object.keys(riders)) {
        for (const rider of riders[body]) {
          const seat = home.joints[rider.joint][rider.end];
          for (const point of art.points) {
            const moved = AA.applyPlacement(
              AA.poseToPlacement(point.poses[body]), seat);
            const p = point.joints[rider.joint][rider.end];
            worstRide = Math.max(worstRide, Math.max(
              Math.abs(moved[0] - p[0]), Math.abs(moved[1] - p[1]),
              Math.abs(moved[2] - p[2])));
          }
        }
      }
      if (worstRide > AA.SWEEP_RIDES_EPS) {
        throw new Error(`${file}: a joint end measured as riding a body leaves it by ` +
          `${worstRide} mm somewhere in the sweep -- three sampled instants was ` +
          `not enough`);
      }

      // Every body and every distance-constraint member names parts, and
      // every part named is a live topology part this app could alias. A
      // part the alias table has no row for is NOT a failure -- that is the
      // honest "no installed mesh" state -- but a part no topology declares
      // is a producer-side name this app can never resolve.
      const topologyParts = {};
      for (const file2 of fs.readdirSync(path.join(here, "..", "..", "docs", "topologies"))) {
        if (!/^topology_.*\.json$/.test(file2)) continue;
        const topology = JSON.parse(fs.readFileSync(
          path.join(here, "..", "..", "docs", "topologies", file2), "utf8"));
        for (const part of topology.parts || []) topologyParts[part.id] = true;
      }
      for (const subject of art.bodies.concat(art.links)) {
        for (const part of subject.parts || []) {
          if (!topologyParts[part]) {
            throw new Error(`${file} names part "${part}" on ` +
              `${subject.name || subject.joint}, which no tracked topology declares`);
          }
        }
      }

      console.log(`      ${file}: as-modelled at point ${atHome[0]}, ` +
        `worst |A-B| error ${worstLength.toExponential(2)} mm, ` +
        `worst ride error ${worstRide.toExponential(2)} mm`);
    }
    if (!checked) {
      throw new Error("no published run carries the schema this surface reads -- " +
        "the tier above listed what is there");
    }
  });

  check("[real] the scrubber is usable on every published run: the driver is " +
    "strictly monotone, so one travel is one place on the bar", () => {
    for (const file of SWEEP_RUNS) {
      const doc = JSON.parse(fs.readFileSync(path.join(SWEEPS_DIR, file), "utf8"));
      if (doc.schema !== AA.SWEEP_SCHEMA) continue;
      const art = AA.readSweepArtifact(doc);
      const values = AA.sweepDriverValues(art);
      const falling = values[values.length - 1] < values[0];
      for (let i = 1; i < values.length; i++) {
        const ok = falling ? values[i] < values[i - 1] : values[i] > values[i - 1];
        if (!ok) {
          throw new Error(`${file}'s driver is not monotone at point ${i} ` +
            `(${values[i - 1]} then ${values[i]}) -- "which point is this travel" ` +
            `would have two answers`);
        }
      }
      // ...and the map round-trips at every point, exactly.
      for (let i = 0; i < values.length; i++) {
        const back = AA.driverToIndex(values, values[i]);
        if (Math.abs(back - i) > 1e-9) {
          throw new Error(`${file}: point ${i} at ${values[i]} mm maps back to ${back}`);
        }
      }
    }
  });

  // The sweep rail's tree on P2 (handoff the_sweep_rail_shows_the_mechanism):
  // the run the handoff names, read for what the rail shows.
  const P2_FILE = "vpa-pitch-p2-20261105-204957.json";
  if (SWEEP_RUNS.indexOf(P2_FILE) === -1) {
    console.log("SKIP  [real] P2's mechanism tree -- " + P2_FILE + " is not published here");
  } else {
    check("[real] P2's mechanism tree: three bodies, five joints typed slide, driver, " +
      "hinge and two ball-ended links, and the pitch link's two sphere centres", () => {
      const art = AA.readSweepArtifact(JSON.parse(fs.readFileSync(path.join(SWEEPS_DIR, P2_FILE), "utf8")));
      const tree = AA.sweepMechanismTree(art);
      assertEqual(tree.bodies.map((b) => [b.name, b.parts.length, b.open]),
        [["base", 3, false], ["pitch_plate", 2, true], ["blade", 2, true]]);
      assertEqual(tree.joints.map((j) => [j.name, j.words, j.bodies]), [
        ["plate_slide", "slide", ["base", "pitch_plate"]],
        ["actuator", "driver", ["base", "pitch_plate"]],
        ["blade_hinge", "hinge", ["base", "blade"]],
        ["pitch_link", "ball-ended link", ["pitch_plate", "blade"]],
        ["tan_link", "ball-ended link", ["base", "pitch_plate"]]]);
      const link = tree.joints.find((j) => j.name === "pitch_link");
      const nodes = link.features.filter((f) => f.kind === "node").map((f) => f.id);
      assertEqual(nodes, ["pitch_link_upper_sphere_centre", "pitch_link_lower_sphere_centre"]);
      console.log("      " + tree.joints.map((j) => AA.sweepJointRowWords(j)).join(" / "));
    });

    // A joint is one node (handoff coaxial_ends_share_one_3d_node), on the
    // live run and the live topology: the solver's plate slide makes the
    // hub's spindle bore and the pitch plate's one joint, and nothing else
    // on P2 has a feature at both ends of an edge that is concentric. With no
    // committed binding in the inbox (2026-11-03: 55 proposals, 0 accepted),
    // the solver is the only feature source, so these are the live merges.
    check("[real] P2: the spindle coaxiality pair is one joint at the solver's slide axis; the link " +
      "centres and the hinge stay their own nodes", () => {
      const art = AA.readSweepArtifact(JSON.parse(fs.readFileSync(path.join(SWEEPS_DIR, P2_FILE), "utf8")));
      const topo = JSON.parse(fs.readFileSync(path.join(here, "..", "..", "docs", "topologies",
        "topology_vpa_pitch_linkage.json"), "utf8"));
      const features = AA.modelSolverFeatures(art);
      const joints = AA.modelJointGroups(topo, features);
      const r2 = (p) => p.map((v) => Math.round(v * 100) / 100 + 0);
      assertEqual(joints.groups.map((g) => g.members),
        [["hub_spindle_bore_axis", "pitch_plate_spindle_bore_axis"],
         ["gas_spring_mount_bushing_bore", "gas_spring_piston_body_od"]], "the merged joints on P2");
      const asModelled = AA.modelJointWorldPoints(joints, features, {}, null);
      assertEqual(r2(asModelled.hub_spindle_bore_axis), [0, 0, 0], "as modelled (72 deg, zero travel)");
      const first = AA.modelJointWorldPoints(joints, features, {}, AA.sweepFrameAt(art, 0));
      assertEqual(r2(first.hub_spindle_bore_axis), [0, 0, 32.23], "at the first point (-7 deg): half the slide");
      const rows = {};
      joints.measured.forEach((r) => { rows[r.edge] = r; });
      // Exactly these five: since the 2026-11-05 republish the plate slide's own
      // edge (the mount's bushings on the piston body) has a solver feature at
      // both ends, and its two ends are one joint.
      assertEqual(Object.keys(rows).sort(), ["hub_blade_axis_offset",
        "hub_to_pitch_plate_spindle_coaxiality", "pitch_link_length",
        "pitch_plate_slide_bushings_to_piston_body", "tan_link_length"],
        "the edges with a solver feature at both ends");
      if (rows.pitch_link_length.merge || rows.tan_link_length.merge || rows.hub_blade_axis_offset.merge) {
        throw new Error("a link's two centres, or the spindle and the blade hinge, merged");
      }
      console.log("      " + joints.measured.map((r) => r.edge + ": " +
        (r.angleDeg === null ? "" : r.angleDeg.toFixed(3) + " deg, ") + r.distanceMm.toExponential(3) +
        " mm" + (r.merge ? " -> one joint" : "")).join(" / "));
    });
  }
}

// --- [real] the shipped alias table against the installed meshes ------------
//
// The tracked table (docs/topologies/part_mesh_aliases.json -- read from THIS
// tree, it is tracked) resolved against the real data/meshes/ provenance
// files, through resolveMeshIdentifier itself -- the exact call the deep
// link's `isolate=` makes. data/ is gitignored and lives only in the main
// checkout (repo CLAUDE.md), so from a worktree the repo-relative path is
// empty by design: fall back to the main checkout absolute path, and skip
// honestly (the viewer suite's [real]-tier convention) when neither has an
// installed mesh -- absence of data is not a failure of this code.
const realMeshesDir = [
  path.join(here, "..", "..", "data", "meshes"),
  "C:\\workspace\\tolstack\\data\\meshes",
].find((dir) => {
  try {
    return fs.readdirSync(dir).some((name) => /^[0-9a-f]{64}$/.test(name));
  } catch (_) {
    return false;
  }
});

function realMeshList() {
  return fs.readdirSync(realMeshesDir)
    .filter((name) => /^[0-9a-f]{64}$/.test(name))
    .map((sha256) => {
      const provenancePath = path.join(realMeshesDir, sha256, "provenance.json");
      if (!fs.existsSync(provenancePath)) return { sha256, label: sha256, part_id: null };
      const p = JSON.parse(fs.readFileSync(provenancePath, "utf8"));
      return { sha256, label: p.label, part_id: p.part_id };
    });
}

function shippedAliases() {
  const tablePath = path.join(here, "..", "..", "docs", "topologies", "part_mesh_aliases.json");
  return JSON.parse(fs.readFileSync(tablePath, "utf8")).aliases;
}

if (!realMeshesDir) {
  console.log("SKIP  [real] alias-table resolution -- no data/meshes/ with an installed mesh " +
    "(gitignored, main checkout only; see data/meshes/README.md)");
} else {
  check("[real] every shipped alias's topology part resolves to an installed mesh -- the deep link's own call", () => {
    const meshes = realMeshList();
    const aliases = shippedAliases();
    if (!aliases.length) {
      // An honestly-empty table is a legitimate state (no pair evidenced yet)
      // -- there is just nothing to resolve.
      console.log("      (the shipped alias table is empty -- nothing to resolve)");
      return;
    }
    for (const alias of aliases) {
      const mesh = AA.resolveMeshIdentifier(meshes, alias.topology_part, aliases);
      if (!mesh) {
        throw new Error(
          `alias "${alias.topology_part}" -> "${alias.mesh_part_id}" resolves to no installed mesh -- ` +
          "the mesh was removed or re-installed under a different part_id; " +
          "update or remove the alias (docs/topologies/part_mesh_aliases.json)");
      }
      assertEqual(mesh.part_id, alias.mesh_part_id,
        `alias "${alias.topology_part}" resolved to the wrong mesh`);
    }
  });

  // v2's two link assemblies are their machined links and bearings again
  // (213862-002: three leaves; 212956-005: three), so their members draw
  // them; the plate assembly's mesh holds ten leaves to its three members and
  // keeps its own (an_assembly_across_bodies_folds_with_a_mark_and_draws_
  // once_in_3d). Read off the tracked topology and the installed provenance.
  check("[real] v2's link assemblies are drawn by their members' meshes and the plate assembly " +
    "by its own", () => {
    const meshes = realMeshList();
    const provenance = {};
    meshes.forEach((m) => {
      const file = path.join(realMeshesDir, m.sha256, "provenance.json");
      provenance[m.sha256] = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : null;
    });
    const leaves = AA.readMeshOccurrences(meshes, provenance).leavesOf;
    const v2 = JSON.parse(fs.readFileSync(path.join(here, "..", "..", "docs", "topologies",
      "topology_vpa_end_stop_v2.json"), "utf8"));
    const covered = AA.coveredAssemblies(v2, meshes, shippedAliases(), leaves);
    console.log("      covered: " + Object.keys(covered).join(", "));
    assertEqual(covered, { pitch_link: true, tan_link_212956_005: true });
    const alone = AA.modelAloneShas(v2, meshes, shippedAliases(), leaves);
    const own = (id) => AA.resolveMeshIdentifier(meshes, id, shippedAliases()).sha256;
    assertEqual([own("pitch_link"), own("tan_link_212956_005")].filter((sha) => alone.indexOf(sha) !== -1),
      [], "neither link assembly's mesh is drawn");
    assertEqual(alone.indexOf(own("pitch_plate_215177_001")) !== -1, true, "the plate assembly's is");
  });

  // The draw cap is for a pathological part, not a real one: the store's
  // most-repeated part must sit under it, with room, so it is drawn in full.
  check("[real] the draw cap is above the most-repeated installed part", () => {
    let most = { n: 0, part: null };
    fs.readdirSync(realMeshesDir)
      .filter((name) => /^[0-9a-f]{64}$/.test(name))
      .forEach((sha256) => {
        const provenancePath = path.join(realMeshesDir, sha256, "provenance.json");
        if (!fs.existsSync(provenancePath)) return;
        const p = JSON.parse(fs.readFileSync(provenancePath, "utf8"));
        const n = ((p.extraction || {}).instances || []).length;
        if (n > most.n) most = { n, part: p.part_id };
      });
    if (!most.n) throw new Error("no installed mesh records an occurrence -- the check would pass vacuously");
    console.log(`      most-repeated: ${most.part} x${most.n}; cap ${AA.OCCURRENCE_DRAW_LIMIT}`);
    if (AA.OCCURRENCE_DRAW_LIMIT < 2 * most.n) {
      throw new Error(`the draw cap ${AA.OCCURRENCE_DRAW_LIMIT} is under twice the most-repeated ` +
        `installed part (${most.part}, ${most.n}) -- a real part is cut short or about to be`);
    }
  });

  // The per-study trace against the real projection (handoff study_3d_flyout):
  // planStudyTrace over every real study must produce only installed-mesh
  // ghosts and honest gap lists, and any study naming the aliased gas-spring
  // part must resolve it -- the same call the flyout's `trace` boot makes.
  const realProjectionPath = [
    path.join(here, "..", "..", "data", "projections", "viewer", "topologies.json"),
    "C:\\workspace\\tolstack\\data\\projections\\viewer\\topologies.json",
  ].find((p) => fs.existsSync(p));
  const realBindingsPath = [
    path.join(here, "..", "..", "data", "projections", "feature-identity", "bindings.json"),
    "C:\\workspace\\tolstack\\data\\projections\\feature-identity\\bindings.json",
  ].find((p) => fs.existsSync(p));

  const realProjectionStale = realProjectionPath && staleProjectionReason(realProjectionPath);
  if (!realProjectionPath) {
    console.log("SKIP  [real] planStudyTrace over the real projection -- no " +
      "data/projections/viewer/topologies.json (gitignored, main checkout only)");
  } else if (realProjectionStale) {
    console.log("SKIP  [real] planStudyTrace over the real projection -- " +
      "topologies.json was not built from this tree: " + realProjectionStale);
  } else {
    check("[real] planStudyTrace over every real study: ghosts are installed meshes, " +
      "gaps are honest lists, the aliased part resolves where a study names it", () => {
      const projection = JSON.parse(fs.readFileSync(realProjectionPath, "utf8"));
      // bindings.json may legitimately not exist yet (nothing bound) -- that
      // reads as null, the same absent state the app itself loads.
      const identity = realBindingsPath
        ? JSON.parse(fs.readFileSync(realBindingsPath, "utf8"))
        : null;
      const meshes = realMeshList();
      const installed = new Set(meshes.map((m) => m.sha256));
      const aliases = shippedAliases();
      let studies = 0;
      let aliasedResolved = 0;
      for (const topology of projection.topologies) {
        for (const study of topology.studies || []) {
          studies++;
          const plan = AA.planStudyTrace(topology, study, identity, meshes, aliases);
          for (const sha of plan.ghosts) {
            if (!installed.has(sha)) {
              throw new Error(`study ${study.id}: ghost ${sha} is not an installed mesh`);
            }
          }
          for (const p of plan.parts) {
            if (p.sha256 === null && plan.missingParts.indexOf(p.part) === -1) {
              throw new Error(`study ${study.id}: unresolved part ${p.part} not in missingParts`);
            }
          }
          if (plan.parts.some((p) => p.part === "gas_spring_mount_213668_002" && p.sha256)) {
            aliasedResolved++;
          }
        }
      }
      if (!studies) throw new Error("the real projection carries no studies at all");
      // Only meaningful if some study actually names the aliased part; if none
      // does, say so rather than failing on data this check does not own.
      if (!aliasedResolved) {
        console.log("      (no real study names gas_spring_mount_213668_002 -- " +
          "the alias-resolution leg of this check found nothing to resolve)");
      }
    });
  }

  // Every open proposal is a candidate row on some end the bind rail lists
  // (a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there): the
  // topology-level rail lists every edge, and each edge's row opens to both
  // ends' lists. Re-measured on every run against the projection on disk.
  const realContactPath = [
    path.join(here, "..", "..", "data", "projections", "feature-identity", "contact_suggestions.json"),
    "C:\\workspace\\tolstack\\data\\projections\\feature-identity\\contact_suggestions.json",
  ].find((p) => fs.existsSync(p));
  if (!realProjectionPath || !realBindingsPath || !realContactPath) {
    console.log("SKIP  [real] every open proposal is a candidate row -- the viewer, feature-identity " +
      "or contact projection is not on disk (gitignored, main checkout only)");
  } else {
    check("[real] every open proposal is a candidate row on an end of some edge, and every " +
      "candidate row says why it is there", () => {
      const projection = JSON.parse(fs.readFileSync(realProjectionPath, "utf8"));
      const identity = JSON.parse(fs.readFileSync(realBindingsPath, "utf8"));
      const contact = JSON.parse(fs.readFileSync(realContactPath, "utf8"));
      let open = 0;
      let reached = 0;
      let rows = 0;
      let contactRows = 0;
      for (const topology of projection.topologies) {
        const lists = {};
        for (const edge of topology.edges || []) {
          for (const direction of AA.DIRECTIONS) {
            const list = AA.endCandidates(identity, contact, topology.id, { edgeId: edge.id, direction });
            lists[edge.id + "|" + direction] = list;
            rows += list.length;
            for (const r of list) {
              if (r.kind === AA.CANDIDATE_ROW_KINDS[1]) contactRows++;
              if (!r.reason) throw new Error(`${edge.id} ${direction} face ${r.faceId}: no stateable reason`);
            }
          }
        }
        for (const row of identity.stack_keys || []) {
          const k = row.stack_key || {};
          if (k.kind !== "topology_edge" || k.topology_id !== topology.id) continue;
          for (const p of row.proposals || []) {
            open++;
            const list = lists[k.edge_id + "|" + p.direction] || [];
            if (list.some((r) => r.proposal && r.proposal.event_id === p.event_id)) reached++;
          }
        }
      }
      console.log(`      ${reached}/${open} open proposals are candidate rows; ${rows} rows, ` +
        `${contactRows} of them the contact engine's`);
      if (!open) throw new Error("no open proposal on disk -- the check would pass vacuously");
      assertEqual(reached, open);
    });
  }
}


// --- [real] the classifier, and the suggestion rules, over the installed
// --- meshes -----------------------------------------------------------------
//
// The classifier's own [real] tier: every mesh in data/meshes/, classified,
// with the rate reported and a floor under it -- so the hit rates quoted in
// docs/sessions/lessons/LESSONS_20260921_annotate_face_suggestions.md are
// re-measured on every run rather than being a number that decays. Same
// gitignored-data posture as the two checks above: data/ lives only in the
// main checkout, so from a worktree this falls back to the absolute path and
// skips honestly when there is no mesh at all.
//
// It also pins GROUND TRUTH on three parts whose dimensions are stated on
// documents this repo already cites. To be completely clear about what that
// is and is not: these assertions check that the GEOMETRY READER reads a known
// shape correctly. They are not a measurement of a part, they supply no stack
// value, and nothing in the app renders or writes them --
// docs/ANNOTATION_SURFACE.md's decision 1 is untouched. A number here that
// disagrees with the drawing means the classifier is broken, and that is the
// only thing it is allowed to mean.
if (realMeshesDir) {
  const readRealMesh = (sha256) => {
    const dir = path.join(realMeshesDir, sha256);
    const manifest = JSON.parse(fs.readFileSync(path.join(dir, "manifest.json"), "utf8"));
    const typed = (name, Kind) => {
      const raw = fs.readFileSync(path.join(dir, name));
      return new Kind(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength));
    };
    return {
      manifest,
      positions: typed(manifest.positions_file, Float32Array),
      indices: typed(manifest.indices_file, Uint32Array),
      faceIds: typed(manifest.face_ids_file, Uint32Array),
    };
  };
  const realClassCache = {};
  const classifyReal = (sha256) => {
    if (!realClassCache[sha256]) {
      const mesh = readRealMesh(sha256);
      realClassCache[sha256] = AA.classifyPartFaces(mesh.manifest.faces, mesh.positions,
        mesh.indices, mesh.faceIds);
    }
    return realClassCache[sha256];
  };
  const byPartId = (partId) => {
    const found = realMeshList().filter((m) => m.part_id === partId)[0];
    return found ? found.sha256 : null;
  };
  const roundTo = (value, places) => Math.round(value * Math.pow(10, places)) / Math.pow(10, places);

  // The floor, not the measurement: the point of the number is to be reported,
  // and the point of the floor is that a threshold edit which quietly halves
  // the classifier fails here. It sits well under the measured rate on purpose
  // -- a tighter floor would redden whenever a mesh is installed or replaced,
  // and this check does not own what is in the mesh store.
  //
  // 0.45 until 2026-09-30, when rotorkit's pitch-linkage extraction installed
  // the hub (286 solids) and three blade bonded assemblies and took the store
  // from 11075 faces at 60.2% to 35635 at 38.8%. Nothing about the classifier
  // moved: a blade's outer mould line and a hub's cast transitions are swept
  // and freeform, and `other` is the right answer for every one of them. This
  // is the floor doing what its own comment says it must not do -- firing on a
  // mesh being installed -- so the number moves with the store rather than the
  // store being argued with.
  const CLASSIFIED_FRACTION_FLOOR = 0.25;

  check("[real] every installed mesh classifies, and the rate over the whole " +
    "store stays above the floor", () => {
    // Keyed by the GENERATED vocabulary, not by a hand-written trio: a class
    // Python adds and this harness has no counter for would otherwise land in
    // neither the numerator nor the denominator, and the rate would stay
    // comfortably above its floor while nobody could see the new faces at all.
    const zeroed = () => {
      const counts = {};
      AA.SURFACE_CLASSES.forEach((word) => { counts[word] = 0; });
      return counts;
    };
    const totals = zeroed();
    const reasons = {};
    const perPart = [];
    realMeshList().forEach((mesh) => {
      const classes = classifyReal(mesh.sha256);
      const counts = zeroed();
      classes.forEach((c, index) => {
        if (!c) throw new Error(`${mesh.part_id}: face ${index} got no classification at all`);
        if (c.surface === "other" && !c.why) {
          throw new Error(`${mesh.part_id}: face ${index} is "other" with no reason`);
        }
        if (!Object.prototype.hasOwnProperty.call(counts, c.surface)) {
          throw new Error(`${mesh.part_id}: face ${index} answered "${c.surface}", ` +
            "which is not in SURFACE_CLASSES");
        }
        counts[c.surface]++;
        if (c.surface === "other") reasons[c.why] = (reasons[c.why] || 0) + 1;
      });
      if (classes.length === 0) {
        throw new Error(`${mesh.part_id}: classified no faces`);
      }
      Object.keys(counts).forEach((k) => { totals[k] += counts[k]; });
      perPart.push({ part: mesh.part_id, n: classes.length, counts: counts });
    });
    const n = AA.SURFACE_CLASSES.reduce((sum, word) => sum + totals[word], 0);
    if (!n) throw new Error("no faces were classified at all");
    const fraction = (n - totals.other) / n;
    console.log(`      ${n} faces over ${perPart.length} meshes: ` +
      AA.SURFACE_CLASSES.map((w) => `${totals[w]} ${w}`).join(", ") +
      ` (${(100 * fraction).toFixed(1)}% classified)`);
    Object.keys(reasons).sort((a, b) => reasons[b] - reasons[a]).forEach((why) => {
      console.log(`        ${String(reasons[why]).padStart(5)}  ${why}`);
    });
    if (fraction < CLASSIFIED_FRACTION_FLOOR) {
      throw new Error(`only ${(100 * fraction).toFixed(1)}% of faces classified, under the ` +
        `${(100 * CLASSIFIED_FRACTION_FLOOR).toFixed(0)}% floor -- a threshold in ` +
        "AA.FACE_CLASSIFY has been tightened past what the mesh store looks like");
    }
  });

  check("[real] ground truth: the NAS1149V0332H washer is read as the part the " +
    "217755 parts list describes -- two flats and four half-cylinders", () => {
    const sha = byPartId("asm217755_NAS1149V0332H");
    if (!sha) {
      console.log("      (asm217755_NAS1149V0332H is not installed -- nothing to check)");
      return;
    }
    const classes = classifyReal(sha);
    // .203 x .438 x .032 in, per the nomenclature the topology's own part note
    // carries (docs/topologies/topology_pitch_link_to_pitch_plate.json). In mm:
    // OD 11.125 (r 5.5626), ID 5.156 (r 2.5781), thickness 0.813.
    const planes = classes.filter((c) => c.surface === "planar");
    const cylinders = classes.filter((c) => c.surface === "cylindrical");
    assertEqual([planes.length, cylinders.length, classes.length - planes.length - cylinders.length],
      [2, 4, 0], "the washer is not two flats and four round faces");
    // Compared with a tolerance rather than a rounded equality: the nomenclature
    // is in inches and the mesh is in mm, so the expected value is a conversion
    // and pinning its last decimal would be pinning a rounding rule.
    const radii = cylinders.map((c) => c.radius).sort((a, b) => a - b);
    [2.5781, 2.5781, 5.5626, 5.5626].forEach((want, i) => {
      if (Math.abs(radii[i] - want) > 0.002) {
        throw new Error("the washer's radii are not the .203/.438 in the parts list " +
          "names: got " + JSON.stringify(radii.map((r) => roundTo(r, 4))));
      }
    });
    // The two flats are parallel and 0.032 in apart -- which is what a
    // correctly-read plane offset looks like, and is not a dimension this repo
    // publishes from geometry.
    if (!AA.facesParallel(planes[0], planes[1])) {
      throw new Error("the washer's two faces did not read as parallel");
    }
    const apart = Math.abs(Math.abs(planes[0].offset) - Math.abs(planes[1].offset));
    if (Math.abs(apart - 0.813) > 0.01) {
      throw new Error("the washer's two planes are " + apart + " apart, not 0.813");
    }
  });

  check("[real] ground truth: the 214820-002 bushing's bore is the .1900 in the " +
    "parts list names, and its four chamfers are cones -- so they are OTHER", () => {
    const sha = byPartId("asm217755_214820_002");
    if (!sha) {
      console.log("      (asm217755_214820_002 is not installed -- nothing to check)");
      return;
    }
    const classes = classifyReal(sha);
    const radii = classes.filter((c) => c.surface === "cylindrical")
      .map((c) => roundTo(c.radius, 3)).sort((a, b) => a - b);
    // .1900 in ID = 4.826 mm, so r = 2.413. The OD's 4.253 is not on a document
    // in this repo and is reported rather than pinned to a source.
    assertEqual(radii, [2.413, 2.413, 4.253, 4.253],
      "the bushing's bore is not the .1900 in ID the 217755 parts list names");
    // Eight chamfer faces, every one of them a cone. A cone read as a cylinder
    // would put four chamfers into every bore's candidate list.
    const others = classes.filter((c) => c.surface === "other");
    assertEqual(others.length, 8, "the bushing's chamfer count moved");
    // A cone read as a cylinder would put four chamfers into every bore's
    // candidate list; a cone read as a SPHERE would put a joint centre into a
    // solver. Each chamfer is one band of quads, a shape that fits a sphere
    // exactly and means nothing by it -- so that is the refusal to expect.
    others.forEach((c) => {
      if (c.why.indexOf("one band of quads") === -1) {
        throw new Error("a bushing chamfer was refused for the wrong reason: " + c.why);
      }
    });
    if (classes.some((c) => c.surface === "spherical")) {
      throw new Error("a chamfer on a plain bushing was read as a sphere");
    }
  });

  check("[real] ground truth: the MS14101-3 pitch-link bearing reads as its own " +
    "catalog page, and its ball centre is the part origin", () => {
    const sha = byPartId("asm217755_MS14101_3_815597cb");
    if (!sha) {
      console.log("      (asm217755_MS14101_3_815597cb is not installed -- nothing to check)");
      return;
    }
    const classes = classifyReal(sha);
    // The numbers come from docs/spec_library/events/0006 (RBC Aerospace plain
    // bearings, p. 21, MS14101 grooved dash -3), which is a document this repo
    // has read and recorded: bore B 4.826 mm (-0.013), OD D 14.288 mm (-0.013),
    // and two width columns, 7.14 mm (+/-0.13) and 5.54 mm (+0/-0.05). What
    // this check is: proof that the geometry reader reads a known part. It is
    // not a measurement of the part and it supplies no stack value.
    const diameters = classes.filter((c) => c.surface === "cylindrical")
      .map((c) => 2 * c.radius).sort((a, b) => a - b);
    const unique = diameters.filter((d, i) => i === 0 || Math.abs(d - diameters[i - 1]) > 1e-6);
    assertEqual(unique.map((d) => roundTo(d, 3)), [4.820, 14.282],
      "the bearing's two diameters are not the .1900 bore and the .5625 OD");
    if (!(unique[0] >= 4.813 && unique[0] <= 4.826)) {
      throw new Error("the bore " + unique[0] + " is outside the catalog's 4.813-4.826");
    }
    if (!(unique[1] >= 14.275 && unique[1] <= 14.288)) {
      throw new Error("the OD " + unique[1] + " is outside the catalog's 14.275-14.288");
    }
    // The two plane PAIRS, as a set. Which catalog column is which is NOT
    // asserted: the recorded event names its 5.54 column "ball width", and the
    // mesh puts the wider pair on the solid that carries the bore. Nothing in
    // this repo settles that, and a guard is the wrong place to decide it.
    const offsets = classes.filter((c) => c.surface === "planar")
      .map((c) => roundTo(Math.abs(c.offset), 3));
    const widths = offsets.filter((o, i) => offsets.indexOf(o) === i)
      .map((o) => roundTo(2 * o, 2)).sort((a, b) => a - b);
    assertEqual(widths, [5.54, 5.54, 7.11],
      "the bearing's face pairs are not the catalog's two width columns " +
      "(5.536/5.538 read to two places is 5.54 twice -- the race's two ends)");
    // And the sphere, which is the whole reason this part is here: four
    // spherical faces, the ball and the seat it turns in, both centred on the
    // part's own origin. THAT is what makes a joint centre computable from a
    // placement alone -- it is why the two instances of this bearing stand
    // 105.99 apart in the assembly frame without a single face being bound.
    const spheres = classes.filter((c) => c.surface === "spherical");
    assertEqual(spheres.length, 4, "the bearing's spherical face count moved");
    const radii = spheres.map((c) => roundTo(c.radius, 3)).sort((a, b) => a - b);
    assertEqual(radii, [5.147, 5.147, 5.198, 5.198],
      "the ball and the race seat are not the two spherical radii");
    if (!(radii[3] > radii[0])) {
      throw new Error("the race seat is not larger than the ball it holds");
    }
    spheres.forEach((c) => {
      c.centre.forEach((v) => {
        if (Math.abs(v) > 1e-3) {
          throw new Error("a spherical centre is off the part origin: " +
            JSON.stringify(c.centre));
        }
      });
    });
  });

  check("[real] the mating fit, measured: the NAS6403U11D shank and the " +
    "214820-002 bore agree to 0.3%, and that narrows the bolt's round faces", () => {
    const boltSha = byPartId("asm217755_NAS6403U11D");
    const bushingSha = byPartId("asm217755_214820_002");
    if (!boltSha || !bushingSha) {
      console.log("      (the bolt or the bushing is not installed -- nothing to fit)");
      return;
    }
    const bolt = classifyReal(boltSha);
    const bushing = classifyReal(bushingSha);
    const bore = bushing.filter((c) => c.surface === "cylindrical" && c.radius < 3)[0];
    if (!bore) throw new Error("the bushing's bore did not classify");
    const boltCylinders = bolt.filter((c) => c.surface === "cylindrical");
    const matching = boltCylinders.filter((c) => AA.radiiMatch(c, bore));
    console.log(`      bore r=${roundTo(bore.radius, 4)}; ` +
      `bolt round faces ${boltCylinders.length} -> ${matching.length} at that radius ` +
      `(${matching.map((c) => roundTo(c.radius, 4)).join(", ")})`);
    if (!matching.length) {
      throw new Error("no face of the bolt reads at the bushing bore's radius -- " +
        "the shank and the bore it passes through are a fit");
    }
    if (matching.length >= boltCylinders.length) {
      throw new Error("the radius relation narrowed nothing: " + matching.length +
        " of " + boltCylinders.length + " round faces matched");
    }
    // The cotter hole is the face this must NOT keep: it is round, on the same
    // part, and half the diameter.
    matching.forEach((c) => {
      if (c.radius < 2) {
        throw new Error("the cotter hole (r " + roundTo(c.radius, 4) +
          ") matched the bore's radius");
      }
    });
  });

  check("[real] the planner end to end over real geometry: a diametral " +
    "interface between the bolt and the bushing reaches the cross-part stage", () => {
    const boltSha = byPartId("asm217755_NAS6403U11D");
    const bushingSha = byPartId("asm217755_214820_002");
    if (!boltSha || !bushingSha) {
      console.log("      (the bolt or the bushing is not installed -- nothing to plan)");
      return;
    }
    // A SYNTHETIC topology over REAL meshes, and it is synthetic for a reason
    // worth writing down: the two diametral cross-part interfaces the live
    // topologies model (topology_pitch_system's `pitch_plate_link_hole` and
    // `pitch_link_arm_hole`) each have one half on `pitch_link`, which has no
    // installed mesh -- so the cylindrical leg of `mating_fit` has no live
    // end-to-end case yet. This is the shape it will have when one arrives.
    // See ISSUE_20260921_cross_part_face_relations_need_assembly_placement.md.
    const topology = {
      id: "fit_probe",
      nodes: [
        { id: "bore_wall", name: "bushing bore wall", kind: "mating_surface" },
        { id: "bore_far", name: "bushing far face", kind: "datum_feature" },
        { id: "shank_end", name: "end of the bolt's full cylindrical shank",
          kind: "datum_feature" },
      ],
      edges: [
        { id: "bore_depth", name: "bushing bore depth", kind: "structural",
          part: "asm217755_214820_002", from: "bore_wall", to: "bore_far" },
        { id: "shank_in_bore", name: "bolt shank diameter in the bore", kind: "structural",
          part: "asm217755_NAS6403U11D", from: "bore_wall", to: "shank_end" },
      ],
    };
    const meshes = realMeshList();
    const faceClasses = {};
    faceClasses[boltSha] = classifyReal(boltSha);
    faceClasses[bushingSha] = classifyReal(bushingSha);
    const bore = faceClasses[bushingSha]
      .filter((c) => c.surface === "cylindrical" && c.radius < 3)[0];

    const wide = AA.planFaceSuggestions({
      topology: topology, edgeId: "shank_in_bore", identityProjection: null,
      meshes: meshes, aliases: [], faceClasses: faceClasses,
    });
    const wideEnd = wide.ends.filter((e) => e.direction === "from")[0];
    assertEqual(wideEnd.surface, "cylindrical", "a bore wall did not ask for a round face");
    assertEqual(wideEnd.stage, "surface_class", "stage 1 claimed a narrowing");

    const narrowed = AA.planFaceSuggestions({
      topology: topology, edgeId: "shank_in_bore",
      identityProjection: {
        schema: "joby.tolerance_stack/feature-identity-projection/v0",
        stack_keys: [{
          stack_key: AA.topologyEdgeKey(topology.id, "bore_depth"), state: "bound",
          bindings: [{ event_id: "probe-1", direction: "from",
            geometry_key: { source_step_sha256: bushingSha, face_id: bore.faceId } }],
          owner_not_in_set: [], history: ["probe-1"],
        }],
      },
      meshes: meshes, aliases: [], faceClasses: faceClasses,
    });
    const narrowEnd = narrowed.ends.filter((e) => e.direction === "from")[0];
    assertEqual(narrowEnd.stage, "mating_fit", "the cross-part stage was not reached");
    assertEqual(narrowEnd.relation, "same_radius", "the wrong relation was asserted");
    console.log(`      bolt round faces at a bore-wall interface: ` +
      `${wideEnd.candidates.length} -> ${narrowEnd.candidates.length} once the ` +
      `bushing bore is bound`);
    if (narrowEnd.candidates.length >= wideEnd.candidates.length) {
      throw new Error("binding the other half of the interface narrowed nothing");
    }
    if (!narrowEnd.candidates.length) {
      throw new Error("binding the other half of the interface emptied the list");
    }
  });

  // The live joint, end to end: the two shapes the handoff's definition of done
  // names, over the real projection and the real meshes.
  const livePitchLinkPath = [
    path.join(here, "..", "..", "data", "projections", "viewer", "topologies.json"),
    "C:\\workspace\\tolstack\\data\\projections\\viewer\\topologies.json",
  ].find((candidate) => fs.existsSync(candidate));

  const livePitchLinkStale = livePitchLinkPath && staleProjectionReason(livePitchLinkPath);
  if (!livePitchLinkPath) {
    console.log("SKIP  [real] face suggestions over the live pitch-link joint -- no " +
      "data/projections/viewer/topologies.json (gitignored, main checkout only)");
  } else if (livePitchLinkStale) {
    console.log("SKIP  [real] face suggestions over the live pitch-link joint -- " +
      "topologies.json was not built from this tree: " + livePitchLinkStale);
  } else {
    check("[real] the live pitch-link joint: a diametral element suggests only " +
      "round faces, a thickness only flat ones, and one end bound narrows the other", () => {
      const projection = JSON.parse(fs.readFileSync(livePitchLinkPath, "utf8"));
      const topology = projection.topologies
        .filter((t) => t.id === "vpa_pitch_linkage")[0];
      if (!topology) throw new Error("the real projection carries no vpa_pitch_linkage");
      const meshes = realMeshList();
      const aliases = shippedAliases();
      const faceClasses = {};
      topology.edges.forEach((edge) => {
        if (!edge.part) return;
        const mesh = AA.resolveMeshIdentifier(meshes, edge.part, aliases);
        if (mesh) faceClasses[mesh.sha256] = classifyReal(mesh.sha256);
      });
      const planFor = (edgeId, identity) => AA.planFaceSuggestions({
        topology: topology, edgeId: edgeId, identityProjection: identity || null,
        meshes: meshes, aliases: aliases, faceClasses: faceClasses,
      });
      const surfaceOf = (sha, faceId) => faceClasses[sha][faceId].surface;

      // A diametral element: `cotter_hole_from_point`'s `from` end is the
      // cotter-pin hole centreline, on the bolt.
      const diametral = planFor("cotter_hole_from_point");
      const holeEnd = diametral.ends.filter((e) => e.direction === "from")[0];
      assertEqual(holeEnd.surface, "cylindrical",
        "the cotter-pin hole interface did not ask for a round face");
      if (!holeEnd.candidates.length) throw new Error("the bolt offered no round face");
      holeEnd.candidates.forEach((faceId) => {
        assertEqual(surfaceOf(diametral.sha256, faceId), "cylindrical",
          "a flat face was suggested for a hole");
      });

      // A length between faces: the washer's thickness, on the washer.
      const thickness = planFor("washer_nas1149v0332");
      thickness.ends.forEach((end) => {
        assertEqual(end.surface, "planar", "a washer thickness asked for a round face");
        end.candidates.forEach((faceId) => {
          assertEqual(surfaceOf(thickness.sha256, faceId), "planar",
            "a round face was suggested for a thickness");
        });
      });

      // One end bound narrows the other. The plain bushing's own length: two
      // flat ends, one bound, and the other is the one parallel to it.
      const bushingPlan = planFor("bushing_214820");
      const bushingSha = bushingPlan.sha256;
      const flat = bushingPlan.ends[0].candidates
        .filter((faceId) => surfaceOf(bushingSha, faceId) === "planar");
      if (flat.length < 2) throw new Error("the bushing offered fewer than two flat faces");
      const before = bushingPlan.ends.filter((e) => e.direction === "to")[0];
      const after = planFor("bushing_214820", {
        schema: "joby.tolerance_stack/feature-identity-projection/v0",
        stack_keys: [{
          stack_key: AA.topologyEdgeKey(topology.id, "bushing_214820"), state: "bound",
          bindings: [{ event_id: "probe-1", direction: "from",
            geometry_key: { source_step_sha256: bushingSha, face_id: flat[0] } }],
          owner_not_in_set: [], history: ["probe-1"],
        }],
      }).ends.filter((e) => e.direction === "to")[0];
      assertEqual(after.stage, "same_part_relation", "the same-part stage was not reached");
      assertEqual(after.relation, "parallel", "the wrong relation was asserted");
      console.log(`      pitch-link joint: cotter hole ${holeEnd.candidates.length} round ` +
        `faces on the bolt; washer thickness ${thickness.ends[0].candidates.length} flat faces; ` +
        `bushing length ${before.candidates.length} -> ${after.candidates.length} once one ` +
        `end is bound`);
      if (after.candidates.length >= before.candidates.length) {
        throw new Error("binding one end of the bushing length narrowed nothing");
      }
      if (after.candidates.indexOf(flat[0]) !== -1) {
        throw new Error("the face already bound is still being suggested");
      }
    });
  }
}

(async () => {
  for (const run of checks) await run();
  console.log(`\n${passed}/${passed + failed} passed`);
  process.exit(failed ? 1 : 0);
})();
