// Filmstrip scenario (handoff a_suggestion_opens_on_its_own_view): one camera
// preset change -- the pane's Reset view, from a feature's view back to the
// model's framing -- at the real glide length.
//
//   node scripts/filmstrip.mjs --scenario docs/sessions/lessons/shots/a_suggestion_opens_on_its_own_view/film_reset.mjs
//     --repo C:/workspace/tolstack/data/scratch/view1210 --frames 12 --interval 50 --viewport 1920x1080
//     --out docs/sessions/lessons/shots/a_suggestion_opens_on_its_own_view --name 11_reset_view_filmstrip
const pane = (page) => page.frames().find((f) => f.url().includes("/annotate/"));

export default {
  async setup(page, h) {
    await page.goto(`${h.base}/apps/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_locating_boss&pane=1`,
      { waitUntil: "load" });
    await page.waitForFunction(() => {
      const f = Array.from(document.querySelectorAll("iframe")).find((x) => /annotate/.test(x.src));
      const w = f && f.contentWindow;
      return !!(w && w.__scene && w.__scene.listOpenParts().length > 3);
    }, null, { timeout: 120000, polling: 500 });
    await page.waitForTimeout(3000);
    // The start: the camera on the boss, close in (a feature's view, as Snap leaves it).
    await pane(page).evaluate(async () => {
      await window.AnnotateApp.exec(["camera", "ease", "0"]);
      const s = window.__scene;
      s.setCameraState({ position: [-150, 70, 150], target: [85, 0, 0], fit: null });
      await window.AnnotateApp.exec(["camera", "ease", String(window.AnnotateApp.CAMERA_EASE_MS)]);
    });
    await page.waitForTimeout(1500);
  },
  async trigger(page) {
    await pane(page).evaluate(() => document.getElementById("view-reset").click());
  },
  async probe(page) {
    return pane(page).evaluate(() => ({
      camera: window.__scene.camera.position.toArray().map((x) => Math.round(x)),
      moving: window.__scene.cameraMoving(),
    })).catch(() => null);
  },
};
