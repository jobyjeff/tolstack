// Pure logic: stack-side keys, binding state derivation, and event
// construction. NO DOM, no fetch, no three.js -- this is the one file in the
// app a test can load without a browser, and app.js/scene.js are kept thin
// specifically so the interesting logic lives here instead of spread across
// DOM event handlers.
//
// The vocabularies below are tolerance_stack/feature_identity.py's
// module-level constants (STACK_KEY_KINDS, VERDICTS, DIRECTIONS, PATH_KINDS,
// GDT_MODIFIERS, PROPOSAL_CONFIDENCES, ACTOR_KINDS), read out of
// ../viewer/vocab.gen.js. They were hand copies
// until 2026-09-23, with a pytest module pairing each against its definition --
// this repo's most-repeated defect is exactly that kind of drift (CLAUDE.md,
// "A field vocabulary is a module-level constant"), so the copies are gone
// rather than checked. scripts/generate_js_vocabulary.py renders that module
// and tests/test_js_vocabulary_is_generated.py compares it, so a word added on
// the Python side with nobody regenerating is red there.
//
// It lives under apps/viewer/ rather than an apps/shared/ of its own -- the
// fourth file this app reads across that boundary, for the reason the other
// three are there (scripts/generate_js_vocabulary.py's docstring: the browser
// tier serves apps/viewer as a server root and 403s anything above it).
(function (AA, VOCAB) {
  "use strict";

  AA.STACK_KEY_KINDS = VOCAB.list("STACK_KEY_KINDS");
  AA.VERDICTS = VOCAB.list("VERDICTS");
  AA.DIRECTIONS = VOCAB.list("DIRECTIONS");
  AA.PATH_KINDS = VOCAB.list("PATH_KINDS");
  AA.GDT_MODIFIERS = VOCAB.list("GDT_MODIFIERS");

  // The COARSE state a list row shows. "unbound" is never written by the
  // fold (tolerance_stack.feature_identity.StackKeyBindings.state has no
  // such value) -- it is what this function returns when no record exists
  // at all, the same "absence is the consumer's to notice" posture the
  // Python side documents.
  AA.BINDING_STATES = Object.freeze({
    BOUND: "bound",
    UNBOUND: "unbound",
    OWNER_NOT_IN_SET: "owner_not_in_set",
    NEEDS_RECONFIRMATION: "needs_re_confirmation",
    // An agent proposed a face and nobody has answered yet (handoff
    // an_agent_proposes_a_face_binding_and_a_human_ratifies_it). Nothing is
    // bound: the fold keeps a proposal out of `bindings`.
    PROPOSED: "proposed",
  });

  AA.PROPOSAL_CONFIDENCES = VOCAB.list("PROPOSAL_CONFIDENCES");
  AA.ACTOR_KINDS = VOCAB.list("ACTOR_KINDS");

  // The states whose row carries NO alert, and why each is quiet. `bound`: a
  // row with nothing wrong shows nothing. `proposed`: the row's own line
  // ("suggested · high") already is the signal, and an agent's
  // proposal is a question waiting for its answer, not something wrong -- a
  // second mark beside the chip would spend the emphasis twice.
  AA.QUIET_BINDING_STATES = Object.freeze([AA.BINDING_STATES.BOUND, AA.BINDING_STATES.PROPOSED]);

  // What each coarse state MEANS, in everyday words, and which of them is an
  // alert a reader has to act on (flyout_resize_annotator_filter_and_deselect,
  // deliverable 5). Jeff: "Left side menu is now impressively 'loud'… roll all
  // the alert badges into one single alert badge (something like a triangle !
  // icon). Mouse over the icon has a popup that lists out the actual alerts."
  //
  // Until 2026-09-16 each row printed the raw state VALUE as its badge text --
  // `needs_re_confirmation`, a schema word with underscores, on the row. This
  // table is where the reader-facing sentence lives instead, keyed by
  // AA.BINDING_STATES so the two cannot drift: a state with no row here renders
  // no alert at all, and the fast tier pairs the key sets so adding a state
  // without deciding whether it is an alert fails there.
  //
  // `bound` is deliberately absent rather than present-and-quiet: a row with
  // nothing wrong shows NOTHING (the standing rule), so "is this an alert?" and
  // "what does it say?" are one question with one answer.
  AA.BINDING_STATE_ALERTS = Object.freeze({
    unbound: "No face is bound to this element yet.",
    owner_not_in_set: "Recorded as belonging to a part that is not in this set, " +
      "so no face here can stand for it.",
    needs_re_confirmation: "The mesh behind this binding changed — someone has " +
      "to look at the face again before the binding can be trusted.",
  });

  // The mark the rail's consolidated badge wears (Jeff: "something like a
  // triangle ! icon"), and it is the SIBLING APP'S -- one definition of the
  // mark for both surfaces. Jeff, 2026-09-21, on this badge beside the
  // viewer's: "same purpose, just in a different place."
  //
  // It was `AA.ALERT_ICON = "\u26A0"` until 2026-09-22, set straight onto
  // `badge.textContent` in app.js
  // (ISSUE_20260922_the_alert_glyph_is_still_a_character_on_two_rails). A
  // character is sized by `font-size`, whose steps tests/test_app_type_scale.py
  // owns, and U+26A0 renders as a colour emoji on Windows as often as not --
  // which overrules the one thing the mark exists to say. So it is drawn now,
  // and drawn ONCE: apps/viewer/warning_icon.js, loaded by this app's
  // index.html as a sibling exactly the way storage/adapter.js's transport
  // decision is.
  //
  // Reached through here rather than from app.js, and that is the rule this
  // app already follows for the other shared thing it uses (see
  // storage/adapter.js's AA.chooseTransport): a renderer does not reach across
  // into the viewer's namespace, and when the sibling file did not load the
  // failure says which file and why rather than `undefined is not a function`.
  AA.warningIcon = function (className) {
    var viewer = window.ViewerApp;
    if (!viewer || !viewer.warningIcon) {
      throw new Error(
        "the shared alert mark did not load: this app is served beside " +
        "apps/viewer/ (its index.html loads ../viewer/warning_icon.js), so " +
        "serve the apps/ directory, not apps/annotate/ alone"
      );
    }
    return viewer.warningIcon(className);
  };

  // The alerts ONE row has to admit about itself, as a list, because the badge
  // that shows them is one badge however many there are. A coarse state is
  // single-valued today, so this returns zero or one; it is a list anyway
  // because the badge's contract ("lists out the actual alerts") is the plural
  // one, and a second carrier added later must not need a new badge.
  AA.elementAlerts = function (bindingState) {
    var text = AA.BINDING_STATE_ALERTS[bindingState];
    return text ? [{ state: bindingState, text: text }] : [];
  };

  AA.topologyEdgeKey = function (topologyId, edgeId) {
    return { kind: "topology_edge", topology_id: topologyId, edge_id: edgeId };
  };

  AA.stackElementKey = function (stackId, elementId) {
    return { kind: "stack_element", stack_id: stackId, element_id: elementId };
  };

  function stackKeyEquals(a, b) {
    if (!a || !b || a.kind !== b.kind) return false;
    if (a.kind === "topology_edge") {
      return a.topology_id === b.topology_id && a.edge_id === b.edge_id;
    }
    return a.stack_id === b.stack_id && a.element_id === b.element_id;
  }
  AA.stackKeyEquals = stackKeyEquals;

  // The model whose ids `topology` reuses -- the projection's `ids_from`
  // (docs/DAG_TOPOLOGY.md, "Models") -- or null.
  AA.topologyIdsFrom = function (topology) {
    var id = topology && topology.ids_from;
    return typeof id === "string" && id ? id : null;
  };

  // The stack key every event about `edgeId` is written under, opened on
  // `topology`. An edge id a model shares with the model it reuses ids from
  // names ONE feature, so it has one key, the source model's -- whichever
  // model is open -- and every bind, re-pick, accept and reject on it lands
  // on the record the fold already has (tolerance_stack.topology.
  // identity_topology_id is the same rule; a v2-keyed event superseding a
  // v1-keyed one is refused by the fold). `topologies` is the projection's
  // list; with the source model absent from it the edge keeps its own key.
  AA.identityKey = function (topology, edgeId, topologies) {
    var from = AA.topologyIdsFrom(topology);
    var source = from ? (topologies || []).filter(function (t) { return t && t.id === from; })[0] : null;
    var shared = source && (source.edges || []).some(function (e) { return e.id === edgeId; });
    return AA.topologyEdgeKey(shared ? from : topology.id, edgeId);
  };

  // The bindings a topology READS: its own, plus -- for a model that reuses
  // another's ids -- that model's record on every edge id this one also has,
  // answered under this topology's id. Every write on such an edge goes to
  // the source model's key (AA.identityKey), so the copy is the one record
  // there is: this session's events fold into it, and it carries both ends.
  // A topology with no `ids_from` gets the projection back untouched.
  //
  // Since 2026-11-12 (handoff a_feature_is_bound_once_to_a_set_of_faces) a
  // fold with `features` answers every end with the binding of the feature
  // that end IS (VA.endView) -- that is the read-through now, and the rows
  // below are only for a projection built before features existed.
  AA.identityReadThrough = function (identityProjection, topology) {
    if (identityProjection && identityProjection.features && topology) {
      return viewerFold().endView(identityProjection, topology);
    }
    var from = AA.topologyIdsFrom(topology);
    if (!identityProjection || !from) return identityProjection;
    var rows = identityProjection.stack_keys || [];
    var edges = {};
    (topology.edges || []).forEach(function (e) { edges[e.id] = true; });
    var read = [];
    rows.forEach(function (row) {
      var k = row && row.stack_key;
      if (!k || k.kind !== "topology_edge" || k.topology_id !== from || !edges[k.edge_id]) return;
      var copy = {};
      Object.keys(row).forEach(function (field) { copy[field] = row[field]; });
      copy.stack_key = AA.topologyEdgeKey(topology.id, k.edge_id);
      copy.read_from = from;
      read.push(copy);
    });
    if (!read.length) return identityProjection;
    var out = {};
    Object.keys(identityProjection).forEach(function (field) { out[field] = identityProjection[field]; });
    out.stack_keys = read.concat(rows);
    return out;
  };

  // `identityProjection` is data/projections/feature-identity/bindings.json,
  // parsed -- its `stack_keys` array, one entry per StackKeyBindings.as_dict().
  AA.findBindingRecord = function (identityProjection, key) {
    if (!identityProjection || !identityProjection.stack_keys) return null;
    for (var i = 0; i < identityProjection.stack_keys.length; i++) {
      var row = identityProjection.stack_keys[i];
      if (stackKeyEquals(row.stack_key, key)) return row;
    }
    return null;
  };

  // `staleness` is an optional {event_id: "confirmed"|"needs_re_confirmation"}
  // map -- tolerance_stack.feature_identity.revalidate_projection's output,
  // if the caller has one loaded (a projection rebuild that named a
  // --mesh-replacements file). Absent staleness info means "nothing known to
  // have changed", which reads as plain `bound`, never a guessed confirmation.
  //
  // The precedence is the fold's (StackKeyBindings.state): bound, then
  // owner_not_in_set, then proposed -- and a record whose only events are
  // rejected proposals is unbound, exactly like no record at all.
  AA.elementBindingState = function (record, staleness) {
    if (!record) return AA.BINDING_STATES.UNBOUND;
    if (!record.bindings || record.bindings.length === 0) {
      if ((record.owner_not_in_set || []).length) return AA.BINDING_STATES.OWNER_NOT_IN_SET;
      if ((record.proposals || []).length) return AA.BINDING_STATES.PROPOSED;
      return AA.BINDING_STATES.UNBOUND;
    }
    if (staleness) {
      for (var i = 0; i < record.bindings.length; i++) {
        var eventId = record.bindings[i].event_id;
        if (staleness[eventId] === "needs_re_confirmation") {
          return AA.BINDING_STATES.NEEDS_RECONFIRMATION;
        }
      }
    }
    return AA.BINDING_STATES.BOUND;
  };

  // --- event construction ---------------------------------------------------
  // Mirrors tolerance_stack.feature_identity.FeatureIdentityEvent.as_dict()
  // field for field, so a file this app writes round-trips through
  // FeatureIdentityEvent.from_dict() with no translation step. Validates the
  // same invariants __post_init__ does, on the fields a UI can get wrong
  // before a write ever reaches disk -- defense in depth, not a replacement
  // for the Python-side check the projection rebuild still runs.

  function requireOneOf(name, value, vocabulary) {
    if (vocabulary.indexOf(value) === -1) {
      throw new Error(name + " must be one of " + vocabulary.join(", ") + ", got " + JSON.stringify(value));
    }
  }

  // The geometry key a pick binds, and the WHOLE of what a pick contributes
  // to an event: the part's sha256, the face id and that face's own manifest
  // record -- all part-local. Since 2026-10-14 a part is drawn at every
  // occurrence the assembly records, and a pick says which drawn occurrence
  // it landed on (`pick.occurrence`); that never reaches here, so a face
  // bound on the tangential link's third occurrence is the same binding a
  // pick on its first would have written, and the same one written before
  // parts were placed at all. `feature-identity/v0` is unchanged.
  // The two event shapes this app writes (feature_identity.SCHEMA_EVENT and
  // SCHEMA_EVENT_V1). Every binding, answer, correction and unbind is a
  // FEATURE's since 2026-11-12: {feature_key, geometry_keys}. The edge-end
  // shape is written for an owner_not_in_set finding alone, which names a
  // dimension and no end.
  AA.EVENT_SCHEMA_V0 = "joby.tolerance_stack/feature-identity/v0";
  AA.EVENT_SCHEMA_V1 = "joby.tolerance_stack/feature-identity/v1";

  function geometryDict(g) {
    return { source_step_sha256: g.sourceStepSha256, face_id: g.faceId,
      area_native2: g.areaNative2, centroid_native: g.centroidNative };
  }
  function geometryFields(d) {
    return { sourceStepSha256: d.source_step_sha256, faceId: d.face_id,
      areaNative2: d.area_native2, centroidNative: d.centroid_native };
  }
  // The faces an event or a pseudo event at an end names, as event dicts:
  // the whole set (`geometry_keys`) where it has one.
  function eventFaceDicts(e) {
    if (!e) return [];
    if (Array.isArray(e.geometry_keys)) return e.geometry_keys;
    return e.geometry_key ? [e.geometry_key] : [];
  }
  AA.eventFaceDicts = eventFaceDicts;

  // A feature's subject on an event: {topology_id, part, node}.
  function featureKeyDict(k) { return { topology_id: k.topology_id, part: k.part, node: k.node }; }

  AA.geometryKeyOfPick = function (pick) {
    return {
      sourceStepSha256: pick.sha256,
      faceId: pick.faceId,
      areaNative2: pick.record.area_native2,
      centroidNative: pick.record.centroid_native,
    };
  };

  // `fields.featureKey` writes the v1 shape: the feature, and its faces
  // (`geometryKeys`, or the one `geometryKey`) -- one mesh, each face once.
  // Without it, the v0 edge-end shape (`stackKey`, `direction`, one face).
  AA.buildBoundEvent = function (fields) {
    if (fields.gdtModifier != null) requireOneOf("gdt_modifier", fields.gdtModifier, AA.GDT_MODIFIERS);
    if (fields.ownerPath) requireOneOf("owner_path.kind", fields.ownerPath.kind, AA.PATH_KINDS);
    var event;
    if (fields.featureKey) {
      var faces = fields.geometryKeys || (fields.geometryKey ? [fields.geometryKey] : []);
      if (!faces.length) throw new Error("a bound event requires at least one face");
      var seen = {};
      faces.forEach(function (g) {
        var id = g.sourceStepSha256 + "#" + g.faceId;
        if (seen[id]) throw new Error("a bound event names face " + g.faceId + " twice");
        seen[id] = true;
        if (g.sourceStepSha256 !== faces[0].sourceStepSha256) throw new Error("a feature's faces are on one part");
      });
      event = {
        schema: AA.EVENT_SCHEMA_V1,
        event_id: fields.eventId,
        seq: fields.seq,
        created_at: fields.createdAt,
        recorded_by: fields.recordedBy,
        feature_key: featureKeyDict(fields.featureKey),
        verdict: "bound",
        geometry_keys: faces.map(geometryDict),
      };
    } else {
      requireOneOf("direction", fields.direction, AA.DIRECTIONS);
      if (!fields.geometryKey) throw new Error("a bound event requires a geometryKey");
      event = {
        schema: AA.EVENT_SCHEMA_V0,
        event_id: fields.eventId,
        seq: fields.seq,
        created_at: fields.createdAt,
        recorded_by: fields.recordedBy,
        stack_key: fields.stackKey,
        verdict: "bound",
        geometry_key: geometryDict(fields.geometryKey),
        direction: fields.direction,
      };
    }
    if (fields.compositionNote) event.composition_note = fields.compositionNote;
    if (fields.ownerPart) event.owner_part = fields.ownerPart;
    if (fields.ownerPath) {
      event.owner_path = { kind: fields.ownerPath.kind };
      if (fields.ownerPath.via) event.owner_path.via = fields.ownerPath.via;
      if (fields.ownerPath.note) event.owner_path.note = fields.ownerPath.note;
    }
    if (fields.gdtModifier) event.gdt_modifier = fields.gdtModifier;
    if (fields.generalTolRegime) event.general_tol_regime = fields.generalTolRegime;
    if (fields.note) event.note = fields.note;
    // The earlier event on this same key that this one corrects. The fold
    // (tolerance_stack.feature_identity.build_projection) hides that event and
    // keeps it; nothing else about the schema changes.
    if (fields.supersedes) event.supersedes = fields.supersedes;
    // The agent's proposal this binding accepts (an Accept click).
    if (fields.ratifies) event.ratifies = fields.ratifies;
    return event;
  };

  // --- an agent's proposal, and a human's answer to it ------------------------
  //
  // scripts/propose_bindings.py writes the proposals; this app only ever
  // answers them. The fold never lets a proposal stand, so a proposal is drawn
  // apart (dashed, in the suggestion colour, a hollow anchor) and the scene's
  // anchors stay where they were until a human accepts.

  // Who a human is on an event: "annotate-app:<reviewer>". `reviewer` is
  // AA.CONFIG.reviewer, hand-edited like the rest of that file.
  AA.humanActor = function (reviewer) {
    var who = String(reviewer || "").trim();
    if (!who) throw new Error("no reviewer is configured (config.js), so this app cannot say who answered");
    return AA.ACTOR_KINDS[0] + ":" + who;
  };

  // The actor kind an event's `recorded_by` starts with, or null -- Python's
  // feature_identity.actor_kind.
  AA.actorKind = function (recordedBy) {
    var text = String(recordedBy || "");
    var cut = text.indexOf(":");
    if (cut === -1) return null;
    var head = text.slice(0, cut);
    return AA.ACTOR_KINDS.indexOf(head) === -1 ? null : head;
  };

  // Accept: the proposed face, at the proposed end, as an ordinary `bound`
  // event naming the proposal. `supersedes` only when that end already has a
  // binding the accept replaces.
  AA.buildAcceptEvent = function (proposal, fields) {
    if (!proposal || proposal.verdict !== "proposed") throw new Error("only a proposal can be accepted");
    if (AA.actorKind(fields.recordedBy) === AA.ACTOR_KINDS[1]) {
      throw new Error("an agent only proposes -- a human accepts");
    }
    var key = proposal.geometry_key;
    if (proposal.feature_key) {
      // The feature's accept: the proposed faces and any the pick swept or
      // the human took with them (`fields.geometryKeys`), the proposed first.
      var faces = eventFaceDicts(proposal).map(geometryFields);
      (fields.geometryKeys || []).forEach(function (g) {
        if (!faces.some(function (f) { return f.sourceStepSha256 === g.sourceStepSha256 && f.faceId === g.faceId; })) {
          faces.push(g);
        }
      });
      return AA.buildBoundEvent({
        eventId: fields.eventId, seq: fields.seq, createdAt: fields.createdAt,
        recordedBy: fields.recordedBy, featureKey: proposal.feature_key, geometryKeys: faces,
        supersedes: fields.supersedes || null, ratifies: proposal.event_id,
      });
    }
    return AA.buildBoundEvent({
      eventId: fields.eventId, seq: fields.seq, createdAt: fields.createdAt,
      recordedBy: fields.recordedBy, stackKey: proposal.stack_key,
      geometryKey: geometryFields(key),
      direction: proposal.direction,
      supersedes: fields.supersedes || null,
      ratifies: proposal.event_id,
    });
  };

  // Reject: names the proposal, carries no face.
  AA.buildRejectEvent = function (proposal, fields) {
    if (!proposal || proposal.verdict !== "proposed") throw new Error("only a proposal can be rejected");
    if (AA.actorKind(fields.recordedBy) === AA.ACTOR_KINDS[1]) {
      throw new Error("an agent only proposes -- a human rejects");
    }
    var event = {
      schema: proposal.feature_key ? AA.EVENT_SCHEMA_V1 : AA.EVENT_SCHEMA_V0,
      event_id: fields.eventId,
      seq: fields.seq,
      created_at: fields.createdAt,
      recorded_by: fields.recordedBy,
    };
    if (proposal.feature_key) event.feature_key = featureKeyDict(proposal.feature_key);
    else event.stack_key = proposal.stack_key;
    event.verdict = "rejected";
    event.rejects = proposal.event_id;
    if (fields.note) event.note = fields.note;
    return event;
  };

  // Who proposed, in everyday words: "agent" for an agent, the reviewer's
  // name for a person, and the raw string for an event older than the prefix.
  AA.actorWords = function (recordedBy) {
    var kind = AA.actorKind(recordedBy);
    if (kind === AA.ACTOR_KINDS[1]) return "agent";
    if (kind === AA.ACTOR_KINDS[0]) return String(recordedBy).slice(kind.length + 1);
    return String(recordedBy || "unknown");
  };

  // The open proposals on a record, one row per proposal, in the same shape
  // AA.describeBindings uses -- end name, face -- plus who, how sure and why.
  AA.describeProposals = function (record, names) {
    var nm = names || {};
    return ((record && record.proposals) || []).map(function (p) {
      var key = p.geometry_key || {};
      return {
        eventId: p.event_id,
        direction: p.direction,
        end: nm[p.direction] || p.direction,
        face: key.face_id,
        sha256: key.source_step_sha256,
        confidence: p.confidence,
        actor: AA.actorWords(p.recorded_by),
        basis: p.basis || "",
        event: p,
      };
    });
  };

  //: The words a rail row says about a suggestion, in sweep mode and in bind
  //: mode alike (handoff a_rail_row_with_a_proposal_says_so_and_accepts_it_
  //: in_place): an open proposal is "suggested · high", an end the contact
  //: engine ranked and nobody proposed is "candidates · 3". Reader words only
  //: -- who proposed it and why are on the hover, never on the row.
  AA.SUGGESTION_ROW_WORDS = Object.freeze({
    suggested: "suggested · {confidence}",
    candidates: "candidates · {n}",
    accept: "Accept",
    acceptTitle: "bind the suggested face at this end",
  });

  // A list of open proposals, surest first (AA.PROPOSAL_CONFIDENCES' order),
  // stable within one confidence.
  AA.surestFirst = function (proposals) {
    return (proposals || []).map(function (p, i) { return { p: p, i: i }; }).sort(function (a, b) {
      var d = AA.PROPOSAL_CONFIDENCES.indexOf(a.p.confidence) - AA.PROPOSAL_CONFIDENCES.indexOf(b.p.confidence);
      return d || a.i - b.i;
    }).map(function (x) { return x.p; });
  };

  // The open proposals at ONE end of a record, surest first. A null
  // direction is every end's.
  AA.endProposals = function (record, direction) {
    return AA.surestFirst(((record && record.proposals) || []).filter(function (p) {
      return p && (!direction || p.direction === direction);
    }));
  };

  // The rail row's suggestion line: "suggested · high", naming the surest of
  // the row's open proposals at an end nothing is bound at, or null when there
  // is none. Since 2026-11-12 a proposal follows its feature, so a feature
  // bound through one edge still lists the proposals other edges' ends were
  // read through to it; a bound end says bound, never suggested.
  AA.proposalChip = function (record) {
    var best = AA.endProposals(record, null).filter(function (p) {
      return !((record && record.bindings) || []).some(function (b) { return b.direction === p.direction; });
    })[0];
    if (!best) return null;
    return AA.SUGGESTION_ROW_WORDS.suggested.replace("{confidence}", best.confidence);
  };

  // What hovering a proposed face says: who, how sure, and the basis.
  AA.proposalHoverText = function (row) {
    return "Proposed by " + row.actor + " (" + row.confidence + "): " + row.basis;
  };

  // --- one human answer at one end, planned once -----------------------------
  //
  // Every surface that answers a proposal -- the sweep rail's Accept, the
  // armed pick that binds a different face, the bind bar's Accept and Reject
  // -- plans here and writes what AA.buildAnswerEvents returns, in that
  // order. A plan is {accept: proposal|null, reject: [proposal], pick:
  // {geometryKey, direction, stackKey}|null, supersedes: event id|null}:
  // at most one `bound` event (an accepted proposal's, or a picked face's),
  // after every rejection.

  //: The three answers (AA.planAnswer's `verb`).
  AA.ANSWER_VERBS = Object.freeze(["accept", "reject", "pick"]);

  // The binding an answer at this end replaces: the end's one standing
  // binding, and nothing when it has none or several (a re-pick replaces;
  // two faces at one end are not guessed between -- AA.planArmedClick's rule).
  // An end reads its feature's binding once per face the feature holds, so
  // the count is of distinct EVENTS: a three-face set is one binding.
  // The bindings a human made, out of a feature's or an end's standing ones.
  // Since 2026-12-02 a feature nobody has checked stands on an agent's high
  // proposal (identity_fold.js, VA.standingProposal), which then sits in
  // `bindings` -- but it is still a proposal: a human's write answers it
  // (ratifies or rejects), and never supersedes or takes it back.
  AA.humanBindings = function (list) {
    return (list || []).filter(function (b) { return b && b.verdict !== "proposed"; });
  };
  // The agent's proposals a feature stands on, out of the same list.
  AA.uncheckedBindings = function (list) {
    return AA.distinctEvents((list || []).filter(function (b) { return b && b.verdict === "proposed"; }));
  };

  AA.answerSupersedes = function (standing) {
    var ids = [];
    AA.humanBindings(standing).forEach(function (b) { if (ids.indexOf(b.event_id) === -1) ids.push(b.event_id); });
    return ids.length === 1 ? ids[0] : null;
  };

  // `verb` accept: `proposal` accepted. reject: `proposal` turned down.
  // pick: the human picked `pick` ({sha256, faceId, geometryKey}) at the end
  // the open proposals `open` sit at -- a proposal naming that very face is
  // accepted, and every other open one at the end is turned down, so the
  // engine never proposes those faces for this key again. `standing` is the
  // end's standing bindings.
  AA.planAnswer = function (verb, args) {
    var a = args || {};
    if (AA.ANSWER_VERBS.indexOf(verb) === -1) {
      throw new Error("an answer is one of " + AA.ANSWER_VERBS.join(", ") + ", got " + JSON.stringify(verb));
    }
    var supersedes = AA.answerSupersedes(a.standing);
    if (verb === AA.ANSWER_VERBS[0]) {
      if (!a.proposal) throw new Error("accept names the proposal it accepts");
      return { accept: a.proposal, reject: [], pick: null, supersedes: supersedes };
    }
    if (verb === AA.ANSWER_VERBS[1]) {
      if (!a.proposal) throw new Error("reject names the proposal it turns down");
      return { accept: null, reject: [a.proposal], pick: null, supersedes: null };
    }
    var pick = a.pick;
    if (!pick || !pick.geometryKey) throw new Error("a pick answer needs the picked face");
    var same = (a.open || []).filter(function (p) {
      var g = p.geometry_key || {};
      return g.source_step_sha256 === pick.geometryKey.sourceStepSha256 && g.face_id === pick.geometryKey.faceId;
    })[0] || null;
    return {
      accept: same,
      reject: (a.open || []).filter(function (p) {
        // One proposal reaches an end once per face it names: it is the
        // same proposal, answered once.
        return p !== same && !(same && p.event_id === same.event_id);
      }).filter(function (p, i, all) {
        return all.findIndex(function (q) { return q.event_id === p.event_id; }) === i;
      }),
      pick: same ? null : pick,
      supersedes: supersedes,
      // The faces that go with the pick (a split surface's siblings, a group
      // the human took), written beside it on the feature.
      faces: pick.geometryKeys || null,
    };
  };

  // The events a plan writes, in the order they are written: every
  // `rejected`, then the one `bound`. `fields` is {eventId, seq, createdAt,
  // recordedBy}; each event after the first takes the next seq, and a
  // rejection's id is the bound event's with "-rejected-<n>" after it, so one
  // gesture's events are told apart and stay together.
  AA.buildAnswerEvents = function (plan, fields) {
    var out = [];
    var seq = fields.seq;
    (plan.reject || []).forEach(function (p, i) {
      out.push(AA.buildRejectEvent(p, { eventId: fields.eventId + "-rejected-" + (i + 1), seq: seq++,
        createdAt: fields.createdAt, recordedBy: fields.recordedBy }));
    });
    if (plan.accept) {
      out.push(AA.buildAcceptEvent(plan.accept, { eventId: fields.eventId, seq: seq++,
        createdAt: fields.createdAt, recordedBy: fields.recordedBy, supersedes: plan.supersedes,
        geometryKeys: plan.faces || null }));
    } else if (plan.pick) {
      if (AA.actorKind(fields.recordedBy) === AA.ACTOR_KINDS[1]) {
        throw new Error("an agent only proposes -- a human binds");
      }
      out.push(AA.buildBoundEvent({
        eventId: fields.eventId, seq: seq++, createdAt: fields.createdAt,
        recordedBy: fields.recordedBy, stackKey: plan.pick.stackKey,
        featureKey: plan.pick.featureKey || null,
        geometryKey: plan.pick.geometryKey, geometryKeys: plan.pick.geometryKeys || null,
        direction: plan.pick.direction,
        supersedes: plan.supersedes,
      }));
    }
    return out;
  };

  // --- correcting a binding ---------------------------------------------------
  // A later event names the earlier one it corrects; the fold hides it and
  // history keeps it. The browser's fold is apps/viewer/identity_fold.js, one
  // file for both apps (loaded beside this one, as warning_icon.js is).
  function viewerFold() {
    var viewer = window.ViewerApp;
    if (!viewer || !viewer.addIdentityEvent) {
      throw new Error("the shared identity fold did not load: this app is served beside apps/viewer/ " +
        "(its index.html loads ../viewer/identity_fold.js)");
    }
    return viewer;
  }

  // The served log's schema (tolerance_stack/feature_identity.py's
  // SCHEMA_SERVED_LOG; tests/test_identity_fold_is_paired.py pairs the two),
  // and the message this app posts the shell after every event it writes:
  // {type, projection, installedMeshes} (the viewer's
  // VA.SCENE_IDENTITY_MESSAGE).
  AA.SERVED_LOG_SCHEMA = "joby.tolerance_stack/feature-identity-log/v0";
  AA.IDENTITY_MESSAGE = "annotate:identity";
  // The served log's field naming the inbox file each event came from
  // ({file name: event id}; feature_identity.py's SERVED_LOG_FILES_FIELD,
  // paired by the same test): the first write of a page opens only the files
  // it does not name (storage/fsa.js's _primeFromServedLog). No fold reads it.
  AA.SERVED_LOG_FILES_FIELD = "files";

  // The served log's document, as tolerance_stack/feature_identity.py's
  // served_log writes it: the events in log order, and the meshes, sorted.
  // `sameSurface` is the served log's `same_surface` (face pairs read through
  // to one feature that are one surface): a fact about old events, computed
  // where the meshes are, and carried over unchanged by every rewrite.
  // `files`, the inbox file each event came from, by name, in name order.
  AA.servedLogDoc = function (events, installedMeshes, sameSurface, files) {
    var doc = {
      schema: AA.SERVED_LOG_SCHEMA,
      events: (events || []).slice().sort(viewerFold().identityLogOrder),
      installed_meshes: (installedMeshes || []).slice().sort(),
    };
    if (sameSurface) doc.same_surface = sameSurface;
    if (files) {
      var named = {};
      Object.keys(files).sort().forEach(function (name) { named[name] = files[name]; });
      doc[AA.SERVED_LOG_FILES_FIELD] = named;
    }
    return doc;
  };

  // The faces to mark bound: every standing binding in the record whose part
  // `isOpen(sha256)` -- each face once, [{sha256, faceId}].
  // A fold with features marks every face a bound feature holds (a set's
  // every face); one without, every standing binding's face.
  AA.planBoundMarks = function (identity, isOpen) {
    var seen = {};
    var out = [];
    var rows = (identity && identity.features)
      ? identity.features.filter(function (r) { return r.state === "bound"; })
        .map(function (r) { return { bindings: window.ViewerApp.drawnFaces(r).map(function (f) { return { geometry_key: f }; }) }; })
      : ((identity && identity.stack_keys) || []);
    rows.forEach(function (row) {
      (row.bindings || []).forEach(function (b) {
        var key = b && b.geometry_key;
        if (!key || !isOpen(key.source_step_sha256)) return;
        var id = key.source_step_sha256 + "#" + key.face_id;
        if (seen[id]) return;
        seen[id] = true;
        out.push({ sha256: key.source_step_sha256, faceId: key.face_id });
      });
    });
    return out;
  };

  // The whole log folded, in the projection's shape (VA.foldIdentityEvents).
  // `opts` ({topologies, sameSurface}) adds the feature fold.
  AA.foldEvents = function (events, opts) {
    return viewerFold().foldIdentityEvents(events, AA.VERDICTS, opts || null);
  };

  // Add one session event to a projection row, as build_projection would.
  AA.addEventToRecord = function (row, event) {
    return viewerFold().addIdentityEvent(row, event);
  };

  // An unbind: a `retracted` event naming the standing binding it takes back.
  // It carries no face; the fold hides that binding and history keeps both.
  AA.buildRetractEvent = function (binding, fields) {
    if (!binding || binding.verdict !== "bound") throw new Error("only a binding can be taken back");
    if (AA.actorKind(fields.recordedBy) === AA.ACTOR_KINDS[1]) {
      throw new Error("an agent only proposes -- a human unbinds");
    }
    var event = {
      schema: binding.feature_key ? AA.EVENT_SCHEMA_V1 : AA.EVENT_SCHEMA_V0,
      event_id: fields.eventId,
      seq: fields.seq,
      created_at: fields.createdAt,
      recorded_by: fields.recordedBy,
    };
    if (binding.feature_key) event.feature_key = featureKeyDict(binding.feature_key);
    else event.stack_key = binding.stack_key;
    event.verdict = "retracted";
    event.retracts = binding.event_id;
    if (fields.note) event.note = fields.note;
    return event;
  };

  // The event a correction writes: the binding it corrects, with the face
  // and/or the end changed. Everything else the earlier event said about the
  // feature (owner, modifier, regime, note) carries over -- a correction of
  // WHICH face must not silently drop what was recorded about it.
  //
  // A binding that is a feature's (`feature_key`, which every binding the end
  // view hands out carries) is corrected on its feature: the whole set is
  // re-picked (`fields.geometryKeys`, or the one `geometryKey`), or kept
  // (neither given), and `fields.featureKey` moves it to another feature (a
  // flip).
  AA.buildCorrectionEvent = function (earlier, fields) {
    if (earlier.feature_key || fields.featureKey) {
      var keep = {
        compositionNote: earlier.composition_note, ownerPart: earlier.owner_part,
        ownerPath: earlier.owner_path, gdtModifier: earlier.gdt_modifier,
        generalTolRegime: earlier.general_tol_regime, note: earlier.note,
      };
      var v1 = {};
      Object.keys(keep).forEach(function (k) { v1[k] = keep[k]; });
      Object.keys(fields).forEach(function (k) { if (fields[k] != null) v1[k] = fields[k]; });
      v1.geometryKeys = fields.geometryKeys || (fields.geometryKey ? [fields.geometryKey]
        : eventFaceDicts(earlier).map(geometryFields));
      v1.geometryKey = null;
      v1.featureKey = fields.featureKey || earlier.feature_key;
      v1.supersedes = earlier.event_id;
      return AA.buildBoundEvent(v1);
    }
    var geometryKey = fields.geometryKey || geometryFields(earlier.geometry_key);
    var carried = {
      compositionNote: earlier.composition_note,
      ownerPart: earlier.owner_part,
      ownerPath: earlier.owner_path,
      gdtModifier: earlier.gdt_modifier,
      generalTolRegime: earlier.general_tol_regime,
      note: earlier.note,
    };
    var merged = {};
    Object.keys(carried).forEach(function (k) { merged[k] = carried[k]; });
    Object.keys(fields).forEach(function (k) {
      if (fields[k] != null) merged[k] = fields[k];
    });
    merged.geometryKey = geometryKey;
    merged.direction = fields.direction || earlier.direction;
    merged.stackKey = earlier.stack_key;
    merged.supersedes = earlier.event_id;
    return AA.buildBoundEvent(merged);
  };

  // --- a feature's whole set, written as one event (handoff a_disagreement_
  // is_settled_by_keep_or_let_go) --------------------------------------------
  //
  // A feature may hold more than one standing binding: two picks that
  // disagree, or the same pick written twice. Keep, Add a face and Remove
  // write the feature's whole new set; Unbind lets it all go. Each is ONE
  // event naming EVERY binding it replaces -- `supersedes` / `retracts` is one
  // id, or a list of them when there are several (the fold's VA.namedIds) --
  // so after it the feature holds exactly what was written, or nothing.

  // The distinct standing events of a list (an end lists a binding once per
  // face it holds), in the order given.
  AA.distinctEvents = function (list) {
    var seen = {};
    return (list || []).filter(function (b) {
      if (!b || seen[b.event_id]) return false;
      seen[b.event_id] = true;
      return true;
    });
  };

  // One id as itself, several as a list, none as null.
  AA.namedOrOne = function (ids) {
    if (!ids || !ids.length) return null;
    return ids.length === 1 ? ids[0] : ids.slice();
  };

  // The set event: `standing` the feature's bindings (a feature record's
  // `bindings`); `fields` as buildBoundEvent's, with `featureKey` and
  // `geometryKeys`. Supersedes every feature-keyed binding standing; old
  // edge-end bindings read through to the feature need no pointer, since any
  // feature-keyed write replaces them. What was recorded about the feature
  // (owner, modifier, regime, note) carries over from the newest of them.
  AA.buildFeatureSetEvent = function (standing, fields) {
    var own = AA.distinctEvents(AA.humanBindings(standing)).filter(function (b) { return b.feature_key; });
    if (!own.length) return AA.buildBoundEvent(fields);
    var event = AA.buildCorrectionEvent(own[own.length - 1], fields);
    event.supersedes = AA.namedOrOne(own.map(function (b) { return b.event_id; }));
    return event;
  };

  // The let-go event: one feature-keyed `retracted` naming every binding the
  // feature holds -- its own, or old edge-end ones read through to it.
  AA.buildLetGoEvent = function (featureKey, standing, fields) {
    var all = AA.distinctEvents(AA.humanBindings(standing));
    if (!featureKey) throw new Error("an unbind names the feature it lets go");
    if (!all.length) throw new Error("nothing is bound to let go");
    if (AA.actorKind(fields.recordedBy) === AA.ACTOR_KINDS[1]) {
      throw new Error("an agent only proposes -- a human unbinds");
    }
    var event = {
      schema: AA.EVENT_SCHEMA_V1,
      event_id: fields.eventId,
      seq: fields.seq,
      created_at: fields.createdAt,
      recorded_by: fields.recordedBy,
      feature_key: featureKeyDict(featureKey),
      verdict: "retracted",
      retracts: AA.namedOrOne(all.map(function (b) { return b.event_id; })),
    };
    if (fields.note) event.note = fields.note;
    return event;
  };

  // --- every bind-mode write, planned once (review round 1, B1) -------------
  //
  // A binding is a feature's, so the bind form's Bind and Replace, and the
  // bindings block's Flip, all write feature-keyed events, planned here:
  //   - `target` is the binding being replaced (a correction) -- or, with
  //     none named, the feature's one standing binding (`standing`, the end's
  //     rows: one per face, so counted by event), since a feature holds one;
  //   - the target on THIS feature is superseded (a v1 binding, or an old
  //     edge-end one read through to it -- the one pointer that crosses);
  //   - a target on ANOTHER feature (a flip, a correction to the other end)
  //     is taken back there, after the new binding is written here.
  // `fields` is {eventId, seq, createdAt, recordedBy, ...notes}; a second
  // event takes the next seq. Returns the events in the order to write them.
  AA.planFeatureWrite = function (args) {
    var a = args || {};
    if (!a.featureKey) throw new Error("a binding names the feature it is on");
    var token = function (k) { return k ? [k.topology_id, k.part, k.node].join(" ") : null; };
    var ids = [];
    var mine = AA.humanBindings(a.standing);
    mine.forEach(function (b) { if (ids.indexOf(b.event_id) === -1) ids.push(b.event_id); });
    var target = a.target || (ids.length === 1 ? mine.filter(function (b) { return b.event_id === ids[0]; })[0] : null);
    var same = !!(target && target.feature_key && token(target.feature_key) === token(a.featureKey));
    var fields = {};
    Object.keys(a.fields || {}).forEach(function (k) { fields[k] = a.fields[k]; });
    fields.featureKey = a.featureKey;
    fields.geometryKeys = a.faces;
    fields.geometryKey = null;
    fields.stackKey = null;
    fields.direction = null;
    fields.supersedes = same ? target.event_id : null;
    var out = [AA.buildBoundEvent(fields)];
    if (target && !same) {
      out.push(AA.buildRetractEvent(target, { eventId: fields.eventId + "-here", seq: fields.seq + 1,
        createdAt: fields.createdAt, recordedBy: fields.recordedBy }));
    }
    return out;
  };

  // The faces an event names, as the geometry fields a planner takes.
  AA.eventFaceFields = function (e) { return eventFaceDicts(e).map(geometryFields); };

  // The other end of an edge's dimension.
  AA.otherDirection = function (direction) {
    return AA.DIRECTIONS.filter(function (d) { return d !== direction; })[0];
  };

  // The record with one binding taken out -- what the bind form plans against
  // while that binding is being corrected, so the end it held is open again.
  AA.recordWithout = function (record, eventId) {
    if (!record) return record;
    var copy = {};
    Object.keys(record).forEach(function (k) { copy[k] = record[k]; });
    copy.bindings = (record.bindings || []).filter(function (b) { return b.event_id !== eventId; });
    return copy;
  };

  // What the row shows of a record's bindings, in everyday words: one line per
  // standing binding (its end's name and face) and, under a disclosure, one per
  // binding a later event corrected (date, end, face). No event ids -- they
  // stay on the event and in `eventId` for the controls to act on.
  AA.describeBindings = function (record, names) {
    var nm = names || {};
    var line = function (b) {
      var key = b.geometry_key || {};
      return {
        eventId: b.event_id,
        direction: b.direction,
        end: nm[b.direction] || b.direction,
        face: key.face_id,
        date: String(b.created_at || "").slice(0, 10),
        event: b,
      };
    };
    return {
      current: ((record && record.bindings) || []).map(line),
      earlier: ((record && record.superseded) || []).map(line),
    };
  };

  AA.buildOwnerNotInSetEvent = function (fields) {
    var event = {
      schema: "joby.tolerance_stack/feature-identity/v0",
      event_id: fields.eventId,
      seq: fields.seq,
      created_at: fields.createdAt,
      recorded_by: fields.recordedBy,
      stack_key: fields.stackKey,
      verdict: "owner_not_in_set",
    };
    if (fields.note) event.note = fields.note;
    return event;
  };

  // The next event's seq: one past the highest the log is known to hold. A
  // served projection lists its events as ids (`built_from_events`), which
  // carry no number the page can read, so the highest seq is read off every
  // full event the projection embeds (bindings, proposals, rejections ...),
  // floored by the event count -- `seq` is unique across the log -- and by
  // this session's own events.
  //
  // `onDisk` is the seq of every event the folder holds now (the storage's
  // listFeatureIdentityEventSeqs), and it is the one that matters: the
  // projection is a snapshot from the last rebuild and the page's load, and an
  // agent's proposals written since are on disk and in neither. Numbering off
  // the snapshot is how four of Jeff's 2026-11-06 accepts took seqs 56-59
  // that proposals already held, and the log stopped folding (handoff
  // the_bindings_projection_folds_the_events_jeff_accepted). Never from
  // filenames: a session once wrote prefixes that disagree with `seq`.
  AA.nextEventSeq = function (projection, sessionEvents, onDisk) {
    var max = 0;
    function walk(node) {
      if (Array.isArray(node)) { node.forEach(walk); return; }
      if (!node || typeof node !== "object") return;
      if (typeof node.event_id === "string" && typeof node.seq === "number") max = Math.max(max, node.seq);
      Object.keys(node).forEach(function (k) { walk(node[k]); });
    }
    walk(projection && projection.stack_keys);
    max = Math.max(max, ((projection && projection.built_from_events) || []).length);
    (sessionEvents || []).forEach(function (e) { if (e && typeof e.seq === "number") max = Math.max(max, e.seq); });
    (onDisk || []).forEach(function (seq) { if (typeof seq === "number") max = Math.max(max, seq); });
    return max + 1;
  };

  // "<NNNN>_<slug>.json", the same convention docs/spec_library/events/ and
  // data/inbox/feature-identity/README.md both name; NNNN is the event's seq.
  AA.eventFilename = function (seq, slug) {
    return String(seq).padStart(4, "0") + "_" + slug + ".json";
  };

  // The name after a collision: the same slug under the next free number.
  // Storage calls it while the target exists, so a write never overwrites.
  AA.bumpEventFilename = function (filename) {
    var m = /^(\d{4,})(_.*)$/.exec(filename);
    if (!m) throw new Error("not a numbered event filename: " + filename);
    return String(parseInt(m[1], 10) + 1).padStart(4, "0") + m[2];
  };
  // --- editing a feature: the set, held until the tick (handoff editing_a_
  // feature_opens_its_form_where_the_tree_was, 2026-11-23) ----------------------
  //
  // A feature's faces are edited as a set the pane holds and writes once, at
  // the tick. The set is a list of LINES, each one thing a reader can check
  // against the scene: a surface (the face clicked and every segment of the
  // same surface joined to it) or a pattern of holes. A click in the scene
  // puts a surface in or takes it out; nothing here writes.

  //: What a line is. `pattern` carries `holes`, how many holes its faces make.
  AA.EDIT_LINE_KINDS = Object.freeze(["surface", "pattern"]);

  //: The words a line and a suggestion's reason are made of (the pane's; the
  //: form's own controls are the shell's VA.FEATURE_FORM_WORDS).
  AA.EDIT_LINE_WORDS = Object.freeze({
    segments: "{n} segments",
    holes: "{n} holes",
    face: "face {face}",
    faces: "{n} faces",
    ids: "faces {ids}",
    proposal: "suggested · {confidence}",
    sameSurface: "same surface, apart",
    pattern: "like holes on one plane",
    disagree: "bound before",
    adds: "adds {n}",
    drops: "takes out {n}",
    solid: "solid {n}",
    solids: "solids {list}",
    onMesh: "on {mesh}",
    standing: "bound",
  });

  // What a suggested correction changes, in a few words: "adds 2 · takes out 4".
  AA.editChangeWords = function (adds, drops) {
    return [adds ? editWord("adds", { n: adds }) : null, drops ? editWord("drops", { n: drops }) : null]
      .filter(Boolean).join(" · ");
  };

  // The solid or solids a line's faces are on, by number: "solid 2",
  // "solids 2, 17". `solidOf` is the mesh's solid id by face id.
  AA.editSolidWords = function (faces, solidOf) {
    var ids = [];
    (faces || []).forEach(function (f) {
      var s = solidOf ? solidOf[f] : undefined;
      if (s !== undefined && s !== null && ids.indexOf(s) === -1) ids.push(s);
    });
    ids.sort(function (a, b) { return a - b; });
    if (!ids.length) return "";
    return ids.length === 1 ? editWord("solid", { n: ids[0] }) : editWord("solids", { list: ids.join(", ") });
  };

  //: The form's verbs (`edit <verb> ...`, apps/annotate/app.js cmdEdit): take a
  //: suggestion, drop a line, dismiss a proposal, click a face by id, the
  //: tick, and the snapshot a harness reads. The X is `arm off`.
  AA.EDIT_VERBS = Object.freeze(["take", "drop", "dismiss", "click", "ok", "state"]);

  //: The form's history disclosure and the tick's toast.
  AA.EDIT_HISTORY_WORDS = Object.freeze({
    bound: "bound {date} by {who}",
    fromSuggestion: " · a suggestion taken",
    earlier: "{n} earlier",
    toast: "Saved · {n} faces",
  });

  function editWord(key, fields) {
    var text = AA.EDIT_LINE_WORDS[key];
    Object.keys(fields || {}).forEach(function (k) { text = text.split("{" + k + "}").join(String(fields[k])); });
    return text;
  }
  AA.editWord = editWord;

  function ascending(ids) {
    var seen = {};
    return ids.map(Number).filter(function (f) { return seen[f] ? false : (seen[f] = true); })
      .sort(function (a, b) { return a - b; });
  }

  // Every face the lines hold, ascending, each once.
  AA.editFaces = function (lines) {
    var all = [];
    (lines || []).forEach(function (l) { all = all.concat(l.faces); });
    return ascending(all);
  };

  // A line in words: "round · r 6.35 mm · 6 segments", "4 holes · r 2.75 mm",
  // "face 12" while the part's surfaces are not read yet. `classes` is the
  // part's AA.classifyPartFaces, by face id, or null.
  AA.editLineText = function (line, classes) {
    var faces = line.faces || [];
    var cls = classes ? classes[faces[0]] : null;
    var radius = cls && cls.radius > 0 && AA.formatSweepNumber
      ? "r " + AA.formatSweepNumber(cls.radius, "mm") + " mm" : null;
    if (line.kind === AA.EDIT_LINE_KINDS[1]) {
      return [editWord("holes", { n: line.holes })].concat(radius ? [radius] : []).join(" · ");
    }
    var known = cls && cls.surface && cls.surface !== "other" && AA.SURFACE_WORDS;
    if (!known) return faces.length === 1 ? editWord("face", { face: faces[0] }) : editWord("faces", { n: faces.length });
    var words = [AA.SURFACE_WORDS[cls.surface]];
    if (radius) words.push(radius);
    if (faces.length > 1) words.push(editWord("segments", { n: faces.length }));
    return words.join(" · ");
  };

  // The face ids a line holds, for the hover that shows them on demand.
  AA.editLineIds = function (line) {
    return editWord("ids", { ids: (line.faces || []).join(", ") });
  };

  // A click on a surface (`faces`: the face clicked and its joined segments):
  // a surface the set holds any of comes out -- out of its pattern, if it is
  // one hole of one -- and any other goes in as a line of its own. Returns
  // the new lines; the old are left as they were.
  AA.editToggle = function (lines, faces) {
    var hit = {};
    (faces || []).forEach(function (f) { hit[Number(f)] = true; });
    var touched = false;
    var out = [];
    (lines || []).forEach(function (line) {
      var keep = line.faces.filter(function (f) { return !hit[f]; });
      if (keep.length === line.faces.length) { out.push(line); return; }
      touched = true;
      if (!keep.length) return;
      if (line.kind === AA.EDIT_LINE_KINDS[1] && line.holes > 2) {
        out.push({ kind: line.kind, faces: keep, holes: line.holes - 1 });
      } else {
        out.push({ kind: AA.EDIT_LINE_KINDS[0], faces: keep });
      }
    });
    if (!touched) out.push({ kind: AA.EDIT_LINE_KINDS[0], faces: ascending(faces || []) });
    return out;
  };

  // A suggestion taken: its faces the set does not hold yet, as one line
  // (`holes` > 1 makes it a pattern). Nothing new, nothing changes.
  AA.editAdd = function (lines, faces, holes) {
    var held = {};
    AA.editFaces(lines).forEach(function (f) { held[f] = true; });
    var fresh = ascending(faces || []).filter(function (f) { return !held[f]; });
    if (!fresh.length) return (lines || []).slice();
    var line = holes > 1 ? { kind: AA.EDIT_LINE_KINDS[1], faces: fresh, holes: holes }
      : { kind: AA.EDIT_LINE_KINDS[0], faces: fresh };
    return (lines || []).concat([line]);
  };

  // The faces a feature holds now, as lines: each face with the faces of its
  // surface joined to it (`siblingsOf(id)` -> AA.surfaceSiblings' answer, or
  // null while the part is not read), and surfaces that are holes of one
  // pattern as one pattern line.
  AA.editLinesOf = function (faceIds, siblingsOf) {
    var held = ascending(faceIds || []);
    var isHeld = {};
    held.forEach(function (f) { isHeld[f] = true; });
    var placed = {};
    var groups = [];
    held.forEach(function (f) {
      if (placed[f]) return;
      var sib = siblingsOf ? siblingsOf(f) : null;
      var faces = [f].concat(((sib && sib.swept) || []).filter(function (g) { return isHeld[g] && !placed[g]; }));
      faces.forEach(function (g) { placed[g] = true; });
      groups.push({ faces: ascending(faces), pattern: (sib && sib.pattern) || [] });
    });
    var lines = [];
    var used = {};
    groups.forEach(function (g, i) {
      if (used[i]) return;
      used[i] = true;
      var inPattern = {};
      g.pattern.forEach(function (f) { inPattern[f] = true; });
      var members = [g];
      groups.forEach(function (h, j) {
        if (used[j] || !g.pattern.length) return;
        if (h.faces.every(function (f) { return inPattern[f]; })) { used[j] = true; members.push(h); }
      });
      var faces = [];
      members.forEach(function (m) { faces = faces.concat(m.faces); });
      lines.push(members.length > 1 ? { kind: AA.EDIT_LINE_KINDS[1], faces: ascending(faces), holes: members.length }
        : { kind: AA.EDIT_LINE_KINDS[0], faces: g.faces });
    });
    return lines;
  };

  // Faces on another mesh of the part, found on the mesh the page draws
  // (2026-12-10): each face's twin is the drawn face with its fingerprint
  // (`matches`, VA.faceMatches -- the restating rule's area and centroid),
  // the one with its own id where that matches, else the lowest id; a drawn
  // face twins one face only. `dicts` are event face dicts, `records` the
  // drawn mesh's manifest faces by id. {faces: [drawn id], twins: {drawn id:
  // dict}, paired: every dict has a twin}.
  AA.twinFaces = function (dicts, records, matches) {
    var faces = [];
    var twins = {};
    var paired = (dicts || []).length > 0;
    (dicts || []).forEach(function (d) {
      var found = null;
      var own = records ? records[d.face_id] : null;
      if (own && !twins[d.face_id] && matches(own, d)) found = Number(d.face_id);
      for (var i = 0; found === null && records && i < records.length; i++) {
        if (records[i] && !twins[i] && matches(records[i], d)) found = i;
      }
      if (found === null) { paired = false; return; }
      twins[found] = d;
      faces.push(found);
    });
    return { faces: ascending(faces), twins: twins, paired: paired };
  };

  // A face as Python's GeometryKey.token spells it, "<sha256>:<face id>" --
  // the keys of an accept's `twins`.
  function faceToken(g) { return g.sourceStepSha256 + ":" + g.faceId; }
  function dictToken(d) { return d.source_step_sha256 + ":" + d.face_id; }

  // The set's twins a proposal is held through: {proposed face token: the
  // set's face token} for each face of `p` the set holds only by its twin
  // (`twins`, {face token on another mesh: set face token}); null when a
  // face is held neither way.
  function heldThrough(p, have, twins) {
    var out = {};
    var named = eventFaceDicts(p);
    var held = named.length > 0 && named.every(function (d) {
      var t = dictToken(d);
      if (have[t]) return true;
      var twin = twins ? twins[t] : null;
      if (!twin || !have[twin]) return false;
      out[t] = twin;
      return true;
    });
    return held ? out : null;
  }

  // Which mesh a set holding twins is written on, and the pairs it was
  // matched through (2026-12-11, handoff an_accepted_twin_stays_on_the_
  // design_mesh). `faces` are the set's ids on the drawn mesh `sha256`,
  // `twins` the edit's {sha256: the other mesh, map: {drawn id: face dict}},
  // `home` the mesh the feature's human bindings stand on (or null). A set
  // every face of which twins is written as the faces it twins -- an event
  // is on one mesh -- unless the feature is bound on the drawn mesh: then it
  // stays there (the 2026-10-01 ruling: a pitch link is the design part).
  // {onTwins, twins: {face token answered through: the set's face token}, or
  // null} -- the planner's `twins` (AA.planEditCommit).
  AA.twinPlan = function (sha256, faces, twins, home) {
    var map = twins ? twins.map : null;
    var onTwins = !!map && faces.length > 0 && home !== sha256 && faces.every(function (f) { return map[f]; });
    var pairs = {};
    if (map) {
      faces.forEach(function (f) {
        if (!map[f]) return;
        var drawn = sha256 + ":" + f;
        var other = dictToken(map[f]);
        if (onTwins) pairs[drawn] = other; else pairs[other] = drawn;
      });
    }
    return { onTwins: onTwins, twins: Object.keys(pairs).length ? pairs : null };
  };

  // The open proposals a set answers: each not dismissed whose every face
  // the set holds -- or, since 2026-12-11, holds by its twin on the mesh the
  // set is on (`twins`, as heldThrough reads it) -- surest first, each once.
  AA.editAnswers = function (proposals, faces, dismissed, twins) {
    var have = {};
    (faces || []).forEach(function (g) { have[faceToken(g)] = true; });
    var no = dismissed || [];
    return AA.surestFirst(AA.distinctEvents(proposals || [])).filter(function (p) {
      return no.indexOf(p.event_id) === -1 && heldThrough(p, have, twins) !== null;
    });
  };

  // The proposals a tick answers (2026-12-09): AA.editAnswers, except that
  // on a feature a human bound (`corrects`) a set he has not changed (`same`)
  // answers only a proposal naming exactly that set -- a correction it merely
  // holds is not accepted by a press that changes nothing -- and never one
  // in `skip` (the agent's restatement the feature stands on).
  AA.tickAnswers = function (proposals, faces, dismissed, same, corrects, skip, twins) {
    var n = (faces || []).length;
    return AA.editAnswers(proposals, faces, dismissed, twins).filter(function (p) {
      if ((skip || []).indexOf(p.event_id) !== -1) return false;
      return !(same && corrects) || eventFaceDicts(p).length === n;
    });
  };

  // THE TICK, planned once: what one press of the form's tick writes, in the
  // order to write it. `a` is {featureKey, standing (the feature's bindings),
  // proposals (its open ones), dismissed (proposal ids the reader turned
  // down), faces (the set, as geometry fields), fields {eventId, seq,
  // createdAt, recordedBy}}, `unshown`/`untouched` (below), and `twins`
  // ({face token on another mesh: the set's face token it twins}, or none):
  // a proposal there whose every face the set holds by its twin is answered,
  // and the accept names the pairs (2026-12-11 -- a correction on blade 1's
  // instrumented link, accepted on the design link, keeps the feature there).
  //
  //   - each dismissed proposal: a `rejected` naming it;
  //   - a set holding faces: ONE event holding the whole set, superseding
  //     every feature-keyed binding standing (AA.buildFeatureSetEvent, the
  //     writer Keep and Remove used) and ratifying the surest open proposal
  //     the set answers; a proposal is ratified by one event only, so each
  //     further one the set answers (the same face proposed on a sibling
  //     edge) is one more event with the same set, superseding the one before;
  //   - an empty set over a bound feature: the let-go (AA.buildLetGoEvent);
  //   - a set equal to what is bound, answering nothing and dismissing
  //     nothing: no events at all.
  //
  // A feature standing on the surfaces a human bound, on another mesh (the
  // fold's `restating`: the agent's proposal and the human's binding both in
  // `standing`), holds the agent's faces: that set unchanged writes nothing
  // -- the surface was already checked -- and emptied, it turns the agent's
  // proposal down beside the let-go.
  AA.planEditCommit = function (a) {
    var f = a.fields;
    var standing = AA.distinctEvents(AA.humanBindings(a.standing));
    var unchecked = AA.uncheckedBindings(a.standing);
    var restated = standing.length > 0 && unchecked.length > 0;
    var faces = a.faces || [];
    // Unchanged: the set is the one a list of events holds. A restated
    // feature is one surface on two meshes, so the set is unchanged when it
    // is either -- his on the mesh the page draws, the agent's on its own.
    var holds = function (list) {
      var held = {};
      list.forEach(function (b) { eventFaceDicts(b).forEach(function (d) { held[dictToken(d)] = true; }); });
      return faces.length === Object.keys(held).length && faces.every(function (g) { return held[faceToken(g)]; });
    };
    var same = holds(standing) || (restated && holds(unchecked));
    var open = AA.distinctEvents(a.proposals || []);
    var dismissed = open.filter(function (p) { return (a.dismissed || []).indexOf(p.event_id) !== -1; });
    var answers = AA.tickAnswers(open, faces, a.dismissed, same, standing.length > 0,
      restated && same ? unchecked.map(function (u) { return u.event_id; }) : null, a.twins);
    // An accept held through twins names each pair it was matched through
    // (Python's `twins`, which the ratification check verifies).
    var have = {};
    faces.forEach(function (g) { have[faceToken(g)] = true; });
    var accepting = function (event, p) {
      event.ratifies = p.event_id;
      var pairs = heldThrough(p, have, a.twins);
      if (pairs && Object.keys(pairs).length) event.twins = pairs;
      return event;
    };
    var out = [];
    var seq = f.seq;
    var at = function (id) {
      return { eventId: id, seq: seq++, createdAt: f.createdAt, recordedBy: f.recordedBy };
    };
    dismissed.forEach(function (p, i) { out.push(AA.buildRejectEvent(p, at(f.eventId + "-rejected-" + (i + 1)))); });
    // THE TICK NEVER LETS GO OF WHAT THE FORM DID NOT SHOW (2026-12-10): with
    // faces standing on a mesh the form could not show them on (`unshown`),
    // an empty set is not a let-go -- Unbind is -- and a set the reader left
    // as it opened (`untouched`) changes nothing. Walking the Unchecked run,
    // two features opened empty this way and a press rejected the agent's
    // proposal on each.
    if (a.unshown && (!faces.length || a.untouched)) return out;
    if (same && !answers.length && !(unchecked.length && !faces.length)) return out;
    if (!faces.length) {
      if (standing.length) out.push(AA.buildLetGoEvent(a.featureKey, standing, at(f.eventId)));
      // An emptied set over an agent's surface turns it down: there is no
      // binding of a human's to let go for it.
      unchecked.filter(function (p) {
        return dismissed.every(function (d) { return d.event_id !== p.event_id; });
      }).forEach(function (p, i) {
        out.push(AA.buildRejectEvent(p, at(f.eventId + "-rejected-" + (dismissed.length + i + 1))));
      });
      return out;
    }
    var fields = at(f.eventId);
    fields.featureKey = a.featureKey;
    fields.geometryKeys = faces;
    var first = AA.buildFeatureSetEvent(standing, fields);
    if (answers.length) accepting(first, answers[0]);
    out.push(first);
    // Each further answer is a correction of the event before it, so the note,
    // modifier, owner and regime the binding recorded stand on the last one.
    answers.slice(1).forEach(function (p, i) {
      var more = at(f.eventId + "-ratifies-" + (i + 2));
      more.featureKey = a.featureKey;
      more.geometryKeys = faces;
      more.ratifies = p.event_id;
      out.push(accepting(AA.buildCorrectionEvent(out[out.length - 1], more), p));
    });
    return out;
  };
})(window.AnnotateApp = window.AnnotateApp || {}, window.TolstackVocab.annotate);
