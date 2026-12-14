# tolstack — architecture

Tolerance-stack authoring + review, and the spec/datasheet inbox. For the
platform-wide design and the data contracts this repo builds on, see forge's
`DESIGN.md` and `CONVENTIONS.md`. This repo follows the forge standard repo
layout: data in `data/`, code at the top level, projections rebuilt from the
event log.

Founded 2026-08-03 by handoff `tolstack_founding`, importing the
`tolerance_stack_slice1` material from drawing-checker (`PROVENANCE.md`).

## Package layout

```
tolerance_stack/
  __init__.py       re-exports the public names
  __main__.py       `python -m tolerance_stack` -- rebuild the spec projection
  stack.py          the stack shapes + the fold. stdlib only.
  spec_library.py   the parse-event shapes + the library fold. stdlib only.
  thermal.py        the thermal-fit archetype: materials + the check generator.
                    stdlib only. Added 2026-08-05. What arithmetic it may hold is
                    bounded by "Where computation may live", below.
  topology.py       the tolerance-topology archetype: interfaces as nodes,
                    dimensions and gaps as edges, human-lassoed studies summed
                    through fold(). stdlib only. Added 2026-08-31. Explicitly not
                    a solver -- see docs/DAG_TOPOLOGY.md and the section below.
  spec_crop_regions.py declared crop regions for spec-pile documents: which rect
                    on which sheet a citation is about, and the rules that match
                    a citation to a region. stdlib only. Added 2026-09-14.
                    Declared configuration, never a search of the page -- see the
                    section below.
  feature_identity.py the feature-identity event stream: binds a stack element
                    or topology edge to a mesh face, per-part attribution,
                    owner-not-in-set, and the staleness re-check. stdlib only.
                    Added 2026-09-06. Binding is identity, not a value source --
                    see the section below and docs/DAG_TOPOLOGY.md.
  feature_geometry.py what shape a tessellated STEP face is: the mesh reader, the
                    plane / cylinder / sphere least-squares fits, and the
                    surface-class vocabulary apps/annotate/face_geometry.js is
                    generated from. stdlib only. Added 2026-09-30. Since
                    2026-12-01 also a fit's size: a plane's footprint, a
                    cylinder's axial span, a pattern's centre and hole
                    lengths. It measures a mesh; it is not a value source
                    for a tolerance -- see
                    docs/ANNOTATION_SURFACE.md.
  interface_contact.py which faces of a pair of parts touch, in the assembly frame:
                    flat on flat, pin in bore, ball in its seat -- ranked, with
                    the evidence that paired them. stdlib only. Added
                    2026-10-28. A suggestion, never a binding and never a
                    value -- see docs/ANNOTATION_SURFACE.md, "Contact
                    suggestions".
  kinematic.py      the kinematic study: a published linkage sweep's Jacobian
                    read as cited Term coefficients, a band / sphere / disk zone
                    per contributor, folded through fold() per sweep point
                    and checked at named stops. stdlib only. Added 2026-10-16.
                    Reads a cited artifact; not a solver and not a chain -- see
                    docs/DAG_TOPOLOGY.md.
  model_view.py     the model view: a topology read as the entities a reader
                    navigates by -- bodies > parts > features, dimensions,
                    interfaces (a shared node and a gap edge, listed together)
                    and joints (interfaces grouped by part pair), with
                    membership read off Topology's own methods; and the rule
                    for a part's label. stdlib only. Added 2026-11-10. Pure
                    and valueless: it never folds -- see docs/DAG_TOPOLOGY.md,
                    "The model view".
  feature_dof.py    a feature's freedoms by class (plane, cylinder axis, sphere
                    centre, hole pattern), its frame, the lever arm that carries
                    a deviation to a point or a direction, and the zones a
                    callout or a fit bounds the freedoms to: worst case and the RSS
                    term in closed form, pinned against brute force in
                    tests/test_feature_dof.py. stdlib only. Added 2026-12-01.
                    Reads no file and knows no part number; first order, and
                    it combines no element values -- see its docstring.
  zone_rules.py     the rule table from what an edge says to the zone it is:
                    a callout reader (the field, else the callout text, as
                    statements), a row per callout and fit kind, and the
                    compound joint (seat, pilot, fastener pattern) that says
                    which freedoms a fit holds. Returns a zone sized in its
                    feature's frame, held from what, with its citation -- or a
                    gap and its reason. stdlib only. Added 2026-12-01. Writes
                    no file; a fit's clearance is a fold() of its diameters --
                    see docs/DAG_TOPOLOGY.md, "A callout is a zone".
  body_propagation.py a zone carried to the joints on its body: the sweep's
                    joints and a body's frame map read off the sweep, the
                    body's graph, what the moving end dominates, a compound
                    joint's projection where a part is held from the moved and
                    the still side, and the gradient -- blade pitch per unit of
                    a freedom -- with its lever arms; a link through its length.
                    Composes a cited sensitivity, never solves a mechanism, and
                    adds no contributors together. stdlib only. Added
                    2026-12-01 -- see docs/DAG_TOPOLOGY.md, "A deviation
                    reaches every joint on its body".
  callout_links.py  a model value linked to drawing-checker's parsed callout:
                    the event log under data/inbox/callout-links/ (an agent
                    proposes on the evidence, a sure proposal stands, Jeff's
                    word wins), the readings a callout gives a value through,
                    and the resolution a projection runs before it folds --
                    a linked value takes its callout's value at the newest
                    export, a disagreement keeps the hand reading, a change is
                    listed. stdlib plus feature_identity and stack. Added
                    2026-12-10 -- see docs/SOP_TOLERANCE_STACK.md, element_id.
  model_review.py   the model's hit-list: a line per node and per edge of a
                    model with what a checker reads (value, band, citation,
                    its own crop, the bound surface and whose, the study rows
                    on it) and the snapshot a sign-off vouches for (since
                    2026-12-12 an edge's rate, a node's fit role and an
                    edge's open statement too, where the line carries one;
                    and two marks beside it, a whole-sheet crop and a note
                    calling a held sheet missing); the
                    questions, answers and verdicts; the sign-off event, the
                    fold (a moved snapshot un-signs, a person's wins) and the
                    inbox data/inbox/model-review/ with its served copy.
                    stdlib plus feature_identity and topology. Added
                    2026-12-10.
scripts/
  build_viewer_projection.py   fold() -> data/projections/viewer/results.json
  build_viewer_crops.py        source_ref -> a crop PNG + crops.json (needs PyMuPDF)
  build_topology_projection.py the tolerance-topology archetype's projection:
                               the rail serialisation plus summarize() ->
                               data/projections/viewer/topologies.json. Added
                               2026-08-31; stdlib plus its sibling scripts
                               (projection_provenance, and since
                               topology_projection_emits_study_checks also
                               build_viewer_projection, for its confidence
                               vocabulary, its shared check-rounding rule and,
                               since viewer_study_verdicts_and_gaps, its
                               stack_gaps derivation -- a topology also carries
                               a `gaps` list now). The layout lives here, not
                               in JS, so pytest can pin it. Since 2026-11-12
                               a part also carries its drawing-checker runs
                               (`drawing_runs`, else `other_dash_runs`), read
                               off drawing-checker's runs dir with
                               build_viewer_crops' listing and
                               build_part_names_projection's drawing number.
                               Since 2026-11-19 a structural edge with no
                               value says where its part's drawing stands
                               (`drawing_status`), out of those run lists; a
                               model counts them and lists the drawings read
                               and still uncited.
  projection_provenance.py     which tree built a projection, + the ancestry gate
                               that refuses an older tree's rebuild. Added
                               2026-08-10; stdlib only. Imported by all thirteen
                               projection writers (the three above and
                               `scripts/build_model_review_projection.py`, 2026-12-10,
                               `scripts/build_part_names_projection.py`, 2026-10-20,
                               `scripts/build_feature_frames.py`, 2026-12-01,
                               `scripts/build_feature_sensitivities.py`, 2026-12-01,
                               `tolerance_stack/spec_library.py`, 2026-08-12,
                               `scripts/build_kinematic_projection.py`, 2026-10-16,
                               `tolerance_stack/feature_identity.py`, 2026-09-06,
                               `scripts/fit_bound_features.py`, 2026-09-30,
                               `scripts/build_contact_suggestions.py`, 2026-10-28, and
                               `scripts/export_stack_tabular.py`, 2026-09-04 --
                               for its provenance stamp: that script writes no
                               shared projection and does not call the gate).
  projection_freshness.cjs     the READ side of that stamp (test tooling, not
                               app code): was the projection a tier is about to
                               trust built from the tree it is running against?
                               It puts a named list of questions to git -- the
                               commit is in this tree, the stamp is not `dirty`,
                               the inputs' tracked content still matches, no
                               untracked file sits in an input directory a
                               builder globs -- over an input set derived from
                               the stamp plus the builder's own Python import
                               closure, never a hand-written list. Required by
                               apps/viewer/run_tests.cjs and runnable on its own.
                               Added 2026-09-30; the kinematic projection joined
                               its inputs 2026-10-20 (its gitignored sweep is
                               outside them, as the datasheet pile is for crops).
                               Since 2026-12-02 it also answers for the other
                               projection directories (`--files`, plus the
                               tracked paths a caller pairs with it,
                               `--extra`): the annotate runner asks it, and
                               pytest through `tests/projection_freshness.py`,
                               where a stale answer is a skip naming the stamp.
  sync_export_runs.py          appends the drawing-checker runs a citation's
                               export is missing, from runs.jsonl; ts from the
                               run's run_meta.json, no other byte moves. Added
                               2026-11-22; stdlib only.
  export_stack_tabular.py      a stack or topology study -> a spreadsheet-shaped
                               CSV, straight from the stored JSON and fold() /
                               summarize() -- no second arithmetic path and no
                               DOM scraping. Added 2026-09-04; stdlib only.
  build_kinematic_projection.py the kinematic studies' projection: the
                               envelope over the sweep, the ranked contributor
                               table per stop, per contributor its coefficient
                               across the sweep, a gap row's drawings, the stop
                               checks, and per topology its published runs ->
                               data/projections/viewer/kinematic/ (moved there
                               2026-10-20, the directory the viewer is served
                               from; apps/viewer/views/kinematic.js reads it),
                               beside an
                               evidence plot per study as hand-written SVG set
                               in the viewer's own :root tokens, and the
                               annotator's served read set (annotate.json +
                               sweeps/: what a static mount cannot list, for
                               apps/annotate/storage/http.js; 2026-10-28), and
                               a study composed from the feature layer
                               (sensitivities.json, built before it) beside the
                               first cut (2026-12-04). A sibling of
                               the topology builder rather than a section of
                               the topology projection, because it reads a
                               gitignored sweep. Added 2026-10-16; stdlib plus
                               projection_provenance, build_viewer_projection
                               and body_propagation (its gap words).
  build_part_names_projection.py a part number's everyday name ->
                               data/projections/parts/names.json: drawing-
                               checker's extracted title blocks first, the
                               topologies' own part names second, display text,
                               never a value. Added 2026-10-20; stdlib plus
                               projection_provenance.
  build_feature_identity_projection.py  thin CLI over
                               tolerance_stack.feature_identity.rebuild() ->
                               data/projections/feature-identity/bindings.json.
                               Added 2026-09-06; stdlib only.
  fit_bound_features.py        a bound face as a fitted nominal ->
                               data/projections/feature-geometry/fits.json: the
                               local-frame fit, and the same geometry per
                               assembly occurrence. Where an assembly placement
                               matrix gets applied -- the annotator does not
                               apply any. Added 2026-09-30; stdlib plus
                               feature_geometry, feature_identity and
                               projection_provenance.
  build_feature_frames.py      the end-stop study's features as frames ->
                               data/projections/feature-geometry/frames.json:
                               origin, direction, in-plane directions and size
                               in the assembly frame, from the feature's own
                               fit or from its mate's across a fit, with the
                               reason where it has no frame; and the coverage
                               table of what is left to bind. Added 2026-12-01; stdlib plus
                               feature_geometry, model_view, topology,
                               fit_bound_features, build_topology_projection
                               and projection_provenance.
  build_feature_sensitivities.py the end-stop study's zones, propagated ->
                               data/projections/feature-geometry/sensitivities.json:
                               per edge and stop the gradient on the feature's
                               freedoms, split into translation and tilt with its
                               lever arms, the worst case and the RSS term,
                               or the gap and its reason, and who bound the
                               frame's faces; the first cut's row beside it,
                               folded here from this tree; the body roots and
                               the rigid-motion residuals. Added 2026-12-01; stdlib plus
                               body_propagation, zone_rules, kinematic and
                               projection_provenance.
  build_contact_suggestions.py which faces could be a gap edge's interface ->
                               data/projections/feature-identity/contact_suggestions.json:
                               the ranked face pairs with their evidence and the
                               occurrence pair they were read at, or the reason
                               why there is no candidate. The kinematic builder copies it
                               into the annotator's read set. Added 2026-10-28;
                               stdlib plus interface_contact, topology,
                               feature_geometry, fit_bound_features,
                               build_topology_projection and projection_provenance.
  propose_bindings.py          the agent write path into
                               data/inbox/feature-identity/: a `proposed` event,
                               checked against the key, the mesh, the end's part,
                               the shape rule and the log (rejected, bound,
                               already proposed) first. Never a binding. Added
                               2026-10-28; stdlib plus feature_identity,
                               feature_geometry, topology,
                               build_topology_projection and feature_views.
                               Since 2026-12-09 a row may carry its view,
                               written as a view event naming the proposal.
  propose_callout_links.py     the writer of data/inbox/callout-links/ and of
                               source_ref.element_id/run_id: an agent's
                               proposal per drawing-cited value (graded on the
                               evidence), an agent's look, Jeff's accept, link
                               and reject, and a table; a write ends by
                               syncing the fold into the topology file. Added
                               2026-12-10; stdlib plus callout_links,
                               feature_identity and topology.
  feature_views.py             a feature's view, the Python side of
                               apps/annotate/feature_view.js: the event's
                               format and writer, the latest-wins fold, the
                               inbox data/inbox/feature-views/ (never rewritten) and its
                               served copy under data/projections/viewer/.
                               Added 2026-12-09; stdlib only.
  review_model.py              the agent write path into
                               data/inbox/model-review/: list a model's lines,
                               show a line, sign it off (or the rows of a
                               report, refused whole), checked against the line and the
                               questions first; rewrites the served copy.
                               Added 2026-12-10; stdlib plus model_review.
  build_model_review_projection.py the hit-list ->
                               data/projections/viewer/model-review/checklist.json,
                               stamped, and the served copy of the sign-off
                               inbox beside it, which the viewer's Checklist
                               reads. Added 2026-12-10; stdlib plus model_review
                               and projection_provenance.
  record_spec_crop_region.py   the verb behind docs/spec_library/crop_regions.json:
                               validates a rect against the pile document and the
                               sheet it names, previews it, and appends the entry.
                               Added 2026-09-14; needs PyMuPDF, like the crop
                               builder it feeds.
  js_vocabulary.py             the registry of the vocabularies apps/ renders
                               that Python defines, plus the readers that take
                               them out of their definitions -- an import where
                               there is a constant, an AST walk where the words
                               are literals in a function that mints them. The
                               words themselves are never written here; that
                               would be the defect it exists to end. stdlib
                               only. Added 2026-09-23.
  generate_js_vocabulary.py    renders that registry into
                               apps/viewer/vocab.gen.js, the module apps/ reads
                               its vocabularies out of. `--check` exits
                               non-zero with a diff instead of writing, which
                               is the whole pairing across the language
                               boundary (see
                               tests/test_js_vocabulary_is_generated.py).
                               stdlib only. Added 2026-09-23.
  snapshot_drawing_checker.py  before/after listing of drawing-checker's data/,
                               the evidence for "nothing was written there"
  run_viewer_browser_tests.mjs the browser test tier (test tooling, not app code).
                               Takes a suite filter, which is what affords the
                               mutation tier below a run per declared mutation.
  browser_runner.mjs           what a script that starts a Chrome imports: it
                               re-runs the script under dispatch's machine-wide
                               browser slot unless an ancestor holds it, caps the
                               Chrome it launches, and closes that Chrome however
                               the run ends (a finally, a signal, process.exit).
                               Added 2026-10-21.
  virtual_clock.mjs            a page clock a script can step (Date.now,
                               performance.now, requestAnimationFrame), so a
                               transition is sampled or filmed at fixed steps
                               of page time. Imported by the filmstrip and the browser tier.
                               Added 2026-11-03.
  filmstrip.mjs                screenshots of the viewer across a
                               transition, composited into a PNG with the
                               per-frame probe beside it; takes the browser
                               slot itself. Run by hand, never by a tier.
                               Added 2026-11-03.
  bind_list_pictures.mjs       a BIND list's pictures, taken from the views
                               the app opens: the links of the list opened
                               in the viewer with Snap to the suggested view
                               on, the scene pane screenshotted. Takes the
                               browser slot itself; run by hand, never by a
                               tier. Added 2026-12-09.
  browser_cpu_cap.py           the cap: puts a just-launched Chrome in a job
                               whose CPU rate is held to BROWSER_CORES of the
                               machine. stdlib only (ctypes). Added 2026-10-21.
  run_mutation_witness_tests.mjs the mutation-witness tier (test tooling): applies a
                               declared mutation to a shadow copy of the app and
                               this directory under `tmp/`, runs the tier that
                               owns the guard, and fails if it stays green or
                               reddens somewhere else. Added 2026-09-15.
  witness_budget.mjs           the mutation-witness run's wall-clock budget: the
                               fast-then-python-then-browser order, the cap
                               decision (elapsed plus the tier's running mean
                               per entry), the summary line. Pure -- clock
                               and entry runner are handed in -- so the tests
                               drive it with a fake clock. Imported by the
                               runner above. Added 2026-10-27.
  guard_enumeration.mjs        the enumeration of guards: reads guard
                               declarations out of the JS check sources, joins
                               them to the specs beside them, and derives the
                               file name a spec must be written at -- so "this
                               guard has no witness" is computed rather than
                               noticed. Imported by the runner above, spawned by
                               `tests/test_mutation_witnesses.py`. Holds the
                               pinned per-source guard census. Added 2026-09-23.
  mutation_witnesses/          the mutation specs themselves -- a file per
                               witnessed guard, named for the guard, holding the
                               edits it must redden on. Read by the runner above
                               and, for the anchor check, by
                               `tests/test_mutation_witnesses.py`. Its README is
                               the page an author enrols a guard from. Split out
                               of the shared table on 2026-09-23, which agents
                               in sibling worktrees collided over.
                               Added 2026-09-15.
  rebuild_projections.ps1      runs the topology, results and crops builders --
                               since 2026-11-08 the feature-identity bindings too,
                               and, since 2026-10-20, the kinematic builder, last --
                               from the MAIN checkout in sequence and fails loud,
                               before building anything, if drawing-checker's
                               venv is missing -- a rebuild that skips crops
                               silently is the failure this script exists to
                               prevent. Prints the rebuilt projections'
                               provenance stamps side by side so a caller can
                               see whether they agree. Added 2026-09-08. Since
                               2026-12-12 parameters build a scratch root
                               from any tree: -DataRoot <dir> sends the writes
                               and reports there, -Tree <worktree> runs that
                               tree's scripts with the main checkout's
                               interpreters, -AllowOlderTree is forwarded to the
                               builders that take it; -Skip <step> leaves a
                               projection as copied and prints SKIPPED.
apps/
  viewer/           the static stack/check review surface (see its README);
                    since 2026-10-20 also a kinematic study's own page
                    (views/kinematic.js); since 2026-11-16 the DAG region's
                    map (the rails beside it retired 2026-11-17) -- map.js lays the
                    model out from the model view and the places (authored,
                    or computed per body by the topology builder),
                    views/map.js draws it, map.css styles it
                    (docs/DAG_TOPOLOGY.md, "The map")
  annotate/         the shell's embedded pane; no standalone entry. Select a mesh
                    face, tag it with a stack element's identity (see its
                    README). Added 2026-09-06.
```

