# The annotation surface — select geometry, tag it with identity, no measurement

Built 2026-09-06 by handoff `annotation_surface_mvp`, gated on rotorkit's
`step_tessellation_spike` lesson
(`C:\workspace\rotorkit\docs\sessions\lessons\LESSONS_20260904_step_tessellation_spike.md`)
and locked by the strategy brief
(`dispatch/docs/strategy/HANDOFF_20260904_3d_annotation_strategy.md`). Read
that brief for the evidence and the eight locked decisions; this document is
the schema, the formats, and the app that consumes them.

## Why this exists (one paragraph)

Of 43 endstop ground-truth rows, measurement blocked 0 and **identity blocked
15**: dimension values extract losslessly from a drawing's text layer, but
nothing in a 2D drawing states *which physical feature* a stack element or
topology edge means — the drawings carry ~90 callouts and not one statement
of the kinematic chain. So the surface built here does **not** measure
anything from geometry. It resolves identity, a human ratifies every binding
(since 2026-10-28 an agent may *propose* the face first, "Proposals" below),
and every binding is an immutable event, cited like everything else this repo
produces.

## Where it lives

`apps/annotate/` is the shell's 3D pane and has no page of its own: the viewer
(`apps/viewer/topology.html`) embeds `apps/annotate/index.html` as an iframe
with `?embedded=1`, which only the shell sets, and draws the pane's rail in its
own nav. Opened without it, the document redirects to the shell with the
selection it names (`topology`, `study`, `edge`, `kinematic`, `mock`) and
`pane=1`, which opens the pane on it (`AA.shellUrl`). There is no second
entry, no topology or study dropdown and no command box: the shell's rows run
the verbs, and `window.AnnotateApp.exec` is the driver's door.

## The model

Two things are bound together, and neither is invented — both already exist
elsewhere in this repo and are reused, not forked:

