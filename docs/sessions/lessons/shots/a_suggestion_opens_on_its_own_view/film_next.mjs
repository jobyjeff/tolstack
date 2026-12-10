// Filmstrip scenario (handoff a_suggestion_opens_on_its_own_view): Next, from
// one bound feature's form to the next one's, under the tree's Bound filter --
// the run Next walks through a finished model -- with Snap to the suggested
// view on and the camera's glide at its real length. A tick with nothing
// changed writes nothing, so no folder is needed.
//
//   node scripts/filmstrip.mjs --scenario docs/sessions/lessons/shots/a_suggestion_opens_on_its_own_view/film_next.mjs
//     --repo C:/workspace/tolstack/data/scratch/view1210 --frames 12 --interval 50 --viewport 1920x1080
//     --out docs/sessions/lessons/shots/a_suggestion_opens_on_its_own_view --name 10_next_filmstrip
const START = process.env.FILM_START || "hub@hub_blade1_root_bearing_bore";

const pane = (page) => page.frames().find((f) => f.url().includes("/annotate/"));

async function openOn(page, fid) {
  await page.evaluate((id) => {
    const r = document.querySelector(`div.navtree__row[data-nav-id="${id}"]`);
    if (!r) throw new Error("no row " + id);
    r.dispatchEvent(new MouseEvent("dblclick", { bubbles: true }));
  }, fid);
}

export default {
  async setup(page, h) {
    const node = START.split("@")[1];
    await page.goto(`${h.base}/apps/viewer/topology.html?topology=vpa_end_stop_v2&node=${node}&pane=1`, { waitUntil: "load" });
    await page.waitForFunction(() => {
      const f = Array.from(document.querySelectorAll("iframe")).find((x) => /annotate/.test(x.src));
      const w = f && f.contentWindow;
      return !!(w && w.__scene && w.__scene.listOpenParts().length > 3);
    }, null, { timeout: 120000, polling: 500 });
    await page.waitForTimeout(3000);
    await pane(page).evaluate(async () => {
      await window.AnnotateApp.exec(["view", "snap", "on"]);
      await window.AnnotateApp.exec(["camera", "ease", String(window.AnnotateApp.CAMERA_EASE_MS)]);
    });
    await page.evaluate(() => document.querySelector('button[data-nav-filter="bound"]').click());
    await page.waitForTimeout(800);
    for (let i = 0; i < 4; i++) {
      await openOn(page, START).catch(() => null);
      const ok = await pane(page).waitForFunction(() => !!(window.__featureView && !window.__scene.cameraMoving()),
        null, { timeout: 20000, polling: 300 }).then(() => true, () => false);
      if (ok) break;
    }
    await page.waitForTimeout(1500);
  },
  async trigger(page) {
    await page.evaluate(() => document.querySelector('button[data-form-act="next"]').click());
  },
  async probe(page) {
    const p = pane(page);
    const cam = await p.evaluate(() => ({ position: window.__scene.cameraState().position.map((x) => Math.round(x)),
      moving: window.__scene.cameraMoving(), view: window.__featureView && window.__featureView.source }))
      .catch(() => null);
    const run = await page.evaluate(() => {
      const r = document.querySelector("[data-form-run]");
      const f = document.querySelector("[data-form-feature]");
      return { run: r ? r.getAttribute("data-form-run") : null, feature: f ? f.getAttribute("data-form-feature") : null };
    });
    return { ...run, camera: cam };
  },
};
