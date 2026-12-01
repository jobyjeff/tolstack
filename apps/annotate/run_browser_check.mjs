// Real-browser check for the annotate app's SWEEP MODE, and the pass that
// produces its screenshot evidence (handoff kinematic_sweep_animation).
//
//   node apps/annotate/run_browser_check.mjs
//   node apps/annotate/run_browser_check.mjs --shots docs/sessions/lessons/assets
//
// WHY THIS EXISTS WHEN THIS APP'S README SAYS BROWSER AUTOMATION IS NOT RUN
// HERE. That rule (LESSONS_20260904_step_tessellation_spike.md) is about
// driving Jeff's own live browser session, which a headful run hijacks. This
// is the same infrastructure apps/viewer's TRUTH tier already uses and the
// same non-negotiables (forge CONVENTIONS.md §7): playwright-core only, the
// INSTALLED Chrome through `channel`, headless, over a CDP pipe. Nothing here
// touches a session a human is using.
//
// It runs against `?mock=1`, whose sweep run is a synthetic crank-slider
// solved in closed form in fixtures.js -- so this check needs no folder
// grant, no published artifact from the linkage repo, and no installed mesh
// store. What it cannot therefore prove is anything about the REAL run's
// geometry; that is what the screenshots against a published run are for, and
// the lesson says which claims rest on which.
//
// playwright-core lives in the MAIN checkout's node_modules (gitignored), so
// from a worktree this resolves it there -- the same worktree escape hatch
// every other real tier in this repo has.
import { createServer } from "node:http";
import { readFile, readdir, mkdir, writeFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, join, extname, normalize, sep, resolve } from "node:path";
import { CLOCK } from "../../scripts/virtual_clock.mjs";
import { takeTheBrowserSlot, loadPlaywright, launchBrowser }
  from "../../scripts/browser_runner.mjs";

process.env.PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD = "1";

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = normalize(join(HERE, "..", ".."));
// normalize(): the path-escape guard below compares with `startsWith(root +
// sep)`, and a forward-slash root never prefixes a back-slash join on Windows
// -- which 403s every real-data read with no hint as to why.
const MAIN_CHECKOUT = normalize("C:/workspace/tolstack");
const CHANNELS = ["chrome", "msedge"];

// The apps/ directory is the server root, not apps/annotate: index.html loads
// ../viewer/storage/adapter.js, ../viewer/warning_icon.js and
// ../viewer/vocab.gen.js as siblings, and a server rooted one level deeper
// 403s all three (storage/adapter.js's own error message says so).
const APPS_DIR = join(REPO, "apps");
// ...and `/data/` from wherever the installed meshes and the published sweep
// runs actually are. `data/` is gitignored and shared by every worktree (repo
// CLAUDE.md), so from a worktree that is the main checkout.
const DATA_ROOTS = [REPO, MAIN_CHECKOUT];
const MIME = {
  ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript",
  ".css": "text/css", ".json": "application/json", ".png": "image/png",
};

// What FsaAdapter.listMeshes() builds by enumerating data/meshes/ -- the one
// thing a plain static server cannot answer.
async function meshIndex() {
  // EVERY root, first match per sha256 -- not the first root that merely has
  // the directory. A worktree has an empty `data/meshes/` of its own (data/
  // is gitignored and shared, repo CLAUDE.md), so "the first root that has
  // the folder" answered with nothing and every part read as having no
  // installed mesh.
  const out = [];
  const seen = {};
  for (const root of DATA_ROOTS) {
    const dir = join(root, "data", "meshes");
    if (!existsSync(dir)) continue;
    for (const name of await readdir(dir)) {
      if (seen[name]) continue;
      const where = join(dir, name, "provenance.json");
      if (!existsSync(where)) continue;
      seen[name] = true;
      const provenance = JSON.parse(await readFile(where, "utf8"));
      out.push({ sha256: name, label: provenance.label, part_id: provenance.part_id });
    }
  }
  return out;
}

// What FsaAdapter.listSweepRuns() enumerates -- the published run ids, from
// the first root whose inbox holds any. The ORDER is not decided here: the
// page reads each run and orders them with AA.orderSweepRuns, the same
// function every adapter answers through.
async function sweepRunIndex() {
  for (const root of DATA_ROOTS) {
    const dir = join(root, "data", "inbox", "linkage-sweeps");
    if (!existsSync(dir)) continue;
    const ids = (await readdir(dir)).filter((n) => /\.json$/i.test(n))
      .map((n) => n.replace(/\.json$/i, ""));
    if (ids.length) return ids;
  }
  return [];
}

function startServer() {
  return new Promise((ok) => {
    const server = createServer(async (req, res) => {
      try {
        const urlPath = decodeURIComponent((req.url || "/").split("?")[0]);
        // The browser asks for this on its own and nothing here serves one;
        // a 404 for it would otherwise be the single entry in the "no
        // uncaught error" check and send a reader chasing the app.
        if (urlPath === "/favicon.ico") { res.writeHead(204).end(); return; }
        // Two endpoints the real-data harness needs and no transport has:
        // the mesh LIST (FSA enumerates a directory; HTTP cannot) and this
        // tree's alias table, which is tracked and therefore in the worktree
        // rather than under data/.
        if (urlPath === "/data/inbox/linkage-sweeps/index.json") {
          res.writeHead(200, { "content-type": "application/json" })
            .end(JSON.stringify(await sweepRunIndex()));
          return;
        }
        if (urlPath === "/data/meshes/index.json" || urlPath === "/data/__aliases.json") {
          const body = JSON.stringify(urlPath.endsWith("__aliases.json")
            ? JSON.parse(await readFile(join(REPO, "docs", "topologies", "part_mesh_aliases.json"), "utf8"))
            : await meshIndex());
          res.writeHead(200, { "content-type": "application/json" }).end(body);
          return;
        }
        const rel = normalize(urlPath).replace(/^[/\\]+/, "");
        let root = APPS_DIR;
        let full = join(APPS_DIR, rel);
        if (rel.split(sep)[0] === "data") {
          root = DATA_ROOTS.filter((r) => existsSync(join(r, rel)))[0] || DATA_ROOTS[0];
          full = join(root, rel);
        }
        if (full !== root && !full.startsWith(root + sep)) {
          res.writeHead(403).end("forbidden");
          return;
        }
        const body = await readFile(full);
        res.writeHead(200, {
          "content-type": MIME[extname(full)] || "application/octet-stream",
        });
        res.end(body);
      } catch {
        res.writeHead(404).end("not found");
      }
    });
    server.listen(0, "127.0.0.1", () => ok(server));
  });
}

let failed = 0;
let passed = 0;
function check(name, condition, detail) {
  if (condition) { passed++; console.log(`PASS  ${name}`); return true; }
  failed++;
  console.log(`FAIL  ${name}${detail ? `\n      ${detail}` : ""}`);
  return false;
}

// A screenshot waits for a fresh frame, and with the whole pitch linkage
// placed and see-through a SwiftShader frame takes longer than playwright's
// 30 s default (measured 2026-10-14: about 0.4 fps opaque, slower translucent).
const SHOT_TIMEOUT_MS = 240000;
const shotsFlag = process.argv.indexOf("--shots");
const SHOTS = shotsFlag === -1 ? null : resolve(process.argv[shotsFlag + 1]);
// `--real <run-id>` runs the same page against a PUBLISHED sweep run and the
// real installed meshes instead of the synthetic fixture. See realPass below
// for what that costs and why it is a separate pass.
const realFlag = process.argv.indexOf("--real");
const REAL_RUN = realFlag === -1 ? null : process.argv[realFlag + 1];
// The model the `[real]` passes open, named in the URL rather than left to the
// page's default. A published run names no topology of its own, so what opens is
// the default model -- v2 (the end stop alone) since 2026-11-08 -- while what
// these passes pin (every edge of the pitch linkage, the tangential link drawn at
// three occurrences, the piston heads riding the plate) is v1's, which the run was
// solved on. v1 is chosen over re-targeting each expectation at v2 because the
// run's geometry, bodies and riders are v1's: v2 declares no riders and has four
// edges where these passes count ninety-nine.
const REAL_TOPOLOGY = "vpa_pitch_linkage";

async function main() {
  takeTheBrowserSlot();
  const { chromium } = await loadPlaywright();
  const server = await startServer();
  const base = `http://127.0.0.1:${server.address().port}/annotate/index.html`;

  let browser = null;
  const failures = [];
  for (const channel of CHANNELS) {
    try {
      browser = await launchBrowser(chromium, {
        channel, headless: true,
        // WebGL in headless Chrome needs SwiftShader; without this the scene
        // constructor throws and every check below fails for the wrong reason.
        args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
      });
      break;
    } catch (err) { failures.push(`${channel}: ${String(err && err.message || err)}`); }
  }
  if (!browser) {
    console.log("SKIP  no browser channel launched:\n  " + failures.join("\n  "));
    server.close();
    process.exit(0);
  }
  // The pane is the shell's: its rail is laid out but not shown, because the
  // shell draws the same rows in its own nav (style.css, `body.an--embedded`).
  // This script reads and clicks those rows on the pane's own document, so it
  // shows the rail the way the shell's mirror reads it. The shell's own tier
  // (scripts/run_viewer_browser_tests.mjs) drives the pane as it ships.
  const newPage = browser.newPage.bind(browser);
  browser.newPage = async (...args) => {
    const page = await newPage(...args);
    await page.addInitScript(() => {
      document.addEventListener("DOMContentLoaded", () => {
        const style = document.createElement("style");
        style.textContent = "body.an--embedded .an { grid-template-columns: 260px 1fr; }" +
          "body.an--embedded .an__rail { position: static; visibility: visible; pointer-events: auto; width: auto; }";
        document.head.appendChild(style);
      });
    });
    return page;
  };
  try {
    await checkEverything(browser, base);
  } finally {
    await browser.close();
    server.close();
  }
  console.log(`\n${passed}/${passed + failed} passed`);
  process.exit(failed ? 1 : 0);
}

