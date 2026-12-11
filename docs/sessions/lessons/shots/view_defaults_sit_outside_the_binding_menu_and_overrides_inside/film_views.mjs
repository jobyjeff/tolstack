// Filmstrip scenarios and the click-around (handoff view_defaults_sit_outside_
// the_binding_menu_and_overrides_inside, 2026-12-10). FILM picks what is filmed:
//
//   enter     opening a feature's form with Snap on: the View controls are there
//             at once, and the camera glides to the feature's view
//   override  the form's own Other parts set to "only this part" on that
//             feature: the other parts go at once, and the control is marked
//
// The setup walks the page first and screenshots it into SHOTS (the Display
// panel's defaults, the form, the right-click menu, a feature's own settings,
// the next feature, and the first after a reload).
//
// A plain served page has no folder grant, so the pane's view events are
// written to memory here (and to the tab's sessionStorage, which a reload
// keeps): the pane's own writer runs, only the adapter's last step is stubbed.
//
//   node scripts/filmstrip.mjs --scenario docs/sessions/lessons/shots/view_defaults_sit_outside_the_binding_menu_and_overrides_inside/film_views.mjs
//     --repo C:/workspace/tolstack --frames 12 --interval 50 --viewport 1920x1080
//     --out docs/sessions/lessons/shots/view_defaults_sit_outside_the_binding_menu_and_overrides_inside --name 10_enter_filmstrip
//   (FILM=override ... --name 11_override_filmstrip)
import { join } from "node:path";

const FILM = process.env.FILM || "enter";
const SHOTS = process.env.SHOTS || null;
const F = "blade_root@blade_root_pitch_arm_locating_boss";
const G = "hub@hub_blade1_root_bearing_bore";

const pane = (page) => page.frames().find((f) => f.url().includes("/annotate/"));

// Installed before the pane's scripts run (an init script), the moment the
// adapter class is assigned, so the pane's first read of the views is the stub's.
const STUB_INIT = () => {
  if (location.pathname.indexOf("/apps/annotate/") === -1) return;
  const patch = (AA) => {
    const KEY = "tolstack.film.carriedViews";
    const carried = () => { try { return JSON.parse(sessionStorage.getItem(KEY) || "[]"); } catch (_) { return []; } };
    // The read alone: the grant is stubbed after the pane has booted (STUB).
    AA.HttpAdapter.prototype.readFeatureViewLog = async () =>
      ({ schema: AA.FEATURE_VIEW_LOG_SCHEMA, events: carried() });
  };
  const hook = (AA) => {
    let cls = AA.HttpAdapter;
    if (cls) { patch(AA); return; }
    Object.defineProperty(AA, "HttpAdapter", { configurable: true, enumerable: true,
      get: () => cls, set: (v) => { cls = v; if (v) patch(AA); } });
  };
  let held;
  Object.defineProperty(window, "AnnotateApp", { configurable: true, enumerable: true,
    get: () => held, set: (v) => { const first = v && v !== held; held = v; if (first) hook(v); } });
};

const STUB = () => {
  const AA = window.AnnotateApp;
  const KEY = "tolstack.film.carriedViews";
  const carried = () => { try { return JSON.parse(sessionStorage.getItem(KEY) || "[]"); } catch (_) { return []; } };
  const P = AA.HttpAdapter.prototype;
  P.writeGranted = () => true;
  P.readFeatureViewLog = async () => ({ schema: AA.FEATURE_VIEW_LOG_SCHEMA, events: carried() });
  P.writeFeatureViewEvent = async (filename, event) => {
    sessionStorage.setItem(KEY, JSON.stringify(carried().concat([event])));
    return filename;
  };
  P.writeServedViewLog = async () => null;
};

