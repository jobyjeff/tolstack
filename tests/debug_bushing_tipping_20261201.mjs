// Hand-run inspection probe for handoff the_bushing_tipping_term_cites_the_
// slydring_catalog_and_the_two_sheets (2026-12-01). NOT a tier -- pytest never
// collects it.
//
//   node tests/debug_bushing_tipping_20261201.mjs [--repo C:/workspace/tolstack] [--shots <dir>]
//
// Serves THIS tree's apps/ with data/ from the main checkout. At two widths:
// the v2 blade-pitch study's grid with the slide-tilt row, selected, its
// Preview open; and the v2 model's grid with the slide edge's row and its note.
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
  "the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const STUDY = "vpa_end_stop_v2_blade_pitch_at_the_stops";
const ROW = "pitch_plate_slide_bushings_to_piston_body";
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

async function open(width, query) {
  const page = await browser.newPage({ viewport: { width, height: 1300 } });
  page.on("pageerror", (e) => console.log("PAGEERR", e.message.slice(0, 300)));
  page.on("response", (r) => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url().slice(0, 160)); });
  await page.goto(`${url}/apps/viewer/topology.html?${query}`, { waitUntil: "load" });
  await page.waitForSelector("tr.tvrow", { timeout: 30000 });
  await settle(page);
  return page;
}

const rowText = (page, id) => page.evaluate((want) => {
  const r = document.querySelector(`#topogrid tr.tvrow[data-id="${want}"]`);
  return r ? r.innerText.replace(/\s+/g, " ").trim().slice(0, 400) : null;
}, id);

async function selectRow(page, id, shot) {
  const cell = page.locator(`#topogrid tr.tvrow[data-id="${id}"] td`).last();
  if (!(await cell.count())) { log({ select: id, row: false }); return; }
  await cell.scrollIntoViewIfNeeded();
  await page.screenshot({ path: join(SHOTS, shot.replace(".png", "_row.png")) });
  await cell.click({ noWaitAfter: true });
  await page.waitForTimeout(1500);
  const detail = await page.evaluate(() => {
    const d = document.querySelector("#detail");
    return d ? d.innerText.replace(/\s+/g, " ").trim().slice(0, 900) : null;
  });
  log({ select: id, detail });
  const d = page.locator("#detail").first();
  if (await d.count()) { await d.scrollIntoViewIfNeeded(); await page.waitForTimeout(400); }
  await page.screenshot({ path: join(SHOTS, shot) });
}

try {
  for (const width of [1536, 3840]) {
    const study = await open(width, `kinematic=${STUDY}`);
    log({ width, studyRow: await rowText(study, ROW) });
    await study.screenshot({ path: join(SHOTS, `study_${width}_top.png`) });
    await selectRow(study, ROW, `study_${width}_slide_row_selected.png`);
    // The other stop, where the page offers one.
    const stops = await study.evaluate(() => Array.from(document.querySelectorAll("button, [role=tab], option"))
      .map((b) => (b.innerText || b.textContent || "").trim()).filter((t) => /72|stop/i.test(t)).slice(0, 12));
    log({ width, stopControls: stops });
    const feather = study.getByRole("button", { name: /\+?72/ }).first();
    if (await feather.count()) {
      await feather.click({ noWaitAfter: true }).catch(() => {});
      await settle(study, 1200);
      log({ width, studyRowAtPlus72: await rowText(study, ROW) });
      await selectRow(study, ROW, `study_${width}_plus72_slide_row_selected.png`);
    }
    await study.close();

    const model = await open(width, `topology=${V2}&view=both`);
    log({ width, modelRow: await rowText(model, ROW) });
    await selectRow(model, ROW, `model_${width}_slide_edge_selected.png`);
    await model.close();
  }
} finally {
  await browser.close();
  server.close();
}