async function checkEverything(browser, base) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  const consoleErrors = [];
  page.on("pageerror", (err) => consoleErrors.push(String(err && err.message || err)));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  // A 404 is a console error with no URL in its text, which is unchaseable --
  // record what was actually asked for.
  page.on("requestfailed", (req) =>
    consoleErrors.push(`request failed: ${req.url()}`));
  // ...and ignore the browser's OWN favicon probe, which no page here asks
  // for and no server here serves.
  page.on("response", (res) => {
    if (res.status() >= 400 && !res.url().endsWith("/favicon.ico")) {
      consoleErrors.push(`${res.status()} ${res.url()}`);
    }
  });

  await page.goto(`${base}?embedded=1&mock=1&sweep=synthetic-demo-sweep`);
  await page.waitForFunction(() => window.__sweep && window.__sweep.frame, null,
    { timeout: 20000 });

  check("the page booted into sweep mode with no uncaught error",
    consoleErrors.length === 0, consoleErrors.join("\n      "));

  const summary = (await page.locator(".an__sweep-summary").textContent()) || "";
  check("the bar names the run, its point count and WHERE THE GEOMETRY CAME FROM",
    summary.includes("synthetic-demo-sweep") && summary.includes("80 points") &&
    summary.includes("motion sheet"), summary);
  check("the bar says how many points the solver did not settle",
    summary.includes("1 did not converge"), summary);
  // The token itself is never a FIELD of the line -- "geometry from the
  // motion sheet" is the field, and the bare word would be the drift.
  check("the raw source token is not a field of the summary line",
    !summary.split(" · ").includes("sheet"), summary);

  // EXPANDED is the resting state (handoff the_scene_pane_is_one_flyout_that_
  // reads_over_http, deliverable 5): the summary line's twisty says so.
  check("the transport, the scrubber, the speed and the loop are one line",
    (await page.locator(".an__sweep-twisty[aria-expanded=\"true\"]").count()) === 1 &&
    (await page.locator(".an__sweep-controls .an__sweep-btn").count()) === 3 &&
    (await page.locator(".an__sweep-range").count()) === 1 &&
    (await page.locator(".an__sweep-select").count()) === 2);

  // FOLDED: the twisty puts the controls and the numbers away, the line then
  // carries the frame's blade pitch and actuator travel, and the gate line --
  // a warning -- stays. Away from the as-modelled pose so the gate is up.
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#0"]));
  await page.locator(".an__sweep-twisty").click();
  const foldedFigures = (await page.locator(".an__sweep-figures").textContent().catch(() => "")) || "";
  check("folded, the sweep bar is its summary line, the frame's two figures and the gate",
    (await page.locator(".an__sweep-twisty[aria-expanded=\"false\"]").count()) === 1 &&
    (await page.locator(".an__sweep-controls").count()) === 0 &&
    (await page.locator(".an__sweep-readouts").count()) === 0 &&
    foldedFigures.includes("blade pitch") && foldedFigures.includes("actuator travel") &&
    (await page.locator(".an__sweep-gate").isVisible()), foldedFigures);
  // Remembered for the session: a repaint (a step) keeps it folded.
  await page.evaluate(() => window.AnnotateApp.exec(["step", "1"]));
  check("folded stays folded across a repaint, and its figures follow the frame",
    (await page.locator(".an__sweep-controls").count()) === 0 &&
    ((await page.locator(".an__sweep-figures").textContent()) || "") !== foldedFigures);
  await page.locator(".an__sweep-twisty").click();
  check("the same twisty unfolds it again",
    (await page.locator(".an__sweep-controls .an__sweep-btn").count()) === 3 &&
    (await page.locator(".an__sweep-figures").count()) === 0);

  // The readouts, as rendered -- the four numbers that are the verification.
  const readoutText = await page.locator(".an__sweep-readouts").innerText();
  for (const want of ["blade pitch (solved)", "blade pitch (reference)",
    "blade pitch difference", "actuator travel", "pitch link length", "residual norm"]) {
    check(`the readouts render "${want}"`, readoutText.includes(want), readoutText);
  }
  check("no readout label renders an underscore at the reader",
    !readoutText.split("\n").some((line) => /\w_\w/.test(line)), readoutText);

  // THE LINK LENGTH HOLDS. The whole point of the surface: scrub the sweep
  // end to end and the two-force member's measured |A - B| never moves off
  // the length it is supposed to hold.
  const lengths = await page.evaluate(() => {
    const out = [];
    const sweep = window.__sweep;
    for (let i = 0; i < sweep.artifact.points.length; i++) {
      const frame = window.AnnotateApp.sweepFrameAt(sweep.artifact, i);
      const row = window.AnnotateApp.sweepReadouts(sweep.artifact, frame)
        .filter((r) => r.key === "link:pitch_link")[0];
      out.push([row.value, row.expected]);
    }
    return out;
  });
  const worstLength = Math.max(...lengths.map(([v, e]) => Math.abs(v - e)));
  check("the two-force member holds its length across the whole sweep",
    worstLength < 1e-9, `worst |A-B| - length = ${worstLength}`);

  // The frame rule, both ways, through a real scrub -- and it lives in ONE place:
  // the gate line, which names where the pose is and goes there.
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#79"]));
  check("at the as-modelled point, picking is on and the gate line is not shown",
    !(await page.locator(".an__sweep-gate").isVisible()));
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#0"]));
  const gate = (await page.locator(".an__sweep-gate").innerText()).trim();
  check("away from it, picking is off and the gate line says where the pose is",
    gate.includes("as-modelled") && gate.includes("frame 80 of 80"), gate);
  // A refused click pulses the gate line; it raises no second message.
  const bannerBefore = await page.locator("#notice-text").innerText();
  await page.evaluate(() => window.__scene.onPick({ sha256: "0".repeat(64), faceId: 0 }));
  check("a click away from the pose pulses the gate line and raises no banner",
    (await page.locator(".an__sweep-gate").getAttribute("class")).includes("an__sweep-gate--pulse") &&
    (await page.locator("#notice-text").innerText()) === bannerBefore,
    await page.locator("#notice-text").innerText());
  await page.locator(".an__sweep-gate button").click();
  check("the gate line's control goes to the as-modelled frame, with picking enabled",
    await page.evaluate(() => window.__sweep.index === 79 &&
      window.AnnotateApp.sweepIsAsModelled(window.__sweep.frame)),
    String(await page.evaluate(() => window.__sweep.index)));
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#0"]));

  // Playback, through the real clock.
  const before = await page.evaluate(() => window.__sweep.index);
  await page.evaluate(() => window.AnnotateApp.exec(["play"]));
  await page.waitForTimeout(600);
  const during = await page.evaluate(() => window.__sweep.index);
  await page.evaluate(() => window.AnnotateApp.exec(["pause"]));
  check("pressing play actually moves the sweep", during > before,
    `${before} -> ${during}`);
  const afterPause = await page.evaluate(() => window.__sweep.index);
  await page.waitForTimeout(300);
  check("pausing stops it",
    (await page.evaluate(() => window.__sweep.index)) === afterPause);

  // Ping-pong turns round at the end rather than stopping there.
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#78"]));
  await page.evaluate(() => window.AnnotateApp.exec(["play"]));
  await page.waitForTimeout(1200);
  const bounced = await page.evaluate(() => ({
    direction: window.__sweep.direction, playing: window.__sweep.playing,
    fps: window.__sweep.fps,
  }));
  await page.evaluate(() => window.AnnotateApp.exec(["pause"]));
  check("out-and-back turns round at the end instead of stopping",
    bounced.direction === -1 && bounced.playing === true, JSON.stringify(bounced));
  console.log(`      playback frame rate, mock scene: ${bounced.fps.toFixed(1)} fps`);

  // Phase 2: the one body with an installed mesh resolved to an occurrence by
  // geometry, and the three without say so honestly.
  const bodies = await page.evaluate(() => window.__sweep.bodies);
  const anchored = bodies.filter((b) => b.state === "matched");
  check("the body with an installed model was placed at an occurrence chosen by geometry",
    anchored.length === 1 && anchored[0].placements.length === 1 &&
    anchored[0].placements[0].instance_name === "demo-triangle.1" &&
    anchored[0].placements[0].residual < 1e-6 &&
    // ...and the DISTRACTOR occurrence, 200 mm away, was in the running and lost.
    anchored[0].candidates === 2, JSON.stringify(bodies));
  check("the bodies with no installed model say exactly that, and the stick figure still draws",
    bodies.filter((b) => b.state === "no-mesh").length === 3, JSON.stringify(bodies));
  await page.locator(".an__sweep-bodies > summary").click();
  const bodiesText = await page.locator(".an__sweep-bodies").innerText();
  check("the bar's disclosure names the occurrence and the residual",
    bodiesText.includes("demo-triangle.1") && bodiesText.includes("mm from the solved joint"),
    bodiesText);

  // applySweepFrame must apply unchanged ghost/transparency state ONCE, not
  // every frame (ISSUE_20261001_sweep_mode_reapplies_every_anchored_parts_
  // material_state_on_every_animation_frame). Witnessed at the API boundary
  // the composition actually calls through: wrap AnnotateScene.prototype.
  // setGhost/setSweepGhost to count invocations, and once the ghost layer's
  // one-time "turn on" cost is paid, several seconds of steady playback must
  // call neither again -- WebGLRenderer itself bumps a rendered material's
  // own `.version` on every frame for reasons that have nothing to do with
  // this app (measured separately), so that property is not a usable witness
  // here; counting the calls this app's own code makes is.
  const anchoredSha = anchored[0].sha256;
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "ghost", "on"]));
  await page.evaluate(() => {
    const proto = Object.getPrototypeOf(window.__scene);
    const origGhost = proto.setGhost;
    const origSweepGhost = proto.setSweepGhost;
    const origLook = proto.setLook;
    window.__ghostCalls = 0;
    window.__sweepGhostCalls = 0;
    proto.setGhost = function (...args) { window.__ghostCalls++; return origGhost.apply(this, args); };
    proto.setSweepGhost = function (...args) { window.__sweepGhostCalls++; return origSweepGhost.apply(this, args); };
    // The look is restated every frame (app.js applyLooks); a restatement
    // that changes the material is the cost this check is about.
    proto.setLook = function (sha, look) {
      if (this.lookOf(sha) !== look) window.__ghostCalls++;
      return origLook.call(this, sha, look);
    };
  });
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#0"]));
  await page.evaluate(() => window.AnnotateApp.exec(["play"]));
  await page.waitForTimeout(500);
  await page.evaluate(() => window.AnnotateApp.exec(["pause"]));
  const ghostCalls = await page.evaluate(() => ({ ghost: window.__ghostCalls, sweepGhost: window.__sweepGhostCalls }));
  check("playback makes no further setGhost/setSweepGhost calls once each part's ghost state is unchanged",
    ghostCalls.ghost === 0 && ghostCalls.sweepGhost === 0,
    `${JSON.stringify(ghostCalls)} for part ${anchoredSha.slice(0, 8)}`);
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "ghost", "off"]));

  // An unconverged point is marked under the bar and recoloured on it.
  check("the scrubber marks the point the solver did not settle",
    (await page.locator(".an__sweep-mark").count()) === 1);
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#40"]));
  check("scrubbing onto it turns the value at the handle to the warning colour",
    (await page.locator(".an__sweep-chip--warn").count()) === 1);

  // THE JOINT TOOLTIP, on a real pointer move. A legend was ruled out in the
  // handoff; this is what tells a reader what a bead is, so "does it appear,
  // on the right joint, with the link's own convention in it" is a browser
  // claim and nothing else can make it.
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#20"]));
  const beadAt = await page.evaluate(() => {
    // Where the distance-constraint member's bead is, in page pixels.
    const scene = window.__scene;
    const sweep = window.__sweep;
    const name = sweep.artifact.links[0].joint;
    const bead = scene._sweep.joints.get(name);
    const v = bead.position.clone().project(scene.camera);
    const rect = scene.renderer.domElement.getBoundingClientRect();
    return { name,
      x: rect.left + (v.x + 1) / 2 * rect.width,
      y: rect.top + (-v.y + 1) / 2 * rect.height };
  });
  await page.mouse.move(beadAt.x, beadAt.y);
  await page.waitForTimeout(150);
  const tip = await page.locator("#sweep-tip").innerText();
  check("hovering a joint bead says what the joint is, and for a two-force " +
    "member says its length and the convention its pose was built under",
    tip.indexOf(beadAt.name.replace(/_/g, " ")) === 0 &&
    tip.indexOf("two-force member") !== -1 &&
    tip.indexOf("spin-free") !== -1, JSON.stringify({ beadAt, tip }));
  check("...and no underscore or internal id reaches the reader in it",
    !/\w_\w/.test(tip.split("\n")[0]), tip);
  // Off the bead, it goes away rather than lingering with a stale joint in it.
  await page.mouse.move(beadAt.x + 400, beadAt.y);
  await page.waitForTimeout(150);
  check("moving off every bead hides the tooltip",
    !(await page.locator("#sweep-tip").isVisible()));

  // The layers, and the help, are the mode's own.
  await page.evaluate(() => window.AnnotateApp.exec(["help", "on"]));
  const helpText = await page.locator("#hint-panel").innerText();
  check("the help in sweep mode is about sweep mode, not about binding",
    helpText.includes("solver") && !helpText.includes("Click a face"), helpText);
  // The four layers the `layer` verb parses, plus the app's own see-through
  // setting, which sweep mode honours rather than answering twice.
  const boxes = await page.locator("#hint-panel label").allInnerTexts();
  const layerLabels = await page.evaluate(() => window.AnnotateApp.SWEEP_LAYERS.length);
  check("the Display panel offers exactly the layers the verb parses, plus " +
    "the see-through setting and nothing else",
    boxes.length === layerLabels + 1 &&
    boxes.some((t) => t.indexOf("See-through") !== -1), JSON.stringify(boxes));
  await page.evaluate(() => window.AnnotateApp.exec(["help", "off"]));

  // The model layer (handoff the_model_is_drawn_in_the_scene): on by
  // default in sweep mode, every node of the topology anchored, and its
  // anchors computed after every drawn frame.
  await page.waitForFunction(() => window.__model && window.__model.built, null,
    { timeout: 20000 }).catch(() => {});
  const model = await page.evaluate(() => {
    const built = window.__model.built;
    const topology = window.AnnotateApp.FIXTURES.topologyProjection.topologies[0];
    const sources = {};
    for (const [id, a] of Object.entries((built && built.anchors) || {})) sources[id] = a.source;
    const drawn = window.__scene.modelState();
    // What the layer must draw, worked from the mock's own topology
    // (coaxial_ends_share_one_3d_node): an edge is drawn unless an end is
    // unplaced or both ends are one joint.
    const unplaced = (built && built.unplaced) || [];
    const jointOf = (built && built.joints && built.joints.of) || {};
    const want = topology.edges.filter((e) => unplaced.indexOf(e.from) === -1 &&
      unplaced.indexOf(e.to) === -1 && !(jointOf[e.from] && jointOf[e.from] === jointOf[e.to]));
    return { sources, nodes: topology.nodes.map((n) => n.id),
      lines: drawn ? Object.keys(drawn.lines).sort() : null,
      edges: want.map((e) => e.id).sort(), unplaced: unplaced.slice().sort(),
      dots: drawn ? Object.keys(drawn.nodes).sort() : null,
      c: built && built.anchors.c ? built.anchors.c.point : null,
      dotC: drawn && drawn.nodes.c ? drawn.nodes.c.at : null,
      message: window.__lastAnchors };
  });
  check("the model layer anchors every node of the topology and draws a line for every edge " +
    "except one inside a joint or one touching an unplaced node",
    Object.keys(model.sources).sort().join() === model.nodes.slice().sort().join() &&
    JSON.stringify(model.lines) === JSON.stringify(model.edges) &&
    model.unplaced.join() === model.nodes.filter((id) => model.sources[id] === "origin").sort().join() &&
    model.dots && model.dots.every((id) => model.unplaced.indexOf(id) === -1), JSON.stringify(model));
  // The mock's one committed binding is demo_edge_untraced's `to` end, on the
  // triangle's face 0 -- so node c anchors on that flat face's centroid, and
  // the mock's nodes name no part, so every other node has no geometry.
  check("the mock's bound face moves its node onto the face's fitted point; the rest say " +
    "they have no anchor geometry",
    model.sources.c === "bound" && ["a", "b", "d"].every((id) => model.sources[id] === "origin") &&
    model.dotC && model.c && model.dotC.every((v, i) => Math.abs(v - model.c[i]) < 1e-4),
    JSON.stringify(model));
  check("the anchors message is computed for a drawn frame, in the shape the shell reads",
    model.message && model.message.type === "annotate:anchors" &&
    Object.keys(model.message.nodes).length === model.nodes.length &&
    model.message.nodes.a === null && Array.isArray(model.message.nodes.c),
    JSON.stringify(model.message));
  const postsBefore = await page.evaluate(() => window.__model.postCount);
  await page.evaluate(() => {
    const s = window.__scene;
    s.camera.position.applyAxisAngle(new s.camera.up.constructor(0, 0, 1), 0.4);
    s.controls.update();
  });
  await page.waitForFunction((n) => window.__model.postCount > n, postsBefore,
    { timeout: 10000 }).catch(() => {});
  check("a camera move re-posts the anchors, and a still scene does not",
    await page.evaluate((n) => window.__model.postCount > n, postsBefore) &&
    await page.evaluate(async () => {
      const n = window.__model.postCount;
      window.__scene.requestRender();
      await new Promise((r) => setTimeout(r, 300));
      return window.__model.postCount === n;
    }));
  await page.evaluate(() => window.AnnotateApp.exec(["model", "select", "node", "c"]));
  const selected = await page.evaluate(() => ({ sel: window.__lastModelSelection,
    drawn: window.__scene.modelState().selection }));
  check("selecting a node says where its anchor came from",
    selected.sel && selected.sel.source === "bound" && selected.drawn.node === "c" &&
    /bound face/.test(selected.sel.words), JSON.stringify(selected));
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "model", "off"]));
  const down = await page.evaluate(() => ({ drawn: window.__scene.modelState(),
    message: window.__lastAnchors }));
  check("switching the model layer off takes it down and posts an empty anchors message",
    down.drawn === null && down.message && Object.keys(down.message.nodes).length === 0,
    JSON.stringify(down));
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "model", "on"]));

  // Leaving restores the scene: no sweep state, and the parts sweep mode
  // opened are closed again.
  await page.evaluate(() => window.AnnotateApp.exec(["sweep", "off"]));
  const left = await page.evaluate(() => ({
    sweep: window.__sweep, open: window.__scene.listOpenParts().length,
    inSweep: window.__scene.inSweep(),
  }));
  check("leaving sweep mode restores the scene", left.sweep === null &&
    left.open === 0 && left.inSweep === false, JSON.stringify(left));
  const backToBind = await page.locator("#detail").innerText();
  // Bind mode's bar with no element: the sweep control and Help, and no
  // sentence about how to use the pane (it said "Pick an element on the
  // left, then click a face ..." until 2026-11-19).
  check("...and the bind bar is back, with no instruction",
    backToBind.includes("Help") && !backToBind.includes("Pick an element"), backToBind);
  // Bind mode draws the model only when asked, at the as-modelled pose.
  await page.waitForFunction(() => !window.__model.built, null, { timeout: 10000 }).catch(() => {});
  const bindOff = await page.evaluate(() => window.__scene.modelState());
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "model", "on"]));
  await page.waitForFunction(() => window.__model.built, null, { timeout: 10000 }).catch(() => {});
  const bindOn = await page.evaluate(() => ({ built: !!window.__model.built,
    run: window.__model.built && window.__model.built.runId }));
  check("bind mode leaves the model down until its Display box asks, then draws it with no run",
    bindOff === null && bindOn.built && bindOn.run === null, JSON.stringify({ bindOff, bindOn }));
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "model", "off"]));

  check("nothing above produced an uncaught error", consoleErrors.length === 0,
    consoleErrors.join("\n      "));

  // One pass's throw is one FAIL line, not the end of the run: a pass that
  // dies must not hide the passes after it.
  await runPass("mockPlacementPass", () => mockPlacementPass(browser, base));
  await runPass("railResizePass", () => railResizePass(browser, base));
  await runPass("railRealPass", () => railRealPass(browser, base));
  await runPass("contextViewPass", () => contextViewPass(browser, base));
  await runPass("correctionPass", () => correctionPass(browser, base));
  await runPass("proposalPass (accept)", () => proposalPass(browser, base, "accept"));
  await runPass("proposalPass (reject)", () => proposalPass(browser, base, "reject"));
  await runPass("reducedMotionTimingPass", () => reducedMotionTimingPass(browser, base));

  if (SHOTS) await captureShots(page, `${base}?embedded=1&mock=1&sweep=synthetic-demo-sweep`, "mock");
  if (REAL_RUN) await runPass("realPass", () => realPass(browser, base));
}

