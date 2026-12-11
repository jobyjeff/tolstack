// The model's hit-list (handoff every_feature_and_edge_is_on_a_hit_list,
// 2026-12-10): one row per feature and per edge of the open model, who signed
// it and what they found.
//
// The lines are built in Python (tolerance_stack/model_review.py, through
// scripts/build_model_review_projection.py) and carry their own snapshot and
// fingerprint; the sign-offs are the served copy of data/inbox/model-review/.
// This file folds the one against the other exactly as model_review.fold does
// (tests/test_model_review.py folds one log in both), draws the table, and
// builds the event Jeff's sign-off writes -- the snapshot it vouches for is
// the line's own, copied, never computed here.
//
//   mark  name                 kind        value            who · when
//   ----  ground ---------------------------------------------------------
//         propeller hub ------------------------------------------------
//   o     locating boss        datum       215.900 -0.050   agent · 12-10
//
// A row opens to its questions, their answers and the evidence; clicking it
// selects its feature or edge on the map and in the grid (ctx.onSelect).
(function (VA, VOCAB) {
  "use strict";

  // The questions, in the words a reader sees (Python's QUESTION_PROMPTS are
  // the agent's).
  VA.REVIEW_QUESTIONS = VOCAB.table("REVIEW_QUESTIONS", {
    value_is_the_callout: { words: "Value and band are the callout's" },
    callout_is_this_feature: { words: "The callout is on this feature" },
    crop_shows_the_callout: { words: "The picture shows that callout" },
    surface_is_this_feature: { words: "The bound surface is this feature" },
    edge_joins_its_features: { words: "Joins its two features, in the right kind" },
  });

  VA.REVIEW_ANSWERS = VOCAB.table("REVIEW_ANSWERS", {
    yes: { words: "yes" },
    no: { words: "no" },
    does_not_apply: { words: "n/a" },
  });

  VA.REVIEW_VERDICTS = VOCAB.table("REVIEW_VERDICTS", {
    checked: { words: "checked" },
    corrected: { words: "corrected" },
    wrong: { words: "wrong" },
    needs_jeff: { words: "needs Jeff" },
  });

  // A line's mark: its everyday word and the state class its colour reads.
  VA.REVIEW_LINE_STATES = VOCAB.table("REVIEW_LINE_STATES", {
    not_checked: { words: "not checked", tone: "open" },
    checked: { words: "checked", tone: "ok" },
    corrected: { words: "corrected", tone: "ok" },
    wrong: { words: "wrong", tone: "bad" },
    needs_jeff: { words: "needs Jeff", tone: "ask" },
  });

  // What moved since a line was signed, in words.
  VA.REVIEW_SNAPSHOT_FIELDS = VOCAB.table("REVIEW_SNAPSHOT_FIELDS", {
    value: { words: "value" },
    citation: { words: "citation" },
    binding: { words: "bound surface" },
    ends: { words: "ends" },
  });

  // A line's element as the page selects it (VA.focusEntityOf's kind) and
  // the crops.json space its own crop is in.
  VA.REVIEW_LINE_KINDS = VOCAB.table("REVIEW_LINE_KINDS", {
    feature: { focus: "node", crops: "by_topology_node" },
    edge: { focus: "edge", crops: "by_topology" },
  });

  VA.REVIEW_ACTOR_KINDS = VOCAB.table("REVIEW_ACTOR_KINDS", {
    agent: { words: "agent" },
    viewer: { words: "" },
  });

  VA.REVIEW_SCHEMA = "joby.tolerance_stack/model-review/v0";
  VA.REVIEW_LOG_SCHEMA = "joby.tolerance_stack/model-review-log/v0";
  var HUMAN = VOCAB.list("REVIEW_ACTOR_KINDS")[1];
  // "viewer:<reviewer>": who a sign-off made on this page says signed it.
  VA.reviewHumanActor = function (reviewer) { return HUMAN + ":" + reviewer; };
  var NOT_CHECKED = VOCAB.list("REVIEW_LINE_STATES")[0];
  var V = VOCAB.list("REVIEW_VERDICTS");

  function actorKind(recordedBy) {
    var text = String(recordedBy || "");
    var at = text.indexOf(":");
    var kind = at === -1 ? null : text.slice(0, at);
    return kind && Object.prototype.hasOwnProperty.call(VA.REVIEW_ACTOR_KINDS, kind) ? kind : null;
  }
  VA.reviewActorKind = actorKind;

  function valid(e) {
    return !!e && typeof e === "object" && e.schema === VA.REVIEW_SCHEMA &&
      typeof e.event_id === "string" && typeof e.line === "string" &&
      typeof e.seq === "number" && Math.floor(e.seq) === e.seq && e.seq >= 1 &&
      V.indexOf(e.verdict) !== -1 && actorKind(e.recorded_by) !== null &&
      !!e.snapshot && typeof e.snapshot === "object";
  }

  // Deep equality of two JSON values -- what Python's == says of the
  // snapshots both read out of the same JSON.
  function same(a, b) {
    if (a === b) return true;
    if (a === null || b === null || typeof a !== "object" || typeof b !== "object") return false;
    if (Array.isArray(a) !== Array.isArray(b)) return false;
    var ka = Object.keys(a), kb = Object.keys(b);
    if (ka.length !== kb.length) return false;
    return ka.every(function (k) { return Object.prototype.hasOwnProperty.call(b, k) && same(a[k], b[k]); });
  }

  VA.reviewChangedFields = function (signed, now) {
    return VOCAB.list("REVIEW_SNAPSHOT_FIELDS").filter(function (f) {
      var a = signed ? signed[f] : undefined, b = now ? now[f] : undefined;
      return !same(a === undefined ? null : a, b === undefined ? null : b);
    });
  };

  // model_review.fold: {line id: {state, event, by, at, changed, stale,
  // history}} for every line. A sign-off counts while its fingerprint is the
  // line's; a person's beats an agent's; the latest wins within each.
  VA.foldReview = function (lines, events, topologyId) {
    var ordered = (events || []).map(function (e, i) { return { e: e, i: i }; }).filter(function (p) {
      return valid(p.e) && (!topologyId || p.e.topology_id === topologyId);
    }).sort(function (a, b) {
      return ((a.e.seq || 0) - (b.e.seq || 0)) || (a.i - b.i);
    }).map(function (p) { return p.e; });
    var out = {};
    (lines || []).forEach(function (line) {
      var mine = ordered.filter(function (e) { return e.line === line.id; });
      var fresh = mine.filter(function (e) { return e.fingerprint === line.fingerprint; });
      var human = fresh.filter(function (e) { return actorKind(e.recorded_by) === HUMAN; });
      var pool = human.length ? human : fresh;
      var standing = pool.length ? pool[pool.length - 1] : null;
      var stale = null;
      var changed = [];
      if (!standing && mine.length) {
        var people = mine.filter(function (e) { return actorKind(e.recorded_by) === HUMAN; });
        var from = people.length ? people : mine;
        stale = from[from.length - 1];
        changed = VA.reviewChangedFields(stale.snapshot, line.snapshot);
      }
      out[line.id] = {
        state: standing ? standing.verdict : NOT_CHECKED,
        event: standing ? standing.event_id : null,
        by: standing ? standing.recorded_by : null,
        at: standing ? standing.created_at : null,
        changed: changed,
        stale: stale ? stale.event_id : null,
        history: mine.map(function (e) { return e.event_id; }),
      };
    });
    return out;
  };

  // model_review.counts: lines, signed, wrong, needs Jeff -- over `only`'s
  // line ids where given.
  VA.reviewCounts = function (lines, folded, only) {
    var keep = only ? {} : null;
    (only || []).forEach(function (id) { keep[id] = true; });
    var states = (lines || []).filter(function (l) { return !keep || keep[l.id]; })
      .map(function (l) { return (folded[l.id] || {}).state || NOT_CHECKED; });
    return {
      lines: states.length,
      signed: states.filter(function (s) { return s !== NOT_CHECKED; }).length,
      wrong: states.filter(function (s) { return s === V[2]; }).length,
      needs_jeff: states.filter(function (s) { return s === V[3]; }).length,
    };
  };

  // The lines any row of a study stands on (model_review.study_row_ids).
  VA.reviewStudyLines = function (lines, studyId) {
    return (lines || []).filter(function (l) {
      return (l.rows || []).some(function (r) { return r.study === studyId; });
    }).map(function (l) { return l.id; });
  };

  // The open model's checklist out of the projection, or null.
  VA.reviewChecklistOf = function (review, topologyId) {
    var lists = review && review.checklist && review.checklist.checklists;
    return (lists || []).filter(function (c) { return c.topology === topologyId; })[0] || null;
  };

  VA.reviewEventsOf = function (review) {
    return (review && review.log && review.log.events) || [];
  };

  // The study header's line (deliverable 5): how many of the lines its rows
  // stand on are signed, or null where the model has no checklist.
  VA.reviewStudyCount = function (review, topologyId, studyId) {
    var list = VA.reviewChecklistOf(review, topologyId);
    if (!list) return null;
    var only = VA.reviewStudyLines(list.lines, studyId);
    if (!only.length) return null;
    var folded = VA.foldReview(list.lines, VA.reviewEventsOf(review), topologyId);
    return VA.reviewCounts(list.lines, folded, only);
  };

  // model_review.filename.
  VA.reviewFilename = function (fileNo, lineId) {
    var n = String(fileNo);
    while (n.length < 4) n = "0" + n;
    return n + "_" + String(lineId).replace(/[^a-z0-9_]+/gi, "_") + "_review.json";
  };

  // model_review.build_event's shape, for a sign-off made on the page. The
  // answers are every question, the line's own asked and the rest "n/a";
  // throws where Python's check_signoff would.
  VA.buildReviewEvent = function (o) {
    var A = VOCAB.list("REVIEW_ANSWERS");
    var line = o.line;
    var answers = {};
    VOCAB.list("REVIEW_QUESTIONS").forEach(function (q) {
      var asked = (line.questions || []).indexOf(q) !== -1;
      var a = (o.answers || {})[q];
      if (!asked) { answers[q] = A[2]; return; }
      if (A.indexOf(a) === -1) throw new Error("answer every question");
      answers[q] = a;
    });
    var noes = Object.keys(answers).filter(function (q) { return answers[q] === A[1]; });
    if (V.indexOf(o.verdict) === -1) throw new Error("choose a verdict");
    if (o.verdict === V[0] && noes.length) throw new Error("a line with a no is wrong or corrected");
    if (o.verdict === V[2] && !noes.length) throw new Error("a wrong line fails a question");
    var what = String(o.what || "").trim();
    var question = String(o.question || "").trim();
    if ((o.verdict === V[1] || o.verdict === V[2]) && !what) throw new Error("say what");
    if (o.verdict === V[3] && !question) throw new Error("ask the question");
    var event = {
      schema: VA.REVIEW_SCHEMA, event_id: o.eventId, seq: o.seq, created_at: o.createdAt,
      recorded_by: o.recordedBy, topology_id: o.topologyId, line: line.id,
      answers: answers, verdict: o.verdict, evidence: o.evidence,
      snapshot: line.snapshot, fingerprint: line.fingerprint,
    };
    if (o.verdict === V[1] || o.verdict === V[2]) event.what = what;
    if (o.verdict === V[3]) event.question = question;
    if (o.supersedes) event.supersedes = o.supersedes;
    return event;
  };

  // --- drawing ---------------------------------------------------------------

  // "47.5696 [47.5696, 47.7012]": the nominal and its limits as transcribed
  // (VA.fmt, the grid's rule) -- no rounding and no band worked out here, so
  // the checker compares the callout with the model's own digits
  // (README, "The one rule: the viewer computes nothing").
  VA.reviewValueText = function (v) {
    if (!v) return "";
    return VA.fmt(v.nominal) + " [" + VA.fmt(v.min) + ", " + VA.fmt(v.max) + "]";
  };

  // A sign-off's moment on the reader's own calendar: "12-10", or with
  // `clock` "2026-12-10 16:31".
  function localStamp(iso, clock) {
    var d = new Date(String(iso || ""));
    if (isNaN(d.getTime())) return String(iso || "");
    var two = function (n) { return (n < 10 ? "0" : "") + n; };
    var day = two(d.getMonth() + 1) + "-" + two(d.getDate());
    return clock ? d.getFullYear() + "-" + day + " " + two(d.getHours()) + ":" + two(d.getMinutes()) : day;
  }

  function who(state) {
    if (!state.by) return "";
    var kind = actorKind(state.by);
    var name = state.by.slice(state.by.indexOf(":") + 1);
    var label = kind === HUMAN ? name : VA.REVIEW_ACTOR_KINDS[kind].words;
    return label + " · " + localStamp(state.at, false);
  }

  function mark(state) {
    var s = VA.REVIEW_LINE_STATES[state.state];
    var m = VA.el("span", "ck__mark ck__mark--" + s.tone, s.words);
    m.setAttribute("data-review-state", state.state);
    return m;
  }

  function citationText(c) {
    if (!c) return null;
    var where = [c.document, c.revision ? "rev " + c.revision : null, c.sheet != null ? "sheet " + c.sheet : null,
      c.view, c.zone ? "zone " + c.zone : null, c.cell].filter(Boolean).join(" · ");
    return where + (c.callout ? " — " + c.callout : "");
  }

  function evidenceText(e) {
    return Object.keys(e).map(function (k) { return k + " " + e[k]; }).join(" · ");
  }

  function kv(list, label, value) {
    if (value === null || value === undefined || value === "") return;
    list.appendChild(VA.el("dt", "ck__k", label));
    var dd = VA.el("dd", "ck__v");
    if (value && value.nodeType) dd.appendChild(value); else dd.textContent = value;
    list.appendChild(dd);
  }

  // The open row: what the line is, its sign-off, and Jeff's form.
  function detail(line, state, events, ctx, names) {
    var box = VA.el("div", "ck__detail");
    box.setAttribute("data-review-detail", line.id);
    var facts = VA.el("dl", "ck__facts");
    kv(facts, "Part", (line.parts || []).map(names.part).join(", "));
    if (line.ends) kv(facts, "Joins", names.node(line.ends.from) + " → " + names.node(line.ends.to));
    kv(facts, "Value", VA.reviewValueText(line.value) || "none");
    kv(facts, "Citation", citationText(line.citation) || "none");
    if (line.crop && ctx.onCrop) {
      var crop = VA.el("button", "ck__link", "its picture");
      crop.setAttribute("type", "button");
      crop.onclick = function (ev) { ev.stopPropagation(); ctx.onCrop(line, crop); };
      kv(facts, "Crop", crop);
    } else {
      kv(facts, "Crop", "none");
    }
    if (line.kind === VOCAB.list("REVIEW_LINE_KINDS")[0]) {
      var b = line.binding;
      kv(facts, "Bound", b ? Object.keys(b).map(function (p) {
        return names.part(p) + ": " + b[p].faces.length + " face" + (b[p].faces.length === 1 ? "" : "s") + " by " +
          b[p].by.slice(b[p].by.indexOf(":") + 1) + (b[p].checked ? "" : " (unchecked)");
      }).join("; ") : "no");
    }
    if ((line.rows || []).length) {
      kv(facts, "Under", line.rows.map(function (r) { return r.label; }).join("; "));
    }
    if (state.changed.length) {
      kv(facts, "Changed", state.changed.map(function (f) { return VA.REVIEW_SNAPSHOT_FIELDS[f].words; }).join(", ") +
        " since it was signed");
    }
    box.appendChild(facts);

    var signed = events.filter(function (e) { return e.event_id === (state.event || state.stale); })[0];
    if (signed) {
      var table = VA.el("table", "ck__answers");
      line.questions.forEach(function (q) {
        var tr = VA.el("tr", "");
        tr.appendChild(VA.el("td", "", VA.REVIEW_QUESTIONS[q].words));
        var a = signed.answers[q];
        tr.appendChild(VA.el("td", "ck__answer ck__answer--" + a, VA.REVIEW_ANSWERS[a].words));
        table.appendChild(tr);
      });
      box.appendChild(table);
      var said = VA.el("dl", "ck__facts");
      kv(said, "Verdict", VA.REVIEW_VERDICTS[signed.verdict].words);
      kv(said, "What", signed.what);
      kv(said, "Question", signed.question);
      kv(said, "Evidence", (signed.evidence || []).map(evidenceText).join("; "));
      kv(said, "By", signed.recorded_by.slice(signed.recorded_by.indexOf(":") + 1) + " · " +
        localStamp(signed.created_at, true));
      box.appendChild(said);
    }
    if (ctx.onSign) box.appendChild(signForm(line, state, ctx));
    return box;
  }

  // Jeff's sign-off: one answer per question, a verdict, and the one line it
  // needs. Folded shut; nothing is written until Sign.
  function signForm(line, state, ctx) {
    var form = VA.el("details", "ck__sign");
    form.appendChild(VA.el("summary", "ck__signsummary", state.event ? "Sign again" : "Sign"));
    var answers = {};
    var table = VA.el("table", "ck__answers");
    line.questions.forEach(function (q) {
      var tr = VA.el("tr", "");
      tr.appendChild(VA.el("td", "", VA.REVIEW_QUESTIONS[q].words));
      var td = VA.el("td", "ck__pick");
      VOCAB.list("REVIEW_ANSWERS").forEach(function (a) {
        var b = VA.el("button", "ck__choice", VA.REVIEW_ANSWERS[a].words);
        b.setAttribute("type", "button");
        b.setAttribute("data-question", q);
        b.setAttribute("data-answer", a);
        b.setAttribute("aria-pressed", "false");
        b.onclick = function (ev) {
          ev.stopPropagation();
          answers[q] = a;
          Array.prototype.forEach.call(td.children, function (c) {
            c.setAttribute("aria-pressed", c === b ? "true" : "false");
          });
        };
        td.appendChild(b);
      });
      tr.appendChild(td);
      table.appendChild(tr);
    });
    form.appendChild(table);
    var row = VA.el("div", "ck__signrow");
    var verdict = VA.el("select", "ck__verdict");
    verdict.setAttribute("aria-label", "Verdict");
    V.forEach(function (v) {
      var o = VA.el("option", "", VA.REVIEW_VERDICTS[v].words);
      o.value = v;
      o.setAttribute("value", v);
      verdict.appendChild(o);
    });
    var text = VA.el("input", "ck__text");
    text.setAttribute("type", "text");
    text.setAttribute("aria-label", "What, or the question");
    text.setAttribute("placeholder", "what is wrong, what was corrected, or the question");
    var go = VA.el("button", "ck__go", "Sign");
    go.setAttribute("type", "button");
    var said = VA.el("span", "ck__said muted", "");
    go.onclick = function (ev) {
      ev.stopPropagation();
      var v = verdict.value;
      said.textContent = "";
      ctx.onSign(line, {
        answers: answers, verdict: v,
        what: v === V[1] || v === V[2] ? text.value : null,
        question: v === V[3] ? text.value : null,
        supersedes: state.event || state.stale,
      }).catch(function (err) { said.textContent = String(err && err.message || err); });
    };
    [verdict, text, go, said].forEach(function (n) { row.appendChild(n); });
    form.appendChild(row);
    form.addEventListener("click", function (ev) { ev.stopPropagation(); });
    return form;
  }

  // The table. ctx: {list, events, topology (the projection, for body and part
  // names), openLine, onOpen(line), onSelect(line), onCrop(line), onSign}.
  VA.renderChecklist = function (root, ctx) {
    VA.clear(root);
    root.className = "ck";
    var list = ctx.list;
    if (!list) return root;
    var events = ctx.events || [];
    var folded = VA.foldReview(list.lines, events, list.topology);
    var n = VA.reviewCounts(list.lines, folded);
    var head = VA.el("div", "ck__head");
    head.appendChild(VA.el("h2", "ck__title", "Checklist"));
    var count = VA.el("div", "ck__count");
    [["lines", n.lines], ["signed", n.signed], ["wrong", n.wrong], ["need Jeff", n.needs_jeff]].forEach(function (c) {
      var cell = VA.el("span", "ck__stat");
      cell.setAttribute("data-review-count", c[0]);
      cell.appendChild(VA.el("span", "ck__num", String(c[1])));
      cell.appendChild(VA.el("span", "ck__label muted", c[0]));
      count.appendChild(cell);
    });
    head.appendChild(count);
    root.appendChild(head);

    var topo = ctx.topology || {};
    var bodyName = {}, partName = {}, nodeName = {};
    (topo.bodies || []).forEach(function (b) { bodyName[b.id] = b.name; });
    (topo.parts || []).forEach(function (p) { partName[p.id] = p.display_name || p.name; });
    (topo.nodes || []).forEach(function (n) { nodeName[n.id] = n.name; });
    // Everyday names on the surface, never an id.
    var names = {
      part: function (id) { return partName[id] || id; },
      node: function (id) { return nodeName[id] || id; },
    };
    // Grouped by body then part, bodies in the model's order, parts as met.
    var bodies = (topo.bodies || []).map(function (b) { return b.id; });
    var groups = {};
    var order = [];
    list.lines.forEach(function (line) {
      var b = line.body || "";
      if (!groups[b]) { groups[b] = { parts: {}, order: [] }; order.push(b); }
      var p = line.part || "";
      if (!groups[b].parts[p]) { groups[b].parts[p] = []; groups[b].order.push(p); }
      groups[b].parts[p].push(line);
    });
    order.sort(function (a, c) {
      var ia = bodies.indexOf(a), ic = bodies.indexOf(c);
      return (ia === -1 ? 1e9 : ia) - (ic === -1 ? 1e9 : ic);
    });

    var table = VA.el("table", "ck__table");
    var thead = VA.el("thead", "");
    var hr = VA.el("tr", "");
    ["", "Name", "Kind", "Value", "Signed"].forEach(function (h) { hr.appendChild(VA.el("th", "", h)); });
    thead.appendChild(hr);
    table.appendChild(thead);
    var tbody = VA.el("tbody", "");
    order.forEach(function (b) {
      var br = VA.el("tr", "ck__group ck__group--body");
      br.appendChild(VA.el("th", "", ""));
      var bh = VA.el("th", "", b ? (bodyName[b] || b) : "Across bodies");
      bh.setAttribute("colspan", "4");
      br.appendChild(bh);
      tbody.appendChild(br);
      groups[b].order.forEach(function (p) {
        var pr = VA.el("tr", "ck__group ck__group--part");
        pr.appendChild(VA.el("th", "", ""));
        var ph = VA.el("th", "", partName[p] || p);
        ph.setAttribute("colspan", "4");
        ph.setAttribute("title", partName[p] || p);
        pr.appendChild(ph);
        tbody.appendChild(pr);
        groups[b].parts[p].forEach(function (line) {
          var state = folded[line.id];
          var open = ctx.openLine === line.id;
          var tr = VA.el("tr", "ck__row" + (open ? " ck__row--open" : ""));
          tr.setAttribute("data-review-line", line.id);
          tr.appendChild(VA.el("td", "ck__markcell", mark(state)));
          var name = VA.el("td", "ck__name", line.name);
          name.setAttribute("title", line.name);
          tr.appendChild(name);
          var kind = (line.kind === VOCAB.list("REVIEW_LINE_KINDS")[1] ? (line.interface || line.type)
            : line.type).replace(/_/g, " ");
          var kindCell = VA.el("td", "ck__kind muted", kind);
          kindCell.setAttribute("title", kind);
          tr.appendChild(kindCell);
          tr.appendChild(VA.el("td", "ck__value", VA.reviewValueText(line.value)));
          var w = VA.el("td", "ck__who muted", state.changed.length ? "changed" : who(state));
          tr.appendChild(w);
          tr.onclick = function () {
            if (ctx.onOpen) ctx.onOpen(open ? null : line);
            if (!open && ctx.onSelect) ctx.onSelect(line);
          };
          tbody.appendChild(tr);
          if (open) {
            var dr = VA.el("tr", "ck__detailrow");
            var td = VA.el("td", "");
            td.setAttribute("colspan", "5");
            td.appendChild(detail(line, state, events, ctx, names));
            dr.appendChild(td);
            tbody.appendChild(dr);
          }
        });
      });
    });
    table.appendChild(tbody);
    root.appendChild(table);
    return root;
  };
})(window.ViewerApp = window.ViewerApp || {}, window.TolstackVocab.viewer);
