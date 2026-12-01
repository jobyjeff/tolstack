// Hand-run inspection probe for handoff the_mount_carries_its_sealed_bushing_
// pressed_into_its_bore (2026-11-30). NOT a tier -- pytest never collects it.
//
//   node tests/debug_mount_bushing_20261130.mjs [--repo C:/workspace/tolstack] [--shots <dir>]
//
// Serves THIS tree's apps/ with data/ from the main checkout. Opens the v2
// model at two widths with the 3D pane open, Side by side, and prints what a
// reader sees of the sealed bushing: its box and pins on the map (and the
// map's notes), its rows in the grid and their chips, and -- once its name is
// clicked on the map -- what the tree, the grid and the scene light. Then it
// ghosts the mount in the pane, shows the bushing and the mount-end bearing
// opaque, frames the bushing and shoots it.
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
const SHOTS = resolve(HERE, flag("--shots") ||
  "docs/sessions/lessons/shots/the_mount_carries_its_sealed_bushing_pressed_into_its_bore");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const BUSHING = "sealed_bushing_214723_002";
const MOUNT = "tan_link_mount_215175_002";
// The meshes the alias table resolves them to; the scene names meshes.
const BUSHING_MESH = "asm217755_214723_002";
const MOUNT_MESH = "asm217755_215175_001";
const BEARING_MESH = "asm217755_MS14101_3_34f032f0";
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

async function open(width) {
  const page = await browser.newPage({ viewport: { width, height: 1300 } });
  page.on("pageerror", (e) => console.log("PAGEERR", e.message.slice(0, 300)));
  page.on("response", (r) => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url().slice(0, 160)); });
  await page.goto(`${url}/apps/viewer/topology.html?topology=${V2}&view=both`, { waitUntil: "load" });
  await page.waitForSelector('[data-nav-kind="topology"]', { state: "attached", timeout: 30000 });
  await page.waitForSelector("tr.tvrow", { timeout: 30000 });
  await settle(page);
  if (!(await page.locator("#annotate-flyout[open]").count())) {
    await page.waitForSelector("#pane-handle:visible", { timeout: 15000 });
    await page.locator("#pane-handle").click({ noWaitAfter: true });
  }
  await page.waitForSelector("#annotate-flyout[open]", { timeout: 15000 });
  await settle(page);
  return page;
}

// What the map draws for one part: its box's rectangle, its pins, and the
// map's own notes.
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
    .map((r) => ({ id: r.getAttribute("data-id"), text: r.innerText.replace(/\s+/g, " ").trim().slice(0, 160),
      links: Array.from(r.querySelectorAll("a")).map((a) => a.textContent + " -> " + a.getAttribute("href")) })), ids);

const BUSHING_ROWS = ["tan_link_mount_sealed_bushing_wall", "tan_link_mount_sealed_bushing_bore_to_flange",
  "tan_link_mount_sealed_bushing_flange_thickness", "tan_link_mount_bore_to_sealed_bushing_seat",
  "tan_link_mount_height"];

try {
  for (const width of [1536, 3840]) {
    const page = await open(width);
    log({ width, bushingOnMap: await mapOf(page, BUSHING), mountOnMap: await mapOf(page, MOUNT) });
    await page.screenshot({ path: join(SHOTS, `map_${width}_side_by_side.png`) });
    const box = (await mapOf(page, BUSHING)).rect;
    if (box) {
      const pad = 260;
      await page.screenshot({ path: join(SHOTS, `map_${width}_mount_region.png`), clip: {
        x: Math.max(0, box[0] - pad), y: Math.max(0, box[1] - pad * 1.5),
        width: box[2] + pad * 2.5, height: box[3] + pad * 3 } });
    }
    log({ width, gridRows: await rows(page, BUSHING_ROWS) });
    const row = page.locator('#topogrid tr.tvrow[data-id="tan_link_mount_sealed_bushing_wall"] td').first();
    if (await row.count()) {
      await row.scrollIntoViewIfNeeded();
      await page.screenshot({ path: join(SHOTS, `grid_${width}_mount_rows.png`) });
    }
    // Select the bushing by its name on the map, as a reader would.
    await page.locator(`#topopane svg.tv__map g.map__partname[data-map-id="${BUSHING}"] text`).first()
      .click({ timeout: 5000, noWaitAfter: true });
    await settle(page, 1500);
    const view = await sceneHas(page, BUSHING_MESH);
    log({ width, selected: await page.evaluate(() => ({
      treeOn: Array.from(document.querySelectorAll("#navtree .is-on, #navtree [aria-selected=true]"))
        .map((n) => n.getAttribute("data-nav-id") || n.textContent.trim().slice(0, 60)).slice(0, 12),
      gridSelected: Array.from(document.querySelectorAll("#topogrid tr.tvrow.is-selected, #topogrid tr.tvrow--selected"))
        .map((r) => r.getAttribute("data-id")) })),
    scene: view.filter((r) => [BUSHING_MESH, MOUNT_MESH, BEARING_MESH].includes(r.part))
      .map((r) => ({ part: r.part, visible: r.visible, ghost: r.ghost })) });
    await page.screenshot({ path: join(SHOTS, `selected_${width}_bushing_on_map.png`) });
    if (width === 1536) {
      await run(page, ["ghost", MOUNT_MESH]);
      await run(page, ["show", BUSHING_MESH]);
      await run(page, ["show", BEARING_MESH]);
      await run(page, ["camera", "frame", BUSHING_MESH, BEARING_MESH]);
      await page.waitForTimeout(2500);
      const after = await run(page, ["scene-view"]);
      log({ ghosted: after.filter((r) => [BUSHING_MESH, MOUNT_MESH, BEARING_MESH].includes(r.part))
        .map((r) => ({ part: r.part, visible: r.visible, ghost: r.ghost })) });
      await page.screenshot({ path: join(SHOTS, "pane_1536_bushing_mount_ghosted.png") });
      const pane = page.locator("#annotate-flyout");
      await pane.screenshot({ path: join(SHOTS, "pane_1536_bushing_mount_ghosted_pane_only.png") });
    }
    await page.close();
  }
} finally {
  await browser.close();
  server.close();
}
