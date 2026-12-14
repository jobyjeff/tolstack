// The one sheet of a kinematic study (the_study_prints_as_one_sheet,
// 2026-12-09; scope row S14): what Jeff sends another engineer to say whether
// the measure at the stops meets its requirement. One landscape letter page
// from the browser's print dialog, and the same page on screen, reached from
// the study's page and by its own address (`topology.html?kinematic=<id>&
// sheet=1`).
//
// It shows the study composed from the features alone (strategy, 2026-12-09):
// the first cut appears once, as one line under the result. It reads the
// projection as it is -- every number is the builder's, printed at the
// projection's precision, and nothing is added up here (README, "The one
// rule"). What the projection does not carry is not on the sheet.
//
// VA.kinematicSheet is the model (plain data, tested in the fast tier);
// VA.renderKinematicSheet draws it. A study with no composed block has no
// sheet: the model is null and the study's page offers no control.
(function (VA) {
  "use strict";

  // The query param that opens a study's sheet in place of its page.
  VA.SHEET_PARAM = "sheet";

  // How many of a stop's rows the sheet lists, largest first.
  VA.SHEET_LARGEST = 5;

  // What the result leaves out by method, by name: the scope of record's
  // out-of-scope rows (docs/SCOPE_end_stop_feature_solver.md, O1 to O6) in
  // the order the sheet names them. tests/test_sheet_exclusions_are_paired.py
  // holds the keys to that table's rows.
  VA.SHEET_EXCLUSIONS = Object.freeze([
    { scope: "O4", words: "temperature" },
    { scope: "O5", words: "deflection under the gas spring's load" },
    { scope: "O2", words: "MMC and LMC bonus tolerance" },
    { scope: "O1", words: "a datum feature's own form error" },
    { scope: "O3", words: "profile of a surface other than a plane, cylinder or sphere" },
    { scope: "O6", words: "Monte Carlo and as-built distributions" },
  ]);

  // The rulings a zero stands on, by the feature layer's rule that holds the
  // row (`composed.edges[].statements[].rule`). A held row under a rule this
  // table does not name still prints, under that rule's own name.
  VA.SHEET_RULINGS = Object.freeze({
    spherical: { words: "the ball joints: zero radial play" },
    press_fit: { words: "the pressed and swaged races and bushings: held by their fit" },
    ruled_zero: { words: "the races' and bushings' own offsets: zero" },
  });

  // A ruling's date, off the forge note its citation names
  // (`forge note 20261202T173820_lb9fv7`).
  var NOTE_DATE = /(\d{4})(\d{2})(\d{2})T\d{6}/;

  VA.parseSheetParam = function (search) {
    return new RegExp("[?&]" + VA.SHEET_PARAM + "=1(&|$)").test(String(search || ""));
  };

  // The sheet's address for a study, or null when the study has no sheet.
  VA.kinematicSheetHref = function (study, mock) {
    if (!VA.kinematicComposed(study)) return null;
    return VA.viewerLink({ kinematic: study.id, mock: !!mock }) + "&" + VA.SHEET_PARAM + "=1";
  };

  function words(text) {
    return String(text || "").replace(/_/g, " ");
  }

  function byId(list) {
    var out = {};
    (list || []).forEach(function (x) { out[x.id] = x; });
    return out;
  }

  // Every first-cut row of the study, its stop-position groups' children
  // too: { edge: row }, the first stop's that carries the edge.
  function firstCutRows(study) {
    var out = {};
    (study.stops || []).forEach(function (s) {
      var rows = (s.rows || []).concat([].concat.apply([], (s.groups || []).map(function (g) {
        return g.children || [];
      })));
      rows.forEach(function (r) { if (r.edge && !out[r.edge]) out[r.edge] = r; });
    });
    return out;
  }

  function topologyEdge(topologies, topologyId, edgeId) {
    var t = VA.findTopology(topologies, topologyId);
    var edges = (t && t.edges) || [];
    for (var i = 0; i < edges.length; i++) if (edges[i].id === edgeId) return { t: t, e: edges[i] };
    return { t: t, e: null };
  }

  // The part an edge is on, in the projection's label (number, then
  // everyday name); an interface names the parts of its two ends.
  function partWords(topologies, topologyId, edgeId) {
    var found = topologyEdge(topologies, topologyId, edgeId);
    if (!found.e) return null;
    var parts = byId(found.t.parts);
    if (found.e.part) return parts[found.e.part] ? VA.componentLabel(parts[found.e.part]) : null;
    var nodes = byId(found.t.nodes);
    var seen = [];
    [found.e.from, found.e.to].forEach(function (n) {
      ((nodes[n] && nodes[n].parts) || []).forEach(function (p) {
        var label = parts[p] ? VA.componentLabel(parts[p]) : null;
        if (label && seen.indexOf(label) === -1) seen.push(label);
      });
    });
    return seen.length ? seen.join(" / ") : null;
  }

  function citationOf(firstCut, topologies, topologyId, edgeId) {
    var cut = firstCut[edgeId];
    if (cut && cut.citation) return cut.citation;
    var found = topologyEdge(topologies, topologyId, edgeId);
    return (found.e && found.e.dimension && found.e.dimension.source_ref) || null;
  }

  // A drawing reference in a reader's words, and its link into
  // drawing-checker where the crop index resolved it to a run.
  function drawingOf(citation, crops, config, topologyId, edgeId) {
    if (!citation || !citation.document) return null;
    var text = citation.document + (citation.sheet ? " sheet " + citation.sheet : "");
    var byTopology = (crops && crops.by_topology) || {};
    var entry = (byTopology[topologyId] || {})[edgeId] || null;
    return { text: text, href: VA.runUrl(config, entry) };
  }

  function stopsInCheckOrder(study, composed) {
    var order = (study.checks || []).map(function (ch) { return ch.stop; });
    var rank = function (s) {
      var i = order.indexOf(s.id);
      return i === -1 ? order.length : i;
    };
    return (composed.stops || []).slice().sort(function (a, b) { return rank(a) - rank(b); });
  }

  function marginWords(margin, n) {
    if (typeof margin !== "number") return "—";
    return (margin >= 0 ? "meets by " : "misses by ") + n(Math.abs(margin));
  }

  function rowsWord(count) {
    return count + (count === 1 ? " row" : " rows");
  }

  // The sheet as plain data, or null when the study has no composed block.
  // `opts`: { decimals, topologies, crops, config }.
  VA.kinematicSheet = function (study, opts) {
    var c = VA.kinematicComposed(study);
    if (!c) return null;
    opts = opts || {};
    var decimals = opts.decimals;
    var n = function (v) { return VA.kinematicNumber(v, decimals); };
    var unit = study.units || null;
    var firstStops = byId(study.stops);
    var label = function (stopId) {
      return (firstStops[stopId] && firstStops[stopId].label) || stopId;
    };
    var stops = stopsInCheckOrder(study, c);
    var checksByStop = {};
    (c.checks || []).forEach(function (ch) { checksByStop[ch.stop] = ch; });
    var firstChecks = {};
    (study.checks || []).forEach(function (ch) { firstChecks[ch.stop] = ch; });
    var firstCut = firstCutRows(study);

    // 1. Title and one line of provenance.
    var model = VA.findTopology(opts.topologies, study.topology);
    var built = c.built_from || {};
    var provenance = [
      model ? model.title || model.id : study.topology,
      built.sweep || (study.sweep && study.sweep.run_id)
        ? "sweep " + (built.sweep || study.sweep.run_id) : null,
      built.sha ? "built from " + String(built.sha).slice(0, 8) : null,
      built.built_at ? String(built.built_at).slice(0, 10) : null,
    ].filter(Boolean).join(" · ");

    // 2. The result, one row per stop.
    var unitHead = function (text) { return unit ? text + " (" + unit + ")" : text; };
    var result = {
      head: ["stop", "requirement", unitHead("nominal"), unitHead("worst case"),
             unitHead("RSS"), "result", "left open"],
      rows: stops.map(function (s) {
        var ch = checksByStop[s.id] || null;
        var open = VA.kinematicOpenCount(s.rows || []);
        var chains = (s.declared_gaps || []).length;
        var left = [open.count ? rowsWord(open.count) : null,
          chains ? chains + (chains === 1 ? " chain" : " chains") : null].filter(Boolean);
        var cell = ch && ch.limit && ch.limit.source_ref && ch.limit.source_ref.cell;
        var verdict = ch ? VA.VERDICTS[ch.verdict] : null;
        return {
          stop: s.id,
          verdict: ch ? ch.verdict : null,
          verdictTitle: verdict ? verdict.says : ch ? VA.unlabelledVerdictText(ch.verdict) : null,
          open: left.length > 0,
          cells: [
            label(s.id),
            ch && ch.limit ? VA.kinematicLimitWords(ch, decimals) + (cell ? ", " + cell : "") : "—",
            n(s.nominal_measure),
            "±" + n(s.worst_case_half),
            "±" + n(s.rss_half),
            ch ? marginWords(ch.margin, n) + " · RSS " + marginWords(ch.rss_margin, n) : "—",
            left.length ? left.join(" · ") : "none",
          ],
        };
      }),
    };

    // ...and the first cut, once, under it.
    var cut = stops.filter(function (s) { return firstStops[s.id]; }).map(function (s) {
      var ch = firstChecks[s.id];
      return label(s.id) + " ±" + n(firstStops[s.id].worst_case_half) +
        (ch && typeof ch.margin === "number"
          ? ", worst case " + marginWords(ch.margin, n) : "");
    });
    var firstCutLine = cut.length ? "First cut, from the bands alone: " + cut.join(" · ") : null;

    // 3. What the result leaves out: the open rows (every stop's, once,
    // grouped by who they wait on), the chains not authored, the method's.
    var open = {};
    var openOrder = [];
    stops.forEach(function (s) {
      (s.rows || []).forEach(function (r) {
        if (r.kind !== "gap") return;
        if (!open[r.edge]) { open[r.edge] = { row: r, at: [] }; openOrder.push(r.edge); }
        open[r.edge].at.push(s.id);
      });
    });
    var groups = VA.KINEMATIC_OPEN_GROUP_ORDER.map(function (g) {
      var rows = openOrder.filter(function (edge) {
        return VA.kinematicOpenGroup(open[edge].row.reason) === g;
      }).map(function (edge) {
        var o = open[edge];
        var part = partWords(opts.topologies, o.row.topology || study.topology, edge);
        var reason = VA.KINEMATIC_COMPOSED_GAP_REASONS[o.row.reason];
        return {
          edge: edge,
          text: (part ? part + ": " : "") + (o.row.name || edge) +
            (o.at.length < stops.length
              ? " (" + o.at.map(label).join(", ") + " only)" : ""),
          title: reason ? reason.words : VA.unlabelledKinematicText("reason", o.row.reason),
        };
      });
      var count = rows.length;
      return { group: g, rows: rows,
               words: rowsWord(count) + (count === 1 ? " waits on " : " wait on ") +
                 VA.KINEMATIC_OPEN_GROUPS[g].sheet };
    }).filter(function (g) { return g.rows.length; });
    var chains = [];
    var chainSeen = {};
    stops.forEach(function (s) {
      (s.declared_gaps || []).forEach(function (g) {
        if (chainSeen[g.study]) return;
        chainSeen[g.study] = true;
        chains.push({ title: g.title || g.study, gap: g.gap || null });
      });
    });

    // 4. The largest rows of each stop, as one table: every stop's
    // VA.SHEET_LARGEST largest terms, each once, with its share at every
    // stop, largest first.
    var atStop = stops.map(function (s) {
      var by = {};
      (s.rows || []).forEach(function (r) { by[r.edge] = r; });
      return by;
    });
    var shareOf = function (r) {
      if (!r) return "—";
      if (r.kind === "term") return "±" + n(r.contribution);
      if (r.kind === "zero") return "0";
      return VA.KINEMATIC_COMPOSED_ROW_KINDS.gap.words;
    };
    var size = function (r) {
      return r && r.kind === "term" && typeof r.contribution === "number"
        ? Math.abs(r.contribution) : 0;
    };
    var chosen = [];
    stops.forEach(function (s) {
      (s.rows || []).filter(function (r) { return size(r) > 0; }).sort(function (a, b) {
        return size(b) - size(a);
      }).slice(0, VA.SHEET_LARGEST).forEach(function (r) {
        if (chosen.indexOf(r.edge) === -1) chosen.push(r.edge);
      });
    });
    var largestOf = function (edge) {
      return Math.max.apply(null, atStop.map(function (by) { return size(by[edge]); }));
    };
    chosen.sort(function (a, b) { return largestOf(b) - largestOf(a); });
    var largest = {
      head: ["part", "feature", "callout", "drawing"].concat(stops.map(function (s) {
        return label(s.id);
      })),
      stops: stops.map(function (s) { return s.id; }),
      rows: chosen.map(function (edge) {
        var r = null;
        atStop.forEach(function (by) { if (!r && size(by[edge]) > 0) r = by[edge]; });
        var topology = r.topology || study.topology;
        var citation = citationOf(firstCut, opts.topologies, topology, edge);
        var statements = [];
        (r.parts || []).forEach(function (p) {
          if (p.statement && statements.indexOf(p.statement) === -1) statements.push(p.statement);
        });
        return {
          edge: edge,
          part: partWords(opts.topologies, topology, edge) || "—",
          feature: r.name || edge,
          callout: statements.length ? statements.join(" / ")
            : (citation && citation.callout) || "—",
          drawing: drawingOf(citation, opts.crops, opts.config, topology, edge),
          shares: atStop.map(function (by) { return shareOf(by[edge]); }),
        };
      }),
    };

    // 5. The rulings the result stands on: every row held at zero, by the
    // rule that holds it, with the date its citation gives.
    var held = {};
    var heldOrder = [];
    stops.forEach(function (s) {
      (s.rows || []).forEach(function (r) {
        if (r.kind !== "zero") return;
        var edge = c.edges ? c.edges[r.edge] : null;
        ((edge && edge.statements) || []).forEach(function (st) {
          if (st.qualifier !== "held" || !st.rule) return;
          if (!held[st.rule]) { held[st.rule] = { edges: [], dates: [] }; heldOrder.push(st.rule); }
          var h = held[st.rule];
          if (h.edges.indexOf(r.edge) !== -1) return;
          h.edges.push(r.edge);
          var cited = firstCut[r.edge] && firstCut[r.edge].citation;
          var m = cited && cited.confidence === "ruled" && NOTE_DATE.exec(String(cited.document || ""));
          var date = m ? m[1] + "-" + m[2] + "-" + m[3] : null;
          if (date && h.dates.indexOf(date) === -1) h.dates.push(date);
        });
      });
    });
    var rulings = heldOrder.map(function (rule) {
      var known = VA.SHEET_RULINGS[rule];
      var h = held[rule];
      return {
        rule: rule,
        text: (known ? known.words : words(rule)) + " · " + rowsWord(h.edges.length) +
          (h.dates.length ? " · ruled " + h.dates.sort().join(", ") : ""),
      };
    });

    return {
      study: study.id,
      title: study.title || study.id,
      provenance: provenance,
      result: result,
      firstCut: firstCutLine,
      open: { groups: groups, chains: chains },
      exclusions: VA.SHEET_EXCLUSIONS.map(function (x) { return x.words; }),
      largest: largest,
      rulings: rulings,
    };
  };

  // --- drawing it ------------------------------------------------------------

  function table(className, head, rows) {
    var t = VA.el("table", className);
    var tr = VA.el("tr");
    head.forEach(function (text) { tr.appendChild(VA.el("th", null, text)); });
    t.appendChild(tr);
    rows.forEach(function (r) { t.appendChild(r); });
    return t;
  }

  function section(title) {
    var box = VA.el("section", "sheet__section");
    box.appendChild(VA.el("h2", "sheet__head", title));
    return box;
  }

  // `opts`: { backHref, onPrint } -- the two screen-only controls.
  VA.renderKinematicSheet = function (root, model, opts) {
    VA.clear(root);
    root.className = "sheet";
    if (!model) return root;
    root.setAttribute("data-study", model.study);
    opts = opts || {};

    var controls = VA.el("div", "sheet__controls");
    if (opts.backHref) {
      var back = VA.el("a", "sheet__back", "Back to the study");
      back.setAttribute("href", opts.backHref);
      controls.appendChild(back);
    }
    if (opts.onPrint) {
      var print = VA.el("button", "ghost sheet__print", "Print");
      print.onclick = opts.onPrint;
      controls.appendChild(print);
    }
    if (controls.childNodes.length) root.appendChild(controls);

    var header = VA.el("header", "sheet__header");
    header.appendChild(VA.el("h1", "sheet__title", model.title));
    header.appendChild(VA.el("p", "sheet__provenance", model.provenance));
    root.appendChild(header);

    root.appendChild(table("sheet__result", model.result.head, model.result.rows.map(function (r) {
      var tr = VA.el("tr");
      tr.setAttribute("data-stop", r.stop);
      r.cells.forEach(function (text, i) {
        var td = VA.el("td", i >= 2 && i <= 4 ? "num" : null, text);
        if (i === 5) {
          td.className = "sheet__verdict sheet__verdict--" +
            (VA.VERDICTS[r.verdict] ? r.verdict : "unknown");
          if (r.verdictTitle) td.setAttribute("title", r.verdictTitle);
        }
        if (i === 6 && r.open) td.className = "sheet__open";
        tr.appendChild(td);
      });
      return tr;
    })));
    if (model.firstCut) root.appendChild(VA.el("p", "sheet__firstcut", model.firstCut));

    var largest = section("The largest rows");
    largest.appendChild(table("sheet__rows", model.largest.head,
      model.largest.rows.map(function (r) {
        var tr = VA.el("tr");
        tr.setAttribute("data-edge", r.edge);
        tr.appendChild(VA.el("td", "sheet__part", r.part));
        tr.appendChild(VA.el("td", null, r.feature));
        tr.appendChild(VA.el("td", "sheet__callout", r.callout));
        var drawing = VA.el("td", "sheet__drawing");
        if (r.drawing && r.drawing.href) {
          var a = VA.el("a", null, r.drawing.text);
          a.setAttribute("href", r.drawing.href);
          drawing.appendChild(a);
        } else {
          drawing.textContent = r.drawing ? r.drawing.text : "—";
        }
        tr.appendChild(drawing);
        r.shares.forEach(function (share, i) {
          var td = VA.el("td", "num", share);
          td.setAttribute("data-stop", model.largest.stops[i]);
          tr.appendChild(td);
        });
        return tr;
      })));

    var cols = VA.el("div", "sheet__cols");
    var left = section("What the result leaves out");
    left.className += " sheet__section--open";
    model.open.groups.forEach(function (g) {
      var box = VA.el("div", "sheet__group");
      box.setAttribute("data-group", g.group);
      box.appendChild(VA.el("h3", "sheet__subhead", g.words));
      var ul = VA.el("ul", "sheet__list");
      g.rows.forEach(function (r) {
        var li = VA.el("li", null, r.text);
        li.setAttribute("data-edge", r.edge);
        li.setAttribute("title", r.title);
        ul.appendChild(li);
      });
      box.appendChild(ul);
      left.appendChild(box);
    });
    var chainsBox = null;
    if (model.open.chains.length) {
      var chains = chainsBox = VA.el("div", "sheet__group");
      chains.setAttribute("data-group", "chains");
      var count = model.open.chains.length;
      chains.appendChild(VA.el("h3", "sheet__subhead",
        count + (count === 1 ? " chain is" : " chains are") + " not authored yet"));
      var cl = VA.el("ul", "sheet__list");
      model.open.chains.forEach(function (ch) {
        cl.appendChild(VA.el("li", null, ch.title + (ch.gap ? ": " + ch.gap : "")));
      });
      chains.appendChild(cl);
    }
    cols.appendChild(left);

    var right = VA.el("div", "sheet__section sheet__side");
    if (chainsBox) right.appendChild(chainsBox);
    var method = VA.el("div", "sheet__group");
    method.setAttribute("data-group", "method");
    method.appendChild(VA.el("h3", "sheet__subhead", "Left out by the method"));
    var ml = VA.el("ul", "sheet__list");
    model.exclusions.forEach(function (words) { ml.appendChild(VA.el("li", null, words)); });
    method.appendChild(ml);
    right.appendChild(method);
    if (model.rulings.length) {
      var rulings = VA.el("div", "sheet__group");
      rulings.setAttribute("data-group", "rulings");
      rulings.appendChild(VA.el("h3", "sheet__subhead", "The rulings it stands on"));
      var rl = VA.el("ul", "sheet__list");
      model.rulings.forEach(function (r) {
        var li = VA.el("li", null, r.text);
        li.setAttribute("data-rule", r.rule);
        rl.appendChild(li);
      });
      rulings.appendChild(rl);
      right.appendChild(rulings);
    }
    cols.appendChild(right);
    root.appendChild(cols);
    root.appendChild(largest);
    return root;
  };
})(window.ViewerApp = window.ViewerApp || {});