// `--pass <text>` runs only the passes whose name contains the text: a pass that
// fails under load is chased alone, not behind the ten before it.
const passFlag = process.argv.indexOf("--pass");
const ONLY_PASS = passFlag === -1 ? null : process.argv[passFlag + 1];

async function runPass(name, pass) {
  if (ONLY_PASS && name.indexOf(ONLY_PASS) === -1) return;
  try {
    await pass();
  } catch (err) {
    failed++;
    console.log(`FAIL  ${name}: ${String(err && err.message || err).split("\n")[0]}`);
    // The first line alone named a TypeError from a page.evaluate and nothing of
    // where; the stack is what finds the unconditional `[0]`.
    const stack = err && err.stack ? String(err.stack).split("\n").slice(1, 9) : [];
    if (stack.length) console.log(stack.join("\n"));
  }
}

// THE PICK RULE, measured rather than argued: aim at one triangle of a part's
// face on its N-th drawn occurrence and pick; then put the part back at its
// own origin -- where every part was drawn before 2026-10-14 -- aim at the
// same triangle there, and pick again. The two picks must name the same
// (sha256, face id): that pair is all a binding event carries
// (AA.geometryKeyOfPick), so equal picks are equal events. Every other part
// is hidden for the two raycasts, because what is being measured is this
// part's own geometry under a rigid move, not what happens to stand in front
// of it.
// Waits until the scene has DRAWN `n` more frames (forcing the first). The
// scene renders on demand, so counting requestAnimationFrame ticks no longer
// says a frame was drawn; the counter does.
async function framesRendered(page, n) {
  await page.evaluate(async (want) => {
    const scene = window.__scene;
    const target = scene.renderCount + want;
    while (scene.renderCount < target) {
      scene.requestRender();
      await new Promise((resolve) => requestAnimationFrame(resolve));
    }
  }, n);
}

async function pickSameFaceBothWays(page, sha, occurrence, faceId) {
  return page.evaluate(({ sha, occurrence, faceId }) => {
    const scene = window.__scene;
    const mesh = scene.parts.get(sha);
    const others = scene.listOpenParts().filter((s) => s !== sha && scene.isVisible(s));
    others.forEach((s) => scene.setVisible(s, false));
    const savedPos = scene.camera.position.clone();
    const savedQuat = scene.camera.quaternion.clone();
    const placements = scene.drawnPlacements(sha);
    const range = mesh.userData.faceRanges[faceId];
    const pos = mesh.geometry.attributes.position.array;
    const idx = mesh.geometry.index.array;
    // The face's first triangle: its centroid, and its normal.
    let tri = -1;
    for (let t = 0; t < mesh.userData.faceIdPerTriangle.length; t++) {
      if (mesh.userData.faceIdPerTriangle[t] === faceId) { tri = t; break; }
    }
    const v = [0, 1, 2].map((k) => {
      const i = idx[tri * 3 + k];
      return mesh.position.clone().set(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
    });
    const centre = v[0].clone().add(v[1]).add(v[2]).multiplyScalar(1 / 3);
    const normal = v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0])).normalize();
    const size = mesh.geometry.boundingBox.getSize(mesh.position.clone());
    const dist = Math.max(size.x, size.y, size.z) + 20;
    const aim = (point, along) => {
      scene.camera.position.copy(point).addScaledVector(along, dist);
      scene.camera.lookAt(point);
      scene.camera.updateMatrixWorld(true);
      return scene.pick(0, 0);
    };
    // Placed: through the occurrence's own matrix.
    const m = mesh.matrix.clone().fromArray(placements[occurrence]);
    const worldCentre = centre.clone().applyMatrix4(m);
    const worldNormal = normal.clone().transformDirection(m);
    const placed = aim(worldCentre, worldNormal);
    // Unplaced: the part at its own origin, the same triangle.
    const rest = placements.map((p) => [p[0], p[4], p[8], p[12], p[1], p[5], p[9], p[13],
      p[2], p[6], p[10], p[14]]);
    scene.setRestPlacements(sha, null);
    const unplaced = aim(centre, normal);
    scene.setRestPlacements(sha, rest);
    others.forEach((s) => scene.setVisible(s, true));
    scene.camera.position.copy(savedPos);
    scene.camera.quaternion.copy(savedQuat);
    void range;
    const strip = (p) => p && { sha256: p.sha256, faceId: p.faceId, occurrence: p.occurrence };
    return { placed: strip(placed), unplaced: strip(unplaced), drawn: placements.length };
  }, { sha, occurrence, faceId });
}