That listing is paired with the tree by `tests/test_architecture_inventory.py`:
its row set against the directories it names, `stdlib only` against each module's
imports, `all four projection writers` against the modules that actually import
`projection_provenance`. It also **refuses a quantifier it does not read from the
tree**, which is why no row carries a line count: `stack.py` read *"~330 lines"*
from founding until 2026-08-19, by which point it was 728
(`ISSUE_20260818_architecture_module_inventory_line_count_is_stale`). A figure
here that nothing checks is the defect, not the value it happens to have.

`stack.py` is deliberately the whole stack implementation. Its contents:

| name | what it is |
|---|---|
| `SourceRef` | where a value came from; `confidence`, plus `element_id`/`run_id`: null for a hand reading, or the parsed callout a value is linked to (`callout_links.py`) |
| `StackElement` | one ordered element: `nominal`/`min`/`max` lengths, `lmc`/`mmc` as transcribed, `hardware_ref`, `source_ref` |
| `Term` | an element, a sign (`+1`/`-1`), and a positive `coefficient` (default `1.0`), all validated |
| `Interval` | a fold result: nominal, worst-case min/max, RSS center/half |
| `fold(terms)` | **the only place element values are combined**, outside the exceptions declared in "Where computation may live" |
| `CheckResult` | a check outcome + the `verdict` and `margin` properties -- the word and by how much, both against `criterion` and both computed here |
| `StackDefinition` | elements + paths + checks; `path()`, `check()`, `all_checks()` |
| `load_stack(path)` | read + schema-check a stack-definition JSON |

