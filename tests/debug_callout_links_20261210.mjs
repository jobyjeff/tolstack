// Hand-run exploratory click-around for handoff a_slice_of_the_model_reads_its_
// values_from_the_parsed_drawing (2026-12-10). NOT a tier -- pytest never
// collects it. The end-stop model at 2560x1440, served from this tree's apps/
// over a data root built from this tree (the main checkout's projections are
// master's until the merge rebuilds them): the hub study's grid and its link
// words, a linked row's preview and crop, a hand-read row beside it, the
// end-stop study's header, and the model's link panel. A "--name after_export"
// run reads a root whose topologies were built against a copy of
// drawing-checker's index with one hub callout re-exported (deliverable 6).
//
//   node tests/debug_callout_links_20261210.mjs --repo <root holding data/>
//        [--name before] [--shots <dir>]
import { createServer } from "node:http";
import { readFileSync, existsSync, mkdirSync } from "node:fs";
import { join, extname, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { takeTheBrowserSlot, launchBrowser, loadPlaywright } from "../scripts/browser_runner.mjs";

takeTheBrowserSlot();

const HERE = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const argv = process.argv.slice(2);
const flag = (name) => { const i = argv.indexOf(name); return i === -1 ? null : argv[i + 1]; };
const NAME = flag("--name") || "linked";
const DATA_REPO = resolve(flag("--repo") || "C:/workspace/tolstack");
const SHOTS = resolve(HERE, flag("--shots") ||
  "docs/sessions/lessons/shots/a_slice_of_the_model_reads_its_values_from_the_parsed_drawing");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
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
const context = await browser.newContext({ viewport: { width: 2560, height: 1440 } });
const page = await context.newPage();
const errors = [];
page.on("pageerror", (e) => errors.push("pageerror: " + e.message.slice(0, 200)));

const shot = async (name, sel) => {
  await page.waitForTimeout(900);
  const file = join(SHOTS, `${NAME}_${name}.png`);
  if (sel) await page.locator(sel).first().screenshot({ path: file });
  else await page.screenshot({ path: file });
  console.log(JSON.stringify({ shot: `${NAME}_${name}.png` }));
};
const open = async (query) => {
  await page.goto(`${url}/apps/viewer/topology.html?${query}`, { waitUntil: "load" });
  await page.waitForSelector("#topogrid tr.tvrow", { timeout: 30000 });
  await page.waitForTimeout(1500);
};
const words = (sel) => page.evaluate((s) =>
  Array.from(document.querySelectorAll(s)).map((n) => n.textContent.trim()), sel);

// 1. The hub study: every row linked, the counts line, the totals.
await open("topology=vpa_end_stop_v2&study=vpa_end_stop_v2_blade_bores_to_tan_link_mount_face");
console.log(JSON.stringify({ rowWords: await words("#topogrid .tvlink"),
  counts: await words(".tvsum__links"),
  foot: await words("#topogrid tfoot tr") }));
await shot("hub_study_page");
await shot("hub_study_grid", "#topogrid");
// 2. A linked row selected: its word, its line, its crop.
await open("topology=vpa_end_stop_v2&study=vpa_end_stop_v2_blade_bores_to_tan_link_mount_face" +
  "&edge=hub_tan_link_mount_seat_to_top_deck");
console.log(JSON.stringify({ previewLink: await words(".detail__link"),
  previewChips: await words(".detail__chips .tvlink") }));
await shot("linked_row_selected");
// 3. The whole walk: a hand-read row and the model's link panel, opened.
await open("topology=vpa_end_stop_v2&edge=pitch_plate_tan_link_flanged_bushing_radius");
console.log(JSON.stringify({ handPreview: await words(".detail__chips .tvlink") }));
await shot("hand_row_selected");
const panel = page.locator("section.tvlinks summary").first();
if (await panel.count()) {
  await panel.click();
  console.log(JSON.stringify({ panel: await words(".tvlinks__item") }));
  await shot("link_panel", "section.tvlinks");
} else {
  console.log(JSON.stringify({ panel: "none -- nothing to look at" }));
}
// 4. The end-stop study's header.
await page.goto(`${url}/apps/viewer/topology.html?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops`, { waitUntil: "load" });
await page.waitForSelector(".kmhead__title", { timeout: 30000 });
await page.waitForTimeout(1500);
console.log(JSON.stringify({ kinematicCounts: await words(".tvsum__links") }));
await shot("end_stop_study");
console.log(JSON.stringify({ errors }));
await browser.close();
server.close();
