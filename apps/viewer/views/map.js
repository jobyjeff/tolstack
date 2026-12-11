// The map, drawn (the_map_draws_the_end_stop_model, 2026-11-15): the DAG
// region's drawing of the one model -- bodies as districts, a box
// round every part, pins on the perimeter where parts meet, jumpers inside
// a part for its dimensions, connectors between pins with the joint's symbol
// drawn large on each, a joint's several constraints as a bundle. The
// geometry is apps/viewer/map.js's (`VA.mapLayout`); this file only draws
// it, wires the pointer, and lights it from the page's one selection and
// one hover (VA.focusLightOf, through VA.mapLightKeys).
//
// Every entity is drawn ONCE, keyed by the model's own kind and id
// (`data-map-kind`, `data-map-id`), so the suite can count what is drawn
// against `model.counts` and nothing is drawn twice. Every curve takes
// `fill: none` (the 2026-11-14 walk found SVG's default black fill under a
// hover).
//
// The DAG region's one drawing, for every model (the_map_is_the_only_
// drawing_and_classic_retires, 2026-11-17: the rails drawing beside it, and
// the Map . Classic switch between the two, retired on Jeff's yes):
// renderTopoPane builds the grid in its own region and hands this region
// here.
(function (VA) {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";

  // The view per topology -- {k, tx, ty, auto, size, selectedKey} -- kept
  // across repaints and not across pages, as the DAG's own zoom is
  // (topology_app.js's state.dagZoom). `auto` says the view is still the fit
  // the page made (a resize re-fits it); the reader's wheel or drag clears it.
  var views = {};
  VA.mapViewOf = function (topologyId) { return views[topologyId] || null; };
  VA.forgetMapViews = function () { views = {}; };

  function key(kind, id) { return kind + ":" + id; }

  // --- the symbol defs -------------------------------------------------------

  function node(tag, attrs) {
    var el = document.createElementNS ? document.createElementNS(SVG_NS, tag) : document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { el.setAttribute(k, String(attrs[k])); });
    return el;
  }

  VA.mapSymbolId = function (word) { return "map-sym-" + word; };

  // One <symbol> per word in VA.MAP_SYMBOLS, drawn in a VA.MAP.symbol box
  // centred on 0, 0 with the route along +x; placed rotated to the route.
  VA.mapSymbolDefs = function () {
    var defs = node("defs", {});
    var h = VA.MAP.symbol / 2;
    Object.keys(VA.MAP_SYMBOLS).forEach(function (word) {
      var sym = node("symbol", { id: VA.mapSymbolId(word), viewBox: [-h, -h, 2 * h, 2 * h].join(" "),
                                 overflow: "visible" });
      VA.MAP_SYMBOLS[word].shapes.forEach(function (shape) {
        var attrs = Object.assign({}, shape[1]);
        // A curve never takes SVG's default black fill, in the markup itself
        // (the stylesheet says the same; the shim has no stylesheet).
        if (shape[0] !== "circle" && shape[0] !== "rect" && attrs.fill === undefined) attrs.fill = "none";
        sym.appendChild(node(shape[0], attrs));
      });
      defs.appendChild(sym);
    });
    return defs;
  };

  // --- the drawing -----------------------------------------------------------

  // A registry of what is drawn, by entity key: each entry is {el, base,
  // sel}, where `base` is the class the element was built with, `sel` its
  // selection classes (written at paint) and the hover's classes are rewritten
  // onto both (VA.lightMap). The LAST render's, as VA.lastTopoHot is.
  VA.lastMapLight = null;

  // A region the map painted, painted with no map (renderTopoPane's
  // missing-projection message): the map's Fit, view and resize watch go
  // with its drawing (`innerHTML = ""` removes children, not expandos), and
  // the page's light reaches no detached map. A map paint sets them again.
  VA.releaseMap = function (root) {
    if (!root) return;
    root.mapFit = null;
    root.mapView = null;
    if (root.mapResizeObserver) {
      root.mapResizeObserver.disconnect();
      root.mapResizeObserver = null;
    }
    VA.lastMapLight = null;
  };

  function registry() {
    return { byKey: {}, marked: [], topologyId: null };
  }

  // The element wears its base from the first paint: a box's body tint and a
  // connector's between / bundled weight were written only by paint(), on
  // the first hover, so the map's colours depended on where the pointer had
  // been (ISSUE_20261120_a_map_box_wears_its_bodys_colour_only_after_the_
  // pointer_has_passed_over_it).
  function register(reg, el, base, kind, id) {
    var k = key(kind, id);
    (reg.byKey[k] = reg.byKey[k] || []).push({ el: el, base: base, sel: "" });
    el.setAttribute("class", base);
    el.setAttribute("data-map-kind", kind);
    el.setAttribute("data-map-id", id);
    return el;
  }

  // Rewrite an entry's class: its base, its selection classes, then the
  // hover's. One place writes `class` on a map element.
  function paint(entry, hover) {
    entry.el.setAttribute("class", entry.base + entry.sel + (hover || ""));
  }

  // The state classes an element wears, from its base class's first word
  // (`map__pin` -> `map__pin--selected`).
  function stateClass(base, state) {
    return " " + base.split(" ")[0] + "--" + state;
  }

  // The page's one hover, lighting this drawing: the {own, touching} keys of
  // what is hovered anywhere -- the tree, the grid, the scene, this map --
  // or nothing. Own wears `--lead`, touching `--hot`; nothing goes opaque,
  // the stylesheet says how (map.css). Returns how many keys lit something.
  VA.lightMap = function (model, entity) {
    var reg = VA.lastMapLight;
    if (!reg) return 0;
    while (reg.marked.length) paint(reg.marked.pop(), "");
    var keys = VA.mapLightKeys(model, entity);
    var lit = {};
    var light = function (k, state) {
      (reg.byKey[k] || []).forEach(function (entry) {
        paint(entry, stateClass(entry.base, state));
        reg.marked.push(entry);
        lit[k] = true;
      });
    };
    (keys.touching || []).forEach(function (k) { light(k, "hot"); });
    (keys.own || []).forEach(function (k) { light(k, "lead"); });
    return Object.keys(lit).length;
  };

  // The selection's two tiers, written at paint: own `--selected`, touching
  // `--touched`.
  function applySelection(reg, model, entity) {
    var keys = VA.mapLightKeys(model, entity);
    var set = function (k, state) {
      (reg.byKey[k] || []).forEach(function (entry) {
        entry.sel = stateClass(entry.base, state);
        paint(entry, "");
      });
    };
    (keys.touching || []).forEach(function (k) { set(k, "touched"); });
    (keys.own || []).forEach(function (k) { set(k, "selected"); });
    return keys;
  }

  // A study's route on the map (the_blade_pitch_study_folds_on_v2_and_names_
  // what_v2_adds, 2026-11-22; Jeff, 11-19: "a study simply traces a
  // subset"). `lit` is the page's lit set (VA.kinematicLitSet): each lit edge
  // is a dimension or an interface of the model, and what it OWNS by the one
  // resolver (VA.focusLightOf: itself and its features) is on the route, with
  // the part box each such feature sits on. Returns {key: true}, or null for
  // no lit set -- then nothing is dimmed.
  //
  // The route is CLOSED over the model's interfaces (the_display_buttons_act_
  // and_the_active_path_is_one_heavy_line, 2026-12-10): an interface all of
  // whose ends are lit features is lit, the map's twin of VA.closeLitSet. A
  // topology node two parts share -- a seat, a face one part sits on -- is
  // one node in the walk, so the lit set runs through it with no edge, but
  // the map draws it as a feature on each part and an interface between
  // them; unclosed, each part's lit dimensions stood as an island. The parts
  // the route's features sit on are on it, with every assembly round them
  // and the body each moves with.
  VA.mapRouteKeys = function (model, lit) {
    if (!model || !lit || !lit.edges) return null;
    var F = VA.FOCUS_KINDS;
    var out = {};
    var own = function (kind, id) {
      VA.focusLightOf(model, { kind: kind, id: id }).own.forEach(function (e) {
        out[key(e.kind, e.id)] = true;
      });
    };
    Object.keys(lit.edges).forEach(function (id) {
      var kind = model.dimension(id) ? F.dimension : model.interface(id) ? F.interface : null;
      if (kind) own(kind, id);
    });
    model.interfaces.forEach(function (iface) {
      var ends = iface.ends || [];
      if (ends.length && ends.every(function (fid) { return out[key(F.feature, fid)]; })) {
        own(F.interface, iface.id);
      }
    });
    Object.keys(out).forEach(function (k) {
      var f = k.indexOf(F.feature + ":") === 0 ? model.feature(k.slice(F.feature.length + 1)) : null;
      var seen = {};
      for (var at = f && f.part; at && !seen[at]; at = model.parentOf(at)) {
        seen[at] = true;
        out[key(F.part, at)] = true;
        if (model.bodyOf(at)) out[key(F.body, model.bodyOf(at))] = true;
      }
    });
    return out;
  };

  // Two levels, and only two: every drawn entity on the route wears
  // `map__lit` in its base class and every other `map__unlit`, so a repaint
  // of the selection or the hover keeps it (map.css says how each is drawn,
  // and how the unlit part hides under "Unused: hidden").
  function markRoute(reg, route) {
    if (!route) return;
    Object.keys(reg.byKey).forEach(function (k) {
      reg.byKey[k].forEach(function (entry) {
        entry.base += route[k] ? " map__lit" : " map__unlit";
        paint(entry, "");
      });
    });
  }

  // The class an unregistered container wears on a study's page -- an
  // assembly's outline round its own box, which no pointer reaches.
  function routeClass(route, k) {
    return !route ? "" : route[k] ? " map__lit" : " map__unlit";
  }

  // Hover and click on a drawn entity, told to the page: the page holds the
  // one hover and the one selection and lights every surface from them,
  // this map included (topology_app.js's setHovered / selectEntity). A
  // bare render with no page lights the hovered entity itself.
  function wire(el, ctx, kind, id, name) {
    var entity = { kind: kind, id: id };
    var enter = function () {
      if (ctx.onHotEntity) ctx.onHotEntity(entity);
      else VA.lightMap(ctx.model || null, entity);
    };
    var leave = function () {
      if (ctx.onHotEntity) ctx.onHotEntity(null);
      else VA.lightMap(ctx.model || null, null);
    };
    el.onmouseenter = enter;
    el.onmouseleave = leave;
    el.onfocus = enter;
    el.onblur = leave;
    el.onclick = function (event) {
      if (event && event.stopPropagation) event.stopPropagation();
      if (ctx.onSelectEntity) ctx.onSelectEntity(entity);
    };
    el.onkeydown = function (event) {
      if (!event || (event.key !== "Enter" && event.key !== " ")) return;
      if (event.preventDefault) event.preventDefault();
      if (ctx.onSelectEntity) ctx.onSelectEntity(entity);
    };
    el.setAttribute("tabindex", "0");
    el.setAttribute("role", "button");
    el.setAttribute("aria-label", name || String(id));
    return el;
  }

  function title(el, text) {
    var t = node("title", {});
    t.textContent = text;
    el.appendChild(t);
    return el;
  }

  function rect(cls, r, extra) {
    return VA.svg("rect", cls, Object.assign({ x: r.x, y: r.y, width: r.w, height: r.h }, extra || {}));
  }

  function text(cls, x, y, str, attrs) {
    var t = VA.svg("text", cls, Object.assign({ x: x, y: y }, attrs || {}));
    t.textContent = str;
    return t;
  }

  // A part's name is wrapped and placed by the layout (map.js's
  // `box.nameBlock`: the corner its jumpers leave clear); a child's, which
  // has no jumpers, is wrapped here with the same estimate.
  // THE RENDER. `ctx` is renderTopoPane's context: `topoProj` (its `model`
  // block and its `map` file), `model` (the page's model object, for the
  // light), `selectedEntity`, `onHotEntity`, `onSelectEntity`,
  // `onMapView` (each view it takes), `onPainted`, and the study's `lit`,
  // `study`, `stack` and `unlitStyle` (the route, VA.mapRouteKeys); `mapRegion` {width, height}
  // stands in for the root's own size where there is no layout (the shim).
  VA.renderTopoMap = function (root, ctx) {
    var topoProj = ctx.topoProj;
    var modelView = topoProj && topoProj.model;
    var M = VA.MAP;
    VA.clear(root);
    root.className = "tv__scroll tv__scroll--map";
    root.mapFit = null;
    var geo = VA.mapLayout(modelView, topoProj && topoProj.map, M);
    if (!geo) {
      root.appendChild(VA.el("p", "muted", "This model has no map."));
      if (ctx.onPainted) ctx.onPainted();
      return root;
    }
    var model = ctx.model || null;
    var reg = registry();
    reg.topologyId = geo.topologyId;
    reg.geometry = geo;
    VA.lastMapLight = reg;

    var hscroll = VA.el("div", "tv__hscroll tv__hscroll--map");
    // A kind of container the Groups popover switches off (VA.GROUP_KINDS)
    // is hidden by a class on the drawing, so nothing it holds moves and the
    // counts still find a district per body and a box per part.
    var hidden = (VA.GROUP_KINDS || []).filter(function (k) {
      return ctx.groupKinds && ctx.groupKinds[k.id] === false;
    }).map(function (k) { return " tv__map--no-" + k.id; }).join("");
    // A study's route (VA.mapRouteKeys): a chain study's lit set is its
    // chain (VA.studyLitSet), a kinematic page hands its own in. It is drawn
    // in the study's colour, its kind's, as the grid's bracket is; the rest
    // is dimmed or, under "Unused: hidden" (VA.UNLIT_STYLES), not drawn --
    // hidden in place, so nothing on the route moves.
    var lit = ctx.lit || (ctx.study ? VA.studyLitSet(ctx.study, topoProj) : null);
    var route = VA.mapRouteKeys(model, lit);
    var routeCls = !route ? "" : " tv__map--route tv__map--route-" + (ctx.stack ? "kinematic" : "chain") +
      (ctx.unlitStyle === "hide" ? " tv__map--unlit-hidden" : "");
    var svg = VA.svg("svg", "tv__map" + hidden + routeCls, { width: "100%", height: "100%" });
    svg.setAttribute("data-topology", geo.topologyId);
    svg.appendChild(VA.mapSymbolDefs());
    var world = VA.svg("g", "map__world");
    var layer = {};
    // A district's name sits over the assemblies' outlines, which may cross
    // a district's border (2026-11-19), and under everything else.
    ["districts", "assemblies", "districtnames", "boxes", "jumpers", "connectors", "pins", "names"].forEach(function (name) {
      layer[name] = VA.svg("g", "map__layer map__layer--" + name);
      world.appendChild(layer[name]);
    });

    // Districts: one per body, in the body's own ink (the DAG's tint
    // classes, topology.css's .tv__fill--t*), named at the top-left.
    geo.bodies.forEach(function (body) {
      var tintCls = " tv__fill--t" + body.tint;
      var g = VA.svg("g", "map__body" + tintCls);
      // A wide transparent twin of the border takes the pointer: the drawn
      // border is dashed and two pixels, and a click in a dash gap landed on
      // the drawing (the click-around found it).
      // The field inside takes a click and nothing else: a press there
      // that does not move selects the body (a press that moves pans), but
      // passing over it lights nothing -- the pointer crosses a district on
      // its way to every part in it.
      var field = rect("map__districtfield", body, { rx: M.district.radius, ry: M.district.radius });
      field.onclick = function (event) {
        if (event && event.stopPropagation) event.stopPropagation();
        if (ctx.onSelectEntity) ctx.onSelectEntity({ kind: VA.FOCUS_KINDS.body, id: body.id });
      };
      g.appendChild(field);
      var hit = rect("map__districthit", body, { rx: M.district.radius, ry: M.district.radius });
      register(reg, hit, "map__districthit", VA.FOCUS_KINDS.body, body.id);
      wire(hit, ctx, VA.FOCUS_KINDS.body, body.id, body.name);
      title(hit, body.name);
      g.appendChild(hit);
      var r = rect("map__district", body, { rx: M.district.radius, ry: M.district.radius });
      register(reg, r, "map__district" + tintCls, VA.FOCUS_KINDS.body, body.id);
      g.appendChild(r);
      var name = text("map__bodyname", body.x + 14, body.y + 8 + M.font.body, body.name,
        { "font-size": M.font.body });
      register(reg, name, "map__bodyname", VA.FOCUS_KINDS.body, body.id);
      wire(name, ctx, VA.FOCUS_KINDS.body, body.id, body.name);
      // In its body's ink, in the layer over the outlines.
      var nameG = VA.svg("g", "map__body" + tintCls);
      nameG.appendChild(name);
      layer.districtnames.appendChild(nameG);
      layer.districts.appendChild(g);
    });

    // An assembly's outline round its own box and its children's. An
    // assembly with no box (VA.mapOutlined) IS its outline: the part's one
    // drawing, named at its top-left -- its number, then its everyday name
    // -- and its border and name are the part's control, as a box's are.
    geo.assemblies.forEach(function (a) {
      var tint = tintOf(geo, a.body);
      if (!a.outline) {
        var r = rect("map__assembly" + tint + routeClass(route, key(VA.FOCUS_KINDS.part, a.id)), a,
          { rx: M.assembly.radius, ry: M.assembly.radius });
        r.setAttribute("data-assembly", a.id);
        layer.assemblies.appendChild(r);
        return;
      }
      var g = VA.svg("g", "map__outlinegroup");
      g.setAttribute("data-assembly", a.id);
      var hit = rect("map__outlinehit", a, { rx: M.assembly.radius, ry: M.assembly.radius });
      register(reg, hit, "map__outlinehit", VA.FOCUS_KINDS.part, a.id);
      wire(hit, ctx, VA.FOCUS_KINDS.part, a.id, a.label);
      title(hit, a.label);
      g.appendChild(hit);
      var line = rect("map__outline" + tint, a, { rx: M.assembly.radius, ry: M.assembly.radius });
      register(reg, line, "map__outline" + tint, VA.FOCUS_KINDS.part, a.id);
      g.appendChild(line);
      var name = text("map__outlinename", a.nameAt.x, a.nameAt.y, a.nameAt.text,
        { "font-size": M.font.assembly, "text-anchor": a.nameAt.anchor });
      register(reg, name, "map__outlinename", VA.FOCUS_KINDS.part, a.id);
      wire(name, ctx, VA.FOCUS_KINDS.part, a.id, a.label);
      title(name, a.label);
      g.appendChild(name);
      layer.assemblies.appendChild(g);
    });

    // Boxes: one per part, its label inside. A child's box is small and
    // carries its name alone.
    geo.boxes.forEach(function (box) {
      var tint = tintOf(geo, box.body);
      var base = "map__box" + (box.child ? " map__box--child" : "") + tint;
      var g = VA.svg("g", "map__part");
      g.setAttribute("data-part", box.id);
      var hit = rect("map__boxhit", box, { rx: M.box.radius, ry: M.box.radius });
      register(reg, hit, "map__boxhit", VA.FOCUS_KINDS.part, box.id);
      wire(hit, ctx, VA.FOCUS_KINDS.part, box.id, box.label);
      title(hit, box.label);
      g.appendChild(hit);
      var r = rect("map__box", box, { rx: M.box.radius, ry: M.box.radius });
      register(reg, r, base, VA.FOCUS_KINDS.part, box.id);
      g.appendChild(r);
      var nameG = VA.svg("g", "map__partname" + tint);
      register(reg, nameG, "map__partname" + tint, VA.FOCUS_KINDS.part, box.id);
      wire(nameG, ctx, VA.FOCUS_KINDS.part, box.id, box.label);
      title(nameG, box.label);
      if (box.child) {
        var kidLines = VA.mapWrapText(box.name || box.label, box.w - 16, M.font.child, 2);
        var ky = box.y + box.h / 2 - (kidLines.length - 1) * (M.font.child + 2) / 2 + M.font.child * 0.36;
        kidLines.forEach(function (l, i) {
          nameG.appendChild(text("map__partname-text", box.x + 8, ky + i * (M.font.child + 2), l,
            { "font-size": M.font.child }));
        });
      } else {
        var nb = box.nameBlock;
        nb.lines.forEach(function (l) {
          nameG.appendChild(text(l.kind === "number" ? "map__partnumber-text" : "map__partname-text", nb.x, l.y, l.text,
            { "font-size": l.font, "text-anchor": nb.anchor }));
        });
      }
      g.appendChild(nameG);
      layer.boxes.appendChild(g);
    });

    // Jumpers: one per dimension, inside its part, between its two ends.
    geo.jumpers.forEach(function (j) {
      var g = VA.svg("g", "map__jumper");
      var hit = VA.svg("path", "map__jumperhit", { d: j.d, fill: "none" });
      var line = VA.svg("path", "map__jumperline", { d: j.dimension ? dimensionLine(j.dimension.line, M) : j.d,
                                                     fill: "none" });
      register(reg, g, "map__jumper" + (j.dimension ? " map__jumper--dimension" : ""), VA.FOCUS_KINDS.dimension, j.id);
      wire(g, ctx, VA.FOCUS_KINDS.dimension, j.id, j.name);
      title(g, j.name);
      g.appendChild(hit);
      if (j.dimension) {
        g.appendChild(VA.svg("path", "map__jumperext", { d: j.dimension.ext.map(function (leg) {
          return leg.map(function (p, i) { return (i ? "L" : "M") + p.x + " " + p.y; }).join(" ");
        }).join(" "), fill: "none" }));
      }
      g.appendChild(line);
      layer.jumpers.appendChild(g);
    });

    // Connectors: one per interface, with the joint's symbol at its middle,
    // the route broken under the symbol. Heavier between two bodies.
    geo.connectors.forEach(function (c) {
      var between = c.within === null || c.within === undefined;
      var base = "map__connector" + (between ? " map__connector--between" : "") +
        (c.bundled ? " map__connector--bundled" : "");
      var g = VA.svg("g", "map__connector");
      g.setAttribute("data-joint", c.joint || "");
      var hit = VA.svg("path", "map__connectorhit", { d: c.d, fill: "none" });
      var line = VA.svg("path", "map__connectorline", { d: c.d, fill: "none" });
      g.appendChild(hit);
      g.appendChild(line);
      if (c.symbol) {
        var s = M.symbol;
        var sym = VA.svg("g", "map__symbol map__symbol--" + c.symbol, {
          transform: "translate(" + c.mid.x + " " + c.mid.y + ") rotate(" + c.mid.angle + ")",
        });
        sym.setAttribute("data-symbol", c.symbol);
        if (VA.MAP_SYMBOLS[c.symbol].mask) {
          sym.appendChild(VA.svg("rect", "map__symbolmask", { x: -s * 0.4, y: -s / 2, width: s * 0.8, height: s }));
        }
        var use = node("use", { href: "#" + VA.mapSymbolId(c.symbol), x: -s / 2, y: -s / 2, width: s, height: s });
        use.setAttribute("class", "map__symboluse");
        sym.appendChild(use);
        title(sym, c.name + " — " + VA.MAP_SYMBOLS[c.symbol].label);
        g.appendChild(sym);
      }
      register(reg, g, base, VA.FOCUS_KINDS.interface, c.id);
      wire(g, ctx, VA.FOCUS_KINDS.interface, c.id, c.name);
      title(g, c.name);
      layer.connectors.appendChild(g);
    });

    // Pins: one per feature that ends an interface, on its part's
    // perimeter, with its short label beside it -- shown on hover and when
    // lit (map.css). An inner mark for a feature that ends none.
    // A pin's label sits just inside its box -- clear of the routes -- except
    // a top pin's, which sits above the box, and a bottom pin's, below it:
    // inside, it landed on the part's own name (the 11-16 click-around found
    // "mount end bearing centre" written over "212956-005"), and a name may
    // sit at any corner of its box since the map was drawn tall.
    var labelAt = function (pin, side) {
      var o = 12;
      // A flank pin's label sits just below its pin, inside the box: level
      // with a mid-height pin it could touch a two-line name's second line.
      if (side === "left") return { x: pin.x + o, y: pin.y + o + M.font.pin * 0.8, anchor: "start" };
      // A right flank's label steps a line lower where a left flank's pin of
      // the same part is level with it: the two labels meet mid-box (the
      // tangential link, once the map was drawn tall).
      if (side === "right") {
        var level = geo.pins.some(function (q) {
          return q.part === pin.part && q.side === "left" && Math.abs(q.y - pin.y) < 2 * M.font.pin;
        });
        return { x: pin.x - o, y: pin.y + o + M.font.pin * (level ? 2 : 0.8), anchor: "end" };
      }
      if (side === "top") return { x: pin.x, y: pin.y - o, anchor: "middle" };
      return { x: pin.x, y: pin.y + o + M.font.pin * 0.8, anchor: "middle" };
    };
    // A feature with a pin toward each partner (map.js, step 3) is one
    // entity: one group holds all its pins, each with the feature's label,
    // so a hover or a selection lights every one of them.
    var pinGroups = [];
    var groupOf = {};
    geo.pins.forEach(function (pin) {
      if (!groupOf[pin.id]) { groupOf[pin.id] = []; pinGroups.push(groupOf[pin.id]); }
      groupOf[pin.id].push(pin);
    });
    pinGroups.forEach(function (group) {
      var pin = group[0];
      var tint = tintOf(geo, (modelView.parts || []).filter(function (p) { return p.id === pin.part; })
        .map(function (p) { return p.body; })[0]);
      var g = VA.svg("g", "map__pin" + tint);
      g.setAttribute("data-side", group.map(function (q) { return q.side; }).join(" "));
      group.forEach(function (q) {
        g.appendChild(VA.svg("circle", "map__pinhit", { cx: q.x, cy: q.y, r: M.pinR * 2 }));
        g.appendChild(VA.svg("circle", "map__pindot", { cx: q.x, cy: q.y, r: M.pinR }));
        var at = labelAt(q, q.side);
        g.appendChild(text("map__pinlabel", at.x, at.y, q.label,
          { "font-size": M.font.pin, "text-anchor": at.anchor }));
      });
      register(reg, g, "map__pin" + tint, VA.FOCUS_KINDS.feature, pin.id);
      wire(g, ctx, VA.FOCUS_KINDS.feature, pin.id, pin.label);
      title(g, pin.label);
      layer.pins.appendChild(g);
    });
    geo.marks.forEach(function (mark) {
      var g = VA.svg("g", "map__pin map__pin--inner");
      g.appendChild(VA.svg("circle", "map__pinhit", { cx: mark.x, cy: mark.y, r: M.pinR * 2 }));
      g.appendChild(VA.svg("rect", "map__pinmark", { x: mark.x - M.pinR + 1, y: mark.y - M.pinR + 1,
        width: 2 * M.pinR - 2, height: 2 * M.pinR - 2 }));
      g.appendChild(text("map__pinlabel", mark.x, mark.y - 12, mark.label,
        { "font-size": M.font.pin, "text-anchor": "middle" }));
      register(reg, g, "map__pin map__pin--inner", VA.FOCUS_KINDS.feature, mark.id);
      wire(g, ctx, VA.FOCUS_KINDS.feature, mark.id, mark.label);
      title(g, mark.label);
      layer.pins.appendChild(g);
    });

    svg.appendChild(world);
    hscroll.appendChild(svg);
    root.appendChild(hscroll);

    // --- the view: fit on the first paint, then the reader's -----------------
    var size = regionSize(root, ctx);
    var view = views[geo.topologyId];
    var selectedKey = ctx.selectedEntity ? key(ctx.selectedEntity.kind, ctx.selectedEntity.id) : null;
    // The page's own fit of the drawing to a region of this size: the first
    // paint's, a resize's (below) and Fit's -- one function, so the three
    // cannot disagree.
    var fitTo = function (now) {
      return Object.assign(VA.mapFitView(geo.bounds, now.width, now.height), { auto: true, size: now });
    };
    if (!view || (view.auto && (view.size.width !== size.width || view.size.height !== size.height))) {
      view = Object.assign(fitTo(size), { selectedKey: view ? view.selectedKey : null });
    }
    // The selection, in its two tiers; a selection made anywhere else brings
    // its own element into view when it is off-screen, once per change.
    // The study's route, lit and the rest dimmed or hidden; the selection
    // and the hover still light either.
    markRoute(reg, route);
    var selectedKeys = applySelection(reg, model, ctx.selectedEntity || null);
    if (selectedKey !== view.selectedKey) {
      view.selectedKey = selectedKey;
      var target = entityRect(geo, selectedKeys.own, reg);
      if (target && size.width > 0) {
        var moved = VA.mapBringIntoView(view, target, size.width, size.height, 24);
        if (moved !== view) view = Object.assign({}, view, moved, { auto: false });
      }
    }
    views[geo.topologyId] = view;
    world.setAttribute("transform", VA.mapTransform(view));
    svg.setAttribute("data-zoom", String(Math.round(view.k * 1000) / 1000));

    var setView = function (next, byHand) {
      view = Object.assign({}, view, next, byHand ? { auto: false } : {});
      views[geo.topologyId] = view;
      world.setAttribute("transform", VA.mapTransform(view));
      svg.setAttribute("data-zoom", String(Math.round(view.k * 1000) / 1000));
      if (ctx.onMapView) ctx.onMapView(view);
    };
    // Fit: the toolbar's control and the `0` key come here (topology_app.js's
    // fitDag), as a reader's own hand.
    root.mapFit = function () { setView(fitTo(regionSize(root, ctx)), false); };
    root.mapView = function () { return view; };
    wireView(svg, root, setView, function () { return view; });
    watchResize(root, function () {
      if (!views[geo.topologyId] || !views[geo.topologyId].auto) return;
      root.mapFit();
    });

    if (ctx.onMapView) ctx.onMapView(view);
    if (ctx.onPainted) ctx.onPainted();
    return root;
  };

  // A dimension line between two points with an open arrowhead at each end,
  // pointing out to its extension line: one path, so it takes `fill: none`
  // like every other curve here.
  function dimensionLine(ends, M) {
    var p = ends[0], q = ends[1];
    var len = Math.hypot(q.x - p.x, q.y - p.y) || 1;
    var ux = (q.x - p.x) / len, uy = (q.y - p.y) / len;
    var a = M.dimension.arrow, w = a * 0.45;
    var head = function (tip, dx, dy) {
      var bx = tip.x + dx * a, by = tip.y + dy * a;
      return " M" + r2(bx - dy * w) + " " + r2(by + dx * w) + " L" + tip.x + " " + tip.y +
        " L" + r2(bx + dy * w) + " " + r2(by - dx * w);
    };
    return "M" + p.x + " " + p.y + " L" + q.x + " " + q.y + head(p, ux, uy) + head(q, -ux, -uy);
  }

  function r2(n) { return Math.round(n * 100) / 100; }

  function tintOf(geo, bodyId) {
    for (var i = 0; i < geo.bodies.length; i++) {
      if (geo.bodies[i].id === bodyId) return " tv__fill--t" + geo.bodies[i].tint;
    }
    return "";
  }

  // The world rect of a selection's own entities (the first one with a
  // place): a part's box (an outline, for an assembly with none), a body's district, a pin's point, a jumper's or a
  // connector's middle.
  function entityRect(geo, ownKeys, reg) {
    for (var i = 0; i < (ownKeys || []).length; i++) {
      var k = ownKeys[i];
      var bar = k.indexOf(":");
      var kind = k.slice(0, bar), id = k.slice(bar + 1);
      var found = null;
      if (kind === VA.FOCUS_KINDS.body) found = geo.bodies.filter(function (b) { return b.id === id; })[0];
      else if (kind === VA.FOCUS_KINDS.part) {
        found = geo.boxes.concat(geo.assemblies.filter(function (a) { return a.outline; }))
          .filter(function (b) { return b.id === id; })[0];
      }
      else if (kind === VA.FOCUS_KINDS.feature) {
        var pin = geo.pins.concat(geo.marks).filter(function (p) { return p.id === id; })[0];
        if (pin) found = { x: pin.x - 20, y: pin.y - 20, w: 40, h: 40 };
      } else if (kind === VA.FOCUS_KINDS.dimension) {
        var j = geo.jumpers.filter(function (x) { return x.id === id; })[0];
        if (j) found = { x: j.mid.x - 20, y: j.mid.y - 20, w: 40, h: 40 };
      } else if (kind === VA.FOCUS_KINDS.interface) {
        var c = geo.connectors.filter(function (x) { return x.id === id; })[0];
        if (c) found = { x: c.mid.x - 30, y: c.mid.y - 30, w: 60, h: 60 };
      }
      if (found) return found;
    }
    return null;
  }

  function regionSize(root, ctx) {
    var w = root && typeof root.clientWidth === "number" ? root.clientWidth : 0;
    var h = root && typeof root.clientHeight === "number" ? root.clientHeight : 0;
    if (!(w > 0) || !(h > 0)) {
      var given = ctx.mapRegion || {};
      w = given.width || 0;
      h = given.height || 0;
    }
    return { width: w, height: h };
  }

  // The wheel zooms about the pointer, and a press anywhere but a pin, a
  // jumper or a connector may pan: the drawing's empty space, a district's
  // field, a box's interior. A press that moves past VA.MAP_DRAG_SLOP is a
  // pan and its click is swallowed; a press that does not is a click on
  // whatever is under it -- a box's interior selects its part, exactly as
  // its name does (the walk of 2026-11-16 found a click inside the hub's box
  // selected nothing). The pointer is captured only once the press moves, so
  // a still click lands on its own element. Both stop at this element so the
  // page's own DAG zoom never sees them.
  VA.MAP_DRAG_SLOP = 4;
  var PANNABLE = ["map__districthit", "map__districtfield", "map__boxhit"];
  function wireView(svg, root, setView, current) {
    if (!svg.addEventListener) return;
    svg.addEventListener("wheel", function (event) {
      event.preventDefault();
      if (event.stopPropagation) event.stopPropagation();
      var r = svg.getBoundingClientRect ? svg.getBoundingClientRect() : { left: 0, top: 0 };
      setView(VA.mapZoomAt(current(), event.deltaY, event.clientX - r.left, event.clientY - r.top), true);
    }, { passive: false });
    var drag = null;
    var swallow = false;
    svg.addEventListener("pointerdown", function (event) {
      if (event.button !== 0 || !event.target) return;
      var t = event.target;
      var pannable = t === svg || (t.classList && PANNABLE.some(function (c) { return t.classList.contains(c); }));
      if (!pannable) return;
      drag = { x0: event.clientX, y0: event.clientY, x: event.clientX, y: event.clientY,
               moved: false, pointerId: event.pointerId };
      swallow = false;
      if (event.stopPropagation) event.stopPropagation();
    });
    svg.addEventListener("pointermove", function (event) {
      if (!drag) return;
      if (!drag.moved) {
        if (Math.hypot(event.clientX - drag.x0, event.clientY - drag.y0) < VA.MAP_DRAG_SLOP) return;
        drag.moved = true;
        root.classList.add("tv__scroll--zoomgrab");
        if (svg.setPointerCapture) {
          try { svg.setPointerCapture(drag.pointerId); } catch (err) { /* synthetic */ }
        }
      }
      var dx = event.clientX - drag.x, dy = event.clientY - drag.y;
      if (!dx && !dy) return;
      drag.x = event.clientX; drag.y = event.clientY;
      setView(VA.mapPan(current(), dx, dy), true);
    });
    var release = function () {
      if (drag && drag.moved) swallow = true;
      drag = null;
      root.classList.remove("tv__scroll--zoomgrab");
    };
    svg.addEventListener("pointerup", release);
    svg.addEventListener("pointercancel", release);
    // A pan's click is no click: caught on the way down, before the box
    // under the pointer sees it.
    svg.addEventListener("click", function (event) {
      if (!swallow) return;
      swallow = false;
      if (event.stopPropagation) event.stopPropagation();
      if (event.preventDefault) event.preventDefault();
    }, true);
  }

  // The region's size moved with no repaint (the 3D pane opened or closed, a
  // divider dragged): a view the page fitted is fitted again. One observer
  // per root, replaced each paint.
  function watchResize(root, onResize) {
    if (typeof ResizeObserver !== "function" || !root) return;
    if (root.mapResizeObserver) root.mapResizeObserver.disconnect();
    var last = regionSize(root, {});
    var observer = new ResizeObserver(function () {
      var now = regionSize(root, {});
      if (now.width === last.width && now.height === last.height) return;
      last = now;
      onResize();
    });
    observer.observe(root);
    root.mapResizeObserver = observer;
  }

})(window.ViewerApp = window.ViewerApp || {});