// Out of sweep mode: the one placement rule (every recorded occurrence, at
// its own placement), and the pick rule above on the demo part's SECOND
// occurrence -- 200 mm from the first, so a pick that resolved through the
// wrong node, or not at all, cannot look right.
async function mockPlacementPass(browser, base) {
  console.log("\n--- placement rule, out of sweep mode (mock)");
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  await page.goto(`${base}?embedded=1&mock=1`);
  await page.waitForFunction(() => window.__scene && window.AnnotateApp && window.AnnotateApp.exec, null,
    { timeout: 20000 });
  const sha = await page.evaluate(() => window.AnnotateApp.FIXTURES.demoSha);
  await page.evaluate((s) => window.AnnotateApp.exec(["open-part", s]), sha);
  const placed = await page.evaluate((s) => {
    const want = window.AnnotateApp.FIXTURES.meshProvenance[s].extraction.instances
      .map((i) => i.placement_world);
    const drawn = window.__scene.drawnPlacements(s).map((e) =>
      [e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14]]);
    return { want, drawn };
  }, sha);
  check("an opened part is drawn at EVERY occurrence the assembly records, at " +
    "its own placement, outside sweep mode",
    placed.drawn.length === placed.want.length &&
    placed.drawn.every((m, i) => m.every((x, k) => Math.abs(x - placed.want[i][k]) < 1e-9)),
    JSON.stringify(placed));
  const both = await pickSameFaceBothWays(page, sha, 1, 0);
  check("a pick on a placed part's second occurrence names the same (part, " +
    "face) the same pick named with the part at its own origin",
    both.placed && both.unplaced && both.placed.sha256 === both.unplaced.sha256 &&
    both.placed.faceId === both.unplaced.faceId && both.placed.faceId === 0 &&
    both.placed.occurrence === 1, JSON.stringify(both));
  await page.close();
}

// THE RAIL (handoff the_annotator_rail_resizes_and_names_what_it_lists):
// every clipped line readable in full.
async function railResizePass(browser, base) {
  console.log("\n--- the rail names what it lists (mock)");
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  await page.goto(`${base}?embedded=1&mock=1`);
  await page.waitForFunction(() => window.__scene && window.AnnotateApp && window.AnnotateApp.exec &&
    document.querySelectorAll(".an__rail .el-row").length > 0, null, { timeout: 20000 });

  // Every line the rail clips carries its full text.
  await page.evaluate(async () => {
    const AA = window.AnnotateApp;
    // Both lists populated: the studyless topology lists every edge, and the
    // mock's meshes fill the parts panel.
    await AA.exec(["select-topology", "demo_studyless"]);
  });
  const unreachable = await page.evaluate(() => {
    const out = [];
    const clipped = (n) => n.scrollWidth > n.clientWidth + 1;
    const nodes = [
      ...document.querySelectorAll(".an__rail .part-row__label"),
      ...document.querySelectorAll(".an__rail .el-row__name"),
    ];
    for (const n of nodes) {
      if (!clipped(n)) continue;
      const holder = n.closest("[title]");
      const text = n.textContent.trim();
      const title = holder ? holder.getAttribute("title") : "";
      if (!title || !title.includes(text)) out.push(`${n.tagName} ${JSON.stringify(text)} -> ${JSON.stringify(title)}`);
    }
    return { out, checked: nodes.length, clippedCount: nodes.filter(clipped).length };
  });
  check("every clipped row's full text is reachable on hover",
    unreachable.out.length === 0, JSON.stringify(unreachable));
  console.log(`      ${unreachable.clippedCount} of ${unreachable.checked} rail lines clipped`);
  const head = (await page.locator(".an__rail .el-head").innerText()).trim();
  check("a studyless topology lists every edge under a one-line head",
    head === "all 1 interface — no study scopes them" &&
    (await page.locator(".an__rail .el-row").count()) === 1, head);
  check("the studyless topology is selected with no study",
    await page.evaluate(() => window.__selection.topology === "demo_studyless" && window.__selection.study === null));
  await page.close();
}

// The same surface on the PUBLISHED run: P2 opened cold, from a URL, must land
// on the topology it is about and list its interfaces, and say where its
// as-modelled frame is. Real topology projection, real runs; SKIPs honestly
// when this machine has neither.
async function railRealPass(browser, base) {
  const run = "vpa-pitch-p2-20261105-204957";
  const have = DATA_ROOTS.some((r) =>
    existsSync(join(r, "data", "inbox", "linkage-sweeps", `${run}.json`)) &&
    existsSync(join(r, "data", "projections", "viewer", "topologies.json")));
  if (!have) {
    console.log(`\nSKIP  [real] the rail on ${run} -- the run or the topology projection is not on disk`);
    return;
  }
  console.log(`\n--- [real] the rail on ${run}, cold`);
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  const errors = [];
  page.on("pageerror", (err) => errors.push(String(err && err.message || err)));
  await page.addInitScript(() => {
    const json = (path) => fetch("/data" + path).then((r) => (r.ok ? r.json() : null)).catch(() => null);
    const install = () => {
      const AA = window.AnnotateApp;
      if (!AA || !AA.MemoryAdapter) return false;
      const P = AA.MemoryAdapter.prototype;
      P.listSweepRuns = async () => AA.orderSweepRuns(await Promise.all(((await json("/inbox/linkage-sweeps/index.json")) || []).map(async (id) => AA.sweepRunEntry(id, await json(`/inbox/linkage-sweeps/${id}.json`)))));
      P.readSweepRun = async (runId) => json(`/inbox/linkage-sweeps/${runId}.json`);
      P.readTopologyProjection = async () => json("/projections/viewer/topologies.json");
      P.readPartNames = async () => json("/projections/parts/names.json");
      P.listMeshes = async () => json("/meshes/index.json");
      P.readMeshProvenance = async (sha) => json(`/meshes/${sha}/provenance.json`);
      P.readMeshManifest = async (sha) => json(`/meshes/${sha}/manifest.json`);
      P.readMeshBuffer = async (sha, name) =>
        fetch(`/data/meshes/${sha}/${name}`).then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null);
      P.readPartMeshAliases = async () => json("/__aliases.json");
      return true;
    };
    const timer = setInterval(() => { if (install()) clearInterval(timer); }, 1);
    document.addEventListener("DOMContentLoaded", () => { install(); clearInterval(timer); });
  });
  await page.goto(`${base}?embedded=1&mock=1&sweep=${run}`);
  await page.waitForFunction(() => window.__sweep && window.__sweep.frame, null, { timeout: 60000 });
  // The run names no topology, so the cold open lands on the default model (v2
  // since 2026-11-08); the pitch linkage is the one this pass is about, selected
  // by the check, and what the check pins is that the select took.
  await page.evaluate((id) => window.AnnotateApp.exec(["select-topology", id]), REAL_TOPOLOGY);
  const topology = await page.evaluate(() => window.__selection.topology);
  check("[real] the pitch linkage's model is the one selected for P2", topology === REAL_TOPOLOGY, topology);
  const asModelled = await page.evaluate(() => window.__sweep.asModelledIndex);
  check("[real] P2's as-modelled frame is the last one (index 79)", asModelled === 79, String(asModelled));
  const gate = (await page.locator(".an__sweep-gate").innerText()).trim();
  check("[real] the gate line names frame 80 of 80 and the pose's driver value",
    gate.includes("frame 80 of 80") && gate.includes("72"), gate);
  await page.locator(".an__sweep-gate button").click();
  check("[real] the gate line's control lands on index 79 with picking enabled",
    await page.evaluate(() => window.__sweep.index === 79 &&
      window.AnnotateApp.sweepIsAsModelled(window.__sweep.frame)));
  const partRows = await page.evaluate(() =>
    [...document.querySelectorAll(".an__rail .part-row__label")].map((n) => n.textContent.trim()));
  check("[real] part rows read `<number> <name>`",
    partRows.some((t) => /^214698-002 gas spring piston head/.test(t)) &&
    !partRows.some((t) => /…\)|[0-9a-f]{12}/.test(t)), JSON.stringify(partRows.slice(0, 8)));
  // The element list is bind mode's (handoff the_sweep_rail_shows_the_
  // mechanism: in sweep mode the rail shows the mechanism instead), so the
  // studyless topology the run selected is read after leaving the run.
  //
  // Studyless no longer: since 2026-10-16 the live vpa_pitch_linkage carries
  // a study, and no live topology is studyless (the mock pass above pins the
  // studyless head). So what the rail must list is read off the projection --
  // the open study's selection, or every edge under the one-line head when
  // there is no study -- and an absent head or topology is a named FAIL here,
  // never a locator timeout that ends the pass.
  await page.evaluate(() => window.AnnotateApp.exec(["sweep", "off"]));
  const listed = await page.locator(".an__rail .el-row").count();
  const listShown = await page.locator("#element-list").isVisible();
  const heads = page.locator(".an__rail .el-head");
  const headText = await heads.count() ? (await heads.first().innerText()).trim() : null;
  const studyId = await page.evaluate(() => window.__selection.study || "");
  const expected = await page.evaluate(async ([studyId, id]) => {
    const doc = await fetch("/data/projections/viewer/topologies.json").then((r) => r.json());
    const topo = doc.topologies.find((t) => t.id === id);
    if (!topo) return null;
    const ids = new Set(topo.edges.map((e) => e.id));
    const study = (topo.studies || []).find((s) => s.id === studyId);
    return { studied: !!study,
      rows: study ? (study.selection || []).filter((id) => ids.has(id)).length : ids.size };
  }, [studyId, REAL_TOPOLOGY]);
  check("[real] after the run, the rail lists every edge its topology's open study " +
    "selects -- or, with no study, every edge under the one-line head",
    listShown && !!expected && expected.rows > 0 && listed === expected.rows &&
      (expected.studied ? headText === null
        : !!headText && headText.startsWith(`all ${expected.rows} interfaces`)),
    `${listed} rows, expected ${JSON.stringify(expected)}, study ${JSON.stringify(studyId)}, ` +
    `head ${JSON.stringify(headText)}`);
  check("[real] nothing above produced an uncaught error", errors.length === 0, errors.join("\n      "));
  await page.close();
}

// The parts panel's two filters (handoff a_context_filter_and_a_view_filter):
// CONTEXT is which parts belong to the model, VIEW is which of them are drawn.
// Real clicks on the real controls, on the mock page, whose store holds three
// parts of which only the demo triangle belongs to the demo topology.
async function contextViewPass(browser, base) {
  console.log("\n--- context and view (mock)");
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  await page.goto(`${base}?embedded=1&mock=1`);
  await page.waitForFunction(() => window.__scene && window.AnnotateApp && window.AnnotateApp.exec, null,
    { timeout: 20000 });
  const exec = (...c) => page.evaluate((cmd) => window.AnnotateApp.exec(cmd), c);
  const rows = () => page.locator("#parts-panel > li.part-row:not(.part-row--head)");
  const drawn = () => page.evaluate(() => window.__scene.listOpenParts()
    .filter((s) => window.__scene.isVisible(s)).sort());
  const names = () => rows().locator(".part-row__label").allInnerTexts();
  const header = () => page.locator("#parts-panel > li.part-row--head input");
  const shot = async (name) => {
    if (!SHOTS) return;
    await mkdir(SHOTS, { recursive: true });
    await page.locator(".an__rail").screenshot({ path: join(SHOTS, name), timeout: SHOT_TIMEOUT_MS });
    console.log(`      ${name} written`);
  };

  check("the panel lists the model's own part first and folds the others away",
    (await rows().count()) === 1 && (await page.locator(".parts-other > summary").innerText()).includes("(2)"),
    await names());

  await exec("select-topology", "demo_studyless");
  check("a topology with no studies selects none",
    await page.evaluate(() => window.__selection.study === null));
  await exec("select-topology", "demo_system");

  await exec("context", "add", "demo_bracket", "demo_plate");
  check("adding parts to the model lists them in it without drawing them",
    (await rows().count()) === 3 && (await drawn()).length === 0, await names());
  const before = await names();

  await exec("show-all");
  const all = await drawn();
  check("show all draws every part in the model, and the header is checked",
    all.length === 3 && (await header().isChecked()) &&
    !(await header().evaluate((e) => e.indeterminate)), JSON.stringify(all));
  await shot("parts_panel_dark_all_drawn.png");

  // Isolate, twice, through the real button.
  const isolate = () => rows().nth(1).locator("button", { hasText: "Isolate" });
  await isolate().click();
  await page.waitForFunction(() => window.__scene.listOpenParts()
    .filter((s) => window.__scene.isVisible(s)).length === 1);
  check("Isolate shows only that part and the button reads as pressed",
    (await isolate().getAttribute("aria-pressed")) === "true" && (await drawn()).length === 1,
    JSON.stringify(await drawn()));
  await shot("parts_panel_dark_one_isolated.png");
  await isolate().click();
  await page.waitForFunction(() => window.__scene.listOpenParts()
    .filter((s) => window.__scene.isVisible(s)).length === 3);
  check("a second click puts back exactly the set that was drawn before",
    JSON.stringify(await drawn()) === JSON.stringify(all) &&
    (await isolate().getAttribute("aria-pressed")) === "false", JSON.stringify(await drawn()));

  // The view verbs leave the context alone.
  await exec("isolate", "demo_plate");
  await exec("isolate", "off");
  await exec("hide-all");
  await exec("show-all");
  await exec("ghost", "demo_bracket");
  await exec("ghost", "off");
  check("none of the view verbs changes which parts are in the model",
    JSON.stringify(await names()) === JSON.stringify(before), JSON.stringify(await names()));

  // Mixed: one part hidden by its own checkbox.
  await rows().nth(2).locator("input[type=checkbox]").uncheck();
  check("with some drawn and some not, the header is neither checked nor empty",
    !(await header().isChecked()) && (await header().evaluate((e) => e.indeterminate)));
  await shot("parts_panel_dark_mixed_header_indeterminate.png");
  await header().click();
  check("clicking the mixed header draws everything", (await drawn()).length === 3);
  await header().click();
  check("clicking it again hides everything", (await drawn()).length === 0);

  // Leaving the context resets both filters.
  await exec("show-all");
  await exec("select-study", "demo_study");
  check("choosing a study resets the model to its own parts and the view to all drawn",
    (await rows().count()) === 1 && (await drawn()).length === 1, JSON.stringify(await names()));

  // A click that cannot bind says why. No element is selected here.
  await page.evaluate(() => window.__scene.onPick({ sha256: window.AnnotateApp.FIXTURES.demoSha, faceId: 0 }));
  const banner = (await page.locator("#notice-text").innerText()).trim();
  check("a face clicked with no element selected says what to do, on the notice line",
    banner.includes("Pick an element"), banner);
  await page.close();
}

