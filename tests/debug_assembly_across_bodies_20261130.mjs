// Hand-run inspection probe for handoff
// an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d
// (2026-11-30). NOT a tier -- pytest never collects it. It takes the
// machine's browser slot itself, and writes nothing but its shots: the pane
// reads over HTTP (drawing-checker's mounts), with no folder grant.
//
//   node tests/debug_assembly_across_bodies_20261130.mjs [--repo <root with data/>] [--shots <dir>]
//
// At two window widths, on v2's page: the grid with Bodies outermost, the
// links open and then both folded (the "across N bodies" mark); the grid with
// Assemblies outermost, at the two bearing runs of two or more rows (the
// name on the run's last row); then the 3D pane, the whole model at rest, the
// model framed on the pitch link, and the pitch link isolated by its id --
// each with the meshes drawn and the pitch link's faces counted.
import { createServer } from "node:http";
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync, statSync } from "node:fs";
import { join, extname, resolve, dirname, normalize, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { takeTheBrowserSlot, launchBrowser, loadPlaywright } from "../scripts/browser_runner.mjs";

takeTheBrowserSlot();

const HERE = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const argv = process.argv.slice(2);
const flag = (name) => { const i = argv.indexOf(name); return i === -1 ? null : argv[i + 1]; };
const DATA_REPO = resolve(flag("--repo") || "C:/workspace/tolstack");
const SHOTS = resolve(HERE, flag("--shots") ||
  "docs/sessions/lessons/shots/an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d");
if (!existsSync(SHOTS)) mkdirSync(SHOTS, { recursive: true });
const V2 = "vpa_end_stop_v2";
const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript",
  ".css": "text/css", ".json": "application/json", ".png": "image/png", ".svg": "image/svg+xml" };
const MOUNTS = [
  ["/tolstack/viewer/", join(HERE, "apps", "viewer")],
  ["/tolstack/annotate/", join(HERE, "apps", "annotate")],
  ["/tolstack/data/meshes/", join(DATA_REPO, "data", "meshes")],
  ["/tolstack/data/", join(DATA_REPO, "data", "projections", "viewer")],
];
const server = await new Promise((ok) => {
  const s = createServer((req, res) => {
    try {
      const path = decodeURIComponent((req.url || "/").split("?")[0]);
      const mount = MOUNTS.find(([prefix]) => path.startsWith(prefix));
      if (!mount) throw new Error("no mount");
      const full = join(mount[1], normalize(path.slice(mount[0].length)));
      if (!full.startsWith(mount[1] + sep)) throw new Error("outside");
      const body = readFileSync(statSync(full).isDirectory() ? join(full, "index.html") : full);
      res.writeHead(200, { "content-type": MIME[extname(full)] || "application/octet-stream" }).end(body);
    } catch {
      res.writeHead(404).end("not found");
    }
  });
  s.listen(0, "127.0.0.1", () => ok(s));
});
const url = `http://127.0.0.1:${server.address().port}`;
const lines = [];
const say = (line) => { console.log(line); lines.push(line); };

// Faces per mesh, off the store's manifests: what "each surface once" counts.
const faces = {};
const meshesDir = join(DATA_REPO, "data", "meshes");
for (const name of readdirSync(meshesDir)) {
  const m = join(meshesDir, name, "manifest.json");
  if (existsSync(m)) faces[name] = JSON.parse(readFileSync(m, "utf8")).n_faces;
}

const { chromium } = await loadPlaywright();
const browser = await launchBrowser(chromium, { channel: "chrome" });

// The Groups popover's boxes, ticked as asked; the one ticked last is the
// grid's outermost bracket.
const groups = async (page, order) => {
  if ((await page.locator("#group-kinds").getAttribute("open")) === null) {
    await page.locator("#group-kinds-toggle").click();
  }
  for (const [kind, on] of order) {
    const box = page.locator(`#group-kinds input[data-kind="${kind}"]`);
    if ((await box.isChecked()) !== on) await box.click();
    await page.waitForTimeout(300);
  }
  await page.locator("#group-kinds-toggle").click();
  await page.mouse.move(2, 2);
  await page.waitForTimeout(400);
};