There is no pipeline and no service. A stack is authored by hand (by an agent
following the SOP) into JSON, and the module makes that JSON *executable* so
tests can pin the numbers. Nothing generates a stack automatically yet — though
since 2026-08-05 one archetype generates its own **checks** from a declared
`thermal_fit` block, which is not the same thing and is discussed below.

The one executable entry point is `python -m tolerance_stack`, which rebuilds
the spec-library projection. A projection needs a rebuild command by the forge
data convention; a stack does not.

It writes into `data/`, which exists only in the main checkout and is shared by
every live worktree, so it takes `--data-root` (name the main checkout's from a
worktree, or the rebuild lands in a directory that is deleted at cleanup). Like
the three viewer builders it stamps the tree it built from and **exits 3 rather
than overwrite** a projection built from a tree this one does not contain;
`--allow-older-tree` overrides that, loudly. See `scripts/projection_provenance.py`.

**The stamp has a reader as well as a writer**, since 2026-09-24. The viewer's
`[real]` tier pairs hand-authored fixtures against whatever projection is on
disk, and a projection built from an older tree makes that pairing agree with
itself — so before it trusts one line of the projection, `apps/viewer/run_tests.cjs`
reads each file's stamp and asks git whether the inputs it names still match the
tree under test. A projection that fails is a **failed check and a skipped tier**,
never a quiet pass; the argument for that posture, and for checking a *borrowed*
projection (`--repo`) against the borrowing worktree rather than softening the
verdict, is written where the check is.