// A binding written at the wrong end is corrected, not deleted: one click on
// Flip direction writes a second event that supersedes the first, the row reads
// the corrected end, and the first is taken back (a retraction, no history entry).
async function correctionPass(browser, base) {
  console.log("\n--- correcting a binding (mock)");
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  await page.goto(`${base}?embedded=1&mock=1&topology=demo_system&edge=demo_edge_traced&isolate=demo_triangle`);
  await page.waitForFunction(() => window.__scene && window.AnnotateApp && window.AnnotateApp.exec, null,
    { timeout: 20000 });
  await page.evaluate(() => window.AnnotateApp.exec(["select-edge", "demo_edge_traced"]));
  await page.waitForFunction(() => window.__scene.listOpenParts().length > 0, null, { timeout: 20000 });
  await page.evaluate(() => window.AnnotateApp.exec(["select-face", "demo_triangle", "0"]));
  await page.locator(".an__end[data-direction=from]").click();
  await page.locator(".bind-form__bind").click();
  const bound = page.locator(".an__bound-row");
  await bound.first().waitFor({ timeout: 5000 });
  const first = await bound.first().innerText();
  check("a bound end is listed with its interface name and face, and offers both corrections",
    first.includes("demo bolt-head bearing face") && first.includes("face 0") &&
    first.includes("Flip direction") && first.includes("Correct this binding"), first);
  check("an element with no earlier binding shows no history",
    (await page.locator(".an__bound-history").count()) === 0);

  await page.locator(".an__bound-flip").click();
  await page.waitForFunction(() => [...document.querySelectorAll(".an__bound-row .an__bound-text")]
    .some((t) => t.textContent.includes("demo bushing face against the plate")), null, { timeout: 5000 });
  const rows = await page.locator(".an__bound-row .an__bound-text").allInnerTexts();
  check("Flip direction leaves one standing binding, at the other end, same face",
    rows.length === 1 && rows[0].includes("demo bushing face against the plate") &&
    rows[0].includes("face 0"), JSON.stringify(rows));
  // Since a_feature_is_bound_once_to_a_set_of_faces a flip binds the OTHER
  // end's feature and takes the first binding back with a `retracted` event
  // on its own feature (AA.planFeatureWrite), not a `supersedes` on this one.
  // The bar's "Earlier bindings" lists only `superseded`, so a flip leaves it
  // out; the retraction is in the log, not on this surface.
  const earlier = await page.locator(".an__bound-earlier").allTextContents();
  check("...and the end it was first written at is taken back, not listed as an earlier binding",
    earlier.length === 0 && (await page.locator(".an__bound-history").count()) === 0,
    JSON.stringify(earlier));
  const surface = await page.locator("#detail").innerText();
  check("no event id reaches the surface", !/annotate-\d+/.test(surface), surface);
  await page.close();
}

// AN AGENT PROPOSES, A HUMAN RATIFIES (handoff an_agent_proposes_a_face_
// binding_and_a_human_ratifies_it). The mock's identity projection gains ONE
// open proposal -- an agent's, on demo_edge_traced's `from` end, face 0 of the
// demo triangle -- by wrapping the in-memory adapter's read before the app's
// own scripts run, so the shared fixture every other pass reads is untouched.
// Then: the rail chip, the dashed outline and its hover text, the hollow
// anchor beside the node's own, and the one-click answer writing exactly the
// event it should into the captured fixture folder.
async function proposalPass(browser, base, verb) {
  console.log(`\n--- an agent proposes, a human ${verb}s (mock)`);
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  const errors = [];
  page.on("pageerror", (err) => errors.push(String(err && err.message || err)));
  await page.addInitScript(() => {
    const install = () => {
      const AA = window.AnnotateApp;
      if (!AA || !AA.MemoryAdapter || !AA.FIXTURES) return false;
      const read = AA.MemoryAdapter.prototype.readFeatureIdentityProjection;
      AA.MemoryAdapter.prototype.readFeatureIdentityProjection = async function () {
        const base = JSON.parse(JSON.stringify((await read.call(this)) || { stack_keys: [] }));
        base.stack_keys.push({
          stack_key: { kind: "topology_edge", topology_id: "demo_system", edge_id: "demo_edge_traced" },
          state: "proposed", bindings: [], owner_not_in_set: [], superseded: [],
          history: ["proposal-0009-demo_edge_traced-from"],
          proposals: [{
            schema: "joby.tolerance_stack/feature-identity/v0",
            event_id: "proposal-0009-demo_edge_traced-from", seq: 9,
            created_at: "2026-10-28T00:00:00Z",
            recorded_by: "agent:an_agent_proposes_a_face_binding_and_a_human_ratifies_it",
            stack_key: { kind: "topology_edge", topology_id: "demo_system", edge_id: "demo_edge_traced" },
            verdict: "proposed",
            geometry_key: { source_step_sha256: AA.FIXTURES.demoSha, face_id: 0,
              area_native2: 0.5, centroid_native: [0.33, 0.33, 0] },
            direction: "from", confidence: "high", surface_class: "planar",
            basis: "flat face; the one face of the demo triangle",
          }],
          rejected_proposals: [], accepted_proposals: [],
        });
        return base;
      };
      return true;
    };
    if (!install()) {
      const timer = setInterval(() => { if (install()) clearInterval(timer); }, 0);
    }
  });
  await page.goto(`${base}?embedded=1&mock=1&topology=demo_system`);
  await page.waitForFunction(() => window.__scene && window.AnnotateApp && window.AnnotateApp.exec &&
    document.querySelector(".el-row__proposal"), null, { timeout: 20000 });
  const chip = await page.locator(".el-row__proposal").first().innerText();
  check("the proposed element's rail row carries one suggestion line: how sure, in reader words",
    chip === "suggested · high" && (await page.locator(".el-row__proposal").count()) === 1, chip);
  check("...and the row is drawn in the proposed state, with no alert mark",
    await page.locator(".el-row--proposed").evaluate((n) => !n.querySelector(".alertbadge")));

  await page.evaluate(() => window.AnnotateApp.exec(["select-edge", "demo_edge_traced"]));
  await page.waitForFunction(() => window.__scene.proposalOutlines().length === 1 &&
    window.__scene.proposalOutlines()[0].drawn > 0, null, { timeout: 20000 });
  const outline = await page.evaluate(() => window.__scene.proposalOutlines()[0]);
  check("the proposed face is drawn as a DASHED outline on every drawn occurrence of its part",
    outline.dashed && outline.faceId === 0 && outline.segments === 3 &&
    outline.drawn === (await page.evaluate((sha) => window.__scene.drawnPlacements(sha).length, outline.sha256)),
    JSON.stringify(outline));
  check("...whose hover says who proposed it, how sure, and the basis",
    outline.text === "Proposed by agent (high): flat face; the one face of the demo triangle", outline.text);
  // Hovering the face itself: aim the camera down the face's normal through
  // its centroid and ask the scene what is under the middle of the canvas.
  const hovered = await page.evaluate(() => {
    const scene = window.__scene;
    const mesh = scene.parts.get(window.AnnotateApp.FIXTURES.demoSha);
    const pos = mesh.geometry.attributes.position.array;
    const v = [0, 1, 2].map((i) => mesh.position.clone().set(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2])
      .applyMatrix4(mesh.matrix));
    const centre = v[0].clone().add(v[1]).add(v[2]).multiplyScalar(1 / 3);
    const normal = v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0])).normalize();
    scene.camera.position.copy(centre).addScaledVector(normal, 30);
    scene.camera.lookAt(centre);
    scene.camera.updateMatrixWorld(true);
    return scene.proposalAt(0, 0);
  });
  check("pointing at the proposed face in the scene reads its hover text", hovered === outline.text,
    JSON.stringify(hovered));

  const row = page.locator(".an__proposal");
  const text = await row.innerText();
  check("the bar lists the proposal by its interface name and face, with Accept and Reject",
    text.includes("demo bolt-head bearing face") && text.includes("face 0") &&
    text.includes("Accept") && text.includes("Reject"), text);
  check("...and its title carries the basis",
    (await row.locator(".an__bound-text").getAttribute("title")) === outline.text);

  // The model layer: a hollow marker beside the node the proposal would move,
  // and the node's own anchor where it was.
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "model", "on"]));
  await page.waitForFunction(() => window.__model.built, null, { timeout: 20000 });
  const model = await page.evaluate(() => ({
    markers: window.__scene.modelProposedMarkers(),
    source: window.__model.built.anchors.a && window.__model.built.anchors.a.source,
  }));
  check("the model layer draws a hollow marker for the proposed node and leaves its anchor alone",
    JSON.stringify(model.markers) === JSON.stringify(["a"]) && model.source !== "bound",
    JSON.stringify(model));

  const before = await page.evaluate(() => window.__mockWrites.length);
  await page.locator(".an__proposal-" + verb).click();
  await page.waitForFunction((n) => window.__mockWrites.length === n + 1, before, { timeout: 5000 });
  const written = await page.evaluate(() => window.__mockWrites[window.__mockWrites.length - 1]);
  const e = written.event;
  if (verb === "accept") {
    check("Accept writes a `bound` event naming the proposal, at its end, on its face, as the reviewer",
      e.verdict === "bound" && e.ratifies === "proposal-0009-demo_edge_traced-from" &&
      e.direction === "from" && e.geometry_key.face_id === 0 && e.recorded_by === "annotate-app:jeff" &&
      /_accepted\.json$/.test(written.filename), JSON.stringify(written));
    await page.waitForFunction(() => document.querySelector(".an__bound-flip"), null, { timeout: 5000 });
    check("...the element now shows the binding and no proposal",
      (await page.locator(".an__proposal").count()) === 0 &&
      (await page.locator(".el-row__proposal").count()) === 0);
    await page.waitForFunction(() => window.__model.built && window.__model.built.anchors.a.source === "bound",
      null, { timeout: 20000 }).catch(() => {});
    const after = await page.evaluate(() => ({ markers: window.__scene.modelProposedMarkers(),
      source: window.__model.built.anchors.a.source }));
    check("...and the anchor moves only now: the node is bound and its hollow marker is gone",
      after.source === "bound" && after.markers.length === 0, JSON.stringify(after));
  } else {
    check("Reject writes a `rejected` event naming the proposal and carrying no face",
      e.verdict === "rejected" && e.rejects === "proposal-0009-demo_edge_traced-from" &&
      !e.geometry_key && !e.direction && e.recorded_by === "annotate-app:jeff" &&
      /_rejected\.json$/.test(written.filename), JSON.stringify(written));
    await page.waitForFunction(() => window.__scene.proposalOutlines().length === 0, null, { timeout: 5000 });
    check("...the outline and the chip come down, and nothing is bound",
      (await page.locator(".el-row__proposal").count()) === 0 &&
      (await page.locator(".an__bound-row").count()) === 0);
  }
  check("no page error while proposing and answering", errors.length === 0, errors.join(" | "));
  await page.close();
}