- **A stack-side key** — *which dimension this is about* — is either a
  `topology_edge` (`topology_id` + `edge_id`, `tolerance_stack.topology`'s own
  ids; see `docs/DAG_TOPOLOGY.md`) or a `stack_element` (`stack_id` +
  `element_id`, `tolerance_stack.stack`'s own ids). One identity namespace
  with the DAG topology model, per the brief's decision 4 — there is no third
  vocabulary.
- **A geometry-side key** — *which face this is* — is `(source_step_sha256,
  face_id)` plus the face's own `area_native2`/`centroid_native` fingerprint,
  copied from `data/meshes/<sha>/manifest.json` at binding time. `face_id`
  alone is traversal-order and only proven stable across an *unedited*
  re-export (the step_tessellation spike's own finding); the fingerprint is
  what lets a later re-tessellation be checked rather than trusted blind.

A **binding** (`tolerance_stack.feature_identity.FeatureIdentityEvent`,
`verdict: "bound"`) connects the two, plus:

- **`direction`** (`"from"`/`"to"`, `topology.Edge`'s own words) — which end
  of the stack-side key's dimension this face plays. Many-to-many by design
  (decision 4): one callout can feed three stack rows in different
  directions, one row can sum two callouts — both observed in endstop rows
  that *succeeded* — so a 1:1 tag model was ruled out before this was
  written, and `composition_note` is where an author records how sibling
  bindings combine (prose, because that is a finding, not something this
  schema computes).
- **`owner_part` / `owner_path`** (decision 3) — per-part attribution. A
  binding names the part it believes owns the feature when known, and
  `owner_path.kind` says whether that was a **direct** hit (the part set's
  own BOM) or a **hypothesis** (a lateral hop through another
  configuration's assembly — the baseline's hub case) — a hypothesis about
  identity is carried as one, never printed like a fact.
- **`gdt_modifier` / `general_tol_regime`** (decision 5) — a drawing's Ⓛ
  against a workbook's "MMC", or a part whose general-tolerance block is
  ISO-2768-mK while three siblings print a decimal-place block instead — both
  change what a dimension *means*, so both are identity fields here, not left
  to be inferred later.

A binding attempt that finds no face at all because the owner part is not in
the loaded set is a **first-class result**, not a failure to record:
`verdict: "owner_not_in_set"`, carrying no geometry at all.

**A binding is identity, not a value source** (decision 6, the precedence
guard). Where a stack-side key already carries a real drawing citation, the
drawing wins, and nothing here ever supplies a dimension. Since 2026-11-30 the
viewer's Preview says so under the citation of a dimension that also has a
binding at either end ("What the page does not write", below); the bar above
the 3D view said it until that bar went (2026-11-24).

## The formats

### The event stream — `joby.tolerance_stack/feature-identity/v0`

One immutable JSON file per event, append-only, in
`data/inbox/feature-identity/` — gitignored, unlike `docs/spec_library/events/`
(see that directory's `README.md` for why this stream gets the ordinary inbox
disposition rather than the spec library's committed one). Schema and every
vocabulary constant: `tolerance_stack/feature_identity.py`.

**Since 2026-11-12 a new event is `joby.tolerance_stack/feature-identity/v1`**
(handoff `a_feature_is_bound_once_to_a_set_of_faces`; see "A feature is bound
once, to a set of faces" below). Its subject is the feature, `feature_key:
{topology_id, part, node}`, and its face side is `geometry_keys`, a list of
the v0 `geometry_key` shape -- one or more faces of one mesh. It has no
`direction`. The verdicts are unchanged. v0 events still load and are never
rewritten; the fold reads them through.

### The mesh format

`data/meshes/<source_step_sha256>/` — the spike's binary format verbatim:
`positions.f32` / `indices.u32` / `face_ids.u32` (raw little-endian typed
arrays) + `manifest.json` (the face table: `area_native2` +
`centroid_native` per face) + a `provenance.json` sidecar naming the
geometry source and hash, the tessellation tier, and the rotorkit run that
produced it. See `data/meshes/README.md` for what the sidecar carries on
each of the two routes a mesh can arrive by.

```claim
metric: mesh_routes
value: scripts/extract_assembly_parts.py, scripts/tessellate_parts.py
```

### The projection

A model that reuses another's ids (`ids_from`, `DAG_TOPOLOGY.md`, "Models")
reads that model's record on every edge id both have, as its own; every
binding reader in the app asks through `mergedIdentityProjection`, which
applies it (`AA.identityReadThrough`). **Every write on such an id goes under
the source model's key** — the bind dialog, Take, the armed click, *not in
set*, and Accept, Reject and a correction, which already copy the key of the
event they answer — so a re-pick's `supersedes` never points across keys,
which the fold refuses. Each write path asks `identityWriteKey`
(`apps/annotate/app.js`), which asks `AA.identityKey`.

`scripts/build_feature_identity_projection.py` folds
`data/inbox/feature-identity/` into
`data/projections/feature-identity/bindings.json`
(`tolerance_stack.feature_identity.build_projection`): per stack-side key,
every `bound` event (many-to-many) plus every `owner_not_in_set` event, plus
the full history. Gated exactly like every other shared projection in this
repo (`scripts/projection_provenance.py`), and run by
`scripts/rebuild_projections.ps1` since 2026-11-08, so a log it refuses turns
the rebuild red. The annotator numbers a new event past every event in the
folder (`AA.nextEventSeq`), not past the projection it loaded. A seq two events
already share folds in the order they were written, and a proposal accepted
twice the same way stands once; the builder prints both.

**The pages read the log, not the projection (2026-11-12).** The same builder
also writes the **served log**, `data/projections/viewer/feature-identity/log.json`:
every event verbatim in log order, plus the sha256 of every installed mesh
(`feature_identity.write_served_log`). It sits under `projections/viewer/`
because that is the one directory drawing-checker serves (as `/tolstack/data/`),
so a page on 8000 reads it with no folder grant. Both pages fold it themselves
in `apps/viewer/identity_fold.js` (`VA.foldIdentityEvents`, one file for both
apps; `tests/test_identity_fold_is_paired.py` folds one log in Python and in
it and compares every record). With the folder granted, the pane reads the
inbox itself, which is fresher still: an agent's proposal lands there with no
rebuild. After **every event it writes**, the pane repaints its bound faces
and posts its merged record to the shell (`annotate:identity`, below) at
once, so the tree changes as soon as the event is on disk; then, behind the
press and one rewrite at a time, it rewrites the served log from the folder
through the grant, so a reload, with or without a grant, shows the write
(2026-11-19: the press used to wait for that rewrite). Through the grant an
event file is read once per page -- the inbox is append-only -- and a later
read opens only the files that are new since. `bindings.json`
is still what the fitter and every Python reader use, and the rebuild rail
still refreshes it; a page reads it only where no log is reached.

**A saved grant is looked at beside the reads, never before them
(2026-11-30).** A served pane reads its set, the served copy of the log and
the meshes at once; whether the folder saved from an earlier session is still
granted is asked beside that. When the answer comes the pane's status word
changes, and a grant puts the folder's own inbox in place of the served copy
(after the load, never in the middle of a write). The
look is bounded (`FsaAdapter.PERMISSION_WAIT_MS`, in both apps' `storage/fsa.js`):
Chrome was seen leaving it unanswered for good after a restart, and an
unanswered look reads as "ask again", never as granted. A write then asks
the browser from inside the click, and that ask is bounded too: it writes
once the browser answers, or ends in the failed-write line's no-grant words.
The folder-only page (no served projection) still reads nothing until the
folder is granted.

### The fit projection — where placement produces a value

`scripts/fit_bound_features.py` folds the same event stream a second way
(added 2026-09-30, handoff `vpa_pitch_linkage_topology_and_feature_fits`):
every `bound` event becomes a **fitted nominal** in
`data/projections/feature-geometry/fits.json` — the face's shape, read by
`tolerance_stack.feature_geometry`, reported in the part's own frame and then
**once per occurrence of that part in the assembly**, with the instance path and
the placement matrix it used. Its consumer is outside this repo:
`C:\workspace\linkage`, a pitch-linkage solver, which needs where the joints
are rather than what any chain of them totals.

**Placement is applied in two places, for two different purposes.** This
script applies it to *produce a value* — a fitted nominal, in the assembly
frame — and is the only place that does. `apps/annotate/` applies it to *draw*:
since 2026-10-14 (handoff `parts_sit_where_the_assembly_puts_them`) every part
the app opens is drawn at every occurrence the assembly records, in sweep mode
and out of it ("Where a part is drawn", below). Drawing a part somewhere
produces no number, and a pick on a placed part still binds the part-local
`(sha256, face id)` it always did. The
placements have always been recorded (each extracted mesh's `provenance.json`
carries `extraction.instances[].placement_world`); until this script nothing
read them. **Every placement comes from that sidecar**, because the sidecar
belongs to one extracted solid and is therefore attributable to it. rotorkit's
`placements.json` is read as a *check* on it rather than as a source: it is
keyed by product number, and a product number is not a geometry key — three
solids share `MS14101-3` — so its entry cannot say which instance is whose.
What it can do is confirm the sidecar is not a slice, matched by instance path,
and every installed mesh came back confirmed or honestly flagged.

**A fit is not a value.** It has no band, no min/max and no plus/minus; a
drawing callout wins over it wherever one exists (decision 6, above); and the
cite-or-gap rule is untouched by it. What a fit supplies is the thing drawings
do not state — *where in the assembly* a feature is. A binding that cannot be
fitted is reported with its reason (no mesh, no such face, a face no surface
fits, or a part nothing records a placement for), never silently dropped: an
omitted row reads as "nobody has bound this yet", which is a different and
wrong statement.

### Staleness — three outcomes, not two

When a part's STEP file is replaced and re-tessellated, a stored `face_id`
is re-validated against the *new* mesh's manifest by fingerprint
(`tolerance_stack.feature_identity.revalidate`): a match is `"confirmed"`, a
mismatch (or a face_id that no longer exists) is `"needs_re_confirmation"` —
**never** a silent re-bind, **never** a drop. The same three-outcome posture
`docs/spec_library/README.md` uses for a value/absence/unreadable.

## The app — `apps/annotate/`

Static, build-free, three.js r169 via a native import map — but **not**
launchable by `file://` double-click, unlike `apps/viewer`: a `file://` page
can neither fetch a mesh binary nor write an event file. See
`apps/annotate/README.md` for how to run it, what it does and does not do
(no measurement), and why it is ES modules where the viewer is classic
scripts.

### Where a part is drawn

**One rule, for the whole app** (2026-10-14, handoff
`parts_sit_where_the_assembly_puts_them`). Jeff, on the side-by-side row it
replaced: *"they should be positioned exactly as they are in the assembly."*
An opened part with recorded occurrences is drawn at every one of them — each
extracted mesh's `provenance.json` `extraction.instances[].placement_world`,
the same 3×4 row-major layout `scripts/fit_bound_features.py` reads — in the
217755 frame, whether or not sweep mode is on. The tangential link is drawn
three times; the pitch arm five. A second occurrence shares the first one's
geometry and material, so it costs a draw call and a matrix, not a copy.

- **A part with no recorded occurrence** (the blade OML; the standalone
  `213668-002` STEP was the other until 2026-11-03, when its sidecar gained
  the occurrence rotorkit had recorded) is drawn at its own origin and **says so**, in its panel row and in
  the banner when it is opened: "no position in the assembly — shown at its own
  origin".
- **A part that declares one occurrence** (2026-11-08, a topology part's
  `occurrence`; `DAG_TOPOLOGY.md`, "A topology, in outline") is drawn there
  alone, in sweep mode and out of it, while the topology declaring it is open
  — model v2 draws one blade, one pitch arm, one pitch link and one
  tangential link. The path may be recorded on another mesh's sidecar, as
  blade 1's design pitch link is on the instrumented one's, and the part is
  drawn with its own mesh at that placement (`AA.pinnedOccurrences`). In sweep
  mode such a part can earn only its declared occurrence, and a mesh only
  *carried* inside a moving occurrence is drawn where it is carried and not at
  its other recorded places. Two parts may be one mesh at two places (v2's
  two NAS77A3 flanged bushings, its two 214820-002 straight ones): the mesh is
  drawn at both, and in sweep mode each part rides at its own (2026-11-19).
  Switching to a topology that declares none puts every part back at every
  occurrence.
- **A model is drawn alone** (2026-11-08, handoff
  `the_scene_draws_the_model_alone_and_every_node_it_places_has_a_leader`).
  A topology that declares any occurrence draws its own parts and nothing
  else, in sweep mode and out of it (`AA.modelAloneShas`): the rest of the
  store is listed under "Other parts", folded and unticked, for a reader to
  add by hand; a bolt the run carries inside a moving part is listed there
  too and not opened. At rest the camera frames the model as a mechanism,
  leaving out a part far larger than the median one (the blade; the sweep's
  own `SWEEP_CONTEXT_RATIO`, in `scene.frameMechanism`). A topology that declares none keeps the store as
  faint context.
- **An assembly its members draw is drawn by them** (2026-11-30, handoff
  `an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d`). An
  assembly's mesh is its members' solids again (v2's 213862-002 pitch link:
  the machined link and both bearings), so a model drawn alone leaves it out
  when every child has a mesh of its own and those meshes hold as many leaf
  products as it does (`AA.coveredAssemblies`); a partly covered one (the
  plate assembly) is drawn whole. `isolate`, `show`, `hide` and `open-part`
  by its part id reach its members' meshes (`AA.drawnMeshesFor`; a sha names
  that mesh), and in sweep mode a member at the assembly's own path rides
  its pose. A face bound on such a mesh has no drawn surface: see
  `docs/issues/ISSUE_20261201_a_face_bound_on_a_link_assemblys_mesh_has_no_drawn_surface.md`.
- **A part past the draw cap** (`AA.OCCURRENCE_DRAW_LIMIT`, `sweep.js`) is drawn
  at the first that-many and says how many it has. No installed part reaches
  it, and a `[real]` check in `apps/annotate/run_tests.cjs` reads the mesh store
  to keep that true.
- **Camera framing** (`camera reset`/`frame`, and opening a part) frames every
  drawn occurrence, in the assembly frame.
- **A pick on any occurrence resolves to the part's own `(sha256, face id)`**,
  read off the hit triangle, which is the same triangle in the part's own
  buffers whatever matrix drew it. `feature-identity/v0` is unchanged and so is
  every binding written before this: bindings are part-local, and the
  occurrence a pick landed on never reaches an event
  (`AA.geometryKeyOfPick`). Hidden parts are not pickable — three.js's
  raycaster ignores `.visible`, so the app filters on it, which matters now
  that a hidden part sits exactly where the visible one behind it is.

**What this did not change, until 2026-11-15: the face suggestions.** The
suggestion engine read each part in its own frame, so two faces on two parts
were compared by radius alone. Across two parts, a gap edge's touching faces
are read in the assembly frame by "Contact suggestions", below. Since
2026-11-15 the engine has one stage that reads these placements too, the
mate: "Taking a suggested face", below.

Every scene/navigation operation is a named, text-addressable verb behind one
dispatch point (`commands.js`'s `AA.CommandLayer` — handoff
`annotate_deep_link_and_part_filter`, 2026-09-08): the UI is a thin shell over
this command layer, on purpose, because the intended follow-on is a
vision-agent driver operating the surface the same way (zoom/pan/rotate/
filter/select as text commands over a screenshot). A deep link
(`?topology=&edge=&study=&isolate=`) and a parts panel (per-mesh show/hide/
isolate) are its first two consumers — and so is every switch on the page:
the arrival settings and the see-through toggle added on 2026-09-21
(`annotate_hint_bar_and_context_autofilter`) are `auto-filter` and
`transparency`, and the face-suggestion switch beside them is `auto-suggest`
over the `suggest` verb — not state a checkbox pokes. `apps/viewer/`'s topology-mode detail
pane emits the deep link on an untraced/uncited edge ("annotate this →"),
naming the edge's own `part` as `isolate` — a different vocabulary than a
mesh's `provenance.json` `part_id`, bridged by the declared alias table
(`docs/topologies/part_mesh_aliases.json`, handoff `mesh_part_alias_table`).

A link the viewer emits now always resolves to an installed mesh: since
`annotate_affordances_flyout_and_mesh_gating` (2026-09-14) the viewer offers a
3D affordance **only** where `scripts/build_topology_projection.py` has already
resolved that part to one (through the same alias table, in the same
precedence, stamped into the topology projection as a per-part `mesh` block),
and shows nothing at all where it has not. A link typed by hand still lands on
the honest empty-state ("no installed mesh for X") — that state is the
annotator's answer to an unresolvable identifier, never something the viewer
may hand a reader.

### Binding a face: a click, and an end by name (2026-10-21)

Handoff `a_face_pick_survives_an_orbit_and_names_its_end`, from Jeff's first
live bind: the pick cleared when he orbited, the form's `direction` dropdown
meant nothing to him, and a Bind he never aimed wrote the first event in the
stream at the wrong end.

- **A pick is a click.** The scene raycasts on pointer *release*, and only
  when the pointer travelled less than `AA.PICK_CLICK_SLOP_PX` since the
  press (`AA.planPointerRelease`). A drag of any length is a camera move, and
  the pick that was there stays. The toggle itself (`AA.planPickToggle`: a
  miss or a re-click clears) is unchanged.
- **An end is chosen by its interface's name.** A binding still stores
  `direction: from | to` (`feature_identity.DIRECTIONS`); the form shows the
  edge's two node names instead (`AA.edgeEndNames`) and decides what is
  offered in one place (`AA.planBindChoices`): no default while both ends are
  open, the remaining end preselected once one is bound. The instruction line
  names ends the same way and never prints the stored word.
- **The leader is a preview, not a value.** With one end bound and a face
  picked for the other, the 3D view draws a line between the two faces'
  manifest centroids, placed through the part's first drawn occurrence the way
  the part itself is (`AA.planBindLeader`, `scene.setBindLeader`). It is drawn
  before Bind and gone when the pick is; nothing reads it back.
> **2026-11-24:** the bar's instruction line, its end choice
> (`AA.planBindChoices`) and the leader it drew (`AA.planBindLeader`) are gone
> with the rest of the bar's binding controls
> (`right_click_offers_what_the_form_does_and_the_bar_over_the_canvas_only_plays`):
> a feature is bound in its form ("Editing a feature", below).

- **No flip after the write.** An event is immutable and the verdict set has
  no supersession, so correcting an end after Bind is a schema question, filed
  as `ISSUE_20261021_a_binding_written_at_the_wrong_end_has_no_correction.md`.

### The rail: names, and what is clipped (2026-10-20)

Handoff `the_annotator_rail_resizes_and_names_what_it_lists`. Two rules, both
about reading the rail rather than about binding:

- **The rail is the shell's.** The pane does not show it: the viewer draws its
  rows in its own nav, under the study row, and every
  gesture there runs on the rail row it mirrors
  (`the_shell_seats_the_scene_beside_the_model`; apps/viewer/README.md, "The
  3D flyout").
- **Clipped text is always reachable.** Every line the rail clips carries its
  full text on hover (`title`): part rows, element rows and the group header.
  The ellipsis stays; the browser tier checks
  every clipped line at the minimum width.
- **A part is named.** A row reads `<number> <name>`, in one lower-case casing
  whichever source the name came from. The name comes from
  `data/projections/parts/names.json`, built by
  `scripts/build_part_names_projection.py` from drawing-checker's extracted
  title blocks first (newest run per drawing number) and the topologies'
  `parts[].name` second; a number with neither shows alone and says "no name on
  file" on hover. The sha prefix is an internal id and lives only on the hover.
  A name is display text — nothing folds it.

### The parts panel: context and view (2026-10-14)

The panel is one list with two kinds of control, because it was doing two jobs
with one filter (Jeff: "the context filter (what is actually loaded into the
model/study) and the view filter which controls what's actually rendered").

- **Context** is which parts belong to the model being worked in: the selected
  topology's parts, or the study's when one is selected; in sweep mode the
  run's bodies; plus whatever the reader adds (`context add`) or removes
  (`context remove`). It is the row grouping — "In this model", then "Other
  parts", folded. Selecting another topology or study resets it.
- **View** is which of those are drawn: the row checkboxes, the header
  checkbox over the first group (`show-all` / `hide-all`, tri-state), and
  **Isolate** / `ghost`.
- **Isolate is a toggle.** The first `isolate`/`ghost` of a run takes a snapshot
  of what was drawn; `isolate off` (or `ghost off`) puts exactly that back.
  Leaving a context draws every open part of the new one and none outside it.
- **A study's parts are one verb.** The viewer's open pane follows its page with
  `isolate parts <part…>`: those parts ghost, the rest of the installed
  assembly faint (hidden under the unlit word `hide`), the study's set framed —
  a study is a scope, not an action, so nothing in it is solid ("How a part
  looks", under the gesture table); a page with no lit set sends `isolate off`. A study none of whose parts has a mesh
  says so in the pane's head line. An armed pick still wins while armed.
  Since 2026-12-12 the verb answers once the study's own parts are open; the
  faint rest loads after it, one part at a time, each part waiting for
  whatever the page has posted meanwhile — so a hover in the pane's first
  seconds lights the scene at once (`loadScopeContext` in `app.js`).
- **A view verb never changes the context**, and nothing about the context
  draws a part: a part added to the model is listed, not drawn.

A face clicked with no element to bind
it to puts one line in the banner; away from the as-modelled pose in sweep mode
it already said why.

## Face suggestions — proposals in the UI, never bindings

Added 2026-09-21 by handoff `annotate_face_suggestions`, promoting arc 3 of
`dispatch/docs/strategy/drafts/DRAFT_annotation_roadmap.md`. Jeff: *"you can
greatly narrow it down (diameters require cylindrical surfaces, flanges require
planar surfaces, etc), so we could display the body as transparent and then use
a different color for suggested surfaces."*

**This does not change decision 1.** The surface still measures nothing from
geometry, and a suggestion is not a candidate *value* — it is a shortlist of
faces to look at. Concretely, the fence is three statements:

- **The engine colours; the human selects.** It never picks a candidate, not
  even when the narrowing gets down to one, and it never writes an event. A
  binding is still a human-ratified `feature-identity/v0` event through the same
  write path; the mutation spec under `scripts/mutation_witnesses/` for the
  guard *"THE FENCE: the suggestion path colours faces and does nothing
  else"* is the one that has to redden).
- **It reads a shape, never a dimension.** `apps/annotate/face_geometry.js`
  extracts a face's plane, its axis and radius, or its centre and radius,
  because a *relation* between two faces (parallel, coaxial, matching radius)
  cannot be tested without them. Those numbers are compared and discarded: none
  of them reaches a binding event, a stack value, or the screen.
- **A face it cannot read is `other`**, which is a first-class answer in the
  same sense a spec library's *unreadable* is — a cone, a torus and a swept
  blade surface all land there, and a face there is suggested for nothing. A
  **sphere** did too until 2026-09-30; it is now a fourth class, because a
  spherical joint's location *is* its centre and a linkage topology's edges are
  centre-to-centre. The vocabulary is `tolerance_stack/feature_geometry.py`'s,
  generated into the module both apps read.

The rules are two declared tables in `apps/annotate/suggestions.js`: which kind
of surface an element's own words ask for, and how much further a face already
bound nearby narrows it (every flat face on the part → the ones parallel to a
face bound on that same part → for round faces only, the ones whose radius
matches a face bound on the *adjacent* part). Since 2026-11-15 a face bound on
the adjacent part is asked first where the open model gives both parts a
place: the faces that mate with it there (the mate, "Taking a suggested
face", below). Without a place for both, the stages above answer as before.

**The narrowing this surface cannot do, and why it matters here.** Two flat
faces on *different* parts are not compared, because the suggestion engine
reads each part in its own local frame, where one mesh's plane normal means
nothing against another's. Since 2026-10-14 the parts are *drawn* in the shared
assembly frame ("Where a part is drawn", above), but the engine's per-part
logic was deliberately left as it was. Exactly one relation survives having no
shared frame: two mating cylinders have the same radius, because a radius
belongs to one face rather than to a pair of frames. The table declares the gap
with its reason rather than computing a coplanarity it cannot support, and the
surface says so in plain words. A gap edge's two parts ARE compared in the
assembly frame since 2026-10-28, by a different path ("Contact suggestions",
below); and since 2026-11-15 this engine reads the placements too, in its
mate stage ("Taking a suggested face", below), which closed
`docs/issues/ISSUE_20260921_cross_part_face_relations_need_assembly_placement.md`.

Full detail — the thresholds, the measured hit rates over the installed meshes,
the rule table and the display states — is in `apps/annotate/README.md`'s "Face
suggestions" and in
`docs/sessions/lessons/LESSONS_20260921_annotate_face_suggestions.md`.

## Contact suggestions — the faces of two parts that touch

Added 2026-10-28 by handoff `an_interface_suggests_the_faces_that_touch`. Jeff:
*"If you know there's an interface between two parts, it's very easy to narrow
down by filtering planar surfaces on each body that are coplanar, or even
better contacting each other (within some narrow margin). Same for cylindrical
surfaces (coaxial)."* A topology gap edge names two parts (its end nodes'
`parts[0]`) and an `interface` word, so this narrows across parts where the
face suggestions above narrow within one.

**It suggests; it never binds.** The same fence as the face suggestions: the
annotator colours the top pair and lists the best few, a click frames one, and
nothing selects a face or writes an event. The pick stays a human's — or, next,
an agent's proposal a human ratifies. And it is not a value: a gap, a clearance
or a radius read off a mesh is **evidence for a rank**, and a drawing callout
still wins wherever one exists (decision 6).

**Where it is computed.** `tolerance_stack/interface_contact.py` holds the
geometry; `scripts/build_contact_suggestions.py` resolves each gap edge to two
meshes through the alias table, takes each part's occurrences (its own sidecar's
and the annotator's two borrowing arms, `AA.sweepCandidateOccurrences`), and
writes `data/projections/feature-identity/contact_suggestions.json` on the
rebuild rail. The kinematic builder copies it into the annotator's served read
set, so a page reading over HTTP gets it as a folder grant does. Faces are
compared **in the assembly frame**, through each occurrence's
`placement_world` — the third place a placement is applied, and like the
scene's, to rank rather than to produce a value.

**The kinds.** The edge's two **ends** pick the pairing: each end node asks
for a surface class under the same shape rule the face suggestions colour by
and `scripts/propose_bindings.py` refuses a proposal by
(`feature_geometry.end_surface_class`), and the two classes name a pairing
(`interface_contact.END_PAIRINGS`). Each end is then paired only on faces of
its own class, so no candidate names a face its end would refuse. The
`interface` word (`interface_contact.CONTACT_PAIRINGS`, paired against the
topology's interface vocabulary by a test) is the tiebreak: it pairs two ends
that name nothing, and gives a silent end its class. The row says which
decided (`pairing_basis`, one of `interface_contact.PAIRING_BASES`). Since
2026-10-29: before, the word decided alone, and on all four of the
projection's "clear" edges it contradicted what both ends name.

| pairing | ends | a pair is | evidence |
|---|---|---|---|
| flat on flat | flat, flat | two flat faces facing each other, touching, footprints overlapping | `gap_mm`, `angle_deg`, `overlap_mm2`, `overlap_fraction` |
| pin in bore | round, round | a convex and a concave cylinder on one axis, the bore no smaller than the pin past a press-fit margin, sharing length | `axis_offset_mm`, `angle_deg`, `pin_radius_mm`, `bore_radius_mm`, `clearance_mm`, `axial_overlap_mm`, `bore` (which end) |
| ball in its seat | ball, any | a convex sphere and a concave sphere sharing its centre, a **bore** whose axis runs through the centre (ranked by how near its radius is to the ball's), or a flat it rests on **where the ball's sphere is** | `centre_mm` (or `seat_gap_mm`), `ball_radius_mm`, `seat_radius_mm`, `along_axis_mm`, `seat`, `ball` (which end) |
| flat across the axis | flat, round | a flat whose normal runs along a cylinder's axis, the axis crossing it: a washer's far face and the shank through it. Never a touch (`relation: across`) | `angle_deg`, `axis_offset_mm`, `end_mm` (where the cylinder ends, past the flat + or short of it −), `cylinder_radius_mm`, `plane` (which end) |
| hole pattern | a node two parts share that says `fastener_pattern` | every like hole of one part on the axis of a like hole of the other, near it, as one set per side and size (`relation: coaxial`); most holes first, then the sizes nearest each other | `holes`, `from_radius_mm`, `to_radius_mm`, `axis_offset_mm` and `angle_deg` (the worst hole's) |

A pin-in-bore pairing that finds nothing touching falls back to two cylinders
**on one axis** (`relation: coaxial`), which is what a coaxiality edge between
two bores is about. An interface in `interface_contact.AXIS_INTERFACES` is
judged **as axes**: every occurrence pair and every cylinder of both parts is
compared by angle and offset, however far apart along the axis the surfaces
sit: the pitch plate's only cylinder on the rotor axis is far outside the reach of the hub. The faces of one feature — a cylinder exported as two
halves, a bore split by a groove — are listed together as one candidate.

**Which occurrences.** Every pair of occurrences whose boxes come within reach
is compared; of the pairs with the best relation, the one the annotator
actually draws (both occurrences the meshes' own) wins over one that borrows
another mesh's slot, then the best-ranked, then key order. Every candidate's
evidence carries `own` per end, so a number measured at a borrowed slot says
so. The same joint on every blade is one answer five times over.
A second pair that shares an occurrence with the winner and touches *different*
faces — a link with a bearing at each end — is not: the row lists it under
`ambiguous_with` and the bar says the parts touch in more than one place. Only
the edge's own words can settle which end it means. A part every blade shares
(the pitch plate, the tangential link mount) touches at a different face per
blade and is reported the same way: nothing declares which blade a topology is
about (`docs/issues/ISSUE_20261028_contact_suggestions_cannot_say_which_blade_a_topology_edge_means.md`).
**A part is measured at its own occurrence** (2026-11-21): its `occurrence`, else
its nearest same-mesh parent's (a race is at its bearing's place), so two parts
on one mesh — v2's two plate lugs — are each offered their own faces; a part
that shares its mesh with another and declares neither is still ranked, its end
says `placed: false`, and its rows are listed with "place not known" and no Take
(the mate ranking skips it the same way).

**A node two parts share gets a row too** (2026-11-22, handoff
`a_seat_and_a_pattern_get_contact_suggestions_too`, from Jeff finding the
pitch plate's features with nothing to take). A seat, a fastener pattern or a
joint stated on one node names no gap edge, so the engine never saw one (the
count, before and after, is in that handoff's lesson). Each such node is now a row under
the model's `nodes`, beside its `edges`, with the same evidence: `from` is the
node's first part and `to` its second, each side listing the edge ends that
**are** its feature (`ends`) — that is how the annotator finds it, and the end
a Take writes through. The pairing is `interface_contact.node_pairing`: a node
saying `fastener_pattern` pairs every like hole that lines up (the table's
last row: one set per side, so a Take binds the pattern as one event, as the
pattern rows of 11-16 and 11-18 do); a node saying nothing is a seat, paired
flat on flat. Parts that do not touch get nothing, as for an edge.

**A ball inside its own bearing's mesh** (same day). A bearing's two races are
solids of one mesh at one place (MS14103-3 is one solid), and one mesh at one
place is never compared with itself, so v2's inner-race ball centres had
nothing. When a ball joint's two ends are that, the mesh is compared with
itself, a face never with itself, and only a pair whose ball (the convex
sphere) is at the end named for the ball (`BALL_WORD`, read off the node's
name) counts. When the names do not say which end is the ball, the edge is
not compared, as before: either sphere could be either race's. A bearing of
one solid that models no seat at all (MS14103-3: its race's sphere is the
ball's own surface) and has exactly one ball offers that ball at both ends,
its evidence saying the seat is not modelled.

**An edge with no candidate says why**, one of
`interface_contact.EMPTY_REASONS`: no installed mesh for an end, no recorded
place in the assembly, a mesh that does not declare millimetres, no face of the
asked-for kind near the other part, or nothing passing the margins. The bar
shows nothing for such an edge; the projection keeps the reason.

**The margins** are `interface_contact.CONTACT_TOLERANCES`, each with the
population it was chosen against in its comment, measured over the pitch
linkage's gap edges. How cleanly each one separates contact from near-miss is
in `docs/sessions/lessons/LESSONS_20261028_an_interface_suggests_the_faces_that_touch.md`.

**In the annotator.** Selecting a gap edge — or an element ending at one —
colours that edge's best pair in the contact hue (`scene.js`
`MARK_COLORS.contact`), distinct from the suggestion colour, and a feature's
form lists its contact faces under **Suggested** with their evidence. The
`frame-contact` verb moves the colour to another pair and frames the camera on
the box the projection carries for it. Until 2026-11-24 the pairs were also
listed under **Faces that touch** in the top bar, which now holds the play
controls alone. Both
follow the **Suggest likely faces** setting, like the face suggestions.

## Sweep mode — playing back a solver's answer

Added 2026-10-01 (handoff `kinematic_sweep_animation`). Jeff: *"I need a way
to review/verify the results, and an animated sweep would be the most ideal …
even better would be to anchor the 3d bodies to the kinematic rigid bodies and
animate those through the sweep."*

**It is a viewer of another repo's output and it writes nothing.** The one
write path this app has (`storage.writeFeatureIdentityEvent`) is not reachable
from any of it. Everything below is reading, arithmetic and drawing.

### What it reads

`data/inbox/linkage-sweeps/<run-id>.json` — a `linkage-sweep/v1` artifact
published by `C:\workspace\linkage`. The schema is checked **literally**: a
`v0` run (there are some on disk) carries measurements and no body poses, and
is refused with that as the reason rather than animated into a stick figure of
nothing. The inbox is read-only from here and append-only in the repo; nothing
in this app adds to it, renames it or tidies it.

From the artifact: `bodies[]` and `links[]` (which parts each rigid body and
each distance-constraint member carries, as topology part ids), and per point
the driver value, the measures, `converged`, `residual_norm`, each body's
`poses`, each joint's two world points and axis, and each distance joint's
reconstructed spin-free pose.

### The frame rule

The artifact's poses are relative to each body's **as-modelled** configuration
— the pose the model was built in, which the run writes as an exact identity at
one of its points. **Face picking and binding are off outright whenever any
body is away from that pose**, with the reason where the bind instruction would
otherwise be. A face swept somewhere else is still the right face, but every
reason a reader has to trust what they clicked is about where it was: a binding
is identity recorded against geometry sitting in the as-modelled frame. At that
frame sweep mode is transparent and picking behaves exactly as it always has.

The reason is written **once**, on the gate line under the bar, and it names
where the pose is: the first frame at which every body sits at its as-modelled
pose, worked out once per loaded run (the published runs differ — the pitch
run's is its last frame, not its first), with a control that goes there. A
click in the 3D view away from that pose pulses the gate line and raises no
second message of its own; a run with no qualifying frame says so instead.

**A sweep arrival selects its topology.** The topology a run is about is read
off its `geometry.features[]` (every entry but the driver names it) and
selected through the `select-topology` verb, so the rail's
scope and study reset as they do for a hand-made switch. A run whose artifact
carries no features leaves the selection alone and the bar says it names no
topology. **A topology with no study lists every one of its edges** under a
one-line head, so the interfaces a sweep is about can be bound at the
as-modelled frame.

### Which occurrence a body is

A topology part resolves to an installed mesh through the alias table, and that
mesh may occur many times in the assembly — five pitch arms, five pitch links,
three mounts. Which occurrence a body is, is decided in two steps, and the bar
names the answer and its residual for every body:

1. **What is even a candidate is exact**, from what the extraction recorded:
   the mesh's own occurrences, plus any occurrence sharing one of their
   `instance_name`s, plus any named `<this mesh's product>.<n>`. That last arm
   is what finds blade 1's pitch link, whose occurrence is recorded on the
   *instrumented* variant's provenance because a topology part names the
   design part (`DAG_TOPOLOGY.md`, "A `part`'s `drawing` names the design
   part"); the middle arm is what does the same for blade 1's blade, where all
   three installed geometries record one `instance_name` and differ only in
   path.
2. **Geometry decides between them**: the candidate whose own joint feature —
   a fitted ball centre, or the perpendicular distance to a fitted bore axis —
   lands nearest the joint point the solver reports at the as-modelled frame.
   Nearest wins; a nearest too far away, or one tied with its runner-up,
   **refuses** and the body keeps its stick figure with the reason stated.

A **ground** body is the one case with nothing to decide: it does not move, so
its parts sit where provenance says. A part may legitimately occupy more than
one occurrence on one body — the pitch link carries two spherical bearings, one
at each end — and both are drawn.

**A body also carries everything recorded inside its matched occurrence**
(2026-10-14). The pitch plate `215177-001` is, in Jeff's words, "the assembly
with the bushings pressed into it", and its nine bushings are separate meshes
whose instance paths lie under the plate's own occurrence. So an occurrence of
any mesh whose path is under a matched occurrence rides that body's pose
(`AA.sweepCarriedOccurrences`): the deepest enclosing match wins, a part the run
lists by name always beats an inherited claim, and a different mesh recorded at
exactly a matched path — the instrumented pitch link at the design link's slot
— is the same occurrence and moves too. Parts carried *inside* a moving
occurrence are opened by the sweep, like the listed ones; the bar lists them as
moving with their body.

**Everything else sits still where the assembly puts it.** An opened part no
body of the run anchors stays visible at its as-modelled occurrence — which is
the mechanism's context, not clutter — and the bar's body list names those
parts under "Not moved by this run". A mesh moved at one occurrence keeps its
other occurrences still: blade 1's pitch arm swings, the other four do not.
Leaving sweep mode clears the run's overrides, which puts every part back at
its rest placements, plus the visibility and see-through state it had.

The thresholds, and the two ways a feature can be read (fitted, or the
manifest's coarser face centroids for a part too big to fit), are named
constants in `apps/annotate/sweep.js`; the bar says which reading it used,
because they do not deserve the same trust.

### The two-force members

A distance constraint has no rigid body of its own, so the artifact
reconstructs one with **spin = 0 by convention** — the minimal rotation from
the as-modelled A→B direction to the current one — and sweep mode anchors the
link's mesh and both its bearings to that. The bearings travel with the link.
Whether a ball ought instead to follow the body it is pressed into is an open
question, filed rather than guessed.

### What is on screen, and the four numbers

A bead at every joint (coloured by a kind **derived** from whether linkage
listed the joint as a distance constraint and whether it carries an axis — not
a joint-type vocabulary this app would have to keep in step with a solver in
another repo), a line along every two-force member, a frame on every body at
the centroid of the joint ends measured to ride on it, an optional faint trail
of each joint's whole path, and the anchored bodies, translucent by default so
the linkage reads through them.

**Hovering a bead says what that joint is** — the kind in words, and for a
two-force member its length and the **convention its reconstructed pose was
built under, quoted from the artifact verbatim**. A tooltip rather than a
legend, by the handoff's own call: a legend is permanent chrome for a question
asked once. The convention is not re-worded here, because it is the producer's
claim about its own numbers and this app did not compute it.

The readouts are **the solver's own numbers at the point nearest the handle**,
never blended between two points: blade pitch solved, blade pitch from the
reference sheet, their difference, actuator travel, motor angle, each link's
measured `|A − B|` against its declared length, and the residual norm. Those
are the verification. A point the solver did not settle is drawn in the warning
colour and marked under the scrubber.

### The verbs

`sweep <run-id | latest | off>`, `play`, `pause`, `speed`, `seek`, `step`,
`loop`, `layer` — and `?sweep=<run-id>&t=<driver value>` as a deep link through
the same list. **`latest` is the newest run by the artifact's own `ts`**,
tie-broken by run id, on every adapter that lists runs (`AA.orderSweepRuns`).
Until 2026-10-14 it was the run id sorted descending, which is alphabetical —
`vpa-pitch-s-…` beat a P1 run published two seconds later, and Jeff watched
run S believing it was P1. The bar's first line names the run's mechanism in
words, and offers the other published runs in a picker when there are any. Every control in the bar and every key drive
one state machine through those verbs, which is this app's standing rule.
`apps/annotate/README.md`'s verb table is the reference.

### The rail in sweep mode: the mechanism, inspect only (2026-10-20)

While a run plays, the rail shows the mechanism rather than the bind
workflow. The element list and the scope
bar stand down. In their place: the run's **bodies**, each opening into its parts (the parts panel's
own rows); its **joints**, each with its type in everyday words and the two
bodies it joins, opening into the topology features that define it, coloured
by binding state as the element rows are; and — when the run was opened from a
kinematic study (`sweep <run> <study>`, `?sweep=<run>&kinematic=<study>`, the
viewer's pane) — that study's ranked **contributors** at the stop nearest the
frame. A joint's type is read off its own residual rows in
`mechanism.row_labels`, against the table `tolerance_stack/kinematic.py`
copies from the solver; the artifact never states one.

**Nothing in this rail writes.** Hovering a feature tints its bound face (the
`highlight` verb, narrowed to that feature's end of the edge it is bound
through); selecting a joint or a contributor is the `inspect` verb, which
tints and emphasises and nothing else. *Superseded in part 2026-10-29:* a
joint **end**'s Pick now arms a pick in place and its click writes a `bound`
event ("Picking a face", below). An edge feature's pick action still runs
`goto <topology> <edge>` (a contributor row's Pick, which did too, was
retired 2026-11-12: the shell never draws that row): that leaves sweep
mode — every part back at its as-modelled placement — and lands in the bind
flow on that edge, where an edge's two ends are chosen by name. The tree
is built on entering sweep mode and removed on leaving it, so the bind-mode
rail is node for node what it was before the tree existed.

**Bodies, links and joint rows (2026-11-05).** Handoff
`the_rail_holds_still_and_takes_the_face_jeff_picked`, after Jeff's second walk
of the rail:

- **A link is a body.** Each two-force member in `links[]` (the pitch link, the
  tangential link) is a row under **bodies**, after the bodies, named by its
  joint, with its parts (`AA.sweepTreeSubjects`). Under a joint there are only
  its ends and their candidate faces. A pick on a link end frames the
  occurrence the run poses (blade 1's pitch link), not every copy of the link.
- **A joint row names the two parts it joins**: `<part> <joint word> <part>`,
  e.g. `213668-002 slide 214700-002` (`AA.sweepJointRowWords`). An end's part
  is the part of its declared node that sits on that end's body. For a node on
  neither body (a link's own ball centre), it is the part on that body one
  topology edge away (`AA.sweepJointEndParts`).
- **Two ends, two rows, no third.** A joint does not list an edge feature when
  both of that edge's ends are already rows of the joint
  (`AA.sweepJointRowFeatures`). The pitch link's length is picked as its two
  sphere centres, in place, and never through a row whose Pick leaves the sweep.
- **The second face follows the first.** After a Take, an Accept or an armed
  click at one end, the edge's other end opens its candidate list, selected,
  if it is a row of the same joint and still has no face. An end whose
  partner is bound keeps its own suggestion: it stays "suggested", not
  "unbound".
- **The rail keeps its place.** The shell reveals the study row once, when the
  scene's tree arrives. A rebuild of the nav or of the tree leaves the scroll
  where the reader put it.

### Editing a feature — its form, in the tree's place (2026-11-23)

Handoff `editing_a_feature_opens_its_form_where_the_tree_was`, from Jeff's
walk on 2026-11-22: an **Add a face** replaced the binding it was meant to
add to (his events 0102–0104), a pattern was confirmed in a 12 px bar over
the canvas that he did not see, and the whole flow felt "unintuitive and
clunky, unpredictable, disorienting". One click did one of five things and
the page did not say which: a plain armed click replaced the binding; a Take
replaced it and ended the pick; the bind bar under the scene replaced it; a
re-click on a held face whose surface had unheld segments replaced it; and
Add a face or a Shift-click added to it. Each wrote at once. He chose the
SolidWorks pattern: the left column is replaced by the form of the thing
being edited, and the tick or the X drops back to the tree.

**This table is the one statement of the gestures.**

| gesture | what it does |
|---|---|
| a double-click on a feature's row, its **✎** (on a hovered or selected row), or **Enter** on the selected row | opens the feature's form in the tree's place, and arms the pane at the feature's end (`arm <edge> <end> <model> <part>`): the sweep goes to the as-modelled pose, the feature's part is drawn solid, and the raycast takes only that part. The camera stays where the reader put it; with **Frame the part being bound** on, it turns to the part (2026-12-01). A feature whose part has no 3D model, or that no edge ends at, has no ✎ |
| the divider on the column's right edge, the form open | widens or narrows the form as it is dragged, and the next form opens at that width; the tree keeps its own (each remembered under its own key, `VA.FORM_WIDTH_KEY` and `VA.NAV_WIDTH_KEY`, 2026-12-01) |
| **Frame the part being bound** (the pane's Display settings; off by default, remembered) | on, opening a form turns the camera to the feature's part, and leaving it puts the camera back where it was (`bind-framing`) |
| the form | the feature's name, **✓**, **Next** (when a feature after this one, in the part's order, is unbound) and **✕**; under it the part and the feature it mates with; **Faces**, one line per surface in words — "round · r 6.3500 mm · 6 segments", "4 holes · r 2.7500 mm" (face ids on hover); **Suggested**, best first, each with why; **Unbind** when the feature holds faces; **History**, folded |
| hover a face in the scene | pre-selects it: the yellow wash and outline, on the occurrence under the pointer alone where the part is drawn more than once (2026-12-01). What a click puts in the set is the part's face, so the set's tint and a bound face show on every occurrence |
| left-click a face of the part | puts its **surface** — the face and every segment of the same surface joined to it — in the set, or takes it out if the set holds any of it. Every click; no mode, no modifier. Nothing is written. Same-surface faces that sit apart, and the other holes of a pattern, become suggestion lines; they are never taken unasked |
| left-click elsewhere | nothing |
| hover a line (in **Faces** or **Suggested**) | lights its faces in the scene (`hover face`) |
| click a line in **Faces**, or its ✕ | takes that surface out (`edit drop <key>`) |
| click a line in **Suggested** | puts its faces in the set as one line (`edit take <key>`); a pattern's other holes join the hole they were offered with as one pattern line |
| ✕ on a proposal's line | turns it down — written at the tick, with the rest (`edit dismiss <id>`) |
| **✓** or **Enter** | writes (`edit ok`, `AA.planEditCommit`): ONE event holding the whole set, superseding every feature-keyed binding standing, ratifying the surest open proposal the set holds; a `rejected` for each proposal dismissed; and, because a proposal is ratified by one event only, one more `bound` with the same set for each further proposal the set holds (the same face proposed on a sibling edge). A set equal to what is bound, answering and dismissing nothing, writes nothing. An empty set over a bound feature lets it go. The form closes either way |
| **Next** | the tick, then the form of the next feature of the run: under the tree's Unchecked or Bound filter every feature it keeps, otherwise the unbound ones after this one in the part's order ("A feature's view", below, which also has the form's "3 of 14", the view's controls -- **Snap to the suggested view**, **Other parts** and **Section**, the defaults in the Display panel and this feature's own in the form -- and **Save view** and **Suggested view**); none past the last, where Next is not shown and the tick returns to the tree |
| **✕** or **Esc** | leaves without writing (`arm off`) |
| **Unbind** | lets the feature go now (`unbind`, one `retracted`), and closes the form. A refusal (busy behind another write, a log error) leaves the form open with "not written" and the reason under its head, the Unbind marked; a row menu's Unbind runs through this form, so it says the same |
| ▶, a step, the scrubber or Space (sweep mode) | held while a feature's form is open: disabled with the reason on hover, and the verbs refuse in the same words. A move of the pose closes the arm, so it would drop the set unwritten; leave the form (✓ or ✕) first |
| leaving, any way | the tree comes back with the same row at the same place on screen, wearing its new mark, at the tree's own width. The camera stays where the reader left it (with **Frame the part being bound** on, it goes back to where it was when the form opened) |
| drag | orbits (a right-drag pans, a middle-drag zooms); nothing is picked and no menu opens |
| middle-click, any mode | moves the orbit point to the surface under the pointer (none under it: it stays); the camera keeps its place, nothing is picked or written (`scene.orbitAt`, 2026-12-01) |
| **Reset view** (top right of the scene) or **F** | frames the scope again (`camera reset`): a model drawn alone on its mechanism, a study on its parts. Until the reader orbits, pans, zooms or sets the orbit point, the scene refits when its width changes; after that it keeps the reader's view (scene.js, "the refit rule") |
| right-click a face of the part, the form open | **Add to *feature*** or **Take out of *feature*** — a left click on it, as a menu item (`edit click <face>`) — then the part's **Isolate *part*** and **Hide *part*** |
| right-click a face, no form open | **Bind to *feature*** when the selected feature is on that part: its form opens with that surface in the set, nothing written until the tick; then **Isolate** and **Hide** |
| right-click empty space | **Show everything**, while anything is hidden |
| right-click a feature's row | **Edit faces** (its ✎); **Bind the suggested faces** where nothing is bound and its open proposals name one set of faces — its form opens, takes that suggestion and ticks, the one menu item that writes, and it writes what the form's line and ✓ would; **Unbind** (the form's Unbind) |
| right-click a part's or a body's row | **Isolate**, **Hide** or **Show**, and **Show everything** while anything is hidden — the tree's own show/hide boxes, set as unticking them would |
| right-click a joint's row | **Go to *part*** for each of its two parts |
| **Esc** with a menu open | closes the menu; the form, if one is open, waits for the next Esc |

A menu is a shortcut, never the only way: every item is a control the form or
the tree already has, in the form's words. The menu is drawn by the viewer
page over the tree or over the pane, placed beside the pointer and inside what
it was opened over, and lights the right-clicked face while it is open
(`VA.sceneMenuPlan`, `VA.rowMenuPlan`, `VA.placeMenu` in
`apps/viewer/views/nav.js`; `openMenu` in `apps/viewer/topology_app.js`). A
still right-click in the scene is reported by the pane (`annotate:context`,
below) and is never a pick.

**The bar over the canvas** holds the play controls, the pose and the view,
and nothing about binding (2026-11-24): in bind mode the sweep's play line,
the model's placement chip and **Display** (the display switches); in sweep
mode the transport, the readouts, the run picker, the point export, the
as-modelled pose with **Go there**, and **Display**. The pane's head names
what is shown and not the mode.

Where a suggestion came from ("suggested · high", "coaxial with …", "same
surface, apart", "like holes on one plane") is said only on its line in
**Suggested**. A face in the set says what it is and nothing of where it came
from; who bound it and whether a suggestion was taken is under **History**.

The set is the pane's (`apps/annotate/app.js`'s `openEdit`, `editClick`,
`editSnapshot`), posted on its tree message as `edit`; the form
(`apps/viewer/views/nav.js`'s `VA.renderFeatureForm`) draws it and posts the
pane's `edit` verbs back. The event schema and the fold are unchanged: every
tick is a shape the writers already wrote (Keep's and Remove's set event, an
Accept's `ratifies`, a Reject, an Unbind's let-go).

**Gone, not hidden:** Correct, Add a face, Remove per face, the feature
body's Unbind row, Pick a face, the mate lines' Take, the group offer bar
(`#an-offer`, `group all|one`), the bind form under the scene in bind mode,
the armed line's states ("adding a face…", "added face N", "not on …",
"reading face …") and the feature body's own marks. Nothing in the tree
writes. A joint row counts its ends ("n of 2").

### What the page does not write (2026-11-30)

Handoff `what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview`,
from Jeff's answer to `docs/strategy/BRIEF_20261125_what_the_retired_bind_bar_held_needs_a_home_or_a_retirement.md`
("ok I think. Orientation should be obvious from the normal vector"). Three
things the bind bar and the feature body wrote have no control on either page,
and none of them was in any event of his log when they went. The
schema, the fold and the writers keep all three, so a record that holds one
still reads.

| what | what it records | how it is still written |
|---|---|---|
| **Flip** | the binding moved to the other end of a dimension whose other end holds nothing: the same faces bound to the other end's feature, and the first taken back (`retracted`) | the pane's `flip <edge> <from\|to> [<topology>]` verb (`cmdFlip` in `apps/annotate/app.js`, through `AnnotateApp.exec`) |
| **a binding's optional fields** | on a `bound` event: `composition_note`, `owner_part` / `owner_path`, `gdt_modifier`, `general_tol_regime` and `note` ("The model", above) | an event file that carries them (`tolerance_stack.feature_identity.FeatureIdentityEvent`, or `AA.buildBoundEvent`'s fields); a tick carries them over from the binding it supersedes (`AA.buildFeatureSetEvent`) |
| **owner not in set** | `verdict: "owner_not_in_set"`: the element's part is not among the loaded parts, so no face here stands for it | an event file (`AA.buildOwnerNotInSetEvent`, or the Python constructor). On the page, a feature whose part has no 3D model has no ✎ and stays open, which says the same without a write |

Which way a bound face points is the face's own: a fitted plane's normal is
its area-weighted facet normal (`tolerance_stack/feature_geometry.py`'s
`fit_plane`), and the mating ranking treats two opposite normals as parallel.
Nothing reads the end a binding was written at (what Flip changed) to orient a
face.

**The drawing wins, on the Preview.** A dimension whose citation is a
drawing's (`traced` or `inferred`) and that has a standing binding at either
end reads one line under its citation in the viewer's Preview: "Bound in 3D;
the value is the drawing's." (`VA.DRAWING_WINS_TEXT`, the record's
`drawingWins` in `apps/viewer/element_record.js`, the ends read through
`VA.boundEdgeIds`). It wears no chip, and no other surface says it.

### A feature's view (2026-12-09)

Handoff `a_suggestion_opens_on_its_own_view`, from Jeff checking a suggestion
on the blade root: "the blade itself has multiple concentric layers (metallic
root, composite etc) and it's all buried inside of a transparent assembly."
Every feature has a **view** -- the camera and what is drawn that show its
faces -- and with **Snap to the suggested view** on, opening its form goes
there, and so does Next. The scope row is
`docs/SCOPE_end_stop_feature_solver.md`'s S15.

**Which view a form opens on**, first that exists: the one saved for the
feature (Save view); the one an agent gave with the surest open proposal the
form lists; the one its faces give (the derived view) -- from the set, else
the surest proposal's faces, else the first suggestion's. A form opened before
any of those faces is read goes to the derived view when they land, unless the
reader has moved the camera meanwhile. Faces a view was framed on that the set
does not hold wear the suggestion colour (scene.js's `view` mark).

**The record** -- one immutable event a file in `data/inbox/feature-views/`,
`joby.tolerance_stack/feature-view/v0`, beside the bindings and never inside
one: re-binding a feature keeps its view, and saving a view rewrites no
binding. Folded latest-wins by `seq`, then log order
(`AA.foldFeatureViews`, `apps/annotate/feature_view.js`; the Python half is
`scripts/feature_views.py`, and `tests/test_feature_views.py` folds one log in
both).

| field | what it holds |
|---|---|
| `feature_key` | `{topology_id, part, node}`, the binding fold's own key for the feature |
| `action` | `saved` (this is the feature's view from now on), `cleared` (back to the suggested one) or `adjusted` (the feature's own settings, below; since 2026-12-10) |
| `settings` | on `adjusted` only, never with a `proposal`: the controls set for this feature alone, whole -- `snap` and `cut` true or false, `others` one of the arm's modes; a key left out follows its default, and `{}` puts every one back. Folded apart from the view: `cleared` leaves them, `adjusted` leaves the view |
| `proposal` | optional: the proposal event the view travels with -- an agent's view, written by `scripts/propose_bindings.py` from a report row's `view`. A view naming a proposal is that proposal's and never the feature's own |
| `view.frame` | `{sha256, occurrence}`: the mesh the view is in, and the recorded occurrence it was looked at on |
| `view.camera` | `{position, target, up, fov, zoom}`, in that mesh's own frame |
| `view.draw` | `part` (the feature's part: `solid`, `transparent`, `wireframe` or `hidden`), `solids` (a look per solid of that part, by `solid_id`), `others` (every other part: `ghost`, `hide` or `wireframe`, the arm's own modes, as on screen at Save; the form's **Other parts** draws them), `parts` (a look per other part, by sha256, wherever its look on screen at Save -- hidden, solid, see-through or wireframe -- is not the one `others` gives it; `AA.viewPartLooks`) |
| `view.cut` | null, or `{point, normal}` in the same frame: everything on the side the normal points to is cut away |

**The frame.** A view is stored in the feature's part frame, with the
occurrence it was on, and drawn through that occurrence's placement as the
scene holds it now. The assembly frame would not survive the re-pose a sweep
makes (the part moves and the camera would stay); the screen would not survive
a resize. A part drawn five times round the hub is looked at on the occurrence
the arm is on. A saved view on another mesh of the part (a swap) keeps its
camera, and its solids are the faces' own. The scene's `up` is the assembly's
(the orbit turns about it); `up` is recorded for a reader that can roll.

**The derived view** (`AA.deriveFeatureView`, the numbers in `AA.VIEW_RULE`):

| the faces | the camera | the section |
|---|---|---|
| face one way (mean normal at least `facing`) | along their mean normal, tilted up `tilt` degrees; a face up or down the orbit's axis `offUp` degrees off it | none |
| wrap one axis (a bore, a pin, a cone) | along the axis from the end away from the part's middle, `offAxis` degrees off it | through the faces' middle, facing the camera |
| wrap several parallel axes (a pattern of holes: normals point at the set's own axis less than `radial`) | the same, `offPattern` degrees off it | none: a cut through a pattern's middle misses its holes |
| neither (a ball) | from the part's middle outward; a ball at its part's middle from a fixed oblique | through the faces' middle |

framed on the faces with room round them, and drawing the solids the faces are
on solid, the rest of their part see-through, and the other parts as **Other
parts** says. Where it was poor when first walked, and what changed, is the
lesson's (`LESSONS_20261209_a_suggestion_opens_on_its_own_view.md`).

**The controls are two layers of one set** (2026-12-10, handoff
`view_defaults_sit_outside_the_binding_menu_and_overrides_inside`, Jeff: "the
settings outside the context menu would control what happens by default when
you enter the context menu ... and then within the context menu, a second set
of controls that are only active with that context menu"). The **defaults**
sit in the pane's Display settings under **When a feature opens**, beneath
**Frame the part being bound** (the two stay apart: Frame turns to the part,
Snap goes to the feature's view and wins where both are on). The **form**
shows the same three controls, in the same words and order
(`AA.viewSettingRows`), the moment it opens, under **View**: each says what it
is for this feature now and changes the scene when pressed. A press there is
this feature's **own** setting: written at once as one `adjusted` event
holding the feature's whole set, marked **•** on the control, and taken back
by its **↺** ("back to the default: on"). A feature's own setting stands
until its ↺; a default switched -- even with a form open -- reaches every
control that is not some feature's own, the open form's included, and never
one that is. While a form is open the scene's right-click menu offers the same
controls as items, each the form control's own press. **This table is the
one statement of the controls.**

| control | the default (Display, **When a feature opens**; remembered) | this feature's own (the form's **View**, the scene's menu) |
|---|---|---|
| **Snap to the suggested view** | off. On: opening a form, or Next onto one, glides to the feature's view; leaving puts the camera back, as Frame does (`view snap on\|off`) | on glides to the view now; off takes the view's drawing down and glides the camera back to where it was when the view was taken (`view set snap on\|off\|default`) |
| **Other parts**: others transparent, only this part, others wireframe | others transparent: how every part but the feature's is drawn while a form is open (`arm others ghost\|hide\|wireframe`) | the same, for this feature (`view set others <mode>\|default`) |
| **Section** | off. On: a form opens cut through the view's own section where it has one (a bore, a ball), else through the point the camera turns about, facing the camera (`view cut on\|off`) | the same, for this feature (`view set cut on\|off\|default`) |
| **Save view** (the form only) | -- | writes the camera and each part's look on screen as this feature's view (`view save`, one `saved` event); its own settings are not part of it |
| **Suggested view** (the form only, when the feature has a saved view) | -- | puts the view back to the one its faces give (`view clear`, one `cleared` event) and glides the camera there, with Snap on or off -- the saved view leaves, and the button with it; its own settings stay. A view gone to by hand with Snap off stays until Snap itself takes it down |

The form's lone **Save view**, which wrote and then showed **Suggested view**
and nothing else, is what Jeff read as a "same view" button that only revealed
another; until 2026-12-10 the Display panel's Other parts and Section acted on
the open form and were the only set.

**Every camera move the app makes is eased** (`scene.js`'s `_moveCamera`): a
fit, a view, Reset view, a camera put back, the orbit point. The direction
turns at an even rate (a slerp) and the speed follows a sine, over
`AA.CAMERA_EASE_MS`, up to twice that for a turn right round. The reader
pressing or wheeling over the scene stops it where it is, so a click is never
held back and picks what is on screen; mid-move `cameraState()` is where the
move is going. Under automation the move takes 0 ms (the suites read where a
camera lands) and `camera ease <ms>` sets it.

**Next walks a run** (`VA.formRun`, `apps/viewer/views/nav.js`): with the
tree's filter on **Unchecked** or **Bound**, every feature that filter keeps,
in the model's order, that can be edited -- each suggestion an agent made, or
each binding of a finished model; otherwise, as before, the unbound features
after this one on its part. The run is taken when the first form opens and
carried by Next, so the form's "3 of 14" counts one run as the ticks go by.
A tick that changes nothing writes nothing, so walking a finished model's
bindings writes nothing. **Next never lets a feature go**: on an empty set over a feature
that holds faces (which the tick reads as a let-go) it opens the next form and
writes nothing. Since 2026-12-10 a feature whose standing faces are on
another mesh of the part opens with their twins as its set, so Next accepts
it like any other; where they do not pair the set is empty and the tick
itself writes nothing either ("A proposal on another mesh of the part is
shown in the form", below).

**A BIND list's pictures** are taken from these views:
`node scripts/bind_list_pictures.mjs --list <BIND list> --root <data root>`
opens each link of the list with Snap on and screenshots the pane, so a
picture is what the link opens.

### Picking a face — how it began (2026-10-29)

Handoff `a_face_is_picked_the_way_cad_picks_it`, from Jeff trying to bind a
joint end from the shell's rail: the pick was buried in the assembly, nothing
said before or after a click whether it would do anything, and a "Go there"
prompt re-flowed the rail. A face is now picked the way CAD picks one.

> **2026-11-23:** the gestures are the form's ("Editing a feature", above),
> and that table is the one statement of them. This one is kept for what it
> says about the pose, the looks and the part; its rows on a click that
> binds, Shift, Add a face, Accept and Pick a different face describe what
> the form replaced.

| gesture | what it does |
|---|---|
| **Pick** on a joint end's row | arms the pick (`arm <edge> <from\|to>`): the sweep goes to the as-modelled pose by itself, the end's part is the action's (below) — the end's other part and the edge's other end are its neighbours, and the rest can be hidden instead of faint (the armed row's toggle, remembered) — the camera frames the occurrence the end's body anchors (with `bind-framing on`; off by default since 2026-12-01), and the row reads "at the as-modelled pose for picking" |
| hover | pre-selects: the face under the pointer gets a yellow wash and its outline, the cursor becomes a crosshair, and the row's state line names it — face number, its surface class in the suggestion engine's words, the fitted radius where there is one |
| hover off the part | nothing pre-selected, the default cursor |
| left-click on a pre-selected face | binds it at that end (a `bound` event; a re-pick supersedes the end's one standing binding), the face takes the bound tint, a toast names the write, the row reads "bound · face N" (reviewer and time on hover), and the pick ends |
| left-click on another part | nothing is written; the state line flashes "not on <part>" and the pick stays armed |
| left-click on empty space | nothing; the pick stays armed |
| left-click on the face already bound at that end | nothing is written; the state line says so |
| left-click on a hole of a pattern, or a face with like faces on its surface that do not touch it | nothing is written yet: every hole of the pattern (each whole, both halves) or every like face is lit, and a bar offers **Take all N holes** / **Take all N** or **Just this one** (`group all\|one`); the pick stays armed until it is answered ("A hole pattern", below) |
| **Shift**-left-click, while any pick is armed | adds the face, with the faces on its surface, to the feature's set -- one event carrying the whole new set, as **Remove** writes -- and the pick stays armed: the line reads "added face N · M faces". On a feature with nothing bound yet it binds, as a plain click does, and stays armed |
| **Add a face** in a bound feature's body | arms the pick in the mode that adds (`arm <edge> <end> <model> <part> add`; the line reads "adding a face to the feature"): the click adds the face and its same-surface faces to the set and ends the pick. A face already in the set writes nothing and says so |
| drag | orbits; nothing is pre-selected or picked (a pick is a release that did not travel — "Binding a face", above) |
| Esc, the row's **Cancel**, `arm off` | ends the pick and puts back what was shown, and where the camera was with `bind-framing on` |
| play, seek, step, the scrubber | end the pick (the pose moves) |
| **back to the sweep** (the bar) | once a pick has ended, returns to the frame the arm moved away from |
| a click on a joint end's **row** | selects it (`inspect feature`): a bound end's face takes the pick tint; a suggested end's face is drawn solid in the suggestion colour, framed, the rest dimmed ("Proposals", below) |
| **Accept** on a selected suggested row | binds the suggested face (`accept`) |
| **Pick a different face** on a selected suggested row | arms the pick as **Pick** does; the click then turns the suggestion down and binds the face clicked |

**How a part looks (2026-11-05).** Handoff
`everything_in_3d_is_transparent_until_an_action_needs_a_face`, after Jeff
found the kinematic study opening with its housings opaque in front of the
mechanism. Every drawn part is translucent until an action names it. There
are three looks (`AA.PART_LOOKS`; their opacities are `scene.js`'s
`PART_LOOK_OPACITY`) and one place that decides which a part has
(`app.js`'s `applyLooks`):

| state | solid | ghost | faint |
|---|---|---|---|
| at rest | — | the parts the study cites (every part, outside a study) | every other part (hidden under the unlit word `hide`) |
| an action in view | the parts it is about | their neighbours | everything else |

The actions, most immediate first — one is in view at a time: an armed pick
(about: the end's part; neighbours: the end's other part and the edge's other
end), the pointer on a candidate row (about: the face's part), a joint end's
row selected with a suggestion (about: the suggested face's part; neighbours:
the edge's other parts), and the edge the page highlights — a grid row
hovered or selected (about: the edge's parts). The pick and a selected
suggestion frame the camera on what they are about; a hover and a grid row
leave it where it is, since the page sends the same word for both and a
camera that moves on hover moves out from under the pointer. Leaving the
action puts the scene back at rest. Unticking **See-through parts** draws the
rest state's ghosts solid; an action still dims what it is not about.

> **2026-11-23:** a suggestion is a line in the feature's form ("Editing a
> feature", above); a click puts it in the set and the tick writes it. The
> shell's tree lists no candidates and has no Take; the rows below are the
> pane's own rail, which no surface shows.

**Taking a suggested face (2026-11-03).** Handoff
`a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there`, after Jeff
found two ends claiming "10 candidates" with nothing lit and no sign of the
agent's pass. Every end with an agent's proposal or the contact engine's faces
lists them, on the kinematic rail, on bind mode's element rows (both ends,
each under its name) and in the shell's mirror of either.

| gesture | what it does |
|---|---|
| **▸** in front of an end's row (an element's row, in bind mode) | opens the end's candidate list under the row; **▾** closes it. The row's own click still selects it. Closed, the row keeps its one line: "suggested · high", "candidates · n" (n is the faces listed, not the ranked pairs), "bound · face N" |
| the list | the agent's proposals first ("agent suggested · high"), then the contact engine's faces in rank order, one row per face, each "face N · <class> · r X mm" over why it is there — "coaxial with the mating bore", "coincident with the mating face", "fits the mating pin", "seated against the mating race", "square to the mating axis" (`AA.CANDIDATE_RELATION_REASONS`, `AA.CANDIDATE_CONTACT_REASONS`). Hover a row for the evidence, or who proposed it and why. The face already bound reads "· bound". A list longer than `AA.CANDIDATES_LISTED` is cut there, with a "show all n" row |
| hover a candidate row | washes that face in the pre-selection's yellow wash and outline on every drawn occurrence of its part (`hover face`); the camera stays. Leaving clears it. The pane debounces it as the shell's pane hover does |
| **Take** on a candidate row | binds that face at that end (`take`; the surest proposal's own row runs `accept`): a face an open proposal names ratifies it, any other face writes `rejected` for each open proposal at the end, then `bound`, superseding the end's one standing binding. A toast names the write and the row reads "bound · face N" |
| **Pick another face…** (last row) | arms the pick on that end, as **Pick** does. In bind mode it selects the element: the pick there is a click in the scene, and the bar asks which end |
| a feature's **suggestion line** in the shell's tree ("suggested · high") | names the surest proposal's face: hovering lights it in the pane (`hover face`), a click turns the pane to it (`camera face`, framed, the pick tint on it), and **Take** beside it accepts that proposal (`accept <edge> <end> <model>`). **Pick a face** stays under it |
| a feature whose **other side is bound** | lists the faces that mate with that side, best first, each "face N · <class> · r X mm" over why it is there: "coaxial with blade bonded assembly, Ø82.55 vs Ø82.51", "against propeller hub, 0.050 mm apart". It opens to the list without being armed; each line lights its face on hover and turns the pane to it on a click, and **Take** binds it (`take <edge> <end> <mesh> <face> <model>`). Where the pane lists rows for the feature, the tree draws those rows and the mates are among them (the list above, after the proposals); the tree lists mates itself only for a feature the pane lists no row for |
| a feature with **neither side bound** (2026-11-19) | lists the contact engine's candidates at every gap edge it is an end of, one row per candidate: a candidate's faces at the feature are one feature, so six faces of a boss read "6 faces · round · r 32 mm" over "fits the mating bore", and **Take** binds them all as one set. It reads like the mates above (hover lights every face, a click turns the pane to them) and each row names its own edge and end; the pane's element list lists the same faces, one row each. A feature the engine has nothing for keeps **Pick a face** alone |
| **Pick** on a side whose other side is bound | arms the pick as always and pre-lights the listed faces in the suggestion colour; the click still takes any face of the part. Ending the pick takes the colour down |

The engine states only the relations above: it has no "parallel" relation, so
no row says one. Every candidate row on the real projection has a reason.

**A suggestion is shown where it is announced (2026-11-15).** Handoff
`a_suggestion_names_its_face_and_the_mating_side_ranks_the_candidates`, from
Jeff's walk: a feature's line said "suggested · high" with only Pick a face
under it and no sign of which face. That is the line a feature gets when the
pane lists no row for it: in sweep mode the run's joints, in bind mode the
open study's elements. A line that says a face is suggested now names it,
lights it and takes it, from the surest proposal (the one its words name).

**The mate ranks the other side (2026-11-15).** Jeff unbound the hub's
blade-1 bore, bound the blade's own seat, and expected the hub to offer the
bores on that seat's axis. A radius cannot do that, because every blade bore
on the hub is the same size. An axis can, once both parts are where the
assembly puts them. So when one side of an interface is bound (the other
part's feature at a node two parts share, or the other end of a gap edge),
both parts' face records are put at the occurrences the open model draws
(`placement_world`, as the scene draws them) and the unbound side's faces are
ranked by `AA.rankMatingFaces`:

- **A round face is on the bound one's axis**, nearest radius first. **A flat
  face is against the bound one**, facing it, within reach of it along the
  plane, smallest gap first. A ball, or a face the classifier calls `other`,
  asks nothing and nothing is ranked.
- **The tolerances are measured** (`AA.MATE_TOLERANCES`, with the population
  in their comment): over v2's bound pairs, the true mate against the nearest
  face that fails the relation.
- **Every pair of drawn occurrences is asked.** A part placed several times
  mates in any of them, so a model that declares a part's one occurrence
  narrows it to that one. Model v2 declares blade 1's, which is how the hub's
  blade-1 bore is told from the other four; on v1, which declares none, all
  five bores mate equally.
- **One ranking, three readers:** the armed pick's pre-lit faces, a joint
  end's or an element's candidate list (after the proposals, before the
  contact engine's faces), and bind mode's colouring, where it runs before
  any relation the part has to itself. It ranks and colours, and writes nothing.
  `scripts/fit_bound_features.py` stays the one place a placement makes a
  number.

- **Which part.** The end node's first-named part with an installed 3D model
  (`AA.pickEndPartIds`), else the edge's. Two-part interfaces named
  "<first part's face> against <second part>" list the face's part first, and
  the hub's blade-1 root bearing bore is picked on the hub even though the end
  is bound through the blade root's edge. For the other two-part nodes the
  order is unverified ("gas-spring bushing in the pitch plate" lists the pitch
  plate first): `docs/issues/ISSUE_20261029_an_armed_pick_assumes_the_face_is_on_the_nodes_first_named_part.md`.
- **The filter is the raycast.** While armed the ray tests only that part, so a
  ghosted part in front of it is looked through, not hit.
- **Not built:** unbinding. A second click on the bound face would retract it,
  but the event schema has no retraction (`docs/issues/ISSUE_20261029_an_armed_
  pick_cannot_unbind_because_the_event_schema_has_no_retraction.md`). An edge
  feature's Pick (two ends, no default between them) still jumps to bind mode
  where one is listed. Since 2026-11-05 no live joint lists one; a
  contributor's Pick jumped too until 2026-11-12, when it was retired with
  the button.

**One row template.** A rail row is the name, one state line under it, then
its actions at the right — at every frame and in either mode. A refused Pick
used to append its reason and a button per end (named after the interface)
*after* the row's Pick; mirrored into the shell's nav those long-named buttons
squeezed the name off the line, which is the re-flow Jeff saw. The reason is
the state line now.

### The rail and the scene point at each other (2026-10-26)

- **One fact underneath: which drawn occurrence a rail subject is.** A body
  (or a link) is drawn at the occurrences its parts were placed at — every
  recorded occurrence for a ground body, the one that earned the placement for
  a moving one, and everything carried inside it (`AA.sweepSubjectOccurrences`
  over the anchoring rows). An occurrence is addressed by its **recorded key**,
  the instance path the extraction wrote, never by its index in a drawn list:
  the scene keeps a key on every drawn node (`placementsFor` and
  `setPartMatrix` hand keys over beside the matrices), so an occurrence stays
  itself whether it is drawn at rest or swept.
- **Hover, row to scene.** The pointer resting on a body, part, joint,
  feature or contributor row lights its thing in one pale hover tint — drawn
  *over* the part, never into its colour buffer, so a picked face keeps its
  tint through any number of hovers (the `hover` verb). A body lights its
  parts at its own occurrences; a part row inside a body, that body's
  occurrence only; a joint, its bead and its bound faces; a contributor, the
  faces bound at its edge's two ends, or the edge's parts where none is
  bound.
- **Picking, scene to rail.** A click in sweep mode selects in the rail at
  any frame (`inspect part`): the part's row inside the body it was picked on,
  and every feature row the face is bound to; a bead selects its joint.
  Selecting writes nothing, so it is not the frame rule's business — binding
  stays gated to the as-modelled pose, and a click away from it still pulses
  the gate line. The pointer resting on a part emphasises its row.
- **Visibility per body.** Each body (and link) row has a checkbox that shows
  or hides the occurrences that body is drawn at and no other
  (`show-body` / `hide-body`): hiding `blade` on P2 hides blade 1 and its
  pitch arm, and the other four pitch arms stay. A part row inside a body is
  scoped the same way. The parts panel's row is still the mesh — every
  occurrence — and says how many (`×5`). Everything a rail checkbox hid comes
  back when sweep mode ends. **A hidden body draws nothing** (2026-11-05): an
  assembly extracts an installation *and* the details inside it as separate
  meshes in one place (the tangential link mount 215175-001 and its machined
  215198-001), so an occurrence on the same assembly path as a hidden one —
  the installation above it, the details below it — is hidden with it,
  whichever part draws it, and so is its as-modelled ghost copy.
- **What defines a joint.** A feature row's second line names its bound face
  (`face 110 of 214698-002`, the sha on hover) or says `no face bound`.
  A gap contributor's alert says the gap and the drawing(s) of the edge's
  parts to read. Contributor rows carry no Pick since 2026-11-12: the row is
  the hidden rail's alone, and the jump to bind mode is the shell row's 3D
  control.
- **A type filter.** Chips above the tree — bodies · joints · surfaces ·
  contributors — hide row kinds from the list. A view filter: what is listed,
  never what is drawn or what the run's context is; remembered per browser.

### Correcting a binding (2026-10-26)

A binding written at the wrong end or on the wrong face is corrected by a new
event, never by deleting a file. A `bound` event may carry `supersedes: <event
id>`, naming an earlier event on the same `(topology, edge)` key; the fold
(`tolerance_stack/feature_identity.py`) hides that event from the key's
`bindings` and lists it under `superseded`, and history keeps it. A `supersedes`
that names a missing event, an event on another key, a later event or a
non-`bound` event fails the projection build naming both ids. Two `bound` events
on one key with no `supersedes` between them are still two faces — the state
the surface has always allowed.

- **The bar lists each standing binding** of the selected element — the
  interface it is at and the face — and, where the transport can write, two
  quiet controls: **Flip direction** (same face, the other interface; offered
  only while that interface has no face) and **Correct this binding** (arms the
  bind form: pick the right face and/or interface, and the write replaces the
  armed binding). Both write one event carrying `supersedes`; fields recorded on
  the earlier binding (owner, modifier, regime, note) carry over.
  > **2026-11-30:** neither control is on the page any more; Flip is the
  > pane's `flip` verb ("What the page does not write", above).
- **History is one disclosure**, "Earlier bindings (n)": date, interface and
  face. No event ids on the surface.
- **Consumers fold the same way.** `scripts/fit_bound_features.py` reads the
  projection's standing bindings, so a superseded binding produces no fit;
  `fits.json` never carries a feature for an event another event supersedes.

### A binding shows where it is made, and is corrected or taken back there (2026-11-12)

Handoff `a_binding_shows_the_moment_it_is_made_and_is_corrected_where_it_is_shown`,
from Jeff's note of that morning: he bound a face and the feature's row opened
to nothing, with no way to correct it; the same face showed under two parts;
bound faces piled up green; and binds "keep getting wiped" on code updates.
Nothing was ever wiped -- the pages read a projection a day old, and on 8000
the tree read none at all. What changed:

- **Unbind is an event.** `verdict: "retracted"` names the standing `bound`
  event it takes back in `retracts` and carries no face. The fold moves that
  binding from `bindings` to `retracted`, and history keeps both, as
  `supersedes` does. Only a standing binding can be taken back: one already
  superseded or retracted, a later one, one on another key, or a missing one
  fails the build naming both ids, and a binding taken back is not corrected
  afterwards (a new pick binds afresh). Human-only, like `bound`. The
  builder's counts line gains a `retracted` figure.
- **A feature belongs to one part.** A node two parts share is two features
  (`<part>@<node>`, `DAG_TOPOLOGY.md`, "The model view"), and each reads only
  its own part's edge ends: a dimension's own `part`, a gap edge's end part
  (the node's first part). Its status mark, its rows and its hover read those
  ends only, so binding the hub's side of the tangential link mount base face
  marks the hub's feature bound and leaves the mount's feature unbound and
  pickable (`VA.buildModel`'s `endsOf` / `bindingsOf`).
- **A feature's body always says something** in the shell's tree, planned
  from the model (`VA.featureBodyPlan`): **bound** is one line,
  `bound · face <id> of <part number>`, which lights the face while the
  pointer rests on it, with **Correct** (arms the pick below on the feature's
  own part; the face clicked supersedes this one), **Unbind** (`unbind`, one
  `retracted` event) and **Flip** where the binding is on a dimension whose
  other end is free (`flip`, a correction with the direction swapped). An open
  suggestion is the pane's candidate rows, as before -- or, for a feature the
  loaded run does not carry, its line and **Pick a face**. **Neither** is
  `not bound` and **Pick a face**, which arms the same pick. While a pick is
  armed at one of the feature's ends, the body is the pick's own line and
  **Cancel**. The twisty is drawn only while the scene is open, and opens to
  one of these.
- **The pick is armed in either mode.** `arm <edge> <end> [<topology>
  [<part>]]` is the gesture table's armed pick ("Picking a face", above),
  with or without a sweep, on any model the projection carries; in sweep mode
  it still moves to the as-modelled pose first. The event is keyed as every
  write is (`identityWriteKey`), on the end the body names: the binding's own
  for Correct, the feature's first own end, or the proposal's end, for Pick.
- **Every standing binding of an open part is marked green, from the
  record** -- this session's and every earlier one's -- and repainted whenever
  a part loads or an event is written (`paintBoundMarks`). Nothing marks a
  face on the accept path alone, so an unbound or corrected face loses its
  mark. **Bound faces**, a box in the top bar's Display group (`bound-faces`),
  hides them; on by default, remembered.
- **A binding that names something gone is said once.** A standing binding
  whose edge no loaded model has (under any of a model's identity ids), or
  whose mesh sha the log does not list as installed, is counted in one line at
  the foot of the tree -- "2 bindings name something that no longer exists" --
  opening to the list (`VA.orphanBindings`). It refuses nothing.

### A feature is bound once, to a set of faces (2026-11-12)

Jeff, 2026-11-10: "agreed, once per feature"; and "we will need to support
multi-surface features". A binding attaches to a part's FEATURE -- the model
view's `<part>@<node>`, keyed under the model whose ids it is
(`tolerance_stack.topology.feature_identity_key`, written on every
feature as `model.features[].identity`) -- not to a dimension's end. The hub's
locating boss is the start of three v2 dimensions, the v2 pilot fit and four
v1 edges; it is picked once and every one of those ends reads it.

- **Old events are read through, never rewritten.** The fold maps each v0
  edge-end event to the feature its end is (`model_view.end_feature`: the end
  node, on the dimension's part or a gap edge's end node's first part). Where
  several land on one feature: the same face stands once; different faces
  that are one surface (`feature_geometry.same_surface`, its thresholds
  measured over six meshes and stated there) stand as one set; anything else
  is a **disagreement** -- shown on the feature ("2 faces disagree", each face
  hoverable, **Keep** on each, and **Pick a face** for when neither is
  right), never chosen silently, and read as a suggestion until a face is
  kept or picked; until then no end of it shows a bound face. An event whose model or edge is gone is an
  orphan, kept in history.
- **A feature-keyed event replaces what was read through.** Once a v1 `bound`
  or `retracted` names the feature, its v1 events alone decide it; the old
  bindings stay in history as `replaced`. A v1 event may answer, correct or
  unbind an old event read through to the same feature -- the one pointer
  that crosses shapes. Two standing v1 bindings that name different sets
  disagree.
- **A pick may take several faces.** Picking one face sweeps in its siblings
  on the same surface that touch it (a cylinder the STEP split into arcs) --
  never a question. Like faces on that surface that do not touch it (two
  seats of one bore, coplanar feet) are lit and offered: **Take all N** or
  **Just this one** (`group all|one`). Since 2026-11-15 a hole of a pattern
  offers the pattern the same way ("A hole pattern", below).
- **The feature body lists a set** ("bound · 4 faces of 213668-002", then
  each face, hoverable, with **Remove**); **Correct** re-picks the whole set,
  and **Add a face** (2026-11-15) adds to it -- the gesture table above.
- **Every reader asks the feature.** The fold's `features` records hold the
  answer; an edge-end reader (the pane's rows, the marks, an Accept) reads the
  end view (`VA.endView`), whose row at an end is the feature that end is.
  Proposals and contact suggestions are keyed the same way (a proposal is a
  v1 event; a contact row's ends carry `feature`), and
  `scripts/fit_bound_features.py` fits one nominal through a feature's set.
- **The served log carries `same_surface`**, the face pairs read through to
  one feature that are one surface, because a page has no meshes' fits. Which
  feature an old event reads through to the page works out from the topology
  projection; `tests/test_identity_fold_is_paired.py` folds one log both ways.

### A feature on a member (2026-11-19)

Handoff `a_link_is_a_machined_part_and_two_bearings_each_two_races`. A model
that reuses another's ids may state a shared node on a part **inside** the part
the other model puts it on (`docs/DAG_TOPOLOGY.md`, "Models"): v2's four link
sphere centres sit on the bearings' outer races, where v1 puts them on the link
assemblies. It is still the other model's feature, so it keeps that model's
key: `tolerance_stack.topology.feature_identity_key` answers
`<source model>:<the source's part>@<node>` -- for v2's outer race,
`vpa_pitch_linkage:pitch_link@pitch_link_lower_sphere_centre` -- and the
projection writes that key as the feature's `identity`. So:

- **A binding made on either model is the one record both read.** v2's outer
  race reads Jeff's bindings on v1's link feature, the same faces, with no
  event written; a bind, Correct, Keep or Remove made on v2 is written under
  v1's key. `scripts/fit_bound_features.py` fits that one record, so the
  centres linkage reads are unchanged.
- **The faces are where they were picked.** Jeff picked each centre on its
  link assembly's mesh, which draws both races; the face is the ball's, the
  inner race's solid, concentric with the outer race's seat to 0.001 mm.
  Nothing re-homes a face onto the race's own mesh.
- **A reader matches the whole key**, never the part alone: an end is a
  feature's when its key (`VA.endFeatureKey`) is that feature's `identity`
  (the annotator's `featureEnds`, `featureAt`). A dimension's end is the
  feature its view row names (`model.dimensions[].from`/`to`), so the link's
  length, a dimension of the assembly, reads at its outer races' centres.
- **A feature the source model does not have** -- every race's own bore,
  cylinder and ball -- is keyed to the finer model, as any new feature is.
- **The viewer's fold reads the same end (2026-11-22).** Until then the
  shell's own fold (`apps/viewer/identity_fold.js`, `endFeatureKey`) keyed a
  dimension's end to the edge's own `part` -- the assembly -- where
  `tolerance_stack.model_view.end_feature` and the annotator name the
  member: in v2 every edge-end reader of the two link lengths found nothing
  there while the outer races' features read the same binding as bound. It
  reads `model.dimensions[].from`/`to` now. And because the face is the
  ball's, a ball centre left unbound beside a bound seat centre sat next to a
  green sphere; **the two ends of a ball joint say on both rows that they
  share a face** (`model.sharesFaceWith`), as do any two features whose
  records hold the same face. Display only; no event is written.

### The shell's structure tree (2026-11-22)

Handoff `the_tree_sits_beside_the_3d_canvas_and_holds_still`, after Jeff's
note of the same day ("the menu jumps to a different scroll position").
The rules this tree keeps (`apps/viewer/views/nav.js`, `VA.navPlan`;
`apps/viewer/topology_app.js`, "the tree holds still"):

- **On screen only with the 3D pane.** With the pane closed the shell's left
  column is the model picker and the studies; the map is the structure view.
  Reopening the pane brings the tree back with the folds and the scroll it
  was left with.
- **One grouping at a time, each thing once.** By part (the default):
  bodies, their parts, an assembly's parts inside it when they move with the
  same body, then features; "Across bodies" lists an assembly in no body
  once, with only its parts that are in no body either. By joint: each body's
  joints, the joints between bodies, then "At no joint"; a feature is listed
  under the first interface it ends. The switch sits beside All / Unbound.
- **A redraw holds still.** The row under the pointer -- or, with the
  pointer off the column, the selected row -- keeps its screen position
  across every rebuild (a paint, a fold, the filter, a write, a pane
  message). A fold moves only the rows below it, easing open and shut over
  `--tree-ease` (none for a reader who asks for reduced motion).
- **A selection opens only the path to its row** -- no body under it, no
  other row's folds -- and scrolls only when the row is off screen, by the
  least that shows it. A feature's body (its Correct, Add a face, Unbind,
  Remove) opens by its twisty. Where the grouping lists no row for the
  selection (an interface by part), the path to the rows it owns opens.
- **One mark per feature**: an empty ring (open), a blue ring (suggested), a
  green dot (bound). A part and a joint count their features bound,
  "n of m"; a body keeps its colour, which is identity.

### Keep settles a disagreement, and any feature can be let go (2026-11-18)

Handoff `a_disagreement_is_settled_by_keep_or_let_go`, from Jeff's note of
2026-11-17: the pitch plate's link bore read "6 faces disagree", Keep "seemed
to do nothing", and nothing let the faces go. In his log one bind had been
written twice (events 0093 and 0094, one seq, 3 ms apart); Add a face wrote a
third plain binding beside them, so two sets disagreed; and each Keep wrote one
more plain binding, which only joined the set it repeated.

- **One event names every binding it replaces.** On a v1 event `supersedes`
  and `retracts` may each name a list of ids where there are several (one id
  stays a string, so every earlier event reads as before). Each id is held to
  the rule one id is -- in the log, earlier, the same feature, standing --
  and a list is never empty, never repeats an id, and is never on a v0 event.
- **Keep, Add a face and Remove write the whole set**, superseding every
  feature-keyed binding the feature holds (`AA.buildFeatureSetEvent`), so the
  feature holds exactly the set written: a Keep leaves nothing disagreeing,
  and an Add over the same pick written twice leaves one binding, not three.
- **Unbind lets the feature go** whatever it holds -- one face, a set, or sets
  that disagree: one `retracted` event naming every binding
  (`AA.buildLetGoEvent`). The disagree body offers it beside Pick a face, and
  an armed body offers it beside Cancel when the feature holds faces.
- **Sets that disagree are a line each**, "faces 1380, 1381" with Keep naming
  the whole set (`keep <edge> <end> <topology> <mesh> <face> [<face> ...]`):
  a set and the same set with a face added share faces, so a face alone
  cannot say which is kept. Single faces read as before ("2 faces disagree").
- **One click writes one event.** An armed click, or a press of the group
  offer's Take, that lands while the last is still being decided or written
  is dropped, and the page reserves every seq it hands out, so no two of its
  writes share one.

### A press that writes says so at once (2026-11-19)

Handoff `a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_it_waits`:
on the pitch plate a Keep took 23 s to reach the disk and 27 s to change the
body, and the only thing that moved meanwhile was the button's focus ring.

- **Every press that writes reads `writing…` and is disabled in its own
  click**: the body's Keep, Unbind, Take, Flip and Remove, a candidate row's
  Take, and the group offer's two answers. While it writes, the body's other
  writing controls wait too. If it was not written, the control reads
  `not written`, the reason on hover, and pressing it again tries again. An
  armed click keeps its `reading face N…` line. The words are the pane's
  `AA.ARMED_PICK_WORDS` and the shell's `VA.FEATURE_BODY_WORDS`, one wording
  (`tests/test_bind_latency_vocabularies.py`).
- **A write does not wait behind the pane opening its model.** The pane runs
  an identity write (`AA.IDENTITY_WRITE_VERBS`) once it has loaded, never
  queued behind the commands posted before it (`ExecQueue.runAfterLoad`).
- **What a write still costs** is one read of the inbox, the first time the
  folder is granted in a page: an event's seq is only in its file, so every
  file is opened once. `window.__writeSteps` is the last write's clock, step
  by step, and `tests/debug_bind_latency_20261119.mjs` prints it per press.

### A hole pattern (2026-11-15)

Handoff `a_pattern_is_bound_as_its_like_faces_and_a_face_can_be_added`, from
Jeff binding the tangential link mount's fastener clocking: the pick took one
hole (both halves, by the sweep above) and nothing offered the others. Jeff:
"select all cylindrical features that are equal in size, and located axially
on the same plane (or nearly the same plane)".

- **What a pattern is.** Two cylindrical faces of one mesh are holes of one
  pattern when they have the same radius, parallel axes, are not one surface,
  have their axis points on one plane normal to the axis, and do not overlap
  (axes more than a diameter apart). Each hole must be whole: its faces on its
  surface go round. `AA.likeHoles` and `feature_geometry.like_holes` say it
  statement for statement; the numbers, each measured over v2's meshes between
  the members and the nearest non-member, are `PATTERN_TOLERANCES` and stated
  there. `tests/test_hole_pattern.py` holds them at those boundaries, pairs
  them with `AA.PATTERN`, and has both readers offer face 744's pattern on the
  installed hub.
- **2026-11-23: the form suggests it.** A click on a hole of a pattern puts
  that hole in the set and lists the other holes as one suggestion line
  ("3 holes", "like holes on one plane"); a click on the line makes them one
  pattern line with the hole clicked. The bar over the canvas below is gone.
- **The pick offered it (until 2026-11-23).** A click on a hole of a pattern lit every hole
  (`AA.surfaceSiblings`' third tier, `pattern`) and the bar reads "N like holes
  on one plane": **Take all N holes** binds every face of every hole in one
  event; **Just this one** binds the clicked hole. A **Take** on a ranked mate
  that is a hole of a pattern (the other side of a bound pattern) offers the
  same bar before it writes. A pattern is read from the hole picked: a hole
  that overlaps one hole of a circle and not the others joins the pattern
  read from those others.
- **The fit says what it is.** A set of holes is never fitted as one
  cylinder: `feature_geometry.fit_face_set` returns surface `hole_pattern`
  (`PATTERN_SURFACE`) with the hole count, the hole radius, the common axis,
  each hole's centre and, when the centres lie on one, the circle's centre and
  radius (`hole_pattern`; three holes always lie on one). Faces of several
  surfaces that are no pattern are `other`, with the reason. The pane reads
  the same fit off its own classes (`AA.holePattern`) and the feature's body
  and the Preview print it in one line: "10 holes Ø5.5 on a Ø240 circle", or
  "... not on a circle". A measurement of a mesh, never a tolerance; a drawing
  callout still wins. `scripts/fit_bound_features.py` writes the pattern
  through the rebuild rail, its centres placed per occurrence.
- **A pattern bound on one side offers the whole pattern on the other
  (2026-11-18).** Handoff `a_bound_pattern_offers_the_whole_pattern_on_the_
  other_part`. Once one side of an interface holds two holes or more, the
  other side's suggestions lead with one row: for each bound hole, the
  cylinders of this part on that hole's axis where the model places both
  parts (`AA.rankOppositePattern`, which asks the mate's own coaxiality test,
  `AA.rankMatingFaces`, hole by hole). Whatever their diameter, and on any
  solid of the mesh. The row reads "10 of 10 holes Ø5, coaxial within
  0.000 mm"; under it, the bound part, the solid when the faces are not on the
  part's own, and the other sizes found on the same axes. Hovering it washes
  every face; **Take** binds the set as one event. A click (or a Take) on one
  of its holes offers the same set in the bar, in place of the like holes.
  - **Several cylinders on one axis** (a counterbore over a through hole, a
    bushing in a bore, the tan link mount's five rings on one set of centres):
    the size that answers the most bound holes is taken; among sizes answering
    as many, the one nearest the bound holes' own. One size, so the set fits
    as a pattern. The other sizes stay their own rows.
  - **Fewer answer than were bound:** the row says "7 of 10" and offers the
    seven; a missing hole is never filled.
  - It reaches the feature body in the shell, the pane's candidate list and
    the armed pick (pre-lit, and the bar). `scripts/propose_bindings.py`
    proposes one face per row and does not carry it.
- **Left alone.** The grid and the DAG show nothing about a pattern's fit,
  and `scripts/propose_bindings.py` proposes no pattern.

### Proposals — an agent proposes, a human ratifies (2026-10-28)

Seven weeks after the surface could bind, nothing was bound, and every node in
the scene sat on a fallback anchor. Jeff, 2026-10-28: agents propose, he
ratifies. So the event stream has two more verdicts. Until 2026-12-02 a human
made every binding; since then an agent's `high` proposal stands until he says
otherwise (the next section):

- **`proposed`** names a face exactly as `bound` does, plus a `confidence`
  (`high | medium | low`), a one-line `basis` (the discriminating fact) and the
  face's `surface_class`. The fold keeps it in a key's `proposals` list, apart
  from `bindings`; whether it also stands on its feature is the feature fold's
  rule below.
- **Since 2026-11-23 the form's tick answers them** ("Editing a feature",
  above): every open proposal the set holds is ratified (one event each,
  since `ratifies` names one), a dismissed one is rejected, and one left
  alone stays open.
- **Accept** writes an ordinary `bound` event with `ratifies: <proposal id>`.
  The fold refuses one that binds any face or end other than the proposed one.
- **Reject** writes `rejected` with `rejects: <proposal id>` and no face. The
  proposal moves to `rejected_proposals`, and that face is never proposed for
  that key again.
- **Who wrote it** is `recorded_by`, now `<kind>:<who>`:
  `annotate-app:<reviewer>` from this app (`AA.CONFIG.reviewer`, hand-edited)
  and `agent:<handoff-slug>` from the CLI. An `agent:` actor cannot write
  `bound` or `rejected`; the schema refuses it. Events from before 2026-10-28
  carry a bare `annotate-app` and still load.

**The one agent write path** is `scripts/propose_bindings.py` (one proposal,
or `--from-report` all-or-nothing). It refuses a missing key, an uninstalled
sha or face, a face on another part than the end's interface, a face whose
shape the end's name rules out, a face rejected before, and an end already
bound or already proposed with that face. Since 2026-12-02 a proposal names
every face of its feature (a split bore's halves, both tabs' bores, a set of
holes): each face of the shape the end asks for, together one surface or one
pattern, else refused. A set that adds faces to an open proposal is a new
proposal, and a tick of it ratifies both. At a node two parts share, the face
must also be on the part whose feature the end is. The shape rule is the suggestion
engine's: its words are Python's (`tolerance_stack/feature_geometry.py`,
`SUGGESTION_RULE_*`), generated into the browser, so the refusal and the
colouring are one rule.

**On the surface — the rail row (2026-10-29).** Handoff
`a_rail_row_with_a_proposal_says_so_and_accepts_it_in_place`, after Jeff
found 4 of 55 proposals on a page he does not use and none on the rail he
does. The rail row is the surface, in both modes and in the shell's mirror:

- **The row says so.** A joint end whose key has an open proposal reads
  **"suggested · high"** (or medium) in place of "no face bound", in the
  suggestion colour, with who proposed it and the basis on hover. An end the
  contact engine ranked and nobody proposed reads **"candidates · n"**, n the
  distinct faces at that end (since 2026-11-03; it counted ranked pairs). A
  bound end reads as bound (bound wins, as the fold says), and a proposal at
  the *other* end of an edge is not a suggestion at this one. Its state is
  `proposed`, which raises no alert. Bind mode's element row (one row per
  edge) carries the same line, naming the surest of the edge's proposals at
  an end nothing is bound at. Since 2026-11-12 a proposal follows its
  feature, so a feature bound through one edge still lists the proposals
  other edges' ends were read through to it; those raise no line.
- **Selecting the row lights the face** (`inspect feature <edge> <end>`): the
  proposed face is drawn **solid** in the suggestion colour on every
  occurrence of its part, the camera frames the occurrence the end's body
  anchors, every other part is dimmed, and the node's hollow marker -- or its
  dot, for a joint's own node, which is anchored at the joint and never gets a
  marker -- is drawn larger. A candidates end lights its top-ranked face as a
  **dashed outline** instead: a ranking, not a claim.
- **Two actions on the selected row: Accept, and Pick a different face.**
  Accept (`accept <edge> <end>`) writes the ordinary `bound` event with
  `ratifies`. Pick a different face arms the pick exactly as Pick does
  ("Picking a face", above); the face then clicked writes `rejected` for the
  proposal and then `bound` for that face, both as the reviewer, in that order,
  in that one click -- and a click on the proposed face itself is an Accept.
  An end with no proposal keeps plain Pick.
- **Where each one is reachable.** The rail lists what its entry lists: from
  the shell's topology row (the whole topology, every edge -- a `goto` with no
  study and no element no longer lands on the first study), every open
  proposal; from a chain study, those on its edges; from a kinematic study,
  those at its joints' ends. Bind mode keeps its bar: selecting an element row
  lists each proposal with **Accept** and **Reject**, and draws the proposed
  face as a dashed outline.

**One write path.** Every answer -- the rail's Accept, an armed click, the
bar's Accept and Reject -- is planned by `AA.planAnswer` and written by one
function in `app.js` (`writeAnswer`); none of them builds an event of its own.
Over HTTP the folder is asked for inside that click, like any write. With the
model layer on, a proposed point is a **hollow marker beside** the node's own
dot; the anchor itself moves only when a human accepts.

### A high proposal stands until Jeff says otherwise (2026-12-02)

Handoff `a_high_confidence_proposal_stands_until_jeff_says_otherwise`, after
Jeff accepted 27 proposals by hand and found every one right (forge note
`20261202T173820_lb9fv7`): "trust any agent's suggestion that is high
confidence by default, and only have me manually verify medium or lower
confidence ... We can still allow me to approve the agent suggestion so we
have record of which have been verified." It replaces the 2026-10-28 rule that
a proposal is never used until he accepts it.

- **What stands.** A feature no human has written any event on -- a bind, a
  reject, an unbind, an owner finding -- whose newest event is an open
  proposal at a standing confidence (`feature_identity.STANDING_CONFIDENCES`,
  `high`) folds **bound** on that proposal's faces. The feature record names
  it in `standing`, holds it as its one entry of `bindings`, and keeps it in
  `proposals`, open. The fitter, the frames and the sensitivities read it
  as they read any binding, with no change of their own. Medium and low stand
  nowhere, and a newer proposal at a lower confidence takes the standing away.
  The rule is `feature_identity.standing_proposal`, and the browser's fold
  (`identity_fold.js`, `VA.standingProposal`) is paired against it
  (`tests/test_identity_fold_is_paired.py`).
- **Jeff's event always wins, in both directions.** Any event of his on the
  feature ends the agent's standing there for good. A proposal on a feature
  he bound is a **suggested correction**: listed in the form's Suggested with
  its why, on the morning list, and never used until he ticks it. A seat two
  parts share is a feature on each part, so the plate's side of
  `piston_body_plate_flange_seat` stands on proposal 0127 while the piston
  body's side is his (0158).
- **Two words, `unchecked` and `checked`** (`VA.BINDING_CHECKS`). The tree
  row of a feature standing on an agent's choice says `unchecked` beside its
  name, and its mark is a ring in the bound colour rather than the dot; a
  checked feature's mark carries `checked` as its title. The form's head says
  either word. **Unchecked** in the tree's filter strip lists those features
  alone, with their count; it is offered while there is one.
- **The tick checks it.** The form opens on the agent's faces, and its tick
  writes the same accept as before (`bound` with `ratifies`), which turns the
  word to `checked`. Every write the page plans answers an unchecked surface
  and never supersedes or takes it back (`AA.humanBindings`): another set
  ratifies the proposal it holds or rejects it when dismissed, and an
  emptied set or **Unbind** writes a reject.
- **The one agent write path allows a suggested correction.**
  `scripts/propose_bindings.py` refuses a proposal naming exactly the faces a
  feature is bound to, and accepts a different set on a feature a human bound.
- **The same surfaces on another mesh are not a correction (2026-12-09).**
  Handoff `the_same_faces_on_another_mesh_are_not_a_correction`: Jeff was
  asked to tick 0192, which named the four boss surfaces he bound in 0162 on
  the design blade, on blade 1's own mesh -- a change the form could not show
  him, because there was none. A high proposal written after every binding
  of his on the feature, whose faces pair one for one with the set he bound
  on another mesh of the part (same count; each face's area and every
  centroid coordinate, in the part's own frame, within
  `FACE_AREA_TOLERANCE` / `FACE_CENTROID_TOLERANCE`, the identity
  tolerance `revalidate` uses), **stands on that mesh without a tick**. The
  record names it in `restating`, holds it first in `bindings` with his
  binding beside it -- so the sensitivities still find a person behind the
  fit -- and its faces are `faces`. `standing` stays empty, so the feature
  reads `checked`. A set that matches in part (a face more, a face fewer, one
  face elsewhere) is a correction, as before. The rule is
  `feature_identity.restating_proposal`; the browser's
  `VA.restatingProposal` is paired against it. The tolerance was measured:
  over every open proposal on a feature Jeff bound, faces that are one
  surface differ by at most 4e-6 (the log keeps six decimals), and the
  nearest pair that is not is 1.9 mm apart.
- **A restated feature is drawn on his faces.** The page draws the mesh
  a part names (the design blade, for the blade root), and the restatement
  is on blade 1's own mesh. So everything that lights, marks or edits bound
  faces by `(sha256, face id)` reads `VA.drawnFaces`: the record's `faces`
  and, for a restated feature, the faces of the binding it restates -- one
  surface, by the rule's premise. The form opens on his set, a tick on it
  unchanged writes nothing, and the hub's hover still lights the blade's
  bore. The fit, the frames and the sensitivities read `faces` alone. (Round
  1 of the review: arming blade 1's mesh instead broke the pitch link's
  framing, and left the drawn mesh's surfaces dark.)
- **A real correction shows what differs.** A proposal on a feature a human
  bound is a correction: its line in Suggested says what it changes
  (`adds 2 · takes out 4`), hovering it washes the faces it adds in the
  pre-selection yellow and the faces it takes out in grey, and taking it
  makes the set the proposal's. On a feature he bound, a set he has not
  changed answers only a proposal naming exactly that set
  (`AA.tickAnswers`): a correction it merely holds -- 0193, four of the
  clocking holes' twelve faces -- is not accepted by a press that changes
  nothing. The tick on a set that has not changed is drawn quiet and only
  closes the form. Every line of the set and of
  Suggested names the solid its faces are on, by number (the meshes carry no
  solid names); hovering a line lights its faces alone.
- **A proposal on another mesh of the part is shown in the form
  (2026-12-10).** Handoff `a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`.
  The form arms the mesh the page draws; faces standing or proposed on
  another mesh of the part are found there by the same fingerprint
  (`AA.twinFaces` with `VA.faceMatches`: each face's twin is the drawn face
  within both tolerances, its own id first where the drawn mesh holds two
  coincident copies -- the design blade's solids 2 and 17 -- else the lowest).
  A set every face of which pairs is shown and taken on its twins, and the
  tick writes **the faces they twin**, so an accept names the very faces
  proposed (an event is on one mesh) -- unless the feature is bound on the
  drawn mesh (the next bullet). A proposal none of whose faces pair is a line naming
  its mesh in everyday words (`on 546293-002 · 2 faces`); taking it re-arms
  the form on that mesh, opened where the assembly records it, with the
  proposal's faces as the set. Standing faces that do not pair leave the set
  without them and a `bound` line naming their mesh, and **the tick never
  lets go of what the form did not show**: on such a form an emptied or
  untouched set writes nothing but what was dismissed (`AA.planEditCommit`'s
  `unshown`). Unbind is the let-go. Measured on the live log: 0189, 0194,
  0190, 0195 and 0196 pair; 0197 and 0198 (blade 1's instrumented link,
  546293-002) do not.
- **An accepted twin stays on the mesh the feature is bound on
  (2026-12-11).** Handoff `an_accepted_twin_stays_on_the_design_mesh`.
  Where the feature is bound on the mesh the page draws, a set every face of
  which twins is written **on the drawn mesh** (`AA.twinPlan`), and the
  accept names each pair it was matched through in `twins` (proposed face
  token -> bound face token). Python's ratification check counts a paired
  face as proposed only when the two fingerprint alike (`face_matches`), so
  the accept still records a human agreeing to the very surface proposed --
  on the design link, which the 2026-10-01 ruling says a pitch link is.
  Bound nowhere, or bound on the other mesh, the set goes where the
  proposal's faces are, as before. The same tick answers every open proposal
  the set holds, itself or by a twin: accepting 0196 also accepts 0010 and
  0013 (face 140 on 213862-002, inside the new set), which read as agreeing
  rather than as a correction that takes a face out.

**The morning list -- `docs/sessions/lessons/BIND_<date>_<topic>.md`.** A BIND
list is what an agent hands Jeff after proposing. From 2026-12-02 it holds the
**medium and low proposals** and the **suggested corrections** (an open
proposal whose faces are not the set he bound, nor -- since 2026-12-09 -- the
same surfaces on another mesh, which stand), each a row with its picture
and its link, the correction whose value moves furthest first. The **high**
ones are counted in one line and not listed: they stand, and the tree's
Unchecked filter is where he reviews them.

## The model in the scene (2026-10-26)

The topology the viewer draws in 2D is also drawn on its parts: a dot at
every node's **anchor** and a line along every edge — the `model` layer, beside
stick / bodies / trail / ghost, on by default in sweep mode and behind its own
**Display** box in bind mode (where it draws the as-modelled pose).
`apps/annotate/model_layer.js` decides every anchor and line; the scene draws.
**An anchor is a place to draw, never a value**: nothing here reaches a
binding, a stack or a fitted nominal.

**Where a node anchors**, in order (`AA.MODEL_ANCHOR_SOURCES`):

1. **The solver's joint point** — a node the run's `geometry.features` name as
   an end of a two-force link (the pitch link's and tangential link's sphere
   centres). Read off the frame unchanged, so those two lines are the stick
   figure's own two points, bit for bit.
2. **Its bound face** — the fitted point of the face a committed binding names
   at that node's end of an edge: a ball's centre, a bore's axis point, a
   plane's centroid (`point`, as `tolerance_stack/feature_geometry.py`'s
   `fit_plane` names it), at the occurrence the node's body anchors. A binding
   with no `direction` binds an edge, not a node, and anchors nothing.
3. **The +X-bias section** of the node's part (`AA.modelPartSection`): the
   part's mesh, at the occurrence the body anchors, cut by the plane spanned by
   the bias and stack axes, through the middle of the occurrence's own box
   along the third axis; the connected cut region furthest along the bias is
   the anchor. A ring round the spindle cuts as two walls and anchors on its
   +X one, never at its centre. Several such nodes on one part are spread up
   the stack axis across the cut's whole height, in the order the part's own
   structural edges run (`from` → `to`) — so a part's linear stack is a
   ladder on its +X side. **A rung's height is its place in the stack, not
   where its feature is**; selecting the node says so.
4. **No anchor geometry** — the part has no mesh, or the plane cuts nothing:
   the node is **unplaced**. Since 2026-11-03 it draws **no dot and no line**
   (it used to sit at its body's frame origin — the assembly origin, for every
   body here — with every edge touching it fanned out of the hub's centre);
   it is `null` in the anchors message, and the bar's head line counts the
   unplaced nodes, their names one hover away.

**A joint is one node** (2026-11-03, handoff `coaxial_ends_share_one_3d_node`;
Jeff: *"just let the entire joint be represented with a single node and split
the components up … in the 2d DAG"*). Over the anchors, `AA.modelJointGroups`
merges the two ends of an edge when their **features** are concentric — two
parallel axes on one line, a centre on an axis, two coincident centres, within
`AA.MODEL_JOINT_ANGLE_DEG` and `AA.MODEL_JOINT_DISTANCE_MM`. Merges chain
across edges, but never fold two axes that only cross into one joint. A
feature is something that places a feature, never a drawing placement: a
run's joint end (`geometry.features` naming a node at `<joint>.point_a/b`,
with the joint's axis when it has one) or a committed binding's round face (a
bore's axis, a ball's centre). A section rung or an unplaced node never merges,
and nor does a flat face: a stack of flat faces is a linear stack, which the
ladder draws. The joint is drawn as **one dot, in world**, at the mean of its
ends where each frame puts them (the solver's end off the frame, a bound face
through its body's pose), so it rides the sweep with the slide. Edges inside a
joint draw no line; an edge leaving it is a world line from the joint's dot.
Selecting any member selects the joint's dot and says so. Every inbound
channel resolves a member to the joint's dot -- the selection, the focus, the
lit set, the anchors message and a grid row's emphasis: the row of an edge
inside the joint draws no line, and it still lights the joint's dot
(`AA.modelEmphasisNodes`). Bind mode has no run, so only a committed binding
can merge there.

**The bias is per topology, authored**: `anchor_bias: {bias: "+x", stack:
"z"}` on the topology document (absent is that default, Jeff's). A value that
is not that shape is the default, with a banner saying so.

**Which occurrence:** in sweep mode the one the run's anchoring matched (a
ground body's first), so the anchor sits on the part the reader watches move;
otherwise the part's first recorded occurrence.

**Lines and frames.** A structural line whose two ends ride one body is drawn
in that body's group, at its as-modelled points, and the group carries the
body's pose — it rides the sweep as the body's mesh does. A joint line (two
bodies) and a link line are recomputed in world every frame.

**The lit set rules the layer.** Edges in the active study's lit set are drawn
at full strength; the rest dimmed or hidden by the shell's word (`model lit
<edge>…` / `model lit all`, `model unlit dim|hide`). Until the shell posts a
lit set, the page's own study stands in: a chain study's selection in bind
mode, the edges an open kinematic study's stops name in sweep mode (the
shell's `VA.kinematicLitSet` also lights a borrowed band's edge, which is why a
posted set always wins). `highlight <topology> <edge>` lights that edge's line
in the accent. No glyphs in 3D; a selected node (`model select node <id>`, or a
click on its dot) draws its section plane and cut region faintly, and a
selected body (`model select body <id>`, or a pick in the scene) its name at
its +X anchor. **In sweep mode a selected node is the rail's end row for it**
(since 2026-11-12): `model select node` selects the first joint row that
lists the node (`AA.sweepNodeEnd`, the same `inspect feature` a click on the
row makes), a selected end row is its node's dot, and `model select clear`
lets a feature row go -- one pane-side selection, which the rail and the
model layer both read. Only a node no joint row names, or a body, is the
layer's own selection there.

## Talking to the shell — the messages (embedded, same-origin only)

| direction | message | sent when |
|---|---|---|
| shell → scene | `{type: "annotate:exec", command}` | the selection follows, a row's 3D control, the model row; `light <json>` with what the page's one resolver says its hover and its selection light (since 2026-11-12, `hover_and_select_light_the_same_things_on_all_four_surfaces_and_nothing_goes_opaque`: the pane draws the two tiers and decides nothing), `highlight` for a selected edge while a run is loaded |
| shell → scene | `{type: "annotate:rail", key, act, index?}` | a gesture on a row of the nav's scene tree |
| scene → shell | `{type: "annotate:result", id, ok, result\|error}` | every exec; ignored by the shell |
| scene → shell | `{type: "annotate:state", mode, topology, study, run, title}` | after an announced verb; `title` names what is shown (the run's mechanism, the study, the topology) and, since 2026-11-24, never the mode |
| scene → shell | `{type: "annotate:context", x, y, face, parts, onPart}` | a right-click that did not travel: where, in the pane's CSS pixels; the face under it (`{sha256, faceId}`, or null over empty space); the parts that mesh is drawn for; and whether the face is on the part an open edit takes faces from. The shell draws the menu (`AA.contextMessage`, `VA.SCENE_CONTEXT_MESSAGE`) |
| scene → shell | `{type: "annotate:tree", mode, armed, armedEnd, armedLine, chips, rows}` | the rail's rendered rows changed, or an announced verb completed; `armed`: a pick is armed, so the shell's Escape cancels it; `armedEnd` (`{topologyId, edgeId, direction}`) and `armedLine`: where, and what the pick says, which the feature body for that end shows |
| scene → shell | `{type: "annotate:identity", projection, installedMeshes, eventIds}` | once the log is read, and after every event the pane writes: its merged record (the log folded, plus this session's events) and every event id it folds. The shell takes it only when it folds every event the shell's own record does (`VA.paneIdentityWins`), so a pane on other data never takes bindings away, and repaints only when it adds one |
| scene → shell | `{type: "annotate:status", word, tone, sentence}` | at boot, and whenever what it can read or write changes (a folder granted at the first bind); the pane header's dot and word (`AA.PANE_STATUS`) |
| scene → shell | `{type: "annotate:anchors", nodes: {<node id>: [x, y] \| null}, edges: {<edge id>: [[x, y], [x, y]]}}` | after a drawn frame whose anchors moved — a camera change or a sweep frame — so at most once per animation frame |
| scene → shell | `{type: "annotate:hover", kind, id, members?}` | the pointer reaches or leaves a model dot; `members` lists every node a joint's dot stands for, and the shell lights each one's DAG dot, grid rows and leader |

`annotate:anchors` is in **CSS pixels of the iframe's own viewport**, rounded
to 0.1 px, so an unchanged scene posts nothing. Every node of the topology is
a key; a node is `null` when it is off screen, behind the camera, hidden, or
has no anchor geometry. An edge is listed only while it is drawn (not hidden
by `model unlit hide`) and both its ends are on screen. When the layer goes
down the scene posts the message once with both maps empty. `model anchors`
posts it at once, unchanged or not, for a shell that dropped its copy (its
pane reopened, or the scene's state changed). Until 2026-11-17 the shell drew
a leader from each lit node's DAG dot to its anchor; those leaders retired
with the rails (`the_map_is_the_only_drawing_and_classic_retires`), and the
shell no longer reads the message. The shell posts
its lit set and its dim-or-hide word whenever either changes, so the
fallback above is what a full page, or a shell that has not yet spoken, sees.

## What this MVP does not build

- **Measurement from geometry.** Explicitly out of scope by the brief's
  decision 1 — 0 of 43 endstop rows were measurement-blocked, so this can
  wait.
- **Cross-part face relations from the shared frame.** Since 2026-10-14 every
  part is drawn where the assembly puts it ("Where a part is drawn", above),
  which retired this entry's earlier form ("parts render side by side at their
  own local origin"). What is still not built is the use of that frame by the
  face suggestions — coincident faces on two bodies suggesting an interface,
  which is what Jeff asked for the placement *for*
  (`ISSUE_20260921_cross_part_face_relations_need_assembly_placement.md`).
- **Automatic supersession / correction events**, the way
  `docs/spec_library/`'s `correction` mode works. v0's fold has no notion of
  "this binding replaces that one" — every `bound` event is a fact that
  stands, and many-to-many absorbs the cases a 1:1 correction model would
  otherwise need. If a real retraction need arrives, it is a schema
  extension, not a redesign.