Since 2026-12-11 the stamp also carries the gitignored inputs a **linked value**
is read from, as content hashes (`callout_inputs`, `projection_provenance.callout_inputs`):
the drawing-checker callout-index files that hold a callout the topology files cite
by `element_id` (one file per drawing, so a new export of that drawing moves only
its file) and every file of `data/inbox/callout-links/` (a `READ_INPUTS` row). The
topology, kinematic and crop builders write it; the check re-hashes the same files
(its question 5), so a projection built before a new export or a link event reads
stale by name. Reading cost is one pass over the index's files for the cited ids,
and one hash per cited drawing and per link event. The viewer page itself cannot
hash; its banner reads the stamp's own facts only.

### The thermal-fit archetype (`thermal.py`)

The repo's **second** archetype, added 2026-08-05 by `hub_bearing_thermal_stack`:
isothermal heat soak over a chained diametral interference fit, evaluated at every
corner of (fit condition × temperature). Full statement of inputs, arithmetic and
caveats in `docs/tolerance_stacks/ARCHETYPE_thermal_fit.md`.

| name | what it is |
|---|---|
| `MaterialEntry` | one material + condition, its CTE, a `values_source`-shaped citation, a separate `designation_source`, and a non-empty `gaps` list |
| `load_materials(path)` | read + schema-check `docs/tolerance_stacks/materials.json` (`material_entry/v0`) |
| `thermal_factor(cte, dT)` | `1 + dT * cte * 1e-6` — the archetype's **one** new arithmetic primitive |
| `ThermalFitChain` | one seat: hub bore, sleeve bore + wall, bearing OD, and the stiffness ratio that splits stage 1's interference |
| `ThermalFitSpec` | the whole `thermal_fit` block: shared temperature scenarios plus one or more chains |
| `build_checks(spec, materials)` | chains × 2 stages × N temperatures, as term lists whose coefficients carry the weights |
| `load_thermal_fit_stack(path)` | `load_stack()` + generated checks, returning an ordinary `StackDefinition` |
| `expanded_terms_table(stack)` | every generated term flattened, so the signs and weights can be read on a page |
| `workbook_corner(...)` | a source spreadsheet's **coherent material corner**, for comparison only — the one function in the repo that reads `lmc`/`mmc`, and deliberately not routed through `fold()` |

**Checks are generated, not authored**, and a `thermal_fit` stack file with a
hand-written check is refused. That buys correctness — no coefficient can go stale
in a data file — at the cost of the term lists not existing in the JSON for a
reviewer to read. `tests/debug_report_thermal_fit.py --terms` and the worksheet's
appendix are how that cost is paid back, and it is a compromise rather than a
solution. Noted as such in the archetype doc's registry-input section.

### The topology archetype (`topology.py`)

The repo's **third** archetype, added 2026-08-31 by `dag_topology_format`. Where
the first two ask what a joint stacks up to and what a fit does over temperature,
this one asks where in a mechanism position error comes from — and *which path*
you meant. Nodes are interfaces, edges are structural dimensions (on one part) or
gaps (across a clearance), and a **study** is a human-lassoed chain through one
global topology. Full statement of the model, the formats and the fence in
`docs/DAG_TOPOLOGY.md`.

| name | what it is |
|---|---|
| `Part` / `Node` / `Edge` | the graph. A node lists the parts that meet at it; a structural edge names the part it is a dimension of, and both its nodes must have that part |
| `Dimension` | the value an edge carries — `StackElement` with `role` freed, reusing `SourceRef` verbatim so the citation vocabulary is shared, not forked |
| `Transform` | a constant sensitivity: positive `ratio`, `units_in`/`units_out`, and a `properties` bag nothing reads yet |
| `Topology` | the document; validates every reference and every kind label, reports `branch_nodes()` without resolving them, and carries an optional free-form `joint` block (2026-09-08) mirroring a stack's own |
| `Study` | a `selection` of edge ids, two endpoints, an optional per-study transform override map, an optional `closes`, an optional `checks` list, an optional free-form `configuration` block (2026-09-08) |
| `traverse(topology, study)` | orders the selection into a chain, deriving each edge's sign from its orientation; refuses a fork, a break, or a ring |
| `summarize(topology, study)` | the chain plus one `fold()` over it, refusing to sum contributions in unlike units |
| `check_study(topology, study, check_id)` | one of a study's authored `checks` entries, folded against an external `limit` when the spec has one, or (2026-09-08) against the study's own total directly when it does not |
| `load_topology(path)` / `load_study(path)` | read + schema-check; `load_topology` resolves each `dimension_ref` out of the stack file it names |

**Not a solver, by locked decision.** Parallel load paths in a mechanism are
statically redundant, and which one binds depends on stiffness, preload and
assembly — a mechanics question. A selection that reaches a node with two
unconsumed edges raises `BranchAmbiguity` naming both candidates rather than
picking one. That fence is written into `docs/DAG_TOPOLOGY.md` and pinned by a
test, because the natural-looking next feature here is exactly the one that must
not be built.

**No new arithmetic.** A traversal produces a direction and a transform, and
those are `Term.sign` and `Term.coefficient` — the two fields the thermal
archetype already established. So this archetype adds no place where element
values are combined — it declares no exception of its own, and `fold()` remains
the only one it uses — and it *narrows* the surface for a sign error rather
than widening it: no sign is authored in any topology or study document, they are
read off the graph. `Dimension` is fed to `Term` by duck typing, which
`tests/test_topology.py` makes safe by reading `fold`'s own source for every
element attribute it touches.

The one thing to know before extending it: an edge's transform defaults to the
identity and a *study* declares its sensitivities, because a sensitivity is a
property of the quantity being rolled up rather than of the edge. The single
exception in the tree is the pitch arm's linear↔rotary coupling, where the
conversion is the part's geometry; a test holds the exceptions to that one, so a
second has to re-make the argument.

### The spec library (`spec_library.py`)

| name | what it is |
|---|---|
| `ValueLocation` | the re-findable address of ONE value: sheet, table, row, column, note, figure |
| `SpecValue` | one extracted value + its `at` location and `confidence` |
| `Absence` | a value the document was read for and demonstrably does not contain |
| `Unreadable` | a value the scan will not give up, carrying the crop that was tried |
| `SpecEntry` | everything one event says about one `subject` |
| `ParseEvent` | one immutable read of one document by one parser version |
| `build_library(events)` | **the fold**: latest-per-document, corrections overlaid field by field |
| `IntakeQueue` | which document closes which gap; `status()` is DERIVED from the library |
| `rebuild()` | wipe-and-rebuild `<data-root>/projections/spec_library/library.json`, stamped with the tree that built it and gated on ancestry (`scripts/projection_provenance.py`) |