// Reduced-motion playback, driven from the wall clock rather than the frame
// clock (ISSUE_20261001_reduced_motion_playback_advances_one_point_per_
// animation_frame_so_it_ignores_the_speed_control). The display's frame rate
// is not ours to choose, and neither is the box's load, so BOTH are pinned:
// the page's clock is frozen (scripts/virtual_clock.mjs) and stepped by hand,
// `step(rafIntervalMs)` being one animation frame that far after the last.
// "A throttled tab" and "a 144 Hz display" are then two step sizes over the
// same simulated time, and nothing here sleeps on wall time -- the earlier
// setTimeout-based requestAnimationFrame measured how busy the machine was
// (the same 3000 ms arm reached index 48, 56, 58 and 63). That is exactly the
// composition under test: tickSweep reads elapsed time from the callback's
// timestamp, however often the callback fires.
async function playReducedMotionFor(browser, base, { ms, speed, rafIntervalMs }) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.addInitScript(CLOCK);
  await page.goto(`${base}?embedded=1&mock=1&sweep=synthetic-demo-sweep`);
  await page.waitForFunction(() => window.__sweep && window.__sweep.frame, null,
    { timeout: 20000 });
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#0"]));
  await page.evaluate((v) => window.AnnotateApp.exec(["speed", String(v)]), speed);
  // Freeze, then wait for the app's frame loop to have re-queued itself on the
  // stepped clock (the callback that was pending on the real one fires once
  // and lands there), and only then play: the first stepped frame is what
  // sets the baseline, so no real timestamp reaches the integration.
  await page.evaluate(() => window.__clock.freeze());
  await page.waitForFunction(() => window.__clock.pending() > 0, null, { polling: 20, timeout: 5000 });
  await page.evaluate(() => window.AnnotateApp.exec(["play"]));
  const result = await page.evaluate(({ total, interval }) => {
    for (let t = 0; t < total; t += interval) window.__clock.step(interval);
    return { index: window.__sweep.index, fps: window.__sweep.fps };
  }, { total: ms, interval: rafIntervalMs });
  await page.evaluate(() => window.AnnotateApp.exec(["pause"]));
  await page.close();
  return result;
}

async function reducedMotionTimingPass(browser, base) {
  console.log("\n--- reduced motion playback timing");

  // A fast display (~250 Hz, 4 ms/frame) and a throttled tab (~17 Hz,
  // 60 ms/frame) -- about 15x apart -- playing the same 3000 ms at the same
  // speed. The whole claim is that they land on (nearly) the same point; a
  // few points of slack is the unavoidable cost of each run's LAST callback
  // landing at a different fraction of its own frame interval when the
  // window closes, which is bigger at a slow frame rate's bigger interval --
  // the same boundary effect a real player has, not an artifact of this
  // check.
  const fast = await playReducedMotionFor(browser, base, { ms: 3000, speed: 1, rafIntervalMs: 4 });
  const slow = await playReducedMotionFor(browser, base, { ms: 3000, speed: 1, rafIntervalMs: 60 });
  check("the two runs actually serviced requestAnimationFrame at different rates",
    fast.fps > slow.fps * 2,
    `fast ${fast.fps.toFixed(1)} fps, slow ${slow.fps.toFixed(1)} fps`);
  check("reduced-motion playback covers (nearly) the same distance in the same " +
    "wall-clock time regardless of frame rate",
    Math.abs(fast.index - slow.index) <= 6,
    `fast: ${fast.fps.toFixed(1)} fps -> index ${fast.index}; ` +
    `slow: ${slow.fps.toFixed(1)} fps -> index ${slow.index}`);
  console.log(`      reduced motion, 1x, 3000ms: ${fast.fps.toFixed(1)} fps -> index ` +
    `${fast.index}; ${slow.fps.toFixed(1)} fps -> index ${slow.index}`);

  const speed1 = await playReducedMotionFor(browser, base, { ms: 500, speed: 1, rafIntervalMs: 16 });
  const speed4 = await playReducedMotionFor(browser, base, { ms: 500, speed: 4, rafIntervalMs: 16 });
  check("the speed control changes reduced-motion playback's rate",
    speed4.index > speed1.index * 2.5,
    `speed 1x -> index ${speed1.index}; speed 4x -> index ${speed4.index}`);
  console.log(`      reduced motion, 500ms: speed 1x -> index ${speed1.index}; ` +
    `speed 4x -> index ${speed4.index}`);
}

// The screenshot evidence: the sweep at four points.
//
// ONE THEME, and that is a decision rather than an omission:
// docs/DESIGN_TYPE_AND_COLOUR.md's "One theme" records that both apps render
// dark only and that no theme mechanism exists in either of them -- no
// `prefers-color-scheme` query, no `data-theme` attribute. Shooting the same
// page twice under two emulated schemes produced two byte-identical files,
// which is evidence of nothing. Whether a light theme is wanted is filed:
// ISSUE_20260917_both_apps_render_one_theme_and_no_mechanism_exists_for_a_second.
async function captureShots(page, url, tag) {
  await mkdir(SHOTS, { recursive: true });
  const wanted = [-7, 17, 41, 72];
  const notes = [];
  const label = tag || "mock";
  for (const scheme of ["dark"]) {
    await page.emulateMedia({ colorScheme: scheme });
    // The real pass shoots the page it already HAS -- the linkage's parts
    // opened out of sweep mode and then swept among -- because reloading
    // would throw away exactly the parts the shots exist to show in place.
    if (tag !== "real") {
      await page.goto(url.indexOf("?") === -1 ? `${url}?embedded=1&mock=1&sweep=synthetic-demo-sweep` : url);
    }
    await page.waitForFunction(() => window.__sweep && window.__sweep.frame, null,
      { timeout: 60000 });
    if (tag === "real") {
      await page.waitForFunction(() => window.__sweep && window.__sweep.bodies.length > 0,
        null, { timeout: 600000 });
    }
    for (const degrees of wanted) {
      // Seek by the measure a reader thinks in, not by index: find the point
      // whose blade pitch is nearest the one asked for.
      const index = await page.evaluate((target) => {
        const points = window.__sweep.artifact.points;
        let best = 0;
        for (let i = 0; i < points.length; i++) {
          if (Math.abs(points[i].measures.blade_pitch - target) <
              Math.abs(points[best].measures.blade_pitch - target)) best = i;
        }
        return best;
      }, degrees);
      await page.evaluate((i) => window.AnnotateApp.exec(["seek", "#" + i]), index);
      // WAIT FOR A RENDERED FRAME, not for a wall-clock guess. The bar loses
      // a line at the as-modelled pose (the picking-disabled note goes away),
      // which grows the canvas, which resizes the drawing buffer -- and a
      // resized buffer is blank until the next render. On a GPU that is one
      // 16 ms frame and invisible; headless here it is software
      // rasterisation of 1.4 million triangles at about 4 fps, and the
      // 72-degree screenshot came out empty with a perfectly correct scene
      // behind it. SWEEP_PROBE=1 dumps the state that showed that.
      await framesRendered(page, 2);
      await page.waitForTimeout(350);
      if (process.env.SWEEP_PROBE) {
        console.log("      probe " + degrees + "deg " + JSON.stringify(await page.evaluate(() => {
          const s = window.__scene;
          const parts = s.listOpenParts().map((sha) => {
            const mesh = s.parts.get(sha);
            return [sha.slice(0, 6), mesh.visible, mesh.matrixAutoUpdate,
              Math.round(mesh.matrix.elements[12]), Math.round(mesh.matrix.elements[13]),
              Math.round(mesh.matrix.elements[14])];
          });
          const beads = [];
          for (const [n, b] of s._sweep.joints) beads.push([n, b.visible, b.position.toArray().map((x) => Math.round(x))]);
          return { i: Math.round(window.__sweep.index), parts, beads,
            cam: s.camera.position.toArray().map((x) => Math.round(x)),
            target: s.controls.target.toArray().map((x) => Math.round(x)),
            size: [s.renderer.domElement.width, s.renderer.domElement.height] };
        })));
      }
      const name = `sweep_${label}_${scheme}_${String(degrees).replace("-", "minus")}deg.png`;
      await page.screenshot({ path: join(SHOTS, name), timeout: SHOT_TIMEOUT_MS });
      notes.push(`${name}  point ${index}`);
    }
  }
  // WHAT the shots are of, by the pass that took them. Until 2026-10-14 this
  // caption was one fixed sentence about the mock run, written beside the
  // real run's shots too -- which is how the 10-01 evidence came to say it
  // was synthetic when it was not.
  const against = tag === "real"
    ? `against the PUBLISHED run ${REAL_RUN} and the installed meshes\n` +
      "(data/inbox/linkage-sweeps/, data/meshes/ in the main checkout), through\n" +
      "this check's read harness -- not through the app's File System Access transport.\n"
    : "against ?mock=1's SYNTHETIC crank-slider run (fixtures.js). Not a\n" +
      "measurement of anything.\n";
  await writeFile(join(SHOTS, `sweep_screenshots_${label}.txt`),
    "Captured by apps/annotate/run_browser_check.mjs --shots, " + against +
    "Dark only: both apps render one theme by decision, and no mechanism for a\n" +
    "second exists (docs/DESIGN_TYPE_AND_COLOUR.md, \"One theme\").\n\n" +
    notes.join("\n") + "\n", "utf8");
  console.log(`      ${notes.length} screenshots written to ${SHOTS}`);
}

// --- the real pass ---------------------------------------------------------

// The pitch linkage's installed parts, by mesh part id: what the out-of-sweep
// screenshot opens together and what the sweep then plays among. Everything
// on docs/topologies/topology_vpa_pitch_linkage.json's part list that has a
// mesh, plus the bushings pressed into the plate and the instrumented pitch
// link -- and not the blades, which sweep mode opens itself and which, at a
// metre and a half, would frame the linkage a few pixels across.
const LINKAGE_PARTS = [
  "asm217755_214373_002", "asm217755_215071_001", "asm217755_213862_002",
  "asm217755_546293_002", "asm217755_MS14101_3_815597cb", "asm217755_215177_001",
  "asm217755_NAS77A3_015A", "asm217755_NAS77A4_015A", "asm217755_215735_001",
  "asm217755_PMF200521", "asm217755_215176_002", "asm217755_215175_001",
  "asm217755_212956_005", "asm217755_MS14101_3_34f032f0", "asm217755_MS14103_3",
];

