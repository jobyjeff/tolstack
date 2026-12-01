// Hand-run inspection probe for handoff the_pitch_arm_sits_on_its_shoulder_its_
// bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs (2026-12-01).
// NOT a tier -- pytest never collects it.
//
//   node tests/debug_pitch_arm_20261201.mjs [--repo C:/workspace/tolstack] [--shots <dir>]
//
// Serves THIS tree's apps/ with data/ from the main checkout. At two widths:
// the v2 map at the pitch arm, the blade root, the arm-end inner race and the
// NAS8703DU8 bolt (boxes, pins, the map's notes) and the model grid's arm rows
// with a crop opened; the blade-pitch study's grid with the arm contributor's
// rows and its crop opened; and, at the narrower width, the arm and the race in
// the 3D pane with the blade root and the pitch link ghosted (the bolt has no
// mesh, so the pane has nothing to draw for it).
import { createServer } from "node:http";
import { readFileSync, existsSync, mkdirSync } from "node:fs";
import { join, extname, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { takeTheBrowserSlot, launchBrowser, loadPlaywright } from "../scripts/browser_runner.mjs";

takeTheBrowserSlot();

const HERE = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const argv = process.argv.slice(2);
const flag = (name) => { const i = argv.indexOf(name); return i === -1 ? null : argv[i + 1]; };
const DATA_REPO = resolve(flag("--repo") || "C:/workspace/tolstack");
const SHOTS = resolve(HERE, flag("--shots") || "docs/sessions/lessons/shots/" +
  "the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const STUDY = "vpa_end_stop_v2_blade_pitch_at_the_stops";
const PARTS = ["pitch_arm", "blade_root", "pitch_link_lower_inner_race", "bolt_nas8703du8"];
const ARM_MESH = "asm217755_215071_001";
const ROOT_MESH = "asm217755_216332_001_bb3745d2";
const BEARING_MESH = "asm217755_MS14101_3_815597cb";
const MODEL_ROWS = ["pitch_arm_bore_to_link_bore", "pitch_arm_bore_to_datum_a",
  "pitch_arm_bore_to_clocking_holes", "pitch_arm_tab_slot_width", "pitch_arm_on_blade_root_shoulder",
  "pitch_arm_clocking_fastener_clearance", "pitch_arm_bolt_in_link_bore",
  "pitch_link_lower_inner_race_on_bolt", "pitch_arm_link_bore_to_countersink",
  "pitch_arm_datum_a_to_tab_slot", "blade_root_bearing_to_pitch_arm_shoulder"];
const STUDY_ROWS = ["pitch_arm_bore_to_link_bore", "blade_root_boss_in_pitch_arm_bore",
  "pitch_arm_bore_to_clocking_holes", "pitch_arm_clocking_fastener_clearance",
  "pitch_arm_bolt_in_link_bore", "pitch_arm_bolt_shank_link_bore_to_race",
  "pitch_link_lower_inner_race_on_bolt", "pitch_link_lower_inner_race_bore_to_ball",
  "pitch_link_lower_ball_joint"];
const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript",
  ".css": "text/css", ".json": "application/json", ".png": "image/png", ".svg": "image/svg+xml" };

const server = await new Promise((ok) => {
  const s = createServer((req, res) => {
    const rel = decodeURIComponent(req.url.split("?")[0]).replace(/^\/+/, "");
    const full = join(rel.startsWith("data/") ? DATA_REPO : HERE, rel);
    try {
      const body = readFileSync(full);
      res.writeHead(200, { "content-type": MIME[extname(full)] || "application/octet-stream" });
      res.end(body);
    } catch { res.writeHead(404); res.end("not found"); }
  });
  s.listen(0, "127.0.0.1", () => ok(s));
});
const url = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await loadPlaywright();
const browser = await launchBrowser(chromium, { channel: "chrome" });
const frameOf = (page) => page.frames().find((f) => f.url().includes("/annotate/"));
const run = (page, cmd) => frameOf(page).evaluate((c) => window.AnnotateApp.exec(c), cmd);
const log = (o) => console.log(JSON.stringify(o));

async function settle(page, ms = 900) {
  await page.waitForFunction(() => !window.ViewerApp.lastTopoRender ||
    !window.ViewerApp.lastTopoRender.tweening, null, { timeout: 30000 });
  await page.waitForTimeout(ms);
}

async function sceneHas(page, mesh) {
  let view = [];
  for (let i = 0; i < 240; i++) {
    try { view = await run(page, ["scene-view"]); } catch { view = []; }
    if (Array.isArray(view) && view.some((r) => r.part === mesh)) break;
    await page.waitForTimeout(500);
  }
  return view || [];
}

async function open(width, query, pane) {
  const page = await browser.newPage({ viewport: { width, height: 1300 } });
  page.on("pageerror", (e) => console.log("PAGEERR", e.message.slice(0, 300)));
  page.on("response", (r) => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url().slice(0, 160)); });
  await page.goto(`${url}/apps/viewer/topology.html?${query}`, { waitUntil: "load" });
  await page.waitForSelector("tr.tvrow", { timeout: 30000 });
  await settle(page);
  if (pane && !(await page.locator("#annotate-flyout[open]").count())) {
    await page.waitForSelector("#pane-handle:visible", { timeout: 15000 });
    await page.locator("#pane-handle").click({ noWaitAfter: true });
    await page.waitForSelector("#annotate-flyout[open]", { timeout: 15000 });
    await settle(page);
  }
  return page;
}

