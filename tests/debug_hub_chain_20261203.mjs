// Hand-run inspection probe for handoff
// the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount (2026-12-03).
// NOT a tier -- pytest never collects it.
//
//   node tests/debug_hub_chain_20261203.mjs [--repo <root holding data/>] [--shots <dir>] [--only <node>]
//
// Serves THIS tree's apps/ with data/ from --repo (a scratch data root built
// from this branch; the shared projection is not rebuilt by a tactical
// session). Shoots the v2 map, then opens each new surface's link with the 3D
// pane open and shoots what the pane shows: the form, its proposal, the faces lit.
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
  "docs/sessions/lessons/shots/the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount");
const ONLY = flag("--only");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
// [node, shot name]: the hub's two bores, the bearing parts' faces, the blade
// root's two seats, and the two medium proposals on Jeff's list.
const NODES = [
  ["hub_blade1_outboard_bearing_bore", "10_hub_outboard_bore"],
  ["hub_blade1_inboard_bearing_bore", "11_hub_inboard_bore"],
  ["blade_outboard_bearing_bore", "12_outboard_bearing_inner_ring"],
  ["blade_inboard_bearing_outer_race_od", "13_inboard_outer_race"],
  ["blade_root_outboard_bearing_seat", "14_blade_outboard_seat"],
  ["blade_root_inboard_bearing_race", "15_blade_inboard_race"],
  ["blade_root_pitch_arm_clocking_holes", "16_blade_clocking_holes"],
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

try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 1200 } });
  page.on("pageerror", (e) => console.log("PAGEERR", e.message.slice(0, 300)));
  page.on("response", (r) => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url().slice(0, 160)); });
  if (!ONLY) {
    await page.goto(`${url}/apps/viewer/topology.html?topology=${V2}`, { waitUntil: "load" });
    await page.waitForTimeout(6000);
    const boxes = await page.evaluate(() => Array.from(document.querySelectorAll("svg [data-part], svg [data-id]"))
      .map((e) => e.getAttribute("data-part") || e.getAttribute("data-id"))
      .filter((id) => /bearing|hub|blade_root/.test(id || "")).slice(0, 40));
    log({ map: boxes });
    await page.screenshot({ path: join(SHOTS, "01_map.png") });
  }
  for (const [node, shot] of NODES) {
    if (ONLY && ONLY !== node) continue;
    await page.goto(`${url}/apps/viewer/topology.html?topology=${V2}&node=${node}&pane=1`, { waitUntil: "load" });
    // the pane loads the part's mesh; the hub assembly is 360k triangles
    await page.waitForTimeout(25000);
    const frame = page.frames().find((f) => /annotate/.test(f.url()));
    let pane = null;
    if (frame) {
      pane = await frame.evaluate(() => {
        const scene = window.__scene;
        const marks = scene && scene._marks ? scene._marks.map((m) => [m.sha256.slice(0, 8), m.faceId, m.role]) : null;
        const open = scene && scene.listOpenParts ? scene.listOpenParts().map((s) => s.slice(0, 8)) : null;
        const text = (document.body.innerText || "").replace(/\s+/g, " ").slice(0, 600);
        return { marks, open, text };
      }).catch((e) => ({ error: String(e).slice(0, 200) }));
    }
    log({ node, pane });
    await page.screenshot({ path: join(SHOTS, `${shot}.png`) });
  }
  await page.close();
} finally {
  await browser.close();
  server.close();
}
