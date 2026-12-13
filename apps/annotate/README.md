# tolstack — annotate (`apps/annotate/`)

**Select geometry, tag it with a stack element's identity — no measurement.**
Built by handoff `annotation_surface_mvp` (2026-09-06) to close the gap the
endstop baseline measured: of 43 ground-truth rows, measurement blocked 0 and
**identity blocked 15** — a dimension's value extracts losslessly from a
drawing, but nothing states which physical feature a stack element or
topology edge means. This app is the human-in-the-loop surface that resolves
that: open a study, open a part, click a face, write one
`feature-identity/v0` event (`tolerance_stack/feature_identity.py`).

> **This is the shell's 3D pane, and has no page of its own.**
> `apps/viewer/topology.html` is the one app; it embeds this document in an
> iframe (`?embedded=1`, which only the shell sets) and draws this document's
> rail in its own nav. Opened bare — an old bookmark, a `?topology=…` link in an
> issue — the page redirects to the shell with the selection it names and the
> pane open (`AA.shellUrl`, `commands.js`). The viewer renders projections;
> this pane **writes** — the one write path in this repo's `apps/` tree — and
> needs a File System Access grant with `mode: "readwrite"`, not `"read"`.

## What it does and does not do

- Loads a topology's studies (`data/projections/viewer/topologies.json` —
  the same projection the viewer renders, so this app never re-implements
  `dimension_ref` resolution in JS) and lists a study's elements with their
  current binding state: **bound** / **unbound** / **owner not in set** /
  **needs re-confirmation**. Each row carries its state as a colour and, where
  the state is one a reader has to act on, a single alert badge whose hover
  popup says which in everyday words (handoff
  `flyout_resize_annotator_filter_and_deselect`; it used to print the raw state
  value on the row). A row with nothing wrong shows nothing. The badge's mark
  is a **drawn** triangle, not a `⚠` character, and it is the viewer's --
  `apps/viewer/warning_icon.js`, loaded by `index.html` as a sibling the way
  the transport decision is (2026-09-22; Jeff, of this badge beside the
  viewer's: *"same purpose, just in a different place"*). `AA.warningIcon`
  (`binding_state.js`) is the one caller.
- **Scopes the rail to one element** when it is entered from one — the flyout's
  own case, and any `?edge=` deep link: both panels list that element's own
  features and parts, and a plain **Show all** control lifts it. The verb is
  `filter-element`, below.
- Opens a part's tessellated mesh (`data/meshes/<sha256>/`, lazily — a part's
  geometry loads only when you open it, not the whole set eagerly) and lets
  you click-select a face (raycast + contiguous-vertex-run highlight, reused
  from rotorkit's step_tessellation spike almost unchanged — see `scene.js`).
- Writes a `feature-identity/v0` event into `data/inbox/feature-identity/`
  for a binding, or for "the owner isn't in the part set I have open."
- Lists every installed mesh (`data/meshes/`) in a **parts panel** with a
  show/hide checkbox and an **isolate** action per part (handoff
  `annotate_deep_link_and_part_filter`) — single-part granularity only;
  subtree-level filtering ("hide the whole EPU") needs assembly product
  structure this repo does not have yet.
  The panel groups parts by **context** (in this model / other parts) and its
  checkboxes, the header checkbox, and **Isolate** (a toggle) are the **view**
  — see `docs/ANNOTATION_SURFACE.md`, "The parts panel: context and view".
- Boots from a **deep link** (`?topology=&edge=&study=&isolate=`) with that
  study open, the edge **selected**, the element's part(s) alone in the 3D
  view, and a one-line task instruction composed from the element (it needs
  two faces, bound one at a time; once one end is bound, the end still
  needed by its interface's name) — see "Deep link in" below. How much of
  that a link is allowed to do is the reader's setting, in the rail's **Set
  up automatically** menu.
- **Binds one face per event, and the reader says which end it is** (handoff
  `a_face_pick_survives_an_orbit_and_names_its_end`, 2026-10-21). A face is
  picked on a **click** — a press and release that did not travel — so a
  drag to orbit round the part never clears it. The form offers the
  element's two interfaces **by name** (the topology's own node names) where
  it used to offer a `direction` dropdown reading `from`/`to`; with both ends
  open nothing is preselected and **Bind** stays disabled until one is
  chosen, and once one end is bound it is shown as taken (with its face) and
  the other is preselected. Picking a face for the second end draws a thin
  **leader** in the 3D view to the face already bound, with both interface
  names on it, before anything is written. The stored word is unchanged. See
  `docs/ANNOTATION_SURFACE.md`, "Binding a face: a click, and an end by name".
- Puts the current instruction, this element's controls and a collapsible
  help/settings panel in a **bar across the top of the 3D view** (handoff
  `annotate_hint_bar_and_context_autofilter`, 2026-09-21). It was a 320px
  column to the right of the canvas until then — Jeff, using the annotator
  through the viewer flyout: *"it takes up half of the usable 3d canvas. Make
  it a horizontal divider so it's just a single line at the top."* One line at
  rest; the rest opens only when there is something to open.
- **Suggests which faces could be the feature** when an element is selected
  (handoff `annotate_face_suggestions`, 2026-09-21). A diameter needs a round
  surface and a thickness needs flat ones, so the body fades, the candidates
  are coloured and the current pick is coloured differently — and a muted line
  in the top bar says how far the list was narrowed. See "Face suggestions"
  below for the rules, the geometry and the one narrowing this app cannot do.
  It is **colour only**: nothing selects a face for you and nothing writes an
  event.
- **Does NOT measure, sum, or propose a binding.** A binding is identity, not
  a value source (the brief's decision 6): where an element already carries a
  drawing citation, the detail pane says so in plain words and the drawing
  still wins — this app never supplies a dimension. The suggestion engine
  above does not change that: it reads a face's radius and plane to compare
  two faces with each other, and that number reaches neither a binding event
  nor the screen.
- **Draws every part where the assembly puts it** (handoff
  `parts_sit_where_the_assembly_puts_them`, 2026-10-14): an opened part is
  drawn at every occurrence its `provenance.json` records, at that
  occurrence's `placement_world`, in sweep mode and out of it — the
  tangential link three times, the pitch arm five. A part with no recorded
  position (a standalone STEP) is drawn at its own origin and its panel row
  says so: "no position in the assembly — shown at its own origin". A pick on
  any occurrence binds the part's own `(sha256, face id)`, exactly as before.
  `docs/ANNOTATION_SURFACE.md`, "Where a part is drawn", has the rule.

- **The rail is readable in full.** Every line it clips carries its
  full text on hover; a part row reads `<number> <name>`, the name coming from
  `data/projections/parts/names.json` (`scripts/build_part_names_projection.py`,
  on `scripts/rebuild_projections.ps1`) and the row showing the number alone
  when there is none. `docs/ANNOTATION_SURFACE.md`, "The rail", has the rules.

## Run it

Static, build-free (three.js r169 via a native import map, no bundler — the
workspace's `apps/` convention), but **not launchable by double-click**: a
`file://` page can neither `fetch()` a local binary (CORS; the
step_tessellation spike hit this first) nor write one, so both this app's
reads (mesh binaries) and its one write path need a real transport.

Open the shell on drawing-checker's mount — one server for both apps, and the
shell embeds this pane from the same origin:

```
http://127.0.0.1:8000/tolstack/viewer/topology.html
```

`http://127.0.0.1:8000/tolstack/annotate/?topology=vpa_pitch_linkage` still
works: it redirects to the shell with the pane open on that topology.

### Hacking on the app with no drawing-checker server up

`ops.toml`'s `serve` verb serves the `apps` tree on 8843 — open
`http://127.0.0.1:8843/viewer/topology.html`. Serve `apps`, not one app's
directory: the pane loads files from its sibling (`../viewer/…`, the shared
transport decision below), and the two apps are siblings on the canonical
mount too. 8000 is the surface Jeff uses; 8843 is the dev fallback.

Served by drawing-checker (`http://127.0.0.1:8000/tolstack/annotate/`) or by
any server that publishes the projections, the page **reads over HTTP with no
folder grant** (`storage/http.js`, since handoff
`the_scene_pane_is_one_flyout_that_reads_over_http`): the topology and
kinematic projections, the meshes, and the read set
`scripts/build_kinematic_projection.py` writes beside them
(`data/projections/viewer/kinematic/annotate.json` — the mesh list, the alias
table, the part names and the run list — and each run under `kinematic/sweeps/`),
because a static mount lists no directory. **Writing still needs the folder**:
the first bind asks for it, from inside that click, and every bind after it
writes through the grant. Where no server publishes anything (`ops.toml`'s
serve verb serves `apps\` only), click **Connect folder**, pick the tolstack
repo root (`C:\workspace\tolstack`), grant **read/write**.

| transport | chosen when | reads | writes |
|---|---|---|---|
| HTTP (`storage/http.js`) | the origin answers `topologies.json` as JSON — tried first, any origin | every projection, the meshes, the read set; the feature-identity projection only where served (no drawing-checker mount serves it), else from the folder once granted | through the folder, asked for at the first bind on a local page; on a hosted origin a bind says, in one line, that it is not available |
| folder grant (`storage/fsa.js`) | nothing is served, and the page is local (loopback) | everything, by walking the folder | yes |
| none | nothing is served, and the page is hosted | — | — (the one sentence below) |

Build the projections this app reads first, from the main checkout:

```powershell
venv-win/Scripts/python.exe scripts\build_topology_projection.py
venv-win/Scripts/python.exe scripts\build_feature_identity_projection.py
venv-win/Scripts/python.exe scripts\build_kinematic_projection.py
```

### On a hosted origin that publishes nothing there is one sentence

(A hosted origin that **does** publish the projections — drawing-checker's
bake — reads them like any other and shows the scene read-only; see the table
above.)

The folder grant is offered on **local** pages only — a loopback server like
the one above, or drawing-checker's own local mount. On a hosted origin the
page states one sentence and offers nothing: a visitor reading the intranet
copy has no tolstack repo to grant, so the picker could not work for them
however it were presented, and this app's whole job is to *write* into that
repo. (handoff `surfaces_that_state_something_false`, applying
`apps/viewer/`'s `viewer_transport_honest_hosted` posture. The decision
itself is the viewer's `VA.chooseTransport`, reached through
`AA.chooseTransport` — one rule for both apps, not two. Since 2026-10-28 this
app hands it its HTTP adapter as the `http` candidate, so this sentence is
only what an origin publishing NOTHING gets.)

The sentence is the whole page, not just the top bar. Everything below it —
the element list, the parts panel and the 3D pane — exists to serve the bind workflow, so on this origin none of it
can do anything, and the detail pane's hint (*"Pick an element on the left,
then click a face in the 3D view to bind it"*) actively contradicted the
sentence two inches above it. It is all withheld together, and nothing in it is
wired rather than wired-but-hidden (handoff
`annotate_hosted_page_posture`,
`ISSUE_20260915_the_hosted_annotate_page_still_instructs_the_reader_to_bind_a_face`).
Nothing is latched: the same URL on a loopback server is the ordinary pane below.

No folder handy? The shell's `topology.html?mock=1` runs a small synthetic demo (one
topology, three edges — one bound, one `owner_not_in_set`, one unbound, so the
rail shows all three states at once — and a single synthetic triangle mesh) — writes are captured in memory, never persisted,
and the "Connect folder" button is hidden (mock mode has no transport to
connect).

## The command layer

Every scene/navigation operation the UI offers is a named, text-addressable
verb dispatched through one registry (`commands.js`'s `AA.CommandLayer`,
handoff `annotate_deep_link_and_part_filter`) — the architecture is deliberate:
**the UI is a thin shell over CLI-shaped commands**, because the follow-on arc
is a vision-agent driver operating this surface with vision + text commands
(zoom/pan/rotate/filter/select), not a human mouse forever. The deep link
below and the parts panel are its first two consumers; the shell's
`annotate:exec` message and `window.AnnotateApp.exec(...)` (from a browser
devtools console) are the others, and the shape a future agent driver's own
tool calls would take. There is no command box in the pane.

The parts panel's label said `parts (data/meshes/)` and says `parts with a 3D
model`: a repo path is not a thing a reader can act on.

| verb | does |
|---|---|
| `open-part <mesh-id\|part>` | loads a mesh (sha256 or its `provenance.json` `part_id`) and shows it |
| `show <part> [<body>]` | same as `open-part` — a part never opened is opened and shown; with a body (sweep mode), shows only the occurrence(s) that body is drawn at |
| `hide <part> [<body>]` | hides an open part (`.visible = false`; not unloaded, so re-showing is instant); with a body (sweep mode), only the occurrence(s) that body is drawn at |
| `isolate <part…>` | shows only the named part(s), hiding every other open part; opens any not yet loaded; frames the camera on them. `isolate off` puts the view back exactly as it was before the first isolate or ghost — the panel's **Isolate** button is this toggle |
| `isolate parts <part…>` | the viewer's study filter (handoff `every_study_opens_in_3d_showing_only_its_parts`): the named parts ghost, every other installed part faint — hidden when the page's `model unlit` word is `hide` — and the named set framed; nothing is solid until an action names it (`docs/ANNOTATION_SURFACE.md`, "How a part looks"); none with a mesh says so in the head line. Answered once the named parts are open; the faint rest loads after, giving way to every command posted meanwhile (`window.__sceneContext` says how many are left). Undone by `isolate off` |
| `scene-view` | read-only: every open part and whether it is visible and ghosted, for a driver or a check to read the scene back |
| `ghost <part…>` | `isolate`'s translucent twin (handoff `study_3d_flyout`): shows only the named part(s), rendered ghosted, so opaque `mark-face` overlays trace a chain over them. `ghost off` is `isolate off` |
| `show-all` / `hide-all` | draw or hide every part in the model (the panel's header checkbox, which is unchecked, checked or mixed to match the rows below it) |
| `context add <part…>` / `context remove <part…>` / `context reset` | which parts are **in the model**, as opposed to drawn: the topology's or study's parts (a run's bodies in sweep mode) plus what you add, minus what you remove. Never changes what is drawn; choosing another topology or study resets it, and the view with it |
| `mark-face <part> <face_id>` | renders one face as an opaque overlay — additive (a trace marks several), and unlike `select-face` it never touches the pick state |
| `trace <topology> [study]` | the **scope-level** 3D view: selects the topology (and the study, when one is named), shows only that scope's parts — translucent while `transparency` is on — and marks every feature-identity-bound face in the mark colour. With no study the scope is the whole topology. Leaves sweep mode first, as `goto` does. Missing meshes and unbound edges degrade to the honest absent states, reported in the banner |
| `camera reset` | frames every currently-visible open part |
| `camera frame <part…>` | frames the named part(s) (or the visible ones, with no args) |
| `select-face <part> <face_id>` | picks a face by id — the non-mouse equivalent of clicking it |
| `highlight <topology> <edge> [from\|to]` / `highlight clear` | tints the face that edge's binding names (with `from`/`to`, only the binding at that end of the edge — the sweep rail's node features), if its part is open in the scene — what the viewer's 3D pane posts while the pointer rests on that edge's row. Opens, picks and writes nothing, so it works in sweep mode too. An unbound edge, or one whose part is not open, tints nothing and says why on `window.__lastHighlightNote`, never the banner; `clear` takes the tint down and gives a picked face its tint back |
| `deselect [face\|element\|all]` | `select-face`'s and `select-edge`'s undo (default `face`): drops the pick AND its tint together, which is the pair that used to disagree. Clearing nothing is not an error — this is the undo of a mis-click |
| `filter-element [<edge or node id>]` | scopes the left rail — element list *and* parts panel — to one element's own features; with no argument, lifts the filter. `goto` runs it for you when it arrives at an edge |
| `select-topology <id>` / `select-study <id>` / `select-edge <id>` | the three steps `goto` composes, addressable one at a time |
| `goto <topology> <edge> [study]` | the deep link's own boot command: selects the topology, the study (named, or the first one whose selection carries the edge), and the edge — then scopes the rail to that edge (`filter-element`) and shows only its part(s) in 3D. Each of those three steps is gated by its `auto-filter` switch; the edge itself never is. An arrival is a bind-mode arrival: in sweep mode it leaves first (`sweep off`'s restore) |
| `auto-filter <topology\|study\|part> <on\|off>` | one step of an arrival, on or off — a stored setting; the verb is its only switch. Turning `part` off lifts the current scope at once; turning it back on re-applies the last arrival |
| `transparency <on\|off>` | renders bodies translucent (or solid), for both entry shapes, applied to what is on screen now as well as remembered — the top bar's **See-through parts** box |
| `suggest` | colours the faces that could be the selected element's feature (handoff `annotate_face_suggestions`): fades the bodies carrying them, draws each candidate in the suggestion colour and the current pick in the pick colour. Recomputes every time, because the element, the pick and the bindings all change under it. Never gated by the setting below — a verb typed by hand does what it says |
| `auto-suggest <on\|off>` | whether selecting an element runs `suggest` — the top bar's **Suggest likely faces** box. Applied to what is on screen now as well as remembered; turning it off puts the bodies back to whatever `transparency` says |
| `frame-contact <edge> [rank]` | frames the camera on one of a gap edge's touching face pairs (handoff `an_interface_suggests_the_faces_that_touch`; rank 1 when omitted) and colours its two features in the contact colour — what a click on the bar's **Faces that touch** list does. Selects nothing and writes nothing |
| `help [on\|off]` | opens or closes the top bar's help/settings panel; no argument toggles |
| `sweep <run-id\|latest\|off> [kinematic study]` | loads a published `linkage-sweep/v1` run out of `data/inbox/linkage-sweeps/` and puts the app in **sweep mode** (below); `latest` takes the newest, `off` leaves and restores the scene. Refuses anything that is not that schema, naming the schema it found. A kinematic study's id, as the second word, adds that study's contributors to the rail |
| `play` / `pause` | starts and stops playback. Space does the same |
| `speed <0.25\|0.5\|1\|2\|4>` | playback rate; a trailing `x` is accepted |
| `seek <mm\|#index>` | moves the scrubber — a driver value in the run's own unit, or `#` and a point index. Clamped at both ends, never extrapolated |
| `step <±n>` | moves by whole points from the nearest one. The arrow keys do the same |
| `loop <off\|on\|pingpong>` | once, repeat, or out and back (the default) |
| `inspect <joint\|contributor> <name>` / `inspect part <mesh> <face> [<body>]` / `inspect feature <edge> [from\|to]` / `inspect clear` | the sweep rail's selection, in sweep mode only: a joint's bead is drawn larger in the pick tint; a contributor tints its feature's bound face — both ends, for a length. `part` is a face picked in the scene, at any frame: its row is selected inside the body it was picked on (that body opened), and so is every feature row the face is bound to (their joint opened). `feature` is a joint end's row clicked: a bound end is tinted like a contributor; an end with an agent's open proposal has the proposed face drawn solid in the suggestion colour on every occurrence of its part, the node's hollow marker emphasised, the camera on the occurrence the end's body anchors and every other part dimmed; an end with only contact candidates has the top one's face outlined dashed. Writes nothing; `clear` lets it go |
| `light <json>` / `light clear` | the viewer page's ONE light, drawn here (handoff `hover_and_select_light_the_same_things_on_all_four_surfaces_and_nothing_goes_opaque`, 2026-11-12): one word of JSON, `{hover, select}`, each null or `{own, touching}` tiers of `{parts, nodes, edges, faces}` ids -- what the page's resolver says its hover and its selection light. The pane decides nothing about what lights; it draws the two tiers: an own part glows and keeps its resting look, a touching part ghosts, every other open part goes faint; an own face is overlaid harder than its part, a touching face fainter; own nodes and edges are the model layer's emphasis. The hover's family is the pale hover wash, the selection's the pick orange. Either mode. Replaces what the page used to post as `hover part\|body\|feature` and as `highlight` while the pointer rested on a row. Writes nothing |
| `hover <body\|joint\|contributor> <name>` / `hover part <mesh> [<body>]` / `hover feature <edge> [from\|to]` / `hover face <mesh> <face>` / `hover clear` | what a sweep-rail row lights while the pointer rests on it, in one pale hover tint drawn over the part (never into its colours, so a picked face keeps its tint): a body's parts at the occurrences the mechanism draws them at; a part at its body's occurrence (every occurrence with no body); a joint's bead and its bound faces; a feature's bound face; a contributor's bound faces at both ends of its edge, or its edge's parts when none is bound. Sweep mode only, except `face`: a joint end's candidate row (handoff `a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there`), in either mode, draws that face in the armed pick's pre-selection wash and outline on every drawn occurrence of its part and leaves the camera where it was (in bind mode a part not yet open is opened first); `clear` takes it down too. Writes nothing |
| `show-body <body>` / `hide-body <body>` | a sweep-rail body's (or link's) checkbox: shows or hides every occurrence that body is drawn at and no other — hiding `blade` hides blade 1 and its pitch arm, never the other four. Put back on leaving sweep mode |
| `arm <edge> <from\|to> [<topology> [<part>]]` / `arm off` / `arm others <ghost\|hide\|wireframe>` | opens the feature's edit (since 2026-11-23: a click in the scene puts a surface in the set or takes it out, and only `edit ok` writes); before that, a sweep-rail joint end's **Pick**, and since 2026-11-12 the shell's feature body's **Pick a face** and **Correct**, in either mode and for a feature the loaded run does not carry (`<topology>` the model the edge is on, `<part>` the feature's own part, armed first; outside sweep mode there is no pose to move) (handoff `a_face_is_picked_the_way_cad_picks_it`): moves the sweep to the as-modelled pose itself, draws that end's part solid, its neighbours (the end's other part, the edge's other end) ghost and every other part faint (or hidden — `others`, remembered), frames the occurrence the end's body anchors (only with `bind-framing on`, since 2026-12-01), and narrows the raycast to that part. A hover pre-selects a face and names it, lit on the occurrence under the pointer alone; a click binds it at that end (superseding the end's one standing binding, if any), shows a toast and ends the arm. On an end with an agent's open proposal (the row's **Pick a different face**) the click answers it: the proposed face itself is an accept, any other face writes `rejected` for the proposal and then `bound` for the face. `off` (or Esc, or the row's Cancel, or any transport verb) ends it and puts the scene back, and the camera with `bind-framing on`. The gestures are `docs/ANNOTATION_SURFACE.md`, "Picking a face" |
| `unbind <edge> <from\|to> [<topology>]` | the shell's feature body's **Unbind** (handoff `a_binding_shows_the_moment_it_is_made_and_is_corrected_where_it_is_shown`): one `retracted` event per standing binding of the feature that end is, naming it in `retracts` (since 2026-11-12 a binding is the feature's, so every end that uses it is unbound at once). The fold hides the binding and history keeps both; the shell's tree and this scene's marks change at once |
| `flip <edge> <from\|to> [<topology>]` | the feature body's **Flip**: the end's feature's binding belongs to the edge's other end. A feature-keyed binding is bound on the other end's feature with the same faces and taken back here (two events); an edge-end one is corrected with the direction swapped. Refused when the other end already has a face |
| `keep <edge> <from\|to> <topology> <mesh> <face>` | the feature body's **Keep** on a feature whose faces disagree (handoff `a_feature_is_bound_once_to_a_set_of_faces`): the disagreement group holding that face is written as the feature's one binding (`feature-identity/v1`); every face read through to it before stays in history |
| `drop-face <edge> <from\|to> <topology> <mesh> <face>` | the feature body's **Remove** beside one face of a set: the feature's binding again without that face (a correction of its feature-keyed binding). The last face is refused -- that is an unbind |
| `edit <take\|drop\|dismiss\|click\|ok\|state> [<arg>]` | the shell's feature form (handoff `editing_a_feature_opens_its_form_where_the_tree_was`, 2026-11-23), on the edit an `arm` opens: `take <key>` moves a suggestion line into the set, `drop <key>` takes a line out, `dismiss <proposal id>` turns a proposal down at the tick, `click <face>` is a scene click by face id (a surface in or out), `ok` is the tick -- ONE event holding the whole set (plus a `rejected` per dismissal and one more `bound` per further proposal the set answers), nothing when nothing changed -- and `state` returns the form's snapshot. The X is `arm off` |
| `bind-framing [on\|off]` | the Display panel's **Frame the part being bound** box (2026-12-01): on, an `arm` frames the occurrence the end's body anchors and `arm off` puts the camera back; off, neither moves the camera, and a part the arm opens does not frame the scene. No argument toggles. Off by default, remembered |
| `view snap [on\|off]` / `view cut [on\|off]` / `view set <snap\|others\|cut> <value\|default>` / `view show` / `view save` / `view clear` / `view state` | a feature's view (2026-12-09, `docs/ANNOTATION_SURFACE.md`, "A feature's view", whose table is the one statement of the controls): `snap` and `cut` are two of the DEFAULTS, the Display panel's **When a feature opens** (both off by default, remembered; the third, **Other parts**, is `arm others <ghost\|hide\|wireframe>`), which an open form follows wherever the feature has no setting of its own; `set` is the open feature's OWN setting (its form's control), written at once as one `adjusted` event, `default` taking it back (since 2026-12-10); `show` goes to the feature's view now; `save` writes the camera and each part's look on screen as the feature's view and `clear` puts it back to the suggested one (each one event in `data/inbox/feature-views/`); `state` is what a harness reads. `camera ease <ms>` sets how long an app camera move takes |
| `bound-faces [on\|off]` | the top bar's **Bound faces** box: every standing binding of an open part marked green from the record, or none; no argument toggles. On by default, remembered |
| `accept <edge> <from\|to>` | a selected suggested row's **Accept** (handoff `a_rail_row_with_a_proposal_says_so_and_accepts_it_in_place`), in either mode: the surest open proposal at that end, written as an ordinary `bound` event with `ratifies` naming it, recorded as this reviewer, superseding the end's one standing binding if it has one. The bind bar's Accept and Reject write through the same path |
| `take <edge> <from\|to> <mesh> <face>` | a candidate row's **Take** (handoff `a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there`), in either mode: that face bound at that end through the same answer path as an armed click — a face an open proposal at the end names accepts that proposal, any other face writes `rejected` for each open proposal there and then `bound`, superseding the end's one standing binding; the face already bound there writes nothing. Ends an armed pick first. The surest proposal's own row runs `accept` instead |
| `layer <stick\|bodies\|trail\|ghost\|model> [on\|off]` | what is drawn; no argument toggles. The same five as the **Display** boxes in sweep mode, written from one vocabulary. `model` is the one bind mode takes too (its own **Display** box, off by default there, on in sweep mode) |
| `model lit <edge>...` / `model lit all` / `model unlit <dim\|hide>` / `model select <node\|body> <id>` / `model select clear` / `model anchors` | the model layer: which edges are the active study's lit set (posted by the shell; until it posts, the study this page shows), what the rest does, and which node or body shows why its anchor is where it is — the section plane and the cut region, faintly, and a body's name at its +X anchor. A click on a node's dot selects it. In sweep mode a node selected is the rail's end row for it (`inspect feature`, the first joint row naming the node), and `model select clear` lets a feature row go: one selection. `model anchors` posts the anchors message now, for a shell that dropped its copy. Writes nothing |

`resolveMeshIdentifier`/`planIsolate` (the pure identifier-resolution and
isolate state-transition helpers) and the tokenizer/dispatch registry itself
are DOM-free (`commands.js`) and covered by `run_tests.cjs`; the handlers
(`app.js`, closing over `state`/`scene`/`storage`) are exercised through
`?mock=1&autotest=1` and manual use, the same split `binding_state.js` already
draws between logic and wiring.

## Face suggestions

Handoff `annotate_face_suggestions` (2026-09-21), promoting arc 3 of
`dispatch/docs/strategy/drafts/DRAFT_annotation_roadmap.md`. Jeff: *"you can
greatly narrow it down (diameters require cylindrical surfaces, flanges require
planar surfaces, etc), so we could display the body as transparent and then use
a different color for suggested surfaces, and another color for currently
selected surface (if any). If one half of an interface is already defined (in
the adjacent 3d part) you can narrow it down further, by suggesting coaxial
cylinders or coplanar/parallel planes etc."*

**The fence: a suggestion is a proposal in the UI and never a binding.** The
engine colours candidates. It never selects one, it never writes an event, and
a binding is still a human-ratified `feature-identity/v0` event through the
same write path. Nothing here is a value source either — it compares one face's
radius with another's to decide whether they could mate, and that number goes
nowhere but the comparison.

### What is classified, and how well

`face_geometry.js` reads a face's own triangles and answers **planar**,
**cylindrical**, **spherical** or **other**. A plane is facet normals that are
parallel and vertices that lie in one plane; a cylinder is facet normals that
all lie in one plane (so the direction they never point in is the axis) plus
vertices at one radius over a wide enough arc to place that axis; a sphere is
vertices at one radius from one centre, on a face that is a *patch* rather than
a single band. A face whose facets miss the cylinder's plane (short triangles
at a trimmed edge tilt by degrees) and that is no sphere is still a cylinder
when its *nodes* sit on one to the float32 resolution of its coordinates —
the nodes are on the surface exactly, the facets only approximately
(`feature_geometry.py`'s `cylinder_node_ulps`). Everything else is **other**, which is a first-class answer and
not a near miss: a cone, a torus, a fillet along a curved edge and a swept blade
surface all land there, and a face there is suggested for nothing.

**The order the three are asked in is the answer, and it is not negotiable.** A
face tessellated as one band of quads is two coaxial circles, and any two
coaxial circles lie on one sphere *exactly* — so a cylinder band, a cone band
and a real spherical band all fit a sphere to machine precision and their
residuals rank nothing. The more constrained shape is asked first, and a band is
refused on its shape rather than on a number. (A sphere joined the set on
2026-09-30: a pitch link's length is the distance between two spherical-bearing
**centres**, and until a sphere could be read there was no centre to offer.)

The words themselves are not written in this app at all. They come from
`tolerance_stack/feature_geometry.py` — the Python half of this file, which
fits the same three surfaces so that a committed binding can become a nominal
for a solver — through the generated vocabulary module. The *thresholds* live in
both and are paired by `tests/test_feature_geometry.py`, so one tightened and
not the other is red rather than a reader and a solver disagreeing silently.

Measured hit rates over every installed mesh, the thresholds that produced them
and what the remaining **other** actually is are in
`docs/sessions/lessons/LESSONS_20260921_annotate_face_suggestions.md`. The
`[real]` tier re-measures on every run and fails if the rate collapses, so the
number in that lesson is not a claim that decays.

### The narrowing rules

Two tables in `suggestions.js`, both declared rather than scattered:

1. **`AA.SUGGESTION_RULES`** — which *kind* of surface the element's own words
   ask for, one row per surface class, first hit winning. The **interface**'s
   name is asked before the dimension's, because the thing being bound is the
   interface: `cotter-pin hole centreline` and `bolt-head bearing face` are two
   ends of one joint and want different surfaces, and the dimension name that
   spans them (`cotter-hole centreline to bolt point`) cannot tell them apart.
   An element whose words say nothing gets no suggestion and the ordinary view
   — deliberately, and the rule table's own comment says which words were left
   out for being ambiguous and why.
2. **`AA.NARROWING_STAGES` / `AA.NARROWING_RELATIONS`** — how much further a
   face already bound nearby narrows it:

| stage | what has to be known | planes | cylinders | spheres |
|---|---|---|---|---|
| `surface_class` | the element's words name a kind of surface | every flat face on the part | every round face on the part | every ball-shaped face on the part |
| `same_part_relation` | a face on **this** part is bound at the other end of the dimension, or at the other half of this interface | parallel to it | coaxial with it | *nothing* — see below |
| `mating_fit` | a face on a **different** part is bound at this interface | *nothing* — see below | radius matches it | radius matches it |

### The two narrowings this app cannot do, and why

Both are fences rather than gaps waiting to be filled in, and both are the same
fence seen from two sides.

`same_part_relation` has no answer for two **centres**, because the
suggestion engine reads each part once, in its own local frame, however many
times it is fitted in the assembly. The pitch link is exactly that case: its
two joint centres are two instances of one MS14101-3, and a binding names the
part's face, not one instance of it. (Since 2026-10-14 the two instances are
*drawn* apart, at their own occurrences; `scripts/fit_bound_features.py` is
still where their centres come apart as numbers.)

`mating_fit` has no answer for two flat faces, for the same missing frame. The
parts are drawn in the shared assembly frame (see "What it does and does not
do", above), but the engine still compares each part's faces in that part's
own frame, so a plane's normal and offset on one mesh mean nothing against
another mesh's. Coplanar and parallel are unaskable across two parts, and the
surface says so in plain words instead of computing a coplanarity it cannot
support.

Exactly one relation survives having no shared frame, and it is the reason
`mating_fit` exists at all: two mating cylinders have the **same radius**,
because a radius is a property of one face rather than of a pair of frames.
Measured on the live pitch-link joint — the NAS6403U11D bolt's full-diameter
shank reads 2.4065 and the 214820-002 bushing's bore 2.4130, which is the
0.27% that a fit looks like, and it narrows the bolt's eight round faces to the
four that are the shank.

Reading the placements the scene now applies into the engine — coincident
faces on two bodies suggesting an interface, which is what Jeff asked for the
placement for — is the named next step, filed rather than assumed:
`docs/issues/ISSUE_20260921_cross_part_face_relations_need_assembly_placement.md`.

### What it looks like

While an element has suggestions: each candidate is an opaque overlay in the
suggestion colour, and the face you have picked is an opaque overlay in the
pick colour. All three overlay colours live in one
block in `scene.js`, keyed by what the overlay claims (`bound` / `suggested` /
`picked`), and the suggestion colour is the shared `--accent` from
`apps/viewer/style.css`'s `:root` — whose declared job is "this, and not the
others", which is what a candidacy says. It is deliberately **not** a state hue:
red/amber/green mean provenance and a verdict in both apps
(`docs/DESIGN_TYPE_AND_COLOUR.md`), and a suggestion is neither.

**Nothing suggested renders the ordinary view**, not a faded ghost with no
marks on it — a body lit up about nothing is worse than a body left alone.

**Translucency has one owner, and it is not this feature.** A candidate can be
a bore's inner wall, which is behind the part, so the first build of this faded
the suggested body unconditionally. The browser tier caught what that costs:
with suggestions on, unticking **See-through parts** did nothing a reader could
see, because the suggestion display faded the body again immediately. A control
that does nothing is worse than a body you have to rotate — so the suggestion
display asks for whatever `transparency` says, which is on by default. A reader
who turns it off has said they want solid bodies, and gets them, with the
candidates still coloured on every face they can see.

## Sweep mode — playing back a solver's answer

Added 2026-10-01 (handoff `kinematic_sweep_animation`). The model, the frame
rule and the occurrence rule are in `docs/ANNOTATION_SURFACE.md`'s "Sweep
mode"; this is the operational half.

**It writes nothing.** `storage.writeFeatureIdentityEvent` is not reachable
from any of it, and face picking is switched off outright away from the
as-modelled pose. The one line saying so — where that pose is, with a button
that goes there — is the gate line under the bar; a refused click pulses it.
Opening a run selects the topology it names, and a topology with no study
lists all of its edges.

`sweep latest` (or `?sweep=<run-id>`) reads a `linkage-sweep/v1` run out of
`data/inbox/linkage-sweeps/` — published there by `C:\workspace\linkage` —
and turns the bar into three rows: what you are looking at (the run, and
**where its geometry came from**, in words), the transport and the draggable
bar along the driver, and the solver's own numbers at the point nearest the
handle. Space plays and pauses; the arrow keys step one point; Home and End
jump to the ends. `prefers-reduced-motion` steps whole points instead of
animating, the same answer the viewer gave.

Hovering a joint bead says what the joint is, and for a two-force member its
length and the spin-free convention its pose was reconstructed under — read
out of the artifact rather than re-worded. A tooltip and not a legend: a
legend is permanent chrome for a question asked once.

**`latest` is the newest run by its own `ts`**, tie-broken by run id — on the
FSA adapter, the in-memory one and the browser check's harness alike, all
through `AA.orderSweepRuns`. The bar's first line names the run's mechanism in
words, and when more than one run is published a picker beside it switches
between them (each named by mechanism and publication time), through the same
`sweep <run-id>` verb.

**What moves and what does not.** Parts a run's bodies and links own move with
their pose, and so does everything recorded *inside* one of their matched
occurrences — the pitch plate's bushings are separate meshes, opened and
carried with the plate. Every other opened part sits still where the assembly
puts it, and the bodies disclosure lists those parts under **Not moved by this
run**. A body naming a part with no installed mesh keeps the "no 3D
model" state. Leaving sweep mode puts every part back where the assembly puts
it, with the visibility and see-through state it had.

### Trying it with no data at all

`?mock=1&sweep=synthetic-demo-sweep` needs no folder grant, no published run
and no installed mesh. Its run is a **synthetic** crank-slider solved in
closed form in `fixtures.js` — a real mechanism, so `|A − B|` genuinely holds
across the sweep and the surface demonstrates the verification rather than
miming it — and it says it is synthetic in its own run id and mechanism name,
because nothing about it is a measurement of anything. One of its points is
deliberately marked unconverged so the warning treatment has something to
draw.

### The browser check — `run_browser_check.mjs`

```
node apps/annotate/run_browser_check.mjs
node apps/annotate/run_browser_check.mjs --real <run-id>
node apps/annotate/run_browser_check.mjs --shots docs/sessions/lessons/assets
```

Real headless Chrome through `playwright-core`, the same infrastructure and the
same non-negotiables as `apps/viewer`'s TRUTH tier (forge CONVENTIONS.md §7).
This does not contradict "browser automation is not run on this machine" above:
that rule is about driving **Jeff's own live session**, which a headful run
hijacks, and nothing here touches one.

The default pass runs against `?mock=1` and needs nothing; it is one suite of the
whole browser tier (`scripts/run_viewer_browser_tests.mjs`, since 2026-12-01).
`--real <run-id>` stays hand-run:
runs the same page against a published run and the real mesh store; that
pass swaps the in-memory adapter's *read* methods for fetches over the test
server — a harness, not a transport, and it proves nothing about FSA. (It
predates the HTTP transport; the viewer's TRUTH tier drives the real one on
drawing-checker-shaped mounts, "the scene pane reads over HTTP".)
`--shots` writes the screenshot evidence; it is **dark only**, because both
apps render one theme by decision and no mechanism for a second exists
(`docs/DESIGN_TYPE_AND_COLOUR.md`, "One theme").

### What it measured, 2026-10-01

Against `vpa-pitch-p1-20261001-203656`, every body resolved by geometry:

| part | occurrence | from its solved joint |
|---|---|---|
| `hub` | `214373-001.1` | ground — does not move |
| `tan_link_mount_215175_002` | `215175-001.1` | ground — does not move |
| `gas_spring_mount_213668_002` | — | no recorded occurrence (standalone STEP) |
| `pitch_plate_215177_001` | `215177-001.3` | 0.0000 mm |
| `gas_spring` | — | refused at 42.574 mm — no joint of its own |
| `blade_root` | `prd-e-03372837.1/211587-001.3` | 0.7440 mm |
| `pitch_arm` | `prd-e-03372837.1/…/215071-001.2` | 0.0007 mm |
| `pitch_link` | `213862-002.1` | 0.0001 mm |
| `spherical_bearing_pitch_link` | `MS14101-3.2` and `.1` | 0.0001 and 0.0007 mm |

…and the verification itself held: the pitch link kept `105.99051337042064`
to 8.99e-11 mm across all 80 points, the blade hinge point did not move at
all, and the driver swept 64.466 → 0.000 mm. The numbers in this table are
re-derived by the check itself — it prints them — rather than read from here.

**Fitting cost**, measured with this app's own classifier: the hub is 363,681
triangles and takes about 1.2 s, blade 1 is 608,637 and takes about 2.4 s,
once per mesh per session and then cached. Both are inside
`AA.SWEEP_FIT_TRIANGLE_BUDGET` deliberately — at 60,000 the blade fell back
to the coarser centroid reading and could not tell which of the three
installed blade geometries was blade 1, which is the one substitution this
surface was asked to get right.

**Playback frame rate** with seven real meshes loaded was 4 fps under headless
software rasterisation — a floor and not the figure a GPU gives, which is why
the check reports it and does not assert on it.

## Deep link in

`?topology=<id>&edge=<id>&study=<id>&isolate=<part>[,<part>…]` boots the app
with that study open, that edge selected, and the named part(s) isolated —
implemented entirely as `goto`/`isolate` command-layer calls at boot
(`app.js`'s `runPendingDeepLink`), never a parallel code path. `study` is
optional: omitted, the first study whose selection carries `edge` is used.
`isolate` accepts a comma-separated list of mesh sha256s or `part_id`s; a
named part with no installed mesh is reported in the banner (and, if
*nothing* named resolved, as a plain-words message over the 3D pane itself —
never a blank scene) rather than silently doing nothing.

`?trace=1&topology=<id>&study=<id>` boots a **scope-level entry** instead
(the `trace` verb, handoff `study_3d_flyout`): only that study's parts,
see-through, with its already-bound faces marked in the bind colour. `study`
is optional here too — with none, the scope is the whole topology (handoff
`annotate_hint_bar_and_context_autofilter`, deliverable 4; the viewer offers
no launcher for that scope yet, `ISSUE_20260921_the_viewer_offers_no_3d_entry_
at_topology_scope.md`). `trace` owns the whole scene state, so the
`edge`/`isolate` params are not also applied on top of it.

**How much of a link is applied is the reader's setting** (deliverable 3).
One switch per step — Topology, Study, Parts — is a stored setting (the `auto-filter` verb), and the two entry verbs (`goto`, `trace`) consult
them; the manual verbs (`select-topology`/`select-study`/`select-edge`/
`filter-element`/`isolate`) never do, because a verb typed by hand does what
it says. The edge itself is never gated: it is the thing the reader clicked.
Unticking **Topology** while a *different* topology is open stops the arrival
outright rather than half-applying it into an id space where the study and
edge name nothing — and the banner says so. Both settings (these three, and
**See-through parts**) persist in `localStorage` under `AA.PREF_KEYS`.

The branching itself is `AA.planEntryCommands` (`commands.js`), not
`app.js` — the URL's params in, the ordered command list out, so the fast
tier can read what a link actually does.

`?sweep=<run-id|latest>&t=<driver value>` boots **sweep mode** on a published
solver run, with the scrubber at that driver value. It is exclusive of the
params above: a link that both opened a solver run and put the reader on an
element to bind would be asking for two things at once, and sweep mode turns
picking off anyway while the linkage is away from its as-modelled pose.
`&kinematic=<study>` names the kinematic study the run is opened from, and the
sweep rail then lists that study's contributors (`docs/ANNOTATION_SURFACE.md`,
"The rail in sweep mode").

**FSA cannot pre-grant the folder from a URL.** On a page that reads over
HTTP that does not matter — the boot commands run as soon as the read set is
loaded. On a folder-grant page a deep link opened cold has no folder access
yet — the banner says so ("a linked element is queued"), and the boot commands
replay only after you click **Connect folder**.

## Flyout embedding (`apps/viewer/`'s side panel)

Since handoff `study_3d_flyout`, the stack viewer embeds this app as a
**same-origin iframe flyout** — the canonical serving surface is
drawing-checker's mounts (`/tolstack/annotate/` beside `/tolstack/viewer/`),
where the two apps are siblings and the viewer's relative links resolve. The
first open boots through the deep-link params above; every later launch posts
`{type: "annotate:exec", id?, command}` (a command string or token array for
`AA.exec`) instead of reloading, so the folder grant, loaded meshes and
camera survive across launches. Replies are
`{type: "annotate:result", id, ok, result|error}`; messages from any other
origin are ignored, and commands arriving before the storage connects queue
behind it — the deep link's own "queued until you connect" semantics. The
viewer probes for this mount and offers no 3D pane where the probe fails;
this listener's own behaviour is unchanged off-origin (a message from any other origin is simply ignored). What *does*
turn on the origin is what it publishes — a flyout on an origin serving the
projections reads them (read-only where it is hosted), and only one publishing
nothing shows the sentence in "On a hosted origin" above.

**Embedded, the page has no banner band** (handoff
`the_scene_pane_is_one_flyout_that_reads_over_http`). What it can read and
write is posted to the viewer as `{type: "annotate:status", word, tone,
sentence}` — `AA.PANE_STATUS`, picked by `AA.paneStatus` — and the pane's
header prints the word beside a dot coloured by `tone`, the sentence on hover.
What the banner would have said (an error above all) is one dismissable line at
the top of the pane (`#notice`). The document never scrolls: the body is the
frame, and the hint bar is the one scroller.

**The other direction** (handoff `the_3d_pane_opens_in_the_mode_the_study_wants`):
after `sweep`, `goto` or `trace` completes — whoever ran it, the viewer, the
run picker — the pane posts
`{type: "annotate:state", mode, topology, study, run, title}` to its parent,
same-origin (`AA.embedState`). `mode` is `sweep` or `bind`; `title` is the
one line the pane's head prints verbatim ("vpa pitch chunk2 p2", "Travel
between end stops": what is shown, never the mode, since 2026-11-24), so the
viewer never composes it from its own state. The viewer also posts `highlight` while its pointer rests on
an edge's row, debounced on its side.

`apps/viewer/`'s topology-mode detail pane emits this link (`annotate this
→`) on any edge whose confidence is `UNTRACED` or `NO CITATION`, naming its
`part` field as `isolate` — see `apps/viewer/README.md`'s own section on it.
That `part` is the topology's own vocabulary (e.g. `gas_spring_mount_213668_
002`), a different namespace than a mesh's `provenance.json` `part_id` (e.g.
`machined_213668`). The tracked alias table
`docs/topologies/part_mesh_aliases.json` is the one sanctioned bridge between
the two (handoff `mesh_part_alias_table`; `data/meshes/README.md` carries the
install-time rule — alias, never rename): `resolveMeshIdentifier` consults it
after a direct sha256/`part_id` match misses, exact-match only, never fuzzy.
Every entry declares its evidence — a pair whose identity cannot be evidenced
stays unmapped, so a link naming an unmapped or uninstalled part still lands
on the empty state naming what's missing: the intended, honest result, not a
bug.

## Why `data/inbox/feature-identity/` is gitignored, unlike the spec library

`docs/spec_library/events/` (this repo's other append-only event stream) is
**committed** — hand-authored one event at a time, by an agent following a
procedure. Feature-identity events are generated continuously by an
interactive app instead, so they get the ordinary inbox stream's disposition
(filesystem-canonical, main-checkout-only, gitignored) rather than the spec
library's. See `data/inbox/feature-identity/README.md` for the full argument,
including the note that promoting this stream to committed later would be a
small, schema-compatible change if losing an uncommitted session's bindings
turns out to be costly in practice.

## Layout

```
apps/annotate/
  index.html          the page shell
  style.css           this app's own stylesheet (not shared with apps/viewer)
  config.js           the paths this app reads, and nothing else -- see
                      its own comment on why it holds no build commands
  binding_state.js     PURE logic: stack-side keys, binding-state derivation,
                       event construction -- no DOM, no fetch. The one file a
                       test loads without a browser (run_tests.cjs).
  commands.js          PURE command layer: tokenizer, the CommandLayer
                       registry, mesh-identifier resolution, the isolate
                       state-transition helper -- no DOM, no scene, no fetch.
                       app.js registers the actual (impure) handlers onto it.
  face_geometry.js     PURE geometry: classifies a mesh face as planar /
                       cylindrical / spherical / other from its own triangles,
                       extracts the plane, the axis and radius or the centre
                       and radius, and answers whether two classified faces
                       are parallel, coaxial or of matching radius. No DOM, no fetch, no three.js -- every
                       threshold is a named constant in one frozen block.
  suggestions.js       PURE narrowing rules: the declared word table (which
                       kind of surface an element's own words ask for), the
                       three narrowing stages, and the planner that turns a
                       topology + the bindings + a face classification into
                       the list of faces to colour. No DOM, no fetch.
  exec_queue.js        PURE flyout-embedding queue: the "queue commands
                       behind loadAll()" gate, settled on success (markLoaded)
                       or failure (markLoadFailed, naming the load error) --
                       no DOM. app.js owns the two call sites and the
                       postMessage reply shape.
  sweep.js             PURE sweep-mode logic: reading a `linkage-sweep/v1`
                       artifact, rotation-vector/quaternion conversion and
                       slerp, ONE placement layout (3x4 row-major, the layout
                       provenance.json already uses), pose-onto-placement
                       composition, frame interpolation, the scrubber-to-
                       driver map, playback as a pure transition, choosing
                       which recorded occurrence a body is, the readouts and
                       every verb's argument grammar -- plus the app-wide
                       placement rule (every recorded occurrence, the draw
                       cap, the occurrence subtree a body carries) and the
                       newest-first run ordering. No DOM, no fetch, no
                       three.js.
  model_layer.js       PURE model-layer logic: where every topology node's
                       dot is (the run's joint point, a bound face's fitted
                       point, the part's +X-bias section, or nothing), the
                       section cut itself, the stack-order ladder, which
                       frame each edge's line rides, the lit/dim/hide rule,
                       the `model` verb's grammar and the anchors message
                       the shell draws leaders from. No DOM, no fetch, no
                       three.js.
  scene.js             the 3D surface: three.js mesh loading (through the
                       storage adapter, never fetch() directly), every part
                       drawn at each of its placements, raycast, highlight,
                       part show/hide/frame. ES module (ADR below).
  app.js               boot + wiring. ES module.
  fixtures.js          the ?mock=1 demo dataset
  storage/adapter.js   the read/write adapter contract, plus the boot-time
                       transport decision -- which DELEGATES to
                       apps/viewer/storage/adapter.js's VA.chooseTransport
                       (loaded by index.html as a sibling) rather than
                       keeping a second copy of the rule. binding_state.js's
                       AA.warningIcon delegates the same way, to
                       apps/viewer/warning_icon.js -- one alert mark for both
                       apps rather than two drawings of one triangle
  storage/fsa.js       File System Access, mode: "readwrite"
  storage/memory.js    in-memory mock (?mock=1, tests) -- captures writes
                       rather than persisting them
  vendor/              three.js r169 + OrbitControls, copied verbatim from
                       rotorkit's spike (see vendor/README.md)
  run_tests.cjs        fast-tier runner for binding_state.js + commands.js +
                       face_geometry.js + suggestions.js + sweep.js +
                       model_layer.js + storage/memory.js, plus a [real] tier over the
                       installed meshes and the published sweep runs
  run_browser_check.mjs  real-browser check for SWEEP MODE and the pass that
                       writes its screenshot evidence -- playwright-core,
                       installed Chrome, headless. See "Sweep mode" above for
                       why that does not contradict the rule two entries up
```

### Why ES modules here, when apps/viewer is classic scripts

`apps/viewer` is classic scripts because it must run by double-clicking
`file://`, where Chrome CORS-blocks a cross-file ES module `import`. This app
already cannot run from `file://` at all — File System Access has no
`file://` story, and neither does fetching a mesh binary — so there is no
constraint left to design `scene.js`/`app.js` around, and `import * as THREE
from "three"` is simply the native, un-bundled way to consume the vendored
ES-module build. `config.js`/`storage/*.js`/`binding_state.js`/`commands.js`/
`face_geometry.js`/`suggestions.js`/`fixtures.js`
stay classic scripts anyway, loaded before the module script: a classic
script runs synchronously as the parser reaches it, a `type="module"` script
is deferred by spec, so `window.AnnotateApp` is fully built by the time
`app.js` runs.

## Tests

```powershell
node apps\annotate\run_tests.cjs
venv-win/Scripts/python.exe -m pytest tests\test_js_vocabulary_is_generated.py -q
```

`run_tests.cjs` covers `binding_state.js` (stack-key equality, binding-state
derivation including the staleness-flip case, event construction and its
validation), `commands.js` (the tokenizer, `CommandLayer.exec` dispatching a
string or an already-tokenized array to its handler and throwing a
known-verbs-naming error for an unknown one, `resolveMeshIdentifier`'s
sha256/part_id/alias resolution precedence — direct match wins, the alias
table is consulted second, exact-match only — `planIsolate`'s
open/show/hide state transition, `planPanelFilter`'s element scope over an
edge, a node and an id the topology does not carry, and `planPickToggle`'s
three-way answer to a raycast: empty space clears, the already-picked face
clears, anything else selects), `exec_queue.js` (a command queued before
`markLoaded()` runs once the gate opens; `markLoadFailed()` settles the gate
so a queued command — whether already waiting or arriving after — fails
loudly naming the load error instead of hanging forever, each assertion
raced against a bounded timeout since a hang has no other observable
failure) and `storage/memory.js` (a write is
captured; a second write to the same filename refuses, append-only;
`canWrite() === false` refuses a write instead of silently no-op'ing), the
per-row **alert vocabulary** (`AA.BINDING_STATE_ALERTS`' keys paired against
`AA.BINDING_STATES` minus `bound`, so a state added without a decision about
whether it is an alert fails here; and each sentence checked for the state's
own value and for any underscored identifier, because the badge used to print
the raw value on the row) and
the **transport decision** (a hosted origin gets no picker and never even
initialises the FSA adapter — proved with a spy, since there is no File
System Access API in node; every loopback hostname does get it; `file://`
and a no-FSA browser stay the honest dead-end error rather than becoming the
hosted notice; and, read statically because `app.js` cannot be booted here,
that `index.html` loads the shared decision before this app's own adapter).
Both sentences this app says *instead of* offering a way forward —
`AA.HOSTED_NOTICE` and `AA.NO_PROJECTION_NOTICE` — are asserted to carry no
command, no interpreter and no path, and so is the absence of `CONFIG.rebuild`
that used to supply one (handoff `annotate_hosted_page_posture`). They are
constants in `storage/adapter.js` for exactly that reason: it is the only way
this tier can read the copy at all.
The 2026-09-21 top-bar/entry-context work added its own block to the same
tier, all of it pure and therefore readable here: `scopeSelection` and
`planScopeFilter` (a study's own lassoed edges, or every edge in the topology,
returned in exactly `planPanelFilter`'s shape so the rail needs no second kind
of scope), `planArrival` (each switch turns off its own step and disturbs no
other; topology-off with a *different* topology open refuses outright rather
than half-applying), `planEntryCommands` (the URL's params as an ordered
command list — `trace` drops `edge`/`isolate` because a scope entry owns the
scene), `bindingDirectionsNeeded` (two faces, then one, then done), and
both remembered settings (round-trip, an unreadable value read as "not
set" rather than as *off*, and a `localStorage` that throws on the very
access still booting with the defaults).

**What that tier still cannot see, and where it is seen instead.** The bar's
whole point is a LAYOUT claim — the canvas is 320px wider — and there is no
layout here. It is measured box against box in
`scripts/run_viewer_browser_tests.mjs`'s `annotate top bar + entry context
(auto-filter, see-through)` suite, together with the arrival actually
selecting/showing what it says and the switches actually switching; four
mutation specs under `scripts/mutation_witnesses/` pin that those
measurements bite.

It also carries a `[real]` tier that resolves every shipped alias in
`docs/topologies/part_mesh_aliases.json` against the main checkout's
installed meshes through `resolveMeshIdentifier` itself, skipping honestly
where `data/meshes/` is absent; `tests/test_part_mesh_aliases.py` owns the
table's own shape and its two vocabulary pairings.
`binding_state.js`'s five vocabulary arrays (`STACK_KEY_KINDS`, `VERDICTS`,
`DIRECTIONS`, `PATH_KINDS`, `GDT_MODIFIERS`) are **generated** from
`tolerance_stack/feature_identity.py` into `../viewer/vocab.gen.js`
(`scripts/generate_js_vocabulary.py`), so there is no copy of one here to
drift. `tests/test_js_vocabulary_is_generated.py` (pytest, not the node
harness) regenerates and compares: a word added on the Python side with
nobody regenerating is red there, structurally, rather than only being caught
if the drift happens to reach live data. A hand edit to the generated file is
red the same way — that direction had no analogue while these were hand
copies. `run_tests.cjs` carries the other half: that `VOCAB.table()` refuses a
rendered table whose key set has drifted from the vocabulary, and freezes the
one it returns.

`scene.js` (three.js, WebGL, real click raycasting) is **not** exercised by
`run_tests.cjs` — there is no WebGL in Node, and this repo's own
step_tessellation lesson documents why real browser click automation is not
run on this machine (headless Chrome/Edge here reuses Jeff's own visible
browser session rather than running invisibly). `?autotest=1` is the
spike's own alternative: it aims the camera at each open part's own
bounding-box center and raycasts dead-center, publishing the result into
`#test-status` and `window.__autotestResults` — the fetch → geometry →
raycast → face_id path, exercised with no real mouse. **Recommend Jeff open
the page once himself** for a real visual/interaction confirmation; that
step was not done in this session (same recommendation the spike's own
lesson made, for the same reason).

### Orbit up-axis (handoff `annotate_deep_link_and_part_filter`, deliverable 5)

CATIA STEP exports are Z-up; three.js's `OrbitControls` assumes Y-up by
default and bakes `camera.up` into a fixed quaternion **at construction
time**, not on every update. `scene.js`'s constructor now sets
`camera.up.copy(UP_AXIS)` (`(0, 0, 1)`) before constructing `OrbitControls`,
fixing Jeff's live report that horizontal drag sometimes orbited about the
vertical axis and sometimes about the axis normal to the screen depending on
view angle — the classic Y-up-control-on-a-Z-up-mesh symptom. `frameParts`
and `autotestPick` both offset the camera along `BACK_AXIS` (perpendicular to
`UP_AXIS`) rather than the old hard-coded `+Z`, so every `camera` command
stays consistent with the fix. Not exercised by `run_tests.cjs` (no WebGL in
Node, same as the rest of `scene.js`) — verify by opening the page and
dragging; recommended alongside the general open-it-once check above.