const mapOf = (page, part) => page.evaluate((p) => {
  const svg = document.querySelector("#topopane svg.tv__map");
  if (!svg) return { map: false };
  const box = svg.querySelector(`[data-map-kind="part"][data-map-id="${p}"]`);
  const name = svg.querySelector(`g.map__partname[data-map-id="${p}"]`);
  const pins = Array.from(svg.querySelectorAll('[data-map-kind="feature"]'))
    .map((n) => n.getAttribute("data-map-id")).filter((id) => id && id.startsWith(p + "@"));
  const r = box ? box.getBoundingClientRect() : null;
  return { box: !!box, name: name ? name.textContent.replace(/\s+/g, " ").trim() : null,
    rect: r ? [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] : null,
    pins, notes: (window.ViewerApp.lastTopoRender && window.ViewerApp.lastTopoRender.mapNotes) || null };
}, part);

const rows = (page, ids) => page.evaluate((want) =>
  Array.from(document.querySelectorAll("#topogrid tr.tvrow"))
    .filter((r) => want.includes(r.getAttribute("data-id") || ""))
    .map((r) => ({ id: r.getAttribute("data-id"), text: r.innerText.replace(/\s+/g, " ").trim().slice(0, 200),
      crop: !!r.querySelector("button.crop-trigger--resolved") })), ids);

async function openCrop(page, id, shot) {
  // A row's crop is the Preview's, under the grid, once the row is selected.
  const cell = page.locator(`#topogrid tr.tvrow[data-id="${id}"] td`).last();
  if (!(await cell.count())) { log({ crop: id, row: false }); return; }
  await cell.scrollIntoViewIfNeeded();
  await cell.click({ noWaitAfter: true });
  await page.waitForTimeout(1500);
  const box = await page.evaluate(() => {
    const b = document.querySelector(".detail__crop");
    if (!b) return null;
    const img = b.querySelector("img");
    return { cls: b.className, img: img ? [img.naturalWidth, img.naturalHeight] : null,
      text: (document.querySelector("#detail") || b).innerText.replace(/\s+/g, " ").trim().slice(0, 300) };
  });
  log({ crop: id, box });
  const b = page.locator(".detail__crop").first();
  if (await b.count()) { await b.scrollIntoViewIfNeeded(); await page.waitForTimeout(400); }
  await page.screenshot({ path: join(SHOTS, shot) });
}

