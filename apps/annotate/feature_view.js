// A feature's VIEW (handoff a_suggestion_opens_on_its_own_view, 2026-12-09):
// the camera and what is drawn that show one feature's faces, so a form opened
// on it -- or Next stepping onto it -- goes where the faces can be seen.
// docs/ANNOTATION_SURFACE.md, "A feature's view", is the format; this file is
// its JavaScript half (the event's one JS writer, the fold, the derived view),
// and scripts/feature_views.py is the Python half (the agent's writer and the
// same fold, paired by tests/test_feature_views.py).
//
// Pure: no DOM, no three.js, no fetch -- so run_tests.cjs pins every number.
//
// THE FRAME. A view is stored in the feature's PART frame -- the mesh's own
// coordinates -- with the occurrence it was looked at on. Drawing it applies
// that occurrence's matrix as the scene holds it now, so a view saved at the
// as-modelled pose still frames the part after a sweep has moved it, and a
// part drawn five times round the hub is looked at on the one the feature is
// bound on. The assembly frame would not survive the re-pose; the screen
// would not survive a resize.
(function (AA) {
  "use strict";

  AA.FEATURE_VIEW_SCHEMA = "joby.tolerance_stack/feature-view/v0";
  // The served copy of the views' inbox: {schema, events} in file order.
  AA.FEATURE_VIEW_LOG_SCHEMA = "joby.tolerance_stack/feature-view-log/v0";
  //: What a view event does: `saved` is this feature's view from now on;
  //: `cleared` puts it back to the view its faces give (the derived one);
  //: `adjusted` records the controls set for this feature only (its
  //: `settings`, whole), each standing in for its default.
  AA.FEATURE_VIEW_ACTIONS = Object.freeze(["saved", "cleared", "adjusted"]);
  //: The view's controls, in the one order both layers show them: the pane's
  //: Display settings hold each one's default, a feature's form the same
  //: control for that feature only (handoff view_defaults_sit_outside_the_
  //: binding_menu_and_overrides_inside, 2026-12-10).
  AA.VIEW_SETTING_KEYS = Object.freeze(["snap", "others", "cut"]);
  //: How one part, or one solid of the feature's part, is drawn in a view.
  AA.VIEW_LOOKS = Object.freeze(["solid", "transparent", "wireframe", "hidden"]);
  //: Where the view a form opened on came from, best first.
  AA.VIEW_SOURCES = Object.freeze(["saved", "proposed", "derived"]);
  //: The setting "Other parts" (AA.ARM_OTHERS_MODES' words, sweep.js): how
  //: every part but the feature's is drawn.
  AA.VIEW_OTHERS_WORDS = Object.freeze({
    ghost: "others transparent",
    hide: "only this part",
    wireframe: "others wireframe",
  });

  AA.VIEW_SNAP_SETTING_LABEL = "Snap to the suggested view";
  AA.VIEW_SNAP_SETTING_HINT = "opening a feature turns the camera to its faces and draws the part they are on";
  AA.VIEW_OTHERS_SETTING_LABEL = "Other parts";
  AA.VIEW_CUT_SETTING_LABEL = "Section";
  AA.VIEW_CUT_SETTING_HINT = "cuts the scene through the feature, facing the camera";
  AA.VIEW_OTHERS_SETTING_HINT = "how every part but the feature's is drawn";
  AA.DEFAULT_VIEW_SNAP = false;
  AA.DEFAULT_VIEW_CUT = false;
  // The Display settings' heading over the defaults, and what a form's
  // control says of a setting that is this feature's own.
  AA.VIEW_DEFAULTS_HEADING = "When a feature opens";
  AA.VIEW_BACK_TO_DEFAULT = "back to the default: {value}";
  AA.VIEW_ON_OFF_WORDS = Object.freeze({ on: "on", off: "off" });

  // How long an app camera move takes, in ms (scene.js's moveCamera).
  AA.CAMERA_EASE_MS = 420;

  // The derived view's rule, in numbers (deriveFeatureView).
  AA.VIEW_RULE = Object.freeze({
    // A set whose area-weighted normals sum to at least this (of 1) faces
    // one way: a flat face, a shoulder, one side of a slot.
    facing: 0.45,
    // ...and otherwise one whose normals all lie across one axis (the
    // smallest spread below this share of the middle one) wraps an axis: a
    // bore, a pin, a cone, a pattern of holes.
    axial: 0.25,
    // Degrees off the axis a wrapped set is looked at from, so the wall of a
    // bore shows and not only its rim.
    offAxis: 40,
    // A wrapped set whose normals point at its own axis less than this (of
    // 1, area-weighted) wraps several axes: a pattern of holes, each round
    // its own. One bore reads about 1; holes far apart about 2/pi.
    radial: 0.85,
    // ...and a pattern is looked at this far off its axis, uncut: a section
    // through the middle of a pattern misses most of its holes (walked
    // 2026-12-10 on the pitch plate's piston body fastener pattern).
    offPattern: 25,
    // Degrees a facing set is tilted up from straight on, for depth.
    tilt: 20,
    // ...and, a set facing up or down the orbit's axis (which the camera
    // cannot look straight along), degrees off that axis: 40, so a seat
    // facing up is looked down on and not skimmed (12 read edge-on, walked
    // 2026-12-10 on the pitch plate's piston body seat).
    offUp: 40,
    // The faces' radius, at least (mm), and how much room round them.
    minRadius: 3,
    margin: 1.6,
  });

  // --- the record -----------------------------------------------------------

  function vec3(v, what) {
    if (!Array.isArray(v) || v.length !== 3 || !v.every(function (x) { return typeof x === "number" && isFinite(x); })) {
      throw new Error(what + " is three numbers, got " + JSON.stringify(v));
    }
    return v.map(Number);
  }

  function oneOf(word, words, what) {
    if (words.indexOf(word) === -1) {
      throw new Error(what + " is one of " + words.join(", ") + ", got " + JSON.stringify(word));
    }
    return word;
  }

  // The feature key's own string, the fold's index.
  AA.featureViewKey = function (key) {
    if (!key || !key.topology_id || !key.part || !key.node) throw new Error("a view is keyed by a feature {topology_id, part, node}");
    return key.topology_id + "|" + key.part + "|" + key.node;
  };

  // A view, checked and copied: {frame, camera, draw, cut}. Throws on
  // anything the fold could not draw.
  AA.normaliseView = function (v) {
    if (!v || typeof v !== "object") throw new Error("a view is an object");
    var frame = v.frame || {};
    if (typeof frame.sha256 !== "string" || !/^[0-9a-f]{64}$/.test(frame.sha256)) {
      throw new Error("a view's frame names the mesh it is in (sha256)");
    }
    var cam = v.camera || {};
    var draw = v.draw || {};
    var solids = {};
    Object.keys(draw.solids || {}).forEach(function (id) {
      if (!/^\d+$/.test(id)) throw new Error("a solid is named by its id, got " + JSON.stringify(id));
      solids[id] = oneOf(draw.solids[id], AA.VIEW_LOOKS, "solid " + id + "'s look");
    });
    var parts = {};
    Object.keys(draw.parts || {}).forEach(function (sha) {
      parts[sha] = oneOf(draw.parts[sha], AA.VIEW_LOOKS, "part " + sha.slice(0, 8) + "'s look");
    });
    var cut = null;
    if (v.cut) cut = { point: vec3(v.cut.point, "the cut's point"), normal: vec3(v.cut.normal, "the cut's normal") };
    return {
      frame: { sha256: frame.sha256, occurrence: frame.occurrence == null ? null : String(frame.occurrence) },
      camera: {
        position: vec3(cam.position, "the camera's position"),
        target: vec3(cam.target, "the camera's target"),
        up: vec3(cam.up || [0, 0, 1], "the camera's up"),
        fov: typeof cam.fov === "number" && cam.fov > 0 ? cam.fov : 45,
        zoom: typeof cam.zoom === "number" && cam.zoom > 0 ? cam.zoom : 1,
      },
      draw: {
        part: oneOf(draw.part || "transparent", AA.VIEW_LOOKS, "the part's look"),
        solids: solids,
        others: oneOf(draw.others || AA.ARM_OTHERS_MODES[0], AA.ARM_OTHERS_MODES, "the other parts' look"),
        parts: parts,
      },
      cut: cut,
    };
  };

  // THE ONE JS WRITER of a view event. `o` is {eventId, seq, createdAt,
  // recordedBy, featureKey, action, view?, proposal?}.
  AA.buildFeatureViewEvent = function (o) {
    oneOf(o.action, AA.FEATURE_VIEW_ACTIONS, "a view event's action");
    if (typeof o.seq !== "number" || o.seq < 1) throw new Error("a view event is numbered from 1");
    var event = {
      schema: AA.FEATURE_VIEW_SCHEMA,
      event_id: String(o.eventId),
      seq: o.seq,
      created_at: String(o.createdAt),
      recorded_by: String(o.recordedBy),
      feature_key: { topology_id: o.featureKey.topology_id, part: o.featureKey.part, node: o.featureKey.node },
      action: o.action,
    };
    AA.featureViewKey(event.feature_key);
    if (o.proposal) event.proposal = String(o.proposal);
    if (o.action === AA.FEATURE_VIEW_ACTIONS[0]) event.view = AA.normaliseView(o.view);
    else if (o.view) throw new Error("only a saved view carries a view");
    if (o.action === AA.FEATURE_VIEW_ACTIONS[2]) {
      if (o.proposal) throw new Error("a feature's settings are its own, never a proposal's");
      event.settings = AA.normaliseViewSettings(o.settings);
    } else if (o.settings !== undefined && o.settings !== null) throw new Error("only an adjusted view carries settings");
    return event;
  };

  AA.featureViewFilename = function (seq, node) {
    return String(seq).padStart(4, "0") + "_" + String(node).replace(/[^a-z0-9_]+/gi, "_") + "_view.json";
  };

  // The next view event's number: past every event the folder holds.
  AA.nextViewSeq = function (events) {
    var top = 0;
    (events || []).forEach(function (e) { if (e && typeof e.seq === "number" && e.seq > top) top = e.seq; });
    return top + 1;
  };

  // A feature's settings, checked and copied: {snap?, others?, cut?} -- only
  // the ones set for it; a key left out follows its default.
  AA.normaliseViewSettings = function (s) {
    if (!s || typeof s !== "object" || Array.isArray(s)) throw new Error("a feature's settings are an object");
    var out = {};
    Object.keys(s).forEach(function (k) {
      oneOf(k, AA.VIEW_SETTING_KEYS, "a view setting");
      if (k === "others") out[k] = oneOf(s[k], AA.ARM_OTHERS_MODES, "the other parts' look");
      else if (typeof s[k] === "boolean") out[k] = s[k];
      else throw new Error(k + " is true or false, got " + JSON.stringify(s[k]));
    });
    return out;
  };

  // THE FOLD: latest wins, by seq, then by log order. {saved: {featureKey:
  // event}, proposed: {proposal id: event}, adjusted: {featureKey: event}}. A
  // view naming a proposal is that proposal's (an agent's view travels with
  // what it proposed); one naming none is the feature's own, and `cleared`
  // takes the feature's own away. A feature's settings fold apart from its
  // view: `cleared` leaves them, `adjusted` leaves the view. An event the
  // format refuses is skipped, never half-read.
  AA.foldFeatureViews = function (events) {
    var ordered = (events || []).map(function (e, i) { return { e: e, i: i }; })
      .filter(function (x) { return x.e && x.e.schema === AA.FEATURE_VIEW_SCHEMA; })
      .sort(function (a, b) { return (a.e.seq - b.e.seq) || (a.i - b.i); });
    var saved = {};
    var proposed = {};
    var adjusted = {};
    ordered.forEach(function (x) {
      var e = x.e;
      var key;
      try {
        key = AA.featureViewKey(e.feature_key);
        if (e.action === AA.FEATURE_VIEW_ACTIONS[0]) AA.normaliseView(e.view);
        else if (e.action === AA.FEATURE_VIEW_ACTIONS[2]) {
          if (e.proposal) return;
          AA.normaliseViewSettings(e.settings);
          adjusted[key] = e;
          return;
        } else if (e.action !== AA.FEATURE_VIEW_ACTIONS[1]) return;
      } catch (err) { return; }
      var into = e.proposal ? proposed : saved;
      var at = e.proposal ? e.proposal : key;
      if (e.action === AA.FEATURE_VIEW_ACTIONS[1]) delete into[at];
      else into[at] = e;
    });
    return { saved: saved, proposed: proposed, adjusted: adjusted };
  };

  // The settings set for one feature (its latest `adjusted`), or {}.
  AA.viewSettingsOf = function (folded, featureKey) {
    var e = folded && folded.adjusted && folded.adjusted[AA.featureViewKey(featureKey)];
    return e ? AA.normaliseViewSettings(e.settings) : {};
  };

  function has(o, k) { return !!o && Object.prototype.hasOwnProperty.call(o, k); }

  // What each control is for one feature: its own setting where it has one,
  // else the default. A changed default never reaches a setting of its own.
  AA.effectiveViewSettings = function (defaults, own) {
    var out = {};
    AA.VIEW_SETTING_KEYS.forEach(function (k) { out[k] = has(own, k) ? own[k] : defaults[k]; });
    return out;
  };

  // A control's value in words (an option's, or on/off).
  AA.viewSettingWords = function (key, value) {
    if (key === "others") return AA.VIEW_OTHERS_WORDS[value];
    return value ? AA.VIEW_ON_OFF_WORDS.on : AA.VIEW_ON_OFF_WORDS.off;
  };

  // The controls as the Display settings, a form and a menu draw them, in
  // AA.VIEW_SETTING_KEYS' order: {key, label, title, value, own, back,
  // options?} -- `own` true for a setting of this feature's, `back` what its
  // way back to the default says, `options` ([[value, words]]) for a choice
  // and none for a box. With no `own` these are the defaults themselves.
  AA.viewSettingRows = function (defaults, own) {
    var now = AA.effectiveViewSettings(defaults, own);
    var labels = { snap: AA.VIEW_SNAP_SETTING_LABEL, others: AA.VIEW_OTHERS_SETTING_LABEL, cut: AA.VIEW_CUT_SETTING_LABEL };
    var titles = { snap: AA.VIEW_SNAP_SETTING_HINT, others: AA.VIEW_OTHERS_SETTING_HINT, cut: AA.VIEW_CUT_SETTING_HINT };
    return AA.VIEW_SETTING_KEYS.map(function (k) {
      var row = { key: k, label: labels[k], title: titles[k], value: now[k], own: has(own, k),
        back: AA.VIEW_BACK_TO_DEFAULT.replace("{value}", AA.viewSettingWords(k, defaults[k])) };
      if (k === "others") row.options = AA.ARM_OTHERS_MODES.map(function (m) { return [m, AA.VIEW_OTHERS_WORDS[m]]; });
      return row;
    });
  };

  // A setting's value from the word a verb carries: a mode for `others`, on
  // or off for the boxes.
  AA.parseViewSetting = function (key, word) {
    oneOf(key, AA.VIEW_SETTING_KEYS, "a view setting");
    if (key === "others") return oneOf(word, AA.ARM_OTHERS_MODES, "the other parts' look");
    return AA.parseOnOff(word);
  };

  // Which view a feature opens on: its own saved one; else the view an agent
  // gave with the surest open proposal the form lists; else derived from its
  // faces. {source, event} -- event null for derived. `proposalIds` best
  // first.
  AA.chooseFeatureView = function (folded, featureKey, proposalIds) {
    var f = folded || { saved: {}, proposed: {} };
    var key = AA.featureViewKey(featureKey);
    if (f.saved[key]) return { source: AA.VIEW_SOURCES[0], event: f.saved[key] };
    var ids = proposalIds || [];
    for (var i = 0; i < ids.length; i++) {
      if (f.proposed[ids[i]]) return { source: AA.VIEW_SOURCES[1], event: f.proposed[ids[i]] };
    }
    return { source: AA.VIEW_SOURCES[2], event: null };
  };

  // --- 4x4 matrices, column-major (three.js Matrix4.elements) ----------------

  AA.viewApplyPoint = function (m, p) {
    var w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
    return [
      (m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w,
      (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w,
      (m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]) / w,
    ];
  };

  AA.viewApplyDirection = function (m, v) {
    return normalise([
      m[0] * v[0] + m[4] * v[1] + m[8] * v[2],
      m[1] * v[0] + m[5] * v[1] + m[9] * v[2],
      m[2] * v[0] + m[6] * v[1] + m[10] * v[2],
    ]);
  };

  // A rigid placement's inverse (rotation transposed, translation turned
  // back): what every placement here is.
  AA.viewInvertRigid = function (m) {
    var r = [m[0], m[1], m[2], m[4], m[5], m[6], m[8], m[9], m[10]];
    var t = [m[12], m[13], m[14]];
    // R^T, column-major: column j of the inverse is row j of R.
    var out = [r[0], r[3], r[6], 0, r[1], r[4], r[7], 0, r[2], r[5], r[8], 0, 0, 0, 0, 1];
    out[12] = -(out[0] * t[0] + out[4] * t[1] + out[8] * t[2]);
    out[13] = -(out[1] * t[0] + out[5] * t[1] + out[9] * t[2]);
    out[14] = -(out[2] * t[0] + out[6] * t[1] + out[10] * t[2]);
    return out;
  };

  // A view's camera in the assembly, through the occurrence's matrix now.
  AA.viewCameraToWorld = function (camera, m) {
    return {
      position: AA.viewApplyPoint(m, camera.position),
      target: AA.viewApplyPoint(m, camera.target),
      up: AA.viewApplyDirection(m, camera.up),
      fov: camera.fov, zoom: camera.zoom,
    };
  };

  // ...and the camera on screen, into the part's frame (Save view).
  AA.viewCameraToLocal = function (camera, m) {
    return AA.viewCameraToWorld(camera, AA.viewInvertRigid(m));
  };

  AA.viewCutToWorld = function (cut, m) {
    return cut ? { point: AA.viewApplyPoint(m, cut.point), normal: AA.viewApplyDirection(m, cut.normal) } : null;
  };

  AA.viewCutToLocal = function (cut, m) {
    return AA.viewCutToWorld(cut, AA.viewInvertRigid(m));
  };

  // --- the derived view -----------------------------------------------------

  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function scale(a, s) { return [a[0] * s, a[1] * s, a[2] * s]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function length(a) { return Math.sqrt(dot(a, a)); }
  function normalise(a) { var l = length(a); return l > 1e-12 ? scale(a, 1 / l) : [0, 0, 0]; }
  // Turn `a` toward `b` (both unit, b across a) by `deg`.
  function turn(a, b, deg) {
    var r = deg * Math.PI / 180;
    return normalise(add(scale(a, Math.cos(r)), scale(b, Math.sin(r))));
  }
  // Any unit direction across `a`, preferring the part of `hint` across it.
  function across(a, hint) {
    var h = hint ? sub(hint, scale(a, dot(hint, a))) : [0, 0, 0];
    if (length(h) > 1e-6) return normalise(h);
    var pick = Math.abs(a[0]) < 0.9 ? [1, 0, 0] : [0, 1, 0];
    return normalise(cross(a, pick));
  }

  // The eigenvector of a symmetric 3x3 (row-major 9) with the SMALLEST
  // eigenvalue, and the three eigenvalues ascending -- Jacobi rotations, ample
  // for a 3x3.
  AA.viewSmallestAxis = function (s) {
    var a = s.slice();
    var v = [1, 0, 0, 0, 1, 0, 0, 0, 1];
    for (var sweep = 0; sweep < 32; sweep++) {
      var off = a[1] * a[1] + a[2] * a[2] + a[5] * a[5];
      if (off < 1e-20) break;
      for (var p = 0; p < 2; p++) {
        for (var q = p + 1; q < 3; q++) {
          var apq = a[p * 3 + q];
          if (Math.abs(apq) < 1e-15) continue;
          var theta = (a[q * 3 + q] - a[p * 3 + p]) / (2 * apq);
          var t = (theta >= 0 ? 1 : -1) / (Math.abs(theta) + Math.sqrt(theta * theta + 1));
          var c = 1 / Math.sqrt(t * t + 1);
          var sn = t * c;
          for (var k = 0; k < 3; k++) {
            var akp = a[k * 3 + p], akq = a[k * 3 + q];
            a[k * 3 + p] = c * akp - sn * akq;
            a[k * 3 + q] = sn * akp + c * akq;
          }
          for (var k2 = 0; k2 < 3; k2++) {
            var apk = a[p * 3 + k2], aqk = a[q * 3 + k2];
            a[p * 3 + k2] = c * apk - sn * aqk;
            a[q * 3 + k2] = sn * apk + c * aqk;
          }
          for (var k3 = 0; k3 < 3; k3++) {
            var vkp = v[k3 * 3 + p], vkq = v[k3 * 3 + q];
            v[k3 * 3 + p] = c * vkp - sn * vkq;
            v[k3 * 3 + q] = sn * vkp + c * vkq;
          }
        }
      }
    }
    var vals = [a[0], a[4], a[8]];
    var order = [0, 1, 2].sort(function (i, j) { return vals[i] - vals[j]; });
    var i0 = order[0];
    return { axis: normalise([v[i0], v[3 + i0], v[6 + i0]]), values: order.map(function (i) { return vals[i]; }) };
  };

  // What the faces look like from outside: their centre, radius, the
  // area-weighted mean normal and the normals' spread. `tris` is flat
  // triangle corners (9 numbers a triangle), in the part's frame.
  AA.viewFaceShape = function (tris) {
    var area = 0;
    var centre = [0, 0, 0];
    var mean = [0, 0, 0];
    var spread = [0, 0, 0, 0, 0, 0, 0, 0, 0];
    var lo = [Infinity, Infinity, Infinity];
    var hi = [-Infinity, -Infinity, -Infinity];
    for (var t = 0; t + 8 < tris.length; t += 9) {
      var a = [tris[t], tris[t + 1], tris[t + 2]];
      var b = [tris[t + 3], tris[t + 4], tris[t + 5]];
      var c = [tris[t + 6], tris[t + 7], tris[t + 8]];
      [a, b, c].forEach(function (p) {
        for (var k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); }
      });
      var n = cross(sub(b, a), sub(c, a));
      var w = length(n) / 2;
      if (w <= 0) continue;
      var u = scale(n, 1 / (2 * w));
      area += w;
      centre = add(centre, scale(add(add(a, b), c), w / 3));
      mean = add(mean, scale(u, w));
      for (var r = 0; r < 3; r++) for (var q = 0; q < 3; q++) spread[r * 3 + q] += w * u[r] * u[q];
    }
    if (!(area > 0)) return null;
    return {
      area: area,
      centre: scale(centre, 1 / area),
      radius: length(sub(hi, lo)) / 2,
      mean: scale(mean, 1 / area),
      spread: spread.map(function (x) { return x / area; }),
    };
  };

  // How much the faces' normals point at (or away from) the line through
  // `centre` along `axis`, area-weighted, 0..1.
  AA.viewRadiality = function (tris, centre, axis) {
    var sum = 0, area = 0;
    for (var t = 0; t + 8 < tris.length; t += 9) {
      var a = [tris[t], tris[t + 1], tris[t + 2]];
      var b = [tris[t + 3], tris[t + 4], tris[t + 5]];
      var c = [tris[t + 6], tris[t + 7], tris[t + 8]];
      var n = cross(sub(b, a), sub(c, a));
      var w = length(n) / 2;
      if (w <= 0) continue;
      var mid = scale(add(add(a, b), c), 1 / 3);
      var r = sub(mid, centre);
      r = sub(r, scale(axis, dot(r, axis)));
      if (length(r) < 1e-9) continue;
      sum += w * Math.abs(dot(normalise(n), normalise(r)));
      area += w;
    }
    return area > 0 ? sum / area : 0;
  };

  // THE DERIVED VIEW, in the part's frame: the camera looking at the faces
  // from the side they are open to, framed on them. `o` is {tris, partCentre,
  // up, fallback, fov, aspect}: `up` and `fallback` (a direction to look
  // from when the faces give none) are in the part's frame too. Null when
  // the faces have no area.
  //
  // The side a set is open to:
  //   * a set that faces one way (a flat face, a shoulder) is looked at along
  //     its mean normal, tilted up a little;
  //   * a set that wraps an axis (a bore, a pin) along that axis from the
  //     end away from the part's middle, turned off it so the wall shows; a
  //     pattern of holes (several axes, one direction) nearer along it;
  //   * anything else (a ball) from the part's middle outwards -- or, a ball
  //     at the middle of its own part, from `fallback`.
  // A set that wraps one middle (a bore, a pin, a ball) is cut through it,
  // facing the camera: it sits inside what it mates with -- a bore through
  // bonded layers, a ball in its race -- and seen whole it is behind them.
  // The section shows it, and each layer round it, edge on (walked
  // 2026-12-10 on the blade root's locating boss: uncut, the metal fitting it
  // is on stood between the camera and the boss).
  AA.deriveFeatureView = function (o) {
    var shape = AA.viewFaceShape(o.tris || []);
    if (!shape) return null;
    var R = AA.VIEW_RULE;
    var up = normalise(o.up || [0, 0, 1]);
    var out = sub(shape.centre, o.partCentre || shape.centre);
    var dir;
    var kind;
    var facing = length(shape.mean);
    var ax = AA.viewSmallestAxis(shape.spread);
    if (facing >= R.facing) {
      kind = "facing";
      dir = normalise(shape.mean);
      if (Math.abs(dot(dir, up)) < 0.95) dir = turn(dir, across(dir, up), R.tilt);
    } else if (ax.values[0] < R.axial * ax.values[1]) {
      var axis = ax.axis;
      if (dot(axis, out) < 0) axis = scale(axis, -1);
      kind = AA.viewRadiality(o.tris, shape.centre, axis) >= R.radial ? "axial" : "pattern";
      dir = turn(axis, across(axis, length(out) > 1e-6 ? out : up), kind === "axial" ? R.offAxis : R.offPattern);
    } else {
      kind = "round";
      dir = length(out) > Math.max(shape.radius, 1e-6) * 0.25 ? normalise(out) : normalise(o.fallback || [0, -1, 0.5]);
    }
    // Never straight down the up axis: the orbit turns about it.
    if (Math.abs(dot(dir, up)) > 0.98) dir = turn(dot(dir, up) > 0 ? up : scale(up, -1), across(up, [0, -1, 0]), R.offUp);
    var fov = (o.fov || 45) * Math.PI / 180;
    var aspect = o.aspect > 0 ? o.aspect : 1;
    var radius = Math.max(shape.radius, R.minRadius) * R.margin;
    var dist = radius / Math.sin(fov / 2) / Math.min(1, aspect);
    return {
      kind: kind,
      cut: kind === "facing" || kind === "pattern" ? null : { point: shape.centre.slice(), normal: dir.slice() },
      camera: {
        position: add(shape.centre, scale(dir, dist)),
        target: shape.centre.slice(),
        up: up,
        fov: o.fov || 45,
        zoom: 1,
      },
    };
  };

  // What a derived view draws: the solids the faces are on solid, the rest of
  // their part transparent, every other part as the setting says.
  AA.derivedViewDraw = function (solidIds, others) {
    var solids = {};
    (solidIds || []).forEach(function (id) { solids[String(id)] = AA.VIEW_LOOKS[0]; });
    return { part: AA.VIEW_LOOKS[1], solids: solids, others: others || AA.ARM_OTHERS_MODES[0], parts: {} };
  };

  // Pure: how each open part is drawn under a view's `draw`. `own` is the
  // feature's part (sha256s), `near` its neighbours. {sha: {look (one of
  // AA.PART_LOOKS), visible, wire}}. A part the view names is drawn as named;
  // the feature's part as `draw.part`; the rest by `draw.others` -- ghost
  // keeps the arm's own two tiers (a neighbour ghost, the rest faint).
  AA.planViewDisplay = function (draw, open, own, near) {
    var L = AA.PART_LOOKS;
    var named = function (word) {
      if (word === AA.VIEW_LOOKS[0]) return { look: L[0], visible: true, wire: false };
      if (word === AA.VIEW_LOOKS[1]) return { look: L[1], visible: true, wire: false };
      if (word === AA.VIEW_LOOKS[2]) return { look: L[2], visible: true, wire: true };
      return { look: L[2], visible: false, wire: false };
    };
    var out = {};
    (open || []).forEach(function (sha) {
      if (draw.parts && draw.parts[sha]) { out[sha] = named(draw.parts[sha]); return; }
      if ((own || []).indexOf(sha) !== -1) { out[sha] = named(draw.part); return; }
      var isNear = (near || []).indexOf(sha) !== -1;
      if (draw.others === AA.ARM_OTHERS_MODES[1]) out[sha] = { look: L[2], visible: false, wire: false };
      else if (draw.others === AA.ARM_OTHERS_MODES[2]) out[sha] = { look: L[2], visible: true, wire: true };
      else out[sha] = { look: isNear ? L[1] : L[2], visible: true, wire: false };
    });
    return out;
  };

  // The look a part has on screen, in a view's words: hidden, wireframe,
  // transparent (either translucent look) or solid. `p` is {visible, wire,
  // look} as the scene reports it, or as AA.planViewDisplay plans it.
  AA.viewLookOnScreen = function (p) {
    if (!p.visible) return AA.VIEW_LOOKS[3];
    if (p.wire) return AA.VIEW_LOOKS[2];
    return p.look === AA.PART_LOOKS[0] ? AA.VIEW_LOOKS[0] : AA.VIEW_LOOKS[1];
  };

  // Save view's `draw.parts`: each other open part whose look on screen is
  // not the one the view's `others` gives it -- one the reader hid, isolated
  // away or drew another way -- by sha256. `onScreen` {sha: {visible, wire,
  // look}}; `own` and `near` as AA.planViewDisplay takes them.
  AA.viewPartLooks = function (draw, onScreen, own, near) {
    var base = { part: draw.part, solids: draw.solids, others: draw.others, parts: {} };
    var plan = AA.planViewDisplay(base, Object.keys(onScreen), own, near);
    var out = {};
    Object.keys(onScreen).forEach(function (sha) {
      if ((own || []).indexOf(sha) !== -1) return;
      var now = AA.viewLookOnScreen(onScreen[sha]);
      if (now !== AA.viewLookOnScreen(plan[sha])) out[sha] = now;
    });
    return out;
  };

  // "3 of 14": where in the run the form is.
  AA.viewRunWords = function (index, count) {
    return (index + 1) + " of " + count;
  };
})(window.AnnotateApp = window.AnnotateApp || {});
