// A BIND list's pictures, taken from the views the app opens (handoff
// a_suggestion_opens_on_its_own_view, 2026-12-09). A BIND list
// (docs/sessions/lessons/BIND_<date>_<slug>.md) asks Jeff to open each of its
// links and tick a feature; its pictures were drawn off the mesh by a
// session's own tool, so a picture and the page could show the feature two
// ways. This opens every link of the list in the viewer, opens the feature's
// form with Snap to the suggested view on -- the pane then goes to the view a
// reader opening that link gets (the feature's saved one, an agent's, or the
// one its faces give) -- and screenshots the 3D pane. The list and the app
// cannot disagree, because the picture IS the app.
//
//   node scripts/bind_list_pictures.mjs --list docs/sessions/lessons/BIND_<...>.md
//        --root <a data root: <root>/data/...> [--out <dir>] [--viewport 1920x1080]
//
// --root is a scratch copy of the data (never served on 8000: this serves its
// own port). --out defaults to the list's shots folder,
// docs/sessions/lessons/shots/<list stem>/. Prints one markdown image line per
// picture, in the list's order, to paste under the list.
//
// Run by hand, never by a tier. Takes the machine's browser slot itself.
import { createServer } from "node:http";
import { mkdir, readFile } from "node:fs/promises";
import { basename, dirname, extname, join, normalize, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { launchBrowser, loadPlaywright, takeTheBrowserSlot } from "./browser_runner.mjs";

takeTheBrowserSlot();

const REPO = normalize(join(dirname(fileURLToPath(import.meta.url)), ".."));
const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript",
  ".css": "text/css", ".json": "application/json", ".png": "image/png", ".svg": "image/svg+xml" };

const argv = process.argv.slice(2);
const flag = (name, fallback) => { const i = argv.indexOf(name); return i === -1 ? fallback : argv[i + 1]; };
const LIST = flag("--list");
const ROOT = flag("--root");
if (!LIST || !ROOT) {
  console.error("usage: node scripts/bind_list_pictures.mjs --list <BIND list .md> --root <data root> [--out <dir>] [--viewport WxH]");
  process.exit(2);
}
const OUT = resolve(flag("--out", join(dirname(resolve(LIST)), "shots", basename(LIST, ".md"))));
const [VW, VH] = flag("--viewport", "1920x1080").split("x").map(Number);

// Every (topology, node) the list links to, once each, in its order.
export function listLinks(markdown) {
  const seen = new Set();
  const out = [];
  for (const m of markdown.matchAll(/topology=([A-Za-z0-9_]+)&node=([A-Za-z0-9_]+)/g)) {
    const key = m[1] + "/" + m[2];
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({ topology: m[1], node: m[2] });
  }
  return out;
}

function serve(root, dataRoot) {
  return new Promise((done) => {
    const server = createServer(async (req, res) => {
      try {
        const rel = normalize(decodeURIComponent((req.url || "/").split("?")[0])).replace(/^[/\\]+/, "");
        const base = rel.split(sep)[0] === "data" ? dataRoot : root;
        const full = join(base, rel);
        if (full !== base && !full.startsWith(base + sep)) { res.writeHead(403).end(); return; }
        const body = await readFile(full);
        res.writeHead(200, { "content-type": MIME[extname(full)] || "application/octet-stream" }).end(body);
      } catch {
        res.writeHead(404).end("not found");
      }
    });
    server.listen(0, "127.0.0.1", () => done(server));
  });
}

const paneFrame = (page) => page.frames().find((f) => f.url().includes("/annotate/"));

async function picture(page, base, link, file) {
  await page.goto(`${base}/apps/viewer/topology.html?topology=${link.topology}&node=${link.node}&pane=1`, { waitUntil: "load" });
  await page.waitForFunction(() => {
    const f = Array.from(document.querySelectorAll("iframe")).find((x) => /annotate/.test(x.src));
    const w = f && f.contentWindow;
    return !!(w && w.__scene && w.AnnotateApp && w.AnnotateApp.exec && w.__scene.listOpenParts().length);
  }, null, { timeout: 180000, polling: 500 });
  await page.waitForTimeout(2000);
  await paneFrame(page).evaluate(async () => {
    await window.AnnotateApp.exec(["view", "snap", "on"]);
    await window.AnnotateApp.exec(["camera", "ease", "0"]);
  });
  // The node's feature: the first row of it the tree can open (a node two
  // parts share is two features; the list's link opens the first).
  let opened = null;
  for (let i = 0; i < 6 && !opened; i++) {
    opened = await page.evaluate((node) => {
      const rows = Array.from(document.querySelectorAll('div.navtree__row[data-nav-kind="feature"]'))
        .filter((r) => (r.getAttribute("data-nav-id") || "").endsWith("@" + node));
      if (!rows.length) return null;
      rows[0].dispatchEvent(new MouseEvent("dblclick", { bubbles: true }));
      return rows[0].getAttribute("data-nav-id");
    }, link.node);
    if (!opened) await page.waitForTimeout(2000);
  }
  if (!opened) return { link, file: null, why: "the tree lists no feature of this node" };
  const ok = await paneFrame(page).waitForFunction(() => !!window.__featureView, null, { timeout: 60000, polling: 300 })
    .then(() => true, () => false);
  if (!ok) return { link, feature: opened, file: null, why: "the form opened on no view (no faces to look at)" };
  await page.waitForTimeout(1500);
  const view = await paneFrame(page).evaluate(() => ({ source: window.__featureView.source, kind: window.__featureView.kind }));
  const pane = await page.evaluateHandle(() =>
    Array.from(document.querySelectorAll("iframe")).find((x) => /annotate/.test(x.src)));
  await pane.asElement().screenshot({ path: file, timeout: 120000 });
  return { link, feature: opened, file, view };
}

async function main() {
  const links = listLinks(await readFile(LIST, "utf8"));
  if (!links.length) { console.error("no topology=...&node=... link in " + LIST); process.exit(2); }
  await mkdir(OUT, { recursive: true });
  const { chromium } = await loadPlaywright();
  const server = await serve(REPO, resolve(ROOT));
  const base = `http://127.0.0.1:${server.address().port}`;
  let browser;
  const rows = [];
  try {
    for (const channel of ["chrome", "msedge"]) {
      try { browser = await launchBrowser(chromium, { channel, headless: true }); break; }
      catch (err) { if (channel === "msedge") throw err; }
    }
    const page = await browser.newPage({ viewport: { width: VW, height: VH } });
    for (const [i, link] of links.entries()) {
      const file = join(OUT, String(i + 1).padStart(2, "0") + "_" + link.node + ".png");
      const row = await picture(page, base, link, file).catch((err) => ({ link, file: null, why: String(err.message || err) }));
      rows.push(row);
      console.error(row.file ? `took ${relative(REPO, row.file)} (${row.feature}, ${row.view.source} ${row.view.kind || ""})`
        : `no picture for ${link.node}: ${row.why}`);
    }
  } finally {
    if (browser) await browser.close().catch(() => {});
    server.close();
  }
  const from = dirname(resolve(LIST));
  for (const row of rows) {
    if (!row.file) continue;
    console.log(`<img src="${relative(from, row.file).split(sep).join("/")}" width="720" alt="${row.feature}, as the app opens it">`);
  }
  process.exitCode = rows.every((r) => r.file) ? 0 : 1;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