async function boot(page, h, node) {
  await page.goto(`${h.base}/apps/viewer/topology.html?topology=vpa_end_stop_v2&node=${node}&pane=1`, { waitUntil: "load" });
  await page.waitForFunction(() => {
    const f = Array.from(document.querySelectorAll("iframe")).find((x) => /annotate/.test(x.src));
    const w = f && f.contentWindow;
    return !!(w && w.__scene && w.__scene.listOpenParts().length > 3);
  }, null, { timeout: 120000, polling: 500 });
  await page.waitForTimeout(3000);
  await pane(page).evaluate(STUB);
}

async function showRow(page, fid) {
  await page.evaluate((fid) => {
    if (document.querySelector(`div.navtree__row[data-nav-id="${fid}"]`)) return;
    const b = document.querySelector(`#navtree [data-nav-twisty="p:${fid.split("@")[0]}"][aria-expanded="false"]`);
    if (b) b.click();
  }, fid);
  await page.waitForTimeout(500);
}

async function openOn(page, fid) {
  await showRow(page, fid);
  await page.evaluate((id) => {
    const r = document.querySelector(`div.navtree__row[data-nav-id="${id}"]`);
    if (!r) throw new Error("no row " + id);
    r.dispatchEvent(new MouseEvent("dblclick", { bubbles: true }));
  }, fid);
}

async function settledView(page) {
  await pane(page).waitForFunction(() => {
    const e = window.__embedTree && window.__embedTree.edit;
    return !!(e && e.read && !window.__scene.cameraMoving());
  }, null, { timeout: 60000, polling: 300 }).catch(() => null);
  await page.waitForTimeout(1200);
}

async function cancel(page) {
  await page.evaluate(() => { const b = document.querySelector('#navform [data-form-act="cancel"]'); if (b) b.click(); });
  await page.waitForTimeout(1200);
}

async function shot(page, name) {
  if (SHOTS) await page.screenshot({ path: join(SHOTS, name), timeout: 60000 });
}

async function clickAround(page, h) {
  // Display: the defaults, under "When a feature opens".
  await pane(page).evaluate(() => window.AnnotateApp.exec(["help", "on"]));
  await page.waitForTimeout(600);
  await shot(page, "01_display_defaults.png");
  await pane(page).evaluate(() => window.AnnotateApp.exec(["help", "off"]));
  // The form, the moment it opens: the View controls, nothing marked.
  await openOn(page, F);
  await settledView(page);
  await shot(page, "02_form_opens_with_view_controls.png");
  // The right-click menu over the scene, the form open: its controls as items.
  const box = await page.evaluate(() => {
    const r = document.querySelector("#annotate-flyout iframe").getBoundingClientRect();
    return { x: r.left, y: r.top, w: r.width, h: r.height };
  });
  await page.mouse.click(box.x + box.w * 0.5, box.y + box.h * 0.55, { button: "right" });
  await page.waitForTimeout(800);
  await shot(page, "03_scene_menu_with_view_items.png");
  const items = await page.evaluate(() => Array.from(document.querySelectorAll("#ctxmenu .ctxmenu__item"))
    .map((b) => b.textContent + (b.getAttribute("aria-checked") === "true" ? " [x]" : "")));
  console.log("      menu: " + JSON.stringify(items));
  await page.keyboard.press("Escape");
  await page.waitForTimeout(400);
  // This feature's own Section, then its own Other parts: marked, with ↺.
  await page.evaluate(() => document.querySelector('#navform [data-view-setting="cut"] input').click());
  await page.waitForTimeout(1500);
  await shot(page, "04_own_section.png");
  await page.selectOption('#navform [data-view-setting="others"] select', "wireframe");
  await page.waitForTimeout(1500);
  await shot(page, "05_own_others_wireframe.png");
  // Hover the ↺ for its title.
  await page.hover('#navform [data-view-setting="cut"] [data-form-act="view-default"]').catch(() => null);
  await page.waitForTimeout(600);
  await shot(page, "06_back_to_default_hover.png");
  // Snap off on this feature: the camera glides back.
  await page.evaluate(() => document.querySelector('#navform [data-view-setting="snap"] input').click());
  await settledView(page);
  await shot(page, "07_own_snap_off.png");
  await page.evaluate(() => document.querySelector('#navform [data-view-setting="snap"] [data-form-act="view-default"]').click());
  await settledView(page);
  await shot(page, "08_snap_back_to_default.png");
  await cancel(page);
  // The next feature: the defaults, nothing marked.
  await openOn(page, G);
  await settledView(page);
  await shot(page, "09_next_feature_on_defaults.png");
  await cancel(page);
  // A reload: the first feature's own settings are still there.
  await boot(page, h, F.split("@")[1]);
  await pane(page).evaluate(() => window.AnnotateApp.exec(["view", "snap", "on"]));
  await openOn(page, F);
  await settledView(page);
  await shot(page, "10_after_reload_own_settings_stand.png");
  const own = await pane(page).evaluate(() => window.__embedTree.edit.view.own);
  console.log("      after a reload: " + JSON.stringify(own));
  await cancel(page);
}