// The newest published run by its own `ts`, read off the files directly.
async function newestRunOnDisk() {
  for (const root of DATA_ROOTS) {
    const dir = join(root, "data", "inbox", "linkage-sweeps");
    if (!existsSync(dir)) continue;
    let best = null;
    for (const name of (await readdir(dir)).filter((n) => /\.json$/i.test(n))) {
      const doc = JSON.parse(await readFile(join(dir, name), "utf8"));
      const t = Date.parse(doc.ts);
      const id = name.replace(/\.json$/i, "");
      if (!best || t > best.t || (t === best.t && id > best.id)) best = { t, id };
    }
    if (best) return best.id;
  }
  return null;
}
//
// The same page, against a PUBLISHED `linkage-sweep/v1` run and the real
// installed mesh store. Everything above runs on the synthetic fixture
// because that needs no data at all; this needs both, and both live only in
// the main checkout, so it is a flag rather than part of the default run.
//
// HOW IT REACHES THE DATA, and the honest limit of that. This app has no HTTP
// read transport of its own (ISSUE_20260910_annotate_has_no_http_read_
// transport) -- its real transport is File System Access, which cannot be
// granted from a script because the picker needs a user gesture. So this pass
// boots `?mock=1` and replaces the in-memory adapter's READ methods with ones
// that fetch the same paths over the test server. That is a harness, not a
// transport: it exercises sweep mode's resolution and rendering against real
// geometry, and it proves nothing whatever about FSA.
async function realPass(browser, base) {
  console.log(`\n--- [real] ${REAL_RUN}`);
  const page = await browser.newPage({ viewport: { width: 1280, height: 820 } });
  const errors = [];
  page.on("pageerror", (err) => errors.push(String(err && err.message || err)));
  page.on("response", (res) => {
    if (res.status() >= 400) errors.push(`${res.status()} ${res.url()}`);
  });

  await page.addInitScript(() => {
    // Runs before the app's own scripts: wrap the in-memory adapter so every
    // read goes to the server instead of to AA.FIXTURES.
    const base = "/data";
    const json = (path) => fetch(base + path).then((r) => (r.ok ? r.json() : null)).catch(() => null);
    window.__realMeshes = null;
    const install = () => {
      const AA = window.AnnotateApp;
      if (!AA || !AA.MemoryAdapter) return false;
      const P = AA.MemoryAdapter.prototype;
      P.listSweepRuns = async () => AA.orderSweepRuns(await Promise.all(((await json("/inbox/linkage-sweeps/index.json")) || []).map(async (id) => AA.sweepRunEntry(id, await json(`/inbox/linkage-sweeps/${id}.json`)))));
      P.readSweepRun = async (runId) => json(`/inbox/linkage-sweeps/${runId}.json`);
      P.listMeshes = async () => {
        if (!window.__realMeshes) window.__realMeshes = await json("/meshes/index.json");
        return window.__realMeshes;
      };
      P.readMeshProvenance = async (sha) => json(`/meshes/${sha}/provenance.json`);
      P.readMeshManifest = async (sha) => json(`/meshes/${sha}/manifest.json`);
      P.readMeshBuffer = async (sha, name) =>
        fetch(`${base}/meshes/${sha}/${name}`).then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null);
      P.readPartMeshAliases = async () => json("/__aliases.json");
      // The topology a run names must be the REAL one: `rides_with` (the
      // piston heads with the plate) is read off it, and the mock has none.
      P.readTopologyProjection = async () => json("/projections/viewer/topologies.json");
      return true;
    };
    const timer = setInterval(() => { if (install()) clearInterval(timer); }, 1);
    document.addEventListener("DOMContentLoaded", () => { install(); clearInterval(timer); });
  });
  await page.addInitScript((runId) => { window.__realRun = runId; }, REAL_RUN);

  page.on("console", (msg) => { if (msg.type() === "error") errors.push(msg.text()); });

  // OUT OF SWEEP MODE FIRST: the pitch linkage's parts, opened together, in
  // the assembly frame -- the side-by-side row this replaced is the thing
  // Jeff called "random parts floating in weird positions in space".
  await page.goto(`${base}?embedded=1&mock=1`);
  await page.waitForFunction(() => window.__scene && window.AnnotateApp &&
    window.AnnotateApp.exec && window.__realMeshes, null, { timeout: 60000 });
  await page.waitForTimeout(500);
  // The pitch linkage, selected before anything is opened: its bodies, riders
  // and edges are what this pass pins, and the default model is v2.
  await page.evaluate((id) => window.AnnotateApp.exec(["select-topology", id]), REAL_TOPOLOGY);
  const opened = await page.evaluate(async (ids) => {
    const AA = window.AnnotateApp;
    const out = [];
    for (const id of ids) {
      try { out.push([id, await AA.exec(["open-part", id])]); } catch (err) { out.push([id, null]); }
    }
    await AA.exec(["camera", "reset"]);
    return out;
  }, LINKAGE_PARTS);
  const missing = opened.filter(([, sha]) => !sha).map(([id]) => id);
  check("[real] every pitch-linkage part this pass opens is installed",
    missing.length === 0, missing.join(", "));
  const placedReport = await page.evaluate(async () => {
    const out = [];
    for (const sha of window.__scene.listOpenParts()) {
      const provenance = await fetch(`/data/meshes/${sha}/provenance.json`).then((r) => r.json());
      const want = ((provenance.extraction || {}).instances || []).map((i) => i.placement_world)
        .filter((p) => p && p.length === 12);
      const drawn = window.__scene.drawnPlacements(sha).map((e) =>
        [e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14]]);
      const cap = window.AnnotateApp.OCCURRENCE_DRAW_LIMIT;
      const expect = want.slice(0, cap);
      const ok = want.length === 0
        ? drawn.length === 1
        : drawn.length === expect.length && drawn.every((m, i) =>
          m.every((x, k) => Math.abs(x - expect[i][k]) < 1e-6));
      out.push({ sha: sha.slice(0, 8), part: provenance.part_id, recorded: want.length,
        drawn: drawn.length, ok });
    }
    return out;
  });
  for (const row of placedReport) {
    console.log(`      ${row.part}: ${row.recorded} recorded, ${row.drawn} drawn${row.ok ? "" : "  <-- WRONG"}`);
  }
  check("[real] out of sweep mode, every opened part is drawn at every occurrence " +
    "the assembly records, at exactly its placement_world",
    placedReport.every((r) => r.ok), JSON.stringify(placedReport.filter((r) => !r.ok)));
  const tanLink = placedReport.filter((r) => r.part === "asm217755_212956_005")[0];
  check("[real] the tangential link is drawn three times, once per occurrence",
    tanLink && tanLink.drawn === 3, JSON.stringify(tanLink));
  // The pick rule on real geometry: the tangential link's THIRD occurrence.
  const tanSha = opened.filter(([id]) => id === "asm217755_212956_005")[0][1];
  const realPick = await pickSameFaceBothWays(page, tanSha, 2, 0);
  check("[real] a pick on the tangential link's third occurrence names the same " +
    "(part, face) as the same pick at the part's own origin",
    realPick.placed && realPick.unplaced && realPick.placed.sha256 === realPick.unplaced.sha256 &&
    realPick.placed.faceId === realPick.unplaced.faceId && realPick.placed.occurrence === 2,
    JSON.stringify(realPick));
  if (SHOTS) {
    await mkdir(SHOTS, { recursive: true });
    // See-through, so the linkage reads through the hub and housings it sits
    // inside -- the same preference sweep mode applies by default.
    await page.evaluate(() => window.AnnotateApp.exec(["transparency", "on"]));
    await framesRendered(page, 2);
    await page.waitForTimeout(500);
    await page.screenshot({ path: join(SHOTS, "assembled_real_dark_out_of_sweep.png"), timeout: SHOT_TIMEOUT_MS });
    console.log("      assembled_real_dark_out_of_sweep.png written");
  }

  // `sweep latest` is the newest run by its own `ts` -- worked out here, in
  // Node, from the files, independently of the page.
  const newest = await newestRunOnDisk();
  if (newest) {
    const latest = await page.evaluate(() => window.AnnotateApp.exec(["sweep", "latest"]));
    check("[real] `sweep latest` opens the run with the newest ts",
      latest && latest.runId === newest, `page: ${latest && latest.runId}, disk: ${newest}`);
    await page.evaluate(() => window.AnnotateApp.exec(["sweep", "off"]));
  }

  const started = Date.now();
  await page.evaluate((run) => window.AnnotateApp.exec(["sweep", run]), REAL_RUN);
  try {
    await page.waitForFunction(() => window.__sweep && window.__sweep.frame, null, { timeout: 60000 });
  } catch (err) {
    console.log("      banner: " + (await page.locator("#notice-text").innerText().catch(() => "?")));
    console.log("      errors: " + errors.join(" | "));
    throw err;
  }
  // The bodies resolve off the render path, so wait for that to settle too.
  // A timeout here says WHY, as the frame wait's does: the banner (where
  // anchorSweepBodies' own rejection lands), the page errors, how long it
  // waited and what the sweep held when it gave up.
  try {
    await page.waitForFunction(() => window.__sweep && window.__sweep.bodies.length > 0,
      null, { timeout: 600000 });
  } catch (err) {
    console.log(`      bodies never resolved; gave up after ${((Date.now() - started) / 1000).toFixed(1)} s`);
    console.log("      banner: " + (await page.locator("#notice-text").innerText().catch(() => "?")));
    console.log("      errors: " + errors.join(" | "));
    console.log("      sweep: " + await page.evaluate(() => {
      const s = window.__sweep;
      // `plan` is assigned just before anchorSweepBodies' last loop, which
      // opens each placed mesh in turn; `openedBySweep` is how far it got.
      return s ? JSON.stringify({ run: s.runId, bodies: s.bodies && s.bodies.length,
        plan: s.plan ? Object.keys(s.plan).length : null,
        openedBySweep: (s.openedBySweep || []).length,
        openParts: window.__scene ? window.__scene.listOpenParts().length : null }) : "none";
    }).catch(() => "?"));
    throw err;
  }
  console.log(`      run read, geometry fitted and bodies resolved in ${((Date.now() - started) / 1000).toFixed(1)} s`);

  const summary = (await page.locator(".an__sweep-summary").textContent()) || "";
  check(`[real] the bar names ${REAL_RUN} and where its geometry came from`,
    summary.includes(REAL_RUN) && (summary.includes("motion sheet") || summary.includes("CAD")),
    summary);

  const bodies = await page.evaluate(() => window.__sweep.bodies.map((row) => Object.assign({}, row, {
    placements: (row.placements || []).map((p) => Object.assign({}, p,
      { label: window.AnnotateApp.sweepOccurrenceLabel(p.key, row.candidateKeys || []) })),
  })));
  for (const row of bodies) {
    const where = (row.placements || []).map(
      (p) => `${p.label}${p.residual == null ? "" : ` @${p.residual.toFixed(4)} mm`}`);
    console.log(`      ${row.subject} / ${row.part}: ${row.state}` +
      (where.length ? ` -> ${where.join(" + ")}` : "") +
      (row.reason ? ` (${row.reason})` : ""));
  }
  check("[real] every body with an installed mesh and a solved joint is placed",
    bodies.filter((b) => b.state === "matched" || b.state === "ground").length >= 4,
    JSON.stringify(bodies.map((b) => [b.part, b.state])));
  check("[real] no body was placed farther than a millimetre from its solved joint",
    bodies.filter((b) => b.state === "matched")
      .every((b) => b.placements.every((p) => p.residual <= 1.0)),
    JSON.stringify(bodies.filter((b) => b.state === "matched")
      .map((b) => [b.part, b.placements.map((p) => p.residual)])));

  // The bodies the topology says ride with a posed one (the piston heads with
  // the plate): each has a mesh and one recorded position, so each is a row
  // that rides the plate's pose. Since 2026-11-09 a part folded into a posed
  // body rides it too (AA.sweepRidingParts), so v1's plate hardware the run
  // does not list rides or is refused beside the heads; the heads are what
  // this pins, and the cover -- on the ground body -- sits still.
  const HEADS = ["piston_head_lower_214699_002", "piston_head_upper_214698_002"];
  const riding = bodies.filter((b) => b.state === "rides" && HEADS.indexOf(b.part) !== -1);
  check("[real] both piston heads ride the pitch plate, and the cover sits still with the base",
    riding.map((b) => b.part + "/" + b.subject).sort().join() ===
      "piston_head_lower_214699_002/pitch_plate,piston_head_upper_214698_002/pitch_plate" &&
      bodies.filter((b) => b.part === "piston_cover_214958_002")
        .every((b) => b.subject === "base" && b.state === "ground"),
    JSON.stringify(bodies.map((b) => [b.subject, b.part, b.state])));

  // And they MOVE with it: at the two ends of the sweep (the feather stop is
  // the last point, the low stop the first) each head's drawn matrix sits
  // the same rigid distance from the piston body's at both ends (a rider keeps
  // its offset to its host) while the head itself has moved. Shot at both ends.
  const rideShas = riding.map((b) => b.sha256);
  const pistonSha = (bodies.find((b) => b.part === "gas_spring_piston_214700_002") || {}).sha256;
  const rideAt = async (index) => {
    await page.evaluate((i) => window.AnnotateApp.exec(["seek", "#" + i]), index);
    await framesRendered(page, 2);
    await page.waitForTimeout(350);
    return page.evaluate(([shas, piston]) => {
      const scene = window.__scene;
      const shift = (sha) => {
        const d = scene.drawnPlacements(sha)[0], r = scene.parts.get(sha).userData.rest[0];
        return d && r ? [d[12], d[13], d[14]] : null;
      };
      return { piston: shift(piston), heads: shas.map(shift) };
    }, [rideShas, pistonSha]);
  };
  const lastIndex = await page.evaluate(() => window.__sweep.artifact.points.length - 1);
  const atFeather = await rideAt(lastIndex);
  if (SHOTS) await page.screenshot({ path: join(SHOTS, "2_feather_stop.png"), timeout: 240000 });
  const atLow = await rideAt(0);
  if (SHOTS) await page.screenshot({ path: join(SHOTS, "3_low_stop.png"), timeout: 240000 });
  const gap = (a, b) => (a && b ? Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) : NaN);
  console.log("      ride: feather " + JSON.stringify(atFeather) + " low " + JSON.stringify(atLow));
  check("[real] each piston head's drawn matrix keeps its offset to the piston body, and moves, between the low and the feather stop",
    rideShas.length === 2 && !!pistonSha &&
      atFeather.heads.every((h, i) => Math.abs(gap(h, atFeather.piston) - gap(atLow.heads[i], atLow.piston)) < 1e-3) &&
      atFeather.heads.every((h, i) => gap(h, atLow.heads[i]) > 1e-3),
    JSON.stringify({ atFeather, atLow }));

  // SWEEP MODE ON TOP OF THE SAME RULE: away from the as-modelled pose, what
  // the run owns has moved and nothing else has.
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#0"]));
  const moved = await page.evaluate(() => {
    const scene = window.__scene, sweep = window.__sweep;
    const out = {};
    for (const sha of scene.listOpenParts()) {
      const entries = sweep.plan[sha] || [];
      const drawn = scene.drawnPlacements(sha);
      const rest = (scene.parts.get(sha).userData.rest || []);
      // How many drawn occurrences sit away from where the assembly puts them.
      let away = 0;
      drawn.forEach((e, i) => {
        const r = rest[i];
        if (!r) { away++; return; }
        const t = [e[12] - r[3], e[13] - r[7], e[14] - r[11]];
        if (Math.hypot(t[0], t[1], t[2]) > 1e-6) away++;
      });
      out[sha] = { moving: entries.filter((e) => e.subject).length, away, drawn: drawn.length,
        visible: scene.isVisible(sha) };
    }
    return out;
  });
  const bySha = (id) => opened.filter(([x]) => x === id)[0][1];
  // Which tangential links move is the RUN's to say, not this check's: a P1
  // run solves the pitch link alone, so all three sit still; a P2 run also
  // solves `tan_link` as a link body, which moves exactly the one occurrence
  // on blade 1's chain and leaves the other two where the assembly puts them.
  // Either way the count is exact, and the mount never moves.
  const tanSolved = await page.evaluate(() =>
    (window.__sweep.artifact.links || []).some((l) => l.joint === "tan_link"));
  const tanMoving = tanSolved ? 1 : 0;
  const tan = moved[bySha("asm217755_212956_005")];
  const mount = moved[bySha("asm217755_215175_001")];
  check("[real] in sweep mode, the tangential link mount sits still, and of the " +
    "three tangential links exactly the ones the run solves move (P2: one, P1: none)",
    !!tan && !!mount && tan.drawn === 3 && tan.visible && mount.visible &&
      tan.moving === tanMoving && tan.away === tanMoving &&
      mount.moving === 0 && mount.away === 0,
    JSON.stringify({ tanSolved, tan, mount }));
  const bushings = ["asm217755_NAS77A3_015A", "asm217755_NAS77A4_015A"];
  check("[real] the plate's bushings -- separate meshes recorded inside the " +
    "plate's own occurrence -- move with the plate",
    bushings.every((id) => moved[bySha(id)] && moved[bySha(id)].moving === moved[bySha(id)].drawn &&
      moved[bySha(id)].moving > 0),
    JSON.stringify(bushings.map((id) => moved[bySha(id)])));
  // A DOM click, not Playwright's: its actionability wait needs two animation
  // frames with the box unchanged, and the real-geometry scene under SwiftShader
  // does not draw two inside 30 s. Measured: the summary was visible, on top at
  // its centre and still, and the click never left the wait.
  await page.evaluate(() => document.querySelector(".an__sweep-bodies > summary").click());
  const disclosure = await page.locator(".an__sweep-bodies").innerText();
  check("[real] the bodies disclosure lists the parts the run does not move, " +
    "under a plain heading", disclosure.indexOf("Not moved by this run") !== -1,
    disclosure);
  check("[real] ...and says the bushings move with the plate",
    /NAS77A3-015A moves with it/.test(disclosure), disclosure);

  // The verification numbers, across the whole real sweep.
  const spread = await page.evaluate(() => {
    const AA = window.AnnotateApp, sweep = window.__sweep;
    let worst = 0, length = null;
    for (let i = 0; i < sweep.artifact.points.length; i++) {
      const frame = AA.sweepFrameAt(sweep.artifact, i);
      for (const row of AA.sweepReadouts(sweep.artifact, frame)) {
        if (row.key.indexOf("link:") !== 0) continue;
        length = row.expected;
        worst = Math.max(worst, Math.abs(row.value - row.expected));
      }
    }
    const hinge = sweep.artifact.points.map((p) => p.joints.blade_hinge &&
      p.joints.blade_hinge.point_a_world).filter(Boolean);
    let hingeMoved = 0;
    for (const h of hinge) {
      hingeMoved = Math.max(hingeMoved, Math.hypot(h[0] - hinge[0][0], h[1] - hinge[0][1], h[2] - hinge[0][2]));
    }
    return { worst, length, hingeMoved,
      driver: [sweep.driverValues[0], sweep.driverValues[sweep.driverValues.length - 1]] };
  });
  console.log(`      pitch-link length ${spread.length}, worst |A-B| error ${spread.worst.toExponential(2)} mm; ` +
    `blade hinge moved ${spread.hingeMoved.toExponential(2)} mm; ` +
    `driver ${spread.driver[0].toFixed(3)} -> ${spread.driver[1].toFixed(3)} mm`);
  check("[real] the pitch link holds its length to display precision across the sweep",
    spread.worst < 5e-5, String(spread.worst));
  check("[real] the blade hinge point does not move", spread.hingeMoved === 0,
    String(spread.hingeMoved));

  // The frame rate WITH the real meshes loaded -- the measurement the lesson
  // is asked for, and the only place it can be taken.
  //
  // MEASURED, frames over wall clock, not read off `sweep.fps`: that rolling
  // figure is built from a frame interval CAPPED at 0.25 s (tickSweep's
  // background-tab guard), so it can never read below 4 -- and 10-01's
  // "4 fps headless" was that floor, not a measurement. Counted by a
  // requestAnimationFrame loop of this check's own, which the browser
  // services once per rendered frame like the scene's.
  const countFrames = async (ms) => page.evaluate(async (window_ms) => {
    // The scene's own rendered-frame counter: it draws only when something
    // changed, so a tick of the browser's loop no longer means a drawn frame.
    const scene = window.__scene;
    const before = scene.renderCount;
    const t0 = performance.now();
    await new Promise((r) => setTimeout(r, window_ms));
    return (scene.renderCount - before) / ((performance.now() - t0) / 1000);
  }, ms);
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#0"]));
  await page.evaluate(() => window.AnnotateApp.exec(["loop", "pingpong"]));
  await page.evaluate(() => window.AnnotateApp.exec(["play"]));
  const measuredFps = await countFrames(8000);
  // The ghost half's wait, for the same reason: under the runner's CPU cap
  // this scene renders at a fraction of a frame a second, and the claim is
  // that playback advances, not that it does so inside eight seconds.
  // Four minutes, not one: measured 0.00 fps over eight seconds and 0.01 fps in
  // the ghost half below on a busy box, i.e. a frame can take ~100 s with 2.1 M
  // triangles in software, and a wait shorter than one frame reads as "playback
  // does not advance" when it is only slow.
  await page.waitForFunction(() => window.__sweep.index > 0, null, { timeout: 240000 }).catch(() => {});
  const playing = await page.evaluate(() => ({ fps: window.__sweep.fps, index: window.__sweep.index }));
  await page.evaluate(() => window.AnnotateApp.exec(["pause"]));
  const open = await page.evaluate(() => window.__scene.listOpenParts().length);
  // The frame rate is REPORTED, not asserted on: this runs headless on
  // SwiftShader, which rasterises in software, so the number here is a floor
  // and nothing like what the same scene does on a GPU. What IS asserted is
  // that playback advanced with the real geometry loaded -- that the clock,
  // the anchoring and the renderer survive 1.4 million triangles at all.
  const triangles = await page.evaluate(() => {
    let n = 0;
    for (const sha of window.__scene.listOpenParts()) {
      const mesh = window.__scene.parts.get(sha);
      if (!mesh.visible) continue;
      n += (mesh.geometry.index.count / 3) * window.__scene.drawnPlacements(sha).length;
    }
    return n;
  });
  console.log(`      playback with ${open} real meshes loaded (${Math.round(triangles).toLocaleString("en-US")} ` +
    `triangles drawn): ${measuredFps.toFixed(2)} fps measured, frames over wall clock ` +
    `(headless software rasterisation -- a floor, not the figure a GPU gives; ` +
    `the app's own capped rolling figure read ${playing.fps.toFixed(1)})`);
  check("[real] playback advances with the real meshes loaded",
    playing.index > 0, JSON.stringify(playing));

  // The ghost layer's own frame rate, with the real meshes loaded -- the
  // measurement ISSUE_20261001_sweep_mode_reapplies_every_anchored_parts_
  // material_state_on_every_animation_frame asked for, since the 4 fps above
  // was measured with the layer OFF (its default) and the ghost half of that
  // defect (a reallocate-and-dispose cycle per part per frame) is worse than
  // that number suggests.
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "ghost", "on"]));
  await page.evaluate(() => window.AnnotateApp.exec(["seek", "#0"]));
  await page.evaluate(() => window.AnnotateApp.exec(["play"]));
  const measuredGhostFps = await countFrames(8000);
  // At a fraction of a frame a second, "has it moved yet" is a wait, not a
  // fixed window -- the claim is that it advances, not how fast.
  await page.waitForFunction(() => window.__sweep.index > 0, null, { timeout: 240000 }).catch(() => {});
  const playingGhost = await page.evaluate(() => ({ fps: window.__sweep.fps, index: window.__sweep.index }));
  await page.evaluate(() => window.AnnotateApp.exec(["pause"]));
  await page.evaluate(() => window.AnnotateApp.exec(["layer", "ghost", "off"]));
  console.log(`      playback with ${open} real meshes loaded, ghost layer ON: ` +
    `${measuredGhostFps.toFixed(2)} fps measured`);
  check("[real] playback advances with the ghost layer on",
    playingGhost.index > 0, JSON.stringify(playingGhost));

  if (SHOTS) await captureShots(page, `${base}?embedded=1&mock=1&sweep=${encodeURIComponent(REAL_RUN)}`, "real");

  check("[real] nothing above produced an uncaught error", errors.length === 0,
    errors.join("\n      "));
  await page.close();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