try {
  for (const width of [1536, 3840]) {
    // The model: map and grid.
    const page = await open(width, `topology=${V2}&view=both`, false);
    const maps = {};
    for (const p of PARTS) maps[p] = await mapOf(page, p);
    log({ width, map: maps });
    await page.screenshot({ path: join(SHOTS, `map_${width}_side_by_side.png`) });
    const arm = maps.pitch_arm.rect, bolt = maps.bolt_nas8703du8.rect, root = maps.blade_root.rect;
    if (arm && bolt && root) {
      const x0 = Math.max(0, root[0] - 120), y0 = Math.max(0, Math.min(arm[1], root[1], bolt[1]) - 220);
      const x1 = bolt[0] + bolt[2] + 160, y1 = Math.max(arm[1] + arm[3], bolt[1] + bolt[3]) + 160;
      await page.screenshot({ path: join(SHOTS, `map_${width}_blade_row.png`),
        clip: { x: x0, y: y0, width: Math.min(x1 - x0, width - x0), height: y1 - y0 } });
    }
    log({ width, modelRows: await rows(page, MODEL_ROWS) });
    const first = page.locator(`#topogrid tr.tvrow[data-id="${MODEL_ROWS[0]}"] td`).first();
    if (await first.count()) {
      await first.scrollIntoViewIfNeeded();
      await page.screenshot({ path: join(SHOTS, `grid_${width}_model_arm_rows.png`) });
    }
    await openCrop(page, "pitch_arm_bore_to_datum_a", `crop_${width}_model_bore_to_datum_a.png`);
    await openCrop(page, "pitch_arm_tab_slot_width", `crop_${width}_model_tab_slot.png`);
    await page.close();

    if (width === 1536) {
      // The 3D pane alone: the arm and the pitch arm end's bearing opaque,
      // every other drawn part ghosted.
      const pane = await open(width, `topology=${V2}&view=3d`, true);
      await pane.locator(`#topopane svg.tv__map g.map__partname[data-map-id="pitch_arm"] text`).first()
        .click({ timeout: 5000, noWaitAfter: true }).catch(() => {});
      await settle(pane, 1500);
      await sceneHas(pane, BEARING_MESH);
      const all = await run(pane, ["scene-view"]);
      log({ sceneParts: all.map((r) => [r.part, r.visible, r.ghost]) });
      // isolate draws the named parts solid and hides the rest; the blade root
      // is reopened at rest, see-through, around them.
      await run(pane, ["isolate", ARM_MESH, BEARING_MESH]);
      // camera frame takes the meshes' sha256 keys.
      const ARM_SHA = "e1c41692e17abe1256eac6bf2fdd5007aa788f8abab505422758b6bfb11c447b";
      const BEARING_SHA = "815597cb2da7407eb0e4fc1ef51386a65c5df934401e623859625ab7e05404c9";
      await run(pane, ["camera", "frame", ARM_SHA]);
      await pane.waitForTimeout(2500);
      await pane.screenshot({ path: join(SHOTS, "pane3d_1536_arm_and_race_isolated.png") });
      await run(pane, ["show", ROOT_MESH]);
      await run(pane, ["camera", "frame", ARM_SHA]);
      await pane.waitForTimeout(2500);
      log({ shown: (await run(pane, ["scene-view"])).filter((r) => r.visible)
        .map((r) => [r.part, r.ghost]) });
      await pane.screenshot({ path: join(SHOTS, "pane3d_1536_arm_and_race_root_ghosted.png") });
      await pane.close();
    }

    // The study: its grid, the arm contributor's rows, its crop.
    const study = await open(width, `kinematic=${STUDY}`, false);
    log({ width, studyRows: await rows(study, STUDY_ROWS) });
    const own = study.locator(`#topogrid tr.tvrow[data-id="${STUDY_ROWS[0]}"] td`).first();
    if (await own.count()) {
      await own.scrollIntoViewIfNeeded();
      await study.screenshot({ path: join(SHOTS, `study_${width}_arm_rows.png`) });
    }
    await openCrop(study, STUDY_ROWS[0], `crop_${width}_study_link_bore.png`);
    log({ width, totals: await study.evaluate(() => (document.querySelector("#detail") || document.body)
      .innerText.replace(/\s+/g, " ").slice(0, 600)) });
    await study.close();
  }
} finally {
  await browser.close();
  server.close();
}