export default {
  async setup(page, h) {
    await page.addInitScript(STUB_INIT);
    if (process.env.FILM_DEBUG) {
      page.on("console", (m) => { if (m.type() === "error" || m.type() === "warning") console.log("      console: " + m.text().slice(0, 300)); });
      page.on("pageerror", (e) => console.log("      pageerror: " + String(e).slice(0, 300)));
    }
    await page.evaluate(() => {
      ["tolstack.annotate.viewSnap", "tolstack.annotate.armOthers", "tolstack.annotate.viewCut",
        "tolstack.annotate.bindFraming"].forEach((k) => localStorage.removeItem(k));
    }).catch(() => null);
    await boot(page, h, F.split("@")[1]);
    await pane(page).evaluate(() => {
      sessionStorage.removeItem("tolstack.film.carriedViews");
      localStorage.removeItem("tolstack.annotate.viewCut");
      localStorage.removeItem("tolstack.annotate.armOthers");
      return window.AnnotateApp.exec(["view", "snap", "on"]);
    });
    if (SHOTS) await clickAround(page, h);
    await pane(page).evaluate(() => sessionStorage.removeItem("tolstack.film.carriedViews"));
    await boot(page, h, F.split("@")[1]);
    await pane(page).evaluate(async () => {
      await window.AnnotateApp.exec(["view", "snap", "on"]);
      await window.AnnotateApp.exec(["camera", "ease", String(window.AnnotateApp.CAMERA_EASE_MS)]);
    });
    if (FILM === "override") {
      await openOn(page, F);
      await settledView(page);
    } else {
      await showRow(page, F);
    }
  },
  async trigger(page) {
    if (FILM === "override") {
      await page.evaluate(() => {
        const s = document.querySelector('#navform [data-view-setting="others"] select');
        s.value = "hide";
        s.dispatchEvent(new Event("change", { bubbles: true }));
      });
    } else {
      await page.evaluate((id) => {
        const r = document.querySelector(`div.navtree__row[data-nav-id="${id}"]`);
        r.dispatchEvent(new MouseEvent("dblclick", { bubbles: true }));
      }, F);
    }
  },
  async probe(page) {
    const p = pane(page);
    const s = await p.evaluate(() => ({ position: window.__scene.cameraState().position.map((x) => Math.round(x)),
      moving: window.__scene.cameraMoving(), view: window.__featureView && window.__featureView.source,
      shown: window.__scene.listOpenParts().filter((x) => window.__scene.isVisible(x)).length,
      own: window.__embedTree && window.__embedTree.edit && window.__embedTree.edit.view
        ? window.__embedTree.edit.view.own : null })).catch(() => null);
    const controls = await page.evaluate(() => Array.from(document.querySelectorAll(
      '#navform [data-form-list="view"] [data-view-setting]')).map((r) => r.getAttribute("data-view-setting") +
      (r.getAttribute("data-view-own") ? "*" : "")));
    return { controls, scene: s };
  },
};