Reading a standard is an **event, not an edit** — the same disposition culture
the stacks run on, and for the same reason: the two questions this repo asks are
*who read this number, off which sheet* and *what did it say before somebody
changed it*, and an append-only log answers both by construction.

Three outcomes rather than two: a **value**, an **absence** (read for, not
there — names the document that would close it), and an **unreadable** (on the
page, the photocopy will not give it up — an acquisition gap, never a licence to
infer). The SOP's gap discipline consumes those differently. Some absences close
nothing at all: MS9363 does not control thread-start-to-castellation spacing and
neither does any other document, so that absence carries `closed_by: null` and
the queue does not go looking.

Full detail, including the per-document-vs-per-family schema decision and the
render recipe for photocopied standards, is in `docs/spec_library/README.md`.

### Declared crop regions (`spec_crop_regions.py`)

A spec-pile citation names a document and a sheet and nothing finer — the pile is
append-only, so the filename *is* the identity and there is no zone to pin. The
crop for one was therefore the whole sheet, which for a fastener standard is a
photocopy of a table with dozens of rows: technically the cited page, useless as
evidence for the cited row. `docs/spec_library/crop_regions.json` is where a
human says which rect the row is, and `scripts/build_viewer_crops.py` crops that
instead.

The shape follows `docs/topologies/part_mesh_aliases.json` deliberately —
**declared configuration, never fuzzy matching**. A region is recorded by a verb
(`scripts/record_spec_crop_region.py`) that validates the rect against the
document and the sheet it names; each entry carries in words what is inside the
rect, which is its evidence in the same sense a `source_ref` is a value's. A
citation that matches no region keeps the whole-sheet crop it would have had
anyway, and the crop's own note says why no region applied — a missing region is
a gap to record, never a rect to guess.

A sheet may also declare one **page context** (2026-09-15): the wider rect the
crop is actually taken from, inside which the matched region is drawn as a
highlight box rather than being the crop itself. A row band answered "which rect
is the cited row" and then showed only that — "just four numbers with no context
for what they mean", because a row carries neither the column headers nor the
figure the lettered columns refer to. Same recording discipline, same verb
(`--context`), one per `(document, sheet)`: it answers "what does a reader of
this sheet need to see", which has one answer per sheet.

This is placement, **not identity and not a value source**: which bytes a
citation was read from is still `source_ref` and `spec_pile`'s filename rule, and
nothing here can make an untraced value traced.

### The feature-identity stream (`feature_identity.py`)

Added 2026-09-06 by handoff `annotation_surface_mvp`, to close a gap the
endstop baseline measured directly: of 43 ground-truth rows, measurement
blocked 0 and **identity blocked 15** — a dimension's value extracts
losslessly from a drawing, but nothing states which physical feature a stack
element or topology edge *means*. `apps/annotate/` selects a mesh face and
writes one immutable event per binding.

| name | what it is |
|---|---|
| `StackKey` | which stack element or topology edge a binding names — reuses `tolerance_stack.topology`'s and `tolerance_stack.stack`'s own ids, one identity namespace rather than a fork (`docs/DAG_TOPOLOGY.md`) |
| `GeometryKey` | a mesh face: `(source_step_sha256, face_id)` plus the `area_native2`/`centroid_native` fingerprint copied from `data/meshes/<sha>/manifest.json` at binding time |
| `FeatureIdentityEvent` | one binding (`verdict: "bound"`, with a `GeometryKey` and a `direction`), one `owner_not_in_set` finding (no geometry at all), one agent's `proposed` face (never standing), one human's `rejected` answer to a proposal, or one human's `retracted` unbind naming the binding it takes back (`retracts`, since 2026-11-12); an accept is a `bound` event naming the proposal in `ratifies` |
| `OwnerPath` | how a binding's `owner_part` was reached: `direct` or a carried-as-such `hypothesis` |
| `build_projection(events)` | **the fold**: per stack-side key, every `bound` event (many-to-many, decision 4) plus every `owner_not_in_set` event, plus the full history; open proposals in a list of their own that nothing reading `bindings` sees, and rejected ones kept so the face is never proposed again. In `log_order` (`seq`, then `created_at`, then `event_id`), so a seq two events claim folds in the order they were written; a proposal answered twice the same way stands once (`restated`), twice differently is refused; a `retracted` event moves its binding to `retracted`, as a `supersedes` moves one to `superseded`. `rebuild()` prints each resolution. The pages fold the same log in `apps/viewer/identity_fold.js`, paired record for record by `tests/test_identity_fold_is_paired.py` |
| `revalidate(event, new_manifest)` / `revalidate_projection(...)` | the staleness re-check: does a stored `face_id` still match its fingerprint in a replacement mesh's manifest? `"needs_re_confirmation"` on a mismatch, never a silent re-bind and never a drop |
| `rebuild()` | wipe-and-rebuild `<data-root>/projections/feature-identity/bindings.json`, stamped and gated exactly like the spec library's (`scripts/projection_provenance.py`) |
| `write_served_log()` | the served log, `<data-root>/projections/viewer/feature-identity/log.json`: every event in log order and the installed meshes, under the one directory drawing-checker serves, for a page with no folder grant. A copy of inputs, so ungated; the annotator rewrites it after each event it writes (2026-11-12) |

**Binding is identity, not a value source** (the brief's decision 6). Where a
drawing citation already exists for the same stack-side key, the drawing
wins — this stream never supplies a dimension, and `apps/annotate/`'s own copy
says so wherever the two coexist.

**Many-to-many, with direction and composition** (decision 4): one callout
can feed three stack rows in different directions, and one row can sum two
callouts — both observed in endstop rows that *succeeded* — so a `bound`
event's `direction` (`"from"`/`"to"`, `topology.Edge`'s own words) and
optional `composition_note` are per-binding, not per-key.

**Per-part attribution and path provenance** (decision 3): a binding records
`owner_part` when known, `owner_path.kind: "hypothesis"` when it was reached
by a lateral hop through another configuration's assembly rather than the
part set's own BOM (the baseline's hub case) — a hypothesis about identity is
carried as one, never printed like a direct hit.

**No new arithmetic, and none is coming.** `fold()` never reads a
`FeatureIdentityEvent`; `revalidate`'s area/centroid comparison is a fingerprint
match, not a combination of two element values, so it needs no entry on
`DECLARED_COMBINING_EXCEPTIONS` ("Where computation may live", below).

Full detail, the schema, and what `apps/annotate/` does and does not do (no
measurement; parts drawn where the assembly puts them, which produces no
value) in `docs/ANNOTATION_SURFACE.md`.

### Why one `fold()`

