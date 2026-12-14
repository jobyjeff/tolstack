// The model's hit-list (handoff every_feature_and_edge_is_on_a_hit_list,
// 2026-12-10): one line per feature and per edge of the open model, who signed
// it and what they found. Since the_grid_is_the_checklist (2026-12-11) the
// lines are the grid's rows (views/topology.js) and this file has no table of
// its own: it folds, counts and filters, says the three facts a row carries
// (where its value comes from in 2D, its bound surface, who verified it and
// when), and draws the Preview's sign-off block.
//
// The lines are built in Python (tolerance_stack/model_review.py, through
// scripts/build_model_review_projection.py) and carry their own snapshot and
// fingerprint; the sign-offs are the served copy of data/inbox/model-review/.
// This file folds the one against the other exactly as model_review.fold does
// (tests/test_model_review.py folds one log in both) and builds the event
// Jeff's sign-off writes -- the snapshot it vouches for is the line's own,
// copied, never computed here.
(function (VA, VOCAB) {
  "use strict";

  // The questions, in the words a reader sees (Python's QUESTION_PROMPTS are
  // the agent's); `rate` is what the two a rate answers (the line's
  // `required`, model_review.RATE_QUESTIONS) say on a line that carries one.
  VA.REVIEW_QUESTIONS = VOCAB.table("REVIEW_QUESTIONS", {
    value_is_the_callout: { words: "Value and band are the callout's", rate: "Rate and reading are the table's" },
    callout_is_this_feature: { words: "The callout is on this feature" },
    crop_shows_the_callout: { words: "The picture shows that callout", rate: "The picture shows that table cell" },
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
    rate: { words: "rate" },
    fit_role: { words: "pin or hole" },
    open: { words: "what it waits on" },
  });

  // A question's words on this line: a rate's where the line asks it of one.
  VA.reviewQuestionWords = function (line, q) {
    var words = VA.REVIEW_QUESTIONS[q];
    return (line.required || []).indexOf(q) !== -1 && words.rate ? words.rate : words.words;
  };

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
  // What Sign says while its press is being written, and what the writer
  // says to a second write asked for meanwhile (the button is off, so only
  // a caller that skipped it ever sees that one).
  VA.REVIEW_SIGNING_WORDS = "Signing…";
  VA.REVIEW_WRITE_IN_FLIGHT = "a sign-off is already being written";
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
      if (a === A[2] && (line.required || []).indexOf(q) !== -1) throw new Error("the rate's questions are yes or no");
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

  // --- the grid's three facts (the_grid_is_the_checklist, 2026-12-11) -------
  //
  // Jeff, 2026-12-10: "The hit list should really be a table that tracks the
  // status of each feature/tolerance: It's 2D source (manual citation or
  // linked to PMI), 3d bound surface, and last date verified". The table is
  // the grid (views/topology.js); these are the words its cells print and the
  // block the Preview shows for the line it is on.

  // The open model's lines, indexed for the grid: by line id and by the
  // element a grid row is (`node|<id>`, `edge|<id>`), folded once against the
  // served log. null where the model has no checklist.
  VA.reviewIndex = function (review, topologyId) {
    var list = VA.reviewChecklistOf(review, topologyId);
    if (!list) return null;
    var K = VOCAB.list("REVIEW_LINE_KINDS");
    var events = VA.reviewEventsOf(review);
    var byId = {};
    var byElement = {};
    (list.lines || []).forEach(function (line) {
      byId[line.id] = line;
      byElement[VA.REVIEW_LINE_KINDS[line.kind].focus + "|" + line.element] = line;
    });
    var folded = VA.foldReview(list.lines, events, list.topology);
    return {
      list: list, events: events, byId: byId, folded: folded,
      counts: VA.reviewCounts(list.lines, folded),
      // The line a grid row is, or null.
      lineOf: function (kind, id) { return byElement[kind + "|" + id] || null; },
      // The node ids of the feature lines, in the checklist's order -- every
      // one, or those `keep` keeps.
      features: function (keep) {
        return (list.lines || []).filter(function (l) {
          return l.kind === K[0] && (!keep || keep(l));
        }).map(function (l) { return l.element; });
      },
    };
  };

  // The header's four numbers, and what each shows when chosen: every line,
  // or the lines in that state. A filter's key is its address
  // (`?review=<key>`, VA.DEEP_LINK_PARAMS).
  VA.REVIEW_FILTERS = Object.freeze({
    signed: { words: "signed", count: "signed" },
    wrong: { words: "wrong", count: "wrong" },
    needs_jeff: { words: "need Jeff", count: "needs_jeff" },
  });
  VA.REVIEW_ALL_WORDS = "lines";

  // The filter's address: `search` with `review=<key>` set (and the model it
  // filters, which a filter means nothing without), or with it taken out
  // when `filter` is null. Every other param is kept, but a study's: the
  // filter is the model's page.
  VA.REVIEW_PARAM = "review";
  VA.reviewSearch = function (search, filter, topologyId) {
    var on = !!(filter && VA.REVIEW_FILTERS[filter] && topologyId);
    var drop = on ? [VA.REVIEW_PARAM, "topology", "study", "kinematic"] : [VA.REVIEW_PARAM];
    var kept = [];
    var wrote = false;
    String(search || "").replace(/^\?/, "").split("&").forEach(function (pair) {
      if (!pair) return;
      var cut = pair.indexOf("=");
      var key = cut === -1 ? pair : pair.slice(0, cut);
      if (drop.indexOf(key) !== -1) { wrote = true; return; }
      kept.push(pair);
    });
    if (!on && !wrote) return String(search || "");
    if (on) {
      kept.unshift("topology=" + encodeURIComponent(topologyId));
      kept.push(VA.REVIEW_PARAM + "=" + encodeURIComponent(filter));
    }
    return kept.length ? "?" + kept.join("&") : "";
  };

  // Whether a line in folded state `s` is shown under `filter` (null: all).
  VA.reviewFilterKeeps = function (filter, s) {
    if (!filter || !VA.REVIEW_FILTERS[filter]) return true;
    var state = (s && s.state) || NOT_CHECKED;
    if (filter === "signed") return state !== NOT_CHECKED;
    return state === filter;
  };

  // Where a value comes from in 2D (Jeff's first column): a drawing's value
  // says how it is read (VA.LINK_STATES: linked, a hand reading, a link
  // waiting on him) -- the word the grid's sourcing cell already printed --
  // and any other citation says what kind of document it is.
  VA.REVIEW_SOURCE_KINDS = VOCAB.table("SOURCE_REF_KINDS", {
    drawing: { words: "hand reading" },
    parts_list: { words: "parts list" },
    workbook: { words: "workbook" },
    spec: { words: "spec" },
    pipeline_element: { words: "pipeline" },
    assumed: { words: "assumed" },
    requirement: { words: "requirement" },
  });
  VA.REVIEW_NOT_CITED = "not cited";

  // A citation's place, in one line: "212966-006 · rev A · sheet 3 · DETAIL D
  // · zone H9 — Ø 215.900 0.000/-0.050".
  VA.reviewCitationText = function (c) {
    if (!c) return null;
    var where = [c.document, c.revision ? "rev " + c.revision : null, c.sheet != null ? "sheet " + c.sheet : null,
      c.view, c.zone ? "zone " + c.zone : null, c.cell].filter(Boolean).join(" · ");
    return where + (c.callout ? " — " + c.callout : "");
  };

  // The word for a line's citation that has no link: its kind's, or "not
  // cited". {word, title}.
  VA.reviewSourceWord = function (citation) {
    if (!citation) return { word: VA.REVIEW_NOT_CITED, title: "nothing cited for this value" };
    var kind = VA.REVIEW_SOURCE_KINDS[citation.kind];
    return { word: kind ? kind.words : String(citation.kind || VA.REVIEW_NOT_CITED),
             title: VA.reviewCitationText(citation) || "" };
  };

  // Jeff's second column: a feature's bound surface, read live off the
  // model the page folded (the tree's Unchecked and Bound read the same):
  // bound by him or ticked, an agent's choice standing unchecked, or none.
  // `tone` is the state class its colour reads.
  VA.REVIEW_SURFACE_STATES = Object.freeze({
    bound: { words: "bound", tone: "ok", title: "its surface is bound, and you have checked it" },
    unchecked: { words: "unchecked", tone: "ask", title: "an agent chose its surface; you have not checked it" },
    none: { words: "none", tone: "open", title: "no surface is bound to it" },
  });

  // A node's surface state, or null where the page has no model.
  VA.reviewSurfaceState = function (model, nodeId) {
    if (!model || typeof model.featuresOfNode !== "function") return null;
    var fids = model.featuresOfNode(nodeId) || [];
    var checks = fids.map(function (fid) { return model.checkOf ? model.checkOf(fid) : null; });
    if (checks.indexOf(VA.BINDING_CHECKS.unchecked) !== -1) return "unchecked";
    if (fids.length && checks.every(function (c) { return c === VA.BINDING_CHECKS.checked; })) return "bound";
    // Bound on one part and not the other is bound where it is, for now.
    if (checks.indexOf(VA.BINDING_CHECKS.checked) !== -1) return "bound";
    return "none";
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

  // A rate per length in one line: "straightness 0.004 per unit length, read
  // by indicator — NAS6403-NAS6420 Rev 4.pdf · sheet 1 · row NAS6403, column
  // BB — .0040", as transcribed (no band is worked out here).
  VA.reviewRateText = function (r) {
    if (!r) return "";
    var head = r.characteristic + " " + VA.fmt(r.rate) + " per unit length, read by " +
      String(r.reading || "").replace(/_/g, " ") +
      (r.overall !== null && r.overall !== undefined ? ", at most " + VA.fmt(r.overall) : "");
    var cited = VA.reviewCitationText(r.citation);
    return cited ? head + " — " + cited : head;
  };
  // What the Preview says of a crop that is the whole sheet.
  VA.REVIEW_WHOLE_SHEET_WORDS = "the whole sheet: no zone placed the callout";
  // What it says after the documents a note calls missing that an inbox has.
  VA.REVIEW_IN_HAND_WORDS = ": a note says missing, and the sheet is in hand";

  // A sign-off's moment on the reader's own calendar: "12-10", or with
  // `clock` "2026-12-10 16:31".
  function localStamp(iso, clock) {
    var d = new Date(String(iso || ""));
    if (isNaN(d.getTime())) return String(iso || "");
    var two = function (n) { return (n < 10 ? "0" : "") + n; };
    var day = two(d.getMonth() + 1) + "-" + two(d.getDate());
    return clock ? d.getFullYear() + "-" + day + " " + two(d.getHours()) + ":" + two(d.getMinutes()) : day;
  }

  function whoName(by) {
    var kind = actorKind(by);
    var name = String(by || "").slice(String(by || "").indexOf(":") + 1);
    return kind === HUMAN ? name : VA.REVIEW_ACTOR_KINDS[kind].words;
  }

  // Jeff's third column: who verified the line and when ("agent · 12-10"),
  // "changed" where what was signed has moved since, or "" where nobody has
  // signed it. {state, word, title}: `state` is the mark's
  // (VA.REVIEW_LINE_STATES) -- a stale sign-off reads not checked.
  VA.reviewVerifiedCell = function (s) {
    var state = (s && s.state) || NOT_CHECKED;
    if (s && s.changed && s.changed.length) {
      return { state: state, word: "changed",
               title: s.changed.map(function (f) { return VA.REVIEW_SNAPSHOT_FIELDS[f].words; }).join(", ") +
                 " changed since it was signed" };
    }
    if (!s || !s.by) return { state: state, word: "", title: "" };
    return { state: state, word: whoName(s.by) + " · " + localStamp(s.at, false),
             title: VA.REVIEW_LINE_STATES[state].words + " by " + whoName(s.by) + ", " + localStamp(s.at, true) };
  };

  // What a sign-off looked at, in the words a reader can follow: the
  // document and where on it, and the note. A run id, a file path and a crop
  // path are an agent's handles -- never on the page (the copy rules).
  VA.REVIEW_EVIDENCE_SHOWN = Object.freeze(["document", "revision", "sheet", "view", "zone", "note"]);
  function evidenceText(e) {
    return VA.REVIEW_EVIDENCE_SHOWN.filter(function (k) { return e[k] !== undefined && e[k] !== null && e[k] !== ""; })
      .map(function (k) { return k === "note" ? String(e[k]) : k + " " + e[k]; }).join(" · ");
  }

  function kv(list, label, value) {
    if (value === null || value === undefined || value === "") return;
    list.appendChild(VA.el("dt", "ck__k", label));
    var dd = VA.el("dd", "ck__v");
    if (value && value.nodeType) dd.appendChild(value); else dd.textContent = value;
    list.appendChild(dd);
  }

  // The Preview's block for the line its element is (the_grid_is_the_
  // checklist): the standing sign-off -- verdict, who and when, what moved,
  // the answers and the evidence -- and Jeff's Sign. The value, the citation
  // and its crop are the Preview's own, above it. ctx: {events, onSign,
  // onSignOpen(open)}.
  VA.renderReviewBlock = function (line, state, ctx) {
    var box = VA.el("div", "ck");
    box.setAttribute("data-review-detail", line.id);
    var said = VA.el("dl", "ck__facts");
    var s = VA.REVIEW_LINE_STATES[state.state];
    var mark = VA.el("span", "ck__mark ck__mark--" + s.tone, s.words);
    mark.setAttribute("data-review-state", state.state);
    kv(said, "Verified", mark);
    if (state.changed.length) {
      kv(said, "Changed", state.changed.map(function (f) { return VA.REVIEW_SNAPSHOT_FIELDS[f].words; }).join(", ") +
        " since it was signed");
    }
    kv(said, "Rate", VA.reviewRateText(line.rate));
    if (line.crop_whole_sheet) kv(said, "Picture", VA.REVIEW_WHOLE_SHEET_WORDS);
    if ((line.in_hand || []).length) {
      kv(said, "In hand", line.in_hand.map(function (h) { return h.document; }).join(", ") + VA.REVIEW_IN_HAND_WORDS);
    }
    var signed = (ctx.events || []).filter(function (e) { return e.event_id === (state.event || state.stale); })[0];
    if (signed) {
      kv(said, "By", whoName(signed.recorded_by) + " · " + localStamp(signed.created_at, true));
      kv(said, "What", signed.what);
      kv(said, "Question", signed.question);
      kv(said, "Evidence", (signed.evidence || []).map(evidenceText).filter(Boolean).join("; "));
    }
    box.appendChild(said);
    if (signed) {
      var table = VA.el("table", "ck__answers");
      line.questions.forEach(function (q) {
        var tr = VA.el("tr", "");
        tr.appendChild(VA.el("td", "", VA.reviewQuestionWords(line, q)));
        var a = signed.answers[q];
        tr.appendChild(VA.el("td", "ck__answer ck__answer--" + a, VA.REVIEW_ANSWERS[a].words));
        table.appendChild(tr);
      });
      box.appendChild(table);
    }
    if (ctx.onSign) box.appendChild(signForm(line, state, ctx));
    return box;
  };

  // Jeff's sign-off: one answer per question, a verdict, and the one line it
  // needs. Folded shut; nothing is written until Sign. While it is open the
  // Preview holds on this line (ctx.onSignOpen), so the pointer crossing the
  // grid on the way to the crop does not take the form away; and what he has
  // chosen so far is kept in `ctx.draft` ({answers, verdict, text}), so a
  // repaint of the Preview -- the crop arriving, say -- draws it again as he
  // left it.
  function signForm(line, state, ctx) {
    var form = VA.el("details", "ck__sign");
    form.appendChild(VA.el("summary", "ck__signsummary", state.event ? "Sign again" : "Sign"));
    if (ctx.signOpen) form.setAttribute("open", "");
    form.addEventListener("toggle", function () {
      if (ctx.onSignOpen) ctx.onSignOpen(!!form.open);
    });
    var draft = ctx.draft || { answers: {} };
    if (!draft.answers) draft.answers = {};
    var answers = draft.answers;
    var table = VA.el("table", "ck__answers");
    line.questions.forEach(function (q) {
      var tr = VA.el("tr", "");
      tr.appendChild(VA.el("td", "", VA.reviewQuestionWords(line, q)));
      var td = VA.el("td", "ck__pick");
      VOCAB.list("REVIEW_ANSWERS").forEach(function (a) {
        var b = VA.el("button", "ck__choice", VA.REVIEW_ANSWERS[a].words);
        b.setAttribute("type", "button");
        b.setAttribute("data-question", q);
        b.setAttribute("data-answer", a);
        b.setAttribute("aria-pressed", answers[q] === a ? "true" : "false");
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
    if (draft.verdict) verdict.value = draft.verdict;
    verdict.onchange = function () { draft.verdict = verdict.value; };
    var text = VA.el("input", "ck__text");
    text.setAttribute("type", "text");
    text.setAttribute("aria-label", "What, or the question");
    text.setAttribute("placeholder", "what is wrong, what was corrected, or the question");
    if (draft.text) text.value = draft.text;
    text.oninput = function () { draft.text = text.value; };
    var go = VA.el("button", "ck__go", "Sign");
    go.setAttribute("type", "button");
    var said = VA.el("span", "ck__said muted", "");
    // A press is one write: while it is in flight the button is off and the
    // line says so, and the draft keeps that across a repaint (`draft.show`
    // is the form drawn last, so the outcome lands on the one on screen).
    draft.show = function () {
      go.disabled = !!draft.writing;
      go.setAttribute("aria-busy", draft.writing ? "true" : "false");
      said.textContent = draft.writing ? VA.REVIEW_SIGNING_WORDS : draft.said || "";
    };
    draft.show();
    go.onclick = function (ev) {
      ev.stopPropagation();
      var v = verdict.value;
      // ctx.onSign builds the event now, so answers clicked after the press
      // are not in it.
      var pressed = {
        answers: answers, verdict: v,
        what: v === V[1] || v === V[2] ? text.value : null,
        question: v === V[3] ? text.value : null,
        supersedes: state.event || state.stale,
      };
      draft.writing = true;
      draft.said = "";
      draft.show();
      ctx.onSign(line, pressed).catch(function (err) {
        draft.writing = false;
        draft.said = VA.folderAskWords(err, true);
        draft.show();
      });
    };
    [verdict, text, go, said].forEach(function (n) { row.appendChild(n); });
    form.appendChild(row);
    form.addEventListener("click", function (ev) { ev.stopPropagation(); });
    return form;
  }

  // The header's four numbers over the grid, each the filter that shows its
  // rows: "lines" shows every one, the others the lines in that state.
  // `active` is the filter on (null: none); onFilter(key or null).
  VA.renderReviewCounts = function (counts, active, onFilter) {
    var strip = VA.el("div", "ck__count");
    var cells = [[null, VA.REVIEW_ALL_WORDS, counts.lines]].concat(Object.keys(VA.REVIEW_FILTERS).map(function (k) {
      return [k, VA.REVIEW_FILTERS[k].words, counts[VA.REVIEW_FILTERS[k].count]];
    }));
    cells.forEach(function (c) {
      var on = (active || null) === c[0];
      var cell = VA.el("button", "ck__stat" + (on ? " ck__stat--on" : ""));
      cell.setAttribute("type", "button");
      cell.setAttribute("data-review-count", c[0] || VA.REVIEW_ALL_WORDS);
      cell.setAttribute("aria-pressed", on ? "true" : "false");
      cell.appendChild(VA.el("span", "ck__num", String(c[2])));
      cell.appendChild(VA.el("span", "ck__label muted", c[1]));
      cell.onclick = function () { if (onFilter) onFilter(on ? null : c[0]); };
      strip.appendChild(cell);
    });
    return strip;
  };
})(window.ViewerApp = window.ViewerApp || {}, window.TolstackVocab.viewer);
