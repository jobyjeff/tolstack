// Hand-run inspection probe for handoff the_december_2_rulings_are_entered
// (2026-12-02). NOT a tier -- pytest never collects it.
//
//   node tests/debug_december_2_rulings_20261202.mjs [--repo <root holding data/>] [--shots <dir>]
//
// Serves THIS tree's apps/ with data/ from --repo (a scratch data root built
// from this branch; the shared projection is not rebuilt by a tactical
// session). On the v2 model's grid: the rows Jeff's rulings changed, the grid
// scrolled to them, and one ruled row selected so its Preview shows the ruling.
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
const SHOTS = resolve(HERE, flag("--shots") || "docs/sessions/lessons/shots/the_december_2_rulings_are_entered");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const ROWS = [
  ["pitch_link_lower_ball_joint", "02_ruled_ball_joint"],
  ["blade_root_boss_to_inboard_bearing_race", "03_inboard_race_from_the_fillet"],
  ["gas_spring_mount_ring_groove_spacing", "04_ring_spacing_under_note_12"],
];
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
const log = (o) => console.log(JSON.stringify(o));

async function settle(page, ms = 900) {
  await page.waitForFunction(() => !window.ViewerApp.lastTopoRender ||
    !window.ViewerApp.lastTopoRender.tweening, null, { timeout: 30000 });
  await page.waitForTimeout(ms);
}

try {
  const page = await browser.newPage({ viewport: { width: 1536, height: 1300 } });
  page.on("pageerror", (e) => console.log("PAGEERR", e.message.slice(0, 300)));
  page.on("response", (r) => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url().slice(0, 160)); });
  await page.goto(`${url}/apps/viewer/topology.html?topology=${V2}&view=both`, { waitUntil: "load" });
  await page.waitForSelector("tr.tvrow", { timeout: 30000 });
  await settle(page);
  const grid = await page.evaluate(() => {
    const rows = Array.from(document.querySelectorAll("#topogrid tr.tvrow"));
    const ruled = rows.filter((r) => /ruled/.test(r.innerText));
    return { rows: rows.length, ruled: ruled.map((r) => r.getAttribute("data-id")) };
  });
  log({ grid });
  const first = page.locator('#topogrid tr.tvrow[data-id="pitch_link_lower_outer_race_od_to_centre"]');
  if (await first.count()) {
    await first.scrollIntoViewIfNeeded();
    await page.waitForTimeout(500);
  }
  await page.screenshot({ path: join(SHOTS, "01_grid_rows_the_rulings_changed.png") });
  for (const [id, shot] of ROWS) {
    const cell = page.locator(`#topogrid tr.tvrow[data-id="${id}"] td`).last();
    if (!(await cell.count())) { log({ select: id, row: false }); continue; }
    await cell.scrollIntoViewIfNeeded();
    await cell.click({ noWaitAfter: true });
    await page.waitForTimeout(1500);
    const detail = await page.evaluate(() => {
      const d = document.querySelector("#detail");
      return { text: d ? d.innerText.replace(/\s+/g, " ").trim().slice(0, 700) : null };
    });
    log({ select: id, detail });
    const d = page.locator("#detail").first();
    if (await d.count()) { await d.scrollIntoViewIfNeeded(); await page.waitForTimeout(400); }
    await page.screenshot({ path: join(SHOTS, `${shot}.png`) });
  }
  await page.close();
} finally {
  await browser.close();
  server.close();
}
