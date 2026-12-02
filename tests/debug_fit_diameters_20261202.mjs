// Hand-run inspection probe for handoff every_fit_in_the_end_stop_study_cites_
// its_two_diameters (2026-12-02). NOT a tier -- pytest never collects it.
//
//   node tests/debug_fit_diameters_20261202.mjs [--repo C:/workspace/tolstack] [--shots <dir>]
//
// Serves THIS tree's apps/ with data/ from the main checkout. On the v2 model's
// grid: the two rows this handoff cited or re-cropped, each selected so its
// Preview shows the crop, and one fit row whose ends now carry their diameters.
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
  "every_fit_in_the_end_stop_study_cites_its_two_diameters");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const ROWS = [
  ["pitch_link_lower_inner_race_width", "01_lower_race_width"],
  ["tan_link_mount_sealed_bushing_flange_thickness", "02_sealed_bushing_flange"],
  ["pitch_link_bolt_in_flanged_bushing", "03_bolt_in_flanged_bushing_fit"],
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
  const counts = await page.evaluate(() => {
    const rows = Array.from(document.querySelectorAll("#topogrid tr.tvrow"));
    return { rows: rows.length, text: (document.querySelector("#topogrid") || {}).innerText?.slice(0, 200) };
  });
  log({ counts });
  for (const [id, shot] of ROWS) {
    const cell = page.locator(`#topogrid tr.tvrow[data-id="${id}"] td`).last();
    if (!(await cell.count())) { log({ select: id, row: false }); continue; }
    await cell.scrollIntoViewIfNeeded();
    await cell.click({ noWaitAfter: true });
    await page.waitForTimeout(1500);
    const detail = await page.evaluate(() => {
      const d = document.querySelector("#detail");
      const img = d && d.querySelector("img");
      return { text: d ? d.innerText.replace(/\s+/g, " ").trim().slice(0, 700) : null,
               img: img ? img.getAttribute("src") : null };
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