try {
  for (const [tag, width, height] of [["1920", 1920, 1080], ["1280", 1280, 800]]) {
    const page = await browser.newPage({ viewport: { width, height } });
    page.on("pageerror", (e) => say(`PAGEERR ${e.message.slice(0, 300)}`));
    await page.addInitScript(() => {
      try {
        localStorage.setItem("tolstack.viewer.paneView", "both");
        localStorage.removeItem("tolstack.viewer.groupKinds");
      } catch (e) { /* no storage */ }
    });
    await page.goto(`${url}/tolstack/viewer/topology.html?topology=${V2}`, { waitUntil: "load" });
    await page.waitForSelector("#topogrid tr.tvrow", { timeout: 30000 });
    await page.waitForTimeout(800);
    const grid = page.locator("#topogrid");

    // --- Bodies outermost: links open, then folded ---------------------------
    await groups(page, [["assemblies", false], ["bodies", false], ["bodies", true]]);
    const carets = async () => page.evaluate(() => Array.from(document.querySelectorAll(
      "#topogrid button.tvasm__caret")).map((b) => b.getAttribute("data-assembly-fold")));
    say(`${tag} bodies outermost: folds offered ${JSON.stringify(await carets())}`);
    const scrollTo = (sel) => page.evaluate((sel) => {
      const n = document.querySelector(sel);
      if (n) n.scrollIntoView({ block: "center" });
      return !!n;
    }, sel);
    await scrollTo('#topogrid button.tvasm__caret[data-assembly-fold="pitch_link"]');
    await page.waitForTimeout(300);
    await grid.screenshot({ path: join(SHOTS, `grid_bodies_links_open_${tag}.png`) });
    for (const id of ["pitch_link", "tan_link_212956_005"]) {
      const caret = page.locator(`#topogrid button.tvasm__caret[data-assembly-fold="${id}"]`).first();
      if (await caret.count()) { await caret.click(); await page.waitForTimeout(500); }
    }
    const marks = await page.evaluate(() => Array.from(document.querySelectorAll("#topogrid span.tvrow__across"))
      .map((n) => [n.closest("tr").getAttribute("data-assembly"), n.textContent, n.getAttribute("title")]));
    say(`${tag} bodies outermost, both links folded: marks ${JSON.stringify(marks)}`);
    for (const id of ["tan_link_212956_005", "pitch_link"]) {
      await scrollTo(`#topogrid tr[data-assembly="${id}"]`);
      await page.waitForTimeout(300);
      await grid.screenshot({ path: join(SHOTS, `grid_bodies_${id}_folded_${tag}.png`) });
    }
    for (const id of ["pitch_link", "tan_link_212956_005"]) {
      const caret = page.locator(`#topogrid button.tvasm__caret[data-assembly-fold="${id}"]`).first();
      if (await caret.count()) { await caret.click(); await page.waitForTimeout(500); }
    }

    // --- Assemblies outermost: the bearings' names on their runs' last rows --
    await groups(page, [["bodies", true], ["assemblies", true]]);
    const feet = await page.evaluate(() => Array.from(document.querySelectorAll("#topogrid div.tvbrace__label--foot"))
      .map((n) => [n.textContent, n.getAttribute("data-brace-label"), Math.round(parseFloat(n.style.top))]));
    say(`${tag} assemblies outermost: names on a run's last row ${JSON.stringify(feet)}`);
    for (const [i, f] of feet.entries()) {
      await page.evaluate((top) => {
        const host = document.querySelector("#topogrid");
        const s = [host, ...host.querySelectorAll("*")].find((n) => n.scrollHeight > n.clientHeight + 4 &&
          /(auto|scroll)/.test(getComputedStyle(n).overflowY));
        if (s) s.scrollTop = Math.max(0, top - s.clientHeight / 2);
      }, f[2]);
      await page.waitForTimeout(300);
      await grid.screenshot({ path: join(SHOTS, `grid_assemblies_bearing_name_${i + 1}_${tag}.png`) });
    }
    await groups(page, [["assemblies", false], ["bodies", true]]);

    // --- 3D: the model, framed on the link, and the link alone ---------------
    await page.waitForSelector("#pane-handle:visible", { timeout: 30000 });
    await page.locator("#pane-handle").click();
    await page.waitForSelector("#annotate-flyout[open]", { timeout: 15000 });
    const inPane = (fn, arg) => page.evaluate(({ src, arg }) => {
      const w = document.querySelector("#annotate-flyout iframe")?.contentWindow;
      if (!w || !w.AnnotateApp || !w.__scene) return null;
      return new Function("w", "arg", "return (" + src + ")(w, arg);")(w, arg);
    }, { src: fn.toString(), arg });
    const drawn = async () => {
      let last = null, same = 0, now = null;
      const end = Date.now() + 180000;
      while (Date.now() < end) {
        const read = await inPane((w) => ({ loading: w.__scene._loading.size,
          rows: w.AnnotateApp.exec(["scene-view"]).filter((r) => r.visible)
            .map((r) => [r.sha256, r.part, w.__scene.drawnOccurrenceKeys(r.sha256).length]).sort() }));
        now = read ? JSON.stringify(read.rows) : null;
        same = read && now === last && read.loading === 0 && read.rows.length ? same + 1 : 0;
        last = now;
        if (same >= 3) break;
        await page.waitForTimeout(400);
      }
      return JSON.parse(now || "[]");
    };
    const LINK = ["asm217755_213862_002", "asm217755_213861_002", "asm217755_MS14101_3_815597cb"];
    const report = (what, rows) => {
      const link = rows.filter((r) => LINK.indexOf(r[1]) !== -1);
      say(`${tag} 3D ${what}: ${rows.length} meshes drawn; the pitch link's ${JSON.stringify(link.map((r) => [r[1], r[2]]))}, ` +
        `${link.reduce((n, r) => n + faces[r[0]] * r[2], 0)} faces of the assembly mesh's ` +
        `${faces[Object.keys(faces).find((sha) => sha.startsWith("b221f534"))]}`);
    };
    const pane = page.locator("#annotate-flyout");
    const atRest = await drawn();
    report("the model at rest", atRest);
    await pane.screenshot({ path: join(SHOTS, `3d_model_${tag}.png`) });
    const memberShas = atRest.filter((r) => LINK.slice(1).indexOf(r[1]) !== -1).map((r) => r[0]);
    await inPane((w, shas) => { w.AnnotateApp.exec(["camera", "frame", ...shas]); return true; }, memberShas);
    await page.waitForTimeout(1500);
    await pane.screenshot({ path: join(SHOTS, `3d_model_framed_on_the_pitch_link_${tag}.png`) });
    await inPane((w) => { w.AnnotateApp.exec(["isolate", "pitch_link"]); return true; });
    await page.waitForTimeout(800);
    report("the pitch link isolated", await drawn());
    await page.waitForTimeout(1200);
    await pane.screenshot({ path: join(SHOTS, `3d_pitch_link_alone_${tag}.png`) });
    await page.close();
  }
} finally {
  writeFileSync(join(SHOTS, "probe_log.txt"), lines.join("\n") + "\n", "utf8");
  await browser.close();
  server.close();
}
