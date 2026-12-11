// Hand-run inspection probe for handoff
// the_display_buttons_act_and_the_active_path_is_one_heavy_line (2026-12-10).
// NOT a tier -- pytest never collects it. It takes the machine's browser slot
// itself.
//
//   node tests/debug_display_buttons_20261210.mjs --repo <root with data/> [--shots <dir>] [--tag before|after]
//
// Serves THIS tree's apps/ with data/ from `--repo`. For each of v2's four
// studies at Jeff's window (1900 x 1150) and at half of it: what the map
// draws lit and dim (every distinct ink strength of an edge, a pin, a box),
// whether the lit edges form one path, and what each toolbar button changes.
import { createServer } from "node:http";
import { readFileSync, writeFileSync, existsSync, mkdirSync } from "node:fs";
import { join, extname, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { takeTheBrowserSlot, launchBrowser, loadPlaywright } from "../scripts/browser_runner.mjs";

takeTheBrowserSlot();

const HERE = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const argv = process.argv.slice(2);
const flag = (name) => { const i = argv.indexOf(name); return i === -1 ? null : argv[i + 1]; };
if (!flag("--repo")) throw new Error("--repo <root with data/> is required");
const DATA_REPO = resolve(flag("--repo"));
const TAG = flag("--tag") || "probe";
const SHOTS = resolve(HERE, flag("--shots") ||
  "docs/sessions/lessons/shots/the_display_buttons_act_and_the_active_path_is_one_heavy_line");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const STUDIES = [
  ["kinematic", "vpa_end_stop_v2_blade_pitch_at_the_stops"],
  ["study", "vpa_end_stop_v2_blade_bores_to_tan_link_mount_face"],
  ["study", "vpa_end_stop_v2_feather_stop_axial_position"],
  ["study", "vpa_end_stop_v2_travel_between_end_stops"],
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
const log = [];
const say = (line) => { console.log(line); log.push(line); };

// What the map draws: every distinct effective strength (the element's own
// stroke opacity times every ancestor's opacity) per kind of mark, the lit
// edges and whether they form one path.
const measure = (page) => page.evaluate(() => {
  const svg = document.querySelector("#topopane svg.tv__map");
  const eff = (el, prop) => {
    let o = parseFloat(getComputedStyle(el)[prop] || "1");
    for (let n = el; n && n !== svg; n = n.parentNode) o *= parseFloat(getComputedStyle(n).opacity || "1");
    return Math.round(o * 100) / 100;
  };
  const shown = (el) => getComputedStyle(el).visibility !== "hidden" && getComputedStyle(el).display !== "none";
  const strengths = (sel, prop) => {
    const out = {};
    svg.querySelectorAll(sel).forEach((el) => {
      if (!shown(el)) { out.hidden = (out.hidden || 0) + 1; return; }
      const k = eff(el, prop) + "@" + getComputedStyle(el).strokeWidth;
      out[k] = (out[k] || 0) + 1;
    });
    return out;
  };
  const edges = [];
  svg.querySelectorAll("g[data-map-kind='interface'], g[data-map-kind='dimension']").forEach((g) => {
    const line = g.querySelector(".map__connectorline, .map__jumperline");
    if (!line) return;
    edges.push({ kind: g.getAttribute("data-map-kind"), id: g.getAttribute("data-map-id"),
      cls: g.getAttribute("class"), op: shown(line) ? eff(line, "strokeOpacity") : 0,
      width: parseFloat(getComputedStyle(line).strokeWidth) });
  });
  return {
    connectors: strengths(".map__connectorline", "strokeOpacity"),
    jumpers: strengths(".map__jumperline", "strokeOpacity"),
    pins: strengths(".map__pindot", "opacity"),
    boxes: strengths(".map__box", "strokeOpacity"),
    names: strengths(".map__partnumber-text", "opacity"),
    edges,
    rows: document.querySelectorAll("#topogrid tbody tr").length,
    toolbar: Array.from(document.querySelectorAll("#toolbar button, #toolbar summary"))
      .map((b) => (b.id || "") + "=" + b.textContent.trim()),
  };
});

const goto = async (page, kind, id) => {
  const search = kind === "kinematic" ? `kinematic=${id}` : `topology=${V2}&${kind}=${id}`;
  await page.goto(`${url}/apps/viewer/topology.html?${search}`, { waitUntil: "load" });
  await page.waitForSelector("#topopane svg.tv__map", { timeout: 30000 });
  await page.waitForTimeout(800);
  await page.mouse.move(2, 2);
};

try {
  for (const [w, h, size] of [[1900, 1150, "full"], [950, 575, "half"]]) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    page.on("pageerror", (e) => say(`PAGEERR ${e.message.slice(0, 300)}`));
    await page.addInitScript(() => {
      try {
        localStorage.setItem("tolstack.viewer.paneView", "both");
        localStorage.removeItem("tolstack.viewer.collapsedAssemblies");
      } catch (e) { /* no storage */ }
    });
    for (const [kind, id] of STUDIES) {
      await goto(page, kind, id);
      const m = await measure(page);
      const short = id.replace(/^vpa_end_stop_v2_/, "");
      await page.screenshot({ path: join(SHOTS, `${TAG}_${short}_${size}.png`) });
      if (size !== "full") {
        await page.locator("#topopane").screenshot({ path: join(SHOTS, `${TAG}_${short}_${size}_map.png`) });
        continue;
      }
      say(`\n== ${short} (${kind})`);
      say(`toolbar: ${m.toolbar.join(" | ")}`);
      say(`connectors ${JSON.stringify(m.connectors)}`);
      say(`jumpers ${JSON.stringify(m.jumpers)}`);
      say(`pins ${JSON.stringify(m.pins)} boxes ${JSON.stringify(m.boxes)} names ${JSON.stringify(m.names)}`);
      say(`grid rows ${m.rows}`);
      const heavy = m.edges.filter((e) => e.op >= 0.99);
      say(`full-strength edges (${heavy.length}): ${heavy.map((e) => e.kind[0] + ":" + e.id + "@" + e.width).join(", ")}`);
      const lit = await page.evaluate(() => {
        const VA = window.ViewerApp;
        const reg = VA.lastMapLight;
        return Object.keys(reg.byKey).filter((k) => reg.byKey[k].some((e) => / map__lit/.test(e.base)));
      });
      say(`route keys lit (${lit.length}): ${lit.filter((k) => !/^(body|part):/.test(k)).join(", ")}`);
      // Toolbar: Unused and Collapse assemblies.
      const unused = page.locator("#unlit-style-toggle");
      if (await unused.count()) {
        const before = await measure(page);
        await unused.click();
        await page.waitForTimeout(500);
        await page.mouse.move(2, 2);
        const after = await measure(page);
        say(`Unused click: label "${(await unused.textContent())}", connectors ${JSON.stringify(after.connectors)} (was ${JSON.stringify(before.connectors)}), rows ${before.rows}->${after.rows}`);
        await page.screenshot({ path: join(SHOTS, `${TAG}_${short}_unused_hidden.png`) });
        await unused.click();
        await page.waitForTimeout(300);
      }
      const coll = page.locator("#assemblies-collapse");
      if (await coll.count()) {
        const before = await measure(page);
        await coll.click();
        await page.waitForTimeout(500);
        const after = await measure(page);
        say(`Collapse click: rows ${before.rows}->${after.rows}`);
        const exp = page.locator("#assemblies-expand");
        if (await exp.count()) {
          await exp.click();
          await page.waitForTimeout(500);
          say(`Expand click: rows ->${(await measure(page)).rows}`);
        }
      }
    }
    await page.close();
  }
} finally {
  writeFileSync(join(SHOTS, `${TAG}_log.txt`), log.join("\n") + "\n");
  await browser.close();
  server.close();
}