A path through the joint ("bore min grip length") and a check over it ("fastener
grip minus that path") are the same object: a list of `{element|path, sign}`.
Modelling them identically means worst-case and RSS are computed in one place,
and **there is exactly one line where a sign can be wrong** — the single most
consequential arithmetic error a stack can contain, and the one an eyeball check
of plausible-looking totals will not catch.

Signs multiply through nesting: a `{"path": p, "sign": -1}` term expands to `p`'s
own terms with every sign flipped, so nesting never changes the arithmetic. The
same holds for coefficients, which multiply through.

### Where computation may live — and the coefficient

The rule that matters is not "no new code does arithmetic". It is **one place
where element values get combined**, plus a short list of exceptions that is
declared rather than described — the list, and why there is one at all, are at
the end of this section. A second combiner is what makes a sign error
undetectable; a per-term *weight* does not, because it is visible in the JSON next
to the sign it scales.

So when the two-stage thermal fit arrived (2026-08-05,
`hub_bearing_thermal_stack`) needing three things `fold()` could not express —
a diametral term worth twice a radial one, an isothermal soak that multiplies a
diameter by `1 + ΔT·α`, and an interference split across two members by a
stiffness ratio `k` — the answer was **not** a second engine. `Term` gained a
positive `coefficient` (default `1.0`), the effective weight is
`sign * coefficient`, and the whole archetype folds through the existing
primitive. Every stack authored before it folds to the same numbers; the seeded
three re-derive against the 260729 workbook with a largest delta of 6.4e-15,
unchanged.

A kinematic study's `study_ref` contributor (a chain study entering another
study's fold) adds **terms, not a combiner**: each of the sub-study's signed
terms becomes one `Term` whose coefficient is the parent's Jacobian entry times
the term's own, and the sub-study's folded interval is never an input.

Two consequences worth knowing:

- **Direction stays in `sign`.** `coefficient` must be `> 0` and a test enforces
  it. A term with a negative coefficient would have two places to be backwards,
  which is the property this design exists to remove.
- **A coefficient scales the RSS half-range linearly**, where duplicating a term
  scales it by √2. That difference is the reason a sleeve's two walls are
  `coefficient: 2` on one element rather than the element listed twice: the two
  walls are *one turned dimension*, perfectly correlated, and listing it twice
  understates the half-range by 29%.

`thermal.py` computes **weights** — thermal factors, `2k`, `1−k`. Nothing
outside `fold()` combines two element values, **except the sites on the declared
exception list**, which today holds `workbook_corner()` and nothing else: it
evaluates one of the workbook's coherent material corners — every feature
simultaneously at nominal, at LMC, or at MMC — which is a single-valued reading
of one point rather than a fold over a band, so routing it through `fold()` would
add the second arithmetic path this design exists to prevent, for a number whose
only job is to sit beside the folds and let the worksheet quote the difference.
Its docstring carries that argument in full, including why it is also the one
function here that reads `lmc`/`mmc`.

The list is not prose. It is `DECLARED_COMBINING_EXCEPTIONS` in
`tests/test_thermal_exception_list.py`, which walks `thermal.py` for arithmetic
over two element-derived values and reddens on any site not on it — and pairs
the list against each exception's own docstring and against every **declaration**
of this rule in the tree, so the rule, the list and the code cannot drift apart
one at a time.

A document that states this rule declares it, and the declaration is what the
guard reads:

```claim
metric: one_fold_rule
exceptions: workbook_corner
```

Each of the files believed to state the rule carries one of those, and each one
is checked against `DECLARED_COMBINING_EXCEPTIONS`. A declaration *cannot* state
the absolute form — naming the exceptions is the only way to write one — which
is the difference from what stood here until 2026-09-23. Until then the passages
were **searched for**: a regex over the repo's live prose for the rule's own
words, demanding a qualifier in the same passage. It caught the four absolute
sentences a hand-kept dict of three had left invisible, and then it spent three
sessions on its own scope — a qualifier anywhere in a 15 kB bulleted block
covering every bare statement in it, a triage brief that *asked* whether the rule
was absolute reddening the suite for stating the belief it questioned. Prose
around a declaration is free to say this any way it likes; the declaration is
what is paired. That is the line, and it is the one to hold if a fourth archetype
wants its own layer.

### Material condition is not an extreme

`fold()` reads `min`/`max` **lengths** only. It never reads `lmc`/`mmc`. Those
are carried as transcribed so a worksheet can be checked against a source sheet
column-for-column, and because the mapping to min/max is not fixed: in the
seeded tan-link stack the bushing chamfer has **LMC 0.889 > MMC 0.635** (more
material removed = least material), and the chamfer is subtracted. Code that
derives `max` from `mmc` gets that element backwards and still totals plausibly.

### What RSS here does and does not claim

`fold()` combines each term's half-range in quadrature about the *midpoint* sum.
That treats every band as an independent, symmetric, equal-confidence variate.
Two element kinds in the seeded stacks are not:

- `role="allowance"` (the thread transition, min 0 / max 1.5875) is a
  deterministic geometric bias. RSS re-centers it at 0.794, which is most of why
  `shank_out__14_thick` reads nominal −0.7153 but RSS center −0.077.
- one-sided bands (the spherical bearing, −0.05/−0) are not symmetric about
  their midpoint.

So RSS is a **relative softening indicator**, not a probability statement, and
is not directly comparable to the worst-case columns. `CheckResult.verdict`
deliberately never reads RSS.

### A document's checkable facts are declared, not written in English

Since 2026-09-23 (`claims_registry_guards_read_declarations_not_prose`). A live
document that states a fact this repo can re-derive — the traced ratio, a
hardware-entry count, the one-fold rule's exception list, a byte identity, the
route set behind `data/meshes/` — **declares** it in a fenced `claim` block
(or, in a JSON document, a `claims` array beside the prose it backs). The guards
read only those declarations, and every declared value is re-derived from the
source its metric names on every run. **Free prose is never scanned.**

The reader, the registry of metrics and the sources each one derives from are
`tests/claims_registry.py`; the guard that keeps a declaration from being
decorative is `tests/test_claims_registry.py::test_every_declared_claim_agrees_with_its_source`,
enrolled under `scripts/mutation_witnesses/`.

What this replaced, and why, matters more than the format. Five guards used to
search live documents for a claim *shape* — `N of M`, `byte-identical`, `the
other N do not`, `combines element values` — and recount whatever matched. That
design has one failure mode and this repo measured it fifteen times in two
months (`REPORT_20260921_bug_pareto.md`, pattern C2): ordinary English matches a
shape, a guard goes red on a sentence that was never making a claim, and it does
so on the branch every worktree is cut from. Four separate narrowings — a
quotation exemption, a bullet split, a free-form-block exemption, a triage-brief
exclusion — each closed one case and opened a new blind spot, because a prose
scanner's own scope logic is text-shaped too. A declaration cannot be written by
accident, so the exemptions went with the scans.

The cost is stated rather than hidden: a wrong number written into a *sentence*
and declared nowhere is caught by nothing now. That is the trade, and the
mitigation is the third link — a metric marked `rendered` (today, the traced
ratio) also requires its declared value to appear literally in the document's
own prose, so source, declaration and sentence are checked end to end.

## Data flow

```
data/inbox/specs/         (append-only spec + datasheet pile — the trace targets)
data/inbox/drawings/      (part + assembly drawing PDFs; copies, never the originals)
data/inbox/tolerance_stacks/  (source workbooks; gitignored, provenance committed)
        |                              |
        |  an agent reads page renders  |  hand transcription, by an agent
        |  (parser agent-manual/v0)     |  following docs/SOP_TOLERANCE_STACK.md
        v                              |
docs/spec_library/events/*.json        |
  (spec-parse/v0 — COMMITTED, immutable, append-only)
        |                              |
        |  build_library  (latest-per-document; corrections overlay)
        v                              |
data/projections/spec_library/library.json   (derived, gitignored, disposable)
        |                              |
        |  hardware_entry.library_ref   v
        +---------------------> docs/tolerance_stacks/*.json
                                  (stack_definition + hardware_entry
                                   + material_entry — COMMITTED)
                                       |                     |
                    tolerance_stack.fold, via                |  build_viewer_crops.py
                    load_stack / path / check ...or,         |  (+ drawing-checker
                    for the thermal_fit archetype, via       |   exports, PyMuPDF)
                    thermal.load_thermal_fit_stack, which    |
                    GENERATES the checks from a thermal_fit  |
                    block and then folds them the same way   |
                                       v                     v
                          check_result/v0         data/projections/viewer/crops.json
                       (on demand, never stored)        + crops/*.png
                             |      |                          |
                             |      |  build_viewer_projection.py
                             |      v                          |
                             |  data/projections/viewer/results.json
                             |      |                          |
                             |      +------> apps/viewer/ <----+
                             |               (renders; combines nothing into a
                             |                number — the one JS arithmetic
                             v                scales bar lengths, pixels only)
                    docs/tolerance_stacks/WORKSHEET_*.md
                             \______________ read live by apps/viewer
```

All three inbox streams are gitignored by design (forge data convention): the
filesystem is canonical, a tracked `PROVENANCE.md` / `README.md` is the skeleton,
and **from a worktree those directories are empty apart from the skeleton**. Read
the data in the main checkout at `C:\workspace\tolstack\data\`; cite it
repo-relative.

Nothing lands in `data/runs/` yet: no run-producing pipeline exists here. The
`data/runs/` skeleton is the standard-layout requirement, held for when a stack
synthesizer does produce runs for forge to ingest. `data/projections/` is now
live — it holds the spec library, rebuilt from the committed event log, and
`data/projections/viewer/`, wiped and rebuilt by the viewer scripts.

The **events are committed and the projection is not**, which inverts the usual
`data/` placement. It follows from the same rule as the stack JSONs: the events
are hand-authored design artifacts whose loss would be unrecoverable, and
`data/` contents are gitignored by the forge convention. The projection is a
pure function of them, so it goes where derived things go.

The `hardware_entry.library_ref` arrow above is **an agent's lookup, not a code
path**: no module in this repo reads `library.json` off disk, and the tests
resolve a subject by folding the event log in process. That is why the file's
staleness is a *reading* hazard rather than a computation one — and why it is
stamped rather than deleted (`spec_library_projection_provenance`, 2026-08-12;
the argument is in `docs/spec_library/README.md` and in `spec_library.py`'s
rebuild section). All four writers into `data/projections/` now stamp the tree
they built from and refuse to clobber a newer one.

### The viewer and the one-fold rule (2026-08-05, `stack_viewer_v0`)

`apps/viewer/` is a static, read-only review surface (forge `apps/` pattern:
classic scripts, no build, no npm, no daemon, File System Access grant at
`mode: "read"`). It exists because reviewing a stack meant reading JSON.

It renders **projections**, not the stacks, and the reason is the one-fold rule
above: the viewer must not contain a second arithmetic path. So

- `scripts/build_viewer_projection.py` calls `fold()` and writes `results.json`,
  which embeds each stack **verbatim** and carries the derived blocks
  (`paths`, `checks` with verdicts, per-element flags, provenance counts, gaps)
  beside them. Fold outputs are rounded there, in Python, so the browser prints
  `String(n)` and never decides how a number reads.
  `tests/test_viewer_projection.py::test_stack_block_is_byte_identical` pins the
  embedded stack byte-identical to the authored file.
- `scripts/build_viewer_crops.py` resolves each `source_ref` to a page of a real
  PDF and renders a crop, or records **why not**. The viewer cannot roam the
  filesystem or reach drawing-checker, so hovers read pre-rendered PNGs.

Each crop also carries the **boxes worth drawing over it** — in points and as
fractions of the crop, so the viewer positions an overlay without knowing the
render scale. Two kinds, and the pair is the whole visual language: a box round
something **found** on the page (the callout's own text, or the balloon carrying
the citation's find number) is solid; a box round a rect somebody merely
**declared** — a registry region, or a cited zone whose callout text was not in
it — is dashed. The distinction was previously carried only by a sentence beside
the picture, and the picture is what a reader looks at. `HIGHLIGHT_KINDS` is the
vocabulary, paired with the viewer's copy by
`tests/test_js_python_vocabulary.py`.

Placement reads drawing-checker's extracted balloon geometry where it exists
(`<run>/<drawing>_balloons.json`: an item's `bbox_pt` per page, plus the run's
parts-list rows), which is how a parts-list citation is cropped to the item
rather than to its view's caption, and how such a crop gains a second image of
the parts-list row. Still **read-only DATA**, like every other use of that repo
here — nothing is imported and nothing over there is written; the claim is
evidenced by `scripts/snapshot_drawing_checker.py`.

Resolution never guesses: `source_ref.export`, whose `sha256` is mandatory and
always verified; else the spec pile by filename; else the legacy free-text
`joint.assembly_export`'s run (sha256 verified against `run_meta.json`), kept only
so a stack written before 2026-08-06 still resolves. There is deliberately **no
prose fallback** — scanning `provenance.sources_used` for a `.pdf` path was a
rule until `citation_export_provenance` removed it, because a resolved count that
rises through a looser rule is a regression, not progress. Anything else is
`unresolvable` **with a reason**, and the reasons are design input — see
`docs/sessions/lessons/LESSONS_20260805_stack_viewer_v0.md` and
`LESSONS_20260806_citation_export_provenance.md`.

Two derived flags worth knowing, because neither has a schema field:

- **zero-width band** = `min == max`, i.e. no document gives a tolerance, so
  every interval it feeds is a lower bound. Rendered as its own axis, not as a
  fourth confidence.
- **`identity_rule`** (2026-08-13) = what identifies the *bytes* behind a value
  when no `export` block does. `"spec_pile_filename"` on a `kind: "spec"`
  citation that names no export — the pile is append-only, so the filename is
  the identity — and `null` everywhere else, including where an export block
  already identifies them. Derived, never authored: it rides on the projection's
  `elements[]` row beside `zero_width`, and no authored file carries one
  (`tests/test_viewer_projection.py::test_the_marker_is_derived_and_never_authored`).

**Completeness used to be the second one, and no longer is.** Until 2026-08-13 an INCOMPLETE check
was detected from the word `INCOMPLETE` in the authored label/guidance, so a
stack that wrote it in lower case rendered as an ordinary check with a `fail`
verdict — the exact misreading the flag existed to prevent. `check_result/v0`
now carries `complete: bool` and `excluded_terms: [str]` (bidirectionally
validated: neither may appear without the other), plus a derived
`verdict_scope` of `joint` or `budget`. `verdict`'s `pass|marginal|fail` domain
is deliberately **unchanged** — "fail" on an incomplete check is true of the
model and false of the hardware, so what needed saying was what the verdict is
*about*, and every existing consumer of `verdict` keeps working. The string
search is deleted, not coexisting
(`docs/issues/ISSUE_20260805_check_result_has_no_complete_flag.md`).

## Cross-repo dependencies

Read-only, one way:

- **drawing-checker** — `data/runs/<run>/*_balloons.json` (parts list + balloons)
  and the drawing PDFs are how an element gets traced to a callout. Two of the
  imported debug tools take a drawing-checker path as an argument. Nothing here
  writes into that repo.
- **forge** — the atomic-notes attachment stream is the upstream of the source
  workbook (see `data/inbox/tolerance_stacks/PROVENANCE.md`). Forge attachments
  are immutable; treat copies as read-only.
- **rotorkit** — `data/meshes/<sha>/` holds part geometry tessellated by
  rotorkit, by one of two routes, both run from rotorkit's own checkout and
  venv (OCP lives there, never here): a single-part STEP export
  (`scripts/tessellate_parts.py`, copied in and renamed here) or a product
  extracted from an assembly STEP (`scripts/extract_assembly_parts.py`, which
  writes this repo's layout directly — no copy step on that route). This repo
  never patches rotorkit or imports its code. Each directory's own
  `provenance.json` says which route produced it and what
  `source_step_sha256` hashes in that case; see `data/meshes/README.md`,
  "Two ways a mesh gets here."

```claim
metric: mesh_routes
value: scripts/extract_assembly_parts.py, scripts/tessellate_parts.py
```

## Imported material — what may change, and how it is recorded

`PROVENANCE.md` is the register of everything copied in at founding, one row per
file, with an Amended column saying whether it has changed since. That register
is **the single statement of this rule**; every other document points here or
there rather than restating it. Two rules, both enforced by
`tests/test_provenance.py` rather than by remembering:

- **Any imported file may change — the row must change with it, in the same
  commit.** A "byte-identical" row is a claim about the import, not a freeze:
  the SOP *requires* changing three of them for every new stack. A purely
  additive change still falsifies the row. The test parses the tables, diffs
  every claimed path against both baselines (this repo's import commit
  `c157300` and drawing-checker's blob at the recorded sha), and fails naming
  the row and what to write. That check went unrun by five authors in a row
  before it existed; do not re-add it to a checklist.
- **`docs/reference/` is insert-only.** It holds imported reference material —
  another repo's lesson, the primary source behind the SOP and the review
  checklist. Imported text is **never edited, reworded or deleted**, and the
  file is not required to stay byte-identical: a **dated, additive correction
  blockquote** may be inserted *after* the passage it corrects, leaving the
  original standing so the mistake stays legible. Record every such insertion in
  `PROVENANCE.md`.

  Settled 2026-08-10 (`provenance_byte_identical_test`), replacing a "no edits"
  rule that the repo had already broken for a good reason. Rationale: this
  directory is a *source*, so a reader who follows a pointer into it and finds a
  figure the repo has since corrected is misled by the rule that was supposed to
  protect them; and correct-in-place-leave-the-old-visible is already the house
  pattern for a superseded number everywhere else (house style, and enforced at
  the declaration rather than in the prose since 2026-09-23 —
  `test_every_traced_ratio_publisher_declares_the_current_figure`).
  Reverting a true correction to satisfy a freeze is the wrong trade. The
  freeze's one real benefit — you can tell at a glance that nobody rewrote
  history — is what the insert-only test now provides instead, and it is
  strictly stronger than reading the file and trusting it.

## Known modelling gaps

Both seeded joints are retained by a **slotted/castellated nut + cotter pin**.
The governing constraint there is castellation-slot vs cotter-hole alignment,
which *quantises* acceptable grip rather than bounding it. The stacks model a
plain nut and a continuous grip, so their shank-out numbers do not settle either
joint. This is stated, not hidden — see the SOP's castellated-nut caveat and
findings F8/F16 in `docs/reference/`.

**Reading MS9363 Rev C (2026-08-05) settled how far that gap can ever close.**
The standard controls slot-to-slot coincidence (within .005) and slot-axis to
thread-PD-axis (within .005), and gives nut height, slot count and slot width —
so the *axial window* a cotter hole must fall in is now sourced (`G` to `H` from
the nut bearing face). It says nothing about where a slot sits relative to the
**thread start**, and JPS00094 Rev C §5.9.7 footnote (a) confirms that spacing
varies between manufactured nuts. So the phase is not merely undocumented here,
it is uncontrolled — no acquisition closes it. A stack can bound the window and
must then defer to the assembly procedure §5.9.7 prescribes (change or add a
washer, capped at three by §5.5.3.a). Recorded as an absence with
`closed_by: null` on the `MS9363` library subject.

The binding constraint on nearly every value was the **absence of a
fastener-spec library**: **5 of 26 element instances across the three seeded
stacks are `traced`** (3 `inferred`, 18 `untraced`). That library now exists
(`docs/spec_library/`), holds the two bolts and both nuts, and carries its own
intake queue — the per-entry `gaps` lists in `hardware_entries.json` are being
superseded by it one entry at a time, starting with `NAS6403U11D`.

```claim
metric: traced_ratio
value: 5 of 26
```

**What that ratio means and how to compute it is defined in exactly one place**
— `docs/SOP_TOLERANCE_STACK.md`, "The traced ratio" — and reproduced by
`tests\debug_report_tolerance_stacks.py --ratio`. This file quotes the number
and does not restate the rule.

> **Correction, 2026-08-06** (handoff `traced_labels_and_ratio`). This sentence
> read *"1 of 17 element instances … was `traced`"* from founding until
> 2026-08-06 and neither half reproduced from the stacks: the denominator
> silently omitted `tan_link_to_pitch_plate_take2` (11 + 6 = 17 of 26), and the
> numerator counted only the value traced to a *part drawing* while three more
> elements carried `confidence: "traced"` in the JSON — illegitimately, on
> parts-list citations whose own notes admitted the band was untraced. Two of
> those three were re-cited to `NAS6403-NAS6420 Rev 4.pdf` sheet 3 and are now
> properly `traced`; the third (MS21299C4K) was downgraded to `inferred`. So the
> repo understated its own sourcing 4x on the field count, and 3x against the
> corrected one, for its first month. The number is now pinned by a test.

> **Moved, 2026-08-10** (handoff `fastener_citations_and_confidence`). Not a
> correction — the figure above read **3 of 26** (7 `inferred`, 16 `untraced`)
> and was right when written. It moved because five slice-1 element instances
> were re-decided in one sitting, in two directions: both `fastener_grip_13`
> instances were re-cited to `NAS6403-NAS6420 Rev 4.pdf` sheet 3 (`inferred` →
> `traced`), and `tan_link:washer_thin` and `take2:straight_bushing` were
> downgraded `inferred` → `untraced` because their only support was the source
> workbook. `tan_link:thread_transition` was decided on the merits and left
> `untraced`: the standard gives `T (Ref)`, which is the whole thread region,
> not the run-out inside it. **No numeric value changed and no check result
> moved** — this is a provenance-label change end to end.

The thermal-fit stacks invert that picture and expose a **second** intake queue.
Their
*dimensions* are almost fully traced (12 of 16 element instances, because Jeff
supplied five released part drawings), while every **material property and every
scenario parameter** is untraced: three CTEs, two operating temperatures, two
stiffness ratios, 0 of 7. `materials.json`'s `cindas_request` fields are that
queue, and its upstream is **CINDAS**, not the spec pile — so unlike the fastener
gaps it cannot be closed by appending a PDF. Quoting a dimension-only traced ratio
for a thermal stack overstates it; the worksheet states both.

Two model-level gaps carried by the thermal archetype rather than by any one
stack, both stated in `ARCHETYPE_thermal_fit.md`: the soak is **isothermal and
free** (no gradient, no coupling between the pressing members' expansions), and a
**dimensional interference is not a torque capacity** — the check says the parts
touch, not that the joint can carry the torque that would spin the inner member.
That second one is the direct analogue of the castellated-nut caveat above, and
for the same reason: a correctly computed number that does not settle the
question, which must say so next to itself.
