// Hand-run inspection probe for handoff v2_cites_the_sheets_already_read
// (2026-12-01). NOT a tier -- pytest never collects it.
//
//   node tests/debug_v2_sheets_in_hand_20261201.mjs [--repo C:/workspace/tolstack] [--shots <dir>]
//
// Serves THIS tree's apps/ with data/ from the main checkout. At two widths,
// the v2 model grid: the text of every row the handoff read (valued or open),
// a shot of the grid at each part's rows, and the Preview opened on one valued
// row per sheet and on two rows left open.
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
const SHOTS = resolve(HERE, flag("--shots") || "docs/sessions/lessons/shots/v2_cites_the_sheets_already_read");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const VALUED = ["piston_body_id_datum_to_od", "piston_body_id_datum_to_flange",
  "piston_body_head_boss_to_fasteners", "gas_spring_mount_boss_to_seat",
  "gas_spring_mount_seat_to_bushing_bore", "tan_link_mount_height", "tan_link_mount_pilot_to_bore",
  "tan_link_mount_gas_spring_pilot_to_pilot", "pitch_link_race_bores",
  "pitch_link_straight_bushing_wall", "tan_link_straight_bushing_wall",
  "blade_root_bearing_to_pitch_arm_shoulder", "blade_root_bearing_to_pitch_arm_boss",
  "blade_root_boss_to_clocking", "hub_spindle_to_tan_link_mount_face",
  "tan_link_mount_sealed_bushing_wall", "tan_link_mount_sealed_bushing_flange_thickness"];
// piston_body_id_datum_to_head_seat left v2 on 2026-12-09 (the_piston_body_is_held_in_the_end_stop_model)
const OPEN = ["piston_body_id_datum_to_fasteners",
  "piston_body_id_datum_to_head_boss", "gas_spring_mount_boss_to_fasteners",
  "gas_spring_mount_cover_boss_to_flange", "gas_spring_mount_cover_boss_to_fasteners",
  "piston_head_upper_pilot_to_step_face", "piston_head_upper_fasteners_to_step_face",
  "piston_cover_pilot_to_end_stop", "piston_cover_fasteners_to_end_stop",
  "piston_head_lower_pilot_to_feather_stop", "tan_link_mount_fasteners_to_bore",
  "tan_link_mount_gas_spring_fasteners_to_fasteners", "tan_link_mount_bore_to_sealed_bushing_seat",
  "pitch_link_straight_bushing_bore_to_end", "tan_link_straight_bushing_bore_to_end",
  "hub_boss_to_tan_link_mount_fasteners", "hub_blade_axis_offset",
  "tan_link_mount_sealed_bushing_bore_to_flange"];
// One valued row per sheet, and two open rows.
const CROPS = ["piston_body_id_datum_to_od", "gas_spring_mount_seat_to_bushing_bore",
  "tan_link_mount_height", "pitch_link_race_bores", "pitch_link_straight_bushing_wall",
  "blade_root_boss_to_clocking", "blade_root_bearing_to_pitch_arm_boss",
  "hub_spindle_to_tan_link_mount_face", "tan_link_mount_sealed_bushing_flange_thickness",
  "piston_body_id_datum_to_fasteners", "hub_blade_axis_offset"];
const GROUP_SHOTS = ["piston_body_id_datum_to_od", "gas_spring_mount_boss_to_seat",
  "tan_link_mount_height", "blade_root_boss_to_clocking", "hub_spindle_to_tan_link_mount_face"];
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

const rows = (page, ids) => page.evaluate((want) =>
  Array.from(document.querySelectorAll("#topogrid tr.tvrow"))
    .filter((r) => want.includes(r.getAttribute("data-id") || ""))
    .map((r) => ({ id: r.getAttribute("data-id"), text: r.innerText.replace(/\s+/g, " ").trim().slice(0, 220),
      crop: !!r.querySelector("button.crop-trigger--resolved") })), ids);

async function openRow(page, id, shot) {
  const cell = page.locator(`#topogrid tr.tvrow[data-id="${id}"] td`).last();
  if (!(await cell.count())) { log({ row: id, present: false }); return; }
  await cell.scrollIntoViewIfNeeded();
  await cell.click({ noWaitAfter: true });
  await page.mouse.move(2, 2);
  await page.waitForTimeout(1500);
  const box = await page.evaluate(() => {
    const d = document.querySelector("#detail");
    const b = document.querySelector(".detail__crop");
    const img = b && b.querySelector("img");
    return { crop: b ? b.className : null, img: img ? [img.naturalWidth, img.naturalHeight] : null,
      text: d ? d.innerText.replace(/\s+/g, " ").trim().slice(0, 400) : null };
  });
  log({ row: id, box });
  const b = page.locator(".detail__crop").first();
  if (await b.count()) { await b.scrollIntoViewIfNeeded(); await page.waitForTimeout(400); }
  await page.screenshot({ path: join(SHOTS, shot) });
}

try {
  for (const width of [1536, 3840]) {
    const page = await browser.newPage({ viewport: { width, height: 1300 } });
    page.on("pageerror", (e) => console.log("PAGEERR", e.message.slice(0, 300)));
    page.on("response", (r) => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url().slice(0, 160)); });
    await page.goto(`${url}/apps/viewer/topology.html?topology=${V2}&view=both`, { waitUntil: "load" });
    await page.waitForSelector("tr.tvrow", { timeout: 30000 });
    await settle(page);
    const v = await rows(page, VALUED), o = await rows(page, OPEN);
    log({ width, valued: v, open: o, valuedSeen: v.length, openSeen: o.length,
      valuedWithCrop: v.filter((r) => r.crop).length });
    for (const id of GROUP_SHOTS) {
      const cell = page.locator(`#topogrid tr.tvrow[data-id="${id}"] td`).first();
      if (!(await cell.count())) continue;
      await cell.scrollIntoViewIfNeeded();
      await page.mouse.move(2, 2);
      await page.waitForTimeout(300);
      await page.screenshot({ path: join(SHOTS, `grid_${width}_${id}.png`) });
    }
    for (const id of CROPS) await openRow(page, id, `row_${width}_${id}.png`);
    await page.close();
  }
} finally {
  await browser.close();
  server.close();
}
