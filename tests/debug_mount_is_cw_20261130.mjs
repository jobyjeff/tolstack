// Hand-run inspection probe for handoff the_mount_is_215175_001_and_a_drawing_
// read_under_its_base_number_is_read (2026-11-30). NOT a tier -- pytest never
// collects it.
//
//   node tests/debug_mount_is_cw_20261130.mjs [--repo C:/workspace/tolstack] [--shots <dir>]
//
// Serves THIS tree's apps/ with data/ from the main checkout. Opens the v2
// model at two widths and prints what a reader sees of the tangential link
// mount: its grid rows and their chips, the hub's rows, the Preview of one
// mount row, and whether any visible text on the page (the 3D pane's frame
// included) prints the mount's raw id or the CCW dash. Then opens the 3D pane
// and prints whether the mount is drawn.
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
  "docs/sessions/lessons/shots/the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const MOUNT = "tan_link_mount_215175_002";
// The mesh the alias table resolves the mount to; the scene names meshes.
const MOUNT_MESH = "asm217755_215175_001";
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

async function open(width) {
  const page = await browser.newPage({ viewport: { width, height: 1100 } });
  page.on("pageerror", (e) => console.log("PAGEERR", e.message.slice(0, 300)));
  page.on("response", (r) => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url().slice(0, 160)); });
  await page.goto(`${url}/apps/viewer/topology.html?topology=${V2}`, { waitUntil: "load" });
  await page.waitForSelector('[data-nav-kind="topology"]', { state: "attached", timeout: 30000 });
  await page.waitForSelector("tr.tvrow", { timeout: 30000 });
  await settle(page);
  return page;
}

// Every frame's visible text that names the raw id or the CCW dash.
async function rawIdHits(page) {
  const hits = [];
  for (const frame of page.frames()) {
    const text = await frame.evaluate(() => document.body ? document.body.innerText : "").catch(() => "");
    text.split("\n").forEach((line) => {
      if (line.includes(MOUNT) || line.includes("215175-002") || line.includes("215175_002")) {
        hits.push({ frame: frame.url().split("/").slice(-2).join("/"), line: line.slice(0, 200) });
      }
    });
  }
  return hits;
}

// The grid's rows whose edge id opens with `prefix`: their text, every title
// a hover would show, and every link.
const rows = (page, prefix) => page.evaluate((n) =>
  Array.from(document.querySelectorAll("#topogrid tr.tvrow"))
    .filter((r) => (r.getAttribute("data-id") || "").startsWith(n))
    .map((r) => ({ id: r.getAttribute("data-id"), text: r.innerText.replace(/\s+/g, " ").trim(),
      titles: Array.from(r.querySelectorAll("[title]")).map((t) => t.getAttribute("title")).filter(Boolean),
      links: Array.from(r.querySelectorAll("a")).map((a) => a.textContent + " -> " + a.getAttribute("href")) })), prefix);

try {
  for (const width of (flag("--only-3d") ? [1440] : [1440, 2560])) {
    const page = await open(width);
    log({ width, mountRows: await rows(page, "tan_link_mount_") });
    log({ width, hubRows: (await rows(page, "hub_")).filter((r) => /dash|read/.test(r.text)) });
    log({ width, rawIdHits: await rawIdHits(page) });
    await page.screenshot({ path: join(SHOTS, `v2_grid_${width}.png`) });
    const row = page.locator('#topogrid tr.tvrow[data-id="tan_link_mount_height"] td').first();
    await row.scrollIntoViewIfNeeded();
    await page.screenshot({ path: join(SHOTS, `v2_grid_mount_rows_${width}.png`) });
    await row.click({ noWaitAfter: true });
    await settle(page);
    const preview = await page.evaluate(() => {
      const w = document.querySelector("div.detail__where");
      const links = w ? Array.from(w.querySelectorAll("a")).map((a) => [a.textContent, a.getAttribute("href")]) : [];
      return { where: w ? w.innerText.replace(/\s+/g, " ") : null, links,
        chips: Array.from(document.querySelectorAll("#topodetail .chip, .detail .chip")).map((c) => c.textContent.trim()) };
    });
    log({ width, preview });
    await page.screenshot({ path: join(SHOTS, `v2_mount_preview_${width}.png`) });
    if (width === 1440) {
      if (!(await page.locator("#annotate-flyout[open]").count())) {
        await page.waitForSelector("#pane-handle:visible", { timeout: 15000 });
        await page.locator("#pane-handle").click({ noWaitAfter: true });
      }
      await page.waitForSelector("#annotate-flyout[open]", { timeout: 15000 });
      let view = [];
      for (let i = 0; i < 240; i++) {
        try { view = await run(page, ["scene-view"]); } catch { view = []; }
        if (Array.isArray(view) && view.some((r) => r.part === MOUNT_MESH)) break;
        await page.waitForTimeout(500);
      }
      log({ sceneParts: (view || []).length, mountIn3d: (view || []).filter((r) => r.part === MOUNT_MESH)
        .map((r) => ({ visible: r.visible, sha: String(r.sha256).slice(0, 12) })),
      });
      await page.waitForTimeout(3000);
      log({ rawIdHitsWith3d: await rawIdHits(page) });
      await page.screenshot({ path: join(SHOTS, "v2_3d_pane_1440.png") });
    }
    await page.close();
  }
} finally {
  await browser.close();
  server.close();
}
