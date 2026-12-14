// One record per element (handoff a_preview_pane_replaces_the_hover_popups_
// and_one_record_backs_every_mark, 2026-10-30).
//
// Jeff, 2026-10-29: "The point of the leader lines is that they're tracing the
// same data from 3d to 2d to grid view, which means all of them should present
// the same additional data when hovered or clicked."
//
// Every mark on every tier -- a 3D anchor, a DAG dot or bar, a grid row --
// resolves to ONE record by ONE key, the same `<kind>|<id>` pair the pane's
// shared hover state already addresses everything by (`node|<id>`,
// `edge|<id>`). The Preview renders the record; a mark's accessible name and
// its one-line hover label are the record's title. Nothing on any tier
// composes its own copy of these facts any more.
//
// What the three tiers used to compose independently, and the drift that
// shipped because of it (the lesson has the full list):
//   - the DAG bar's hover card (VA.edgeCard) offered the annotator for an
//     untraced edge by `needsAnnotation(confidence)`, the preview pane by
//     `needsAnnotation(confidence, edge)` -- so a structural edge with no
//     value offered 3D on click and not on hover;
//   - the dot's hover card (VA.nodeCard) showed each side's thumbnail, the
//     preview pane none, so a node clicked showed less than the same node
//     hovered;
//   - the grid's citation chip opened a third composition (VA.citationCard)
//     of a citation the preview pane printed its own way.
//
// Built HERE, at page time, out of what the projections already carry -- the
// topology, the crop index, the active study's result -- and never at
// projection time: the contribution is a function of which study the reader
// has open, and the crop index is its own projection, so a projection-time
// record would be one copy per (element x study) and a second crop index.
// Nothing is computed: every number is a projected value, carried as-is.
//
// The 3D binding a scene holds (which face a node is bound to) is NOT in any
// viewer projection; the record's `binding` says what the page can know --
// whether a binding is still wanted and whether the part has a model to bind
// on. ISSUE_20261030_the_element_record_carries_no_bound_face.md owns the rest.
(function (VA) {
  "use strict";

  // The two kinds a record is keyed by. A pane hover key of any other kind
  // (`study|<id>`, a study group's field) has no record and previews nothing.
  VA.ELEMENT_RECORD_KINDS = Object.freeze(["node", "edge"]);

  VA.elementKey = function (kind, id) { return kind + "|" + id; };

  // {kind, id} out of a key, or null for a key that is not an element's.
  VA.parseElementKey = function (key) {
    if (typeof key !== "string") return null;
    var bar = key.indexOf("|");
    if (bar === -1) return null;
    var kind = key.slice(0, bar);
    if (VA.ELEMENT_RECORD_KINDS.indexOf(kind) === -1) return null;
    return { kind: kind, id: key.slice(bar + 1) };
  };

  function sourceText(valueSource) {
    var source = VA.VALUE_SOURCES[valueSource];
    return source ? source.crop : VA.valueSourceText(valueSource);
  }

  function confidenceLabel(confidence) {
    if (confidence === null || confidence === undefined) return "no value";
    return VA.CONFIDENCE_LABEL[confidence] || confidence;
  }

  function partBlock(topoProj, partId) {
    if (!partId) return null;
    var index = VA.topologyIndex(topoProj);
    var part = index.parts[partId] || { id: partId };
    var label = VA.componentLabel(part);
    // Where a part with no drawing of its own gets its dimensions, and whether
    // that makes it a STANDARD part: every document its rows cite is a
    // standard sheet (VA.partReferences). A part with a drawing has that
    // drawing for a reference and needs no list.
    var references = part.drawing ? [] : VA.partReferences(topoProj, partId);
    return {
      id: part.id,
      label: label,
      drawing: VA.componentDrawingText(label, part.drawing || null, part.revision || null),
      references: references,
      standardPart: references.length > 0 && references.every(function (reference) {
        return reference.kinds.length > 0 && reference.kinds.every(function (kind) {
          return kind === VA.SPEC_CITATION_KIND;
        });
      }),
      note: part.note || null,
      // A part has no picture (handoff a_feature_shows_its_own_citation_or_
      // none, 2026-12-10). It carried `thumb`, the first resolved crop of one
      // of its rows, and every node of the part showed it: the pilot bore,
      // which cites nothing, showed the end-stop length's callout, and Jeff
      // read it as the bore's evidence. A part's drawing is its name's link
      // (`runs`); a picture is only ever the selected thing's own citation.
      meshed: VA.partHasMesh(topoProj, part.id),
      runs: drawingRuns(part),
    };
  }

  // The part's drawing in drawing-checker (handoff a_part_links_to_its_
  // drawing_before_it_has_a_tolerance): the projection's runs of the part's
  // own drawing (`drawing_runs`: its number, or the bare base of a drawing
  // that details several dash numbers), else of a different dash number of it
  // (`other_dash_runs`, which the projection fills only when the first is
  // empty), newest first. The newest is the link, the rest are the older
  // ones. null when there is neither -- absent is absent. `number` is the
  // part's own number as its label opens with it (VA.partColumns), so the
  // renderer links that text and no other.
  function drawingRuns(part) {
    var own = part.drawing_runs || [];
    var runs = own.length ? own : (part.other_dash_runs || []);
    var columns = VA.partColumns(part);
    return {
      number: part.drawing ? columns.number : null,
      name: columns.description,
      own: own.length > 0,
      newest: runs.length ? runs[0] : null,
      older: runs.slice(1),
    };
  }

  // A part's block, the one every record that names the part carries: a
  // node's side, an edge's part. Public so a surface that lists parts can ask
  // for the same block the records hold rather than composing its own.
  VA.elementPart = function (topoProj, partId) {
    return partBlock(topoProj, partId);
  };

  // The active study's reading of an edge: a chain study's contribution (the
  // ordinal, the signed scaled band) or a kinematic study's contributor row
  // (the sign, coefficient and magnitude at each stop, and the band).
  function contributionOf(edgeId, opts) {
    var hit = opts.chain && opts.chain[edgeId];
    if (hit) {
      return { kind: "chain", ordinal: hit.ordinal, contribution: hit.contribution,
               override: (opts.study && opts.study.transforms &&
                          opts.study.transforms[edgeId]) || null };
    }
    var row = opts.kinematicRows && opts.kinematicRows[edgeId];
    if (row) {
      return {
        kind: "kinematic",
        band: row.band,
        stops: (opts.kinematicStops || []).map(function (stop, s) {
          var cell = row.cells[s];
          return { label: stop.label, sign: cell ? cell.sign : null,
                   coefficient: cell ? cell.coefficient : null,
                   magnitude: cell ? cell.magnitude : null };
        }),
      };
    }
    return null;
  }

  function edgeRecord(topoProj, id, opts) {
    var index = VA.topologyIndex(topoProj);
    var edge = index.edges[id];
    if (!edge) return null;
    var part = partBlock(topoProj, edge.part);
    var dimension = edge.dimension || null;
    var sourceRef = (dimension && dimension.source_ref) || null;
    var record = {
      key: VA.elementKey("edge", id),
      kind: "edge",
      id: id,
      title: edge.name,
      elementKind: edge.kind,
      // The kind of joint a gap edge is (INTERFACE_KINDS), or null.
      jointKind: edge.interface || null,
      confidence: edge.confidence,
      confidenceLabel: confidenceLabel(edge.confidence),
      valueSource: edge.value_source,
      // What an open edge waits on, in its author's words, or null.
      open: edge.open || null,
      // The rate per length an edge carries in place of a band, or null.
      rate: edge.rate || null,
      zeroWidth: !!edge.zero_width,
      part: part,
      from: { id: edge.from, label: VA.nodeLabel(topoProj, edge.from) },
      to: { id: edge.to, label: VA.nodeLabel(topoProj, edge.to) },
      values: dimension ? {
        nominal: dimension.nominal, min: dimension.min, max: dimension.max,
        plusMinus: dimension.plus_minus === undefined ? null : dimension.plus_minus,
        role: dimension.role || null, hardware: dimension.hardware_ref || null,
      } : null,
      transform: edge.transform,
      // Where the drawing of a dimension with no value stands (the
      // projection's `drawing_status`, VA.DRAWING_STATUSES), or null.
      drawingStatus: edge.drawing_status || null,
      note: edge.note || null,
      // `dimension` without a `source_ref` is the loud case: a number that
      // cites nothing at all.
      citation: sourceRef,
      uncited: !!(dimension && !sourceRef),
      crop: null,
      noCropReason: null,
      binding: {
        // A binding pins down which feature this is; it is wanted where the
        // number has nothing readable behind it, or there is no number at all
        // (VA.needsAnnotation, with the edge -- the one rule, both tiers).
        wanted: VA.needsAnnotation(edge.confidence, edge),
        meshed: !!(part && part.meshed),
        params: null,
      },
      contribution: contributionOf(id, opts),
      bandEdge: null,
      // A drawing's value and a 3D binding on one dimension: the drawing's
      // number stands, and the binding only names which feature this is
      // (docs/ANNOTATION_SURFACE.md, the precedence guard). Read off a
      // `drawing` citation a reader can rely on -- an untraced one backs no
      // number -- and a standing binding at either end (VA.boundEdgeIds).
      drawingWins: !!(sourceRef && sourceRef.kind === "drawing" &&
        VA.UNVERIFIED_CONFIDENCES.indexOf(edge.confidence) === -1 && opts.boundEdges[id]),
    };
    if (edge.crop_key) {
      record.crop = { key: edge.crop_key, entry: VA.cropForKey(opts.crops, edge.crop_key) };
    } else {
      record.noCropReason = sourceText(edge.value_source);
    }
    if (record.binding.wanted && record.binding.meshed) {
      record.binding.params = {
        topologyId: topoProj.id, edgeId: id,
        studyId: (opts.study && opts.study.id) || undefined,
        part: edge.part,
      };
    }
    var bandEdgeId = opts.bandEdges && opts.bandEdges[id];
    var bandEdge = bandEdgeId ? index.edges[bandEdgeId] : null;
    if (bandEdge) record.bandEdge = { id: bandEdge.id, title: bandEdge.name };
    return record;
  }

  // What a feature with no picture of its own stands on instead, in the
  // order the Preview lists them (handoff a_feature_shows_its_own_citation_
  // or_none, 2026-12-10). `fit`: a gap edge on it whose two ends both carry a
  // cited size. `contact`: any other gap edge on it, or the two parts that
  // meet at a mating surface. `mesh`: a part side whose feature is bound in
  // 3D -- a measurement of a mesh, never a value. `nothing`: none of those.
  VA.STANDS_ON_KINDS = Object.freeze(["fit", "contact", "mesh", "nothing"]);

  // The part side a cited size belongs to: the one part whose drawing or own
  // rows' documents name the citation's document. null when no side, or more
  // than one, does -- a label is never guessed.
  function citationOwner(sides, sourceRef) {
    var document = sourceRef && sourceRef.document ? String(sourceRef.document) : null;
    if (!document) return null;
    var owners = sides.filter(function (side) {
      if (!side || !side.id) return false;
      var drawing = side.runs && side.runs.number;
      if (drawing && document.indexOf(drawing) === 0) return true;
      return (side.references || []).some(function (r) { return r.document === document; });
    });
    return owners.length === 1 ? { id: owners[0].id, label: owners[0].label } : null;
  }

  function standsOn(topoProj, node, sides, opts) {
    var index = VA.topologyIndex(topoProj);
    var out = [];
    var sized = function (nodeId) {
      var other = index.nodes[nodeId];
      return !!(other && other.size && other.size.source_ref);
    };
    (topoProj.edges || []).forEach(function (edge) {
      if (edge.kind !== "gap" || (edge.from !== node.id && edge.to !== node.id)) return;
      out.push({
        kind: sized(edge.from) && sized(edge.to) ? VA.STANDS_ON_KINDS[0] : VA.STANDS_ON_KINDS[1],
        edge: { id: edge.id, title: edge.name },
      });
    });
    var parts = sides.filter(function (side) { return side && side.id; });
    if (node.kind === "mating_surface" && parts.length === 2) {
      out.push({ kind: VA.STANDS_ON_KINDS[1], parts: parts.map(function (side) {
        return { id: side.id, label: side.label };
      }) });
    }
    parts.forEach(function (side) {
      var feature = opts.identity && VA.featureRecordOf ? VA.featureRecordOf(opts.identity,
        { topology_id: topoProj.id, part: side.id, node: node.id }) : null;
      if (feature && feature.state === VA.FEATURE_STATES[0]) {
        out.push({ kind: VA.STANDS_ON_KINDS[2], part: { id: side.id, label: side.label },
                   params: side.meshed ? { topologyId: topoProj.id, part: side.id } : null });
      }
    });
    if (!out.length) out.push({ kind: VA.STANDS_ON_KINDS[3] });
    return out;
  }

  function nodeRecord(topoProj, id, opts) {
    var node = VA.topologyIndex(topoProj).nodes[id];
    if (!node) return null;
    var adjacent = VA.nodeAdjacentParts(topoProj)[id] || [];
    var sides = adjacent.map(function (partId) {
      if (partId === null) {
        return { id: null, label: VA.CLEARANCE_SIDE_LABEL, drawing: null,
                 references: [], standardPart: false, note: null,
                 meshed: false, runs: null };
      }
      return partBlock(topoProj, partId);
    });
    var size = node.size || null;
    var sizeRef = (size && size.source_ref) || null;
    // The feature's OWN picture: its size's crop (`size_crop_key`, into
    // crops.json's `by_topology_node`), and nothing else. A feature with no
    // cited size shows no drawing at all and says what it stands on.
    var crop = node.size_crop_key
      ? { key: node.size_crop_key, entry: VA.cropForKey(opts.crops, node.size_crop_key) }
      : null;
    return {
      key: VA.elementKey("node", id),
      kind: "node",
      id: id,
      title: node.name,
      elementKind: node.kind,
      // The kind of joint a node two parts share is: its stated interface
      // word, else a seat (`contact`, the model view's word); null on a node
      // of one part, which joins nothing.
      jointKind: (node.parts || []).length === 2 ? (node.interface || "contact") : null,
      degree: node.degree,
      branch: !!node.branch,
      note: node.note || null,
      citation: node.source_ref || null,
      confidence: node.confidence || null,
      // One predicate, shared with the leaders: internal means every adjacent
      // edge carries one part, the degree-1 chain end included.
      internal: !!VA.internalNodes(topoProj)[id],
      // The sides DERIVED from the edges actually incident on the node
      // (VA.nodeAdjacentParts) -- what the leader rule reads and what the
      // picture is drawn from -- never the document's own `parts` list. A
      // clearance is a side and is named.
      sides: sides,
      // The feature's own size (docs/DAG_TOPOLOGY.md, "A node's own size"),
      // its values as projected, or null; `sizeGap` the reason none is cited.
      size: size ? { name: size.name || null, nominal: size.nominal,
                     min: size.min, max: size.max } : null,
      sizeCitation: sizeRef,
      sizeGap: node.size_gap || null,
      crop: crop,
      // On a node two parts share, which part the size's citation is of
      // (each side's own citation, labelled, or none).
      cropOwner: crop && sides.filter(function (s) { return s.id; }).length > 1
        ? citationOwner(sides, sizeRef) : null,
      standsOn: crop || sizeRef ? [] : standsOn(topoProj, node, sides, opts),
      binding: {
        wanted: !node.source_ref,
        meshed: adjacent.some(function (partId) {
          return partId !== null && VA.partHasMesh(topoProj, partId);
        }),
        params: null,
      },
      contribution: null,
    };
  }

  // The options every record of one page state shares, derived once.
  function recordOptions(opts) {
    opts = opts || {};
    var out = {
      crops: opts.crops || null,
      study: opts.study || null,
      chain: VA.chainIndex(opts.study || null),
      bandEdges: opts.bandEdges || null,
      kinematicRows: null,
      kinematicStops: null,
      // {edgeId: true} where a binding stands, from the page's identity fold.
      boundEdges: VA.boundEdgeIds(opts.identity || null, opts.topoProj || null),
      // The feature fold, for whether a node's feature is bound in 3D.
      identity: opts.identity || null,
    };
    if (opts.kinematicStudy && opts.topoProj && VA.kinematicTable) {
      var table = VA.kinematicTable(opts.kinematicStudy, opts.topoProj, opts.decimals);
      out.kinematicRows = {};
      out.kinematicStops = table.stops;
      table.rows.forEach(function (row) { out.kinematicRows[row.edge] = row; });
      table.groups.forEach(function (group) {
        (group.children || []).forEach(function (row) {
          if (!out.kinematicRows[row.edge]) out.kinematicRows[row.edge] = row;
        });
      });
    }
    return out;
  }

  // The one record for `key` on this page state, or null for a key that names
  // no element (a study group's hover, a dangling id). `opts`:
  //   crops           the crop index (crops.json)
  //   study           the active chain study, for its contribution
  //   kinematicStudy  the active kinematic study, for its contributor row
  //   decimals        that study's display precision
  //   bandEdges       {edgeId: edgeId} a kinematic contributor's borrowed band
  //   identity        the page's feature-identity fold, for `drawingWins`
  VA.elementRecord = function (topoProj, key, opts) {
    var parsed = VA.parseElementKey(key);
    if (!topoProj || !parsed) return null;
    var o = recordOptions(Object.assign({ topoProj: topoProj }, opts || {}));
    return parsed.kind === "node"
      ? nodeRecord(topoProj, parsed.id, o)
      : edgeRecord(topoProj, parsed.id, o);
  };

  // Every element's record, keyed, built once per page state. Memoised on the
  // identity of its inputs: hovering re-reads a record and never rebuilds one.
  var memo = null;
  VA.elementRecords = function (topoProj, opts) {
    opts = opts || {};
    if (memo && memo.topoProj === topoProj && memo.crops === (opts.crops || null) &&
        memo.study === (opts.study || null) &&
        memo.kinematicStudy === (opts.kinematicStudy || null) &&
        memo.bandEdges === (opts.bandEdges || null) &&
        memo.identity === (opts.identity || null)) {
      return memo.records;
    }
    var records = {};
    if (topoProj) {
      var o = recordOptions(Object.assign({ topoProj: topoProj }, opts));
      (topoProj.nodes || []).forEach(function (node) {
        records[VA.elementKey("node", node.id)] = nodeRecord(topoProj, node.id, o);
      });
      (topoProj.edges || []).forEach(function (edge) {
        records[VA.elementKey("edge", edge.id)] = edgeRecord(topoProj, edge.id, o);
      });
    }
    memo = { topoProj: topoProj, crops: opts.crops || null, study: opts.study || null,
             kinematicStudy: opts.kinematicStudy || null,
             bandEdges: opts.bandEdges || null, identity: opts.identity || null,
             records: records };
    return records;
  };
})(window.ViewerApp = window.ViewerApp || {});
