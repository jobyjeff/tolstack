// Debug script (handoff a_no_frame_row_says_why_it_has_no_frame, 2026-12-14): serves THIS
// tree's apps/ with data/ from a scratch root, opens the v2 blade-pitch study at 1900 x 1150,
// prints the header's open count and each of the four rows' state line (its Preview), and
// shoots the page, each row's Preview and the one-page sheet. NOT a tier -- pytest never
// collects it.
//
//   node tests/debug_no_frame_reasons_20261214.mjs <data-root> [out-dir]
import { createServer } from "node:http";
import { mkdir, readFile } from "node:fs/promises";
import { dirname, extname, join, normalize, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { takeTheBrowserSlot, launchBrowser, loadPlaywright } from "../scripts/browser_runner.mjs";

takeTheBrowserSlot();
process.env.PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD = "1";
const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = normalize(join(HERE, ".."));
const DATA = normalize(process.argv[2]);
const OUT = normalize(process.argv[3] || join(REPO, "docs", "sessions", "lessons", "shots",
  "a_no_frame_row_says_why_it_has_no_frame"));
const STUDY = "vpa_end_stop_v2_blade_pitch_at_the_stops";
const ROWS = ["blade_root_boss_to_inboard_bearing_race",
  "blade_inboard_bearing_outer_race_od_to_raceway", "pitch_arm_bolt_shank_race_to_far_tab",
  "hub_main_bearing_bore_to_tan_link_mount_fasteners"];
const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript",
  ".css": "text/css", ".json": "application/json", ".png": "image/png", ".svg": "image/svg+xml",
  ".bin": "application/octet-stream" };

const server = await new Promise((done) => {
  const s = createServer(async (req, res) => {
    try {
      const rel = normalize(decodeURIComponent((req.url || "/").split("?")[0])).replace(/^[/\\]+/, "");
      const base = rel.split(sep)[0] === "data" ? DATA : REPO;
      const full = join(base, rel);
      if (!full.startsWith(base + sep)) { res.writeHead(403).end(); return; }
      const body = await readFile(full);
      res.writeHead(200, { "content-type": MIME[extname(full)] || "application/octet-stream" });
      res.end(body);
    } catch { res.writeHead(404).end(); }
  });
  s.listen(0, "127.0.0.1", () => done(s));
});
const base = `http://127.0.0.1:${server.address().port}/apps/viewer/index.html`;
await mkdir(OUT, { recursive: true });
const { chromium } = await loadPlaywright();
const browser = await launchBrowser(chromium, { channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1900, height: 1150 } });
await page.goto(`${base}?kinematic=${STUDY}`);
await page.waitForSelector("tr[data-id]", { timeout: 30000 });
await page.waitForTimeout(1500);
console.log("header:", await page.evaluate(() =>
  Array.from(document.querySelectorAll("*")).filter((e) => !e.children.length &&
    /\d+ open: /.test(e.textContent)).map((e) => e.textContent.trim()).slice(0, 3)));
await page.screenshot({ path: join(OUT, "page.png") });
// open every collapsed sub-stack the four rows might sit under
for (let pass = 0; pass < 3; pass++) {
  const closed = page.locator("#topogrid tr.tvrow--substack[aria-expanded='false'] td.tvcell--name");
  const n = await closed.count();
  console.log("closed sub-stacks:", n);
  for (let i = 0; i < n; i++) await closed.first().click({ noWaitAfter: true }).catch(() => {});
  await page.waitForTimeout(300);
}
for (const id of ROWS) {
  console.log(id, await page.locator(`#topogrid tr.tvrow[data-id="${id}"]`).count(), await page.locator(`#topogrid tr.tvrow[data-id="${id}"]`).first().isVisible().catch(() => "n/a")); await page.locator(`#topogrid tr.tvrow[data-id="${id}"] td.tvcell--name`).first().click({ noWaitAfter: true });
  await page.waitForSelector(".kmcomposed__state", { timeout: 10000 });
  await page.waitForTimeout(500);
  console.log(id, "->", await page.evaluate(() =>
    document.querySelector(".kmcomposed__state").textContent.trim()));
  await page.screenshot({ path: join(OUT, `preview_${id}.png`) });
}
await page.goto(`${base}?kinematic=${STUDY}&sheet=1`);
await page.waitForTimeout(3000);
console.log("sheet:", await page.evaluate(() => Array.from(document.querySelectorAll("*"))
  .filter((e) => !e.children.length && /(waits?|wait) on/.test(e.textContent))
  .map((e) => e.textContent.trim())));
await page.screenshot({ path: join(OUT, "sheet.png"), fullPage: true });
await browser.close();
server.close();
