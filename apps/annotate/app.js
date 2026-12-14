// Boot + wiring for the annotate page. ES module (see scene.js's docstring
// for why this app has no file:// constraint to design around); reads the
// classic-script globals (AA.CONFIG, AA.FsaAdapter, AA.MemoryAdapter,
// AA.FIXTURES, AA.CommandLayer, AA.*) that index.html loads before this file.
//
// Every scene/navigation operation the UI offers is a command-layer verb
// (commands.js) -- this file's job is to REGISTER the handlers (they close
// over `state`/`scene`/`storage`, so they live here, not in the DOM-free
// commands.js) and make every click, the deep-link boot sequence and the dev
// console call `exec()` instead of touching state directly. That is the
// architectural deliverable (handoff annotate_deep_link_and_part_filter,
// deliverable 1): a future vision-agent driver is a fourth caller of the same
// verbs, not a fourth code path.
import { AnnotateScene } from "./scene.js";

const AA = window.AnnotateApp;

const params = new URLSearchParams(location.search);
const MOCK = params.get("mock") === "1";
// ?embedded=1 -- set by the viewer's shell only, never by a link a reader
// follows (handoff the_shell_seats_the_scene_beside_the_model). The shell
// draws this app's rail in its own nav, so here the rail is not shown
// (style.css, `body.an--embedded`) and its rows are mirrored out instead
// (postEmbedTree). The rail is still built, by the same code, and every row
// still runs its own handler.
// A page opened without it is not a UI: it goes to the shell (AA.shellUrl).
const SHELL_URL = AA.shellUrl(location.search);
if (SHELL_URL) location.replace(SHELL_URL);
document.body.classList.add("an--embedded");

const el = {
  banner: document.getElementById("banner"),
  // Embedded, the banner band is gone (handoff the_scene_pane_is_one_flyout_
  // that_reads_over_http): what it said lands on this one dismissable line at
  // the top of the pane instead (setBanner), so the error channel stays.
  notice: document.getElementById("notice"),
  noticeText: document.getElementById("notice-text"),
  noticeClose: document.getElementById("notice-close"),
  connectBtn: document.getElementById("connect-btn"),
  // The whole bind workspace, as one node (index.html's #workspace) -- see
  // main()'s hosted branch for why it is addressed as a single thing.
  workspace: document.getElementById("workspace"),
  elementList: document.getElementById("element-list"),
  canvasHost: document.getElementById("canvas-host"),
  sceneEmpty: document.getElementById("scene-empty"),
  partsPanel: document.getElementById("parts-panel"),
  // The rail's scope bar (deliverable 2): what the rail is filtered to, and
  // the control that lifts it. Rendered EMPTY and hidden when nothing is
  // filtered -- an absent filter shows nothing about filtering.
  railFilter: document.getElementById("rail-filter"),
  // One shared hover popup for every consolidated alert badge on the rail
  // (deliverable 5) -- position: fixed, placed by JS, the same one-node shape
  // apps/viewer's own popover machinery uses.
  alertPop: document.getElementById("alert-pop"),
  // Sweep mode's joint tooltip -- one node, placed at the pointer.
  sweepTip: document.getElementById("sweep-tip"),
  // The top bar (deliverable 1): the always-present instruction line and its
  // element controls, and the help/settings panel that opens under them.
  detail: document.getElementById("detail"),
  hintPanel: document.getElementById("hint-panel"),
};

const state = {
  storage: null,
  scene: null,
  topologyProjection: null,
  identityProjection: null,
  // Events written THIS session, folded in-memory on top of identityProjection
  // for immediate feedback -- an OPTIMISTIC view only. The authoritative fold
  // is tolerance_stack.feature_identity.build_projection, run by
  // scripts/build_feature_identity_projection.py against the real committed
  // event file; this app never re-implements that fold, it just doesn't want
  // a bound row to look unbound until the next rebuild.
  sessionEvents: [],
  // The installed meshes' sha256 the log listed (readIdentity), or null.
  installedMeshes: null,
  // An armed pick (cmdArm), in either mode, or null.
  armed: null,
  // Whether every standing binding of an open part is marked green
  // (paintBoundMarks; the top bar's Bound faces box). Persists.
  boundFaces: AA.readStoredBoundFaces(prefStore()),
  // Whether a feature's form turns the camera to its part as it opens and
  // back as it closes (the Display panel's box). Off by default. Persists.
  bindFraming: AA.readStoredBindFraming(prefStore()),
  // The DEFAULTS of a feature's view, the Display panel's "When a feature
  // opens": whether its form opens on the feature's view (its saved one, an
  // agent's, or the one its faces give) and whether it opens cut. Both off by
  // default; both persist. The third, Other parts, is AA.readArmOthers'. A
  // feature's own settings (its form's) stand in for these (viewDefaults).
  viewSnap: AA.readStoredOnOff(prefStore(), AA.PREF_KEYS.viewSnap, AA.DEFAULT_VIEW_SNAP),
  viewCut: AA.readStoredOnOff(prefStore(), AA.PREF_KEYS.viewCut, AA.DEFAULT_VIEW_CUT),
  // Every view event read (the folder's inbox, or its served copy) plus this
  // session's, and their fold (AA.foldFeatureViews).
  viewEvents: [],
  views: { saved: {}, proposed: {}, adjusted: {} },
  // The bind form's interface choice: {edgeId, sha256, faceId, direction}, or
  // null. Keyed to the element and the face it was made on (bindContext), so
  // it can never outlive either.
  bindChoice: null,
  // The standing binding being corrected, {edgeId, eventId}, or null. While it
  // is set the bind form plans against the record without that binding and its
  // write carries `supersedes` (bindContext). Cleared by a write or Cancel.
  correcting: null,
  currentTopology: null,
  currentStudy: null,
  selectedEdge: null,
  // The rail's scope, or null for "the whole study and every installed mesh"
  // -- AA.planPanelFilter's plan, as returned, so the two renderers read one
  // decision rather than each re-deriving which rows belong to an element.
  panelFilter: null,
  // The view before the first isolate/ghost of a run of them, plus the parts
  // currently isolated -- null when nothing is. `isolate off` puts the
  // snapshot back, which is what makes Isolate a toggle and not a trap.
  isolation: null, // { restore: [{sha, visible, ghost}], targets: [sha], ghost }
  partScope: null, // `isolate parts`: { targets: [sha], missing: [id] } -- null when none
  // What the reader added to / took out of the model, on top of what the
  // topology or study puts in it (AA.planContext). Never touched by a view verb.
  contextEdit: { added: [], removed: [] },
  otherPartsOpen: false, // the parts panel's folded group
  currentPick: null, // { sha256, faceId, record }
  // Cached listMeshes() result -- the command layer resolves "sha256 or
  // part_id" against this rather than re-reading storage on every command, so
  // `camera frame <part>`/`isolate <part>` stay synchronous once the mesh
  // list is loaded. Refreshed once per connection (loadAll), same lifetime as
  // the rest of a session's loaded data.
  meshList: [],
  // The tracked alias table's entries (docs/topologies/part_mesh_aliases.json
  // -> its `aliases` array), loaded once in loadAll and INJECTED into
  // resolveMeshIdentifier -- commands.js stays fetch-free. Missing/empty
  // table is just [] (no aliases resolve), never an error.
  partMeshAliases: [],
  // data/projections/parts/names.json (part number -> everyday name), or null
  // when it has not been built: a part row then shows its number alone.
  partNames: null,
  // Which steps of an arrival apply (deliverable 3), and whether bodies render
  // translucent (deliverable 4). Both persist; both are read ONCE here, before
  // any command can run, so a boot sequence and a later postMessage launch
  // read the same settings.
  autoSteps: AA.readStoredAutoSteps(prefStore()),
  transparentParts: AA.readStoredTransparency(prefStore()),
  // Whether selecting an element colours the faces that could be its feature
  // (handoff annotate_face_suggestions). Persists like the two above.
  faceSuggestions: AA.readStoredSuggestions(prefStore()),
  // Which faces of two parts touch, per gap edge (handoff
  // an_interface_suggests_the_faces_that_touch): the projection, the rows the
  // last `suggest` found for the selected element, and the candidate a click
  // on the list put in focus -- {selected, edge, rank}, forgotten when the
  // element changes. The top candidate is in focus until then.
  contactSuggestions: null,
  contactRows: { edge: null, rows: [] },
  contactFocus: null,
  // Which rows have their candidate list open, and which lists show every
  // row rather than the first AA.CANDIDATES_LISTED (handoff a_joint_end_
  // lists_its_candidate_faces_and_says_why_each_is_there), by candidateKey.
  // For the session, in both modes.
  candidatesOpen: {},
  candidatesAll: {},
  // The latest `hover face`/`hover clear`, so a part load in flight cannot
  // wash a face the pointer has already left.
  washToken: 0,
  // The washed face's part, as the scene's action (hoverFace), in either
  // mode; null when nothing is washed.
  washAction: null,
  // The page's light (cmdLight, AA.parseLight): what its hover and its
  // selection light here, or null. In either mode.
  light: null,
  // Each open part's look before the first action took the looks over in a
  // scene nothing else owns (bind mode, no scope): put back when the last
  // action ends (applyLooks).
  lookRestore: null,
  // The model layer (buildModel): whether bind mode draws it, the shell's lit
  // set (undefined until one is posted; null is "nothing emphasised"), what
  // the unlit rest does, the edge `highlight` lit, what `model select` chose,
  // and what was built from what. `sections` caches each part's cut.
  model: { bindOn: false, lit: undefined, unlit: AA.MODEL_DEFAULT_UNLIT, emphasis: null,
    selected: null, built: null, generation: 0, sections: {}, postedText: "", postCount: 0 },
  // sha256 -> AA.classifyPartFaces(...) output, computed ONCE per mesh per
  // session and kept here rather than on the scene's meshes: a reference face
  // for the narrowing can live on a part that is not open in the 3D view at
  // all, and reading a mesh's buffers does not require rendering it.
  faceClasses: {},
  // Per mesh, the buffers a face's siblings are found with (AA.facesTouch):
  // {positions, ranges}, kept beside the classes they were classified from.
  faceBuffers: {},
  // Per mesh, {solids: [solid id by face id], count}: which solid of the
  // mesh each face is on (the manifest's), for a row that names one.
  faceSolids: {},
  // The log's own events, as last read (the served copy or the inbox), and
  // the served log's `same_surface` -- what the feature fold is folded from
  // (handoff a_feature_is_bound_once_to_a_set_of_faces).
  identityEvents: null,
  sameSurface: [],
  // The last plan AA.planFaceSuggestions returned, so the top bar can say what
  // it narrowed and how far without re-running it.
  suggestionPlan: null,
  // The top bar's help panel, and the rarely-wanted owner-not-in-set form --
  // two disclosures, open or not. Session-only: neither is a preference, they
  // are where the reader currently is.
  helpOpen: false,
  notInSetOpen: false,
  // Sweep mode, or null when the app is in its ordinary bind posture
  // (handoff kinematic_sweep_animation). One object holds the whole mode --
  // the artifact, where the scrubber is, what is playing, which layers are
  // drawn and what each body resolved to -- so "are we in sweep mode" is one
  // question with one answer, and leaving is `state.sweep = null` plus the
  // scene's own restore.
  sweep: null,
  // A pick that could show nothing, per edge id: {text, nodeIds}. Drawn on the
  // row that was clicked; cleared when a sweep is (re)entered.
  rowNotes: {},
  // What a goto out of sweep mode left behind (AA.planSweepReturn), so the
  // pane can offer the way back. null when there is nowhere to return to.
  sweepReturn: null,
  // sha256 -> {source, points} -- the joint-feature candidates used to decide
  // which occurrence a body is. Cached beside faceClasses and for the same
  // reason: reading and fitting a part's geometry is the expensive half, and
  // five bodies routinely ask about the same mesh.
  sweepFeatures: {},
  // Every occurrence recorded anywhere in the installed store, read once --
  // see loadOccurrences for why the whole store and not one mesh's own. Read
  // at load since 2026-10-14: it is where EVERY opened part is drawn, not
  // only the ones a sweep moves.
  occurrences: null,
  // The published sweep runs, newest first by their own `ts` -- what the
  // bar's run picker offers. Read when sweep mode is entered.
  sweepRuns: [],
  // The last arrival this app applied ({topologyId, edgeId, studyId, trace}),
  // so ticking an auto-setup box back ON can re-apply it rather than making
  // the reader go back to the stack viewer and click through again.
  lastEntry: null,
};

// localStorage, or null where there is none to have -- the same wrapped
// access apps/viewer/topology_app.js's `widthStore` documents: on some
// configurations even TOUCHING window.localStorage throws, which is before
// the read/write pair gets a chance to catch anything.
function prefStore() {
  try {
    return (typeof window !== "undefined" && window.localStorage) || null;
  } catch (err) {
    return null;
  }
}

// A failed write: its class in fixed words (AA.bindFailureWords), the storage
// layer's own text on hover and in the console.
function setWriteFailure(verb, err) {
  console.error(verb + " failed:", err);
  setBanner(AA.bindFailureWords(err, verb), "error");
  el.noticeText.title = err && err.message ? err.message : "";
}

function setBanner(text, kind) {
  // One line, the whole of it on hover, until the next message or a click
  // on its close control. Every kind lands here -- an error above all,
  // but a warning ("pick an element first") and a write's confirmation are
  // things the reader needs to see too.
  el.noticeText.textContent = text || "";
  el.noticeText.title = text || "";
  el.notice.className = "an__notice" + (kind ? " an__notice--" + kind : "");
  el.notice.style.display = text ? "" : "none";
}

// --- what this page reads and whether it can write (the pane's status) ------
//
// Shown as a dot and one word in the viewer's pane header (embedded), and as
// the transport line on the full page. AA.paneStatus picks it; the words are
// AA.PANE_STATUS's, and the shell prints them verbatim.
let servedTransport = false;
// Set by the first gesture that begins a write (beginWrite); the status is
// shown only from then on (AA.paneStatusShown).
let writeBegun = false;

function beginWrite() {
  if (writeBegun) return;
  writeBegun = true;
  renderPaneStatus();
}

function paneStatusNow() {
  const storage = state.storage;
  if (!storage) return null;
  if (servedTransport) {
    return AA.paneStatus(true, storage.hasWriter(), storage.writeGranted());
  }
  return AA.paneStatus(false, true, storage.getState() === AA.STATE.READY);
}

function renderPaneStatus() {
  if (!state.storage) return;
  if (window.parent === window) return;
  // Not shown yet: an empty word, which the shell reads as "no chip".
  const status = AA.paneStatusShown(paneStatusNow(), writeBegun) || { word: "", tone: "", sentence: "" };
  try {
    window.parent.postMessage({ type: "annotate:status", word: status.word,
      tone: status.tone, sentence: status.sentence }, window.location.origin);
  } catch (_) { /* embedder gone */ }
}

// --- the command layer: register handlers, one dispatch point ------------
//
// Deliverable 1's suggested verbs, as shipped: open-part/show/hide/isolate
// (deliverable 2's parts panel), camera (deliverable 5's up-axis fix lives in
// scene.js; this just exposes reset/frame), select-face (the raycast path's
// non-mouse equivalent), goto (deliverable 3's deep link), plus
// select-topology/select-study/select-edge -- goto's own three steps, named
// separately because a picker changing just the topology or just the study
// has no edge to name, and a vision-agent driver narrating "open this
// element" one step at a time needs the same three verbs goto composes.

function resolveMeshOrThrow(identifier) {
  const mesh = AA.resolveMeshIdentifier(state.meshList, identifier, state.partMeshAliases);
  if (mesh) return mesh;
  const known = state.meshList.map((m) => m.part_id || m.sha256);
  throw new Error(
    "no installed mesh matches \"" + identifier + "\"" +
    (known.length ? " -- installed: " + known.join(", ") : " -- no meshes installed")
  );
}

// show <part> <subject> / hide <part> <subject> -- the sweep rail's part row
// inside a body: only the occurrence(s) that body is drawn at (handoff
// the_rail_and_the_scene_point_at_each_other, deliverable 3). Without the
// subject, every occurrence of the mesh -- the parts panel's rule.
function scopedOccurrences(mesh, subject) {
  const sweep = sweepState();
  if (!subjectKnown(subject)) throw new Error("this run has no body or link \"" + subject + "\"");
  return AA.sweepPartOccurrences(sweep.occurrences, subject, mesh.sha256);
}

async function cmdShow(identifier, subject) {
  if (subject === undefined) return cmdOpenPart(identifier);
  const mesh = resolveMeshOrThrow(identifier);
  setOccurrences(scopedOccurrences(mesh, subject), true);
  renderPartsPanel();
  return mesh.sha256;
}

async function cmdOpenPart(identifier) {
  const mesh = resolveMeshOrThrow(identifier);
  // An assembly named by its part id, where its members draw it, opens as
  // them (AA.drawnMeshesFor). A mesh named by its sha is that mesh: the
  // parts list's tick and the autotest open exactly what they name.
  const drawn = mesh.sha256 === identifier ? [mesh] : drawnMeshes(identifier);
  if (drawn.length !== 1 || drawn[0] !== mesh) {
    for (const each of drawn) await cmdOpenPart(each.sha256);
    return drawn.map((m) => m.sha256);
  }
  await state.scene.loadPart(mesh.sha256);
  state.scene.setVisible(mesh.sha256, true);
  // Opening/showing a part means the part at REST: see-through unless the
  // reader's own See-through control is off (the one way to a solid part,
  // 2026-11-12). A leftover look from an earlier `trace`/`ghost` is replaced.
  state.scene.setGhost(mesh.sha256, state.transparentParts);
  // ...unless a sweep or a study owns the looks: then it arrives at rest's.
  applyLooks();
  renderPartsPanel();
  // A part drawn anywhere but where the assembly puts it says so, the moment
  // it appears -- its panel row says it too, for as long as it is listed.
  const note = positionNote(mesh.sha256);
  if (note) setBanner(mesh.label + ": " + note, "warn");
  return mesh.sha256;
}

function cmdHide(identifier, subject) {
  const mesh = resolveMeshOrThrow(identifier);
  if (subject !== undefined) {
    setOccurrences(scopedOccurrences(mesh, subject), false);
    renderPartsPanel();
    return mesh.sha256;
  }
  // An assembly its members draw hides as them (AA.drawnMeshesFor).
  const drawn = drawnMeshes(identifier);
  drawn.forEach((m) => state.scene.setVisible(m.sha256, false));
  renderPartsPanel();
  return drawn.length === 1 ? drawn[0].sha256 : drawn.map((m) => m.sha256);
}

// isolate never blanks the scene on a partial miss: a named part with no
// installed mesh is reported (banner, and the scene overlay if EVERY named
// part missed), but any part that DID resolve still opens and shows --
// deliverable 3's "never a blank scene" is about the case where nothing at
// all could be shown, not about every miss.
async function cmdIsolate(...identifiers) {
  if (identifiers[0] === AA.ISOLATE_PARTS_WORD) return scopeToParts(identifiers.slice(1));
  return isolateOrGhost("isolate", false, identifiers);
}

// isolate parts <part…> -- the viewer's study filter (handoff every_study_
// opens_in_3d_showing_only_its_parts): the named parts ghost, every other
// installed part faint (hidden under the unlit word `hide`), the named set
// framed -- nothing solid until an action names it (applyLooks). Same snapshot and same `isolate off` as isolate; the one difference
// is that the rest stays drawn. A scope none of whose parts has a mesh draws
// nothing differently and says so in the head line.
async function scopeToParts(identifiers) {
  if (!identifiers.length) throw new Error("isolate parts needs at least one part identifier");
  const resolved = identifiers.map((id) => ({ id, meshes: drawnMeshes(id) }));
  const missing = resolved.filter((r) => !r.meshes.length).map((r) => r.id);
  const targets = Array.from(new Set(resolved.flatMap((r) => r.meshes.map((m) => m.sha256))));
  state.partScope = { targets, missing };
  // A new scope supersedes a reader's isolate over the old one.
  if (state.isolation && state.isolation.scope) state.isolation = state.isolation.outer;
  if (!targets.length) {
    setSceneEmptyState(null, AA.EMBED_NO_MODEL_WORDS);
    postEmbedState();
    return { opened: [], missing };
  }
  if (!state.isolation) {
    state.isolation = {
      restore: state.scene.listOpenParts().map((sha) => ({
        sha, visible: state.scene.isVisible(sha), ghost: state.scene.isGhosted(sha) })),
      targets: [], ghost: false,
    };
  }
  state.isolation.targets = targets;
  state.isolation.ghost = false;
  const open = state.scene.listOpenParts();
  // Loaded with each part's own framing held: until 2026-12-01 every load
  // framed every open part, so for the half-minute a cold model takes the
  // camera hopped once per part to a box over all of them and only then to
  // the scope's (the "two framings" of ISSUE_20261130_the_3d_view_keeps_the_
  // side_by_side_framing_so_the_model_sits_in_a_corner).
  // A part the page's light names opens first: a hover arriving meanwhile is
  // drawn as soon as its own part is (AA.nextToLoad).
  // On a cold open (none of them drawn yet) the scope is framed once on the
  // first part to arrive, so the scene shows it -- and a hover on it -- while
  // the rest load, and once more over all of them below; an empty canvas
  // stood there for the half-minute the end-stop model's parts take.
  const pending = targets.filter((sha) => open.indexOf(sha) === -1);
  const cold = !state.sweep && pending.length === targets.length;
  let framedEarly = false;
  await state.scene.withoutFraming(async () => {
    while (pending.length) {
      await state.scene.loadPart(pending.splice(AA.nextToLoad(pending, litLayers()), 1)[0]);
      if (cold && !framedEarly && pending.length && state.partScope && state.partScope.targets === targets) {
        framedEarly = true;
        applyPartScope();
        fitScope();
      }
    }
  });
  setSceneEmptyState(null);
  applyPartScope();
  if (state.sweep) await AA.exec(["camera", "frame", ...targets]);
  // ...the second framing unless the reader has moved the camera since the
  // first (the refit rule, scene.js).
  else if (!framedEarly || state.scene.isFitted()) fitScope();
  postEmbedState();
  // The rest is loaded as faint context after this answers: the rest of the
  // store, or -- under a model drawn alone, whose context is listed and not
  // drawn -- the rest of its own parts (a bearing no lit edge names is still
  // the model's). loadScopeContext.
  loadScopeContext(state.partScope);
  return { opened: targets, missing };
}

// THE SCOPE'S FRAMING, the one answer to what the pane frames at rest: a
// model drawn alone on its mechanism (frameMechanism), a study's scope on its
// parts, nothing scoped on every part drawn; sweep mode its own. A scope's
// arrival frames with it, and so does `camera reset` (the pane's Reset view).
function fitScope() {
  if (state.sweep) { state.scene.frameSweepScene(); return; }
  const scope = state.partScope;
  const alone = aloneShas();
  if (scope && scope.targets.length && alone) { state.scene.frameMechanism(alone); return; }
  if (scope && scope.targets.length) { state.scene.frameParts(scope.targets); return; }
  state.scene.frameParts(state.scene.listOpenParts().filter((sha) => state.scene.isVisible(sha)));
}

// scene-view -- read-only: every part open in the scene and how it is drawn,
// so a driver (and the browser tier) can check the scene it asked for.
function cmdSceneView() {
  return state.scene.listOpenParts().map((sha) => {
    const mesh = state.meshList.find((m) => m.sha256 === sha);
    return { part: (mesh && mesh.part_id) || null, sha256: sha,
      visible: state.scene.isVisible(sha), ghost: state.scene.isGhosted(sha),
      look: state.scene.lookOf(sha), opacity: state.scene.opacityOf(sha) };
  });
}

// What the scope draws NOW: its parts and the rest shown, or the rest hidden
// by the page's unlit word; how each looks is lookOf's. Re-run when that word
// changes. An armed pick owns the scene while armed (disarming restores what
// it found, this scope included).
// `only` (a sha): that one part, just opened as context -- every other part
// keeps what it has (a page's `hide` included), and the panel waits for the
// context's end.
function applyPartScope(only) {
  const scope = state.partScope;
  if (!scope || !scope.targets.length) return;
  if (state.armed) return;
  const open = only ? [only] : state.scene.listOpenParts();
  const plan = AA.planPartScope(open, scope.targets, scopeHidesRest());
  // A model drawn alone keeps only its own parts; the rest is not context.
  const off = AA.modelAloneHides(plan.ghost.concat(plan.faint), aloneShas());
  plan.ghost.concat(plan.faint).filter((sha) => off.indexOf(sha) === -1)
    .forEach((sha) => state.scene.setVisible(sha, true));
  plan.hide.concat(off).forEach((sha) => state.scene.setVisible(sha, false));
  applyLooks();
  if (!only) renderPartsPanel();
}

// THE SCOPE'S CONTEXT -- the rest of the store (or, under a model drawn
// alone, the rest of its own parts), drawn faint -- loaded AFTER `isolate
// parts` has answered, outside the exec queue (handoff the_pane_answers_a_
// hover_while_it_opens). Until 2026-12-12 it loaded inside the one queue
// entry, so every light, hover and scene-view the page posted in the first
// 5-30 s waited for all of it. A few parts at a time (AA.CONTEXT_BATCH), a
// part the light names first: before each batch, whatever the page has
// queued runs (ExecQueue.whenIdle) and the page's own thread gets a turn (the
// pane is a same-origin frame on it), so a command posted meanwhile runs
// before the next batch starts. Stops when the scope it was started
// for is no longer the page's (a new scope, a reader's isolate, leaving the
// study); a restored scope starts it again (restoreIsolation).
// window.__sceneContext says where it is, for a harness: {loading, left}.
function loadScopeContext(scope) {
  if (!scope || !scope.targets.length || scope.context) return;
  const alone = aloneShas();
  const rest = (alone || state.meshList.map((m) => m.sha256))
    .filter((sha) => scope.targets.indexOf(sha) === -1);
  const report = (left) => { window.__sceneContext = { loading: left > 0, left }; };
  scope.context = (async () => {
    let loaded = 0;
    while (rest.length) {
      report(rest.length);
      await givePageATurn();
      if (state.partScope !== scope) { scope.context = null; report(0); return; }
      // A few at a time, so their reads overlap: one by one, the whole store
      // as v1's context took two minutes where all at once took forty seconds.
      const open = state.scene.listOpenParts();
      const batch = [];
      while (rest.length && batch.length < AA.CONTEXT_BATCH) {
        const sha = rest.splice(AA.nextToLoad(rest, litLayers()), 1)[0];
        if (open.indexOf(sha) === -1) batch.push(sha);
      }
      await Promise.all(batch.map((sha) => state.scene.loadPart(sha, { quiet: true }).then(() => {
        loaded++;
        if (state.partScope === scope) applyPartScope(sha);
      }, () => null)));
    }
    report(0);
    if (state.partScope !== scope || !loaded) return;
    renderPartsPanel();
    // ...and framed again once all of it is drawn, unless the reader has
    // moved the camera since (the refit rule, scene.js).
    if (!state.sweep && state.scene.isFitted()) fitScope();
    postEmbedState();
  })();
}

// Wait for the exec queue to empty and the frame's thread to be idle --
// and again if the page posted something during that wait.
async function givePageATurn() {
  do {
    await execQueue.whenIdle();
    await new Promise((resolve) => (typeof window.requestIdleCallback === "function"
      ? window.requestIdleCallback(() => resolve(), { timeout: AA.CONTEXT_IDLE_TIMEOUT_MS })
      : setTimeout(resolve, 0)));
  } while (execQueue.busy());
}

// The meshes of the current topology's parts when it is a model drawn alone
// (AA.modelAloneShas: it declares occurrences), else null -- an assembly whose
// members draw it by their own meshes is theirs (AA.coveredAssemblies).
function aloneShas() {
  return AA.modelAloneShas(state.currentTopology, state.meshList, state.partMeshAliases,
    meshLeaves());
}

// How many leaf products each installed mesh holds, once the store is read.
function meshLeaves() {
  return state.occurrences ? state.occurrences.leavesOf : null;
}

// The meshes that draw a part (AA.drawnMeshesFor): its own, or a covered
// assembly's members'. Never empty for a part that resolves at all.
function drawnMeshes(identifier) {
  const drawn = AA.drawnMeshesFor(state.currentTopology, identifier, state.meshList,
    state.partMeshAliases, meshLeaves());
  if (drawn.length) return drawn;
  const mesh = AA.resolveMeshIdentifier(state.meshList, identifier, state.partMeshAliases);
  return mesh ? [mesh] : [];
}

// Every open part that is none of a model's own goes off screen -- what a
// reader then ticks under "Other parts" stays drawn until the next arrival.
function hideOutsideModel() {
  if (!state.scene) return [];
  const off = AA.modelAloneHides(state.scene.listOpenParts(), aloneShas());
  off.forEach((sha) => state.scene.setVisible(sha, false));
  return off;
}

function scopeHidesRest() {
  return state.model.unlit === AA.MODEL_UNLIT_STYLES[1];
}

// Does the study scope keep this part off screen (the unlit word is hide and
// the study does not cite it)?
function scopeHides(sha) {
  const scope = state.partScope;
  return !!(scope && scope.targets.length && scopeHidesRest() && scope.targets.indexOf(sha) === -1);
}

// --- how a part looks (handoff everything_in_3d_is_transparent_until_an_
// action_needs_a_face) -------------------------------------------------------
//
// THE ONE PLACE a part's look (AA.PART_LOOKS) is decided while a study scope
// or a sweep owns the scene. Before it, four paths each set the material
// their own way -- the study scope drew its parts solid, the sweep frame
// ghosted them and cached that it had, an armed pick and a selected
// suggestion each snapshotted and put back -- and whichever ran last won: the
// kinematic study opened with the scope's solid parts kept solid by the
// frame's cache, the mount housing in front of the mechanism.
//
// At rest every drawn part is translucent: a study's own parts ghost, the
// rest faint. While an action is in view (actionInView) the parts it names
// are solid, their neighbours ghost and the rest faint. "See-through parts"
// unticked is the reader asking for solid parts at rest, and gets them.
// Cheap to re-run: setLook touches a material only when its look changes.
function applyLooks() {
  if (!state.scene) return;
  const open = state.scene.listOpenParts();
  const action = actionInView();
  if (!looksOwnedAtRest()) {
    // Nothing owns the looks at rest (bind mode, no scope): an action takes
    // them over for as long as it is in view and puts back what it found --
    // the page's light and a washed face reach bind mode too (2026-11-12).
    if (action) {
      if (!state.lookRestore) {
        state.lookRestore = {};
        for (const sha of open) state.lookRestore[sha] = state.scene.lookOf(sha);
      }
    } else {
      const restore = state.lookRestore;
      state.lookRestore = null;
      if (restore) for (const sha of Object.keys(restore)) if (restore[sha]) state.scene.setLook(sha, restore[sha]);
      return;
    }
  } else {
    state.lookRestore = null;
  }
  const looks = action ? AA.planActionLooks(open, action.about, action.near, restLook) : null;
  const viewed = armedViewPlan();
  for (const sha of open) {
    state.scene.setLook(sha, viewed && viewed[sha] ? viewed[sha].look : (looks ? looks[sha] : restLook(sha)));
  }
}

// A study scope or a sweep owns the looks -- at rest, unless the reader's own
// isolate or ghost verb (the parts panel's Isolate) has set them.
function looksOwnedAtRest() {
  const scoped = !!(state.partScope && state.partScope.targets.length);
  if (state.isolation && !scoped) return false;
  return !!state.sweep || scoped;
}

function looksOwned() {
  return !!actionInView() || looksOwnedAtRest();
}

function restLook(sha) {
  const scope = state.partScope;
  if (scope && scope.targets.length && scope.targets.indexOf(sha) === -1) return AA.PART_LOOKS[2];
  return state.transparentParts ? AA.PART_LOOKS[1] : AA.PART_LOOKS[0];
}

// The action the scene is showing, as {about, near} lists of sha256 -- or
// null at rest. An armed pick owns the scene alone while it stands; every
// other action in view is merged -- the pointer on a candidate row (the
// wash), the page's light (its hover and its selection), a rail row selected
// (the suggestion focus), the edge the page has highlighted -- so a hovered
// part and the selected feature's part are both about at once.
function actionInView() {
  const armed = state.sweep ? state.sweep.armed : state.armed;
  if (armed) return { about: armed.shas, near: armed.near };
  const actions = [state.washAction, lightAction()];
  const sweep = state.sweep;
  if (sweep) actions.push(sweep.focus, sweep.highlightAction);
  const about = [];
  const near = [];
  for (const a of actions) {
    if (!a) continue;
    for (const sha of a.about || []) if (about.indexOf(sha) === -1) about.push(sha);
    for (const sha of a.near || []) if (near.indexOf(sha) === -1) near.push(sha);
  }
  if (!about.length && !near.length) return null;
  return { about, near: near.filter((sha) => about.indexOf(sha) === -1) };
}

// The page's light as the scene's action (AA.planLightLooks), or null.
function lightAction() {
  if (!state.light) return null;
  return AA.planLightLooks(state.light, (id) => {
    const mesh = AA.resolveMeshIdentifier(state.meshList, id, state.partMeshAliases);
    return mesh ? mesh.sha256 : null;
  });
}

// The installed meshes of some topology part ids, deduplicated.
function partShas(ids) {
  const out = [];
  for (const id of ids || []) {
    const mesh = AA.resolveMeshIdentifier(state.meshList, id, state.partMeshAliases);
    if (mesh && out.indexOf(mesh.sha256) === -1) out.push(mesh.sha256);
  }
  return out;
}

// An edge as an action: one end's parts (or both, with no end) about, the
// other end's near.
function edgeAction(topology, edge, direction) {
  if (!direction) return { about: partShas(AA.edgePartIds(topology, edge.id)), near: [] };
  const other = direction === AA.DIRECTIONS[0] ? AA.DIRECTIONS[1] : AA.DIRECTIONS[0];
  const about = partShas(AA.pickEndPartIds(topology, edge.id, direction));
  return { about, near: partShas(AA.pickEndPartIds(topology, edge.id, other))
    .filter((sha) => about.indexOf(sha) === -1) };
}

// ghost <part…> -- isolate's translucent twin (handoff study_3d_flyout): show
// ONLY the named parts, rendered translucent, so opaque `mark-face` overlays
// trace a chain over them. Same resolution, same planIsolate transition, same
// partial-miss honesty and the same `off` as isolate -- the one difference is
// setGhost(true).
async function cmdGhost(...identifiers) {
  return isolateOrGhost("ghost", true, identifiers);
}

// `isolate off` / `ghost off`: the view as it was before the first isolate or
// ghost of the run. Isolating a second part first, or toggling it from the
// panel, never overwrites that snapshot -- it is taken once.
//
// The page's part scope is put back with it (2026-12-01): the scope is the
// page's (`isolate parts`, posted only when it changes), so a reader's isolate
// keeps the scope it found in its snapshot, and undoing the isolate restores
// that scope and the scope's own snapshot beneath it. An `isolate off` with
// only the scope standing is the page lifting it, and clears it.
function restoreIsolation() {
  const isolation = state.isolation;
  const scope = isolation && isolation.scope;
  state.isolation = scope ? isolation.outer : null;
  state.partScope = scope || null;
  if (isolation) {
    AA.planViewRestore(isolation.restore, state.scene.listOpenParts()).forEach((r) => {
      state.scene.setVisible(r.sha, r.visible);
      state.scene.setGhost(r.sha, r.ghost);
    });
  }
  if (scope) applyPartScope();
  // A context the reader's isolate interrupted carries on (loadScopeContext).
  loadScopeContext(scope);
  renderPartsPanel();
  setSceneEmptyState(null);
  return { restored: !!isolation };
}

async function isolateOrGhost(verb, ghost, identifiers) {
  if (!identifiers.length) throw new Error(verb + " needs at least one part identifier");
  if (identifiers.length === 1 && identifiers[0] === AA.ON_OFF[1]) return restoreIsolation();
  const resolved = identifiers.map((id) => ({ id, meshes: drawnMeshes(id) }));
  const missing = resolved.filter((r) => !r.meshes.length).map((r) => r.id);
  const targets = Array.from(new Set(resolved.flatMap((r) => r.meshes.map((m) => m.sha256))));

  const plan = AA.planIsolate(state.scene.listOpenParts(), targets);
  // The first isolate over the page's scope snapshots the scoped view and
  // the scope itself, above the scope's own snapshot (restoreIsolation).
  const scope = state.partScope;
  if (targets.length && (!state.isolation || scope)) {
    state.isolation = {
      restore: state.scene.listOpenParts().map((sha) => ({
        sha, visible: state.scene.isVisible(sha), ghost: state.scene.isGhosted(sha) })),
      targets: [], ghost, scope: scope || null, outer: scope ? state.isolation : null,
    };
  }
  if (targets.length) {
    state.partScope = null;
    state.isolation.targets = targets;
    state.isolation.ghost = ghost;
  }
  for (const sha of plan.toOpen) await state.scene.loadPart(sha);
  targets.forEach((sha) => {
    state.scene.setVisible(sha, true);
    state.scene.setGhost(sha, ghost); // isolate means "the solid part", same as open-part
  });
  plan.toHide.forEach((sha) => state.scene.setVisible(sha, false));
  renderPartsPanel();

  if (targets.length) await AA.exec(["camera", "frame", ...targets]);
  setSceneEmptyState(targets.length === 0 ? missing : null);
  if (missing.length && targets.length) {
    setBanner((ghost ? "Ghosted " : "Isolated ") + targets.length +
      " part(s); no installed mesh for: " + missing.join(", "), "warn");
  }
  return { opened: targets, missing };
}

// --- context and view (handoff a_context_filter_and_a_view_filter) ----------
//
// The base of the context, as shas: the run's bodies in sweep mode, else the
// rail's scope, else the selected topology's (or study's) parts; null while
// nothing scopes the model, which AA.planContext reads as "every mesh".
function contextBaseShas() {
  // A model drawn alone is its own parts, in sweep mode too: what the run
  // carries inside them (bolts, sub-parts) is listed under "Other parts".
  const alone = aloneShas();
  if (state.sweep && alone) return alone;
  if (state.sweep) {
    const open = state.scene.listOpenParts();
    const shas = state.sweep.bodies
      .filter((r) => r.state !== "carried" || open.indexOf(r.sha256) !== -1)
      .map((r) => r.sha256);
    return Array.from(new Set(shas.concat(state.sweep.openedBySweep).filter(Boolean)));
  }
  const plan = state.panelFilter ||
    (state.currentTopology && AA.planScopeFilter(state.currentTopology, state.currentStudy,
      state.meshList, state.partMeshAliases));
  if (!plan) return null;
  return plan.parts.map((p) => p.sha256).filter(Boolean);
}

function currentContext() {
  return AA.planContext(state.meshList, contextBaseShas(),
    state.contextEdit.added, state.contextEdit.removed);
}

// Leaving a context -- another topology or study, or either edge of sweep mode
// -- drops what the reader added or removed and the isolation, and (unless
// `keepDrawn`) draws every open part of the new context and none outside it.
function resetContext(keepDrawn) {
  state.contextEdit = { added: [], removed: [] };
  state.isolation = null;
  state.partScope = null;
  if (!keepDrawn && state.scene) {
    const inModel = currentContext().inModel.map((m) => m.sha256);
    AA.planViewReset(state.scene.listOpenParts(), inModel, state.transparentParts).forEach((r) => {
      state.scene.setVisible(r.sha, r.visible);
      state.scene.setGhost(r.sha, r.ghost);
    });
  }
  renderPartsPanel();
}

// context add|remove <part…> | reset -- the model's own membership. Never a
// view change: a part added is listed, not drawn.
function cmdContext(action, ...identifiers) {
  if (AA.CONTEXT_ACTIONS.indexOf(action) === -1) {
    throw new Error("context takes one of " + AA.CONTEXT_ACTIONS.join(", ") +
      ", got " + JSON.stringify(action));
  }
  if (action === "reset") {
    state.contextEdit = { added: [], removed: [] };
  } else {
    if (!identifiers.length) throw new Error("context " + action + " needs at least one part");
    const shas = identifiers.map((id) => resolveMeshOrThrow(id).sha256);
    state.contextEdit = AA.planContextEdit(state.contextEdit, action, shas);
  }
  renderPartsPanel();
  return state.contextEdit;
}

// show-all / hide-all -- the header checkbox, over the parts in the context.
async function cmdShowAll() {
  state.isolation = null;
  const rows = currentContext().inModel;
  for (const mesh of rows) {
    await state.scene.loadPart(mesh.sha256);
    state.scene.setVisible(mesh.sha256, true);
    state.scene.setGhost(mesh.sha256, state.transparentParts);
  }
  renderPartsPanel();
  return rows.map((m) => m.sha256);
}

function cmdHideAll() {
  state.isolation = null;
  const open = state.scene.listOpenParts();
  const rows = currentContext().inModel.filter((m) => open.indexOf(m.sha256) !== -1);
  rows.forEach((m) => state.scene.setVisible(m.sha256, false));
  renderPartsPanel();
  return rows.map((m) => m.sha256);
}

// mark-face <part> <face_id> -- an opaque overlay on one face, additive (a
// trace marks several). Unlike select-face it never touches the pick state:
// a mark says "a binding attaches here", not "you just picked this".
function cmdMarkFace(identifier, faceIdText) {
  const mesh = resolveMeshOrThrow(identifier);
  const faceId = parseInt(faceIdText, 10);
  if (!state.scene.faceRecord(mesh.sha256, faceId)) {
    throw new Error("part \"" + identifier + "\" has no face " + faceIdText);
  }
  state.scene.markFace(mesh.sha256, faceId);
  return { sha256: mesh.sha256, faceId };
}

// trace <topology> [study] -- the SCOPE-level 3D view (handoff
// study_3d_flyout feature 1, widened to topology scope by
// annotate_hint_bar_and_context_autofilter deliverable 4). Composed from the
// verbs above the way goto composes the three select verbs: select the
// topology (and the study, when one is named), show only the scope's parts --
// translucent while "See-through parts" is on -- and mark every
// feature-identity-bound face in the scope's own colour. Parts with no mesh
// and edges with no binding degrade to the existing honest absent states --
// never a guessed surface.
//
// With NO study the scope is the whole topology: Jeff asked for a way in
// "when an entire study or topology is selected", and the difference between
// the two is which edges are in scope and nothing else (AA.scopeSelection).
async function cmdTrace(topologyId, studyId) {
  if (!topologyId) throw new Error("trace needs <topology> [study]");
  // A trace is a bind-mode arrival, like goto (see there).
  leaveSweepForBind();
  const arrival = AA.planArrival({
    auto: state.autoSteps,
    currentTopologyId: state.currentTopology && state.currentTopology.id,
    topologyId,
  });
  if (!arrival.applies) return keptTopologyNote(arrival, topologyId);
  if (arrival.selectTopology) cmdSelectTopology(topologyId);
  // A named study is the scope, unless the reader has turned that step off --
  // then the whole topology is, which is the honest reading of "don't pick a
  // study for me".
  if (studyId && arrival.selectStudy) cmdSelectStudy(studyId);
  const study = (studyId && arrival.selectStudy) ? state.currentStudy : null;
  state.lastEntry = { topologyId, studyId: studyId || null, edgeId: null, trace: true };

  const plan = AA.planStudyTrace(state.currentTopology, study,
    mergedIdentityProjection(), state.meshList, state.partMeshAliases);

  // The rail follows the scope too (deliverable 4: "pre-filtered to just the
  // parts included in that study/topology"). Before this, `trace` scoped the
  // 3D scene and left the parts panel listing every installed mesh in the
  // repo -- the same gap `filter-element` closed one element down.
  if (arrival.scopeParts) {
    setPanelFilter(AA.planScopeFilter(state.currentTopology, study,
      state.meshList, state.partMeshAliases));
  }

  state.scene.clearMarks();
  if (plan.ghosts.length) {
    await AA.exec([state.transparentParts ? "ghost" : "isolate", ...plan.ghosts]);
  } else {
    state.scene.listOpenParts().forEach((sha) => state.scene.setVisible(sha, false));
    renderPartsPanel();
    setSceneEmptyState(plan.missingParts.length ? plan.missingParts : null,
      plan.missingParts.length ? null
        : "Nothing in this selection names a part -- there is nothing to show in 3D.");
  }
  for (const mark of plan.marks) {
    await AA.exec(["mark-face", mark.sha256, String(mark.faceId)]);
  }
  renderDetail();

  const notes = [];
  if (plan.missingParts.length) notes.push("no mesh: " + plan.missingParts.join(", "));
  if (plan.unresolvedMarks.length) {
    notes.push(plan.unresolvedMarks.length + " binding(s) point at meshes not installed");
  }
  if (plan.unboundEdges.length) notes.push(plan.unboundEdges.length + " edge(s) unbound");
  setBanner("Traced " + scopeName(study) + ": " + plan.ghosts.length +
    (state.transparentParts ? " part(s) ghosted, " : " part(s) shown, ") +
    plan.marks.length +
    " bound face(s) marked" + (notes.length ? " -- " + notes.join("; ") : ""),
    plan.ghosts.length ? "ok" : "warn");
  const summary = {
    topologyId, studyId: study ? study.id : null,
    ghosted: plan.ghosts, marks: plan.marks,
    missingParts: plan.missingParts,
    unresolvedMarks: plan.unresolvedMarks,
    unboundEdges: plan.unboundEdges,
  };
  window.__lastTrace = summary; // the autotest convention: machine-readable result
  return summary;
}

// What a scope is called, in the reader's words: the study's title, or the
// topology's when the scope is the whole thing.
function scopeName(study) {
  if (study) return study.title || study.id;
  const topology = state.currentTopology;
  return topology ? (topology.title || topology.id) : "this topology";
}

// An arrival that did NOT apply, said out loud. `planArrival` returns this
// only in one case -- auto-select-topology is off and the reader is looking at
// a different topology -- and a launch that silently does nothing is the worst
// possible reading of a checkbox, so it is reported rather than swallowed.
function keptTopologyNote(arrival, topologyId) {
  setBanner("Kept the topology you have open. Tick Topology under " +
    "\"Set up automatically\" to follow a link into " + topologyId + ".", "warn");
  return { topologyId, studyId: null, edgeId: null, applied: false };
}

function cmdCamera(mode, ...rest) {
  if (mode === "reset") {
    fitScope();
    return "reset";
  }
  if (mode === "frame") {
    const shas = rest.length
      ? rest.map((id) => resolveMeshOrThrow(id).sha256)
      : state.scene.listOpenParts().filter((sha) => state.scene.isVisible(sha));
    state.scene.frameParts(shas);
    return shas;
  }
  if (mode === "face") return cameraFace(rest[0], rest.slice(1));
  // camera ease <ms> -- how long an app camera move takes (0: at once).
  if (mode === "ease") {
    const ms = Number(rest[0]);
    if (!(ms >= 0)) throw new Error("camera ease takes milliseconds, got " + JSON.stringify(rest[0]));
    state.scene.cameraEaseMs = ms;
    return ms;
  }
  throw new Error("unknown camera mode \"" + mode + "\" -- known: reset, frame, face, ease");
}

// camera face <mesh> <face> [<face> ...] -- a suggestion line clicked in the
// shell's tree (2026-11-15): the pane turns to those faces, framed on every
// occurrence it draws of the part, and the first takes the pick tint, which
// `deselect face` takes down. Either mode; it writes nothing.
async function cameraFace(identifier, faceTexts) {
  const mesh = resolveMeshOrThrow(identifier);
  const faceIds = faceTexts.map((t) => {
    const id = parseInt(t, 10);
    if (!isFinite(id) || String(id) !== String(t)) throw new Error("camera face needs <mesh> <face id>..., got " + JSON.stringify(t));
    return id;
  });
  if (!faceIds.length) throw new Error("camera face needs <mesh> <face id>...");
  if (state.scene.listOpenParts().indexOf(mesh.sha256) === -1) {
    await state.scene.loadPart(mesh.sha256);
    renderPartsPanel();
  }
  state.scene.setVisible(mesh.sha256, true);
  if (!state.scene.frameFaces(mesh.sha256, faceIds)) throw new Error("part \"" + identifier + "\" has no face " + faceIds[0]);
  state.scene.highlightFace(mesh.sha256, faceIds[0]);
  window.__lastLook = { sha256: mesh.sha256, faceIds };
  return window.__lastLook;
}

function cmdSelectFace(identifier, faceIdText) {
  const mesh = resolveMeshOrThrow(identifier);
  const faceId = parseInt(faceIdText, 10);
  const record = state.scene.faceRecord(mesh.sha256, faceId);
  if (!record) throw new Error("part \"" + identifier + "\" has no face " + faceIdText);
  state.scene.highlightFace(mesh.sha256, faceId);
  state.currentPick = { sha256: mesh.sha256, faceId, record };
  beginWrite();
  renderDetail();
  // The pick needs its own opaque overlay while the body is faded -- a vertex
  // tint at ghost opacity is not a selection a reader can see -- and the face
  // it lands on must stop being drawn as a suggestion. Both are the suggest
  // verb's job, so this asks for it rather than reaching into the marks.
  refreshSuggestions();
  return state.currentPick;
}

// highlight <topology> <edge> | highlight clear -- tint one edge's bound face
// while the viewer's pointer rests on that edge's row (handoff the_3d_pane_
// opens_in_the_mode_the_study_wants, deliverable 3). A viewing aid on what is
// drawn: it opens nothing, picks nothing and writes nothing, so it runs in
// sweep mode too (the tint rides the moving part at the current frame).
//
// It borrows the pick's tint, so it gives the pick back: clearing a highlight
// while a face is picked re-tints the pick rather than leaving nothing.
//
// An edge with nothing to tint is not an error -- most edges of a study are
// unbound -- so the answer is a line in this app's own console output and the
// return value, never the banner.
//
// `highlight <topology> <edge> <from|to>` narrows to one END of the edge --
// the sweep rail's node features (handoff the_sweep_rail_shows_the_mechanism).
// Clearing in sweep mode puts back what the rail has selected, the same way it
// puts back the pick.
function cmdHighlight(topologyId, edgeId, direction) {
  if (topologyId === "clear" && edgeId === undefined) {
    const pick = state.currentPick;
    const inspected = state.sweep && state.sweep.inspect && state.sweep.inspect.faces;
    if (inspected && inspected.length) state.scene.highlightFaces(inspected);
    else if (pick) state.scene.highlightFace(pick.sha256, pick.faceId);
    else state.scene.clearHighlight();
    window.__lastHighlight = null;
    state.model.emphasis = null;
    applyModelStyle();
    setHighlightAction(null);
    return null;
  }
  if (!topologyId || !edgeId) throw new Error("highlight needs <topology> <edge>, or clear");
  if (direction !== undefined && AA.DIRECTIONS.indexOf(direction) === -1) {
    throw new Error("highlight's third word is one of " + AA.DIRECTIONS.join(", ") +
      ", got " + JSON.stringify(direction));
  }
  // The model layer's line for the edge lights with it, bound or not: the
  // line is drawn from anchors, which every edge has.
  state.model.emphasis = state.currentTopology && state.currentTopology.id === topologyId ? edgeId : null;
  applyModelStyle();
  // In sweep mode the edge is an action on the scene: its parts solid, the
  // rest dimmed, for as long as the page highlights it -- a grid row hovered,
  // or the one selected. The camera stays: the same verb is the grid's hover.
  const sweepTopo = sweepTopology();
  const sweepEdge = sweepTopo && sweepTopo.id === topologyId &&
    (sweepTopo.edges || []).find((e) => e.id === edgeId);
  setHighlightAction(sweepEdge ? edgeAction(sweepTopo, sweepEdge, direction || null) : null);
  const open = new Set(state.scene.listOpenParts());
  const plan = AA.planHighlight(mergedIdentityProjection(), topologyId, edgeId,
    (sha) => open.has(sha), direction);
  window.__lastHighlight = plan.face;
  if (!plan.face) {
    window.__lastHighlightNote = plan.note;
    return null;
  }
  state.scene.highlightFace(plan.face.sha256, plan.face.faceId);
  return plan.face;
}

// The page's highlighted edge, as the scene's action (actionInView); null
// lets go. Sweep mode only -- bind mode's highlight is a tint and no more.
function setHighlightAction(action) {
  const sweep = state.sweep;
  if (!sweep) return;
  sweep.highlightAction = action && action.about.length ? action : null;
  applyLooks();
}

// deselect [face|element|all] -- select-face's and select-edge's undo
// (deliverable 3). Jeff: "I accidentally clicked a face … but there's no way to
// deselect a surface." Until now `state.currentPick` was cleared by a click
// into empty space and the orange tint was NOT: scene.restoreColors was only
// ever reachable from inside highlightFace, so nothing on any path could put a
// face back.
//
// A verb first, and the three UI surfaces all drive it (the empty-space click,
// the re-click toggle, the selected element row) -- the standing architecture
// rule for this app. Clearing something that is already clear is not an error:
// this is an undo, and an undo that throws when there is nothing to undo makes
// every caller check first.
function cmdDeselect(target) {
  const what = target || AA.DESELECT_TARGETS[0];
  if (AA.DESELECT_TARGETS.indexOf(what) === -1) {
    throw new Error("deselect takes one of " + AA.DESELECT_TARGETS.join(", ") +
      ", got " + JSON.stringify(target));
  }
  const cleared = { face: null, element: null };
  if (what === "face" || what === "all") {
    // The tint and the pick come down together -- they are one fact, and the
    // bug being fixed is exactly them disagreeing.
    cleared.face = state.currentPick;
    state.scene.clearHighlight();
    state.currentPick = null;
  }
  if (what === "element" || what === "all") {
    cleared.element = state.selectedEdge ? state.selectedEdge.id : null;
    state.selectedEdge = null;
    renderElementList();
  }
  renderDetail();
  // Letting go of the face takes its overlay down; letting go of the ELEMENT
  // takes the whole suggestion display down, bodies included.
  refreshSuggestions();
  paintProposals().catch((err) => setBanner(err.message, "error"));
  return cleared;
}

// filter-element [<edge or node id>] -- scope the left rail to ONE element
// (deliverable 2); with no argument, lift the filter. One verb rather than a
// `filter-element` / `show-all` pair: "show everything" is this filter's own
// empty value, not a second operation, and a UI control that lifts a filter
// and a deep link that arrives with none then run the same line.
function cmdFilterElement(target) {
  if (!target) {
    clearPanelFilter();
    renderElementList();
    renderPartsPanel();
    return null;
  }
  if (!state.currentTopology) {
    throw new Error("no topology selected -- run select-topology first");
  }
  const plan = AA.planPanelFilter(state.currentTopology, target,
    state.meshList, state.partMeshAliases);
  if (!plan.kind) {
    throw new Error("no edge or node \"" + target + "\" in topology \"" +
      state.currentTopology.id + "\"");
  }
  setPanelFilter(plan);
  return plan;
}

// One scope onto the rail, whatever produced it -- `planPanelFilter`'s element
// plan or `planScopeFilter`'s study/topology plan. They are the same shape on
// purpose (commands.js), so there is one setter and one pair of renderers.
function setPanelFilter(plan) {
  state.panelFilter = plan;
  renderElementList();
  renderPartsPanel();
  renderRailFilter();
}

function cmdSelectTopology(topologyId) {
  if (!state.topologyProjection) throw new Error("no topology projection loaded yet");
  if (!state.topologyProjection.topologies.some((t) => t.id === topologyId)) {
    throw new Error("unknown topology \"" + topologyId + "\"");
  }
  selectTopology(topologyId);
  return topologyId;
}

function cmdSelectStudy(studyId) {
  if (!state.currentTopology) throw new Error("no topology selected -- run select-topology first");
  if (!(state.currentTopology.studies || []).some((s) => s.id === studyId)) {
    throw new Error("unknown study \"" + studyId + "\" in topology \"" + state.currentTopology.id + "\"");
  }
  selectStudy(studyId);
  return studyId;
}

function cmdSelectEdge(edgeId) {
  if (!state.currentTopology) throw new Error("no topology selected -- run select-topology first");
  const edge = state.currentTopology.edges.find((e) => e.id === edgeId);
  if (!edge) throw new Error("unknown edge \"" + edgeId + "\" in topology \"" + state.currentTopology.id + "\"");
  selectEdge(edge);
  return edgeId;
}

// goto <topology> <edge> [study] -- deliverable 3's deep link, expressed as
// three calls to the verbs above (never a parallel code path). When `study`
// is omitted, the first study whose selection carries `edge` is used, so a
// link needs only the two ids that actually identify "which dimension" --
// naming the study too is an optional disambiguator when more than one
// study crosses the same edge.
async function cmdGoto(topologyId, edgeId, studyId) {
  // Arriving at an element is arriving in BIND mode: a goto while a sweep is
  // playing leaves it first (handoff the_3d_pane_opens_in_the_mode_the_study_
  // wants -- the viewer's pane posts a goto when the reader moves from a
  // kinematic study to a chain study, and a binding is only ever made at the
  // as-modelled pose sweep mode moves away from). leaveSweep restores the
  // scene exactly and is a no-op outside sweep mode.
  //
  // A pick that cannot show anything changes nothing: asked before the sweep
  // is left or a part unloaded, because leaving is what blanks the scene. It
  // is a sweep-mode question -- outside sweep there is no scene to strand, and
  // the rail's filter line already says why nothing is isolated.
  if (state.sweep && edgeId) {
    const target = ((state.topologyProjection && state.topologyProjection.topologies) || [])
      .find((t) => t.id === topologyId) || state.currentTopology;
    const refusal = AA.planGotoRefusal(target, edgeId, state.meshList, state.partMeshAliases);
    if (refusal) {
      state.rowNotes[edgeId] = { text: refusal.text, nodeIds: refusal.nodeIds };
      renderSweepRail();
      return { topologyId, edgeId, applied: false, refused: refusal.kind, note: refusal.text };
    }
  }
  leaveSweepForBind();
  const arrival = AA.planArrival({
    auto: state.autoSteps,
    currentTopologyId: state.currentTopology && state.currentTopology.id,
    topologyId,
  });
  if (!arrival.applies) return keptTopologyNote(arrival, topologyId);
  if (arrival.selectTopology) cmdSelectTopology(topologyId);
  const topology = state.currentTopology;
  let targetStudyId = studyId || null;
  if (!targetStudyId && edgeId) {
    const owning = (topology.studies || []).find((s) => (s.selection || []).includes(edgeId));
    if (owning) targetStudyId = owning.id;
  }
  if (targetStudyId && arrival.selectStudy) cmdSelectStudy(targetStudyId);
  // The whole topology, asked for -- no study and no element, the shell's
  // topology row -- lists every edge rather than whichever study happens to
  // be first, so every open suggestion on it is reachable from there (handoff
  // a_rail_row_with_a_proposal_says_so_and_accepts_it_in_place).
  else if (!targetStudyId && !edgeId && arrival.selectStudy) wholeTopology();
  // The edge is never gated: it is the thing the reader clicked on, and the
  // three checkboxes are about how much CONTEXT comes with it.
  if (edgeId) cmdSelectEdge(edgeId);
  state.lastEntry = { topologyId, studyId: studyId || null, edgeId: edgeId || null, trace: false };

  // Arriving AT one element scopes the rail to it (handoff flyout_resize_
  // annotator_filter_and_deselect, deliverable 2) -- this is the "entered
  // from" Jeff's note names, and `goto` is the one verb that means it.
  // `select-edge` deliberately does not: it is what clicking a row in the rail
  // runs, and a rail that collapsed to the row you just clicked would be
  // unusable. Arriving with no edge LIFTS any filter a previous goto left, so
  // a whole-topology link is never read through a stale scope.
  //
  // ...and it now ISOLATES that element's parts in the 3D view as well as in
  // the two lists (annotate_hint_bar_and_context_autofilter, deliverable 2:
  // Jeff -- "you already know the 3d body, the topology, the study, the
  // component, etc, so all of these should be filtered automatically"). The
  // link's own `isolate=` param, where one is present, still runs after this
  // and wins: an explicitly named part beats a derived one.
  if (!arrival.scopeParts) {
    return { topologyId, studyId: targetStudyId, edgeId: edgeId || null, applied: true };
  }
  const plan = cmdFilterElement(edgeId || null);
  const shas = ((plan && plan.parts) || [])
    .map((p) => p.sha256).filter(Boolean);
  // Never on an empty list: `isolate` with nothing to show would blank the
  // scene, and a gap edge that names no part at all has nothing to isolate.
  if (shas.length) {
    await AA.exec([state.transparentParts ? "ghost" : "isolate", ...shas]);
  }
  renderDetail();
  return { topologyId, studyId: targetStudyId, edgeId: edgeId || null, applied: true };
}

// --- the settings verbs (deliverables 3 and 4) -----------------------------
//
// Every checkbox on this page drives one of these rather than poking state:
// the standing everything-is-a-command rule, and the reason a future driver
// can turn the same switches a reader can.

// auto-filter <topology|study|part> <on|off> -- one step of an arrival, on or
// off. Turning `part` off LIFTS the current scope immediately and turning it
// back on re-applies the last arrival: "returns that control to manual"
// (deliverable 3) has to be something the reader can see happen, not a
// promise about the next launch.
async function cmdAutoFilter(key, value) {
  if (AA.AUTO_STEP_KEYS.indexOf(key) === -1) {
    throw new Error("auto-filter takes one of " + AA.AUTO_STEP_KEYS.join(", ") +
      ", got " + JSON.stringify(key));
  }
  const on = AA.parseOnOff(value);
  state.autoSteps[key] = on;
  AA.writeStoredAutoSteps(prefStore(), state.autoSteps);
  // Two independent statements, not an if/else: turning the scope OFF and
  // turning it back ON are different jobs (one lifts what is on screen, the
  // other re-runs an arrival), and an else-branch makes each one a fallback
  // for the other -- which is how a mutation dropping the lift went on
  // lifting, through a replay whose own topology re-select clears the scope.
  if (key === "part" && !on) cmdFilterElement(null);
  if (key === "part" && on && state.lastEntry) await replayLastEntry();
  return Object.assign({}, state.autoSteps);
}

// transparency <on|off> -- Jeff: "Definitely include an option to enable/
// disable transparency." One setting for both entry shapes (scope-level and
// element-level), applied to what is on screen NOW as well as remembered for
// the next arrival -- a display toggle that only takes effect on the next
// launch is a toggle nobody trusts.
function cmdTransparency(value) {
  const on = AA.parseOnOff(value);
  state.transparentParts = on;
  AA.writeStoredTransparency(prefStore(), on);
  state.scene.listOpenParts().forEach((sha) => {
    if (state.scene.isVisible(sha)) state.scene.setGhost(sha, on);
  });
  // ...where a study or a sweep owns the looks, as its rule reads the setting.
  applyLooks();
  renderHintPanel();
  return on;
}

// --- face suggestions (handoff annotate_face_suggestions) ------------------
//
// Jeff: "you can greatly narrow it down (diameters require cylindrical
// surfaces, flanges require planar surfaces, etc), so we could display the
// body as transparent and then use a different color for suggested surfaces,
// and another color for currently selected surface (if any)."
//
// The rules and the geometry are in suggestions.js / face_geometry.js, both
// pure; this half is the three impure things they cannot do -- read a mesh's
// buffers, paint the scene, and remember which bodies the display faded.
//
// THE FENCE: a suggestion is colour and nothing else. Nothing below selects a
// face, and nothing below writes an event. `mark-face`'s own overlay
// machinery does the drawing, in the `suggested` role.

// One mesh's faces, classified once per session. Reads through the storage
// adapter directly rather than through the scene, because a REFERENCE face
// (the other half of an interface, on the adjacent part) can live on a part
// nobody has opened -- and classifying a shape does not require rendering it.
// One classification per part at a time: the arm starts one, and a click
// that needs the classes before it ends (a pick's surface siblings) waits for
// THAT one rather than starting a second over the same 3473 faces.
const faceClassesPending = new Map();
function ensureFaceClasses(sha256) {
  if (state.faceClasses[sha256]) return Promise.resolve(state.faceClasses[sha256]);
  if (!faceClassesPending.has(sha256)) {
    faceClassesPending.set(sha256, classifyFaces(sha256).finally(() => faceClassesPending.delete(sha256)));
  }
  return faceClassesPending.get(sha256);
}

async function classifyFaces(sha256) {
  if (state.faceClasses[sha256]) return state.faceClasses[sha256];
  const manifest = await state.storage.readMeshManifest(sha256);
  if (!manifest) return null;
  const [posBuf, idxBuf, fidBuf] = await Promise.all([
    state.storage.readMeshBuffer(sha256, manifest.positions_file),
    state.storage.readMeshBuffer(sha256, manifest.indices_file),
    state.storage.readMeshBuffer(sha256, manifest.face_ids_file),
  ]);
  if (!posBuf || !idxBuf || !fidBuf) return null;
  const positions = new Float32Array(posBuf);
  state.faceClasses[sha256] = AA.classifyPartFaces(
    manifest.faces, positions, new Uint32Array(idxBuf),
    new Uint32Array(fidBuf));
  state.faceBuffers[sha256] = { positions, ranges: AA.faceVertexRanges(manifest.faces) };
  const solids = [];
  manifest.faces.forEach((f) => { solids[f.face_id] = f.solid_id; });
  state.faceSolids[sha256] = { solids, count: new Set(manifest.faces.map((f) => f.solid_id)).size };
  return state.faceClasses[sha256];
}

// The faces that go with a picked one (AA.surfaceSiblings, handoff a_feature_
// is_bound_once_to_a_set_of_faces): `swept` -- the same surface, joined to it
// (a cylinder the STEP split), always taken; `offered` -- the same surface,
// not joined (two seats of one bore, coplanar feet), taken on the human's
// word. Ids only; nothing when the part's classes cannot be read.
async function surfaceSiblingsOf(sha256, faceId) {
  const classes = await timed("face classes", () => ensureFaceClasses(sha256).catch(() => null));
  const buffers = state.faceBuffers[sha256];
  if (!classes || !buffers) return { swept: [], offered: [] };
  return timed("surface siblings", async () => AA.surfaceSiblings(classes, faceId,
    (a, b) => AA.facesTouch(buffers.positions, buffers.ranges, a, b)));
}

// The surface `faceIds` are on, now: each face and the faces of its surface
// joined to it, once the part's classes are read (surfaceSiblingsOf has
// read them); the faces as given until then. What a suggestion line stands
// for in the feature's form -- a click on it takes the surface, as a click
// in the scene does.
function surfaceNow(sha256, faceIds) {
  const classes = state.faceClasses[sha256];
  const buffers = state.faceBuffers[sha256];
  if (!classes || !buffers) return faceIds.slice();
  const out = new Set();
  for (const f of faceIds) {
    out.add(f);
    AA.surfaceSiblings(classes, f, (a, b) => AA.facesTouch(buffers.positions, buffers.ranges, a, b))
      .swept.forEach((g) => out.add(g));
  }
  return Array.from(out).sort((a, b) => a - b);
}

// One face of an open part, as an event's geometry key.
function faceGeometryKey(sha256, faceId) {
  const record = state.scene.faceRecord(sha256, faceId);
  if (!record) throw new Error("face " + faceId + " is not on an open part");
  return AA.geometryKeyOfPick({ sha256, faceId, record });
}

// The feature an end of `edgeId` IS, on `topology` (VA.endFeatureKey).
function endFeature(topology, edgeId, direction) {
  return window.ViewerApp.endFeatureKey(topology, edgeId, direction);
}

// --- the mate (handoff a_suggestion_names_its_face_and_the_mating_side_
// ranks_the_candidates, 2026-11-15) ------------------------------------------
//
// Once one side of an interface is bound, the other side's faces are ranked
// by how they mate with it, where the open model draws both parts
// (AA.rankMatingFaces). Kept per model in `state.mates` and read by three
// places: the armed pick (its faces pre-lit), a joint end's and an element's
// candidate list, and the tree the shell mirrors (`mates`, per feature). It
// ranks and colours; nothing here writes.

// { sha256: [placement] }: where `topology` draws each part.
function placementsOf(topology) {
  const occ = occurrencesFor(topology);
  const out = {};
  if (!occ) return out;
  Object.keys(occ.byMesh || {}).forEach((sha) => { out[sha] = (occ.byMesh[sha] || []).map((o) => o.placement); });
  return out;
}

// A model feature's key, as VA.endFeatureKey answers an end: its identity --
// which, for a feature a finer model moved onto a member, names the part the
// model it reuses ids from puts it on (topology.feature_identity_key).
function featureKeyOf(topology, feature) {
  return feature.identity || { topology_id: topology.id, part: feature.part, node: feature.node };
}

// A model feature's own edge ends on `topology` (the ends whose feature it
// is, VA.endFeatureKey): [{edgeId, direction}].
function featureEnds(topology, feature) {
  const VA = window.ViewerApp;
  const want = VA.featureToken(featureKeyOf(topology, feature));
  const out = [];
  for (const e of topology.edges || []) {
    for (const d of AA.DIRECTIONS) {
      const k = e[d] === feature.node ? VA.endFeatureKey(topology, e.id, d) : null;
      if (k && VA.featureToken(k) === want) out.push({ edgeId: e.id, direction: d });
    }
  }
  return out;
}

// The model feature an end is, on `topology`, or null.
function featureAt(topology, edgeId, direction) {
  const VA = window.ViewerApp;
  const k = VA.endFeatureKey(topology, edgeId, direction);
  const features = (topology && topology.model && topology.model.features) || [];
  const want = VA.featureToken(k);
  return k ? features.find((f) => VA.featureToken(featureKeyOf(topology, f)) === want) || null : null;
}

// The faces bound on the other side of a feature: what AA.gatherFaceReferences
// reads at each of its own ends, on any other part, once each.
function mateReferences(topology, ends, ownSha, view) {
  const out = [];
  const seen = new Set();
  for (const end of ends) {
    for (const r of AA.gatherFaceReferences(topology, end.edgeId, end.direction, view)) {
      const key = r.sha256 + "|" + r.faceId;
      if (r.sha256 === ownSha || seen.has(key)) continue;
      // A dimension within one part names that part's other feature, not a mate.
      if (r.source === "other_end" && AA.edgeWithinOnePart(topology, r.edgeId)) continue;
      seen.add(key);
      out.push(r);
    }
  }
  return out;
}

// The topology part a mesh is, for a reason's words ("coaxial with blade
// bonded assembly"), or null.
function partNameOfMesh(topology, sha256) {
  const part = ((topology && topology.parts) || []).find((p) => {
    const mesh = AA.resolveMeshIdentifier(state.meshList, p.id, state.partMeshAliases);
    return mesh && mesh.sha256 === sha256;
  });
  return part ? part.name || part.id : null;
}

// Every topology part a mesh is drawn for, in the topology's order: what a
// right-click on it names (two parts can share one model).
function partIdsOfMesh(topology, sha256) {
  return ((topology && topology.parts) || []).filter((p) => {
    const mesh = AA.resolveMeshIdentifier(state.meshList, p.id, state.partMeshAliases);
    return mesh && mesh.sha256 === sha256;
  }).map((p) => p.id);
}

// One feature's faces, ranked by the mate: its part's faces against the faces
// bound on the other side, both where `topology` draws them. Candidate rows
// (AA.endCandidates' shape, kind `mate`); [] when nothing is bound opposite,
// either part has no place in the assembly, or nothing mates.
async function rankMatesAt(topology, ends, partId, view, placements) {
  const mesh = AA.resolveMeshIdentifier(state.meshList, partId, state.partMeshAliases);
  // Each part where IT is, never at every slot its mesh is drawn at: two lugs'
  // bushings share one mesh, and a bore ranked against both would offer the
  // other lug's (AA.partPlacements, 2026-11-21). A part whose place is not
  // known ranks nothing.
  const occ = occurrencesFor(topology);
  const at = (part, sha) => (part && occ
    ? AA.partPlacements(topology, part, state.meshList, state.partMeshAliases, occ)
    : placements[sha] || []);
  const own = mesh ? at(partId, mesh.sha256) : [];
  if (!mesh || !ends.length || !own.length) return [];
  const refs = mateReferences(topology, ends, mesh.sha256, view)
    .map((r) => Object.assign({}, r, { placements: at(AA.referencePart(topology, r, state.meshList,
      state.partMeshAliases), r.sha256) }))
    .filter((r) => r.placements.length);
  if (!refs.length) return [];
  // The class the feature's own words ask for, where they ask: a bore bound
  // opposite a "face" end says nothing about which flat face it is.
  const edge = (topology.edges || []).find((e) => e.id === ends[0].edgeId);
  const node = (topology.nodes || []).find((n) => n.id === (edge && edge[ends[0].direction]));
  const want = AA.endSurfaceClass(edge, node);
  for (const sha of [mesh.sha256].concat(refs.map((r) => r.sha256))) {
    await ensureFaceClasses(sha).catch(() => null);
  }
  const classes = state.faceClasses[mesh.sha256];
  if (!classes) return [];
  const references = refs.map((r) => ({ sha256: r.sha256, faceId: r.faceId,
    record: (state.faceClasses[r.sha256] || [])[r.faceId] || null, placements: r.placements }))
    .filter((r) => r.record && (!want || r.record.surface === want.surface));
  const ranked = AA.rankMatingFaces({ sha256: mesh.sha256, classes, placements: own, references });
  const rows = ranked.map((m) => {
    const reason = AA.mateReason(m, partNameOfMesh(topology, m.mateSha256));
    return { kind: AA.CANDIDATE_ROW_KINDS[2], sha256: m.sha256, faceId: m.faceId, surface: m.surface,
      radius: m.radius, reason, detail: AA.mateDetail(m), bound: false, mate: m };
  });
  // A pattern bound opposite leads with one row: the whole pattern on this
  // part, one cylinder per bound hole (AA.rankOppositePattern, 2026-11-18).
  const solids = state.faceSolids[mesh.sha256] || null;
  const pattern = AA.rankOppositePattern({ sha256: mesh.sha256, classes, placements: own,
    bound: references, solids: solids && solids.solids });
  return pattern ? [patternRow(topology, pattern, solids ? solids.count : 1)].concat(rows) : rows;
}

// The opposite pattern as a candidate row (kind `pattern`): its faces, its
// line ("10 of 10 holes Ø5, coaxial within 0.003 mm") and why it is there.
function patternRow(topology, p, solidCount) {
  return { kind: AA.CANDIDATE_ROW_KINDS[3], sha256: p.sha256, faceId: p.faces[0], faces: p.faces,
    surface: "cylindrical", radius: p.radius, text: AA.oppositePatternLine(p),
    reason: AA.oppositePatternReason(p, partNameOfMesh(topology, p.mateSha256), solidCount),
    detail: AA.OPPOSITE_PATTERN_WORDS.faces.replace("{faces}", p.faces.join(", ")),
    bound: false, pattern: p };
}

// The topology the rail lists: the sweep's, else the open one.
function railTopology() {
  return state.sweep ? sweepTopology() : state.currentTopology;
}

// The pattern row at one end of `topology` holding `faceId` of `sha256`, or
// null: an armed click or a Take on one of its faces offers the whole set.
function patternRowWith(topology, via, sha256, faceId) {
  return mateRowsAt(topology, via).find((r) => r.kind === AA.CANDIDATE_ROW_KINDS[3] &&
    r.sha256 === sha256 && r.faces.indexOf(faceId) !== -1) || null;
}

// The group offer's siblings when the picked face is a face of the pattern
// row: the rest of that set, counted in holes, carried as the offer's
// `opposite` -- else `siblings` as they were.
function withOppositePattern(siblings, row, faceId) {
  if (!row) return siblings;
  const own = new Set([faceId].concat(siblings.swept, siblings.offered));
  return Object.assign({}, siblings, { pattern: row.faces.filter((f) => !own.has(f)),
    holes: row.pattern.holes, opposite: row });
}

// Every unbound feature of the open model with a bound side opposite it,
// ranked (state.mates), recomputed when the record, the model or the
// occurrences change. The newest call wins.
let matesKey = null;
async function refreshMates() {
  const topology = state.sweep ? sweepTopology() : state.currentTopology;
  if (!topology || !state.meshList || !state.meshList.length || !state.scene) return;
  // What the ranking is read from, by identity: the fold itself is rebuilt
  // per call where there is no log to fold (sessionIdentityProjection).
  const key = [topology, state.identityEvents, state.sessionEvents.length, state.identityProjection,
    state.meshList, state.topologyProjection, state.sameSurface];
  if (matesKey && key.every((k, i) => k === matesKey[i])) return;
  matesKey = key;
  await loadOccurrences();
  if (matesKey !== key) return;
  const fold = sessionIdentityProjection();
  const view = AA.identityReadThrough(fold, topology);
  const placements = placementsOf(topology);
  const VA = window.ViewerApp;
  const byFeature = {};
  const byEnd = {};
  const fits = {};
  for (const f of (topology.model && topology.model.features) || []) {
    const record = f.identity && fold && fold.features ? VA.featureRecordOf(fold, f.identity) : null;
    if (record && record.state === VA.FEATURE_STATES[0]) {
      const words = await setFitWords(record);
      if (matesKey !== key) return;
      if (words) fits[f.id] = words;
      continue;
    }
    const ends = featureEnds(topology, f);
    const rows = await rankMatesAt(topology, ends, f.part, view, placements);
    if (matesKey !== key) return;
    if (!rows.length) continue;
    byFeature[f.id] = { edgeId: ends[0].edgeId, direction: ends[0].direction, rows };
    ends.forEach((e) => { byEnd[e.edgeId + "|" + e.direction] = rows; });
  }
  state.mates = { topologyId: topology.id, byFeature, byEnd, fits };
  window.__mates = state.mates;
  if (state.sweep) renderSweepRail(); else renderElementList();
  postEmbedTree(false);
}

// What a bound feature holding several faces IS, in one line, when it is a
// hole pattern (AA.holePattern, AA.patternWords: "10 holes Ø5.5 on a Ø240
// circle") -- else null. Read off the part's own classes, as the pick reads
// them; a measurement of a mesh, never a tolerance.
async function setFitWords(record) {
  const faces = record.faces || [];
  if (faces.length < 2) return null;
  const sha = faces[0].source_step_sha256;
  if (faces.some((f) => f.source_step_sha256 !== sha)) return null;
  const classes = await ensureFaceClasses(sha).catch(() => null);
  if (!classes) return null;
  return AA.patternWords(AA.holePattern(faces.map((f) => classes[f.face_id])));
}

function scheduleMates() {
  refreshMates().catch((err) => console.warn("ranking the mates failed:", err));
}

// The mate rows at one end of `topology` -- the armed pick's own when it is
// armed there -- or [].
function mateRowsAt(topology, via) {
  const a = state.armed;
  if (a && topology && a.topologyId === topology.id && a.edgeId === via.edgeId &&
      a.direction === via.direction && a.mates) return a.mates;
  const m = state.mates;
  if (!m || !topology || m.topologyId !== topology.id) return [];
  return m.byEnd[via.edgeId + "|" + via.direction] || [];
}

// An end's candidate list with its mates: the agent's proposals first, then
// the faces that mate with the side bound opposite, then the contact
// engine's -- each face once.
function candidatesWithMates(rows, topology, via) {
  const mates = mateRowsAt(topology, via);
  if (!mates.length) return rows;
  const listed = new Set(rows.map((r) => r.sha256 + "|" + r.faceId));
  const proposed = rows.filter((r) => r.kind === AA.CANDIDATE_ROW_KINDS[0]);
  // The pattern row is a set, never one face: it is kept whatever its first
  // face is listed as.
  const fresh = mates.filter((r) => r.kind === AA.CANDIDATE_ROW_KINDS[3] || !listed.has(r.sha256 + "|" + r.faceId));
  const freshKeys = new Set(fresh.filter((r) => r.kind !== AA.CANDIDATE_ROW_KINDS[3])
    .map((r) => r.sha256 + "|" + r.faceId));
  return proposed.concat(fresh, rows.filter((r) => r.kind !== AA.CANDIDATE_ROW_KINDS[0] &&
    !freshKeys.has(r.sha256 + "|" + r.faceId)));
}

// The armed pick's ranked faces, pre-lit in the suggestion colour (the first
// AA.CANDIDATES_LISTED, as its list shows them); or the colour taken down.
function paintArmedMates() {
  if (!state.scene) return;
  state.scene.clearMarks("suggested");
  const a = state.armed;
  if (!a || !a.mates) return;
  a.mates.slice(0, AA.CANDIDATES_LISTED).forEach((r) => (r.faces || [r.faceId])
    .forEach((f) => state.scene.markFace(r.sha256, f, "suggested")));
  window.__armedMates = a.mates.map((r) => ({ sha256: r.sha256, faceId: r.faceId }));
}

// Every mesh a suggestion for `edge` could need read: the element's own part,
// and every part a nearby binding points at. Done before planning rather than
// inside it, because the planner is pure and cannot fetch -- and a reference
// whose mesh went unread silently loses the narrowing it would have supplied.
async function loadClassesForSuggestion(edge, identity) {
  const wanted = [];
  const mesh = edge.part
    ? AA.resolveMeshIdentifier(state.meshList, edge.part, state.partMeshAliases)
    : null;
  if (mesh) wanted.push(mesh.sha256);
  for (const direction of AA.DIRECTIONS) {
    AA.gatherFaceReferences(state.currentTopology, edge.id, direction, identity)
      .forEach((reference) => {
        if (wanted.indexOf(reference.sha256) === -1) wanted.push(reference.sha256);
      });
  }
  for (const sha of wanted) {
    try {
      await ensureFaceClasses(sha);
    } catch (err) {
      // A mesh that cannot be read costs its own narrowing and nothing else:
      // the planner treats an unclassified reference as "not known", which is
      // the truth about it.
      setBanner("Could not read the shapes of one part: " + err.message, "warn");
    }
  }
}

// WHY THE SUGGESTION DISPLAY DOES NOT FADE THE BODY ITSELF, which was the one
// real design decision in this handoff and it went the other way first.
//
// A candidate can be a bore's inner wall, which is behind the part, so an
// opaque body hides the very face the page is pointing at -- and the handoff
// asks for the body to render transparent while suggestions are up. The first
// build therefore faded the suggested part unconditionally and put it back
// afterwards. The browser tier caught what that costs: with suggestions on,
// unticking **See-through parts** did nothing a reader could see, because the
// suggestion display immediately faded the body again. A control that does
// nothing is worse than a body you have to rotate.
//
// So translucency has ONE owner -- the `transparency` verb and its checkbox --
// and the suggestion display asks for whatever that says. It is on by default,
// so the handoff's display state is what a reader meets; a reader who turns it
// off has said they want solid bodies, and gets them, with the candidates
// still coloured on every face they can see.

// suggest -- colour the faces that could be the selected element's feature.
// Recomputed rather than cached, because everything it reads can change under
// it: the element, the pick, and (after a bind) the bindings themselves.
//
// A verb, so the thing a click does is the thing a driver can ask for -- and,
// unlike the checkbox, it is never gated: a verb typed by hand does what it
// says, the same rule the select-* verbs follow.
async function cmdSuggest() {
  state.scene.clearMarks("suggested");
  state.scene.clearMarks("picked");
  state.scene.clearMarks("contact");
  state.suggestionPlan = null;
  state.contactRows = { edge: null, rows: [] };
  const edge = state.selectedEdge;
  if (!edge || !state.currentTopology) {
    renderDetail();
    return null;
  }
  const identity = mergedIdentityProjection();
  await loadClassesForSuggestion(edge, identity);
  const plan = AA.planFaceSuggestions({
    topology: state.currentTopology,
    edgeId: edge.id,
    identityProjection: identity,
    meshes: state.meshList,
    aliases: state.partMeshAliases,
    faceClasses: state.faceClasses,
    // Where the open model draws each part: the mate stage reads it
    // (AA.rankMatingFaces), before anything the part says about itself.
    placements: placementsOf(state.currentTopology),
  });
  state.suggestionPlan = plan;
  state.contactRows = { edge: edge.id,
    rows: AA.contactRowsFor(state.contactSuggestions, state.currentTopology, edge.id) };
  const focus = focusedContact();
  const touching = focus ? AA.contactFaces(focus.candidate) : [];

  // Nothing suggested renders the ORDINARY view -- not a faded ghost of a body
  // with no marks on it, which says "look here" about nothing (the handoff's
  // own requirement, and the standing rule that an absent feature shows
  // nothing at all).
  if (!plan.faces.length && !touching.length) {
    renderDetail();
    return plan;
  }

  // The face under the pick is drawn as the PICK and not as a suggestion: two
  // opaque overlays on one face would z-fight, and "you picked this" is the
  // more specific of the two claims. A face of the pair that touches is drawn
  // as that, for the same reason: it is the narrower claim of the two.
  const picked = state.currentPick;
  const isPicked = (f) => !!picked && picked.sha256 === f.sha256 && picked.faceId === f.faceId;
  const isTouching = (f) => touching.some((t) => t.sha256 === f.sha256 && t.faceId === f.faceId);
  const faces = plan.faces.filter((f) => !isPicked(f) && !isTouching(f));
  const shas = [];
  plan.faces.concat(touching)
    .forEach((f) => { if (shas.indexOf(f.sha256) === -1) shas.push(f.sha256); });

  for (const sha of shas) {
    if (state.scene.listOpenParts().indexOf(sha) === -1) await state.scene.loadPart(sha);
    state.scene.setVisible(sha, true);
    // Translucency per the See-through setting and never against it -- see the
    // note above cmdSuggest for what forcing it cost.
    state.scene.setGhost(sha, state.transparentParts);
  }
  faces.forEach((f) => state.scene.markFace(f.sha256, f.faceId, "suggested"));
  touching.filter((f) => !isPicked(f))
    .forEach((f) => state.scene.markFace(f.sha256, f.faceId, "contact"));
  if (picked && shas.indexOf(picked.sha256) !== -1) {
    state.scene.markFace(picked.sha256, picked.faceId, "picked");
  }
  renderPartsPanel();
  renderDetail();
  return plan;
}

// auto-suggest <on|off> -- whether selecting an element does the above.
// `transparency`'s shape exactly: persisted, and applied to what is on screen
// NOW as well as remembered, because a display toggle that only takes effect
// on the next selection is a toggle nobody trusts.
async function cmdAutoSuggest(value) {
  const on = AA.parseOnOff(value);
  state.faceSuggestions = on;
  AA.writeStoredSuggestions(prefStore(), on);
  if (on) {
    await cmdSuggest();
    return on;
  }
  state.scene.clearMarks("suggested");
  state.scene.clearMarks("picked");
  state.scene.clearMarks("contact");
  state.suggestionPlan = null;
  state.contactRows = { edge: null, rows: [] };
  renderDetail();
  return on;
}

// The rows `suggest` found for the element still selected, or [].
function currentContactRows() {
  const edge = state.selectedEdge;
  const found = state.contactRows;
  return edge && found && found.edge === edge.id ? found.rows : [];
}

// The candidate in focus: the one a click on the list chose for THIS element,
// or the top candidate of the first row. {row, candidate} or null.
function focusedContact() {
  const rows = currentContactRows();
  if (!rows.length) return null;
  const f = state.contactFocus;
  if (f && state.selectedEdge && f.selected === state.selectedEdge.id && state.currentTopology) {
    const hit = AA.findContact(state.contactSuggestions, state.currentTopology.id, f.edge, f.rank);
    if (hit) return hit;
  }
  return { row: rows[0].row, candidate: rows[0].row.candidates[0] };
}

// frame-contact <edge> [rank] -- puts one listed candidate in focus, colours
// its two features in the contact colour, and frames the camera on them (the
// box the projection carries, in the assembly frame). Rank 1 when omitted.
// Like `suggest` it selects nothing and writes nothing: the pick is the
// reader's.
async function cmdFrameContact(edgeId, rank) {
  if (!state.currentTopology) throw new Error("no topology selected");
  if (!edgeId) throw new Error("frame-contact needs an edge id");
  const n = rank === undefined ? 1 : Number(rank);
  const hit = AA.findContact(state.contactSuggestions, state.currentTopology.id, edgeId, n);
  if (!hit) throw new Error("no touching faces numbered " + n + " for " + edgeId);
  state.contactFocus = {
    selected: state.selectedEdge ? state.selectedEdge.id : null, edge: edgeId, rank: n };
  if (currentContactRows().length) {
    await cmdSuggest();
  } else {
    state.scene.clearMarks("contact");
    for (const f of AA.contactFaces(hit.candidate)) {
      if (state.scene.listOpenParts().indexOf(f.sha256) === -1) await state.scene.loadPart(f.sha256);
      state.scene.setVisible(f.sha256, true);
      state.scene.markFace(f.sha256, f.faceId, "contact");
    }
    renderPartsPanel();
  }
  state.scene.frameBox(hit.candidate.box.min, hit.candidate.box.max);
  return { edge: edgeId, rank: n };
}

// What every UI path that changes the element or the pick calls. Goes through
// the verb (never around it), does nothing while the reader has the setting
// off, and reports a failure on the banner rather than rejecting into a click
// handler nobody awaits.
async function refreshSuggestions() {
  if (!state.faceSuggestions) return null;
  try {
    return await AA.exec(["suggest"]);
  } catch (err) {
    setBanner(err.message, "error");
    return null;
  }
}

// --- sweep mode (handoff kinematic_sweep_animation) ------------------------
//
// Jeff: "I need a way to review/verify the results, and an animated sweep
// would be the most ideal ... even better would be to anchor the 3d bodies to
// the kinematic rigid bodies and animate those through the sweep."
//
// This half is the impure one, as everywhere else in this app: reading the
// run through the storage adapter, resolving each body's parts to mesh
// occurrences, driving the scene and painting the bar. Every number it shows
// and every decision it makes comes out of sweep.js, which a test in Node can
// call.
//
// THIS MODE WRITES ONE THING: an armed pick's `bound` event (cmdArm /
// armedClick, since 2026-10-29), and only at the as-modelled pose -- arming
// seeks there and any transport verb ends the arm. Otherwise it is a viewer
// of another repo's solver output, and face picking is switched off outright
// whenever the linkage is away from the as-modelled pose every binding in
// this repo is about.

// What the console says when nothing has published a run yet. Plain words and
// nothing to paste, the posture AA.NO_PROJECTION_NOTICE set: this page has no
// transport that could ask anything to produce one.
const NO_SWEEP_RUNS = "No solver runs have been published into this " +
  "repository yet. They are produced by the linkage solver.";

function sweepState() {
  if (!state.sweep) throw new Error("not in sweep mode — load a run first");
  return state.sweep;
}

// sweep <run-id> [kinematic study] | latest | off
//
// The optional second word is the kinematic study the run was opened from
// (handoff the_sweep_rail_shows_the_mechanism): the viewer's pane passes it,
// `?sweep=<run>&kinematic=<study>` boots with it, and the rail then lists that
// study's contributors. A study the projection does not carry -- or no
// projection at all -- is a rail without that group, never an error. So is a
// study that folded a DIFFERENT run (AA.sweepStudyFor), and that one says why
// on the banner and in the console's result: its numbers are not this run's.
async function cmdSweep(target, studyId) {
  const want = String(target == null ? "" : target).trim();
  if (!want) throw new Error("sweep takes a run, or \"latest\", or \"off\"");
  if (want === "off") return leaveSweep();

  // Newest first by each run's own `ts` -- the adapter's answer, through
  // AA.orderSweepRuns. Read every time, because the picker offers them all.
  state.sweepRuns = await state.storage.listSweepRuns();
  let runId = want;
  if (want === "latest") {
    if (!state.sweepRuns.length) throw new Error(NO_SWEEP_RUNS);
    runId = state.sweepRuns[0].runId;
  }
  const doc = await state.storage.readSweepRun(runId);
  if (!doc) throw new Error("there is no published run called " + runId);
  // Throws naming the schema it found -- including the one case a reader is
  // most likely to hit, a v0 run that carries measurements and no poses.
  const artifact = AA.readSweepArtifact(doc);
  let study = null;
  let studyDecimals = null;
  if (studyId) {
    const kinematic = state.storage.readKinematicProjection
      ? await state.storage.readKinematicProjection() : null;
    study = ((kinematic && kinematic.studies) || []).find((s) => s.id === studyId) || null;
    studyDecimals = kinematic ? kinematic.display_decimals : null;
  }
  const paired = AA.sweepStudyFor(study, artifact.runId);
  study = paired.study;
  artifact.topologyId = AA.sweepPlaysOn(artifact.topologyId, !!study, state.currentTopology);

  if (state.armed) disarmPick("left");
  if (state.sweep) leaveSweep();
  const structure = AA.sweepStructure(artifact);
  const trails = AA.sweepTrails(artifact);
  state.sweep = {
    artifact, structure, trails,
    driverValues: AA.sweepDriverValues(artifact),
    // Where face picking works, computed once per loaded run (AA.
    // sweepAsModelledIndex): null when no frame of the run qualifies.
    asModelledIndex: AA.sweepAsModelledIndex(artifact),
    index: 0,
    // The continuous wall-clock position tickSweep integrates, kept apart
    // from `index` because reduced motion rounds `index` for DISPLAY -- see
    // tickSweep's own comment for why feeding the rounded value back into
    // itself would stall playback. Resynced to `index` by every manual
    // navigation (setSweepIndex), so a seek or a step while playing is never
    // undone by the next frame's advance.
    playbackPosition: 0,
    playing: false,
    speed: AA.SWEEP_DEFAULT_SPEED,
    // Ping-pong by default: Jeff's own description of what he wants to watch
    // is the sweep running out "and back".
    loop: "pingpong",
    direction: 1,
    layers: Object.assign({}, AA.SWEEP_DEFAULT_LAYERS),
    // Per body: which occurrence was chosen, the residual, and the refusal
    // when there was one. Written by anchorSweepBodies below and read by the
    // bar's disclosure -- never by the renderer, which just gets matrices.
    bodies: [],
    // Per mesh, what moves and what stays (AA.sweepDrawPlan), and every mesh
    // this run anchors at all -- built once, after the bodies resolve.
    plan: {},
    anchored: [],
    // What was on screen before, so leaving restores it exactly. Nothing is
    // HIDDEN on the way in any more: an opened part this run does not move
    // sits where the assembly puts it, which is the mechanism's context.
    restoreVisible: state.scene.listOpenParts()
      .map((sha) => ({ sha, visible: state.scene.isVisible(sha),
        ghost: state.scene.isGhosted(sha) })),
    // Parts this mode opened, unloaded again on the way out: "leaving sweep
    // mode restores the scene exactly" includes not leaving five pitch arms
    // open that nobody asked for.
    openedBySweep: [],
    lastTick: null,
    // A rolling frame rate, for the dev handle only -- never on the surface.
    // It is here because "does this run at a usable rate with the 286-solid
    // hub loaded" is a question about a build, measurable only in one.
    fps: 0,
    // The rail's mechanism tree (AA.sweepMechanismTree, read through the
    // model the run plays on -- AA.sweepModelTree, set just below), what is
    // open in it, and what it has selected ({kind, name, faces} | null). The
    // study is the kinematic study this run was opened from, or null.
    tree: AA.sweepMechanismTree(artifact),
    treeOpen: {},
    inspect: null,
    // Which drawn occurrences each body and link is ({subject: [{sha256,
    // key}]}, AA.sweepSubjectOccurrences), written once the bodies resolve;
    // the occurrences a rail checkbox has hidden, put back on the way out;
    // and the part the scene's pointer rests on ({sha256, subject, bindings}).
    occurrences: {},
    hidden: [],
    sceneHover: null,
    study,
    studyDecimals,
    stopId: null,
    // The frame an armed pick moved away from, which the bar offers to go
    // back to once the pick ends. (The armed pick itself is `state.armed`
    // since 2026-11-12, when it stopped being sweep mode's alone; `armed`
    // below reads and writes it, so a sweep still answers for its pick.)
    returnIndex: null,
  };
  Object.defineProperty(state.sweep, "armed", {
    get: () => state.armed,
    set: (value) => { state.armed = value; },
    enumerable: false,
  });
  // The Bodies list lists the model's bodies, as the DAG does: a part the
  // model folds into a body is listed under it even where the run is silent.
  state.sweep.tree = AA.sweepModelTree(state.sweep.tree, sweepTopology());
  state.isolation = null;
  state.contextEdit = { added: [], removed: [] };
  state.rowNotes = {};
  state.sweepReturn = null;
  renderSweepReturn();
  // A sweep arrival selects the topology the run is about, through the verb
  // the topology select drives (so the filter-clearing and study reset
  // happen). A run that names none -- or one this projection does not carry --
  // leaves the rail alone; a run picker switching between runs of the same
  // topology does not reset a study the reader chose.
  if (artifact.topologyId && state.topologyProjection &&
      (!state.currentTopology || state.currentTopology.id !== artifact.topologyId) &&
      state.topologyProjection.topologies.some((t) => t.id === artifact.topologyId)) {
    selectTopology(artifact.topologyId);
  }
  // Read once per run, after the topology it plays on is selected: the frame
  // reads it on every tick.
  state.sweep.alone = aloneShas();
  hideOutsideModel();
  state.scene.enterSweep(Object.assign({ trails }, structure));
  state.scene.onSweepHover = showSweepTip;
  setRailSweepPosture(true);
  applySweepFrame();
  renderSweepRail();
  state.scene.frameSweepScene();
  renderDetail();
  // Not awaited: the stick figure is on screen and usable the moment the run
  // is read, and resolving five occurrences against fitted geometry is the
  // slow part. It repaints the bar when it lands -- and rebuilds the model,
  // whose anchors sit on the occurrences it chose.
  buildModel().catch((err) => setBanner(err.message, "error"));
  anchorSweepBodies().catch((err) => setBanner(err.message, "error"));
  if (paired.refusal) setBanner(paired.refusal, "warn");
  const loaded = { runId, points: artifact.points.length, source: artifact.source };
  if (paired.refusal) loaded.contributors = paired.refusal;
  return loaded;
}

// Leaving sweep mode because the reader is arriving somewhere in bind mode:
// the same leave, with the way back kept (and drawn) so the pane never strands.
function leaveSweepForBind() {
  const returning = AA.planSweepReturn(state.sweep);
  leaveSweep();
  if (returning) state.sweepReturn = returning;
  renderSweepReturn();
}

// "← back to the sweep": the control a goto out of sweep mode leaves at the top
// of the rail. It is built as an `.an__filter` line so the embedded mirror
// carries it like the scope bar beside it.
function renderSweepReturn() {
  let bar = document.getElementById("sweep-return");
  if (!bar) {
    if (!state.sweepReturn) return;
    bar = document.createElement("div");
    bar.id = "sweep-return";
    el.railFilter.insertAdjacentElement("beforebegin", bar);
  }
  bar.innerHTML = "";
  if (!state.sweepReturn || state.sweep) {
    bar.style.display = "none";
    return;
  }
  bar.style.display = "block";
  const line = document.createElement("div");
  line.className = "an__filter";
  line.style.display = "block";
  bar.appendChild(line);
  const note = document.createElement("span");
  note.className = "an__filter-note";
  note.textContent = AA.GOTO_REFUSAL_WORDS.backContext;
  line.appendChild(note);
  const btn = document.createElement("button");
  btn.className = "an__filter-clear";
  btn.textContent = AA.GOTO_REFUSAL_WORDS.back;
  btn.onclick = () => {
    const back = state.sweepReturn;
    if (!back) return;
    clearPanelFilter();
    renderElementList();
    renderPartsPanel();
    railExec(["sweep", back.runId, back.studyId || ""]);
  };
  line.appendChild(btn);
}

// The parts a goto out of sweep mode unloaded, opened again: what "Show all"
// means once the sweep's own scene is gone.
async function reloadSweepParts() {
  const back = state.sweepReturn;
  if (!back || state.sweep) return;
  for (const sha of back.parts) {
    if (state.scene.listOpenParts().indexOf(sha) !== -1) continue;
    try { await AA.exec(["open-part", sha]); } catch (err) { setBanner(err.message, "error"); }
  }
}

function leaveSweep() {
  const sweep = state.sweep;
  if (!sweep) return null;
  // An armed pick ends first: it holds parts it opened and a camera to give back.
  if (state.armed) disarmPick("left");
  clearSuggestionFocus();
  state.sweep = null;
  showSweepTip(null, null);
  state.scene.clearHover();
  window.__lastHover = null;
  // An occurrence a body's checkbox hid is the sweep rail's state, and the
  // rail is going: every one comes back with it.
  for (const o of sweep.hidden) state.scene.setOccurrencesVisible(o.sha256, [o.key], true);
  setRailSweepPosture(false);
  if (sweep.inspect && sweep.inspect.faces.length) {
    if (state.currentPick) state.scene.highlightFace(state.currentPick.sha256, state.currentPick.faceId);
    else state.scene.clearHighlight();
  }
  window.__lastInspect = null;
  state.scene.exitSweep();
  for (const sha of sweep.openedBySweep) state.scene.unloadPart(sha);
  for (const entry of sweep.restoreVisible) {
    state.scene.setVisible(entry.sha, entry.visible);
    state.scene.setGhost(entry.sha, entry.ghost);
  }
  resetContext(true); // the run's context ends with it; what is drawn was just restored
  renderDetail();
  // Bind mode's own answer: down unless it was switched on there.
  buildModel().catch((err) => setBanner(err.message, "error"));
  return { left: true };
}

// --- phase 2: the bodies -----------------------------------------------------

// Every occurrence recorded anywhere in the installed store, keyed by its own
// path through the assembly, plus which mesh recorded each and that mesh's
// product name. Read once per session.
//
// WHY THE WHOLE STORE, and not just the aliased mesh's own: blade 1 carries
// the INSTRUMENTED variant of both the pitch link and the blade, so the
// design part this repo draws has no instance of its own at blade 1's
// occurrence -- that occurrence is recorded on the instrumented mesh's
// provenance. AA.sweepCandidateOccurrences is what narrows this back down,
// exactly, per part. (docs/topologies/part_mesh_aliases.json's two
// 2026-10-01 rows carry the measurement that makes drawing one part's mesh
// at the other's occurrence sound -- they share a local frame.)
async function loadOccurrences() {
  if (state.occurrences) return state.occurrences;
  const provenance = {};
  for (const mesh of state.meshList) {
    try { provenance[mesh.sha256] = await state.storage.readMeshProvenance(mesh.sha256); }
    catch (err) { provenance[mesh.sha256] = null; }
  }
  state.occurrences = AA.readMeshOccurrences(state.meshList, provenance);
  return state.occurrences;
}

// The occurrence table as `topology` draws it: every recorded occurrence,
// with each part that declares one (`occurrence`, AA.pinnedOccurrences) cut
// to it. The current topology's when none is named; null before the store is
// read.
function occurrencesFor(topology) {
  if (!state.occurrences) return null;
  const pins = AA.occurrencePins(topology === undefined ? state.currentTopology : topology,
    state.meshList, state.partMeshAliases);
  return AA.pinnedOccurrences(state.occurrences, pins);
}

// Where one part sits when nothing moves it -- the scene asks this once per
// part it opens (scene.placementsFor), so every opened part, in every mode,
// is drawn at every position the assembly records for it -- or at the one the
// open topology declares.
function restOf(sha256) {
  const occ = occurrencesFor();
  return AA.restPlacements(occ ? occ.byMesh[sha256] : null);
}

// Every open part put back at the rest placements the now-current topology
// gives it: a topology that declares an occurrence draws that part once, and
// switching away draws it everywhere again.
function reseatOpenParts() {
  if (!state.scene || !state.occurrences) return;
  for (const sha of state.scene.listOpenParts()) {
    const rest = restOf(sha);
    state.scene.setRestPlacements(sha, rest.placements.length ? rest.placements : null,
      rest.placements.length ? rest.keys : null);
  }
}

// The note a part's position needs, or null when it needs none.
function positionNote(sha256) {
  if (!state.occurrences) return null;
  return AA.assemblyPositionNote(restOf(sha256));
}

// One mesh's joint-feature candidates, in its own local frame, with the word
// for where they came from. Fitted where the part is small enough to fit;
// the manifest's face centroids otherwise (AA.SWEEP_FEATURE_SOURCES).
//
// A ball gives a located POINT (its centre); a bore gives an AXIS, and it is
// carried as one -- see AA.sweepFeatureDistance for why a bore's fitted
// point is not where the joint is.
async function sweepFeaturePoints(sha256) {
  if (state.sweepFeatures[sha256]) return state.sweepFeatures[sha256];
  const manifest = await state.storage.readMeshManifest(sha256);
  if (!manifest) return null;
  let answer = null;
  if ((manifest.n_triangles || 0) <= AA.SWEEP_FIT_TRIANGLE_BUDGET) {
    const classes = await ensureFaceClasses(sha256);
    if (classes) {
      const points = [];
      for (const face of classes) {
        if (!face) continue;
        if (face.centre) points.push({ p: face.centre });
        else if (face.axisPoint) points.push({ p: face.axisPoint, d: face.axis });
      }
      if (points.length) answer = { source: "fitted", points };
    }
  }
  if (!answer) {
    const points = (manifest.faces || [])
      .map((f) => f.centroid_native)
      .filter((c) => c && c.length === 3)
      .map((c) => ({ p: c }));
    answer = { source: "centroid", points };
  }
  state.sweepFeatures[sha256] = answer;
  return answer;
}

// For each body: resolve its parts to installed meshes, decide which recorded
// occurrence (or occurrences) each one is, and hand the scene a matrix per
// occurrence. A part that cannot be resolved keeps its stick figure and says
// why -- the honest state, never a mesh drawn somewhere plausible.
//
// THREE WAYS A PART GETS PLACED, in this order, and the bar names which one
// every time:
//
//   ground      the body does not move, so its parts sit exactly where
//               provenance says and there is nothing to choose. This is also
//               what keeps the 286-solid hub off the fitting path.
//   matched     the body moves, so an occurrence has to EARN the placement by
//               putting one of the part's own joint features on a joint point
//               the solver reports. More than one occurrence may earn it --
//               the pitch link carries two spherical bearings, one at each
//               end, and both are drawn.
//   refused     nothing earned it. Said in words, with the distance.
async function anchorSweepBodies() {
  const sweep = state.sweep;
  if (!sweep) return [];
  const artifact = sweep.artifact;
  const asModelled = artifact.points[artifact.points.length - 1];
  await loadOccurrences();
  const occurrences = occurrencesFor(sweepTopology() || state.currentTopology);
  const alone = AA.modelAloneShas(sweepTopology() || state.currentTopology, state.meshList,
    state.partMeshAliases, occurrences.leavesOf);
  // This runs off the render path and takes seconds; a reader may leave the
  // run, or load another, before it lands. Every await below re-checks, and a
  // superseded run stops -- otherwise it would go on opening parts for a
  // sweep that no longer exists, which nothing would ever close.
  const superseded = () => state.sweep !== sweep;

  // The link bodies are the distance-constraint members, which have a
  // reconstructed pose of their own rather than a `bodies[]` entry. Their own
  // two joint ends are their targets, which is how the pitch link and both
  // its bearings find blade 1's occurrence.
  const subjects = sweep.structure.bodies.map((b) => ({
    name: b.name, ground: b.ground, riders: b.riders || [],
    parts: (artifact.bodies.filter((x) => x.name === b.name)[0] || {}).parts || [],
  })).concat((artifact.links || []).map((l) => ({
    name: l.joint, ground: false, link: true, parts: l.parts || [],
    riders: AA.SWEEP_JOINT_ENDS.map((end) => ({ joint: l.joint, end })),
  })));

  const rows = [];
  for (const subject of subjects) {
    // Where this subject's joint ends are in the as-modelled frame: the
    // points an occurrence has to agree with.
    const targets = subject.riders
      .map((r) => asModelled.joints[r.joint] && asModelled.joints[r.joint][r.end])
      .filter(Boolean);

    for (const partId of subject.parts) {
      const mesh = AA.resolveMeshIdentifier(state.meshList, partId, state.partMeshAliases);
      if (!mesh) {
        rows.push({ subject: subject.name, part: partId, state: "no-mesh" });
        continue;
      }
      // A part the topology pins to an occurrence earns a pinned one or none.
      const pins = occurrences.pinned && occurrences.pinned[mesh.sha256];
      const candidateOccurrences = AA.sweepCandidateOccurrences(
        occurrences.byMesh[mesh.sha256], occurrences.all,
        occurrences.productOf[mesh.sha256]).filter((o) => !pins || pins.indexOf(o.key) !== -1);
      if (!candidateOccurrences.length) {
        rows.push({ subject: subject.name, part: partId, sha256: mesh.sha256,
          state: "no-occurrence" });
        continue;
      }
      if (subject.ground) {
        const mine = occurrences.byMesh[mesh.sha256] || candidateOccurrences;
        rows.push({ subject: subject.name, part: partId, sha256: mesh.sha256,
          state: "ground",
          candidates: mine.length,
          candidateKeys: mine.map((o) => o.key),
          placements: mine.map((o) => ({ key: o.key, instance_name: o.instance_name,
            placement: o.placement, residual: null })) });
        continue;
      }
      if (!targets.length) {
        rows.push({ subject: subject.name, part: partId, sha256: mesh.sha256,
          state: "no-joint" });
        continue;
      }
      const features = await sweepFeaturePoints(mesh.sha256);
      if (superseded()) return [];
      if (!features || !features.points.length) {
        rows.push({ subject: subject.name, part: partId, sha256: mesh.sha256,
          state: "no-feature" });
        continue;
      }
      const limits = AA.sweepInstanceLimits(features.source);
      const candidates = candidateOccurrences.map((occurrence) => ({
        instance_name: occurrence.instance_name,
        key: occurrence.key,
        placement: occurrence.placement,
        points: features.points.map(
          (f) => AA.placeSweepFeature(occurrence.placement, f)),
      }));
      // One decision per joint end, because one part may legitimately sit at
      // more than one of them -- and deduplicated, because one occurrence may
      // legitimately be the nearest to both.
      const placements = [];
      let refusal = null;
      for (const target of targets) {
        const answer = AA.chooseSweepInstance(candidates, target, limits);
        if (answer.refused) {
          if (!refusal || (answer.residual != null && refusal.residual != null &&
            answer.residual < refusal.residual)) refusal = answer;
          continue;
        }
        if (placements.some((p) => p.key === answer.key)) continue;
        placements.push({ key: answer.key, instance_name: answer.chosen,
          placement: answer.candidate.placement, residual: answer.residual });
      }
      rows.push({
        subject: subject.name, part: partId, sha256: mesh.sha256,
        state: placements.length ? "matched" : "refused",
        featureSource: features.source,
        candidates: candidateOccurrences.length,
        candidateKeys: candidateOccurrences.map((o) => o.key),
        placements: placements,
        residual: placements.length ? placements[0].residual : null,
        reason: placements.length ? null : (refusal && refusal.reason),
      });
    }
  }

  // The parts the model puts in a body this run poses that the run's own list
  // for it does not name (AA.sweepRidingParts): a `rides_with` body's (v1's
  // piston heads with the plate) and a part folded into the body itself (v2's
  // heads in the plate, its cover in the base; v1's plate and base hardware).
  // They take the pose of the body they ride, or sit still with a ground one,
  // at the recorded occurrence beside that body's own placed parts
  // (AA.sweepRideChoice: one recorded occurrence needs no choosing, several
  // are narrowed or refused) -- never at every occurrence of a washer the
  // whole assembly uses. Only a part with a mesh and a recorded position gets
  // a row -- the rest are the scene's own "no 3D model for these parts yet".
  // A part already recorded INSIDE a placed occurrence is carried below.
  const riders = AA.sweepRidingParts(sweepTopology());
  // A part that declares its occurrence rides at that one: two parts may be
  // one mesh at two places (v2's two 214820-002 bushings), and choosing
  // among both places refused the pair as a tie (2026-11-19).
  const declaredAt = {};
  for (const part of ((sweepTopology() || {}).parts || [])) {
    if (part && typeof part.occurrence === "string" && part.occurrence) declaredAt[part.id] = part.occurrence;
  }
  for (const subject of subjects) {
    if (subject.link) continue;
    const listed = new Set(subject.parts);
    const claims = [];
    for (const r of rows) {
      if (r.subject === subject.name && (r.state === "matched" || r.state === "ground")) {
        claims.push(...r.placements);
      }
    }
    for (const partId of riders[subject.name] || []) {
      if (listed.has(partId)) continue;
      const mesh = AA.resolveMeshIdentifier(state.meshList, partId, state.partMeshAliases);
      const at = declaredAt[partId];
      const own = (mesh ? (occurrences.byMesh[mesh.sha256] || []) : [])
        .filter((o) => !at || o.key === at);
      if (!own.length) continue;
      if (rows.some((r) => r.sha256 === mesh.sha256 && r.subject === subject.name &&
          (!at || (r.placements || []).some((p) => p.key === at)))) continue;
      if (own.every((o) => claims.some((c) => AA.occurrenceWithin(o.key, c.key)))) continue;
      const choice = AA.sweepRideChoice(own, claims);
      rows.push({ subject: subject.name, part: partId, sha256: mesh.sha256,
        state: choice.chosen.length ? (subject.ground ? "ground" : "rides") : "refused",
        candidates: own.length, candidateKeys: own.map((o) => o.key),
        placements: choice.chosen.map((o) => ({ key: o.key,
          instance_name: o.instance_name, placement: o.placement, residual: null })),
        residual: null, reason: choice.reason });
    }
  }

  // What moves, decided once: the matched occurrences, everything recorded
  // INSIDE one of them (the plate's bushings ride the plate -- see
  // AA.sweepCarriedOccurrences), and every other occurrence of those same
  // meshes left where the assembly puts it.
  const drawn = AA.sweepDrawPlan(rows, occurrences);
  for (const row of carriedRows(drawn.carried)) rows.push(row);
  sweep.plan = drawn.plan;
  sweep.anchored = Array.from(new Set(rows
    .filter((r) => r.placements && r.placements.length).map((r) => r.sha256)));

  // Open every mesh that got a placement, once -- including the ones carried
  // INSIDE a moving occurrence, which nobody listed and which belong to it.
  // Not one carried at exactly a matched path by a different mesh (the
  // instrumented link at the design link's slot): that is the same part
  // twice, drawn on top of itself. It moves if a reader opens it.
  for (const row of rows) {
    if (!row.placements || !row.placements.length) continue;
    // ...unless the model names it: a member at its assembly's own path (the
    // machined pitch link at 213862-002.1) is that assembly's part, drawn in
    // the place of the assembly's mesh (AA.coveredAssemblies).
    if (row.state === "carried" && !row.inside && !(alone && alone.indexOf(row.sha256) !== -1)) continue;
    // A model drawn alone opens its own parts only; a carried bolt is listed.
    if (alone && alone.indexOf(row.sha256) === -1) continue;
    if (state.scene.listOpenParts().indexOf(row.sha256) !== -1) continue;
    if (superseded()) return [];
    try {
      await AA.exec(["open-part", row.sha256]);
      // Opened for THIS run: if it was left meanwhile, close it again.
      if (superseded()) { state.scene.unloadPart(row.sha256); return []; }
      sweep.openedBySweep.push(row.sha256);
    } catch (err) { /* the row already says what happened */ }
  }
  sweep.bodies = rows;
  sweep.occurrences = AA.sweepSubjectOccurrences(rows);
  hideOutsideModel();
  renderPartsPanel();
  applySweepFrame();
  // The scene is only now what it is going to be, so this is where it gets
  // framed -- a stick figure and a stick figure inside a 286-solid hub want
  // very different camera distances.
  state.scene.frameSweepScene();
  renderDetail();
  buildModel().catch((err) => setBanner(err.message, "error"));
  return rows;
}

// The carried occurrences as bar rows, one per (mesh, body): which body's
// pose they ride, inside which matched occurrence, and how many of them.
function carriedRows(carried) {
  const byKey = new Map();
  for (const c of carried) {
    const id = c.sha256 + "|" + c.subject;
    if (!byKey.has(id)) {
      const mesh = state.meshList.filter((m) => m.sha256 === c.sha256)[0];
      byKey.set(id, { subject: c.subject, part: mesh ? AA.meshShortName(mesh.label) : c.sha256,
        sha256: c.sha256, state: "carried", by: c.by, under: c.under,
        inside: false, placements: [] });
    }
    const row = byKey.get(id);
    row.inside = row.inside || c.inside;
    row.placements.push({ key: c.key, instance_name: c.instance_name,
      placement: c.placement, residual: null });
  }
  return Array.from(byKey.values());
}

// What a hovered joint bead says. The sentence is AA.sweepJointTooltip's --
// including the link convention, which comes out of the artifact verbatim --
// and this is the two lines that put it on screen.
function showSweepTip(hover, ev) {
  if (!el.sweepTip) return;
  const sweep = state.sweep;
  if (!hover || !sweep || !sweep.frame || !ev) {
    el.sweepTip.style.display = "none";
    el.sweepTip.textContent = "";
    return;
  }
  el.sweepTip.textContent = AA.sweepJointTooltip(sweep.artifact, sweep.frame, hover.name);
  el.sweepTip.style.display = "block";
  // Offset from the pointer rather than centred on it, so the tooltip never
  // sits under the cursor and flickers the hover it is reporting.
  el.sweepTip.style.left = (ev.clientX + 14) + "px";
  el.sweepTip.style.top = (ev.clientY + 14) + "px";
}

// What a hovered proposed face says (AA.proposalHoverText), at the pointer.
function showProposalTip(text, ev) {
  if (!el.sweepTip || state.sweep) return;
  if (!text || !ev) {
    el.sweepTip.style.display = "none";
    el.sweepTip.textContent = "";
    return;
  }
  el.sweepTip.textContent = text;
  el.sweepTip.style.display = "block";
  el.sweepTip.style.left = (ev.clientX + 14) + "px";
  el.sweepTip.style.top = (ev.clientY + 14) + "px";
}

// --- the frame -----------------------------------------------------------

// Everything that depends on WHERE the scrubber is, in one function, so the
// clock, the bar, a verb and the deep link all produce the same scene.
function applySweepFrame() {
  const sweep = state.sweep;
  if (!sweep) return null;
  const frame = AA.sweepFrameAt(sweep.artifact, sweep.index);
  sweep.frame = frame;
  state.scene.setSweepFrame(frame, frame.nearer.converged);
  // The contributor group reads the stop nearest the frame; repaint the rail
  // only when the frame crosses to another one.
  if (sweep.study) {
    const stop = AA.kinematicStopAt(sweep.study, frame);
    if ((stop ? stop.id : null) !== sweep.stopId && document.getElementById("sweep-tree")) {
      renderSweepRail();
    }
  }

  // One mesh at a time, not one row: a mesh may be moved by one body at one
  // occurrence and left still at four others (the pitch arm), and its matrices
  // are one list. The plan decided which; this composes the frame's poses
  // onto it (AA.sweepMeshMatrices) and decides nothing.
  for (const sha of sweep.anchored) {
    const entries = sweep.plan[sha];
    if (entries) {
      // Keyed, index for index, so an occurrence a rail checkbox hid stays
      // hidden whichever list is drawn.
      state.scene.setPartMatrix(sha, sweep.layers.bodies
        ? AA.sweepMeshMatrices(entries, sweep.frame) : null,
      sweep.layers.bodies ? entries.map((e) => e.key) : null);
    }
    // A model drawn alone never puts a part of the run's that is none of its
    // own back on screen; one the reader ticked under "Other parts" stays.
    const outside = AA.modelAloneHides([sha], sweep.alone).length > 0;
    state.scene.setVisible(sha, !!sweep.layers.bodies && !scopeHides(sha) &&
      (!outside || state.scene.isVisible(sha)));
    // An as-modelled row's placement is the occurrence's `placement_world`,
    // which by definition does not move between frames, and setSweepGhost
    // reallocates a mesh and a material per part -- so it is applied only on
    // the frame its own input changes, tracked per mesh on the sweep itself
    // (a fresh object every time a sweep (re)starts: nothing stale to reset).
    const applied = sweep.applied || (sweep.applied = {});
    const mine = applied[sha] || (applied[sha] = {});
    // The as-modelled copies are of what MOVES -- a still occurrence's copy
    // would sit exactly on top of it, saying nothing.
    const wantSweepGhost = !!sweep.layers.ghost && !!entries;
    if (mine.sweepGhost !== wantSweepGhost) {
      const moving = wantSweepGhost ? entries.filter((e) => e.subject) : [];
      state.scene.setSweepGhost(sha, wantSweepGhost ? moving.map((e) => e.placement) : null,
        moving.map((e) => e.key));
      mine.sweepGhost = wantSweepGhost;
    }
  }
  // How every part looks -- anchored or still, the stick figure is this
  // mode's content and an opaque 286-solid hub in front of it hides the thing
  // a reader opened the mode to watch. lookOf decides; restating it every
  // frame costs nothing (setLook touches a material only on a change).
  applyLooks();
  applyModelFrame();
  // An armed pick's drawing outranks the per-frame visibility above (a
  // layer toggled while armed must not bring the other parts back solid).
  if (state.armed) applyArmDisplay();
  postEmbedPose();
  return frame;
}

// The pane owns the one pose, and tells the page it is embedded in where it is
// (handoff the_linkage_play_control_is_the_only_one_and_it_moves_everything):
// {type: "annotate:pose", run, index, driver, playing} on every frame of play,
// every seek and step, and every play/pause -- built by AA.embedPose. The
// mirror of the `seek` the page posts into this app. Same-origin only, and
// nothing to tell when this app is not embedded.
let embedPoseSent = "";

function postEmbedPose() {
  if (window.parent === window || !state.sweep) return;
  const sweep = state.sweep;
  const message = AA.embedPose(sweep.artifact, sweep.frame || null, sweep.index, sweep.playing);
  const text = JSON.stringify(message);
  if (text === embedPoseSent) return;
  embedPoseSent = text;
  try { window.parent.postMessage(message, window.location.origin); } catch (_) { /* embedder gone */ }
}

function setSweepIndex(index) {
  const sweep = sweepState();
  const last = sweep.artifact.points.length - 1;
  sweep.index = Math.min(Math.max(Number(index) || 0, 0), last);
  // Reduced motion gets whole points and nothing between them -- the same
  // answer apps/viewer gave its own animation.
  if (prefersReducedMotion()) sweep.index = Math.round(sweep.index);
  // A manual move always resyncs the continuous pacing position too, so
  // playback (tickSweep) resumes from exactly where this put the scrubber
  // instead of continuing from wherever the wall clock had it before.
  sweep.playbackPosition = sweep.index;
  applySweepFrame();
  renderDetail();
  return sweep.index;
}

function prefersReducedMotion() {
  try {
    return !!(window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  } catch (err) {
    return false;
  }
}

// --- the playback verbs ----------------------------------------------------

function cmdPlay() {
  const sweep = sweepState();
  refuseTransportWhileEditing();
  transportEndsArm();
  sweep.playing = true;
  sweep.lastTick = null;
  renderDetail();
  postEmbedPose();
  return true;
}

function cmdPause() {
  const sweep = sweepState();
  sweep.playing = false;
  renderDetail();
  postEmbedPose();
  return false;
}

function cmdSpeed(value) {
  const sweep = sweepState();
  sweep.speed = AA.parseSweepSpeed(value);
  renderDetail();
  return sweep.speed;
}

function cmdLoop(value) {
  const sweep = sweepState();
  sweep.loop = AA.parseSweepLoop(value);
  sweep.direction = 1;
  renderDetail();
  return sweep.loop;
}

function cmdSeek(value) {
  const sweep = sweepState();
  refuseTransportWhileEditing();
  transportEndsArm();
  return setSweepIndex(AA.parseSweepSeek(value, sweep.driverValues));
}

function cmdStep(delta) {
  const sweep = sweepState();
  refuseTransportWhileEditing();
  transportEndsArm();
  const by = Number(delta);
  return setSweepIndex(AA.sweepStepIndex(sweep.index, isFinite(by) ? by : 1,
    sweep.artifact.points.length));
}

function cmdLayer(name, value) {
  const layer = AA.parseSweepLayer(name);
  // The model is the one layer bind mode draws too, at the as-modelled pose.
  if (layer === "model" && !state.sweep) {
    state.model.bindOn = value === undefined ? !state.model.bindOn : AA.parseOnOff(value);
    buildModel().catch((err) => setBanner(err.message, "error"));
    renderDetail();
    return state.model.bindOn;
  }
  const sweep = sweepState();
  sweep.layers[layer] = value === undefined ? !sweep.layers[layer] : AA.parseOnOff(value);
  state.scene.setSweepLayer(layer, sweep.layers[layer]);
  if (layer === "model") buildModel().catch((err) => setBanner(err.message, "error"));
  applySweepFrame();
  renderDetail();
  return sweep.layers[layer];
}

// One frame of wall clock. Called from the app's own rAF loop (main), not
// from the scene's -- the scene renders whatever it is told, and deciding
// where the sweep IS is this file's job.
function tickSweep(now) {
  const sweep = state.sweep;
  if (!sweep || !sweep.playing) return;
  const last = sweep.lastTick;
  sweep.lastTick = now;
  if (last == null) return;
  // A tab that was in the background hands back a gap of seconds. Capping it
  // means coming back to where you were, not to wherever that gap landed.
  const dt = Math.min((now - last) / 1000, 0.25);
  if (dt > 0) sweep.fps = sweep.fps ? sweep.fps * 0.9 + (1 / dt) * 0.1 : 1 / dt;
  const count = sweep.artifact.points.length;
  // Advance the CONTINUOUS position (sweep.playbackPosition), never the
  // rounded `sweep.index` reduced motion displays -- feeding the rounded
  // value back in here would round away a fractional step too small to show
  // on every single tick, which at a high frame rate (a small step each
  // time) stalls playback almost entirely rather than merely discretising
  // it. Reduced motion wants the SAME wall-clock pace, snapped to whole
  // points only for what gets drawn and scrubbed.
  const basis = Object.assign({}, sweep, { index: sweep.playbackPosition });
  const advanced = AA.sweepAdvance(basis, dt, count);
  const wasPlaying = sweep.playing;
  sweep.playbackPosition = advanced.index;
  sweep.direction = advanced.direction;
  sweep.playing = advanced.playing;
  sweep.index = prefersReducedMotion() ? Math.round(advanced.index) : advanced.index;
  applySweepFrame();
  // The bar is repainted on every frame only for the numbers that move; the
  // controls repaint when a control's own state changes, which is why the
  // stop at the end gets a full render and a plain tick does not.
  if (wasPlaying !== sweep.playing) renderDetail();
  else renderSweepReadouts();
}

// --- the bar, in sweep mode ------------------------------------------------
//
// Three rows, and each one answers a different question:
//
//   1  WHAT AM I LOOKING AT -- the run, and above all where its geometry came
//      from. Jeff's whole concern with this surface is knowing whether he is
//      looking at the motion sheet's geometry or at geometry fitted from CAD,
//      so that word is on screen at all times and is never the artifact's own
//      token.
//   2  THE CONTROLS -- transport, the draggable bar along the driver, speed
//      and loop. One line, which is what the bar costs at rest everywhere
//      else in this app.
//   3  THE NUMBERS -- the solver's own, at the point nearest the handle.
//      Right-aligned, tabular, fixed decimals per unit, so a digit never
//      moves sideways under a scrub.
//
// The bind instruction is not here, because binding is not available here
// (see the frame rule): a page that has said it cannot do a thing does not
// also instruct the reader to do it -- the same posture the hosted page took.
//
// FOLDED (handoff the_scene_pane_is_one_flyout_that_reads_over_http,
// deliverable 5): one twisty on the summary line puts rows 2 and 3 away, and
// the line then carries the two figures a reader scrubs for. The frame rule's
// gate line stays in both states -- it is a warning. Remembered per session.
const SWEEP_FOLD_KEY = "tolstack-annotate:sweep-bar-folded";

function sweepBarFolded() {
  try { return window.sessionStorage.getItem(SWEEP_FOLD_KEY) === "1"; }
  catch (_) { return false; }
}

function setSweepBarFolded(folded) {
  try { window.sessionStorage.setItem(SWEEP_FOLD_KEY, folded ? "1" : "0"); }
  catch (_) { /* a browser that keeps nothing still folds for this render */ }
}

// What the point export (apps/viewer/sweep_export.js) reads for the loaded
// run: the artifact's own points -- every joint end -- plus each node a
// committed binding has anchored (the `bound` anchors: a fitted nominal), put
// through its subject's pose at every sweep point by the same call that
// draws it. Sections and origins are placements for drawing, not features,
// and are not offered.
async function sweepExportSource() {
  const sweep = state.sweep;
  const artifact = sweep.artifact;
  const doc = { run_id: artifact.runId, pipeline_commit: artifact.pipelineCommit,
    frame: artifact.frame, points: artifact.points };
  const parts = {};
  for (const body of sweep.structure.bodies) {
    for (const rider of body.riders || []) parts[rider.joint + "|" + (rider.end === AA.SWEEP_JOINT_ENDS[0] ? "a" : "b")] = body.name;
  }
  const extras = [];
  const built = state.model.built;
  const topology = state.currentTopology;
  if (built && topology) {
    for (const node of topology.nodes || []) {
      const anchor = built.anchors[node.id];
      if (!anchor || anchor.source !== AA.MODEL_ANCHOR_SOURCES[1]) continue;
      extras.push({ id: "node|" + node.id, label: node.name || node.id,
        part: anchor.part || null,
        world: artifact.points.map((point) => AA.modelWorldPoints({ [node.id]: anchor }, point)[node.id]) });
    }
  }
  return { doc, extras, parts };
}

function renderSweepBar() {
  const sweep = state.sweep;
  el.detail.innerHTML = "";
  sweep.nodes = {};
  const folded = sweepBarFolded();

  const summary = document.createElement("div");
  summary.className = "an__detail-line";
  const twisty = document.createElement("button");
  twisty.className = "an__sweep-twisty";
  twisty.textContent = folded ? "\u25b8" : "\u25be";
  twisty.title = folded ? "show the controls and the numbers" : "fold the controls and the numbers away";
  twisty.setAttribute("aria-label", twisty.title);
  twisty.setAttribute("aria-expanded", folded ? "false" : "true");
  twisty.onclick = () => { setSweepBarFolded(!folded); renderDetail(); };
  summary.appendChild(twisty);
  const who = document.createElement("span");
  who.className = "an__sweep-summary";
  // With a run picker beside it, the picker names the mechanism, so the line
  // does not say it twice.
  const picking = state.sweepRuns.length > 1;
  who.textContent = AA.sweepSummaryParts(sweep.artifact,
    { mechanism: !picking }).join(" · ");
  summary.appendChild(who);
  summary.appendChild(modelUnplacedSpan());
  if (sweep.artifact.notConverged) who.classList.add("an__sweep-summary--warn");
  if (folded) {
    const figures = document.createElement("span");
    figures.className = "an__sweep-figures";
    summary.appendChild(figures);
    sweep.nodes.figures = figures;
  }
  // Which run, as a choice, when there is one to make -- each named by its
  // mechanism in words and when it was published, newest first, driving the
  // same `sweep <run>` verb the console takes.
  if (picking) {
    summary.appendChild(sweepSelect("which run", state.sweepRuns.map((run) => ({
      value: run.runId, label: sweepRunLabel(run),
    })), sweep.artifact.runId, (value) => {
      AA.exec(["sweep", value]).catch((err) => setBanner(err.message, "error"));
    }));
  }
  summary.appendChild(disclosure(AA.DISPLAY_WORD, state.helpOpen, () => AA.exec(["help"])));
  if (window.SweepExport) {
    window.SweepExport.renderControl(summary, sweepExportSource);
  }
  el.detail.appendChild(summary);
  paintModelUnplaced();

  if (folded) {
    el.detail.appendChild(buildSweepGate());
    renderSweepReadouts();
    renderHintPanel();
    return;
  }

  const controls = document.createElement("div");
  controls.className = "an__sweep-controls";
  const held = transportHeld();
  const heldButton = (button) => {
    if (held) { button.disabled = true; button.title = TRANSPORT_HELD_WORDS; button.setAttribute("aria-label", TRANSPORT_HELD_WORDS); }
    return button;
  };
  controls.appendChild(heldButton(sweepButton("◀", "step back one point",
    () => AA.exec(["step", "-1"]))));
  controls.appendChild(heldButton(sweepButton(sweep.playing ? "❚❚" : "▶",
    sweep.playing ? "pause" : "play",
    () => AA.exec([sweep.playing ? "pause" : "play"]))));
  controls.appendChild(heldButton(sweepButton("▶|", "step forward one point",
    () => AA.exec(["step", "1"]))));

  const last = sweep.artifact.points.length - 1;
  const track = document.createElement("div");
  track.className = "an__sweep-track";
  const range = document.createElement("input");
  range.type = "range";
  range.min = "0";
  range.max = String(last);
  // Whole points under reduced motion, a continuous scrub otherwise.
  range.step = prefersReducedMotion() ? "1" : "0.01";
  range.value = String(sweep.index);
  range.className = "an__sweep-range";
  if (held) { range.disabled = true; range.title = TRANSPORT_HELD_WORDS; }
  range.setAttribute("aria-label", "position along " +
    (sweep.artifact.driverLabel || "the sweep"));
  range.oninput = () => {
    sweep.playing = false;
    setSweepIndexQuietly(Number(range.value));
  };
  track.appendChild(range);

  // The marks under the bar: one per point the solver did not settle. They
  // are the reason the scrubber is not just a slider -- a reader scrubbing
  // past one should be able to see it coming.
  const marks = document.createElement("div");
  marks.className = "an__sweep-marks";
  sweep.artifact.points.forEach((point, i) => {
    if (point.converged) return;
    const mark = document.createElement("span");
    mark.className = "an__sweep-mark";
    mark.style.left = (last ? (i / last) * 100 : 0) + "%";
    mark.title = "the solver did not settle at this point";
    marks.appendChild(mark);
  });
  track.appendChild(marks);

  // The value at the handle: the driver, and the measure the run has a
  // reference for -- which is blade pitch, the thing a reader is scrubbing
  // TO. Positioned over the handle rather than parked at the end of the row,
  // because "what is the pitch here" is a question about where the handle is.
  const chip = document.createElement("span");
  chip.className = "an__sweep-chip";
  track.appendChild(chip);
  sweep.nodes.chip = chip;
  sweep.nodes.range = range;
  controls.appendChild(track);

  controls.appendChild(sweepSelect("speed", AA.SWEEP_SPEEDS.map((s) => ({
    value: String(s), label: s + "×",
  })), String(sweep.speed), (value) => AA.exec(["speed", value])));
  controls.appendChild(sweepSelect("loop", AA.SWEEP_LOOP_MODES.map((m) => ({
    value: m, label: SWEEP_LOOP_LABELS[m],
  })), sweep.loop, (value) => AA.exec(["loop", value])));
  el.detail.appendChild(controls);

  const work = document.createElement("div");
  work.className = "an__detail-work";
  const readouts = document.createElement("dl");
  readouts.className = "an__sweep-readouts";
  work.appendChild(readouts);
  sweep.nodes.readouts = readouts;

  work.appendChild(buildSweepGate());
  work.appendChild(buildSweepBack());
  if (sweep.bodies.length) work.appendChild(buildSweepBodiesDisclosure());
  el.detail.appendChild(work);
  renderSweepReadouts();
  renderHintPanel();
}

// The as-modelled pose, named, and the control that goes there (a click on
// the canvas away from the pose pulses this line rather than raising a
// message of its own). Built once per bar: the frame
// does not change while a run plays, so the per-frame repaint only shows or
// hides it. On the bar whether it is folded or not.
function buildSweepGate() {
  const sweep = state.sweep;
  const gate = document.createElement("p");
  gate.className = "an__sweep-gate";
  gate.tabIndex = -1;
  const gateText = document.createElement("span");
  gateText.textContent = AA.sweepGateWords(sweep.artifact, sweep.asModelledIndex);
  gate.appendChild(gateText);
  if (sweep.asModelledIndex !== null) {
    const go = document.createElement("button");
    go.className = "an__sweep-gate-go";
    go.textContent = AA.SWEEP_GO_TO_POSE;
    go.onclick = async () => {
      try {
        await AA.exec(["pause"]);
        await AA.exec(["seek", "#" + sweep.asModelledIndex]);
      } catch (err) { setBanner(err.message, "error"); }
    };
    gate.appendChild(go);
    sweep.nodes.gateGo = go;
  }
  sweep.nodes.gate = gate;
  return gate;
}

// The way back once an armed pick has ended: an armed pick moved the sweep
// to the as-modelled pose by itself, so the bar offers the frame it left.
// Shown only while the pose is the as-modelled one, nothing is armed, and
// there is a frame to go back to (renderSweepReadouts).
function buildSweepBack() {
  const sweep = state.sweep;
  const line = document.createElement("p");
  line.className = "an__sweep-back";
  const go = document.createElement("button");
  go.className = "an__sweep-gate-go";
  go.textContent = AA.ARMED_PICK_WORDS.back;
  go.onclick = async () => {
    const back = sweep.returnIndex;
    if (back == null) return;
    try { await AA.exec(["seek", "#" + back]); } catch (err) { setBanner(err.message, "error"); }
  };
  line.appendChild(go);
  sweep.nodes.back = line;
  line.style.display = sweepBackShown() ? "block" : "none";
  return line;
}

function sweepBackShown() {
  const sweep = state.sweep;
  return !!sweep && sweep.returnIndex != null && !sweep.armed && sweep.index === sweep.asModelledIndex;
}

// A click the frame rule refuses points at the gate line -- the one place the
// rule is written -- instead of raising a second message of its own.
function pulseSweepGate() {
  const gate = state.sweep && state.sweep.nodes && state.sweep.nodes.gate;
  if (!gate) return;
  gate.classList.remove("an__sweep-gate--pulse");
  void gate.offsetWidth; // restart the animation on a repeat click
  gate.classList.add("an__sweep-gate--pulse");
  const go = state.sweep.nodes.gateGo;
  if (go && go.focus) go.focus();
}

// Scrub without a full repaint: dragging the handle must not rebuild the
// control the pointer is holding, which would drop the drag.
function setSweepIndexQuietly(index) {
  const sweep = state.sweep;
  transportEndsArm();
  const last = sweep.artifact.points.length - 1;
  sweep.index = Math.min(Math.max(Number(index) || 0, 0), last);
  if (prefersReducedMotion()) sweep.index = Math.round(sweep.index);
  sweep.playbackPosition = sweep.index;
  applySweepFrame();
  renderSweepReadouts();
}

// A run as the picker names it: its mechanism in words and when it was
// published, so two runs of one linkage read as two different things.
function sweepRunLabel(run) {
  const what = run.mechanism ? AA.measureLabel(run.mechanism) : run.runId;
  const when = run.ts ? run.ts.replace("T", " ").replace(/:\d\dZ?$/, "").replace(/Z$/, "") : "";
  return when ? what + " · " + when : what;
}

const SWEEP_LOOP_LABELS = Object.freeze({
  off: "once", on: "repeat", pingpong: "out and back",
});

// The four layers, in words, keyed by AA.SWEEP_LAYERS -- so the Display panel
// is written FROM the vocabulary the `layer` verb parses and cannot offer a
// fifth or miss one of the four. run_tests.cjs pairs the two.
const SWEEP_LAYER_LABELS = Object.freeze({
  stick: "Joints and links",
  bodies: "3D parts",
  trail: "Paths",
  ghost: "Where it started",
  model: "The model",
});
const SWEEP_LAYER_HINTS = Object.freeze({
  stick: "a bead at every joint, a line along every two-force member, and a " +
    "frame on every body",
  bodies: "the installed 3D models, carried by the bodies they belong to",
  trail: "the whole path each joint takes over the sweep, drawn faintly",
  ghost: "a translucent copy of each part where the model was built, to " +
    "compare against",
  model: "every node of the topology as a dot on its part and every edge as " +
    "a line between two of them",
});

function sweepButton(glyph, title, onClick) {
  const button = document.createElement("button");
  button.className = "an__sweep-btn";
  button.textContent = glyph;
  button.title = title;
  button.setAttribute("aria-label", title);
  button.onclick = () => {
    try { onClick(); } catch (err) { setBanner(err.message, "error"); }
  };
  return button;
}

function sweepSelect(label, options, selected, onChange) {
  const select = document.createElement("select");
  select.className = "an__sweep-select";
  select.title = label;
  select.setAttribute("aria-label", label);
  for (const option of options) {
    const node = document.createElement("option");
    node.value = option.value;
    node.textContent = option.label;
    if (option.value === selected) node.selected = true;
    select.appendChild(node);
  }
  select.onchange = () => {
    try { onChange(select.value); } catch (err) { setBanner(err.message, "error"); }
  };
  return select;
}

// The numbers, and the two things beside them that change on every frame.
// Separated from renderSweepBar so a playing sweep repaints three text nodes
// a frame instead of rebuilding a slider sixty times a second.
function renderSweepReadouts() {
  const sweep = state.sweep;
  if (!sweep || !sweep.nodes) return;
  const frame = sweep.frame;
  const list = sweep.nodes.readouts;
  if (list) list.innerHTML = "";
  for (const row of list ? AA.sweepReadouts(sweep.artifact, frame) : []) {
    const term = document.createElement("dt");
    term.textContent = row.label;
    const value = document.createElement("dd");
    value.textContent = AA.formatSweepNumber(row.value, row.unit) +
      (row.unit ? " " + row.unit : "");
    // A link's measured length carries what it is supposed to be, right
    // beside it: that pair IS the verification, and separating them would
    // make a reader hold one of the two numbers in their head.
    if (row.expected != null) {
      const against = document.createElement("span");
      against.className = "an__sweep-against";
      against.textContent = "/ " + AA.formatSweepNumber(row.expected, row.unit);
      value.appendChild(against);
    }
    list.appendChild(term);
    list.appendChild(value);
  }

  if (sweep.nodes.range && document.activeElement !== sweep.nodes.range) {
    sweep.nodes.range.value = String(sweep.index);
  }
  const figures = AA.sweepHeadlineFigures(sweep.artifact, sweep.driverValues, sweep.index, frame);
  if (sweep.nodes.figures) {
    const box = sweep.nodes.figures;
    box.innerHTML = "";
    for (const figure of [figures.measure, figures.driver]) {
      if (!figure) continue;
      const words = (figure.label ? figure.label + " " : "") + figure.text.trim();
      const item = document.createElement("span");
      item.className = "an__sweep-figure";
      item.title = words;
      const label = document.createElement("span");
      label.className = "an__sweep-figure-label";
      label.textContent = figure.label ? figure.label + " " : "";
      item.appendChild(label);
      item.appendChild(document.createTextNode(figure.text.trim()));
      box.appendChild(item);
    }
    box.classList.toggle("an__sweep-figures--warn", frame.nearer.converged === false);
  }
  if (sweep.nodes.chip) {
    const last = sweep.artifact.points.length - 1;
    sweep.nodes.chip.textContent = figures.driver.text +
      (figures.measure ? " · " + figures.measure.text : "");
    sweep.nodes.chip.style.left = (last ? (sweep.index / last) * 100 : 0) + "%";
    sweep.nodes.chip.classList.toggle("an__sweep-chip--warn",
      frame.nearer.converged === false);
  }
  if (sweep.nodes.gate) {
    const atHome = AA.sweepIsAsModelled(frame);
    // A run with no as-modelled frame has no pose to name or go to.
    sweep.nodes.gate.style.display = atHome || sweep.asModelledIndex === null ? "none" : "block";
  }
  if (sweep.nodes.back) sweep.nodes.back.style.display = sweepBackShown() ? "block" : "none";
}

// Which occurrence each body turned out to be, how far off it was, and the
// honest state for the ones that did not resolve. A disclosure rather than a
// row of its own: it is the answer to a question a reader only sometimes
// asks, and the stick figure is on screen either way.
function buildSweepBodiesDisclosure() {
  const sweep = state.sweep;
  const box = document.createElement("details");
  box.className = "an__sweep-bodies";
  const head = document.createElement("summary");
  // A carried part is listed only while it is open -- one nobody opened is
  // not drawn, and a row saying it moves would describe nothing on screen.
  const open = state.scene.listOpenParts();
  const rows = sweep.bodies.filter((r) => r.state !== "carried" || open.indexOf(r.sha256) !== -1);
  const anchored = rows.filter(
    (r) => r.placements && r.placements.length).length;
  head.textContent = anchored + " of " + rows.length + " parts placed";
  box.appendChild(head);
  const list = document.createElement("ul");
  for (const row of rows) {
    const item = document.createElement("li");
    const what = document.createElement("span");
    what.className = "an__sweep-body-name";
    what.textContent = AA.measureLabel(row.subject);
    item.appendChild(what);
    const says = document.createElement("span");
    says.className = "an__sweep-body-state";
    says.textContent = sweepBodyWords(row);
    item.appendChild(says);
    list.appendChild(item);
  }
  box.appendChild(list);

  // The opened parts this run does not move, named as such: they sit where
  // the assembly puts them, and a reader who sees one hold still while the
  // plate swings past it should not have to wonder whether it is broken.
  const still = sweepStillParts();
  if (still.length) {
    const heading = document.createElement("p");
    heading.className = "an__sweep-still-head";
    heading.textContent = "Not moved by this run";
    box.appendChild(heading);
    const stillList = document.createElement("ul");
    for (const mesh of still) {
      const item = document.createElement("li");
      item.textContent = AA.meshShortName(mesh.label);
      stillList.appendChild(item);
    }
    box.appendChild(stillList);
  }
  return box;
}

// Every opened, visible part no body or link of this run anchors.
function sweepStillParts() {
  const sweep = state.sweep;
  const anchored = new Set(sweep.anchored);
  return state.meshList.filter((m) => !anchored.has(m.sha256) &&
    state.scene.listOpenParts().indexOf(m.sha256) !== -1 &&
    state.scene.isVisible(m.sha256));
}

// What one body's row says, in words. A vocabulary rather than four inline
// strings, for the reason every reader-facing sentence in this app is a
// constant: run_tests.cjs has no DOM, and copy it cannot read is copy the
// shared ban list does not scan.
const SWEEP_BODY_WORDS = Object.freeze({
  "no-mesh": "no 3D model installed for this part — stick figure only",
  "no-occurrence": "its 3D model records no position in the assembly — stick figure only",
  "no-joint": "no solved joint point to place it against — stick figure only",
  "no-feature": "its 3D model offers nothing to match a joint against — stick figure only",
});

function occurrenceWords(row, placement) {
  return AA.sweepOccurrenceLabel(placement.key, row.candidateKeys || []);
}

function sweepBodyWords(row) {
  if (row.state === "ground") {
    return "fixed — drawn where the assembly records it, at " +
      row.placements.map((p) => occurrenceWords(row, p)).join(" and ");
  }
  if (row.state === "matched") {
    return "placed at " + row.placements.map((p) => occurrenceWords(row, p) + ", " +
      AA.formatSweepNumber(p.residual, "mm") + " mm from the solved joint").join("; and at ") +
      " — " + AA.SWEEP_FEATURE_SOURCE_WORDS[row.featureSource] +
      ", out of " + row.candidates + " recorded position" +
      (row.candidates === 1 ? "" : "s");
  }
  if (row.state === "rides") {
    return "moves with this body, as the model declares — drawn at " +
      row.placements.map((p) => occurrenceWords(row, p)).join(" and ");
  }
  if (row.state === "refused") return row.reason + " — stick figure only";
  if (row.state === "carried") {
    const n = row.placements.length;
    return row.part + " moves with it, recorded inside " +
      AA.sweepOccurrenceLabel(row.under, []) +
      (n === 1 ? "" : " (" + n + " positions)");
  }
  return SWEEP_BODY_WORDS[row.state] || row.state;
}

// --- the sweep rail: the mechanism, inspect only ---------------------------
//
// Handoff the_sweep_rail_shows_the_mechanism. Jeff, 2026-10-20: in sweep mode
// the rail showed the bind workflow's furniture for an unrelated topology and
// study beside the linkage animation. So in sweep mode the rail is the
// MECHANISM -- bodies, then joints, then (opened from a kinematic study) that
// study's contributors at the nearest stop -- and the bind furniture stands
// down: the arrival menu, the study select, the element list and the scope
// bar hide by one class on the workspace (style.css), and the topology select
// stays as a label the sweep chose.
//
// INSPECT ONLY. Nothing below writes. Hovering a feature tints its bound face
// (the `highlight` verb), selecting a joint or a contributor is the `inspect`
// verb, and the one way from here to a binding is a feature row's re-pick,
// which runs `goto` -- leaving sweep mode, so the bind flow on that edge is
// where the write boundary has always been.
//
// The tree is BUILT on entering sweep mode and REMOVED on leaving it, rather
// than hidden: bind mode's rail is then exactly the rail it was before this
// existed, node for node (a snapshot check in the browser tier holds that).

// A rail control's verb. AA.exec answers a synchronous verb with its value
// and an asynchronous one with a promise, so both are wrapped; a failure goes
// to the banner unless the caller passes `quiet` as null -- a hover over a
// feature, say, which is not worth one.
function railExec(command, quiet) {
  return Promise.resolve().then(() => AA.exec(command)).catch((err) => {
    if (quiet !== null) setBanner(err.message, "error");
  });
}

function sweepTopology() {
  const sweep = state.sweep;
  if (!sweep || !state.topologyProjection) return null;
  const id = sweep.artifact.topologyId;
  return (state.topologyProjection.topologies || []).find((t) => t.id === id) || null;
}

// The rail's furniture, put into or out of sweep posture -- the one place
// either happens, so entering and leaving cannot disagree about what moved.
function setRailSweepPosture(on) {
  el.workspace.classList.toggle("an--sweep", on);
  if (!on) {
    const tree = document.getElementById("sweep-tree");
    if (tree) tree.remove();
  }
}

function treeOpen(key, fallback) {
  const open = state.sweep.treeOpen;
  return Object.prototype.hasOwnProperty.call(open, key) ? open[key] : fallback;
}

// A <details> node whose summary is one clipped line with its full text on
// hover (the truncation rule), and whose open state survives a repaint.
// `hover` is the `hover` command its summary runs while the pointer rests on
// it (the rail lights its thing in the scene), or null.
function treeNode(key, text, fallbackOpen, onToggle, hover) {
  const box = document.createElement("details");
  box.className = "an__tree-node";
  box.open = treeOpen(key, fallbackOpen);
  const head = document.createElement("summary");
  head.className = "an__tree-row";
  head.title = text;
  const words = document.createElement("span");
  words.className = "an__tree-text";
  words.textContent = text;
  head.appendChild(words);
  box.appendChild(head);
  if (hover) hoverOn(head, hover);
  // A repaint sets `open` on a fresh node, which queues a toggle event of its
  // own; only a change from the remembered state is the reader's.
  box.ontoggle = () => {
    if (!state.sweep) return;
    const was = treeOpen(key, fallbackOpen);
    state.sweep.treeOpen[key] = box.open;
    if (box.open !== was && onToggle) onToggle(box.open);
  };
  return box;
}

// The pointer resting on a rail row lights its thing in the scene, and
// leaving puts the scene back -- one verb both ways, quiet on failure (a
// hover is not worth a banner).
function hoverOn(node, command) {
  node.addEventListener("mouseenter", () => { railExec(command, null); });
  node.addEventListener("mouseleave", () => { railExec(["hover", "clear"], null); });
}

// The occurrences a body or a link is drawn at right now: its map entry,
// less any mesh that is not open (the instrumented blade recorded at the
// design blade's own path is the same occurrence, and is not drawn twice).
function subjectOccurrences(name) {
  const open = new Set(state.scene.listOpenParts());
  // Under a model drawn alone a body is its model parts: a carried bolt left
  // open by another topology is hidden, and is not what its checkbox shows.
  const alone = state.sweep ? state.sweep.alone : null;
  return ((state.sweep && state.sweep.occurrences[name]) || []).filter((o) => open.has(o.sha256) &&
    !AA.modelAloneHides([o.sha256], alone).length);
}

// Is `name` a body or a link this run's rail lists?
function subjectKnown(name) {
  const tree = state.sweep && state.sweep.tree;
  if (!tree || !name) return false;
  return AA.sweepTreeSubjects(tree).some((b) => b.name === name);
}

// Show or hide a list of occurrences, remembering which the rail hid so
// leaving sweep mode can put them back.
function setOccurrences(list, visible) {
  const sweep = state.sweep;
  const bySha = new Map();
  for (const o of list || []) {
    if (!bySha.has(o.sha256)) bySha.set(o.sha256, []);
    bySha.get(o.sha256).push(o.key);
  }
  for (const [sha, keys] of bySha) state.scene.setOccurrencesVisible(sha, keys, visible);
  if (!sweep) return;
  const same = (a, b) => a.sha256 === b.sha256 && a.key === b.key;
  sweep.hidden = sweep.hidden.filter((h) => !(list || []).some((o) => same(o, h)));
  if (!visible) for (const o of list || []) sweep.hidden.push({ sha256: o.sha256, key: o.key });
}

// How much of a list of occurrences is drawn: {checked, indeterminate} for a
// checkbox over it (AA.planShowAllHeader's shape and rule).
function occurrencesShown(list) {
  return AA.planShowAllHeader((list || []).map((o) =>
    state.scene.isOccurrenceVisible(o.sha256, o.key)));
}

// --- an armed pick (handoff a_face_is_picked_the_way_cad_picks_it) ----------
//
// arm <edge> <from|to> [<topology> [<part>]] | arm off | arm others
// <ghost|hide> -- a joint end's Pick. Arming draws the end's part opaque and
// every other part ghosted or hidden, frames the occurrence the end's body
// anchors, and narrows the raycast to that part: a hover pre-selects and a
// click binds. In sweep mode it first moves the sweep to the as-modelled pose
// (no prompt). Ending it -- a bind, `arm off`, Esc, the row's Cancel, any
// transport verb, leaving sweep mode -- puts back exactly what was shown and
// where the camera was.
//
// Since 2026-11-12 (handoff a_binding_shows_the_moment_it_is_made_and_is_
// corrected_where_it_is_shown) it is not sweep mode's alone: the shell's
// feature body arms it to Pick a face or to Correct one, in either mode and
// for a feature the loaded run does not carry. `<topology>` names the model
// the edge is on (the run's, by default) and `<part>` the feature's own part,
// armed first. A click on a face supersedes the end's one standing binding,
// which is what Correct is.
//
// Since 2026-11-23 an arm is the feature's edit (openEdit): a click puts a
// surface in the set or takes it out, and only the form's tick writes.
async function cmdArm(what, direction, topologyId, partId) {
  // `off` is safe anywhere: the shell posts it on any Esc while it shows a
  // pressed row, and a sweep may have ended in between.
  if (what === "off") return disarmPick("cancel");
  const sweep = state.sweep;
  if (what === "part") {
    const armed = state.armed;
    if (!armed) throw new Error("arm part needs an armed pick");
    const i = armed.parts.findIndex((t) => t.partId === direction);
    if (i === -1) throw new Error("this end has no part \"" + direction + "\" to pick on");
    switchArmedPart(i);
    return { armed: true, part: direction, parts: armed.shas };
  }
  if (what === "others") {
    // The DEFAULT (the Display panel's Other parts): an open form follows it
    // unless the feature has its own (view set others).
    if (AA.ARM_OTHERS_MODES.indexOf(direction) === -1) {
      throw new Error("arm others takes " + AA.ARM_OTHERS_MODES.join(" or ") + ", got " + JSON.stringify(direction));
    }
    AA.writeArmOthers(prefStore(), direction);
    renderHintPanel();
    if (state.armed) {
      settleView(state.armed);
      renderSweepRail();
      if (state.armed.edit) paintEdit();
    }
    return direction;
  }
  const topology = topologyId ? topologyNamed(topologyId) : (sweep ? sweepTopology() : state.currentTopology);
  if (!topology) throw new Error(sweep ? "this run names no topology, so it has no ends to pick"
    : "no topology is open, so there is no end to pick");
  const edge = (topology.edges || []).find((e) => e.id === what);
  if (!edge) throw new Error("unknown edge \"" + what + "\" in topology \"" + topology.id + "\"");
  if (AA.DIRECTIONS.indexOf(direction) === -1) {
    throw new Error("arm <edge> takes an end, " + AA.DIRECTIONS.join(" or ") + ", got " + JSON.stringify(direction));
  }
  beginWrite();
  if (state.armed) {
    const again = state.armed.edgeId === edge.id && state.armed.direction === direction;
    disarmPick("cancel");
    if (again) return { armed: false };
  }
  delete state.rowNotes[edge.id];
  // A selected suggestion's dimming and solid face go first: the arm draws
  // the scene its own way and puts back what it found.
  clearSuggestionFocus();
  const refuse = (text) => {
    state.rowNotes[edge.id] = { text, nodeIds: [] };
    renderSweepRail();
    if (!sweep) showToast(text);
    return { armed: false, note: text };
  };
  if (sweep && sweep.asModelledIndex === null) return refuse(AA.ARMED_PICK_WORDS.noPose);
  // The feature's own part first, when the shell names it (a node two parts
  // share is two features, and each picks on its own part).
  const partIds = AA.pickEndPartIds(topology, edge.id, direction).slice()
    .sort((a, b) => (b === partId) - (a === partId));
  // Every named part with an installed mesh, in AA.pickEndPartIds' order: the
  // first is armed, and the row offers a switch to the other.
  const targets = [];
  for (const id of partIds) {
    const mesh = AA.resolveMeshIdentifier(state.meshList, id, state.partMeshAliases);
    if (mesh && !targets.some((t) => t.sha256 === mesh.sha256)) {
      targets.push({ partId: id, sha256: mesh.sha256, mesh });
    }
  }
  if (!targets.length) return refuse(AA.ARMED_PICK_WORDS.noPart);

  // To the as-modelled pose, remembering where the reader was.
  if (sweep) {
    const from = sweep.index;
    sweep.playing = false;
    if (from !== sweep.asModelledIndex) {
      sweep.returnIndex = from;
      setSweepIndex(sweep.asModelledIndex);
    }
  }
  const restore = {
    camera: state.scene.cameraState(),
    parts: state.scene.listOpenParts().map((sha) => ({ sha, visible: state.scene.isVisible(sha),
      ghost: state.scene.isGhosted(sha), look: state.scene.lookOf(sha) })),
    opened: [],
    cut: state.scene.cutPlane(),
  };
  // Off (the default), nothing here moves the camera: a part opened for the
  // pick does not frame the scene, and leaving puts no camera back.
  const framed = !!state.bindFraming;
  const openTargets = async () => {
    for (const t of targets) {
      if (state.scene.listOpenParts().indexOf(t.sha256) !== -1) continue;
      await state.scene.loadPart(t.sha256);
      restore.opened.push(t.sha256);
    }
  };
  if (framed) await openTargets();
  else await state.scene.withoutFraming(openTargets);
  const names = AA.edgeEndNames(topology, edge);
  // The neighbours an armed pick keeps in view (ghost, not faint): the end's
  // other part, and the parts at the edge's other end -- what the face being
  // picked sits against.
  const near = targets.map((t) => t.sha256)
    .concat(edgeAction(topology, edge, direction).near);
  state.armed = {
    topologyId: topology.id, topology, edgeId: edge.id, direction,
    endName: names[direction] || edge.id,
    parts: targets, active: 0,
    shas: [targets[0].sha256],
    near,
    partWords: AA.partRowWords(targets[0].mesh, state.partNames).text,
    others: AA.readArmOthers(prefStore()),
    // The feature's own view settings (its latest `adjusted`), set below.
    own: {},
    line: "",
    flash: false,
    restore,
    framed,
  };
  state.armed.line = armedIdleLine(state.armed);
  state.armed.edit = openEdit(state.armed);
  state.armed.own = ownViewSettings(state.armed);
  if (sweep) sweep.lastBound = null;
  state.scene.setPickFilter(state.armed.shas);
  if (framed) state.scene.frameOccurrences(anchoredOccurrences([targets[0]]));
  // The view's three controls, each the feature's own or the default: the
  // view now -- or, with no faces read yet, once they land
  // (snapWhenFacesLand) -- the other parts, the section.
  settleView(state.armed);
  // With the other side of the interface bound, the faces that mate with it
  // are ranked, listed under the armed end and pre-lit (AA.rankMatingFaces);
  // the pick still takes any face of the part. Read after the arm returns:
  // a part's shapes may still be being read.
  armMates(state.armed, topology, edge, direction, targets[0].partId);
  const opened = state.armed;
  readEditLines(opened).then(() => snapWhenFacesLand(opened))
    .catch((err) => console.warn("reading the feature's surfaces failed:", err));
  paintEdit();
  // The pre-selection line reads the suggestion engine's fit; classify now,
  // and say the face again when the classes land -- a hover that arrived
  // first read "face N" alone until the pointer moved (ISSUE_20261029_no_
  // check_hovers_the_real_bore_so_the_dods_class_and_radius_line_is_unwitnessed).
  for (const t of targets) {
    ensureFaceClasses(t.sha256).then(() => {
      const face = state.armed ? state.scene.preselected() : null;
      if (face && face.sha256 === t.sha256) onPreselect(face);
    }).catch(() => null);
  }
  renderSweepRail();
  renderDetail();
  postEmbedTree(false);
  return { armed: true, edgeId: edge.id, direction, parts: state.armed.shas };
}

// The armed end's mates, once its feature's ranking lands (rankMatesAt), if
// the same pick is still armed.
function armMates(armed, topology, edge, direction, partId) {
  const feature = featureAt(topology, edge.id, direction);
  if (!feature) return;
  rankMatesAt(topology, featureEnds(topology, feature), partId,
    AA.identityReadThrough(sessionIdentityProjection(), topology), placementsOf(topology)).then((rows) => {
    if (state.armed !== armed || !rows.length) return;
    armed.mates = rows;
    paintArmedMates();
    snapWhenFacesLand(armed);
    if (state.sweep) renderSweepRail(); else renderElementList();
    postEmbedTree(false);
  }).catch((err) => console.warn("ranking the mates failed:", err));
}

// A topology of the projection by id, or a throw naming it.
function topologyNamed(topologyId) {
  const topologies = (state.topologyProjection && state.topologyProjection.topologies) || [];
  const t = topologies.find((x) => x.id === topologyId);
  if (!t) throw new Error("no topology \"" + topologyId + "\" in the projection");
  return t;
}

// The bindings as `topology` reads them (mergedIdentityProjection's rule,
// for a topology that need not be the open one).
function identityFor(topology) {
  return AA.identityReadThrough(sessionIdentityProjection(), topology);
}

// The edge and end a body verb names, checked: {topology, edge, record,
// standing, names}.
function bodyTarget(verb, edgeId, direction, topologyId) {
  const topology = topologyId ? topologyNamed(topologyId) : (state.sweep ? sweepTopology() : state.currentTopology);
  if (!topology) throw new Error("no topology is open, so there is nothing to " + verb);
  const edge = (topology.edges || []).find((e) => e.id === edgeId);
  if (!edge) throw new Error("unknown edge \"" + edgeId + "\" in topology \"" + topology.id + "\"");
  if (AA.DIRECTIONS.indexOf(direction) === -1) {
    throw new Error(verb + " <edge> takes an end, " + AA.DIRECTIONS.join(" or ") + ", got " + JSON.stringify(direction));
  }
  const record = AA.findBindingRecord(identityFor(topology), AA.topologyEdgeKey(topology.id, edge.id));
  const names = AA.edgeEndNames(topology, edge);
  return { topology, edge, record, standing: AA.endBindings(record, direction), names };
}

// unbind <edge> <from|to> [<topology>] -- let the feature that end IS go:
// ONE `retracted` event naming every binding the feature holds
// (AA.buildLetGoEvent) -- one, a set, or several that disagree. The fold
// hides them and history keeps them; the feature is unbound everywhere at
// once. Until 2026-11-18 this took back the END's bindings, one event each,
// and a feature whose faces disagree reads nothing bound at its ends, so
// there was no way to let one go (handoff a_disagreement_is_settled_by_keep_
// or_let_go).
async function cmdUnbind(edgeId, direction, topologyId) {
  const t = bodyTarget("unbind", edgeId, direction, topologyId);
  const key = endFeature(t.topology, t.edge.id, direction);
  const record = key ? window.ViewerApp.featureRecordOf(sessionIdentityProjection(), key) : null;
  const standing = AA.distinctEvents((record && record.bindings) || []);
  if (!standing.length) throw new Error("nothing is bound at " + (t.names[direction] || direction));
  if (state.armed) disarmPick("cancel");
  const toast = AA.BODY_VERB_WORDS.unbound.replace("{end}", t.names[direction] || direction);
  const id = "annotate-" + Date.now() + "-" + slugify(t.edge.id) + "-unbind";
  // An agent's surface is let go by turning it down: there is no binding of
  // a human's to take back for it (AA.humanBindings). A feature standing on
  // the surfaces a human bound, on another mesh (the fold's `restating`),
  // holds both: the human's is taken back and the agent's turned down.
  const human = AA.humanBindings(standing);
  const unchecked = AA.uncheckedBindings(standing);
  let seq = await nextEventSeq((human.length ? 1 : 0) + unchecked.length);
  const fields = (eventId) => ({ eventId, seq: seq++, createdAt: nowIso(), recordedBy: AA.humanActor(AA.CONFIG.reviewer) });
  const events = [];
  if (human.length) events.push(AA.buildLetGoEvent(key, standing, fields(id)));
  unchecked.forEach((p, i) => events.push(AA.buildRejectEvent(p, fields(id + "-rejected-" + (i + 1)))));
  for (const event of events) {
    const suffix = event.verdict === "rejected" ? "_rejected" : "_unbound";
    await writeIdentityEvent(AA.eventFilename(event.seq, slugify(t.edge.id) + suffix), event, toast);
  }
  showToast(toast);
  renderSweepRail();
  postEmbedTree(false);
  return { retracted: human.map((b) => b.event_id), rejected: unchecked.map((p) => p.event_id),
    events: events.map((e) => e.event_id) };
}

// The feature an end names, its record, and the face a body verb names on it
// (`faceIds`: that face, then any more the verb names -- Keep's whole group).
function featureTarget(verb, edgeId, direction, topologyId, sha256, faceText, ...more) {
  const t = bodyTarget(verb, edgeId, direction, topologyId);
  const key = endFeature(t.topology, t.edge.id, direction);
  const record = key ? window.ViewerApp.featureRecordOf(sessionIdentityProjection(), key) : null;
  if (!record) throw new Error("nothing is recorded for the feature at " + (t.names[direction] || direction));
  const faceIds = [faceText].concat(more).map((f) => parseInt(f, 10));
  const faceId = faceIds[0];
  if (!sha256 || !faceIds.every((f) => isFinite(f))) {
    throw new Error(verb + " needs <edge> <end> <topology> <mesh> <face id>");
  }
  return Object.assign(t, { key, record, sha256, faceId, faceIds });
}

// keep <edge> <from|to> <topology> <sha256> <face> [<face> ...] -- settle a
// feature whose faces disagree: the group named is the feature's binding,
// written as ONE feature-keyed event that supersedes every feature-keyed
// binding standing (AA.buildFeatureSetEvent), so nothing disagrees after it;
// faces read through to it before stay in history, replaced. Naming the
// group's every face picks it among groups that share a face (a set and the
// same set with a face added); one face names the first group holding it.
async function cmdKeep(edgeId, direction, topologyId, sha256, faceText, ...more) {
  const t = featureTarget("keep", edgeId, direction, topologyId, sha256, faceText, ...more);
  const named = (f) => f.source_step_sha256 === t.sha256 && t.faceIds.indexOf(f.face_id) !== -1;
  const groups = t.record.disagreement || [];
  const group = t.faceIds.length > 1
    ? groups.find((g) => g.faces.length === t.faceIds.length && g.faces.every(named))
    : groups.find((g) => g.faces.some(named));
  if (!group) throw new Error("face " + t.faceIds.join(", ") + " is not one of the sets that disagree here");
  if (state.armed) disarmPick("cancel");
  const toast = AA.BODY_VERB_WORDS.kept.replace("{face}", String(t.faceId));
  const event = await writeFeatureSet(t.key, t.record, group.faces.map(heldFaceFields), "keep", "_kept", toast);
  showToast(toast);
  renderSweepRail();
  postEmbedTree(false);
  return { kept: group.faces.map((f) => f.face_id), event: event.event_id,
    supersedes: window.ViewerApp.namedIds(event.supersedes) };
}

// drop-face <edge> <from|to> <topology> <sha256> <face> -- take one face out
// of the set a feature holds: the binding again, without it (a correction of
// the feature's one feature-keyed binding, or a fresh one over faces read
// through). The last face is an Unbind, not this.
async function cmdDropFace(edgeId, direction, topologyId, sha256, faceText) {
  const t = featureTarget("drop-face", edgeId, direction, topologyId, sha256, faceText);
  // A restated feature's set on the mesh the face is on (VA.drawnFaces).
  const held = t.record.restating ? window.ViewerApp.drawnFaces(t.record)
    .filter((f) => f.source_step_sha256 === t.sha256) : t.record.faces || [];
  const rest = held.filter((f) => !(f.source_step_sha256 === t.sha256 && f.face_id === t.faceId));
  if (rest.length === held.length) throw new Error("face " + t.faceId + " is not in this feature's set");
  if (!rest.length) throw new Error("that is the feature's only face -- unbind it instead");
  if (state.armed) disarmPick("cancel");
  const toast = AA.BODY_VERB_WORDS.dropped.replace("{face}", String(t.faceId));
  const event = await writeFeatureSet(t.key, t.record, rest.map(heldFaceFields), "drop", "_face_removed", toast);
  showToast(toast);
  renderSweepRail();
  return { faces: rest.map((f) => f.face_id), event: event.event_id };
}

// A face a feature record holds, as an event's geometry key fields.
function heldFaceFields(f) {
  return { sourceStepSha256: f.source_step_sha256, faceId: f.face_id,
    areaNative2: f.area_native2, centroidNative: f.centroid_native };
}

// THE ONE SHAPE a changed set is written in (Keep, Remove, Add a face, a
// Shift-click): one event carrying the whole new set, superseding every
// feature-keyed binding the feature holds (AA.buildFeatureSetEvent) -- so a
// feature holding two (the same pick written twice) holds one after it, not
// three -- or a fresh binding over faces read through to it.
async function writeFeatureSet(key, record, faces, idWord, fileWord, toast) {
  const seq = await nextEventSeq();
  const fields = { eventId: "annotate-" + Date.now() + "-" + slugify(key.node) + "-" + idWord, seq,
    createdAt: nowIso(), recordedBy: AA.humanActor(AA.CONFIG.reviewer), featureKey: key, geometryKeys: faces };
  const event = AA.buildFeatureSetEvent((record && record.bindings) || [], fields);
  await writeIdentityEvent(AA.eventFilename(seq, slugify(key.node) + fileWord), event, toast);
  return event;
}

// flip <edge> <from|to> [<topology>] -- the end's one standing binding is the
// edge's OTHER end: a correction (AA.buildCorrectionEvent) with the direction
// swapped, refused when that end already has a face (two faces at one end are
// never what a one-click flip should make).
async function cmdFlip(edgeId, direction, topologyId) {
  const t = bodyTarget("flip", edgeId, direction, topologyId);
  // An end reads its feature's binding once per face: count events. A
  // restated feature holds the agent's restatement beside his binding: the
  // binding to move is his.
  const human = AA.humanBindings(t.standing);
  const mine = human.length ? human : t.standing;
  const ids = Array.from(new Set(mine.map((b) => b.event_id)));
  if (ids.length !== 1) {
    throw new Error("flip needs exactly one binding at " + (t.names[direction] || direction) +
      ", found " + ids.length);
  }
  const other = AA.otherDirection(direction);
  if (AA.endBindings(t.record, other).length) {
    throw new Error((t.names[other] || other) + " already has a face, so this one cannot move there");
  }
  const binding = mine[0];
  const seq = await nextEventSeq(2);
  // The face belongs to the other end's FEATURE: bound there with the same
  // faces, taken back here (AA.planFeatureWrite, the bind form's planner too).
  const events = AA.planFeatureWrite({
    target: binding,
    featureKey: endFeature(t.topology, t.edge.id, other),
    faces: AA.eventFaceFields(binding),
    fields: { eventId: "annotate-" + Date.now() + "-" + slugify(t.edge.id) + "-flip", seq,
      createdAt: nowIso(), recordedBy: AA.humanActor(AA.CONFIG.reviewer) },
  });
  const toast = AA.BODY_VERB_WORDS.flipped.replace("{end}", t.names[other] || other);
  for (const event of events) {
    await writeIdentityEvent(AA.eventFilename(event.seq, slugify(t.edge.id) +
      (event.verdict === "retracted" ? "_unbound" : "_flipped")), event, toast);
  }
  showToast(toast);
  renderSweepRail();
  return { supersedes: binding.event_id, direction: other, event: events[0].event_id };
}

// What the armed row says at rest: the generic line, or -- when the end has
// two parts to pick on -- which one is armed.
function armedIdleLine(a) {
  return a.parts.length > 1 ? AA.armedWords("onPart", { part: a.partWords }) : AA.ARMED_PICK_WORDS.armed;
}

// Move an armed pick to another of the end's parts: the filter, the solid
// part, the frame and the row's line follow; the pose and the restore stay.
function switchArmedPart(i) {
  const a = state.armed;
  a.active = i;
  const t = a.parts[i];
  a.shas = [t.sha256];
  a.partWords = AA.partRowWords(t.mesh, state.partNames).text;
  state.scene.preselect(null);
  applyArmDisplay();
  state.scene.setPickFilter(a.shas);
  if (a.framed && !a.view) state.scene.frameOccurrences(anchoredOccurrences([t]));
  a.line = armedIdleLine(a);
  a.flash = false;
  if (a.view) state.scene.setSolidEmphasis(a.edit.sha256, []);
  a.view = null;
  a.edit = openEdit(a);
  a.own = ownViewSettings(a);
  // The view follows the part the pick moved to.
  a.viewFrom = null;
  settleView(a);
  readEditLines(a).then(() => snapWhenFacesLand(a)).catch(() => null);
  paintEdit();
  renderSweepRail();
}

// The occurrences of each target ({partId, sha256}) its BODY anchors: a
// pitch arm is drawn five times and an end is on one of them. A link is a
// body here too (AA.sweepTreeSubjects): the pitch link is drawn five times
// and the run poses blade 1's. A part no body lists is every occurrence of it. What an armed pick and a selected
// suggestion both frame.
function anchoredOccurrences(targets) {
  const sweep = state.sweep;
  // With no sweep there are no bodies to anchor: every occurrence of each part.
  if (!sweep) return targets.map((t) => ({ sha256: t.sha256, key: null }));
  const out = [];
  for (const t of targets) {
    const body = t.partId ? AA.sweepTreeSubjects(sweep.tree).find((b) => b.parts.indexOf(t.partId) !== -1) : null;
    const scoped = body ? AA.sweepPartOccurrences(sweep.occurrences, body.name, t.sha256) : [];
    if (scoped.length) out.push(...scoped);
    else out.push({ sha256: t.sha256, key: null });
  }
  return out;
}

// What every open part shows while armed: the armed part shown, its
// neighbours as they were, the rest as they were or hidden (`others`). How
// each looks -- solid, ghost, faint -- is lookOf's (applyLooks).
function applyArmDisplay() {
  const a = state.armed;
  if (!a) return;
  const viewed = armedViewPlan();
  for (const entry of a.restore.parts.concat(a.restore.opened.map((sha) => ({ sha, visible: true })))) {
    const own = a.shas.indexOf(entry.sha) !== -1;
    const plan = viewed && viewed[entry.sha];
    if (plan) {
      state.scene.setVisible(entry.sha, own || (plan.visible && entry.visible));
      state.scene.setWireframe(entry.sha, plan.wire);
    } else if (own) {
      state.scene.setVisible(entry.sha, true);
      state.scene.setWireframe(entry.sha, false);
    } else if (a.others === AA.ARM_OTHERS_MODES[1] && a.near.indexOf(entry.sha) === -1) {
      state.scene.setVisible(entry.sha, false);
    } else {
      state.scene.setVisible(entry.sha, entry.visible);
      state.scene.setWireframe(entry.sha, a.others === AA.ARM_OTHERS_MODES[2]);
    }
  }
  applyLooks();
}

// --- a feature's view (handoff a_suggestion_opens_on_its_own_view) ----------
//
// With "Snap to the suggested view" on, a feature's form opens on its view:
// the one saved for it, else the one an agent gave with its surest open
// proposal, else the one its faces give (AA.deriveFeatureView) -- from the
// set, or, with nothing in the set, from the surest proposal or the first
// suggestion. A view is the camera (in the part's frame, applied through the
// occurrence the arm is on, so a re-pose moves it with the part) and what is
// drawn (the solids the faces are on solid, the rest of the part see-through,
// the other parts as "Other parts" says; an optional section). Save view
// writes the camera and the drawing as the feature's own; Put back writes
// `cleared`. Every write is an event of its own stream
// (data/inbox/feature-views/), beside the bindings and never inside one.

// The view an open form is on, as how each open part is drawn, or null.
function armedViewPlan() {
  const a = state.armed;
  if (!a || !a.view || !state.scene) return null;
  return AA.planViewDisplay(a.view.view.draw, state.scene.listOpenParts(), a.shas, a.near);
}

// The views, read again: the folder's inbox once granted, else the served copy.
async function readViews() {
  const log = state.storage && typeof state.storage.readFeatureViewLog === "function"
    ? await state.storage.readFeatureViewLog().catch(() => null) : null;
  state.viewEvents = log && Array.isArray(log.events) ? log.events.slice() : [];
  state.views = AA.foldFeatureViews(state.viewEvents);
}

// A form's proposals, surest first, the proposal vocabulary's own order.
function surestProposals(a) {
  const order = window.TolstackVocab.viewer.list("PROPOSAL_CONFIDENCES");
  const rank = (p) => { const i = order.indexOf(p.confidence); return i === -1 ? order.length : i; };
  return editRecord(a).proposals.map((p, i) => ({ p, i }))
    .sort((x, y) => (rank(x.p) - rank(y.p)) || (x.i - y.i)).map((x) => x.p);
}

// The faces a view is derived from: the set; else the surest proposal's on
// this mesh, or their twins here; else the first suggestion's. [] when there
// are none yet.
function viewFaces(a) {
  const e = a.edit;
  const held = AA.editFaces(e.lines);
  if (held.length) return held;
  for (const p of surestProposals(a)) {
    const dicts = AA.eventFaceDicts(p).filter(Boolean);
    const faces = dicts.filter((g) => g.source_step_sha256 === e.sha256).map((g) => g.face_id);
    if (faces.length) return faces;
    const twins = dicts.length ? twinsOn(e.sha256, dicts) : null;
    if (twins && twins.paired) return twins.faces;
  }
  let first = [];
  try { first = editSuggestions(a).find((sug) => (sug.faces || []).length) || null; } catch (_) { first = null; }
  return first ? first.faces.map(Number).filter((f) => isFinite(f)) : [];
}

// The occurrence of the armed part a view is applied through: the one the
// arm's body anchors (anchoredOccurrences), or the part's first.
function viewOccurrence(a, key) {
  const t = a.parts[a.active];
  const anchored = key !== undefined ? key : ((anchoredOccurrences([t])[0] || {}).key);
  return state.scene.occurrenceMatrix(t.sha256, anchored == null ? null : anchored);
}

// The view the faces give, or null while there are none.
function derivedFeatureView(a) {
  const e = a.edit;
  const faces = viewFaces(a);
  if (!faces.length) return null;
  const shape = state.scene.faceTriangles(e.sha256, faces);
  const occ = viewOccurrence(a);
  if (!shape || !shape.tris.length || !occ) return null;
  const inv = AA.viewInvertRigid(occ.elements);
  const cam = state.scene.cameraState();
  const derived = AA.deriveFeatureView({ tris: shape.tris, partCentre: shape.partCentre,
    up: AA.viewApplyDirection(inv, [0, 0, 1]), fallback: AA.viewApplyDirection(inv, [0.45, -0.8, 0.4]),
    fov: cam.fov, aspect: state.scene.camera.aspect });
  if (!derived) return null;
  return { source: AA.VIEW_SOURCES[2], eventId: null, kind: derived.kind, faces, matrix: occ.elements, key: occ.key,
    view: { frame: { sha256: e.sha256, occurrence: occ.key }, camera: derived.camera,
      draw: AA.derivedViewDraw(shape.solids, a.others), cut: derived.cut } };
}

// The view a form opens on: saved, an agent's, or derived (AA.chooseFeatureView).
function featureView(a) {
  const e = a.edit;
  if (!e || !e.key) return null;
  const chosen = AA.chooseFeatureView(state.views, e.key, surestProposals(a).map((p) => p.event_id));
  if (chosen.event) {
    const v = AA.normaliseView(chosen.event.view);
    const occ = viewOccurrence(a, v.frame.occurrence);
    if (occ) {
      // A solid is a mesh's own: on another mesh of the part (a swap), the
      // faces' own solids stand in for the ones it names.
      if (v.frame.sha256 !== e.sha256) {
        const shape = state.scene.faceTriangles(e.sha256, viewFaces(a));
        v.draw.solids = AA.derivedViewDraw(shape ? shape.solids : []).solids;
      }
      return { source: chosen.source, eventId: chosen.event.event_id, kind: null, matrix: occ.elements,
        key: occ.key, view: v };
    }
  }
  return derivedFeatureView(a);
}

// The defaults (the Display panel's "When a feature opens").
function viewDefaults() {
  return { snap: !!state.viewSnap, others: AA.readArmOthers(prefStore()), cut: !!state.viewCut };
}

// An open form's own settings: what the feature's latest `adjusted` holds.
function ownViewSettings(a) {
  const e = a && a.edit;
  if (!e || !e.key) return {};
  try { return AA.viewSettingsOf(state.views, e.key); } catch (_) { return {}; }
}

// What each control is for an open form, now.
function viewSettingsNow(a) {
  return AA.effectiveViewSettings(viewDefaults(), a.own || {});
}

// THE ONE PLACE an open form's view follows its three controls: on opening
// it, and whenever a default or one of the feature's own settings changes.
// Snap on goes to the feature's view (eased) or waits for its faces; off
// puts the camera back where it was when the view was taken. Other parts
// redraws every other part; Section cuts or uncuts. A view the reader went
// to by hand with Snap off (Save view, Suggested view) is Snap's to take down
// only once Snap has held it (`a.snapped`): switching another control leaves it.
function settleView(a) {
  if (!a || state.armed !== a) return;
  const s = viewSettingsNow(a);
  a.others = s.others;
  if (a.view) a.view.view.draw.others = s.others;
  if (s.snap && a.view) {
    a.snapped = true;
  } else if (s.snap && !a.viewPending && a.edit) {
    if (!a.viewFrom) a.viewFrom = state.scene.cameraState();
    a.snapped = true;
    const v = featureView(a);
    if (v) applyFeatureView(a, v);
    else a.viewPending = true;
  } else if (!s.snap && (a.viewPending || (a.view && a.snapped))) {
    leaveFeatureView(a);
  }
  applyArmDisplay();
  settleCut(a);
}

// The section an open form's Section asks for: the view's own where it has
// one, else through the point the camera turns about (where a move is going,
// mid-move), facing the camera. Off: none.
function settleCut(a) {
  if (!a || state.armed !== a) return;
  let cut = null;
  if (viewSettingsNow(a).cut) {
    if (a.view && a.view.view.cut) cut = AA.viewCutToWorld(a.view.view.cut, a.view.matrix);
    else {
      const cam = state.scene.cameraState();
      cut = { point: cam.target, normal: cam.position.map((x, i) => x - cam.target[i]) };
    }
  }
  state.scene.setCutPlane(cut);
  if (window.__featureView) window.__featureView.cut = state.scene.cutPlane();
}

// Snap turned off on an open form: the view's drawing comes down and the
// camera glides back to where it was when the view was taken.
function leaveFeatureView(a) {
  const had = !!a.view;
  a.view = null;
  a.viewPending = false;
  a.snapped = false;
  a.viewMarked = [];
  state.scene.clearMarks("view");
  if (a.edit) state.scene.setSolidEmphasis(a.edit.sha256, []);
  for (const sha of state.scene.listOpenParts()) state.scene.setWireframe(sha, false);
  window.__featureView = null;
  if (had && a.viewFrom) state.scene.setCameraState(a.viewFrom);
  a.viewFrom = null;
  // Leaving the form puts a camera back only where Frame moved it.
  a.framed = !!state.bindFraming;
}

// Go to a view: the camera glides there, the parts are drawn as it says.
// Other parts and the section are the form's controls (settleView), not the
// view's.
function applyFeatureView(a, v) {
  a.view = v;
  a.viewPending = false;
  a.framed = true;
  v.view.draw.others = a.others;
  const world = AA.viewCameraToWorld(v.view.camera, v.matrix);
  state.scene.setCameraState({ position: world.position, target: world.target, fit: null });
  a.viewCamera = state.scene.cameraState();
  drawFeatureView(a);
  // Faces a view was framed on that the set does not hold (a proposal's, a
  // suggestion's) wear the suggestion colour, so what it is about is lit.
  a.viewMarked = (v.faces || []).slice();
  markViewFaces(a);
  window.__featureView = { source: v.source, kind: v.kind, eventId: v.eventId, faces: v.faces || null,
    camera: a.viewCamera, solids: state.scene.solidEmphasis(a.edit.sha256), cut: state.scene.cutPlane() };
}

// What the open view draws, now: the solids, the section, every part's look.
function drawFeatureView(a) {
  const v = a.view;
  if (!v) return;
  const solids = Object.keys(v.view.draw.solids).filter((id) => v.view.draw.solids[id] === AA.VIEW_LOOKS[0]);
  state.scene.setSolidEmphasis(a.edit.sha256, solids, v.key == null ? null : v.key);
  applyArmDisplay();
  settleCut(a);
}

// The view's own drawing taken down (the arm ending, or the view going).
// The view's faces the set does not hold, marked; the ones it holds wear the
// set's tint instead.
function markViewFaces(a) {
  state.scene.clearMarks("view");
  const held = new Set(AA.editFaces(a.edit.lines));
  for (const f of a.viewMarked || []) if (!held.has(f)) state.scene.markFace(a.edit.sha256, f, "view");
}

function undrawFeatureView(a) {
  state.scene.clearMarks("view");
  if (a.edit) state.scene.setSolidEmphasis(a.edit.sha256, []);
  for (const sha of state.scene.listOpenParts()) state.scene.setWireframe(sha, false);
  state.scene.setCutPlane(a.restore.cut || null);
}

// A form opened before its faces were read (nothing bound, the suggestions
// still coming): it goes to the derived view once they land -- unless the
// reader has taken the camera meanwhile.
function snapWhenFacesLand(a) {
  if (!a || state.armed !== a || !a.viewPending || !viewSettingsNow(a).snap) return;
  const now = state.scene.cameraState();
  const was = a.viewFrom;
  const moved = was && now.position.some((x, i) => Math.abs(x - was.position[i]) > 1e-6);
  if (moved) { a.viewPending = false; return; }
  const v = featureView(a);
  if (v) applyFeatureView(a, v);
}

// view snap [on|off] | view cut [on|off] -- two of the DEFAULTS (the Display
// panel's "When a feature opens"; the third is `arm others`), which an open
// form follows where the feature has no setting of its own.
// view set <snap|others|cut> <value|default> -- the open feature's OWN
// setting (its form's control, its menu's item), written at once as one
// `adjusted` event; `default` takes it back.
// view show | view save | view clear | view state -- go to the view, the
// form's Save view and Suggested view, and what a harness reads.
async function cmdView(what, value, third) {
  if (what === "state") return viewSnapshot();
  if (what === "snap" || what === "cut") {
    const key = what === "snap" ? "viewSnap" : "viewCut";
    state[key] = value === undefined ? !state[key] : AA.parseOnOff(value);
    AA.writeStoredOnOff(prefStore(), AA.PREF_KEYS[key], state[key]);
    renderHintPanel();
    if (state.armed && state.armed.edit) {
      settleView(state.armed);
      paintEdit();
    }
    return state[key];
  }
  const a = state.armed;
  if (!a || !a.edit) throw new Error("no feature is open -- open one from the tree");
  if (what === "set") return setOwnViewSetting(a, value, third);
  if (what === "show") {
    const v = featureView(a);
    if (!v) return { view: null };
    applyFeatureView(a, v);
    paintEdit();
    return viewSnapshot();
  }
  if (what === "save" || what === "clear") return saveFeatureView(a, what === "save");
  throw new Error("view takes snap, cut, set, show, save, clear or state, got " + JSON.stringify(what));
}

// One of the open feature's own settings, set or taken back (`default`): the
// whole set written as one `adjusted` event, then the scene follows it.
async function setOwnViewSetting(a, key, word) {
  if (AA.VIEW_SETTING_KEYS.indexOf(key) === -1) {
    throw new Error("view set takes " + AA.VIEW_SETTING_KEYS.join(", ") + ", got " + JSON.stringify(key));
  }
  if (word === undefined) throw new Error("view set " + key + " takes a value or default");
  const own = Object.assign({}, a.own || {});
  if (word === "default") delete own[key];
  else own[key] = AA.parseViewSetting(key, word);
  const written = await writeViewEvent(a, AA.FEATURE_VIEW_ACTIONS[2], { settings: own });
  // Nothing written: the form's control goes back to what stands.
  if (written.action === "busy") { paintEdit(); return written; }
  if (state.armed === a) {
    a.own = own;
    settleView(a);
    paintEdit();
  }
  return Object.assign(written, { settings: own });
}

// The view on screen as the record says it, in the part's frame.
function viewOnScreen(a) {
  const e = a.edit;
  const occ = a.view ? { elements: a.view.matrix, key: a.view.key } : viewOccurrence(a);
  const cam = state.scene.cameraState();
  const camera = AA.viewCameraToLocal({ position: cam.position, target: cam.target, up: cam.up,
    fov: cam.fov, zoom: cam.zoom }, occ.elements);
  const base = a.view ? a.view.view.draw
    : AA.derivedViewDraw(state.scene.solidEmphasis(e.sha256), a.others);
  const draw = { part: base.part, solids: Object.assign({}, base.solids), others: a.others, parts: {} };
  // Each other part whose look on screen is not the one Other parts gives it
  // -- hidden, isolated away, drawn solid or as wireframe -- keeps that look.
  const onScreen = {};
  for (const sha of state.scene.listOpenParts()) {
    onScreen[sha] = { visible: state.scene.isVisible(sha), wire: state.scene.isWireframe(sha),
      look: state.scene.lookOf(sha) };
  }
  draw.parts = AA.viewPartLooks(draw, onScreen, a.shas, a.near);
  const cut = state.scene.cutPlane();
  return { frame: { sha256: e.sha256, occurrence: occ.key == null ? null : occ.key }, camera, draw,
    cut: cut ? AA.viewCutToLocal(cut, occ.elements) : null, matrix: occ.elements, key: occ.key };
}

// Save view (`saved`, the screen's camera and drawing) or Suggested view
// (`cleared`): one event, numbered past the folder's.
async function saveFeatureView(a, save) {
  const shown = save ? viewOnScreen(a) : null;
  const written = await writeViewEvent(a, save ? AA.FEATURE_VIEW_ACTIONS[0] : AA.FEATURE_VIEW_ACTIONS[1],
    { view: shown ? { frame: shown.frame, camera: shown.camera, draw: shown.draw, cut: shown.cut } : undefined });
  if (written.action === "busy") return written;
  if (state.armed === a) {
    if (save) {
      a.view = { source: AA.VIEW_SOURCES[0], eventId: written.eventId, kind: null, matrix: shown.matrix,
        key: shown.key, view: AA.normaliseView(written.event.view) };
    } else {
      // The saved view is gone whatever Snap says: the form goes to the one
      // its faces give (or an agent's), so the press moves the scene and
      // Suggested view leaves with the saved view.
      const v = featureView(a);
      if (v) applyFeatureView(a, v);
      else leaveFeatureView(a);
    }
    paintEdit();
  }
  setBanner(save ? "View saved" : "Back to the suggested view", "ok");
  return { action: written.action, eventId: written.eventId, filename: written.filename };
}

// THE ONE WRITER of the pane's view events: `action` for the open feature,
// with `extra` ({view} or {settings}), numbered past the folder's; the fold
// and the served copy follow.
let viewWriteBusy = false;
async function writeViewEvent(a, action, extra) {
  if (viewWriteBusy) return { action: "busy" };
  viewWriteBusy = true;
  try {
    const e = a.edit;
    if (state.storage.ensureWriter && !state.storage.writeGranted()) {
      await state.storage.ensureWriter();
      renderPaneStatus();
    }
    await readViews();
    const seq = AA.nextViewSeq(state.viewEvents);
    const event = AA.buildFeatureViewEvent(Object.assign({
      eventId: "view-" + String(seq).padStart(4, "0") + "-" + e.key.part + "-" + e.key.node,
      seq, createdAt: nowIso(), recordedBy: AA.humanActor(AA.CONFIG.reviewer), featureKey: e.key, action,
    }, extra || {}));
    const filename = await state.storage.writeFeatureViewEvent(AA.featureViewFilename(seq, e.key.node), event);
    state.viewEvents.push(event);
    state.views = AA.foldFeatureViews(state.viewEvents);
    publishViews().catch((err) => console.warn("the served views were not rewritten:", err));
    return { action, eventId: event.event_id, filename, event };
  } finally {
    viewWriteBusy = false;
  }
}

// The served copy of the views, rewritten after a write (best effort: the
// event is in the folder).
async function publishViews() {
  if (typeof state.storage.writeServedViewLog !== "function") return;
  if (state.storage.writeGranted && !state.storage.writeGranted()) return;
  await state.storage.writeServedViewLog({ schema: AA.FEATURE_VIEW_LOG_SCHEMA, events: state.viewEvents });
}

// The open form's view, as the shell and a harness read it: `settings` the
// form's three controls (AA.viewSettingRows: each the feature's own or the
// default, in the Display panel's words), `defaults` the Display panel's.
function viewSnapshot() {
  const a = state.armed;
  const v = a && a.view;
  const defaults = viewDefaults();
  const own = a ? a.own || {} : {};
  const now = AA.effectiveViewSettings(defaults, own);
  return { snap: now.snap, source: v ? v.source : null, saved: !!(v && v.source === AA.VIEW_SOURCES[0]),
    pending: !!(a && a.viewPending), others: a ? a.others : defaults.others,
    cut: state.scene ? state.scene.cutPlane() : null,
    defaults, own: Object.assign({}, own), settings: AA.viewSettingRows(defaults, own) };
}

// End the arm and put the scene back. `reason` is what the result says.
function disarmPick(reason) {
  const sweep = state.sweep;
  const a = state.armed;
  if (!a) return { armed: false, reason: "not armed" };
  state.armed = null;
  // The set's tint comes down with the edit.
  state.scene.highlightFaces([]);
  window.__edit = null;
  state.scene.setPickFilter(null);
  if (a.mates && a.mates.length) {
    // The pre-lit mates come down; bind mode's own suggestions, if on, go back.
    state.scene.clearMarks("suggested");
    window.__armedMates = null;
    if (!sweep) refreshSuggestions();
  }
  undrawFeatureView(a);
  window.__featureView = null;
  for (const entry of a.restore.parts) state.scene.setVisible(entry.sha, entry.visible);
  for (const sha of a.restore.opened) state.scene.unloadPart(sha);
  // Outside sweep mode nothing owns the looks at rest, so each part gets back
  // the look it had when the pick was armed.
  if (!sweep) for (const entry of a.restore.parts) if (entry.look) state.scene.setLook(entry.sha, entry.look);
  // Back to rest -- or to whatever action is still in view under the arm.
  applyLooks();
  if (a.framed) state.scene.setCameraState(a.restore.camera);
  renderSweepRail();
  renderDetail();
  postEmbedTree(false);
  return { armed: false, reason };
}

// While a feature is open for editing the pose is held: a binding is
// identity recorded against the as-modelled geometry, and a move of the pose
// used to close the form with its unsaved faces and no word. The controls
// are disabled with this said on hover; the verbs refuse in the same words.
const TRANSPORT_HELD_WORDS = "tick or cancel the feature first -- moving the pose would drop its faces";

function transportHeld() {
  return !!(state.armed && state.armed.edit);
}

function refuseTransportWhileEditing() {
  if (transportHeld()) throw new Error(TRANSPORT_HELD_WORDS);
}

// A transport verb moves the pose, so it ends the arm; and the reader has
// left the frame the bar would have offered to go back to.
function transportEndsArm() {
  const sweep = state.sweep;
  if (!sweep) return;
  if (state.armed) disarmPick("moved");
  sweep.returnIndex = null;
}

// The state line of the armed row, rewritten in place: the pointer moves
// faster than a rebuilt rail should, and the mirror follows the text.
function setArmedLine(text, flash) {
  const a = state.armed;
  if (!a) return;
  a.line = text;
  a.flash = !!flash;
  const node = document.querySelector("#sweep-tree .tree-row--armed .tree-row__face");
  // Outside sweep mode the line lives only in the shell's feature body.
  if (!state.sweep) { postEmbedTree(false); return; }
  if (!node) { renderSweepRail(); return; }
  node.textContent = text;
  node.classList.remove("tree-row__note--flash");
  if (flash) { void node.offsetWidth; node.classList.add("tree-row__note--flash"); }
}

// The raw storage text, kept behind the armed row's hover.
function setArmedHover(text) {
  const row = document.querySelector("#sweep-tree .tree-row--armed");
  if (row) row.title = text;
}

function onPreselect(face) {
  const a = state.armed;
  // A click being read keeps its line until it lands.
  if (!a || a.busy) return;
  const classes = face ? state.faceClasses[face.sha256] : null;
  setArmedLine(face ? AA.preselectWords(face.faceId, classes ? classes[face.faceId] : null)
    : armedIdleLine(a));
}

// --- the feature's form: its set, held here (handoff editing_a_feature_opens_
// its_form_where_the_tree_was, 2026-11-23) --------------------------------------
//
// An armed pick IS an edit of the feature at its end. The shell's form draws
// the set this holds (the tree message's `edit`), and nothing is written until
// its tick (`edit ok`). A click on the feature's part puts the surface clicked
// -- the face and every segment of its surface joined to it -- in the set, or
// takes it out (AA.editToggle); same-surface faces that sit apart, and the
// other holes of a pattern, become suggestion lines and are never taken
// unasked. Until 2026-11-23 one click did one of five things, the page did not
// say which, and each wrote at once: a plain click replaced the binding, Add a
// face and a Shift-click added to it, a re-click on a held face replaced it,
// and a hole offered its pattern in a bar over the canvas.

// The edit an arm opens: the feature, the faces it holds on the armed part
// (as lines once the part's surfaces are read, readEditLines), and nothing
// offered or dismissed. A feature whose faces disagree opens empty, each set
// that disagrees a suggestion.
//
// Faces standing on another mesh of the part (an agent's proposal on blade
// 1's own mesh, where the page draws the design blade) are held as their
// twins on the armed mesh (AA.twinFaces), and the tick writes them back as
// the faces they twin (editPlan). Where they do not all pair, the set
// leaves them out, `unshown` names their mesh, a line of the form offers it
// (editSuggestions), and the tick will not read the set as a let-go
// (2026-12-10: two such features opened empty and a press rejected both).
function openEdit(a) {
  const VA = window.ViewerApp;
  const key = endFeature(a.topology, a.edgeId, a.direction);
  const feature = featureAt(a.topology, a.edgeId, a.direction);
  const known = editRecord(a);
  const record = known.record;
  const sha = a.parts[a.active].sha256;
  const disagree = !!(record && record.state === VA.FEATURE_STATES[1]);
  const standing = disagree ? [] : known.faces;
  const held = standing.filter((f) => f.source_step_sha256 === sha).map((f) => f.face_id);
  const away = standing.filter((f) => f.source_step_sha256 !== sha);
  let twins = null;
  let unshown = null;
  if (away.length) {
    const meshes = Array.from(new Set(away.map((f) => f.source_step_sha256)));
    const t = meshes.length === 1 ? twinsOn(sha, away) : null;
    if (t && t.paired) {
      // A restated feature's his faces are on this mesh already: those twin nothing.
      const fresh = t.faces.filter((f) => held.indexOf(f) === -1);
      if (fresh.length) twins = { sha256: meshes[0], map: pickTwins(t.twins, fresh) };
      held.push(...fresh);
    } else {
      unshown = { meshes, faces: away };
    }
  }
  return { key, featureId: feature ? feature.id : null, sha256: sha, initial: held.slice(),
    lines: AA.editLinesOf(held, null), dismissed: [], offers: [], read: false, queue: Promise.resolve(),
    twins, unshown };
}

// Faces on another mesh of the part, found on `sha256` (AA.twinFaces with the
// restating rule's fingerprint). [] twins when the part is not open.
function twinsOn(sha256, dicts) {
  return AA.twinFaces(dicts, state.scene.faceRecords(sha256), window.ViewerApp.faceMatches);
}

// {drawn id: dict} kept for `ids` only.
function pickTwins(map, ids) {
  const out = {};
  ids.forEach((f) => { if (map[f]) out[f] = map[f]; });
  return out;
}

// The everyday name of a mesh, for a line that names it.
function meshWords(sha256) {
  const mesh = AA.resolveMeshIdentifier(state.meshList, sha256, state.partMeshAliases);
  return mesh ? AA.partRowWords(mesh, state.partNames).text : String(sha256).slice(0, 12);
}

// What the feature holds and what is proposed for it: its record's, and --
// where a record keyed by feature has not been folded (a projection read with
// edge-end records only) -- what its ends read, as the answer path before the
// form read them (AA.endBindings, AA.endProposals). {record, standing,
// proposals, faces}; `faces` is [{source_step_sha256, face_id}].
function editRecord(a) {
  const VA = window.ViewerApp;
  const key = endFeature(a.topology, a.edgeId, a.direction);
  const record = key ? VA.featureRecordOf(sessionIdentityProjection(), key) : null;
  const feature = featureAt(a.topology, a.edgeId, a.direction);
  const ends = feature ? featureEnds(a.topology, feature) : [{ edgeId: a.edgeId, direction: a.direction }];
  let standing = (record && record.bindings) || [];
  const proposals = AA.distinctEvents((record && record.proposals) || []);
  const atEnds = [];
  for (const end of ends) {
    const rec = AA.findBindingRecord(identityFor(a.topology), AA.topologyEdgeKey(a.topologyId, end.edgeId));
    AA.endProposals(rec, end.direction).forEach((p) => {
      if (!proposals.some((q) => q.event_id === p.event_id)) proposals.push(p);
    });
    atEnds.push(...AA.endBindings(rec, end.direction));
  }
  // A restated feature is one surface on two meshes: the page draws his.
  let faces = record ? window.ViewerApp.drawnFaces(record) : [];
  if (!record) {
    standing = AA.distinctEvents(atEnds);
    faces = atEnds.map((b) => b.geometry_key).filter(Boolean);
  }
  return { record, standing, proposals, faces };
}

// The held faces as surfaces and patterns, once the part's classes are read.
// Only while the set is still the one the arm opened with.
async function readEditLines(a) {
  const e = a.edit;
  const sibs = {};
  for (const f of e.initial) sibs[f] = await surfaceSiblingsOf(e.sha256, f).catch(() => null);
  if (state.armed !== a || e.read) return;
  e.read = true;
  if (AA.editFaces(e.lines).join(",") === e.initial.slice().sort((x, y) => x - y).join(",")) {
    e.lines = AA.editLinesOf(e.initial, (f) => sibs[f]);
  }
  // A feature that holds one hole of a pattern is offered the rest of it at
  // once, as a click on that hole would be.
  const held = new Set(e.initial);
  e.lines.filter((l) => l.kind === AA.EDIT_LINE_KINDS[0]).forEach((l) => {
    const sib = sibs[l.faces[0]];
    const rest = sib ? sib.pattern.filter((f) => !held.has(f)) : [];
    if (rest.length) {
      e.offers.push({ faces: rest, holes: sib.holes, with: l.faces[0], why: AA.EDIT_LINE_WORDS.pattern, text: null });
    }
  });
  paintEdit();
}

// The set in the scene: every face of it in the pick tint.
function paintEdit() {
  const a = state.armed;
  if (!a || !a.edit) return;
  if (a.viewMarked && a.viewMarked.length) markViewFaces(a);
  state.scene.highlightFaces(AA.editFaces(a.edit.lines).map((faceId) => ({ sha256: a.edit.sha256, faceId })));
  window.__edit = editSnapshot();
  postEmbedTree(false);
}

// One click while armed: on the feature's part, its surface in or out; empty
// space and other parts, nothing. Clicks are read in the order they land (a
// part's surfaces can take a second to read the first time).
function armedClick(pick) {
  const a = state.armed;
  if (!pick || !a.edit || pick.sha256 !== a.edit.sha256) return Promise.resolve({ action: "stay" });
  const run = a.edit.queue.then(() => editClick(a, pick.faceId));
  a.edit.queue = run.catch(() => null);
  return run;
}

async function editClick(a, faceId) {
  const e = a.edit;
  const sib = await surfaceSiblingsOf(e.sha256, faceId);
  if (state.armed !== a) return { action: "stay" };
  const surface = [faceId].concat(sib.swept);
  const had = AA.editFaces(e.lines).indexOf(faceId) !== -1;
  e.lines = AA.editToggle(e.lines, surface);
  // What the surface brings along, offered: its apart faces, its pattern --
  // or, a hole of the whole pattern opposite, that pattern (2026-11-18).
  if (!had) {
    const sets = withOppositePattern(sib, patternRowWith(a.topology, { edgeId: a.edgeId, direction: a.direction },
      e.sha256, faceId), faceId);
    const W = AA.EDIT_LINE_WORDS;
    const offers = [];
    if (sets.pattern.length) {
      offers.push({ faces: sets.pattern, holes: sets.holes, with: faceId,
        why: sets.opposite ? sets.opposite.reason : W.pattern,
        text: sets.opposite ? sets.opposite.text : null });
    }
    if (sib.offered.length) offers.push({ faces: sib.offered, holes: 0, with: null, why: W.sameSurface, text: null });
    e.offers = offers.concat(e.offers).slice(0, AA.CANDIDATES_LISTED);
  }
  paintEdit();
  return { action: had ? "out" : "in", faceId, faces: surface, set: AA.editFaces(e.lines) };
}

// What the form lists under the set, best first: the sets that disagree, the
// open proposals, what the last clicks brought along, then the mates and the
// contact faces -- each once, none the set already holds, none on another
// part. {key, text, why, title, faces, holes, proposal?, with?}.
function editSuggestions(a) {
  const e = a.edit;
  const VA = window.ViewerApp;
  const W = AA.EDIT_LINE_WORDS;
  const classes = state.faceClasses[e.sha256] || null;
  const held = new Set(AA.editFaces(e.lines));
  const out = [];
  const seen = new Set();
  const words = (line) => editLineWords(e.sha256, line, classes);
  const put = (s) => {
    const given = s.faces.map(Number).filter((f) => isFinite(f));
    // A suggested face stands for its surface, as a click does; a pattern's
    // holes are already each whole.
    // A proposal's twins name what it names, no more.
    const pattern = s.holes > 1;
    const faces = pattern || s.twins ? given : surfaceNow(e.sha256, given);
    if (!faces.length) return;
    // A correction replaces the set, so it is offered unless it IS the set;
    // anything else adds to it, so it is offered unless the set holds it.
    if (s.replaces ? faces.length === held.size && faces.every((f) => held.has(f))
      : faces.every((f) => held.has(f))) return;
    const key = faces.slice().sort((x, y) => x - y).join("-");
    if (seen.has(key)) {
      // A proposal's twins name exactly these faces, where an earlier line got
      // them by widening one face to its surface (0195 against 0008's face
      // 104): the twinned line is the one taken, so it stands.
      const widened = s.twins ? out.findIndex((o) => o.key === key && !o.twins) : -1;
      if (widened === -1) return;
      out.splice(widened, 1);
    }
    seen.add(key);
    const line = pattern ? { kind: AA.EDIT_LINE_KINDS[1], faces, holes: s.holes - (s.with != null ? 1 : 0) }
      : { kind: AA.EDIT_LINE_KINDS[0], faces };
    const text = (pattern && s.text) || words(line);
    // What a correction changes, against the set the feature holds now.
    const drops = s.replaces ? Array.from(held).filter((f) => faces.indexOf(f) === -1).sort((x, y) => x - y) : [];
    const adds = s.replaces ? faces.filter((f) => !held.has(f)).length : 0;
    const why = [s.why].concat(s.replaces ? [AA.editChangeWords(adds, drops.length)] : []).filter(Boolean).join(" · ");
    out.push(Object.assign({ key, text, why, faces, holes: s.holes || 0,
      title: [text, why, s.detail, AA.editLineIds(line)].filter(Boolean).join("\n") },
    s.proposal ? { proposal: s.proposal } : {}, s.with != null ? { with: s.with } : {},
    s.replaces ? { replaces: true, drops } : {}, s.twins ? { twins: s.twins } : {}));
  };
  // A set on another mesh of the part that has no twin here: a line naming
  // that mesh, which, taken, re-arms the form there (rearmOn).
  const elsewhere = (s) => {
    const ids = s.faces.map((d) => d.face_id).sort((x, y) => x - y);
    const key = "mesh-" + s.sha256.slice(0, 12) + "-" + ids.join("-");
    if (seen.has(key)) return;
    seen.add(key);
    const text = AA.editWord("onMesh", { mesh: meshWords(s.sha256) }) + " · " +
      (ids.length === 1 ? AA.editWord("face", { face: ids[0] }) : AA.editWord("faces", { n: ids.length }));
    out.push(Object.assign({ key, text, why: s.why || "", faces: [], holes: 0,
      title: [text, s.why, s.detail, AA.editLineIds({ faces: ids })].filter(Boolean).join("\n"),
      elsewhere: { sha256: s.sha256, faces: ids } }, s.proposal ? { proposal: s.proposal } : {}));
  };
  const record = e.key ? VA.featureRecordOf(sessionIdentityProjection(), e.key) : null;
  // A proposal on a feature a human bound is a suggested correction: taken,
  // it is the set.
  const corrects = !!record && AA.humanBindings(record.bindings || []).length > 0;
  if (record && record.state === VA.FEATURE_STATES[1]) {
    (record.disagreement || []).forEach((g) => put({ faces: g.faces.filter((f) => f.source_step_sha256 === e.sha256)
      .map((f) => f.face_id), why: W.disagree }));
  }
  const unshown = e.unshown ? e.unshown.faces : [];
  AA.surestFirst(editRecord(a).proposals).forEach((p) => {
    // The proposal a restated feature stands on is its set already.
    if (e.dismissed.indexOf(p.event_id) !== -1 || (record && p.event_id === record.restating)) return;
    const dicts = AA.eventFaceDicts(p);
    const base = { why: AA.editWord("proposal", { confidence: p.confidence }), proposal: p.event_id,
      replaces: corrects,
      detail: AA.proposalHoverText({ actor: AA.actorWords(p.recorded_by), confidence: p.confidence, basis: p.basis || "" }) };
    const away = dicts.filter((d) => d.source_step_sha256 !== e.sha256);
    if (!away.length) {
      put(Object.assign({ faces: dicts.map((d) => d.face_id) }, base));
      return;
    }
    // On another mesh of the part (an event names one): its twins here, or
    // -- none pairing -- a line naming that mesh.
    const t = twinsOn(e.sha256, away);
    if (t.paired) {
      put(Object.assign({ faces: t.faces, twins: { sha256: away[0].source_step_sha256, map: t.twins } }, base));
    } else {
      elsewhere(Object.assign({ sha256: away[0].source_step_sha256, faces: away }, base));
    }
  });
  // What stands there with no proposal to say it (a binding on that mesh).
  if (unshown.length && e.unshown.meshes.length === 1) {
    elsewhere({ sha256: e.unshown.meshes[0], faces: unshown, why: AA.editWord("standing", {}) });
  }
  e.offers.forEach(put);
  const mates = e.featureId ? treeMates()[e.featureId] : null;
  ((mates && mates.rows) || []).forEach((r) => {
    if (r.sha256 !== e.sha256) return;
    put({ faces: r.faces || [r.faceId], holes: r.faces && r.faces.length > 1 && /holes/.test(r.text) ? holesIn(r.text) : 0,
      text: r.text, why: r.reason, detail: r.detail });
  });
  // Lines that say the same thing for the same reason are one line: the apart
  // pieces of one coaxial bore, each ranked on its own, read as one surface
  // (the gas-spring mount's bushing bores listed five identical lines).
  const merged = [];
  const group = new Map();
  for (const s of out) {
    const k = s.proposal || s.with !== undefined || s.holes > 1 ? null : s.text + "|" + s.why;
    const twin = k ? group.get(k) : null;
    if (!twin) {
      if (k) group.set(k, s);
      merged.push(s);
      continue;
    }
    twin.faces = Array.from(new Set(twin.faces.concat(s.faces))).sort((x, y) => x - y);
    twin.key = twin.faces.join("-");
    const line = { kind: AA.EDIT_LINE_KINDS[0], faces: twin.faces };
    twin.text = words(line);
    twin.title = [twin.text, twin.why, AA.editLineIds(line)].filter(Boolean).join("\n");
  }
  return merged.slice(0, AA.CANDIDATES_LISTED);
}

// A line in words with the solid its faces are on (2026-12-09: the blade's
// layers sit one inside another, and a line has to say which it is). The
// meshes carry no solid names, so a solid is named by its number -- first,
// so the form's rest width never clips it.
function editLineWords(sha256, line, classes) {
  const solids = state.faceSolids[sha256];
  const text = AA.editLineText(line, classes);
  const where = solids && solids.count > 1 ? AA.editSolidWords(line.faces, solids.solids) : "";
  return where ? where + " · " + text : text;
}

// "10 of 10 holes Ø5, …" -> 10: how many holes a pattern row binds.
function holesIn(text) {
  const m = /(\d+) holes/.exec(String(text || ""));
  return m ? parseInt(m[1], 10) : 0;
}

// The set as the tick writes it (AA.twinPlan): each face's geometry key -- or,
// a set every face of which twins a face on another mesh of the part, the
// faces it twins (an event is on one mesh), unless the feature is bound on
// the mesh the page draws, where it stays. {faces, twins}: `twins` are the
// pairs an accept is matched through (AA.planEditCommit).
function editPlan(a) {
  const e = a.edit;
  const faces = AA.editFaces(e.lines);
  const plan = AA.twinPlan(e.sha256, faces, e.twins, editHome(a));
  return { faces: plan.onTwins ? faces.map((f) => heldFaceFields(e.twins.map[f]))
    : faces.map((f) => faceGeometryKey(e.sha256, f)), twins: plan.twins };
}

// The mesh the feature's human bindings stand on, or null (none, or more
// than one).
function editHome(a) {
  const meshes = new Set();
  AA.humanBindings(editRecord(a).standing).forEach((b) => AA.eventFaceDicts(b).forEach((d) => {
    if (d) meshes.add(d.source_step_sha256);
  }));
  return meshes.size === 1 ? Array.from(meshes)[0] : null;
}

// The set is the one the form opened with.
function editUntouched(e) {
  return AA.editFaces(e.lines).join(",") === e.initial.slice().sort((x, y) => x - y).join(",");
}

// The edit as the shell's form reads it (the tree message's `edit`), or null.
function editSnapshot() {
  const a = state.armed;
  if (!a || !a.edit) return null;
  const e = a.edit;
  const VA = window.ViewerApp;
  const classes = state.faceClasses[e.sha256] || null;
  const initial = new Set(e.initial);
  const record = e.key ? VA.featureRecordOf(sessionIdentityProjection(), e.key) : null;
  const faces = AA.editFaces(e.lines);
  const same = faces.length === initial.size && faces.every((f) => initial.has(f));
  let answers = 0;
  try {
    // What the tick would answer, as AA.planEditCommit decides it.
    const corrects = !!record && AA.humanBindings(record.bindings || []).length > 0;
    const plan = editPlan(a);
    answers = AA.tickAnswers(editRecord(a).proposals, plan.faces,
      e.dismissed, same, corrects, same && record && record.restating ? [record.restating] : null, plan.twins).length;
  } catch (_) { answers = 0; }
  // A set that leaves out faces standing elsewhere changes nothing emptied
  // or untouched (AA.planEditCommit's `unshown`).
  const holdsBack = !!e.unshown && (!faces.length || same);
  return {
    topologyId: a.topologyId, edgeId: a.edgeId, direction: a.direction, featureId: e.featureId,
    sha256: e.sha256, part: a.partWords, read: e.read,
    lines: e.lines.map((line) => ({ key: line.faces.join("-"), text: editLineWords(e.sha256, line, classes),
      title: editLineWords(e.sha256, line, classes) + "\n" + AA.editLineIds(line), faces: line.faces.slice(),
      holes: line.holes || 0,
      held: line.faces.every((f) => initial.has(f)) })),
    suggestions: editSuggestions(a),
    // What a tick would do: write the set, answer proposals, record a dismissal.
    changed: holdsBack ? e.dismissed.length > 0 : !same || answers > 0 || e.dismissed.length > 0,
    holds: editRecord(a).standing.length > 0,
    dismissed: e.dismissed.length,
    history: editHistory(record),
    view: viewSnapshot(),
  };
}

// The feature's binding, as the form's disclosure tells it: who bound it,
// when, whether a suggestion was taken, and how many bindings came before.
function editHistory(record) {
  if (!record) return [];
  const W = AA.EDIT_HISTORY_WORDS;
  const line = (b, word) => word.replace("{date}", String(b.created_at || "").slice(0, 10))
    .replace("{who}", AA.actorWords(b.recorded_by)) + (b.ratifies ? W.fromSuggestion : "");
  const out = AA.distinctEvents(record.bindings || []).map((b) => line(b, W.bound));
  const earlier = AA.distinctEvents(record.superseded || []).length;
  if (earlier) out.push(W.earlier.replace("{n}", String(earlier)));
  return out;
}

// edit take <key> | edit drop <key> | edit dismiss <proposal id> | edit click
// <face> | edit ok | edit state -- the form's controls, and what a harness
// reads. Only while an edit is open; `arm off` is the form's X.
async function cmdEdit(what, arg) {
  const a = state.armed;
  if (what === "state") return editSnapshot();
  if (!a || !a.edit) throw new Error("no feature is being edited -- open one from the tree");
  const e = a.edit;
  if (what === "click") {
    const faceId = parseInt(arg, 10);
    if (!isFinite(faceId) || !state.scene.faceRecord(e.sha256, faceId)) throw new Error("the part has no face " + JSON.stringify(arg));
    return armedClick({ sha256: e.sha256, faceId });
  }
  if (what === "take") {
    const s = editSuggestions(a).find((x) => x.key === arg);
    if (!s) throw new Error("no suggestion " + JSON.stringify(arg) + " is listed");
    if (s.elsewhere) return rearmOn(a, s.elsewhere);
    const line = s.with != null ? e.lines.find((l) => l.faces.indexOf(s.with) !== -1) : null;
    // Twins taken stand for the faces they twin: a correction's are the
    // set's own, anything else's join those of the same mesh.
    if (s.twins) {
      const kept = s.replaces || !e.twins || e.twins.sha256 !== s.twins.sha256 ? {} : e.twins.map;
      e.twins = { sha256: s.twins.sha256, map: Object.assign({}, kept, s.twins.map) };
    } else if (s.replaces) {
      e.twins = null;
    }
    if (s.replaces) {
      // A correction taken is the set: what it adds goes in, what it does
      // not name comes out.
      e.lines = AA.editLinesOf(s.faces, (f) => ({ swept: surfaceNow(e.sha256, [f]), pattern: [] }));
    } else if (line) {
      // A pattern's other holes join the hole they were offered with, as one line.
      e.lines = e.lines.filter((l) => l !== line).concat([{ kind: AA.EDIT_LINE_KINDS[1],
        faces: AA.editFaces([line, { faces: s.faces }]), holes: s.holes }]);
    } else {
      e.lines = AA.editAdd(e.lines, s.faces, s.with != null ? s.holes - 1 : s.holes);
    }
    e.offers = e.offers.filter((o) => o.faces.join("-") !== s.faces.join("-"));
    paintEdit();
    return { taken: s.faces, set: AA.editFaces(e.lines) };
  }
  if (what === "drop") {
    const line = e.lines.find((l) => l.faces.join("-") === arg);
    if (!line) throw new Error("the set has no line " + JSON.stringify(arg));
    e.lines = e.lines.filter((l) => l !== line);
    paintEdit();
    return { dropped: line.faces, set: AA.editFaces(e.lines) };
  }
  if (what === "dismiss") {
    if (e.dismissed.indexOf(arg) === -1) e.dismissed.push(arg);
    paintEdit();
    return { dismissed: e.dismissed.slice() };
  }
  if (what === "ok") return editCommitOnce(a);
  throw new Error("edit takes " + AA.EDIT_VERBS.join(", ") + ", got " + JSON.stringify(what));
}

// A line on another mesh of the part, taken: the form re-arms on that mesh
// with the line's faces as the set. The mesh is opened where the assembly
// records it (the camera stays, unless the reader asked for framing) and
// let go with the arm. A tick posted behind the take waits for it (the
// edit's queue).
function rearmOn(a, where) {
  const mesh = AA.resolveMeshIdentifier(state.meshList, where.sha256, state.partMeshAliases);
  if (!mesh) throw new Error("the mesh " + where.sha256.slice(0, 12) + " is not installed");
  const run = (async () => {
    if (state.scene.listOpenParts().indexOf(mesh.sha256) === -1) {
      if (a.framed) await state.scene.loadPart(mesh.sha256);
      else await state.scene.withoutFraming(() => state.scene.loadPart(mesh.sha256));
      a.restore.opened.push(mesh.sha256);
    }
    await ensureFaceClasses(mesh.sha256).catch(() => null);
    if (state.armed !== a) return { action: "stay" };
    let i = a.parts.findIndex((t) => t.sha256 === mesh.sha256);
    if (i === -1) {
      a.parts.push({ partId: a.parts[a.active].partId, sha256: mesh.sha256, mesh });
      i = a.parts.length - 1;
    }
    switchArmedPart(i);
    const e = a.edit;
    // The set is this mesh's own faces now, twinning nothing.
    e.twins = null;
    e.lines = AA.editLinesOf(where.faces, (f) => ({ swept: surfaceNow(e.sha256, [f]), pattern: [] }));
    paintEdit();
    return { taken: where.faces, sha256: mesh.sha256, set: AA.editFaces(e.lines) };
  })();
  a.edit.queue = run.catch(() => null);
  return run;
}

// THE TICK: the set as one event (AA.planEditCommit), with every dismissal
// and every proposal it answers; nothing when nothing changed. The form
// closes either way.
async function editCommit(a) {
  await a.edit.queue;
  const e = a.edit;
  const VA = window.ViewerApp;
  const known = editRecord(a);
  const set = editPlan(a);
  const plan = (seq) => AA.planEditCommit({
    featureKey: e.key, standing: known.standing, proposals: known.proposals,
    dismissed: e.dismissed, faces: set.faces, twins: set.twins, unshown: !!e.unshown, untouched: editUntouched(e),
    fields: { eventId: "annotate-" + Date.now() + "-" + slugify(e.key ? e.key.node : a.edgeId) + "-edit", seq,
      createdAt: nowIso(), recordedBy: AA.humanActor(AA.CONFIG.reviewer) },
  });
  const dry = plan(0);
  if (!dry.length) {
    disarmPick("unchanged");
    return { written: 0, events: [], faces: AA.editFaces(e.lines) };
  }
  const seq = await nextEventSeq(dry.length);
  const events = plan(seq);
  const slug = slugify(e.key ? e.key.node : a.edgeId);
  const toast = AA.EDIT_HISTORY_WORDS.toast.replace("{n}", String(AA.editFaces(e.lines).length));
  for (const event of events) {
    const suffix = event.verdict === "rejected" ? "_rejected" : event.verdict === "retracted" ? "_unbound"
      : event.ratifies ? "_accepted" : "_bound";
    await writeIdentityEvent(AA.eventFilename(event.seq, slug + suffix), event, toast);
  }
  disarmPick("bound");
  // The rail's row for the end says it was just bound, as an answer did.
  const faces = AA.editFaces(e.lines);
  if (state.sweep && faces.length) {
    state.sweep.lastBound = { topologyId: a.topologyId, edgeId: a.edgeId, direction: a.direction,
      faceId: faces[0], by: String(AA.CONFIG.reviewer || ""), at: events[events.length - 1].created_at };
  }
  showToast(toast);
  renderSweepRail();
  if (!state.sweep) await paintProposals();
  postEmbedTree(false);
  return { written: events.length, events: events.map((x) => x.event_id), faces: AA.editFaces(e.lines),
    ratifies: events.filter((x) => x.ratifies).map((x) => x.ratifies),
    rejects: events.filter((x) => x.rejects).map((x) => x.rejects) };
}

// The tick holds the one-write flag, as every write does (oneWriteAtATime).
const editCommitOnce = oneWriteAtATime(editCommit, "edit");

// A brief line over the scene naming what was just written.
function showToast(text) {
  let node = document.getElementById("an-toast");
  if (!node) {
    node = document.createElement("div");
    node.id = "an-toast";
    node.className = "an__toast";
    node.setAttribute("role", "status");
    document.body.appendChild(node);
  }
  node.textContent = text;
  node.title = text;
  node.classList.remove("an__toast--on");
  void node.offsetWidth;
  node.classList.add("an__toast--on");
  clearTimeout(showToast.timer);
  showToast.timer = setTimeout(() => node.classList.remove("an__toast--on"), 3200);
}

// show-body <name> / hide-body <name>: every occurrence a body or a link is
// drawn at, and no other (the body row's checkbox).
function cmdSubjectView(visible, name) {
  const sweep = sweepState();
  if (!subjectKnown(name)) throw new Error("this run has no body or link \"" + name + "\"");
  const list = subjectOccurrences(name);
  setOccurrences(list, visible);
  renderSweepRail();
  return { subject: name, occurrences: list.length, visible };
}

// hover <kind> <name> ... | hover clear -- what a rail row lights in the
// scene (AA.parseHover has the grammar). A viewing aid: it writes nothing,
// tints nothing into a colour buffer, and an empty answer is ordinary (an
// unbound feature, a part not opened).
function cmdHover(what, name, extra, ...more) {
  const target = AA.parseHover(what, name, extra, ...more);
  if (target.kind === "face") return hoverFace(target);
  if (!target.kind) {
    state.washToken++;
    state.scene.washFace(null);
    window.__lastWash = null;
    dropWashAction();
    if (!state.sweep) return null;
  }
  const sweep = sweepState();
  if (!target.kind) {
    state.scene.clearHover();
    window.__lastHover = null;
    return null;
  }
  const topology = sweepTopology();
  const open = new Set(state.scene.listOpenParts());
  const isOpen = (sha) => open.has(sha);
  const identity = mergedIdentityProjection();
  const spec = { occurrences: [], faces: [], joint: null };
  if (target.kind === "body") {
    if (!subjectKnown(target.name)) throw new Error("this run has no body or link \"" + target.name + "\"");
    spec.occurrences = subjectOccurrences(target.name);
  } else if (target.kind === "part") {
    const mesh = resolveMeshOrThrow(target.name);
    const scoped = target.subject ? AA.sweepPartOccurrences(sweep.occurrences, target.subject, mesh.sha256) : null;
    if (isOpen(mesh.sha256)) spec.occurrences = scoped || [{ sha256: mesh.sha256, key: null }];
  } else if (target.kind === "joint") {
    const joint = sweep.tree.joints.find((j) => j.name === target.name);
    if (!joint) throw new Error("this run has no joint \"" + target.name + "\"");
    spec.joint = joint.name;
    if (topology) {
      spec.faces = AA.planHighlightFaces(identity, topology.id, joint.features
        .map((f) => AA.sweepFeatureEdge(topology, f, joint.features)).filter((v) => v.edgeId), isOpen);
    }
  } else if (target.kind === "feature") {
    if (topology) {
      spec.faces = AA.planHighlightFaces(identity, topology.id,
        [{ edgeId: target.name, direction: target.direction }], isOpen);
    }
  } else {
    const row = currentContributorRows().find((r) => r.edge === target.name);
    if (!row) throw new Error("the open study lists no contributor \"" + target.name + "\" here");
    // The faces bound at its edge's two ends; when none is bound, the parts
    // at those ends, at the occurrences the mechanism draws them at.
    spec.faces = AA.planHighlightFaces(identity, topology.id, [{ edgeId: row.edge, direction: null }], isOpen);
    if (!spec.faces.length) spec.occurrences = edgeOccurrences(topology, row.edge).filter((o) => isOpen(o.sha256));
  }
  const shown = state.scene.setHover(spec);
  window.__lastHover = Object.assign({ target }, shown);
  return window.__lastHover;
}

// light <json> | light clear -- the page's one resolver, drawn here
// (AA.parseLight has the shape; hover_and_select_light_the_same_things_on_
// all_four_surfaces_and_nothing_goes_opaque, 2026-11-12). The parts it
// names keep their resting look and glow, their neighbours ghost, the rest
// go faint (applyLooks); the faces it names are overlaid, own harder than
// touching (scene.setLightLayers); its own edges and nodes are the model
// layer's emphasis. Both modes. Writes nothing.
function cmdLight(text) {
  state.light = AA.parseLight(text);
  applyLight();
  return window.__lastLight;
}

// The page's light as layers of shas (AA.planLightLayers) -- what applyLight
// draws, and what the opening loads take first.
function litLayers() {
  const resolve = (id) => {
    const mesh = AA.resolveMeshIdentifier(state.meshList, id, state.partMeshAliases);
    return mesh ? mesh.sha256 : null;
  };
  return AA.planLightLayers(state.light, resolve);
}

function applyLight() {
  const layers = litLayers();
  const drawn = state.scene ? state.scene.setLightLayers(layers) : [];
  applyLooks();
  applyModelStyle();
  window.__lastLight = state.light ? { layers: drawn, action: lightAction() } : null;
}

// hover face <mesh> <face> -- a candidate row's pointer (handoff a_joint_end_
// lists_its_candidate_faces_and_says_why_each_is_there): the pre-selection's
// wash on that face, on every drawn occurrence of its part, and the camera
// where it was. In sweep mode only an open part washes (the mechanism's parts
// are what is open); in bind mode a part not open yet is opened first and the
// camera put back. A later hover or `hover clear` wins over a load still in
// flight. Writes nothing.
async function hoverFace(target) {
  const mesh = resolveMeshOrThrow(target.name);
  const token = ++state.washToken;
  if (!state.sweep && state.scene.listOpenParts().indexOf(mesh.sha256) === -1) {
    const camera = state.scene.cameraState();
    await state.scene.loadPart(mesh.sha256);
    state.scene.setCameraState(camera);
    renderPartsPanel();
    if (token !== state.washToken) return null;
  }
  window.__lastWash = state.scene.washFace({ sha256: mesh.sha256, faceId: target.faceId,
    faceIds: target.faceIds, dropIds: target.dropIds });
  // ...and the face's part is what the scene is about while the pointer
  // rests there, in either mode: at its resting look, the rest faint
  // (applyLooks). The camera stays.
  state.washAction = { about: [mesh.sha256], near: [] };
  applyLooks();
  return window.__lastWash;
}

// The drawn occurrences of an edge's parts: each part's occurrences on the
// bodies and links that carry it, or every occurrence where none does.
function edgeOccurrences(topology, edgeId) {
  const sweep = state.sweep;
  const out = [];
  for (const id of AA.edgePartIds(topology, edgeId)) {
    const mesh = AA.resolveMeshIdentifier(state.meshList, id, state.partMeshAliases);
    if (!mesh) continue;
    const placed = [];
    for (const name of Object.keys(sweep.occurrences)) {
      for (const o of sweep.occurrences[name]) if (o.sha256 === mesh.sha256) placed.push(o);
    }
    for (const o of placed.length ? placed : [{ sha256: mesh.sha256, key: null }]) out.push(o);
  }
  return out;
}

// The open study's contributor rows at the stop nearest the frame, or [].
function currentContributorRows() {
  const sweep = state.sweep;
  const stop = sweep && sweep.study ? AA.kinematicStopAt(sweep.study, sweep.frame) : null;
  return stop ? AA.kinematicContributorRows(sweep.study, stop, sweepTopology(), sweep.studyDecimals) : [];
}

function treeHead(text) {
  const head = document.createElement("p");
  head.className = "an__tree-head";
  head.textContent = text;
  head.title = text;
  return head;
}

// A part a body names that has no installed 3D model: the same place in the
// list, muted, with nothing to toggle.
function missingPartRow(partId) {
  const li = document.createElement("li");
  li.className = "part-row part-row--missing";
  railLook(li, AA.RAIL_ROW_KINDS.part);
  const label = document.createElement("span");
  label.className = "part-row__label";
  label.textContent = AA.measureLabel(partId);
  label.title = AA.measureLabel(partId) + " — no 3D model installed";
  li.appendChild(label);
  return li;
}

// The parts a body or a link carries, as THE parts-panel rows (buildPartRow):
// one implementation of a part row, wherever it is listed.
//
// Inside a body (or a link) a row stands for that subject's occurrence(s) of
// the mesh, not every repeat of it: its checkbox hides only those, and its
// hover lights only those. A part the subject has no occurrence of yet --
// the bodies still resolving, or a part that could not be placed -- keeps the
// whole-mesh row.
function treePartRows(partIds, subject) {
  const list = document.createElement("ul");
  list.className = "parts-panel an__tree-parts";
  const inModel = new Set(currentContext().inModel.map((m) => m.sha256));
  const isolated = (state.isolation && state.isolation.targets) || [];
  for (const partId of partIds) {
    const mesh = AA.resolveMeshIdentifier(state.meshList, partId, state.partMeshAliases);
    if (!mesh) { list.appendChild(missingPartRow(partId)); continue; }
    const scoped = AA.sweepPartOccurrences(state.sweep.occurrences, subject, mesh.sha256);
    list.appendChild(buildPartRow(mesh, inModel.has(mesh.sha256), isolated,
      scoped && scoped.length ? { subject, occurrences: scoped } : null));
  }
  return list;
}

// A joint end's row and, under it, its list: the end's candidate faces --
// an agent's proposal, the contact engine's ranked faces (handoff a_joint_
// end_lists_its_candidate_faces_and_says_why_each_is_there) -- and, last,
// the ONE pick action (endPickAction). Always, in every state (one_selection_
// one_hover_and_leaders_off, 2026-11-10): an end with nothing suggested lists
// the action alone, so the row reads the same way whatever it has. The list
// has no disclosure of its own here any more -- the shell's feature row is
// the disclosure, and this rail is laid out unseen while embedded. The row
// itself is featureRowBase's.
function featureRow(topology, joint, feature) {
  const li = featureRowBase(topology, joint, feature);
  const via = { edgeId: li.dataset.edge || null, direction: li.dataset.direction || null };
  if (!via.edgeId) return li;
  const rows = candidatesWithMates(AA.endCandidates(mergedIdentityProjection(), state.contactSuggestions,
    topology.id, via, state.faceClasses), topology, via);
  const key = candidateKey(topology.id, via.edgeId, via.direction);
  li.appendChild(candidateList(key, [{ edgeId: via.edgeId, direction: via.direction, rows }],
    endPickAction(topology, via), renderSweepRail));
  return li;
}

// The one pick action under a joint end, in one place with one wording
// (AA.CANDIDATE_LIST_WORDS.pickOther), whatever the end's state: it arms the
// pick in place (AA.ARMED_PICK_WORDS) -- the sweep goes to the as-modelled
// pose itself, the scene filters to the end's part, and the face then
// clicked binds. While armed the same row reads Cancel, pressed, and a press
// ends the pick. An edge feature has two ends and no default between them
// (the 2026-10-21 wrong-end rule), so its action is still the jump to bind
// mode, where the end is chosen by name. Until 2026-11-10 the row ALSO wore
// a Pick / Re-pick button at its right, shown on hover, and an end with
// suggestions had both (Jeff: "redundant with the 'pick' hover button").
function endPickAction(topology, via) {
  const words = AA.CANDIDATE_LIST_WORDS;
  if (isArmedRow(topology, via)) {
    return { text: AA.ARMED_PICK_WORDS.cancel, title: AA.ARMED_PICK_WORDS.cancelTitle, pressed: true,
      run: () => railExec(["arm", "off"]) };
  }
  if (via.direction) {
    return { text: words.pickOther, title: words.pickOtherTitle,
      run: () => railExec(["arm", via.edgeId, via.direction]) };
  }
  return { text: words.pickOther, title: AA.SWEEP_RAIL_WORDS.repickTitle,
    run: () => railExec(["goto", topology.id, via.edgeId]) };
}

function featureRowBase(topology, joint, feature) {
  const via = AA.sweepFeatureEdge(topology, feature, joint.features);
  const bindingState = AA.sweepFeatureState(mergedIdentityProjection(),
    state.identityProjection && state.identityProjection.staleness, topology.id, via);
  const li = document.createElement("li");
  // The element rows' own state rule colours it (`.el-row--<state>` is not
  // scoped to `.el-row`), so a feature and an element in one state are one
  // colour from one declaration.
  li.className = "tree-row el-row--" + bindingState;
  li.dataset.feature = feature.id;
  li.dataset.state = bindingState;
  const name = AA.sweepFeatureName(topology, feature);
  // The surface that defines it, in words a reader can check against the
  // model -- `face 110 of 214698-002` -- with the mesh's sha on hover, or
  // `no face bound`. Under the name, muted: it is the row's second fact.
  const faces = AA.boundFaceRows(mergedIdentityProjection(), topology.id, via, state.meshList);
  const faceWords = faces.length ? faces.map((f) => f.text).join(", ") : AA.BOUND_FACE_WORDS.none;
  li.title = name + "\n" + faceWords +
    (faces.length ? "\n" + faces.map((f) => f.sha256.slice(0, 12)).join(", ") : "");
  if (via.edgeId) {
    li.dataset.edge = via.edgeId;
    if (via.direction) li.dataset.direction = via.direction;
  }
  // ONE ROW TEMPLATE (handoff a_face_is_picked_the_way_cad_picks_it): the
  // name, then ONE state line under it, then the actions at the right --
  // whatever the frame, the mode or the row's state. Until 2026-10-29 a
  // refused Pick appended its reason AFTER the button and a link button per
  // end of the edge, named after the interface; in the shell's mirror those
  // long-named buttons took the line and squeezed the row's own name off it,
  // which is the "Pick jumped to the left" Jeff saw. The reason is now the
  // state line, and the links are gone (the reason says what to pick instead).
  const armed = isArmedRow(topology, via);
  const note = via.edgeId ? state.rowNotes[via.edgeId] : null;
  // What the end suggests -- an agent's open proposal, or the contact
  // engine's ranked candidates -- in reader words on the state line, with
  // who and why on the hover (handoff a_rail_row_with_a_proposal_says_so_and_
  // accepts_it_in_place). A bound end suggests nothing.
  const suggestion = AA.endSuggestion(mergedIdentityProjection(), state.contactSuggestions,
    topology.id, via);
  const selected = isSelectedFeature(topology, via);
  const record = via.edgeId ? AA.findBindingRecord(mergedIdentityProjection(),
    AA.topologyEdgeKey(topology.id, via.edgeId)) : null;
  railLook(li, AA.RAIL_ROW_KINDS.end, AA.railMark(bindingState,
    via.direction ? AA.endBindings(record, via.direction) : (record && record.bindings) || [],
    sessionEventIds(), suggestion, AA.endDeclaresFace(topology, via)));
  if (suggestion && suggestion.kind === AA.SUGGESTION_KINDS[0]) {
    const names = via.edgeId ? AA.edgeEndNames(topology, topology.edges.find((e) => e.id === via.edgeId)) : {};
    li.title += "\n" + AA.describeProposals({ proposals: suggestion.proposals }, names)
      .map((r) => AA.proposalHoverText(r)).join("\n");
  }
  const text = document.createElement("span");
  text.className = "tree-row__text";
  const words = document.createElement("span");
  words.className = "tree-row__name";
  words.textContent = name;
  text.appendChild(words);
  const face = document.createElement("span");
  face.className = "tree-row__face" + (note || armed ? " tree-row__note" : "");
  // The end just bound by an armed pick says so, and who and when on hover.
  const lb = state.sweep && state.sweep.lastBound;
  const justBound = !armed && !note && lb && topology && lb.topologyId === topology.id &&
    lb.edgeId === via.edgeId && lb.direction === via.direction;
  const suggestionLine = !armed && !note && !justBound ? AA.suggestionWords(suggestion) : null;
  face.textContent = armed ? state.armed.line
    : (note ? note.text : (justBound ? AA.armedWords("bound", { face: lb.faceId })
      : (suggestionLine || faceWords)));
  if (suggestionLine) face.classList.add("tree-row__face--suggested");
  if (justBound) li.title += "\n" + [lb.by, lb.at].filter(Boolean).join(" · ");
  if (armed && state.armed.flash) face.classList.add("tree-row__note--flash");
  text.appendChild(face);
  li.appendChild(text);
  if (armed) li.classList.add("tree-row--armed");
  if (selected) li.classList.add("selected");
  if (via.edgeId) {
    hoverOn(li, via.direction ? ["hover", "feature", via.edgeId, via.direction]
      : ["hover", "feature", via.edgeId]);
    // Selecting the row lights what it is about: its bound face, or the face
    // its suggestion names (`inspect feature`). A second click lets it go.
    li.onclick = () => {
      railExec(selected ? ["inspect", "clear"]
        : ["inspect", "feature", via.edgeId].concat(via.direction ? [via.direction] : []));
    };
    if (!armed && via.direction && suggestion && suggestion.kind === AA.SUGGESTION_KINDS[0]) {
      // An end with an open proposal: Accept, on the selected row only,
      // binds the suggested face. Picking a different face is the one pick
      // action under the row's list (endPickAction), as on every end; the
      // face then clicked turns the suggestion down and binds (armedClick).
      if (selected) {
        const words = AA.SUGGESTION_ROW_WORDS;
        const accept = document.createElement("button");
        accept.className = "tree-row__repick tree-row__accept";
        accept.textContent = words.accept;
        accept.title = words.acceptTitle;
        accept.onclick = (ev) => {
          ev.stopPropagation();
          railExec(["accept", via.edgeId, via.direction]);
        };
        li.appendChild(accept);
      }
      return li;
    }
    // (The row's own Pick / Re-pick / Cancel button left on 2026-11-10: the
    // one pick action is the last row of the end's list, endPickAction.)
    if (armed && state.armed.parts.length > 1) {
      // The end's other part, one click away; the filter follows.
      const a = state.armed;
      const other = a.parts[(a.active + 1) % a.parts.length];
      const sw = document.createElement("button");
      sw.className = "tree-row__repick tree-row__switch-part";
      sw.textContent = AA.armedWords("switchTo", { part: AA.partRowWords(other.mesh, state.partNames).text });
      sw.title = AA.ARMED_PICK_WORDS.switchTitle;
      sw.onclick = (ev) => {
        ev.stopPropagation();
        railExec(["arm", "part", other.partId]);
      };
      li.appendChild(sw);
    }
    if (armed) {
      // The other-parts toggle names what a press switches TO.
      const others = document.createElement("button");
      others.className = "tree-row__repick tree-row__others";
      const next = AA.ARM_OTHERS_MODES.find((m) => m !== state.armed.others);
      others.textContent = AA.ARMED_PICK_WORDS.others[next];
      others.title = AA.ARMED_PICK_WORDS.othersTitle;
      others.onclick = (ev) => {
        ev.stopPropagation();
        railExec(["arm", "others", next]);
      };
      li.appendChild(others);
    }
  }
  return li;
}

// A row's kind and, for a face-bearing row, its mark (AA.RAIL_ROW_KINDS,
// AA.RAIL_MARKS) -- as classes, read back by the shell's mirror (railRow).
// Not data- attributes: those are the mirror's row KEY, and a key that
// changed with a row's look would be a different row to the shell.
const RAIL_KIND_CLASS = "rail-kind--";
const RAIL_MARK_CLASS = "rail-mark--";
function railLook(node, kind, mark) {
  node.classList.add(RAIL_KIND_CLASS + kind);
  if (mark) node.classList.add(RAIL_MARK_CLASS + mark);
}

function railLookOf(node, prefix) {
  const cls = Array.from(node.classList).find((c) => c.indexOf(prefix) === 0);
  return cls ? cls.slice(prefix.length) : null;
}

// The ids of the events this session wrote: a binding among them is `picked`.
function sessionEventIds() {
  return state.sessionEvents.map((e) => e.event_id);
}

// Is this feature row the one `inspect feature` selected?
function isSelectedFeature(topology, via) {
  const i = state.sweep && state.sweep.inspect;
  return !!(i && topology && via.edgeId && i.kind === AA.INSPECT_TARGETS[4] &&
    i.name === via.edgeId && (i.direction || null) === (via.direction || null));
}

function isArmedRow(topology, via) {
  const a = state.armed;
  return !!(a && topology && a.topologyId === topology.id && a.edgeId === via.edgeId &&
    a.direction === via.direction);
}

// --- a joint end's candidate list (handoff a_joint_end_lists_its_candidate_
// faces_and_says_why_each_is_there) ------------------------------------------
//
// Jeff, 2026-11-03: "each side of each joint [should] have a collapsible
// element that lists out all the suggested surfaces, mouse hover causes the
// surface to hilight in the 3d view and gives a tooltip showing why it is
// suggested ... and then lets you select any item from the list, or 'select
// other'". The rows are AA.endCandidates'; this draws them. Every write goes
// through a verb (`accept`, `take`, `arm`), so a row, the shell's mirror of
// it and a harness are one path.

// Which list, in which mode: a sweep rail's end and the bind rail's element
// are different rows of the same edge.
function candidateKey(topologyId, edgeId, direction) {
  return [state.sweep ? "sweep" : "bind", topologyId, edgeId, direction || ""].join("|");
}

// The ▸ in front of a row with a list. A span with a button's role, not a
// <button>: the row's buttons are its actions at the right (what the shell
// mirrors as the row's controls), and this is the row's disclosure.
function candidateTwisty(key, repaint) {
  const words = AA.CANDIDATE_LIST_WORDS;
  const open = !!state.candidatesOpen[key];
  const node = document.createElement("span");
  node.className = "tree-row__twisty";
  node.setAttribute("role", "button");
  node.tabIndex = 0;
  node.setAttribute("aria-expanded", open ? "true" : "false");
  node.textContent = open ? "▾" : "▸";
  node.title = open ? words.close : words.open;
  const toggle = (ev) => {
    ev.stopPropagation();
    ev.preventDefault();
    state.candidatesOpen[key] = !open;
    repaint();
  };
  node.onclick = toggle;
  node.onkeydown = (ev) => { if (ev.key === "Enter" || ev.key === " ") toggle(ev); };
  return node;
}

// The list: per end, its rows (cut at AA.CANDIDATES_LISTED with a "show all
// n" row past the cut), and the pick action last. `ends` is [{edgeId,
// direction, rows, head?}]; a `head` names the end above its rows (bind
// mode's element row has two). `action` is {text, title, run, pressed?} or
// a function of the end returning one: what that last row says and runs.
// Clicks stay in the list: the row it hangs under selects on a click of its
// own.
function candidateList(key, ends, action, repaint) {
  const words = AA.CANDIDATE_LIST_WORDS;
  const list = document.createElement("ul");
  list.className = "tree-cands";
  list.onclick = (ev) => ev.stopPropagation();
  for (const end of ends) {
    if (end.head) {
      const head = document.createElement("li");
      head.className = "tree-cands__head";
      head.textContent = end.head;
      head.title = end.head;
      list.appendChild(head);
    }
    const listKey = key + "|" + end.direction;
    const all = !!state.candidatesAll[listKey] || end.rows.length <= AA.CANDIDATES_LISTED + 1;
    const shown = all ? end.rows : end.rows.slice(0, AA.CANDIDATES_LISTED);
    const surest = end.rows.find((r) => r.kind === AA.CANDIDATE_ROW_KINDS[0]) || null;
    for (const row of shown) list.appendChild(candidateRow(end, row, row === surest));
    if (!all) {
      const more = candidateAction(words.more.replace("{n}", String(end.rows.length)), "", () => {
        state.candidatesAll[listKey] = true;
        repaint();
      });
      more.classList.add("tree-cand--more");
      list.appendChild(more);
    }
    const act = typeof action === "function" ? action(end) : action;
    const other = candidateAction(act.text, act.title, act.run);
    other.classList.add("tree-cand--other");
    if (act.pressed) other.setAttribute("aria-pressed", "true");
    other.dataset.direction = end.direction;
    list.appendChild(other);
  }
  return list;
}

// One face on the list: "face 3460 · round · r 47.5 mm", the reason under
// it, muted, the evidence (or who proposed it and why) on
// hover, and Take at the right. Resting on it washes the face in the scene.
function candidateRow(end, row, surest) {
  const words = AA.CANDIDATE_LIST_WORDS;
  const li = document.createElement("li");
  li.className = "tree-row tree-cand";
  li.dataset.kind = row.kind;
  li.dataset.face = String(row.faceId);
  railLook(li, AA.RAIL_ROW_KINDS.candidate, AA.candidateMark(row));
  const name = AA.candidateRowWords(row);
  li.title = [name, row.reason, row.detail].filter(Boolean).join("\n");
  const text = document.createElement("span");
  text.className = "tree-row__text";
  const head = document.createElement("span");
  head.className = "tree-row__name";
  head.textContent = name;
  text.appendChild(head);
  const reason = document.createElement("span");
  // Muted: inside a list that is all suggestions the reason is the row's
  // second fact, and its mark (railLook) carries whose suggestion it is.
  reason.className = "tree-row__face";
  // A contact row whose part's place is not known (AA.contactRowPlaced)
  // says so and offers no Take: its face may be the other lug's.
  const unplaced = row.placed === false;
  reason.textContent = [row.reason, row.bound ? words.bound : null, unplaced ? words.unplaced : null]
    .filter(Boolean).join(" · ");
  if (unplaced) li.title += "\n" + words.unplacedTitle;
  text.appendChild(reason);
  li.appendChild(text);
  candidateHover(li, row);
  if (!row.bound && !unplaced) {
    const take = document.createElement("button");
    take.className = "tree-row__repick tree-cand__take";
    take.textContent = words.take;
    take.title = words.takeTitle;
    // The surest proposal is the `accept` verb's own answer; any other face
    // is a pick (AA.planAnswer accepts a proposal that names it).
    take.onclick = (ev) => {
      ev.stopPropagation();
      pressWrite(take, surest ? ["accept", end.edgeId, end.direction]
        : ["take", end.edgeId, end.direction, row.sha256, String(row.faceId)].concat(row.faces
          ? [railTopology().id].concat(row.faces.slice(1).map(String)) : []));
    };
    li.appendChild(take);
  }
  return li;
}

// A list row that does one thing when clicked ("Pick another face…", "show
// all n"): the row template's name line and nothing else.
function candidateAction(text, title, act) {
  const li = document.createElement("li");
  li.className = "tree-row tree-cand";
  railLook(li, AA.RAIL_ROW_KINDS.action);
  li.title = title || text;
  const box = document.createElement("span");
  box.className = "tree-row__text";
  const words = document.createElement("span");
  words.className = "tree-row__name";
  words.textContent = text;
  box.appendChild(words);
  li.appendChild(box);
  li.onclick = (ev) => {
    ev.stopPropagation();
    act();
  };
  return li;
}

// The pointer on a candidate row washes its face, on the pane's own trailing
// debounce (AA.CANDIDATE_HOVER_DEBOUNCE_MS, the shell's pane-hover value): a
// pointer running down the list washes the row it stops on, not each one.
let candidateWashTimer = null;
function candidateHover(node, row) {
  node.addEventListener("mouseenter", () => scheduleCandidateWash(row));
  node.addEventListener("mouseleave", () => scheduleCandidateWash(null));
}

function scheduleCandidateWash(row) {
  if (candidateWashTimer !== null) clearTimeout(candidateWashTimer);
  candidateWashTimer = setTimeout(() => {
    candidateWashTimer = null;
    railExec(row ? ["hover", "face", row.sha256].concat((row.faces || [row.faceId]).map(String))
      : ["hover", "clear"], null);
  }, AA.CANDIDATE_HOVER_DEBOUNCE_MS);
}

// A rebuilt rail drops the rows a pointer could leave, so their wash goes too.
function clearCandidateWash() {
  if (candidateWashTimer !== null) clearTimeout(candidateWashTimer);
  candidateWashTimer = null;
  state.washToken++;
  if (state.scene) state.scene.washFace(null);
  window.__lastWash = null;
  dropWashAction();
}

// The washed face's part stops being the scene's action with its wash.
function dropWashAction() {
  if (!state.washAction) return;
  state.washAction = null;
  applyLooks();
}


function contributorsGroup(topology) {
  const sweep = state.sweep;
  const study = sweep.study;
  const stop = AA.kinematicStopAt(study, sweep.frame);
  sweep.stopId = stop ? stop.id : null;
  const box = document.createElement("section");
  box.className = "an__tree-group";
  box.dataset.group = "contributors";
  if (!stop) return box;
  box.appendChild(treeHead(AA.SWEEP_RAIL_WORDS.contributors + " " +
    AA.kinematicStopWords(stop, study.units)));
  const list = document.createElement("ol");
  list.className = "an__tree-list";
  const selected = sweep.inspect && sweep.inspect.kind === AA.INSPECT_TARGETS[1]
    ? sweep.inspect.name : null;
  for (const row of AA.kinematicContributorRows(study, stop, topology, sweep.studyDecimals)) {
    const li = document.createElement("li");
    li.className = "tree-row tree-row--contributor";
    railLook(li, AA.RAIL_ROW_KINDS.contributor);
    li.dataset.edge = row.edge;
    hoverOn(li, ["hover", "contributor", row.edge]);
    li.title = row.name + (row.magnitude ? " · " + row.magnitude : "");
    // The feature row's template: name, then a state line, then the value
    // at the right. No Pick: a contributor row is the hidden rail's alone (the
    // shell never draws one under a feature), so a jump to bind mode from it
    // was a control no reader could reach (retired 2026-11-12).
    const text = document.createElement("span");
    text.className = "tree-row__text";
    const words = document.createElement("span");
    words.className = "tree-row__name";
    words.textContent = row.name;
    text.appendChild(words);
    const note = state.rowNotes[row.edge];
    if (note) {
      const line = document.createElement("span");
      line.className = "tree-row__face tree-row__note";
      line.textContent = note.text;
      text.appendChild(line);
    }
    li.appendChild(text);
    if (row.magnitude) {
      const value = document.createElement("span");
      value.className = "tree-row__value";
      value.textContent = row.magnitude;
      li.appendChild(value);
    }
    // The badge's {state, text} shape, which every other badge is handed: the
    // gap sentence and the drawing(s) to read.
    const alerts = AA.contributorAlerts(row, topology);
    if (alerts.length) li.appendChild(alertBadge(alerts));
    if (selected === row.edge) li.classList.add("selected");
    li.onclick = () => {
      railExec(selected === row.edge ? ["inspect", "clear"]
        : ["inspect", "contributor", row.edge]);
    };
    list.appendChild(li);
  }
  box.appendChild(list);
  return box;
}

// The whole tree, rebuilt from state. Cheap (a handful of rows), and called
// whenever something it shows changes: entering, the bodies resolving, a
// part's view changing, an inspect, and the frame crossing to another stop.
function renderSweepRail() {
  const sweep = state.sweep;
  if (!sweep) return;
  // The mates follow what the rail reads (memoised: a re-render whose inputs
  // have not moved ranks nothing).
  scheduleMates();
  let root = document.getElementById("sweep-tree");
  if (!root) {
    root = document.createElement("div");
    root.id = "sweep-tree";
    root.className = "an__tree";
    // Above the bind furniture (the scope bar, the element list) and the
    // parts panel's label.
    el.railFilter.insertAdjacentElement("beforebegin", root);
  }
  // The rows are about to be replaced, and a replaced row under a still
  // pointer never fires its mouseleave: the hover goes with the old rows.
  state.scene.clearHover();
  window.__lastHover = null;
  clearCandidateWash();
  // The rebuild keeps the rail where the reader left it: emptied, the rail
  // is shorter than its scroll, and the browser clamps it.
  const scroller = root.closest(".an__rail");
  const scrolled = scroller ? scroller.scrollTop : 0;
  root.innerHTML = "";
  const tree = sweep.tree;
  const topology = sweepTopology();
  root.appendChild(rowKindChips(root));
  const selectedPart = sweep.inspect && sweep.inspect.kind === AA.INSPECT_TARGETS[3]
    ? sweep.inspect : null;

  const bodies = document.createElement("section");
  bodies.className = "an__tree-group";
  bodies.dataset.group = "bodies";
  const subjects = AA.sweepTreeSubjects(tree);
  bodies.appendChild(treeHead(AA.SWEEP_RAIL_WORDS.bodies + " (" + subjects.length + ")"));
  for (const body of subjects) {
    // A part picked in the scene opens the body it was picked on.
    if (selectedPart && selectedPart.subject === body.name) sweep.treeOpen["body:" + body.name] = true;
    const node = treeNode("body:" + body.name, AA.sweepBodyRowWords(body), body.open, null,
      ["hover", "body", body.name]);
    node.dataset.body = body.name;
    railLook(node, AA.RAIL_ROW_KINDS.body);
    subjectCheckbox(node, body.name);
    node.appendChild(treePartRows(body.parts, body.name));
    bodies.appendChild(node);
  }
  root.appendChild(bodies);

  const joints = document.createElement("section");
  joints.className = "an__tree-group";
  joints.dataset.group = "joints";
  joints.appendChild(treeHead(AA.SWEEP_RAIL_WORDS.joints + " (" + tree.joints.length + ")"));
  const selectedJoint = sweep.inspect && sweep.inspect.kind === AA.INSPECT_TARGETS[0]
    ? sweep.inspect.name : null;
  for (const joint of tree.joints) {
    // A face picked in the scene that is bound to one of this joint's
    // features opens the joint, so its feature row is on screen selected.
    const holds = selectedPart && topology && joint.features.some((f) =>
      AA.featureReadMatches(AA.sweepFeatureEdge(topology, f, joint.features), selectedPart.bindings));
    // ...and so does a feature row selected by `inspect feature`.
    const holdsFeature = topology && joint.features.some((f) =>
      isSelectedFeature(topology, AA.sweepFeatureEdge(topology, f, joint.features)));
    if (holdsFeature) sweep.treeOpen["joint:" + joint.name] = true;
    // (A part picked on a link opens the link's body row, under Bodies.)
    if (holds) sweep.treeOpen["joint:" + joint.name] = true;
    // Opening a joint is looking at it: it selects the joint (its bead is
    // drawn emphasised) and closing the selected one lets it go.
    const node = treeNode("joint:" + joint.name, jointRowWords(joint, topology), false, (open) => {
      const isSelected = state.sweep.inspect && state.sweep.inspect.name === joint.name;
      if (open && !isSelected) railExec(["inspect", "joint", joint.name]);
      else if (!open && isSelected) railExec(["inspect", "clear"]);
    }, ["hover", "joint", joint.name]);
    node.dataset.joint = joint.name;
    railLook(node, AA.RAIL_ROW_KINDS.joint);
    if (selectedJoint === joint.name || holds) node.classList.add("selected");
    if (topology && joint.features.length) {
      const list = document.createElement("ul");
      list.className = "an__tree-list";
      for (const feature of AA.sweepJointRowFeatures(topology, joint)) {
        const row = featureRow(topology, joint, feature);
        if (selectedPart && AA.featureReadMatches(AA.sweepFeatureEdge(topology, feature,
          joint.features), selectedPart.bindings)) row.classList.add("selected");
        list.appendChild(row);
      }
      node.appendChild(list);
    }
    // A link's own parts are its body row's, under Bodies: under a joint only
    // its ends and their candidate faces.
    joints.appendChild(node);
  }
  root.appendChild(joints);

  if (sweep.study) root.appendChild(contributorsGroup(topology));
  if (scroller) scroller.scrollTop = scrolled;
  if (selectedPart) {
    const row = root.querySelector('.part-row[data-sha="' + selectedPart.name + '"]' +
      (selectedPart.subject ? '[data-subject="' + CSS.escape(selectedPart.subject) + '"]' : ""));
    if (row) row.classList.add("selected");
  }
  applySceneHover();
}

// A joint row's words: its two ends' part numbers (AA.sweepJointEndParts),
// through the installed meshes' labels where a part has one.
function jointRowWords(joint, topology) {
  const words = AA.sweepJointEndParts(joint, topology, AA.sweepTreeSubjects(state.sweep.tree)).map((id) => {
    if (!id) return null;
    const mesh = AA.resolveMeshIdentifier(state.meshList, id, state.partMeshAliases);
    return (mesh && AA.partNumberOf(mesh.label)) || AA.measureLabel(id);
  });
  return AA.sweepJointRowWords(joint, words);
}

// A body's (or a link's) own checkbox, in its summary line: every occurrence
// it is drawn at, and no other. Disabled until the bodies have resolved and
// there is something to hide.
function subjectCheckbox(node, subject) {
  const list = subjectOccurrences(subject);
  const cb = document.createElement("input");
  cb.type = "checkbox";
  cb.className = "an__tree-check";
  cb.title = AA.SWEEP_RAIL_WORDS.showBody;
  const shown = occurrencesShown(list);
  cb.checked = list.length ? shown.checked : true;
  cb.indeterminate = list.length ? shown.indeterminate : false;
  cb.disabled = !list.length;
  // A click on the box is the box's, never the <details>' toggle.
  cb.onclick = (ev) => { ev.stopPropagation(); };
  cb.onchange = () => { railExec([cb.checked ? "show-body" : "hide-body", subject]); };
  node.querySelector("summary").appendChild(cb);
}

// The type filter: one chip per row kind (AA.SWEEP_ROW_KINDS), pressed =
// listed. A VIEW filter -- what the rail lists, never what the scene draws or
// what the run's context is -- remembered the way the rail's width is.
function rowKindChips(root) {
  const hidden = AA.readHiddenRowKinds(prefStore());
  for (const kind of AA.SWEEP_ROW_KINDS) root.classList.toggle("an__tree--no-" + kind, hidden.indexOf(kind) !== -1);
  const bar = document.createElement("div");
  bar.className = "an__tree-chips";
  bar.setAttribute("role", "group");
  for (const kind of AA.SWEEP_ROW_KINDS) {
    const chip = document.createElement("button");
    chip.className = "an__tree-chip";
    chip.dataset.kind = kind;
    chip.textContent = AA.SWEEP_ROW_KIND_WORDS[kind];
    chip.setAttribute("aria-pressed", hidden.indexOf(kind) === -1 ? "true" : "false");
    chip.onclick = () => {
      AA.writeHiddenRowKinds(prefStore(), AA.toggleRowKind(AA.readHiddenRowKinds(prefStore()), kind));
      renderSweepRail();
    };
    bar.appendChild(chip);
  }
  return bar;
}

// The part the scene's pointer rests on, emphasised in the rail: its row
// inside the subject it is drawn for, and the feature rows its face is bound
// to. Applied to the rows as they are, so a pointer moving over the view
// never rebuilds the tree.
function applySceneHover() {
  const root = document.getElementById("sweep-tree");
  if (!root) return;
  for (const n of root.querySelectorAll(".is-scene-hover")) n.classList.remove("is-scene-hover");
  const hover = state.sweep && state.sweep.sceneHover;
  if (!hover) return;
  const scoped = root.querySelectorAll('.part-row[data-sha="' + hover.sha256 + '"]');
  for (const row of scoped) {
    // An occurrence no body carries is none of the tree's rows.
    if ((row.dataset.subject || null) === hover.subject) row.classList.add("is-scene-hover");
  }
  for (const row of root.querySelectorAll(".tree-row[data-edge]")) {
    const via = { edgeId: row.dataset.edge, direction: row.dataset.direction || null };
    if (row.dataset.feature && AA.featureReadMatches(via, hover.bindings)) row.classList.add("is-scene-hover");
  }
}

// What the scene says the pointer rests on (scene.onPartHover), into the
// rail. Null is off every part.
function sceneHoverPart(pick) {
  const sweep = state.sweep;
  if (!sweep) return;
  const topology = sweepTopology();
  sweep.sceneHover = pick ? {
    sha256: pick.sha256,
    subject: AA.sweepOccurrenceSubject(sweep.bodies, pick.sha256, pick.key),
    bindings: topology ? AA.bindingsOfFace(mergedIdentityProjection(), topology.id,
      pick.sha256, pick.faceId) : [],
  } : null;
  applySceneHover();
}

// inspect joint <name> | inspect contributor <edge> | inspect clear
function cmdInspect(what, name, face, subject) {
  const sweep = sweepState();
  const target = AA.parseInspect(what, name, face, subject);
  // One selection: whatever the rail selects (or lets go), the model layer's
  // own goes (selectInSweep).
  state.model.selected = null;
  // Whatever was selected before, its suggestion goes with it.
  clearSuggestionFocus();
  if (target.kind === AA.INSPECT_TARGETS[3]) return inspectPart(target);
  if (target.kind === AA.INSPECT_TARGETS[4]) return inspectFeature(target);
  if (target.kind === AA.INSPECT_TARGETS[0] &&
      !sweep.tree.joints.some((j) => j.name === target.name)) {
    throw new Error("this run has no joint \"" + target.name + "\"");
  }
  let faces = [];
  if (target.kind === AA.INSPECT_TARGETS[1]) {
    const stop = sweep.study ? AA.kinematicStopAt(sweep.study, sweep.frame) : null;
    const topology = sweepTopology();
    const row = stop && AA.kinematicContributorRows(sweep.study, stop, topology, sweep.studyDecimals)
      .find((r) => r.edge === target.name);
    if (!row) throw new Error("the open study lists no contributor \"" + target.name + "\" here");
    const open = new Set(state.scene.listOpenParts());
    faces = AA.planHighlightFaces(mergedIdentityProjection(), topology.id,
      AA.contributorHighlightReads(topology, row, sweep.tree), (sha) => open.has(sha));
  }
  sweep.inspect = target.kind ? { kind: target.kind, name: target.name, faces } : null;
  state.scene.setSweepEmphasis(target.kind === AA.INSPECT_TARGETS[0] ? target.name : null);
  tintInspected(faces);
  window.__lastInspect = sweep.inspect;
  renderSweepRail();
  applyModelSelection();
  return sweep.inspect;
}

// A selection's faces in the pick tint; with none, the reader's own pick
// keeps its tint, and with no pick nothing is tinted.
function tintInspected(faces) {
  if (faces.length) state.scene.highlightFaces(faces);
  else if (state.currentPick) state.scene.highlightFace(state.currentPick.sha256, state.currentPick.faceId);
  else state.scene.clearHighlight();
}

// inspect feature <edge> [from|to] -- a feature row selected (handoff a_rail_
// row_with_a_proposal_says_so_and_accepts_it_in_place). A bound end is lit in
// the pick tint, like a selected contributor. An end with an agent's open
// proposal has the proposed face drawn SOLID in the suggestion colour on every
// occurrence of its part, the node's hollow marker emphasised, the camera on
// the occurrence the end's body anchors and every other part dimmed; an end
// with only the contact engine's candidates has the top one's face outlined
// dashed, framed the same way. Writes nothing.
function inspectFeature(target) {
  const sweep = state.sweep;
  const topology = sweepTopology();
  if (!topology) throw new Error("this run names no topology, so it has no features to select");
  const edge = (topology.edges || []).find((e) => e.id === target.name);
  if (!edge) throw new Error("unknown edge \"" + target.name + "\" in topology \"" + topology.id + "\"");
  const via = { edgeId: edge.id, direction: target.direction };
  const identity = mergedIdentityProjection();
  const open = new Set(state.scene.listOpenParts());
  const faces = AA.planHighlightFaces(identity, topology.id, [via], (sha) => open.has(sha));
  const suggestion = AA.endSuggestion(identity, state.contactSuggestions, topology.id, via);
  let lit = [];
  if (suggestion && suggestion.kind === AA.SUGGESTION_KINDS[0]) {
    const top = suggestion.proposals[0];
    const key = top.geometry_key || {};
    lit = [{ sha256: key.source_step_sha256, faceId: key.face_id }];
  } else if (suggestion && suggestion.face) {
    lit = [suggestion.face];
  }
  lit = lit.filter((f) => open.has(f.sha256));
  sweep.inspect = { kind: target.kind, name: edge.id, direction: target.direction, faces,
    suggestion: suggestion ? suggestion.kind : null, lit };
  state.scene.setSweepEmphasis(null);
  tintInspected(faces);
  if (lit.length) {
    const node = target.direction ? (target.direction === AA.DIRECTIONS[1] ? edge.to : edge.from) : null;
    const solid = suggestion.kind === AA.SUGGESTION_KINDS[0];
    state.scene.setSuggestionFocus({ faces: lit, solid, node: solid ? node : null });
    focusDim(lit.map((f) => f.sha256), edgeAction(topology, edge, null).about);
    state.scene.frameOccurrences(anchoredOccurrences(lit.map((f) => ({
      sha256: f.sha256, partId: endPartIdOf(topology, edge.id, target.direction, f.sha256) }))));
  }
  window.__lastInspect = sweep.inspect;
  renderSweepRail();
  applyModelSelection();
  return sweep.inspect;
}

// The topology part an end's face is on, out of the parts the end names
// (AA.pickEndPartIds), matched by its installed mesh; null when none is.
function endPartIdOf(topology, edgeId, direction, sha256) {
  if (!direction) return null;
  for (const id of AA.pickEndPartIds(topology, edgeId, direction)) {
    const mesh = AA.resolveMeshIdentifier(state.meshList, id, state.partMeshAliases);
    if (mesh && mesh.sha256 === sha256) return id;
  }
  return null;
}

// A selected suggestion is an action: the lit parts solid, the edge's other
// parts ghost, the rest of the scene faint (lookOf), until
// clearSuggestionFocus puts the scene back at rest.
function focusDim(shas, near) {
  const sweep = state.sweep;
  if (!sweep) return;
  sweep.focus = { about: shas.slice(), near: (near || []).filter((sha) => shas.indexOf(sha) === -1) };
  applyLooks();
}

function undoFocusDim() {
  const sweep = state.sweep;
  if (!sweep || !sweep.focus) return;
  sweep.focus = null;
  applyLooks();
}

// A selected suggestion, taken down: the solid face or outline, the
// emphasised marker and the dimming.
function clearSuggestionFocus() {
  undoFocusDim();
  if (state.scene && state.scene.setSuggestionFocus) state.scene.setSuggestionFocus(null);
}

// accept <edge> <from|to> [<topology>] -- the surest open proposal at that
// end, accepted: one `bound` event naming it (ratifies), recorded as this
// reviewer, superseding the end's one standing binding if it has one. A
// sweep rail row's Accept, and since 2026-11-15 the shell's feature body's
// Take, which names the model as `arm` does; in either mode, through the one
// answer path (writeAnswer).
async function cmdAccept(edgeId, direction, topologyId) {
  const topology = topologyId ? topologyNamed(topologyId) : (state.sweep ? sweepTopology() : state.currentTopology);
  if (!topology) throw new Error("no topology is open, so there is nothing to accept");
  const edge = (topology.edges || []).find((e) => e.id === edgeId);
  if (!edge) throw new Error("unknown edge \"" + edgeId + "\" in topology \"" + topology.id + "\"");
  if (AA.DIRECTIONS.indexOf(direction) === -1) {
    throw new Error("accept <edge> takes an end, " + AA.DIRECTIONS.join(" or ") + ", got " + JSON.stringify(direction));
  }
  const record = AA.findBindingRecord(identityOn(topology), AA.topologyEdgeKey(topology.id, edge.id));
  const proposal = AA.endProposals(record, direction)[0];
  if (!proposal) throw new Error("nothing is suggested at " + (AA.edgeEndNames(topology, edge)[direction] || direction));
  const plan = AA.planAnswer(AA.ANSWER_VERBS[0], { proposal, standing: AA.endBindings(record, direction) });
  const key = proposal.geometry_key;
  const mesh = state.meshList.find((m) => m.sha256 === key.source_step_sha256);
  const toast = AA.armedWords("toast", { end: AA.edgeEndNames(topology, edge)[direction] || direction,
    face: key.face_id, part: mesh ? AA.partRowWords(mesh, state.partNames).text : String(key.source_step_sha256).slice(0, 12) });
  const events = await writeAnswer(plan, edge.id, toast);
  await answeredAtEnd(topology, edge, direction, { sha256: key.source_step_sha256, faceId: key.face_id },
    events, toast);
  return { accepted: proposal.event_id, events: events.map((e) => e.event_id) };
}

// What follows an answer written at one end, from the rail: in sweep mode the
// suggestion's light comes down, the face takes the bound tint, the row says
// "bound · face N" and a toast names the write; in bind mode the proposals
// are repainted (writeIdentityEvent has already redrawn the list and the bar).
async function answeredAtEnd(topology, edge, direction, face, events, toast) {
  if (state.sweep) {
    clearSuggestionFocus();
    state.sweep.lastBound = { topologyId: topology.id, edgeId: edge.id, direction,
      faceId: face.faceId, by: String(AA.CONFIG.reviewer || ""), at: events[events.length - 1].created_at };
    showToast(toast);
    const next = nextEndToPick(topology, edge, direction);
    if (next) {
      // The answered end's list folds and its partner's opens, selected: the
      // second face of a two-end joint is the next pick, in place.
      delete state.candidatesOpen[candidateKey(topology.id, edge.id, direction)];
      state.candidatesOpen[candidateKey(topology.id, edge.id, next)] = true;
      cmdInspect(AA.INSPECT_TARGETS[4], edge.id, next);
    } else if (isSelectedFeature(topology, { edgeId: edge.id, direction })) {
      cmdInspect(AA.INSPECT_TARGETS[4], edge.id, direction);
    } else {
      renderSweepRail();
    }
  } else {
    showToast(toast);
    await paintProposals();
  }
}

// After one end of an edge is answered on the sweep rail: the edge's other
// end when it is a row of the same joint, still has no face, and has faces to
// list -- or null.
function nextEndToPick(topology, edge, direction) {
  const other = AA.otherDirection(direction);
  const joint = state.sweep.tree.joints.find((j) => AA.sweepJointRowFeatures(topology, j).some((f) => {
    const via = AA.sweepFeatureEdge(topology, f, j.features);
    return via.edgeId === edge.id && via.direction === direction;
  }));
  if (!joint) return null;
  const row = joint.features.some((f) => {
    const via = AA.sweepFeatureEdge(topology, f, joint.features);
    return f.kind === "node" && via.edgeId === edge.id && via.direction === other;
  });
  if (!row) return null;
  const record = AA.findBindingRecord(mergedIdentityProjection(), AA.topologyEdgeKey(topology.id, edge.id));
  if (AA.endBindings(record, other).length) return null;
  const via = { edgeId: edge.id, direction: other };
  return AA.endCandidates(mergedIdentityProjection(), state.contactSuggestions, topology.id, via,
    state.faceClasses).length ? other : null;
}

// The record as the end view of `topology` reads it: the open topology's,
// or the one a shell verb names.
function identityOn(topology) {
  return topology === state.currentTopology ? mergedIdentityProjection()
    : AA.identityReadThrough(sessionIdentityProjection(), topology);
}

// take <edge> <from|to> <mesh> <face> [<topology> [<face>...]] -- a candidate row's Take (handoff
// a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there), in either
// mode: that face bound at that end. It is an armed click with the face named
// rather than clicked, planned the same way (AA.planArmedClick, then
// AA.planAnswer's `pick`): a face an open proposal at the end names accepts
// that proposal; any other face turns the end's open proposals down and binds
// this one; the end's one standing binding is superseded; the face already
// bound there writes nothing. An armed pick is ended first. One write path
// (writeAnswer). Faces after the topology (a pattern row's Take, 2026-11-18)
// are bound with the named one, as one event, with no offer first: the row
// already said the whole set.
async function cmdTake(edgeId, direction, meshId, faceText, topologyId, ...moreText) {
  const topology = topologyId ? topologyNamed(topologyId) : (state.sweep ? sweepTopology() : state.currentTopology);
  if (!topology) throw new Error("no topology is open, so there is nothing to take");
  const edge = (topology.edges || []).find((e) => e.id === edgeId);
  if (!edge) throw new Error("unknown edge \"" + edgeId + "\" in topology \"" + topology.id + "\"");
  if (AA.DIRECTIONS.indexOf(direction) === -1) {
    throw new Error("take <edge> takes an end, " + AA.DIRECTIONS.join(" or ") + ", got " + JSON.stringify(direction));
  }
  const mesh = resolveMeshOrThrow(meshId);
  const faceId = parseInt(faceText, 10);
  if (!isFinite(faceId) || String(faceId) !== String(faceText)) {
    throw new Error("take needs <edge> <from|to> <mesh> <face id>, got face " + JSON.stringify(faceText));
  }
  let face = state.scene.faceRecord(mesh.sha256, faceId);
  if (!face) {
    const manifest = await state.storage.readMeshManifest(mesh.sha256);
    face = manifest && manifest.faces ? manifest.faces[faceId] || null : null;
  }
  if (!face) throw new Error("part \"" + meshId + "\" has no face " + faceText);
  const named = moreText.map((t) => {
    const f = parseInt(t, 10);
    if (!isFinite(f) || String(f) !== String(t)) throw new Error("take's faces are whole face ids, got " + JSON.stringify(t));
    return f;
  });
  // A set's faces are keyed off the open part (faceGeometryKey): a candidate
  // taken from the shell's body before anything opened the part opens it.
  if (named.length && state.scene.listOpenParts().indexOf(mesh.sha256) === -1) {
    await state.scene.loadPart(mesh.sha256);
  }
  const record = AA.findBindingRecord(identityOn(topology), AA.topologyEdgeKey(topology.id, edge.id));
  const stackKey = identityWriteKey(topology, edge.id);
  const standing = AA.endBindings(record, direction);
  const pick = { sha256: mesh.sha256, faceId, record: face };
  const plan = AA.planArmedClick(pick, null, standing);
  if (plan.action === AA.ARMED_CLICK_ACTIONS[2]) return { action: plan.action, faceId };
  if (state.armed) disarmPick("taken");
  // A named face takes the faces its surface was split into with it.
  const siblings = await surfaceSiblingsOf(mesh.sha256, faceId);
  const take = async (more) => {
    const geometryKey = AA.geometryKeyOfPick(pick);
    const answer = AA.planAnswer(AA.ANSWER_VERBS[2], {
      pick: { geometryKey, direction, stackKey, featureKey: endFeature(topology, edge.id, direction),
        geometryKeys: [geometryKey].concat(more.map((f) => faceGeometryKey(mesh.sha256, f))) },
      open: AA.endProposals(record, direction),
      standing,
    });
    const toast = AA.armedWords("toast", { end: AA.edgeEndNames(topology, edge)[direction] || direction,
      face: faceId, part: AA.partRowWords(mesh, state.partNames).text });
    const events = await writeAnswer(answer, edge.id, toast);
    await answeredAtEnd(topology, edge, direction, { sha256: mesh.sha256, faceId }, events, toast);
    return { action: plan.action, faceId, faces: [faceId].concat(more), supersedes: answer.supersedes,
      ratifies: answer.accept ? answer.accept.event_id : null,
      rejects: answer.reject.map((p) => p.event_id), events: events.map((e) => e.event_id) };
  };
  if (named.length) {
    const own = new Set([faceId]);
    return take(siblings.swept.concat(named).filter((f) => !own.has(f) && own.add(f)));
  }
  return take(siblings.swept);
}

// THE ONE WRITE PATH FOR AN ANSWER (handoff a_rail_row_with_a_proposal_says_
// so_and_accepts_it_in_place): the events AA.planAnswer's plan comes to, in
// their order -- every rejection, then the one binding -- each to the next
// numbered file. The sweep rail's Accept, an armed pick's click and the bind
// bar's Accept and Reject all come here; none of them builds an event itself.
async function writeAnswer(plan, edgeId, banner) {
  const seq = await nextEventSeq(1 + ((plan && plan.reject) || []).length);
  const events = AA.buildAnswerEvents(plan, {
    eventId: "annotate-" + Date.now() + "-" + slugify(edgeId),
    seq,
    createdAt: nowIso(),
    recordedBy: AA.humanActor(AA.CONFIG.reviewer),
  });
  for (const event of events) {
    const suffix = event.rejects ? "_rejected"
      : (event.ratifies ? "_accepted" : "");
    await writeIdentityEvent(AA.eventFilename(event.seq, slugify(edgeId) + suffix), event, banner);
  }
  return events;
}

// inspect part <mesh> <face> [<subject>] -- a pick in the scene, selected in
// the rail: the part's row inside the subject it was picked on (that body
// opened), and the feature rows the face is bound to (their joint opened).
// The face carries the pick tint while it is selected -- the same tint a
// selected contributor's faces carry, given back by `highlight clear`.
function inspectPart(target) {
  const sweep = state.sweep;
  const mesh = resolveMeshOrThrow(target.name);
  if (!state.scene.faceRecord(mesh.sha256, target.faceId)) {
    throw new Error("part \"" + target.name + "\" has no face " + target.faceId);
  }
  if (target.subject && !subjectKnown(target.subject)) {
    throw new Error("this run has no body or link \"" + target.subject + "\"");
  }
  const topology = sweepTopology();
  const faces = [{ sha256: mesh.sha256, faceId: target.faceId }];
  sweep.inspect = {
    kind: target.kind, name: mesh.sha256, faceId: target.faceId, subject: target.subject,
    bindings: topology ? AA.bindingsOfFace(mergedIdentityProjection(), topology.id,
      mesh.sha256, target.faceId) : [],
    faces,
  };
  state.scene.setSweepEmphasis(null);
  state.scene.highlightFaces(faces);
  window.__lastInspect = sweep.inspect;
  renderSweepRail();
  applyModelSelection();
  return sweep.inspect;
}

// --- the model layer (handoff the_model_is_drawn_in_the_scene) --------------
//
// Every node of the current topology as a dot at its anchor and every edge as
// a line, in both modes: on by default in sweep mode (the `model` layer), off
// by default in bind mode, where it draws the as-modelled pose. Which point
// each anchor is comes out of model_layer.js (AA.modelAnchors); this reads
// what it needs -- the meshes' buffers for the section, a bound face's fitted
// point, which occurrence a run moved -- and hands the answers to the scene.
//
// It WRITES NOTHING. An anchor is a place to draw; it never reaches a
// binding, a stack or a fitted nominal.

function modelOn() {
  return state.sweep ? !!state.sweep.layers.model : !!state.model.bindOn;
}

// The topology body that lists a part, or null.
function modelBodyOfPart(topology, partId) {
  return ((topology && topology.bodies) || []).find((b) => (b.parts || []).indexOf(partId) !== -1) || null;
}

// The subjects (bodies and links) the loaded run poses, by name.
function modelRunSubjects(sweep) {
  if (!sweep) return {};
  const out = {};
  for (const b of sweep.structure.bodies) out[b.name] = b;
  for (const l of sweep.artifact.links || []) out[l.joint] = { name: l.joint, anchor: null };
  return out;
}

// One part's section, cached per (mesh, occurrence, plane axis): the buffers
// are read once, and a 363,681-triangle hub cuts in ~20 ms.
async function modelSection(sha256, placement, key, bias) {
  const id = sha256 + "|" + (key || "") + "|" + bias.normalAxis + "|" + bias.biasAxis +
    bias.biasSign + "|" + bias.stackAxis;
  if (Object.prototype.hasOwnProperty.call(state.model.sections, id)) return state.model.sections[id];
  const manifest = await state.storage.readMeshManifest(sha256);
  let answer = null;
  if (manifest) {
    const [posBuf, idxBuf] = await Promise.all([
      state.storage.readMeshBuffer(sha256, manifest.positions_file),
      state.storage.readMeshBuffer(sha256, manifest.indices_file),
    ]);
    if (posBuf && idxBuf) {
      answer = AA.modelPartSection(new Float32Array(posBuf), new Uint32Array(idxBuf), placement, bias);
    }
  }
  state.model.sections[id] = answer;
  return answer;
}

// What model_layer.js needs to know about one topology part: which subject
// carries the occurrence its anchor is taken at, the occurrence itself, its
// section, the body's frame origin, and -- when there is no geometry -- why.
//
// THE OCCURRENCE: in sweep mode, the one the run's anchoring matched (or, for
// a ground body, its first) -- so the anchor sits on the part the reader sees
// move; otherwise the part's first recorded occurrence, where the assembly
// puts it.
async function modelPartInfo(topology, partId, bias, occurrences, sweep) {
  const body = modelBodyOfPart(topology, partId);
  const subjects = modelRunSubjects(sweep);
  const row = sweep ? (sweep.bodies || []).find((r) => r.part === partId &&
    r.state !== "carried" && r.placements && r.placements.length) : null;
  let subject = row ? row.subject : null;
  if (!subject && body && subjects[body.id]) subject = body.id;
  if (!subject && body && body.rides_with && subjects[body.rides_with]) subject = body.rides_with;
  const origin = (subject && subjects[subject] && subjects[subject].anchor) || [0, 0, 0];
  const mesh = AA.resolveMeshIdentifier(state.meshList, partId, state.partMeshAliases);
  if (!mesh) return { subject, section: null, origin, why: AA.MODEL_ORIGIN_WHY.noMesh };
  let placement = null, key = null;
  if (row) {
    placement = row.placements[0].placement;
    key = row.placements[0].key;
  } else {
    const own = (occurrences.byMesh[mesh.sha256] || [])[0];
    if (own) { placement = own.placement; key = own.key; }
  }
  let section = null;
  try { section = await modelSection(mesh.sha256, placement, key, bias); }
  catch (err) { section = null; }
  return { subject, section, origin, sha256: mesh.sha256, placement, key,
    why: section ? null : AA.MODEL_ORIGIN_WHY.noCut };
}

// {node id: [x, y, z]}: the fitted point of the face a committed binding
// names at that node's end of an edge, in the as-modelled assembly frame. A
// binding with no direction binds an edge, not a node, and anchors nothing.
//
// `list` picks which events of a record count: the standing `bindings` (the
// anchors), or -- for the hollow markers beside them -- the open `proposals`,
// which never move an anchor. One reader, so a proposed point is where the
// node WOULD sit once accepted, by the same fit and the same occurrence.
//
// `features`, when given, is filled with each bound node's round-face feature
// (AA.modelBoundFeature: a bore's axis, a ball's centre) -- what decides which
// ends are one joint. A flat face anchors a point and is no feature.
async function modelBoundPoints(topology, parts, occurrences, list, features) {
  const which = list || "bindings";
  const identity = mergedIdentityProjection();
  const homes = AA.modelNodeHomes(topology);
  const out = {};
  for (const node of topology.nodes || []) {
    for (const edge of topology.edges || []) {
      if (out[node.id]) break;
      const direction = edge.from === node.id ? AA.DIRECTIONS[0]
        : (edge.to === node.id ? AA.DIRECTIONS[1] : null);
      if (!direction) continue;
      const record = AA.findBindingRecord(identity, AA.topologyEdgeKey(topology.id, edge.id));
      const binding = ((record && record[which]) || []).find((b) => b && b.direction === direction &&
        b.geometry_key && b.geometry_key.source_step_sha256);
      if (!binding) continue;
      const sha = binding.geometry_key.source_step_sha256;
      let classes = null;
      try { classes = await ensureFaceClasses(sha); } catch (err) { classes = null; }
      const face = classes && classes[binding.geometry_key.face_id];
      const local = face && (face.centre || face.axisPoint || face.point);
      if (!local) continue;
      const home = parts[homes[node.id].part] || {};
      const placement = home.sha256 === sha ? home.placement
        : (((occurrences.byMesh[sha] || [])[0] || {}).placement || null);
      out[node.id] = AA.applyPlacement(placement || AA.IDENTITY_PLACEMENT, local);
      const feature = features ? AA.modelBoundFeature(face, placement) : null;
      if (feature) features[node.id] = feature;
    }
  }
  return out;
}

// Builds (or takes down) the layer for the current topology and mode. Called
// whenever what it is built from changes: the topology, the mode, the run's
// bodies resolving, a binding written, the layer switched. Superseded builds
// stop at their next await.
async function buildModel() {
  const model = state.model;
  const generation = ++model.generation;
  const topology = state.currentTopology;
  if (!state.scene || !modelOn() || !topology || !(topology.nodes || []).length) {
    model.built = null;
    if (state.scene) state.scene.setModel(null);
    paintModelUnplaced();
    postModelAnchors(true);
    return null;
  }
  const sweep = state.sweep;
  const bias = AA.readAnchorBias(topology);
  await loadOccurrences();
  const occurrences = occurrencesFor(topology);
  if (generation !== model.generation) return null;
  const parts = {};
  for (const part of topology.parts || []) {
    parts[part.id] = await modelPartInfo(topology, part.id, bias, occurrences, sweep);
    if (generation !== model.generation) return null;
  }
  const boundFeatures = {};
  const bound = await modelBoundPoints(topology, parts, occurrences, "bindings", boundFeatures);
  if (generation !== model.generation || state.sweep !== sweep) return null;
  const anchors = AA.modelAnchors({ topology, bias, parts, bound,
    linkEnds: sweep ? AA.modelLinkEnds(sweep.artifact) : {} });
  // A joint is one node (coaxial_ends_share_one_3d_node): the solver's own
  // features win over a binding's, as its joint point wins the anchor.
  const features = Object.assign({}, boundFeatures, sweep ? AA.modelSolverFeatures(sweep.artifact) : {});
  const joints = AA.modelJointGroups(topology, features);
  const graph = AA.modelDrawnGraph(topology, anchors, joints);
  const lines = graph.lines;
  const proposedPoints = await modelBoundPoints(topology, parts, occurrences, "proposals");
  if (generation !== model.generation || state.sweep !== sweep) return null;
  const proposed = AA.modelProposedAnchors(anchors, proposedPoints);
  // `bodies`: whether the run's anchoring had resolved when this was built --
  // before it, a moving part's anchor sits on its first recorded occurrence.
  model.built = { topologyId: topology.id, bias, parts, anchors, lines, proposed, features, joints,
    hidden: graph.hidden, unplaced: graph.unplaced,
    runId: sweep ? sweep.artifact.runId : null, bodies: !!(sweep && sweep.bodies.length) };
  // One dot per drawn node: a joint's in world (its ends may ride different
  // bodies), at its as-modelled point until the first frame places it.
  const jointAt = AA.modelJointWorldPoints(joints, features, anchors, null);
  const nodes = {};
  for (const [id, dot] of Object.entries(graph.dots)) {
    if (dot.members) {
      const first = features[dot.members[0]];
      nodes[id] = { source: first && first.from === "solver" ? AA.MODEL_ANCHOR_SOURCES[0] : AA.MODEL_ANCHOR_SOURCES[1],
        subject: null, point: jointAt[id], exported: true, members: dot.members, world: true };
      continue;
    }
    const a = anchors[id];
    nodes[id] = { source: a.source, subject: a.subject, point: a.point, exported: true };
  }
  state.scene.setModel({ nodes, lines, proposed });
  paintModelUnplaced();
  state.scene.setModelVisible(true);
  applyModelFrame();
  applyModelStyle();
  applyModelSelection();
  if (bias.problem) setBanner(bias.problem, "warn");
  return model.built;
}

// The nodes the layer could not place, counted on the bar's head line: they
// draw no dot and no line, so the count is where a reader learns they exist.
// Every name rides the hover. Nothing when every node is placed, or with the
// layer off.
function modelUnplacedWords() {
  const built = state.model.built;
  const ids = built ? built.unplaced : [];
  if (!ids.length) return null;
  const topology = state.currentTopology;
  const names = ids.map((id) => {
    const node = ((topology && topology.nodes) || []).find((n) => n.id === id);
    return (node && node.name) || AA.measureLabel(id);
  });
  return { text: ids.length + " node" + (ids.length === 1 ? "" : "s") + " not placed",
    title: "no 3D model to place them on: " + names.join("; ") };
}

function paintModelUnplaced() {
  const words = modelUnplacedWords();
  for (const span of el.detail.querySelectorAll(".an__model-unplaced")) {
    span.textContent = words ? words.text : "";
    span.title = words ? words.title : "";
    span.hidden = !words;
  }
  window.__modelUnplaced = words;
}

function modelUnplacedSpan() {
  const span = document.createElement("span");
  span.className = "an__model-unplaced";
  span.hidden = true;
  return span;
}

// The frame's world points and the subjects' poses -- every sweep frame,
// and once at the as-modelled pose in bind mode.
function applyModelFrame() {
  const built = state.model.built;
  if (!built) return null;
  const frame = state.sweep ? state.sweep.frame : null;
  const world = Object.assign(AA.modelWorldPoints(built.anchors, frame),
    AA.modelJointWorldPoints(built.joints, built.features, built.anchors, frame));
  const subjects = {};
  for (const a of Object.values(built.anchors)) {
    const s = a.subject || "";
    if (!(s in subjects)) subjects[s] = AA.modelSubjectPlacement(frame, a.subject);
  }
  state.scene.setModelFrame({ world, subjects });
  return world;
}

// The lit set when the shell has posted none: the study this page is
// showing -- a chain study's own selection in bind mode, the edges an open
// kinematic study's stops name in sweep mode -- and with neither, nothing is
// emphasised. A posted lit set (`model lit`) always wins: the shell's reading
// of the lit set is VA.kinematicLitSet, which also lights the edges a
// contributor borrows its band from, and the shell is the one surface that
// draws both.
function modelDefaultLit() {
  const sweep = state.sweep;
  const edges = [];
  if (sweep && sweep.study) {
    for (const stop of sweep.study.stops || []) {
      for (const row of stop.rows || []) if (row.edge && edges.indexOf(row.edge) === -1) edges.push(row.edge);
    }
  } else if (!sweep && state.currentStudy) {
    for (const id of state.currentStudy.selection || []) edges.push(id);
  }
  if (!edges.length) return null;
  const lit = {};
  for (const id of edges) lit[id] = true;
  return lit;
}

function applyModelStyle() {
  const model = state.model;
  if (!model.built) return null;
  const topology = state.currentTopology;
  const lit = model.lit !== undefined ? model.lit : modelDefaultLit();
  const strengths = {};
  for (const id of Object.keys(model.built.lines)) {
    strengths[id] = AA.modelLineStrength(id, lit, model.unlit);
  }
  model.strengths = strengths;
  // The page's light emphasises its own edges and nodes beside the one
  // `highlight` edge (AA.planLightEmphasis).
  const light = AA.planLightEmphasis(state.light);
  state.scene.setModelStyle({ strengths, nodes: AA.modelLitNodes(topology, lit),
    hideUnlit: model.unlit === AA.MODEL_UNLIT_STYLES[1], emphasis: model.emphasis,
    emphasisEdges: light.edges,
    emphasisNodes: AA.modelEmphasisNodes(topology, model.emphasis).concat(light.nodes) });
  return strengths;
}

// The section a node's anchor was cut from, as the scene draws it.
function modelSectionDrawing(anchor) {
  if (!anchor || anchor.source !== AA.MODEL_ANCHOR_SOURCES[2]) return {};
  const info = state.model.built.parts[anchor.part];
  return {
    plane: { normalAxis: anchor.section.normalAxis, at: anchor.section.at,
      bounds: info.section.bounds },
    region: anchor.section.region.segments,
  };
}

// THE PANE'S ONE SELECTION (the_pane_follows_the_one_selection_both_ways,
// 2026-11-12). In sweep mode a node selected -- `model select node`, which
// the shell posts for its selection, or a click on the node's dot -- IS the
// rail's end row for it (AA.sweepNodeEnd): written to `sweep.inspect`, the
// one field the rail and the model layer both read (modelSelection). Only a
// node no joint row names, or a body, is the model layer's own
// (`model.selected`), and then a feature row the rail held lets go. Until
// 2026-11-12 the two were separate selections the shell drove one by one.
function selectInSweep(select) {
  const sweep = state.sweep;
  const topology = sweepTopology();
  const via = select && select.kind === AA.MODEL_SELECT_KINDS[0] && topology
    ? AA.sweepNodeEnd(topology, sweep.tree.joints, select.id) : null;
  if (via) {
    state.model.selected = null;
    if (isSelectedFeature(topology, via)) applyModelSelection();
    else cmdInspect(AA.INSPECT_TARGETS[4], via.edgeId, via.direction);
    return;
  }
  if (sweep.inspect && sweep.inspect.kind === AA.INSPECT_TARGETS[4]) cmdInspect("clear");
  state.model.selected = select;
  applyModelSelection();
}

// What the model layer shows selected: its own selection, else -- in sweep
// mode -- the node of the rail's selected end row, or the body a pick in the
// scene selected there.
function modelSelection() {
  if (state.model.selected) return state.model.selected;
  const i = state.sweep && state.sweep.inspect;
  if (!i) return null;
  if (i.kind === AA.INSPECT_TARGETS[4]) {
    const node = AA.sweepEndNode(sweepTopology(), i.name, i.direction);
    if (node) return { kind: AA.MODEL_SELECT_KINDS[0], id: node };
  }
  return i.subject ? { kind: AA.MODEL_SELECT_KINDS[1], id: i.subject } : null;
}

// What is selected in the layer (modelSelection): a node or a body. A node
// shows its section plane and region; a body shows its name at its +X
// anchor, with the plane it was cut on.
function applyModelSelection() {
  const model = state.model;
  if (!model.built) return null;
  const anchors = model.built.anchors;
  const sel = modelSelection();
  if (!sel) { state.scene.setModelSelection(null); return null; }
  if (sel.kind === AA.MODEL_SELECT_KINDS[0]) {
    const anchor = anchors[sel.id];
    // A joint's node is its ends' shared feature, not a section: nothing to
    // show for why it is there beyond the node itself.
    const joint = model.built.joints.of[sel.id];
    state.scene.setModelSelection(Object.assign({ node: sel.id, subject: anchor ? anchor.subject : null },
      joint ? {} : modelSectionDrawing(anchor)));
    return sel;
  }
  const topology = state.currentTopology;
  const body = ((topology && topology.bodies) || []).find((b) => b.id === sel.id);
  if (!body) { state.scene.setModelSelection(null); return null; }
  // The body's +X anchor: the first of its parts with a section.
  const partId = (body.parts || []).find((p) => model.built.parts[p] && model.built.parts[p].section);
  const info = partId ? model.built.parts[partId] : null;
  const at = info ? info.section.region.centroid : null;
  const drawing = info ? {
    plane: { normalAxis: model.built.bias.normalAxis, at: info.section.at, bounds: info.section.bounds },
    region: info.section.region.segments,
  } : {};
  state.scene.setModelSelection(Object.assign({ body: body.id, subject: info ? info.subject : null,
    label: at ? { text: body.name || AA.measureLabel(body.id), at } : null }, drawing));
  return sel;
}

// model lit <edge>... | model lit all | model unlit dim|hide |
// model select node <id> | model select body <id> | model select clear |
// model anchors
function cmdModel(...args) {
  const plan = AA.parseModelVerb(args);
  const model = state.model;
  if (plan.action === AA.MODEL_VERB_ACTIONS[3]) {
    // The shell dropped its copy (a reopened pane, a new document): the same
    // bytes again, now, rather than at the next frame whose numbers move.
    model.postedText = null;
    postModelAnchors(false);
    return { posted: model.postedText !== null };
  }
  if (plan.action === AA.MODEL_VERB_ACTIONS[0]) {
    model.lit = plan.lit;
    applyModelStyle();
    return { lit: plan.lit ? Object.keys(plan.lit) : "all" };
  }
  if (plan.action === AA.MODEL_VERB_ACTIONS[1]) {
    model.unlit = plan.unlit;
    applyModelStyle();
    applyPartScope();
    return { unlit: plan.unlit };
  }
  if (plan.action === AA.MODEL_VERB_ACTIONS[4]) {
    // Each part in its body's colour (the shell's DAG ink): resolved to a
    // mesh as `isolate parts` resolves them, and kept by the scene for a
    // part that loads later. A part with no mesh is skipped, not an error.
    const bySha = new Map();
    for (const [id, hex] of Object.entries(plan.tints || {})) {
      const mesh = AA.resolveMeshIdentifier(state.meshList, id, state.partMeshAliases);
      if (mesh && !bySha.has(mesh.sha256)) bySha.set(mesh.sha256, hex);
    }
    state.scene.setPartTints(bySha);
    return { tinted: bySha.size };
  }
  const topology = state.currentTopology;
  if (plan.select) {
    const list = plan.select.kind === AA.MODEL_SELECT_KINDS[0] ? (topology && topology.nodes) : (topology && topology.bodies);
    if (!(list || []).some((x) => x.id === plan.select.id)) {
      throw new Error("this topology has no " + plan.select.kind + " \"" + plan.select.id + "\"");
    }
  }
  if (state.sweep) selectInSweep(plan.select);
  else {
    model.selected = plan.select;
    applyModelSelection();
  }
  const anchor = plan.select && plan.select.kind === AA.MODEL_SELECT_KINDS[0] && model.built
    ? model.built.anchors[plan.select.id] : null;
  const joint = anchor && model.built.joints.groups.find((g) => g.id === model.built.joints.of[plan.select.id]);
  window.__lastModelSelection = plan.select ? Object.assign({}, plan.select,
    anchor ? { source: anchor.source, words: AA.modelAnchorWords(anchor, joint) } : {}) : null;
  return window.__lastModelSelection;
}

// A message for the embedding shell, when there is one; a harness reads the
// last of each type off window.__shellMessages.
function postToShell(message) {
  window.__shellMessages = window.__shellMessages || {};
  window.__shellMessages[message.type] = message;
  if (window.parent === window) return;
  try { window.parent.postMessage(message, window.location.origin); } catch (_) { /* embedder gone */ }
}

// The anchors, out to the shell (embedded) and to a harness (always), once
// per drawn frame whose numbers changed. `cleared` posts the empty message a
// shell needs to take its leaders down when the layer goes.
function postModelAnchors(cleared) {
  const model = state.model;
  let message;
  if (cleared) {
    if (!model.postedText) return;
    message = { type: AA.ANCHORS_MESSAGE, nodes: {}, edges: {} };
  } else {
    if (!model.built) return;
    const screen = state.scene.modelScreenPoints();
    if (!screen) return;
    // Every node is a key: one the layer could not place has no dot, and is null.
    for (const id of Object.keys(model.built.anchors)) if (!(id in screen)) screen[id] = null;
    message = AA.modelAnchorsMessage(model.built.lines, screen, model.strengths);
  }
  const text = JSON.stringify(message);
  if (text === model.postedText) return;
  model.postedText = cleared ? "" : text;
  model.postCount++;
  window.__lastAnchors = message;
  if (window.parent === window) return;
  try { window.parent.postMessage(message, window.location.origin); } catch (_) { /* embedder gone */ }
}

// help [on|off] -- the top bar's collapsible half (deliverable 1). No
// argument toggles, which is what the button does.
function cmdHelp(value) {
  state.helpOpen = value === undefined ? !state.helpOpen : AA.parseOnOff(value);
  renderDetail();
  return state.helpOpen;
}

// The three verbs that change what this app is SHOWING -- a mode and a
// subject -- tell an embedding page so once they complete, whoever ran them
// (the viewer's pane, the run picker, the command box). postEmbedState.
function announced(fn) {
  return async (...args) => {
    const result = await fn(...args);
    postEmbedState();
    return result;
  };
}

const commands = new AA.CommandLayer();
commands.register("open-part", cmdOpenPart);
commands.register("show", cmdShow); // "show" on a part never opened is "open it and show it"
commands.register("hide", cmdHide);
commands.register("show-all", cmdShowAll);
commands.register("hide-all", cmdHideAll);
commands.register("context", cmdContext);
commands.register("isolate", cmdIsolate);
commands.register("scene-view", cmdSceneView);
commands.register("camera", cmdCamera);
commands.register("ghost", cmdGhost);
commands.register("mark-face", cmdMarkFace);
commands.register("select-face", cmdSelectFace);
commands.register("select-topology", cmdSelectTopology);
commands.register("select-study", cmdSelectStudy);
commands.register("select-edge", cmdSelectEdge);
commands.register("goto", announced(cmdGoto));
commands.register("trace", announced(cmdTrace));
commands.register("highlight", cmdHighlight);
commands.register("deselect", cmdDeselect);
commands.register("filter-element", cmdFilterElement);
commands.register("auto-filter", cmdAutoFilter);
commands.register("transparency", cmdTransparency);
commands.register("suggest", cmdSuggest);
commands.register("auto-suggest", cmdAutoSuggest);
commands.register("frame-contact", cmdFrameContact);
commands.register("help", cmdHelp);
// Sweep mode (handoff kinematic_sweep_animation). Every one of them is a
// verb for the same reason the rest are: the controls in the bar, the
// keyboard, the deep link and the command box drive ONE state machine.
commands.register("sweep", announced(cmdSweep));
commands.register("play", cmdPlay);
commands.register("pause", cmdPause);
commands.register("speed", cmdSpeed);
commands.register("seek", cmdSeek);
commands.register("step", cmdStep);
commands.register("loop", cmdLoop);
commands.register("layer", cmdLayer);
commands.register("inspect", cmdInspect);
commands.register("model", cmdModel);
commands.register("hover", cmdHover);
commands.register("light", cmdLight);
commands.register("show-body", (name) => cmdSubjectView(true, name));
commands.register("hide-body", (name) => cmdSubjectView(false, name));
commands.register("arm", cmdArm);
commands.register("accept", oneWriteAtATime(cmdAccept, "accept"));
commands.register("take", oneWriteAtATime(cmdTake, "take"));
commands.register("unbind", oneWriteAtATime(cmdUnbind, "unbind"));
commands.register("keep", oneWriteAtATime(cmdKeep, "keep"));
commands.register("drop-face", oneWriteAtATime(cmdDropFace, "drop-face"));
commands.register("edit", cmdEdit);
commands.register("flip", oneWriteAtATime(cmdFlip, "flip"));
commands.register("bound-faces", cmdBoundFaces);
commands.register("bind-framing", cmdBindFraming);
commands.register("view", cmdView);
AA.exec = (input) => commands.exec(input);

// The last arrival, run again -- what ticking an auto-setup box back on does.
// Goes through the same command list a boot does (AA.planEntryCommands), so
// there is no second reading of "what an arrival means".
async function replayLastEntry() {
  const entry = state.lastEntry;
  if (!entry) return null;
  for (const command of AA.planEntryCommands({
    topology: entry.topologyId, study: entry.studyId,
    edge: entry.edgeId, trace: entry.trace,
  })) {
    await AA.exec(command);
  }
  return entry;
}

function setSceneEmptyState(missingParts, message) {
  if ((!missingParts || !missingParts.length) && !message) {
    el.sceneEmpty.style.display = "none";
    el.sceneEmpty.textContent = "";
    return;
  }
  el.sceneEmpty.style.display = "flex";
  el.sceneEmpty.textContent = message ||
    ("No installed mesh for: " + missingParts.join(", ") +
    " -- tessellate the part first (see data/meshes/README.md), then reload.");
}

// --- topology/study/element navigation (the state these commands mutate) --

// The bindings as the current topology reads them: the projection, this
// session's events folded in, and -- for a model that reuses another's ids
// (`ids_from`) -- that model's records on the edges both have
// (AA.identityReadThrough). Every reader of a binding asks here.
function mergedIdentityProjection() {
  return AA.identityReadThrough(sessionIdentityProjection(), state.currentTopology);
}

// The key an event about `edgeId` is WRITTEN under, opened on `topology` (a
// topology object or id): its own, or -- on an id it shares with the model it
// reuses ids from -- that model's (AA.identityKey). Every write path asks here.
function identityWriteKey(topology, edgeId) {
  const topologies = (state.topologyProjection && state.topologyProjection.topologies) || [];
  const t = typeof topology === "string" ? topologies.find((x) => x.id === topology) || { id: topology } : topology;
  return AA.identityKey(t, edgeId, topologies);
}

// Every edge end of `topologyId` that reads a binding, as the pane's readers
// see it (the end view): [{edge, end, face, feature}]. An inspection hook for
// the browser checks and the hand-run probes, as __embedTree is.
window.__endsBound = function (topologyId) {
  const topologies = (state.topologyProjection && state.topologyProjection.topologies) || [];
  const topology = topologies.find((t) => t.id === topologyId);
  const view = AA.identityReadThrough(sessionIdentityProjection(), topology);
  const out = [];
  ((view && view.stack_keys) || []).forEach((row) => (row.bindings || []).forEach((b) => out.push({
    edge: row.stack_key.edge_id, end: b.direction, face: b.geometry_key && b.geometry_key.face_id,
    feature: b.feature_key ? b.feature_key.part + "@" + b.feature_key.node : null })));
  return out;
};

// What the feature fold needs beside the events: every topology (an old
// edge-end event is read through by its model) and the served log's
// same-surface pairs.
function foldOpts() {
  const topologies = state.topologyProjection && state.topologyProjection.topologies;
  return topologies ? { topologies, sameSurface: state.sameSurface } : null;
}

let foldMemo = { key: null, value: null };
function sessionIdentityProjection() {
  // The log as read, with this session's events -- refolded whole, so a
  // feature's answer to an edge end's proposal, or its correction of an edge
  // end's binding, lands where the fold puts it (VA.addIdentityEvent's
  // `rowOf`). Memoised on what it is folded from.
  if (state.identityEvents && foldOpts()) {
    const key = [state.identityEvents, state.sessionEvents.length, state.sameSurface, state.topologyProjection];
    if (foldMemo.key && foldMemo.key.every((k, i) => k === key[i])) return foldMemo.value;
    const known = new Set(state.identityEvents.map((e) => e.event_id));
    const events = state.identityEvents.concat(state.sessionEvents.filter((e) => !known.has(e.event_id)));
    foldMemo = { key, value: AA.foldEvents(events, foldOpts()) };
    return foldMemo.value;
  }
  if (state.sessionEvents.length === 0) return state.identityProjection;
  const base = state.identityProjection ? JSON.parse(JSON.stringify(state.identityProjection)) : { stack_keys: [] };
  for (const event of state.sessionEvents) {
    if (event.feature_key) {
      placeAtFeatureEnds(base, event);
      continue;
    }
    let row = base.stack_keys.find((r) => AA.stackKeyEquals(r.stack_key, event.stack_key));
    if (!row) {
      row = { stack_key: event.stack_key, state: "owner_not_in_set", bindings: [], owner_not_in_set: [], history: [], superseded: [] };
      base.stack_keys.push(row);
    }
    AA.addEventToRecord(row, event);
  }
  return base;
}

// A transport with no log (the in-memory one: mock mode, the browser tier's
// fixtures) gives the pane a projection and nothing to refold, so a
// feature-keyed event this session wrote is put where the end view would put
// it: on every edge end that reads its feature, one copy per face, stamped
// with that end (VA.endView's own shape). An answer copied to an end that
// does not hold the proposal is a plain binding there -- the fold would read
// it as a repeat otherwise.
function placeAtFeatureEnds(base, event) {
  const VA = window.ViewerApp;
  const want = VA.featureToken(event.feature_key);
  const faces = VA.eventFaces(event);
  for (const topology of (state.topologyProjection && state.topologyProjection.topologies) || []) {
    for (const edge of topology.edges || []) {
      for (const direction of AA.DIRECTIONS) {
        if (VA.featureToken(VA.endFeatureKey(topology, edge.id, direction)) !== want) continue;
        const stackKey = { kind: "topology_edge", topology_id: topology.id, edge_id: edge.id };
        let row = base.stack_keys.find((r) => AA.stackKeyEquals(r.stack_key, stackKey));
        if (!row) {
          row = VA.emptyIdentityRecord(stackKey);
          base.stack_keys.push(row);
        }
        const answered = event.ratifies || event.rejects;
        const holds = !answered || (row.proposals || []).some((p) => p.event_id === answered);
        (faces.length ? faces : [undefined]).forEach((face, i) => {
          const copy = Object.assign({}, event, { stack_key: stackKey, direction });
          if (face) copy.geometry_key = face;
          // The first copy answers the proposal; the rest bind their faces.
          if (!holds || i > 0) { delete copy.ratifies; delete copy.rejects; }
          AA.addEventToRecord(row, copy);
        });
      }
    }
  }
}

// The first topology, until a goto or the shell says otherwise.
function selectFirstTopology() {
  const topologies = state.topologyProjection.topologies;
  if (topologies.length) selectTopology(topologies[0].id);
}

function selectTopology(topologyId) {
  state.currentTopology = state.topologyProjection.topologies.find((t) => t.id === topologyId) || null;
  // A rail scope belongs to ONE topology's id space, so changing topology
  // drops it rather than carrying a filter that can no longer name anything.
  // `goto` sets its own filter AFTER this runs, so a deep link is unaffected.
  clearPanelFilter();
  // A studyless topology has no study: the last topology's must not linger as
  // the scope of this one.
  state.currentStudy = null;
  const studies = (state.currentTopology && state.currentTopology.studies) || [];
  if (studies.length) selectStudy(studies[0].id);
  else { renderElementList(); resetContext(false); }
  state.model.emphasis = null;
  state.model.selected = null;
  reseatOpenParts();
  buildModel().catch((err) => setBanner(err.message, "error"));
}

function selectStudy(studyId) {
  state.currentStudy = (state.currentTopology.studies || []).find((s) => s.id === studyId) || null;
  // Picking a study by hand is a reader saying "show me this study", which is
  // the opposite of a one-element scope -- same reasoning as selectTopology.
  clearPanelFilter();
  renderElementList();
  resetContext(false);
  applyModelStyle();
}

// No study: the rail lists every edge of the topology (renderElementList's
// studyless branch), and the study picker names none.
function wholeTopology() {
  state.currentStudy = null;
  clearPanelFilter();
  renderElementList();
  resetContext(false);
  applyModelStyle();
}

// The scope, dropped, with the bar that announces it -- and NOT the two panels,
// which is why this is a function rather than two lines inside the verb:
// selectTopology/selectStudy call it mid-way through their own render and must
// not repaint the panels twice, while `filter-element` with no argument adds
// those two repaints on top of it.
function clearPanelFilter() {
  state.panelFilter = null;
  renderRailFilter();
}

// Which element ids the rail lists: the filter's, when one is set, and the
// current study's selection otherwise. The filtered list is read from the
// FILTER and not intersected with the study, deliberately -- a flyout can be
// entered from an edge no study in this topology selects, and an intersection
// would answer that with an empty rail.
function listedEdgeIds() {
  if (state.panelFilter) return state.panelFilter.edgeIds;
  return (state.currentStudy && state.currentStudy.selection) || [];
}

function renderElementList() {
  clearCandidateWash();
  el.elementList.innerHTML = "";
  if (!state.currentTopology) return;
  scheduleMates();
  // A studyless topology lists every edge: with no study to scope it, an empty
  // list would leave its interfaces unreachable.
  const listAll = !state.currentStudy && !state.panelFilter;
  const edgeIds = listAll ? state.currentTopology.edges.map((e) => e.id) : listedEdgeIds();
  if (listAll) {
    if (!edgeIds.length) return;
    const head = document.createElement("li");
    head.className = "el-head";
    head.textContent = AA.studylessHead(edgeIds.length);
    head.title = head.textContent;
    el.elementList.appendChild(head);
  }
  const identity = mergedIdentityProjection();
  const staleness = state.identityProjection && state.identityProjection.staleness;
  for (const edgeId of edgeIds) {
    const edge = state.currentTopology.edges.find((e) => e.id === edgeId);
    if (!edge) continue;
    const key = AA.topologyEdgeKey(state.currentTopology.id, edgeId);
    const record = AA.findBindingRecord(identity, key);
    const bindingState = AA.elementBindingState(record, staleness);

    const li = document.createElement("li");
    // The state still colours the ROW -- that signal is per-row, at a glance,
    // and Jeff asked to keep it ("keep the *color* signal on the row"). What
    // came off is the WORDS: the badge used to print the raw state value.
    li.className = "el-row el-row--" + bindingState;
    // The edge's id, which keys the shell's mirror of this row (railKey):
    // the shell cuts a feature's elements out of this list by the edges at
    // its node (one_selection_one_hover_and_leaders_off, 2026-11-10).
    li.dataset.edge = edge.id;
    // The mark the shell's mirror draws: the edge as a whole (an element row
    // is both ends), so no end's suggestion or declared face refines it.
    railLook(li, AA.RAIL_ROW_KINDS.element, AA.railMark(bindingState,
      (record && record.bindings) || [], sessionEventIds(), null, false));
    const rowText = edge.name || edge.id;
    li.title = rowText;
    const rowName = document.createElement("span");
    rowName.className = "el-row__name";
    rowName.textContent = rowText;
    li.appendChild(rowName);
    // An agent's open proposal, as one muted chip; the Accept and Reject that
    // answer it are in the bar, with the face, once the row is selected.
    const chipText = AA.proposalChip(record);
    if (chipText) {
      const chip = document.createElement("span");
      chip.className = "el-row__proposal";
      chip.textContent = chipText;
      chip.title = AA.describeProposals(record, AA.edgeEndNames(state.currentTopology, edge))
        .map((r) => r.end + ": " + AA.proposalHoverText(r)).join("\n");
      li.appendChild(chip);
    }
    const alerts = AA.elementAlerts(bindingState);
    if (alerts.length) li.appendChild(alertBadge(alerts));
    // Each end's candidate list, under one disclosure in front of the row
    // (handoff a_joint_end_lists_its_candidate_faces_and_says_why_each_is_
    // there): the element row is the edge, so its list names the end above
    // each end's faces. "Pick another face…" selects the element -- bind
    // mode's pick is a click in the scene, and the bar asks which end.
    const names = AA.edgeEndNames(state.currentTopology, edge);
    const ends = AA.DIRECTIONS.map((direction) => ({ edgeId, direction, head: names[direction] || direction,
      rows: candidatesWithMates(AA.endCandidates(identity, state.contactSuggestions, state.currentTopology.id,
        { edgeId, direction }, state.faceClasses), state.currentTopology, { edgeId, direction }) }))
      .filter((end) => end.rows.length);
    if (ends.length) {
      const key = candidateKey(state.currentTopology.id, edgeId, null);
      li.insertBefore(candidateTwisty(key, renderElementList), li.firstChild);
      if (state.candidatesOpen[key]) {
        li.appendChild(candidateList(key, ends, { text: AA.CANDIDATE_LIST_WORDS.pickOther,
          title: AA.CANDIDATE_LIST_WORDS.pickOtherBind, run: () => railExec(["select-edge", edgeId]) },
        renderElementList));
      }
    }
    li.onclick = () => {
      try {
        // Clicking the row that is already selected DESELECTS it (deliverable
        // 3's second half): the rail is the only place an element selection can
        // be let go of, and before this there was no path at all.
        const selected = state.selectedEdge && state.selectedEdge.id === edge.id;
        AA.exec(selected ? ["deselect", "element"] : ["select-edge", edge.id]);
      } catch (err) {
        setBanner(err.message, "error");
      }
    };
    if (state.selectedEdge && state.selectedEdge.id === edge.id) li.classList.add("selected");
    el.elementList.appendChild(li);
  }
}

// --- the consolidated alert badge (deliverable 5) --------------------------
//
// ONE warning icon per row however many alerts it carries, with the words on
// hover -- Jeff: "roll all the alert badges into one single alert badge
// (something like a triangle ! icon). Mouse over the icon has a popup that
// lists out the actual alerts."
//
// Positioned by JS into ONE shared position: fixed node rather than rendered
// per row as an absolutely-positioned child. That is not a preference: the rail
// is `overflow-y: auto` (style.css), so a popup inside a row is clipped to the
// rail's 260px and a row near the bottom would open its popup off the bottom of
// the scrollport. apps/viewer reaches the same conclusion for its own hover
// cards, on the same page, for the same reason.
function alertBadge(alerts) {
  const badge = document.createElement("span");
  badge.className = "alertbadge";
  badge.setAttribute("tabindex", "0");
  // A name for the icon, for a reader who cannot see it and for a hover with
  // no pointer at all; the popup below is what a sighted reader gets.
  badge.setAttribute("aria-label", alerts.map((a) => a.text).join(" "));
  // DRAWN, not typed -- one SVG path sized in pixels and coloured by
  // `currentColor`, shared with the viewer (AA.warningIcon delegates to
  // apps/viewer/warning_icon.js). It was `AA.ALERT_ICON` on `textContent`
  // until 2026-09-22; binding_state.js carries why a character could not stay.
  badge.appendChild(AA.warningIcon("alertbadge__mark"));
  const show = (event) => {
    if (event && event.stopPropagation) event.stopPropagation();
    showAlertPop(alerts, badge);
  };
  badge.onmouseenter = show;
  badge.onfocus = show;
  badge.onmouseleave = hideAlertPop;
  badge.onblur = hideAlertPop;
  // The badge sits inside a row whose click selects the element. Clicking the
  // icon must not select: it is a disclosure, not a second way in.
  badge.onclick = show;
  return badge;
}

function showAlertPop(alerts, trigger) {
  if (!el.alertPop) return;
  el.alertPop.innerHTML = "";
  const list = document.createElement("ul");
  for (const alert of alerts) {
    const li = document.createElement("li");
    li.textContent = alert.text;
    list.appendChild(li);
  }
  el.alertPop.appendChild(list);
  el.alertPop.style.display = "block";
  // Below the badge, or above it where there is no room below -- the same
  // below-by-default/flip-when-it-does-not-fit rule apps/viewer's popover
  // placement uses, in the three lines this one needs.
  if (!trigger.getBoundingClientRect) return;
  const box = trigger.getBoundingClientRect();
  const height = el.alertPop.offsetHeight || 0;
  const below = box.bottom + 6;
  el.alertPop.style.left = Math.max(8, box.left) + "px";
  el.alertPop.style.top = (below + height > window.innerHeight - 8
    ? Math.max(8, box.top - height - 6)
    : below) + "px";
}

function hideAlertPop() {
  if (!el.alertPop) return;
  el.alertPop.style.display = "none";
  el.alertPop.innerHTML = "";
}

// --- the rail's scope bar (deliverable 2) ---------------------------------
//
// What the rail is filtered to, in the element's own words, and the one control
// that lifts it. Nothing at all when nothing is filtered: the standing rule is
// that an absent feature shows NOTHING, and a permanently-visible "show all"
// button with nothing hidden is a control that explains a state the reader is
// not in.
function renderRailFilter() {
  if (!el.railFilter) return;
  el.railFilter.innerHTML = "";
  if (!state.panelFilter) {
    el.railFilter.style.display = "none";
    return;
  }
  el.railFilter.style.display = "block";
  const plan = state.panelFilter;
  const edges = (state.currentTopology && state.currentTopology.edges) || [];
  const nodes = (state.currentTopology && state.currentTopology.nodes) || [];
  // A scope plan carries its own name (a study's title is not on the rail to
  // look up); an element plan is named by the topology's own edge/node table.
  const found = edges.find((e) => e.id === plan.target) ||
    nodes.find((n) => n.id === plan.target);
  const note = document.createElement("span");
  note.className = "an__filter-note";
  note.textContent = "Showing only: " +
    (plan.name || (found && (found.name || found.id)) || plan.target);
  el.railFilter.appendChild(note);

  const btn = document.createElement("button");
  btn.className = "an__filter-clear";
  btn.textContent = "Show all";
  btn.title = "list every element in the study and every installed part again";
  btn.onclick = () => {
    try {
      Promise.resolve(AA.exec(["filter-element"])).then(reloadSweepParts)
        .catch((err) => setBanner(err.message, "error"));
    } catch (err) { setBanner(err.message, "error"); }
  };
  el.railFilter.appendChild(btn);

  // A scoped rail whose element names a part with no installed mesh would
  // otherwise show an empty parts panel and no reason for it.
  const gapText = plan.missingParts.length
    ? "No installed 3D part for: " + plan.missingParts.join(", ")
    : (plan.parts.length
      ? null
      : (plan.name
        ? "Nothing in this selection names a part, so there is nothing to show in 3D."
        : "This element names no part, so there is nothing to show in 3D."));
  if (gapText) {
    const gap = document.createElement("div");
    gap.className = "an__filter-gap";
    gap.textContent = gapText;
    el.railFilter.appendChild(gap);
  }
}

function selectEdge(edge) {
  state.selectedEdge = edge;
  renderElementList();
  renderDetail();
  // Not awaited, and deliberately: `select-edge` is what a rail click runs and
  // a click handler has nothing to await into. refreshSuggestions() reports
  // its own failures on the banner for exactly that reason.
  refreshSuggestions();
  paintProposals().catch((err) => setBanner(err.message, "error"));
}

// --- the top bar (deliverable 1) -------------------------------------------
//
// One horizontal band above the canvas, where a 320px column used to stand to
// the right of it (2026-09-21). Since 2026-11-24 (handoff right_click_offers_
// what_the_form_does_and_the_bar_over_the_canvas_only_plays) it holds the
// play controls, the pose and the view, and nothing about binding: a feature
// is edited in its form, which is on screen whenever something is being
// edited, so the bar no longer says what to click, names the element being
// bound, lists its faces, the faces that touch or its proposals, or carries
// the owner-not-in-set form. The lesson's table says where each went.
//
// The node keeps the id `#detail`: the hosted-posture guard (scripts/
// run_viewer_browser_tests.mjs) names it when it checks that a page which has
// said it cannot annotate is not also instructing the reader to.
function renderDetail() {
  if (state.scene) state.scene.setBindLeader(null);
  // Sweep mode's bar is the transport (renderSweepBar).
  if (state.sweep) return renderSweepBar();
  el.detail.innerHTML = "";
  const line = document.createElement("div");
  line.className = "an__detail-line";
  // The play control never goes away (the_model_is_derived_once_and_the_left_
  // column_is_its_tree): in bind mode it is this line, folded to its word or
  // open to its play, which puts the sweep back on -- the one that was
  // playing, else the newest run.
  line.appendChild(buildBindSweepLine());
  line.appendChild(modelUnplacedSpan());
  line.appendChild(disclosure(AA.DISPLAY_WORD, state.helpOpen, () => AA.exec(["help"])));
  el.detail.appendChild(line);
  paintModelUnplaced();
  renderHintPanel();
}

// Bind mode's sweep line: the twisty the sweep bar folds by (the same
// remembered key), the word, and a play that runs the sweep -- back to the
// one a goto left, with its study, else the newest published run -- and
// plays it. Folded, the twisty and the word stay: the control is always
// there to open.
function buildBindSweepLine() {
  const away = sweepBarFolded();
  const row = document.createElement("span");
  row.className = "an__bindsweep";
  const twisty = document.createElement("button");
  twisty.className = "an__sweep-twisty";
  twisty.textContent = away ? "\u25b8" : "\u25be";
  twisty.title = away ? "show the sweep control" : "fold the sweep control away";
  twisty.setAttribute("aria-label", twisty.title);
  twisty.setAttribute("aria-expanded", away ? "false" : "true");
  twisty.onclick = () => { setSweepBarFolded(!away); renderDetail(); };
  row.appendChild(twisty);
  const word = document.createElement("span");
  word.className = "an__bindsweep-word";
  word.textContent = AA.BIND_BAR_WORDS.sweep;
  row.appendChild(word);
  if (!away) {
    const back = state.sweepReturn;
    row.appendChild(sweepButton("\u25b6", back ? AA.BIND_BAR_WORDS.playBack : AA.BIND_BAR_WORDS.play,
      () => resumeSweep(true)));
  }
  return row;
}

// Back into sweep mode from bind mode: the sweep a goto left, with the study
// it was opened from, else the newest run; `play` puts it in motion. The lists
// the goto scoped are unscoped on the way, as the rail's own back control does.
async function resumeSweep(play) {
  const back = state.sweepReturn;
  clearPanelFilter();
  renderElementList();
  renderPartsPanel();
  await AA.exec(back ? ["sweep", back.runId, back.studyId || ""] : ["sweep", "latest"]);
  if (play) await AA.exec(["play"]);
}

// A quiet toggle: no button chrome, subdued until hover/focus, and its state
// carried on `aria-expanded` rather than in its label, so the word does not
// change under the reader's cursor.
function disclosure(label, open, onToggle) {
  const btn = document.createElement("button");
  btn.className = "an__disclose";
  btn.textContent = label;
  btn.setAttribute("aria-expanded", open ? "true" : "false");
  btn.onclick = () => {
    try { onToggle(); }
    catch (err) { setBanner(err.message, "error"); }
  };
  return btn;
}

// The bar's collapsible half: what the surface does, in short lines, and the
// display settings. Jeff's "collapsible 'commands' element that gives general
// help", and the room the follow-on suggestion work (handoff
// annotate_face_suggestions) drops a third group into -- it is a list of
// groups, so adding one is adding one.
function renderHintPanel() {
  if (!el.hintPanel) return;
  el.hintPanel.innerHTML = "";
  if (!state.helpOpen) {
    el.hintPanel.style.display = "none";
    return;
  }
  el.hintPanel.style.display = "flex";

  // The display settings alone: the disclosure that opens them names them,
  // and the lines about how to use the pane are gone (2026-11-24: a page
  // never describes itself).
  const display = document.createElement("div");
  display.className = "an__hint-group";
  if (state.sweep) {
    // What is drawn, as four checkboxes over the one vocabulary the
    // `layer` verb parses -- so the panel cannot offer a layer the verb refuses, or
    // miss one it accepts.
    for (const layer of AA.SWEEP_LAYERS) {
      display.appendChild(settingCheckbox(SWEEP_LAYER_LABELS[layer],
        state.sweep.layers[layer], SWEEP_LAYER_HINTS[layer],
        ((which) => (on) => AA.exec(["layer", which, AA.onOff(on)]))(layer)));
    }
    // ...and the app's own see-through setting, which sweep mode honours too
    // (see applySweepFrame). The same box, the same verb, the same stored
    // preference -- not a second answer to "what do I see".
    display.appendChild(settingCheckbox("See-through parts", state.transparentParts,
      "renders the bodies translucent, so the joints and links show through them",
      (on) => AA.exec(["transparency", AA.onOff(on)])));
    display.appendChild(settingCheckbox(AA.BOUND_FACES_SETTING_LABEL, state.boundFaces,
      AA.BOUND_FACES_SETTING_HINT, (on) => AA.exec(["bound-faces", AA.onOff(on)])));
    display.appendChild(bindFramingCheckbox());
    el.hintPanel.appendChild(display);
    return;
  }
  display.appendChild(settingCheckbox("See-through parts", state.transparentParts,
    "renders bodies translucent, so faces already bound show through",
    (on) => AA.exec(["transparency", AA.onOff(on)])));
  display.appendChild(settingCheckbox(AA.SUGGEST_SETTING_LABEL, state.faceSuggestions,
    AA.SUGGEST_SETTING_HINT,
    (on) => AA.exec(["auto-suggest", AA.onOff(on)])));
  display.appendChild(settingCheckbox(SWEEP_LAYER_LABELS.model, state.model.bindOn,
    SWEEP_LAYER_HINTS.model, (on) => AA.exec(["layer", "model", AA.onOff(on)])));
  display.appendChild(settingCheckbox(AA.BOUND_FACES_SETTING_LABEL, state.boundFaces,
    AA.BOUND_FACES_SETTING_HINT, (on) => AA.exec(["bound-faces", AA.onOff(on)])));
  display.appendChild(bindFramingCheckbox());
  el.hintPanel.appendChild(display);
}

function bindFramingCheckbox() {
  const group = document.createDocumentFragment();
  group.appendChild(settingCheckbox(AA.BIND_FRAMING_SETTING_LABEL, state.bindFraming,
    AA.BIND_FRAMING_SETTING_HINT, (on) => AA.exec(["bind-framing", AA.onOff(on)])));
  group.appendChild(viewDefaultsGroup());
  return group;
}

// "When a feature opens": the DEFAULTS of the view's three controls, as the
// same rows, in the same words and order, as a feature's form draws them for
// that feature alone (AA.viewSettingRows). The one set of view controls over
// the canvas (2026-12-10: Jeff found a second set here that acted on the open
// form; it now sets what every form opens with).
function viewDefaultsGroup() {
  const group = document.createElement("div");
  group.className = "an__setting-group";
  group.setAttribute("data-view-defaults", "");
  // The display group's own heading style (.an__hint-group h4).
  const head = document.createElement("h4");
  head.textContent = AA.VIEW_DEFAULTS_HEADING;
  group.appendChild(head);
  const verbs = {
    snap: (on) => AA.exec(["view", "snap", AA.onOff(on)]),
    others: (mode) => AA.exec(["arm", "others", mode]),
    cut: (on) => AA.exec(["view", "cut", AA.onOff(on)]),
  };
  for (const row of AA.viewSettingRows(viewDefaults(), {})) {
    const control = row.options ? settingSelect(row.label, row.value, row.options, verbs[row.key])
      : settingCheckbox(row.label, row.value, row.title, verbs[row.key]);
    control.setAttribute("data-view-setting", row.key);
    group.appendChild(control);
  }
  return group;
}

// One labelled choice that drives a command, as settingCheckbox does.
function settingSelect(label, value, options, onSet) {
  const row = document.createElement("label");
  row.className = "an__setting";
  row.appendChild(document.createTextNode(label));
  const select = document.createElement("select");
  select.className = "an__setting-select";
  for (const [v, words] of options) {
    const o = document.createElement("option");
    o.value = v;
    o.textContent = words;
    if (v === value) o.selected = true;
    select.appendChild(o);
  }
  select.onchange = async () => {
    try {
      await onSet(select.value);
    } catch (err) {
      setBanner(err.message, "error");
      select.value = value;
    }
  };
  row.appendChild(select);
  return row;
}

// One labelled checkbox that drives a command. `onSet` may throw or reject --
// the box goes back to where it was and the banner says why, the same
// put-it-back-on-failure the parts panel's own checkbox does.
function settingCheckbox(label, checked, title, onSet) {
  const row = document.createElement("label");
  row.className = "an__setting";
  const box = document.createElement("input");
  box.type = "checkbox";
  box.checked = !!checked;
  row.setAttribute("title", title);
  box.onchange = async () => {
    try {
      await onSet(box.checked);
    } catch (err) {
      setBanner(err.message, "error");
      box.checked = !box.checked;
    }
  };
  row.appendChild(box);
  row.appendChild(document.createTextNode(label));
  return row;
}

function nowIso() { return new Date().toISOString().replace(/\.\d+Z$/, "Z"); }

function slugify(text) {
  return String(text).toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
}

// ONE IDENTITY WRITE AT A TIME (handoff a_disagreement_is_settled_by_keep_
// or_let_go). A write reads the part's faces first, which takes seconds on a
// large part, and a second press meanwhile -- a double click on a mirrored
// row's Take, which reaches AA.exec unqueued (railGesture -> railExec) --
// waited on the same reading and resumed with it: both counted the folder
// together and wrote the same bind twice under one seq (Jeff's events 0093
// and 0094, 3 ms apart; reproduced on the pre-fix pane by two `take`s started
// together). Every verb that writes, and an armed click, holds this flag;
// one that arrives while it is held is dropped and says so in its result.
let identityWriteBusy = false;
function oneWriteAtATime(fn, verb) {
  return async (...args) => {
    if (identityWriteBusy) return { action: "busy" };
    identityWriteBusy = true;
    clockStart(verb);
    try {
      return await fn(...args);
    } finally {
      identityWriteBusy = false;
      clockStop();
    }
  };
}

// A PRESS THAT WRITES SAYS SO AT ONCE (handoff a_bind_on_the_pitch_plate_
// writes_in_seconds_and_says_so_while_it_waits). The pane's own write
// controls -- a candidate row's Take, the group offer's Take all and Just
// this one -- read AA.ARMED_PICK_WORDS.writing and are disabled in the click
// itself, before the write starts, until it lands or fails; a failure (or a
// press dropped because another write was running) names itself on the
// control: its word back, `data-pending` "failed", the reason on hover. The
// shell's mirrored copy follows (railControls). The shell's own body
// buttons do the same on its side (VA.FEATURE_BODY_WORDS.writing).
async function pressWrite(button, command) {
  const word = button.dataset.word || button.textContent;
  const title = button.dataset.title !== undefined ? button.dataset.title : button.title;
  button.dataset.word = word;
  button.dataset.title = title;
  button.dataset.writes = "true";
  button.textContent = AA.ARMED_PICK_WORDS.writing;
  button.disabled = true;
  button.dataset.pending = WRITE_PRESS_STATES[0];
  postEmbedTree(false);
  let failure = null;
  try {
    const out = await AA.exec(command);
    if (out && out.action === "busy") failure = AA.ARMED_PICK_WORDS.busy;
  } catch (err) {
    failure = err.message;
    setBanner(err.message, "error");
  }
  if (!button.isConnected) return;
  button.textContent = failure ? AA.ARMED_PICK_WORDS.failed : word;
  button.title = failure ? failure : title;
  button.disabled = false;
  if (failure) button.dataset.pending = WRITE_PRESS_STATES[1];
  else delete button.dataset.pending;
  postEmbedTree(false);
}

// The states a writing control is in, on its `data-pending`: writing, then
// failed or nothing. The shell's are VA.WRITE_PRESS_STATES (paired by
// tests/test_bind_latency_vocabularies.py).
const WRITE_PRESS_STATES = Object.freeze(["writing", "failed"]);

// THE WRITE CLOCK (handoff a_bind_on_the_pitch_plate_writes_in_seconds_and_
// says_so_while_it_waits): each step of the last identity write and how long
// it took, in ms, on `window.__writeSteps` -- {verb, queued, steps: [[step,
// ms]], total}. `queued` is how long the command waited in the exec queue
// behind what the page posted before it. What the probe and the browser
// tier's timing line print; it measures and decides nothing.
let writeClock = null;
let lastQueueWait = null;
function clockStart(verb) {
  writeClock = { verb: verb || "write", queued: lastQueueWait, steps: [], started: performance.now(), total: null };
  lastQueueWait = null;
  window.__writeSteps = writeClock;
}
function clockStop() {
  if (writeClock && writeClock.total === null) writeClock.total = Math.round(performance.now() - writeClock.started);
}
async function timed(step, work) {
  const clock = writeClock;
  const started = performance.now();
  try {
    return await work();
  } finally {
    if (clock) clock.steps.push([step, Math.round(performance.now() - started)]);
  }
}

// The next event's seq: one past the highest in the projection, this
// session's own events and the events the folder holds right now
// (AA.nextEventSeq) -- the folder is listed on every write, because the
// projection is a snapshot and an agent may have proposed since. Re-reads the
// folder's projection first when the served transport has not been granted
// write yet.
//
// `count` seqs are reserved (a write of two events takes seq and seq + 1),
// and none is handed out twice by this page: two writes started before
// either landed both counted the same folder, which is how one bind became
// events 0093 and 0094 with one seq between them (handoff a_disagreement_is_
// settled_by_keep_or_let_go). The reservation is taken synchronously after
// the last await, so it holds however the writes interleave.
let reservedSeq = 0;
async function nextEventSeq(count) {
  beginWrite();
  // Reading over HTTP, the first write asks for the folder HERE -- inside the
  // click that wrote, before a number is counted -- and the projection the
  // count comes from is then re-read from the folder, which the served origin
  // may not publish at all (storage/http.js).
  if (servedTransport && !state.storage.writeGranted()) {
    await timed("grant", () => state.storage.ensureWriter());
    adoptIdentity(await timed("read the log (grant)", () => readIdentity()));
    renderPaneStatus();
  }
  const onDisk = await timed("list seqs", () => state.storage.listFeatureIdentityEventSeqs());
  const seq = Math.max(AA.nextEventSeq(state.identityProjection, state.sessionEvents, onDisk), reservedSeq + 1);
  reservedSeq = seq + Math.max(1, count || 1) - 1;
  return seq;
}

// Write one event and repaint -- the tail every correction write shares.
// `banner` is a string, or a function of the filename actually written (the
// writer bumps the number when the target exists).
async function writeIdentityEvent(filename, event, banner) {
  const written = (await timed("write event", () => state.storage.writeFeatureIdentityEvent(filename, event))) || filename;
  if (writeClock) writeClock.onDisk = Math.round(performance.now() - writeClock.started);
  state.sessionEvents.push(event);
  // Repaint from the session's fold NOW: the served-log rewrite below takes
  // seconds, and a panel still showing the binding this event replaced is a
  // panel whose buttons act on a binding that no longer stands (review
  // round 1: a Flip clicked in that window wrote a log the loader refused).
  await timed("repaint", async () => { renderElementList(); renderDetail(); });
  // ...and the shell is told now, from the same fold: the event is on disk.
  paintBoundMarks();
  postIdentity();
  if (writeClock) writeClock.posted = Math.round(performance.now() - writeClock.started);
  setBanner(typeof banner === "function" ? banner(written) : banner, "ok");
  // The served-log rewrite re-reads the folder and is best-effort (the event
  // is on disk; the next rebuild writes the same bytes), so the verb does not
  // wait for it: an armed click's disarm, a toast and the tree all waited
  // behind it, and the body changed a second or more after the write
  // (handoff a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_
  // it_waits). One rewrite at a time, in write order, so an older log never
  // lands over a newer one.
  const clock = writeClock;
  publishTail = publishTail.then(() => publishIdentity(true, clock)).then(() => {
    buildModel().catch(() => { /* the layer keeps its last anchors */ });
    renderElementList();
    renderDetail();
  }, (err) => console.warn("the served log was not rewritten:", err));
}

// The served-log rewrites queued behind each write (writeIdentityEvent).
let publishTail = Promise.resolve();

// --- the log, read and published (handoff a_binding_shows_the_moment_it_is_
// made_and_is_corrected_where_it_is_shown, deliverable 1) --------------------
//
// The bindings come from the LOG wherever the transport reaches it -- the
// folder's own inbox once granted, the served copy over HTTP with no grant --
// folded in the page (AA.foldEvents); the built projection only where no log
// is reached. It was the projection alone until 2026-11-12, a snapshot from
// the last rebuild, which is why a reload lost every binding made since.
async function readIdentity() {
  const log = typeof state.storage.readFeatureIdentityLog === "function"
    ? await state.storage.readFeatureIdentityLog().catch(() => null) : null;
  if (log && Array.isArray(log.events)) {
    state.installedMeshes = Array.isArray(log.installed_meshes) ? log.installed_meshes : null;
    // The inbox read through a grant carries no `same_surface`; the served
    // copy read before it did, and the pairs are about old events only.
    if (Array.isArray(log.same_surface)) state.sameSurface = log.same_surface;
    state.identityEvents = log.events;
    return AA.foldEvents(log.events, foldOpts());
  }
  state.identityEvents = null;
  return state.storage.readFeatureIdentityProjection();
}

// A freshly read record replaces the page's; the session's own events that it
// already holds are dropped, so none is folded twice.
function adoptIdentity(projection) {
  state.identityProjection = projection;
  const folded = new Set((projection && projection.built_from_events) || []);
  state.sessionEvents = state.sessionEvents.filter((e) => !folded.has(e.event_id));
}

// After a write (`rewrite`), and once the log is first read: the served log is
// rewritten from the folder through the grant, so a reload with no grant shows
// the write; the bound faces are repainted from the record; and the shell is
// sent the merged record, so its tree changes with no reload. Rewriting is
// best-effort -- the event is already on disk, and the next rebuild writes the
// same bytes -- so a failure says so in the console and nothing else.
async function publishIdentity(rewrite, clock) {
  if (rewrite && typeof state.storage.writeServedIdentityLog === "function" &&
      (!servedTransport || state.storage.writeGranted())) {
    const started = performance.now();
    // The write's clock, kept by the write that queued this (its own steps).
    const step = async (name, work) => {
      const t = performance.now();
      try { return await work(); } finally { if (clock) clock.steps.push([name, Math.round(performance.now() - t)]); }
    };
    try {
      const log = await step("read the log", () => state.storage.readFeatureIdentityLog());
      if (log && Array.isArray(log.events)) {
        await step("write the served log", () => state.storage.writeServedIdentityLog(AA.servedLogDoc(log.events,
          log.installed_meshes, Array.isArray(log.same_surface) ? log.same_surface : state.sameSurface,
          log[AA.SERVED_LOG_FILES_FIELD] || null)));
        state.installedMeshes = Array.isArray(log.installed_meshes) ? log.installed_meshes : state.installedMeshes;
        // The log as just read is what the feature fold folds from now.
        state.identityEvents = log.events;
        await step("fold", async () => adoptIdentity(AA.foldEvents(log.events, foldOpts())));
      }
    } catch (err) {
      console.warn("the served log was not rewritten:", err);
    }
    window.__lastServedLogMs = performance.now() - started;
    if (clock) clock.published = Math.round(performance.now() - clock.started);
  }
  paintBoundMarks();
  postIdentity();
}

// A served pane reads the served copy of the log first and looks at a saved
// grant beside it (main()); when the look answers granted, the folder's own
// inbox -- fresher: an agent's proposal lands there with no rebuild --
// replaces it. After the load, and behind any served-log rewrite in flight
// (publishTail), so it never interleaves with a write's own read of the log.
function readIdentityThroughGrant() {
  return execQueue.runAfterLoad(() => {
    publishTail = publishTail.then(async () => {
      if (!state.storage.writeGranted()) return;
      adoptIdentity(await readIdentity());
      await readViews();
      renderElementList();
      renderDetail();
      await publishIdentity(false);
    }).catch((err) => console.warn("the folder's log was not read:", err));
    return publishTail;
  });
}

// The merged record, to the shell. `eventIds`: every event the record folds,
// so the shell can refuse a record that knows less than its own (a pane on
// other data never wins), and skips one that knows no more.
function postIdentity() {
  const base = (state.identityProjection && state.identityProjection.built_from_events) || [];
  postToShell({ type: AA.IDENTITY_MESSAGE, projection: sessionIdentityProjection(),
    installedMeshes: state.installedMeshes,
    eventIds: base.concat(state.sessionEvents.map((e) => e.event_id)) });
}

// --- bound faces, from the record (deliverable 5) ---------------------------
//
// Every standing binding of a part the scene has open is marked green, from
// the merged record -- this session's bindings and every earlier one's --
// and repainted on every refresh: a part loading, a write, the box. Until
// 2026-11-12 only an accept in this session marked a face and nothing ever
// took a mark down, so today's binds piled up green and last week's were
// never marked at all.
let boundMarksTimer = null;
function paintBoundMarks() {
  if (!state.scene) return;
  state.scene.clearMarks("bound");
  if (!state.boundFaces) return;
  const open = new Set(state.scene.listOpenParts());
  for (const f of AA.planBoundMarks(sessionIdentityProjection(), (sha) => open.has(sha))) {
    state.scene.markFace(f.sha256, f.faceId, "bound");
  }
}
function scheduleBoundMarks() {
  if (boundMarksTimer !== null) return;
  boundMarksTimer = setTimeout(() => { boundMarksTimer = null; paintBoundMarks(); }, 0);
}

// bind-framing [on|off] -- whether a feature's form frames its part; no
// argument toggles. Read when a form opens, so an open one keeps its camera.
function cmdBindFraming(value) {
  state.bindFraming = value === undefined ? !state.bindFraming : AA.parseOnOff(value);
  AA.writeStoredBindFraming(prefStore(), state.bindFraming);
  renderHintPanel();
  return state.bindFraming;
}

// bound-faces [on|off] -- show or hide the bound marks; no argument toggles.
function cmdBoundFaces(value) {
  state.boundFaces = value === undefined ? !state.boundFaces : AA.parseOnOff(value);
  AA.writeStoredBoundFaces(prefStore(), state.boundFaces);
  paintBoundMarks();
  renderHintPanel();
  return state.boundFaces;
}

// The selected element's open proposals, drawn on the parts as dashed
// outlines in the suggestion colour -- apart from a binding's solid green and
// never in the colour buffer a pick uses. Every UI path that changes the
// element or the record calls this; it loads a proposal's part when it is not
// open yet, the way `suggest` does.
async function paintProposals() {
  if (!state.scene || !state.scene.setProposalOutlines) return [];
  const edge = state.selectedEdge;
  if (!edge || !state.currentTopology || state.sweep) {
    state.scene.setProposalOutlines([]);
    return [];
  }
  const record = AA.findBindingRecord(mergedIdentityProjection(),
    AA.topologyEdgeKey(state.currentTopology.id, edge.id));
  const rows = AA.describeProposals(record, AA.edgeEndNames(state.currentTopology, edge));
  try {
    for (const row of rows) {
      if (state.scene.listOpenParts().indexOf(row.sha256) === -1) await state.scene.loadPart(row.sha256);
      state.scene.setVisible(row.sha256, true);
    }
  } catch (err) {
    setBanner("A proposed face's part could not be opened: " + err.message, "error");
  }
  state.scene.setProposalOutlines(rows.map((r) => ({
    sha256: r.sha256, faceId: r.face, text: AA.proposalHoverText(r) })));
  renderPartsPanel();
  return rows;
}

// --- the parts panel (deliverable 2): every installed mesh, show/hide/isolate,
// all backed by the command layer -- this function never mutates scene state
// itself, only reads it (scene.listOpenParts()/isVisible()) to paint the
// current checkbox states.

// Which installed meshes the panel lists. Unfiltered it is every one of them,
// which is what it has always been -- and was the gap Jeff hit: `cmdTrace` and
// `cmdGoto` already scoped the ELEMENT list to a study, and this panel was
// scoped by nothing at all, so entering the flyout from one element still
// listed every mesh in the repo beside it.
function listedMeshes() {
  if (!state.panelFilter) return state.meshList;
  const wanted = {};
  state.panelFilter.parts.forEach((p) => { if (p.sha256) wanted[p.sha256] = true; });
  return state.meshList.filter((m) => wanted[m.sha256]);
}

// One list, two kinds of control. Rows are grouped by CONTEXT -- "In this
// model", then "Other parts" folded away -- and each row's checkbox is the
// VIEW (drawn or not). The header checkbox over the first group is the view
// for all of it at once. Isolate is the view too, and a toggle.
function renderPartsPanel() {
  el.partsPanel.innerHTML = "";
  const { inModel, other } = currentContext();
  const isolated = (state.isolation && state.isolation.targets) || [];

  if (inModel.length) {
    const head = document.createElement("li");
    head.className = "part-row part-row--head";
    const title = document.createElement("span");
    title.className = "part-row__label";
    title.textContent = AA.PARTS_COPY.inModel;
    title.title = AA.PARTS_COPY.inModel;
    head.appendChild(title);
    const all = document.createElement("input");
    all.type = "checkbox";
    all.title = AA.PARTS_COPY.showAll;
    const header = AA.planShowAllHeader(inModel.map((m) => state.scene.isVisible(m.sha256)));
    all.checked = header.checked;
    all.indeterminate = header.indeterminate;
    all.onchange = async () => {
      try {
        await AA.exec([all.checked ? "show-all" : "hide-all"]);
      } catch (err) {
        setBanner(err.message, "error");
        renderPartsPanel();
      }
    };
    head.appendChild(all);
    el.partsPanel.appendChild(head);
  }
  for (const mesh of inModel) el.partsPanel.appendChild(buildPartRow(mesh, true, isolated));

  if (other.length) {
    const li = document.createElement("li");
    const box = document.createElement("details");
    box.className = "parts-other";
    // The fold's own state survives a repaint -- every checkbox repaints it.
    box.open = state.otherPartsOpen;
    box.ontoggle = () => { state.otherPartsOpen = box.open; };
    const sum = document.createElement("summary");
    sum.textContent = AA.PARTS_COPY.other + " (" + other.length + ")";
    box.appendChild(sum);
    const list = document.createElement("ul");
    list.className = "parts-panel";
    for (const mesh of other) list.appendChild(buildPartRow(mesh, false, isolated));
    box.appendChild(list);
    li.appendChild(box);
    el.partsPanel.appendChild(li);
  }
  // The sweep rail lists the same part rows under its bodies; they show the
  // same view, so they repaint with it.
  if (state.sweep) renderSweepRail();
}

// `scope` ({subject, occurrences}) makes it a sweep-rail row inside a body:
// its checkbox and its hover reach that body's occurrences only. Without it,
// the row is the mesh -- every occurrence -- and says how many when that is
// more than one.
function buildPartRow(mesh, inModel, isolated, scope) {
  const li = document.createElement("li");
  li.className = "part-row";
  railLook(li, AA.RAIL_ROW_KINDS.part);
  if (state.sweep) {
    li.dataset.sha = mesh.sha256;
    if (scope) li.dataset.subject = scope.subject;
    hoverOn(li, scope ? ["hover", "part", mesh.sha256, scope.subject] : ["hover", "part", mesh.sha256]);
  }

  const label = document.createElement("span");
  label.className = "part-row__label";
  // `<number> <name>`; the full line and the internal id are on the hover
  // (the label is clipped to the rail's width, and the rail is resizable but
  // not infinitely so).
  const words = AA.partRowWords(mesh, state.partNames);
  label.textContent = words.text;
  label.title = words.title;
  li.appendChild(label);
  const drawn = state.scene.drawnOccurrenceKeys(mesh.sha256).length;
  if (!scope && drawn > 1) {
    const count = document.createElement("span");
    count.className = "part-row__count";
    count.textContent = AA.PARTS_COPY.occurrences.replace("{n}", String(drawn));
    count.title = AA.PARTS_COPY.occurrencesTitle.replace("{n}", String(drawn));
    li.appendChild(count);
  }

  const cb = document.createElement("input");
  cb.type = "checkbox";
  cb.title = "show/hide in the 3D view";
  if (scope) {
    const shown = occurrencesShown(scope.occurrences);
    cb.checked = shown.checked;
    cb.indeterminate = shown.indeterminate;
  } else {
    cb.checked = state.scene.isVisible(mesh.sha256);
  }
  cb.onchange = async () => {
    try {
      await AA.exec([cb.checked ? "show" : "hide", mesh.sha256].concat(scope ? [scope.subject] : []));
    } catch (err) {
      setBanner(err.message, "error");
      cb.checked = !cb.checked;
    }
  };
  li.appendChild(cb);

  const on = isolated.indexOf(mesh.sha256) !== -1;
  const isoBtn = document.createElement("button");
  isoBtn.textContent = AA.PARTS_COPY.isolate;
  isoBtn.title = on ? "show the other parts again" : "show only this part";
  isoBtn.setAttribute("aria-pressed", on ? "true" : "false");
  if (on) isoBtn.classList.add("is-pressed");
  isoBtn.onclick = async () => {
    try {
      const next = AA.planIsolateToggle(isolated, mesh.sha256);
      const verb = state.isolation && state.isolation.ghost ? "ghost" : "isolate";
      await AA.exec(next.length ? [verb, ...next] : [verb, AA.ON_OFF[1]]);
    } catch (err) {
      setBanner(err.message, "error");
    }
  };
  li.appendChild(isoBtn);

  const member = document.createElement("button");
  member.className = "part-row__member";
  member.textContent = inModel ? AA.PARTS_COPY.remove : AA.PARTS_COPY.add;
  member.onclick = () => {
    try {
      AA.exec(["context", inModel ? "remove" : "add", mesh.sha256]);
    } catch (err) {
      setBanner(err.message, "error");
    }
  };
  li.appendChild(member);

  // Where the part is drawn, when it is not simply where the assembly puts
  // it -- muted, under the row, and absent for every part that needs none.
  const note = positionNote(mesh.sha256);
  if (note) {
    const says = document.createElement("span");
    says.className = "part-row__note";
    says.textContent = note;
    li.appendChild(says);
  }
  return li;
}

// --- deep link (deliverable 3) ---------------------------------------------
//
// Whether there is a pending link is decided once, from the URL, at module
// load -- the params never change during a session.
const wantTopology = params.get("topology");
const wantStudy = params.get("study");
const wantEdge = params.get("edge");
const wantIsolate = params.get("isolate");
// ?trace=1&topology=<id>&study=<id> boots the per-study 3D trace (the `trace`
// verb) instead of the goto/isolate pair -- the flyout's own boot shape.
const wantTrace = params.get("trace") === "1";
// ?sweep=<run-id|latest>&t=<driver value> -- sweep mode's own entry, through
// the same AA.planEntryCommands list every other one takes.
const wantSweep = params.get("sweep");
const wantSweepAt = params.get("t");
// ...&kinematic=<study> -- the kinematic study the run is opened from, whose
// contributors the sweep rail lists (handoff the_sweep_rail_shows_the_mechanism).
const wantKinematic = params.get("kinematic");

function hasPendingDeepLink() {
  return !!(wantTopology || wantIsolate || wantSweep);
}

// FSA cannot pre-grant a folder from a URL (the handoff's own constraint) --
// a deep link's boot commands only run AFTER the user clicks Connect, inside
// loadAll() below, same as this app's params handling always has. Said in
// plain words on the pre-connect banner so a linked click doesn't look like
// it silently did nothing.
function pendingDeepLinkNote() {
  return hasPendingDeepLink()
    ? " A linked element is queued -- it opens once you connect."
    : "";
}

// The params, as the ordered command list. The branching used to live here;
// it is AA.planEntryCommands now (commands.js), where a tier with no DOM can
// read it -- this function is the two lines that RUN the list and the one
// that reports a failure.
//
// `trace=1` no longer needs `study`: with none it is a topology-scope entry
// (deliverable 4).
async function runPendingDeepLink() {
  for (const command of AA.planEntryCommands({
    topology: wantTopology, study: wantStudy, edge: wantEdge,
    isolate: wantIsolate, trace: wantTrace,
    sweep: wantSweep, t: wantSweepAt, kinematic: wantKinematic,
  })) {
    try {
      await AA.exec(command);
    } catch (err) {
      setBanner("Deep link failed: " + err.message, "error");
    }
  }
}

// --- flyout embedding: postMessage -> AA.exec (handoff study_3d_flyout) ----
//
// The stack viewer embeds this app as a same-origin iframe flyout. The first
// open boots via the URL params above; every later launch posts
// {type: "annotate:exec", id?, command} instead of reloading, so the folder
// grant, loaded meshes and camera survive across launches. Same-origin only:
// a message from any other origin is ignored, and off-origin embedding is the
// viewer's own degraded-link case, not this listener's. Commands queue behind
// the first loadAll() (the same "queued until you connect" semantics the deep
// link has), run in arrival order, and reply {type: "annotate:result", id,
// ok, result|error}; a failure also lands in this app's own banner, exactly
// as the same command typed into the dev console would.
const execQueue = new AA.ExecQueue();

// ...and the other direction (handoff the_3d_pane_opens_in_the_mode_the_study_
// wants, deliverable 4): after a sweep / goto / trace completes, the embedding
// page is told what this app now shows -- {type: "annotate:state", mode,
// topology, study, run, title}, built by AA.embedState -- so the pane's head
// line is this app's own answer and never the viewer's guess. Same-origin
// only, like the listener; a page that is not embedded has no one to tell.
function postEmbedState() {
  if (window.parent === window) return;
  const message = AA.embedState(state.sweep ? state.sweep.artifact : null,
    state.currentTopology, state.currentStudy,
    !!(state.partScope && !state.partScope.targets.length));
  try { window.parent.postMessage(message, window.location.origin); } catch (_) { /* embedder gone */ }
  postEmbedTree(true);
  // A page that has just been told what the scene shows is told where it is.
  embedPoseSent = "";
  postEmbedPose();
}

// --- the rail, mirrored into the shell's nav (embedded mode) ---------------
//
// Handoff the_shell_seats_the_scene_beside_the_model: embedded, this app's
// rail is laid out but not shown, and the viewer draws the same rows under
// the study the scene is showing. The rows go out as DATA read off the rail
// this app has just rendered -- {type: "annotate:tree", mode, chips, rows} --
// and every gesture on a mirrored row comes back as {type: "annotate:rail",
// key, act, index?}, dispatched onto the very node it mirrors. So there is
// one tree (what renderSweepRail / renderElementList / renderPartsPanel
// built) and one set of handlers (theirs): the shell composes no command and
// no words of its own, and a row the rail would not show is not sent, because
// "shown" is read off the layout (a closed <details>, a chip-hidden group,
// bind furniture in sweep mode all have no boxes).
//
// A row: {key, text, title?, kind?, mark?, sub?, suggestion?, value?, state?, attention?, selected?, sceneHover?,
// open? (a disclosure), activate? (a click does something), check?
// {checked, indeterminate, disabled, title}, buttons? [{text, title,
// pressed}], alert? (the badge's words), rows? [...]}; a heading is {key,
// head: text}. `kind` (AA.RAIL_ROW_KINDS) picks the row's look and `mark`
// (AA.RAIL_MARKS) its state colour; `legend` names every mark.
let embedNodes = new Map();
let embedTreeSent = "";
let embedTreeTimer = null;

function railRoots() {
  const roots = state.sweep
    ? [document.getElementById("sweep-tree")]
    : [document.getElementById("sweep-return"), el.railFilter, el.elementList, el.partsPanel];
  return roots.filter(Boolean);
}

function railRendered(node) {
  return node.getClientRects().length > 0;
}

function railText(node, selector) {
  const hit = node.querySelector(":scope > " + selector);
  return hit ? hit.textContent : null;
}

// A row's key: its parent's, then what the rail itself names it by (its
// data- attributes, else its words), made unique among its siblings.
function railKey(parentKey, node, words, seen) {
  const data = Object.keys(node.dataset || {}).sort()
    .map((k) => k + "=" + node.dataset[k]).join(",");
  let key = parentKey + "/" + (data || words || node.tagName);
  const n = seen.get(key) || 0;
  seen.set(key, n + 1);
  if (n) key += "#" + n;
  return key;
}

function railControls(node, holder, row) {
  const check = holder.querySelector(':scope > input[type="checkbox"]');
  if (check) {
    row.check = { checked: check.checked, indeterminate: check.indeterminate,
      disabled: check.disabled, title: check.title || "" };
  }
  const buttons = Array.from(holder.querySelectorAll(":scope > button"));
  if (buttons.length) {
    row.buttons = buttons.map((b) => {
      const spec = { text: b.textContent, title: b.title || "", pressed: b.getAttribute("aria-pressed") === "true" };
      // A control that writes (pressWrite): the shell shows it pending at
      // its own press, and is told here while it is, and when it failed.
      if (b.dataset.writes) spec.writes = true;
      if (b.disabled) spec.disabled = true;
      if (b.dataset.pending) spec.pending = b.dataset.pending;
      return spec;
    });
  }
  const badge = holder.querySelector(":scope > .alertbadge");
  if (badge) row.alert = badge.getAttribute("aria-label") || "";
  return { check, buttons };
}

// The row's kind and mark (railLook), when the rail gave it any.
function railLookInto(node, row) {
  const kind = railLookOf(node, RAIL_KIND_CLASS);
  if (kind) row.kind = kind;
  const mark = railLookOf(node, RAIL_MARK_CLASS);
  if (mark) row.mark = mark;
}

function railRows(node, parentKey, seen) {
  const out = [];
  for (const child of node.children) {
    if (!railRendered(child)) continue;
    const row = railRow(child, parentKey, seen);
    if (Array.isArray(row)) out.push(...row);
    else if (row) out.push(row);
  }
  return out;
}

function railRow(node, parentKey, seen) {
  if (node.matches(".an__tree-chips")) return null;
  if (node.matches(".an__filter")) {
    const words = Array.from(node.querySelectorAll(":scope > span, :scope > .an__filter-gap")).map((n) => n.textContent);
    const key = railKey(parentKey, node, words[0] || "", seen);
    const row = { key, head: words[0] || "" };
    if (words.length > 1) row.sub = words.slice(1).join(" ");
    const controls = railControls(node, node, row);
    embedNodes.set(key, { node, ...controls });
    return row;
  }
  if (node.matches(".an__tree-head, .el-head, .tree-cands__head")) {
    return { key: railKey(parentKey, node, node.textContent, seen), head: node.textContent };
  }
  if (node.matches("details")) {
    const summary = node.querySelector(":scope > summary");
    const words = summary ? (railText(summary, ".an__tree-text") || summary.textContent) : "";
    const key = railKey(parentKey, node, words, seen);
    const row = { key, text: words, title: summary ? summary.title : "", open: node.open };
    if (node.classList.contains("selected")) row.selected = true;
    railLookInto(node, row);
    const controls = summary ? railControls(node, summary, row) : {};
    embedNodes.set(key, { node, hover: summary, toggle: node, ...controls });
    const kids = [];
    const kidSeen = new Map();
    for (const child of node.children) {
      if (child === summary || !railRendered(child)) continue;
      const got = railRow(child, key, kidSeen);
      if (Array.isArray(got)) kids.push(...got);
      else if (got) kids.push(got);
    }
    if (kids.length) row.rows = kids;
    return row;
  }
  if (node.matches("li") && !node.matches(".part-row--head")) {
    const name = railText(node, ".tree-row__text > .tree-row__name") ||
      railText(node, ".tree-row__name") || railText(node, ".el-row__name") ||
      railText(node, ".part-row__label");
    if (name === null) return railRows(node, parentKey, seen);
    const key = railKey(parentKey, node, name, seen);
    const row = { key, text: name, title: node.title ||
      (node.querySelector(":scope > .part-row__label") || {}).title || "" };
    const sub = railText(node, ".tree-row__note") ||
      railText(node, ".tree-row__text > .tree-row__face") || railText(node, ".part-row__note") ||
      railText(node, ".el-row__proposal");
    if (sub) row.sub = sub;
    railLookInto(node, row);
    // A suggestion line ("suggested · high", "candidates · 3") is drawn in
    // the suggestion colour; the shell is told THAT, not which words.
    if (node.querySelector(":scope > .tree-row__text > .tree-row__face--suggested, :scope > .el-row__proposal")) {
      row.suggestion = true;
    }
    const value = railText(node, ".tree-row__value") || railText(node, ".part-row__count");
    if (value) row.value = value;
    if (node.dataset.state) row.state = node.dataset.state;
    else {
      const cls = Array.from(node.classList).find((c) => c.indexOf("el-row--") === 0);
      if (cls) row.state = cls.slice("el-row--".length);
    }
    // A row whose binding is not settled is the one the rail colours; the
    // shell is told THAT, so it keeps no copy of the state words. A quiet
    // state (bound; an open suggestion, which its own line already says)
    // asks for no attention.
    if (row.state && AA.QUIET_BINDING_STATES.indexOf(row.state) === -1) row.attention = true;
    if (node.classList.contains("selected")) row.selected = true;
    if (node.classList.contains("is-scene-hover")) row.sceneHover = true;
    if (node.onclick) row.activate = true;
    if (node.getAttribute("aria-pressed") === "true") row.pressed = true;
    const controls = railControls(node, node, row);
    // A row with a candidate list: its disclosure (open or not), and the
    // list's rows under it when open. A candidate row's words wrap rather
    // than clip in the shell's narrow rail.
    const twisty = node.querySelector(":scope > .tree-row__twisty");
    if (twisty) {
      row.twisty = twisty.title;
      row.open = twisty.getAttribute("aria-expanded") === "true";
    }
    const list = node.querySelector(":scope > .tree-cands");
    if (list) {
      const kids = railRows(list, key, new Map());
      if (kids.length) row.rows = kids;
    }
    if (node.classList.contains("tree-cand")) row.wrap = true;
    embedNodes.set(key, { node, hover: node, toggle: twisty, ...controls });
    return row;
  }
  if (node.matches(".part-row--head")) {
    const words = railText(node, ".part-row__label") || "";
    const key = railKey(parentKey, node, words, seen);
    const row = { key, head: words };
    const controls = railControls(node, node, row);
    embedNodes.set(key, { node, ...controls });
    return row;
  }
  // A container (a group, a list): its rows, in place.
  return railRows(node, parentKey, seen);
}

function railChips() {
  const bar = document.querySelector("#sweep-tree > .an__tree-chips");
  if (!bar) return [];
  return Array.from(bar.querySelectorAll("button")).map((b) => {
    const key = "chip:" + b.dataset.kind;
    embedNodes.set(key, { node: b, buttons: [b] });
    return { key, text: b.textContent, pressed: b.getAttribute("aria-pressed") === "true" };
  });
}

// The rows as the rail shows them now. Also what a harness reads.
function embedTree() {
  embedNodes = new Map();
  const seen = new Map();
  const rows = [];
  for (const root of railRoots()) {
    if (!railRendered(root)) continue;
    rows.push(...railRows(root, "#" + root.id, seen));
  }
  // `armed`: a pick is armed, so the shell's Esc cancels it (and only it).
  // Said here rather than left to be read off a pressed row: a part row's
  // Isolate and the type chips are pressed too, and are no pick.
  // `armedEnd`/`armedLine`: which end it is armed at and what its line says,
  // so the shell's feature body for that end shows the line and a Cancel.
  const tree = { type: "annotate:tree", mode: state.sweep ? "sweep" : "bind",
    armed: !!(state.sweep && state.sweep.armed),
    armedEnd: state.armed ? { topologyId: state.armed.topologyId, edgeId: state.armed.edgeId,
      direction: state.armed.direction } : null,
    armedLine: state.armed ? state.armed.line : null,
    mates: treeMates(),
    // Per model feature id, the one line a bound set's fit reads (setFitWords).
    fits: (state.mates && state.mates.fits) || {},
    // The feature being edited, as the shell's form draws it (editSnapshot).
    edit: editSnapshot(),
    chips: state.sweep ? railChips() : [], legend: rows.length ? AA.railLegend() : [], rows };
  // A pick armed outside sweep mode (the shell's feature body) is armed too.
  if (!state.sweep && state.armed) tree.armed = true;
  return tree;
}

// The ranked mates the shell's feature bodies list, per model feature id:
// {topologyId, edgeId, direction, n, rows: [{sha256, faceId, text, reason,
// detail}]}, the first AA.CANDIDATES_LISTED of each. The armed end's own
// ranking stands for its feature, bound or not (a Correct ranks too).
function treeMates() {
  const out = {};
  const say = (r) => Object.assign({ sha256: r.sha256, faceId: r.faceId, text: AA.candidateRowWords(r),
    reason: r.reason, detail: r.detail }, r.faces ? { faces: r.faces } : {});
  const put = (fid, topologyId, edgeId, direction, rows) => {
    out[fid] = { topologyId, edgeId, direction, n: rows.length,
      rows: rows.slice(0, AA.CANDIDATES_LISTED).map(say) };
  };
  const m = state.mates;
  if (m) Object.keys(m.byFeature).forEach((fid) => {
    const e = m.byFeature[fid];
    put(fid, m.topologyId, e.edgeId, e.direction, e.rows);
  });
  const a = state.armed;
  const f = a && a.mates && a.mates.length ? featureAt(a.topology, a.edgeId, a.direction) : null;
  if (f) put(f.id, a.topologyId, a.edgeId, a.direction, a.mates);
  // A feature nothing ranks yet (neither side of its joint is bound): the
  // contact engine's candidates at every gap edge it is an end of, each row
  // naming its own edge and end so its Take binds there.
  const topology = state.sweep ? sweepTopology() : state.currentTopology;
  for (const feature of (topology && topology.model && topology.model.features) || []) {
    if (out[feature.id]) continue;
    const rows = [];
    for (const end of featureEnds(topology, feature)) {
      for (const r of AA.endContactSets(state.contactSuggestions, topology.id, end)) {
        // The shell gives every row here a Take: a row whose place is not
        // known is left to the pane's own list, which shows it without one.
        if (r.placed === false) continue;
        rows.push(Object.assign(say(r), { edgeId: end.edgeId, direction: end.direction }));
      }
    }
    if (!rows.length) continue;
    out[feature.id] = { topologyId: topology.id, edgeId: rows[0].edgeId, direction: rows[0].direction,
      n: rows.length, rows: rows.slice(0, AA.CANDIDATES_LISTED) };
  }
  return out;
}

// Posted when what the rail shows changes (a MutationObserver on the rail,
// coalesced to one post per task) and after every announced verb (`force`:
// the shell clears its copy when it re-drives the scene, so it is sent again
// even when nothing changed).
function postEmbedTree(force) {
  if (window.parent === window) return;
  const tree = embedTree();
  const text = JSON.stringify(tree);
  if (!force && text === embedTreeSent) return;
  embedTreeSent = text;
  window.__embedTree = tree;
  try { window.parent.postMessage(tree, window.location.origin); } catch (_) { /* embedder gone */ }
}

function watchRailForEmbed() {
  const rail = el.workspace.querySelector(".an__rail");
  if (!rail || typeof MutationObserver !== "function") return;
  new MutationObserver(() => {
    if (embedTreeTimer !== null) return;
    embedTreeTimer = setTimeout(() => { embedTreeTimer = null; postEmbedTree(false); }, 0);
  }).observe(rail, { subtree: true, childList: true, attributes: true, characterData: true });
}

// A gesture on a mirrored row, onto the row it mirrors: the handler that
// runs is the rail's own.
function railGesture(msg) {
  const acts = AA.RAIL_ACTS;
  // A word nobody here answers is a defect on one side of the seam, so it
  // says so; an unknown key below stays quiet -- that is a rebuild racing the
  // gesture, and the next tree replaces the row anyway.
  if (!Object.prototype.hasOwnProperty.call(acts, msg.act) || acts[msg.act] !== msg.act) {
    console.warn("annotate:rail: unknown act " + JSON.stringify(msg.act) +
      " (known: " + Object.keys(acts).join(", ") + ")");
    return false;
  }
  const hit = embedNodes.get(msg.key);
  if (!hit) return false;
  if (msg.act === acts.enter || msg.act === acts.leave) {
    if (hit.hover) hit.hover.dispatchEvent(new MouseEvent(msg.act === acts.enter ? "mouseenter" : "mouseleave"));
  } else if (msg.act === acts.toggle) {
    // A <details> opens itself; a row's candidate disclosure is a control.
    if (hit.toggle && hit.toggle.matches("details")) hit.toggle.open = !hit.toggle.open;
    else if (hit.toggle) hit.toggle.click();
  } else if (msg.act === acts.activate) {
    hit.node.click();
  } else if (msg.act === acts.check) {
    if (hit.check && !hit.check.disabled) hit.check.click();
  } else if (msg.act === acts.button) {
    const button = (hit.buttons || [])[msg.index || 0];
    if (button) button.click();
  }
  return true;
}

// The embedding page's own background, so the scene and the page beside it
// are one surface with no seam (same origin, so its token can be read).
function adoptEmbedderBackground() {
  if (window.parent === window) return;
  let bg = "";
  try {
    bg = getComputedStyle(window.parent.document.documentElement).getPropertyValue("--bg").trim();
  } catch (_) { bg = ""; }
  if (!bg) return;
  document.documentElement.style.setProperty("--embed-bg", bg);
  if (state.scene) state.scene.setBackground(bg);
}

window.addEventListener("message", (ev) => {
  if (ev.origin !== window.location.origin) return;
  const msg = ev.data;
  if (msg && msg.type === "annotate:rail") {
    try { railGesture(msg); } catch (err) { setBanner(err.message, "error"); }
    return;
  }
  if (!msg || msg.type !== "annotate:exec" || !msg.command) return;
  const source = ev.source;
  const origin = ev.origin;
  const arrived = performance.now();
  const run = () => {
    lastQueueWait = Math.round(performance.now() - arrived);
    return AA.exec(msg.command);
  };
  // A write runs once the page has loaded, never behind the commands posted
  // before it (ExecQueue.runAfterLoad); so does the page's light
  // (AA.UNQUEUED_VERBS).
  const writes = AA.IDENTITY_WRITE_VERBS.indexOf(String(msg.command[0])) !== -1;
  const early = writes || AA.UNQUEUED_VERBS.indexOf(String(msg.command[0])) !== -1;
  (early ? execQueue.runAfterLoad(run) : execQueue.enqueue(run)).then((outcome) => {
    let reply;
    if (outcome.ok) {
      reply = { type: "annotate:result", id: msg.id == null ? null : msg.id,
        ok: true, result: outcome.result === undefined ? null : outcome.result };
    } else {
      if (writes) setWriteFailure(AA.WRITE_FAILURE_VERBS[String(msg.command[0])], outcome.error);
      else setBanner(outcome.error.message, "error");
      reply = { type: "annotate:result", id: msg.id == null ? null : msg.id,
        ok: false, error: outcome.error.message };
    }
    try { if (source) source.postMessage(reply, origin); } catch (_) { /* embedder gone */ }
  });
});

async function loadAll() {
  try {
    state.topologyProjection = await state.storage.readTopologyProjection();
    adoptIdentity(await readIdentity());
    await readViews();
    if (!state.topologyProjection) {
      setBanner(AA.NO_PROJECTION_NOTICE, "warn");
      // Loaded-but-empty: queued commands should fail loudly ("no topology
      // projection loaded yet"), not hang forever behind this gate.
      execQueue.markLoaded();
      return;
    }
    selectFirstTopology();
    state.meshList = await state.storage.listMeshes();
    const aliasDoc = await state.storage.readPartMeshAliases();
    state.partMeshAliases = (aliasDoc && Array.isArray(aliasDoc.aliases)) ? aliasDoc.aliases : [];
    state.partNames = await state.storage.readPartNames();
    state.contactSuggestions = state.storage.readContactSuggestions
      ? await state.storage.readContactSuggestions() : null;
    // Every recorded occurrence, before any part opens: it is where every
    // part is drawn (scene.placementsFor), and what the panel's notes say.
    await loadOccurrences();
    renderPartsPanel();
    renderRailFilter();
    // The shell is told what this pane read (it may be fresher than the
    // shell's own read: a granted folder's inbox), and which meshes exist.
    if (!state.installedMeshes) state.installedMeshes = state.meshList.map((m) => m.sha256).sort();
    publishIdentity(false);

    await runPendingDeepLink();
    execQueue.markLoaded();

    if (params.get("autotest") === "1") await runAutotest();
  } catch (err) {
    // Settle the gate WITH the load error so every already-queued command
    // fails loudly naming the *load* failure (an AA.exec error would be
    // misleading here), instead of hanging on `await` forever -- the same
    // deliberate behavior the loaded-but-empty branch above already has for
    // its own case.
    execQueue.markLoadFailed(new Error("load failed: " + err.message));
    throw err;
  }
}

// The spike's own verification technique (step_tessellation's viewer.js):
// aim the camera at a part's own bounding-box center and raycast dead-center,
// so the fetch -> geometry -> raycast -> face_id path is exercised with no
// real mouse and no headless-browser automation -- this repo's own lesson
// (LESSONS_20260904_step_tessellation_spike.md) documents why real click
// automation is not run on this machine (it hijacks Jeff's live browser
// session). Publishes into #test-status and window.__autotestResults, same
// convention. Loads each part through the command layer (open-part) rather
// than the scene directly -- autotest is the proto-agent-driver this app's
// command layer is built for, so it should exercise the same path a real
// driver would.
async function runAutotest() {
  const results = [];
  for (const mesh of state.meshList) {
    try {
      await AA.exec(["open-part", mesh.sha256]);
      const pick = state.scene.autotestPick(mesh.sha256);
      results.push(pick
        ? { sha256: mesh.sha256, hit: true, faceId: pick.faceId }
        : { sha256: mesh.sha256, hit: false });
    } catch (err) {
      results.push({ sha256: mesh.sha256, hit: false, error: String(err) });
    }
  }
  const statusEl = document.getElementById("test-status");
  statusEl.style.display = "block";
  statusEl.textContent = JSON.stringify(results);
  window.__autotestResults = results;
}

async function main() {
  // The transport decision comes FIRST -- before the 3D scene is constructed
  // and before a single control is wired. A hosted page has nothing to render
  // into the scene, and a page that cannot even reach the repo should not be
  // spending a WebGL context to say so. (It also means the honest notice
  // below still appears in a browser with no WebGL at all, where the scene
  // constructor would throw before the banner.)
  //
  // The WIRING moved below this too (handoff annotate_hosted_page_posture):
  // it used to run first, which left a hosted page with a live dev console
  // and two live pickers underneath a sentence saying this page cannot
  // annotate. A control that is about to be withheld is never wired -- then
  // "is it hidden?" and "does it do anything?" cannot drift apart.
  //
  // ?mock=1 short-circuits it the way it always has: the tour reads a fixture
  // and touches no transport, so it is legitimate on any origin.
  //
  // Served first (handoff the_scene_pane_is_one_flyout_that_reads_over_http):
  // a page whose origin publishes the projections reads them with no grant
  // (storage/http.js). The folder adapter rides along as its WRITER only
  // where a grant is legitimate at all -- a local page, the same rule that
  // decides the picker below -- so a hosted origin reads and never asks.
  const fsa = AA.FsaAdapter.isSupported() ? new AA.FsaAdapter() : null;
  const local = window.ViewerApp.isLocalPage(window.location.protocol, window.location.hostname);
  const picked = MOCK ? null : await AA.chooseTransport({
    protocol: window.location.protocol,
    hostname: window.location.hostname,
    http: AA.HttpAdapter.isSupported() ? new AA.HttpAdapter({ writer: local ? fsa : null }) : null,
    fsa,
  });

  // A hosted origin (handoff surfaces_that_state_something_false, applying
  // apps/viewer's viewer_transport_honest_hosted posture): ONE sentence and
  // nothing else. **Connect folder** is removed rather than disabled -- a
  // hosted visitor has no tolstack repo to grant, so the control could not
  // work for them however it were presented, and a feature that is absent
  // shows nothing. Nothing is latched: the decision is recomputed on every
  // load, so the same URL opened on a loopback server is the ordinary
  // folder-grant page below.
  //
  // "And nothing else" is the whole PAGE, not just the top bar (handoff
  // annotate_hosted_page_posture, ISSUE_20260915_the_hosted_annotate_page_
  // still_instructs_the_reader_to_bind_a_face): every column of #workspace
  // exists to serve the bind workflow -- the element list and its two
  // pickers, the parts panel, the 3D pane the detail hint tells the reader to
  // click a face in, and the dev console that drives the same verbs. None of
  // them can do anything here, and the hint actively contradicts the sentence
  // two inches above it. So the workspace is withheld as ONE node rather than
  // emptied element by element: an emptied three-column grid is still three
  // columns of nothing, and a per-element hide list is a list a later column
  // can be added to without being added to. Hidden, not deleted, for the same
  // reason the button is -- nothing here is latched, so a reload on a loopback
  // origin is the ordinary page with no "put it back" path to get wrong.
  if (AA.isHosted(picked)) {
    setBanner(AA.HOSTED_NOTICE, "warn");
    // Embedded, setBanner writes the pane's notice line -- which is inside the
    // workspace this branch withholds. This one sentence is the whole page,
    // so it goes on the banner band itself, shown in the pane too.
    el.banner.textContent = AA.HOSTED_NOTICE;
    el.banner.className = "banner banner--warn";
    el.banner.style.display = "block";
    el.connectBtn.style.display = "none";
    el.workspace.style.display = "none";
    return;
  }

  el.noticeClose.onclick = () => setBanner("", null);
  // The top bar's first paint, wired HERE, below the hosted early-return: a
  // control that is about to be withheld is never wired.
  renderDetail();

  state.scene = new AnnotateScene(el.canvasHost, {
    readMeshManifest: (sha) => state.storage.readMeshManifest(sha),
    readMeshBuffer: (sha, name) => state.storage.readMeshBuffer(sha, name),
  });
  // The autotest convention again (window.__lastTrace, window.__autotestResults
  // above): a READ-ONLY handle on the scene, so a harness can ask what is
  // actually tinted. Nothing in this app reads it, and it is not a second way
  // to drive the scene -- every mutation still goes through AA.exec. It exists
  // because the pick tint lives in a WebGL colour buffer: `scene.
  // highlightedFace()` is the only observable for "the orange came off", which
  // is the entire deliverable of the deselect work and was un-checkable before.
  window.__scene = state.scene;
  adoptEmbedderBackground();
  watchRailForEmbed();
  // Where a part is drawn: at every position the assembly records for it
  // (handoff parts_sit_where_the_assembly_puts_them). The scene asks once per
  // part, before the part joins the scene; null means "its own origin".
  state.scene.placementsFor = async (sha256) => {
    await loadOccurrences();
    const rest = restOf(sha256);
    // Keyed, so one occurrence can be hidden or hovered by the key the
    // assembly recorded it under (setOccurrencesVisible, setHover).
    return rest.placements.length ? { placements: rest.placements, keys: rest.keys } : null;
  };
  // The part under a pointer that has come to rest, into the rail (sweep
  // mode only; the scene asks nothing outside it).
  state.scene.onPartHover = sceneHoverPart;
  // A part that opens shows its bound faces (paintBoundMarks), whoever opened it.
  // A part that arrives takes its look at once (nothing goes opaque,
  // 2026-11-12): until then a mesh joined the scene solid and stayed so until
  // the next sweep frame or action re-ran the looks -- in a paused sweep, for
  // as long as the pause.
  // A part the page's light names, opened after the light arrived: the light
  // is drawn again, so what it reports (__lastLight) counts this part too.
  state.scene.onPartLoaded = (sha256) => {
    scheduleBoundMarks(sha256);
    if (state.light && AA.litShas(litLayers())[sha256]) applyLight();
    else applyLooks();
  };
  state.scene.onPreselect = onPreselect;
  // ...and in bind mode, the proposal under a resting pointer: who proposed
  // it, how sure, and why, in the one tooltip node the joint hover uses.
  state.scene.onProposalHover = showProposalTip;
  // The model layer: its anchors after every drawn frame, and a click on one
  // of its dots selects that node (a second click lets it go).
  state.scene.onModelRendered = () => postModelAnchors(false);
  state.scene.onModelPick = (nodeId) => {
    const was = modelSelection();
    const again = was && was.kind === AA.MODEL_SELECT_KINDS[0] && was.id === nodeId;
    AA.exec(again ? ["model", "select", "clear"] : ["model", "select", "node", nodeId])
      .catch((err) => setBanner(err.message, "error"));
    // Embedded, the shell freezes its Preview on the same anchor (or lets
    // it go, on the second click) -- the scene's click and the DAG's are one.
    postToShell(AA.modelPickMessage(nodeId));
  };
  // ...and the anchor under the pointer, which the shell previews.
  // A joint's dot names every end it stands for, so the shell lights them all.
  state.scene.onModelHover = (nodeId) => {
    const built = state.model.built;
    const joint = nodeId && built ? built.joints.groups.find((g) => g.id === nodeId) : null;
    postToShell(AA.modelHoverMessage(nodeId, joint ? joint.members : null));
  };
  Object.defineProperty(window, "__model", { get: () => state.model });
  // The same read-only convention, for sweep mode: a harness (and the
  // screenshot pass) can ask where the scrubber is and what frame rate the
  // playback is actually getting. Nothing in this app reads it, and it is
  // not a second way to drive the mode -- every mutation is still a verb.
  Object.defineProperty(window, "__sweep", { get: () => state.sweep });
  // ...and for what the pane is on: which topology and study are selected.
  Object.defineProperty(window, "__selection", { get: () => ({
    topology: state.currentTopology ? state.currentTopology.id : null,
    study: state.currentStudy ? state.currentStudy.id : null,
  }) });

  // The clock. The scene has a requestAnimationFrame loop of its own that
  // only renders; deciding WHERE the sweep is belongs here, with the state,
  // so one loop advances it and the scene is told the answer.
  const sweepClock = (now) => {
    try { tickSweep(now); } catch (err) { setBanner(err.message, "error"); }
    requestAnimationFrame(sweepClock);
  };
  requestAnimationFrame(sweepClock);

  // Reset view: the scope framed again, from the button or its key (F),
  // in either mode, never while typing.
  const viewReset = document.getElementById("view-reset");
  if (viewReset) {
    viewReset.onclick = () => Promise.resolve().then(() => AA.exec(["camera", "reset"])).catch((err) => setBanner(err.message, "error"));
  }

  // Space, the arrows, Home and End -- the transport every video player has,
  // and each one is the verb the button beside it runs. Ignored while the
  // reader is typing into the command box, and while a control that uses the
  // same keys (the scrubber itself) has focus. F, first, is Reset view's key.
  window.addEventListener("keydown", (ev) => {
    const field = ev.target && ["INPUT", "SELECT", "TEXTAREA"].indexOf(ev.target.tagName) !== -1;
    if ((ev.key === "f" || ev.key === "F") && !field && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
      ev.preventDefault();
      Promise.resolve().then(() => AA.exec(["camera", "reset"])).catch((err) => setBanner(err.message, "error"));
      return;
    }
    // Esc cancels an armed pick, wherever focus is -- the CAD gesture, in
    // either mode.
    if (ev.key === "Escape" && state.armed && !state.sweep) {
      ev.preventDefault();
      AA.exec(["arm", "off"]);
      return;
    }
    // Enter is the form's tick, wherever focus is in the scene.
    const typing = ev.target && (ev.target.tagName === "INPUT" || ev.target.tagName === "SELECT" ||
      ev.target.tagName === "TEXTAREA" || ev.target.tagName === "BUTTON");
    if (ev.key === "Enter" && state.armed && state.armed.edit && !typing) {
      ev.preventDefault();
      AA.exec(["edit", "ok"]).catch((err) => setWriteFailure(AA.WRITE_FAILURE_VERBS.edit, err));
      return;
    }
    if (!state.sweep) return;
    if (ev.key === "Escape" && state.sweep.armed) {
      ev.preventDefault();
      AA.exec(["arm", "off"]);
      return;
    }
    const target = ev.target;
    if (target && (target.tagName === "INPUT" || target.tagName === "SELECT" ||
      target.tagName === "TEXTAREA")) return;
    const last = state.sweep.artifact.points.length - 1;
    let command = null;
    if (transportHeld() && [" ", "ArrowLeft", "ArrowRight", "Home", "End"].indexOf(ev.key) !== -1) {
      // Held, but the key is still the page's: Space must not scroll it.
      ev.preventDefault();
      return;
    }
    if (ev.key === " ") command = [state.sweep.playing ? "pause" : "play"];
    else if (ev.key === "ArrowLeft") command = ["step", "-1"];
    else if (ev.key === "ArrowRight") command = ["step", "1"];
    else if (ev.key === "Home") command = ["seek", "#0"];
    else if (ev.key === "End") command = ["seek", "#" + last];
    if (!command) return;
    ev.preventDefault();
    AA.exec(command).catch((err) => setBanner(err.message, "error"));
  });
  // Every click in the 3D view is one of the two verbs, chosen by the pure
  // AA.planPickToggle (deliverable 3). A CLICK, since 2026-10-21: the scene
  // calls this on a release that did not travel (AA.planPointerRelease), so
  // a drag to orbit never reaches it. A click into empty space and a click
  // back onto the already-picked face both DESELECT, anything else selects.
  // Before this, a miss set `state.currentPick = null` and left the orange
  // tint exactly where it was, and a re-click re-highlighted the same face --
  // so there were three ways to pick a face and none to unpick one.
  state.scene.onPick = (pick, bead, other, mods) => {
    // An ARMED pick owns the click: the scene has already filtered the ray
    // to the armed part (AA.planArmedClick says what the click does). A
    // Shift-click adds the face to the feature and keeps the pick armed.
    if (state.armed) {
      return armedClick(pick).catch((err) => setBanner(err.message, "error"));
    }
    // IN SWEEP MODE A CLICK SELECTS IN THE RAIL, at any frame (handoff
    // the_rail_and_the_scene_point_at_each_other): a bead selects its joint,
    // a face selects its part inside the body it was picked on, and empty
    // space lets the selection go. Selecting writes nothing, so it is not the
    // frame rule's business; what follows is, unchanged.
    if (state.sweep) {
      const sweep = state.sweep;
      const was = sweep.inspect;
      // Quiet: a selection that cannot be made (a part this store no longer
      // lists) is not worth a banner over the frame rule's own line below.
      if (bead) railExec(["inspect", "joint", bead.name], null);
      else if (!pick || (was && was.kind === AA.INSPECT_TARGETS[3] && was.name === pick.sha256 &&
        was.faceId === pick.faceId)) railExec(["inspect", "clear"], null);
      else {
        const subject = AA.sweepOccurrenceSubject(sweep.bodies, pick.sha256, pick.key);
        railExec(["inspect", "part", pick.sha256, String(pick.faceId)].concat(subject ? [subject] : []), null);
      }
      if (bead) return;
    }
    // THE FRAME RULE. A face is still the right face while the linkage is
    // swept, but every reason a reader has to trust what they clicked is
    // about where it was: a binding is identity, recorded against geometry
    // sitting in the pose the model was built in. So picking is off outright
    // away from that pose, with the reason on the bar rather than a click
    // that quietly does nothing. At the as-modelled frame sweep mode is
    // transparent and this behaves exactly as it always has.
    if (state.sweep && !AA.sweepIsAsModelled(state.sweep.frame)) {
      pulseSweepGate();
      return;
    }
    const plan = AA.planPickToggle(state.currentPick, pick);
    try {
      if (plan.action === "clear") AA.exec(["deselect", "face"]);
      else {
        AA.exec(["select-face", plan.pick.sha256, String(plan.pick.faceId)]);
      }
    } catch (err) {
      setBanner(err.message, "error");
    }
  };

  // A still right-click is the shell's menu (handoff right_click_offers_what_
  // the_form_does_and_the_bar_over_the_canvas_only_plays): this says where it
  // was and what was under it, and the shell draws the menu and runs what is
  // chosen through the verbs the form and the tree already use. `onPart`:
  // the face is on the armed part (always, with nothing armed).
  state.scene.onContextPick = (pick, at, onPart) => {
    postToShell(AA.contextMessage(at, pick, pick ? partIdsOfMesh(state.currentTopology, pick.sha256) : [], onPart));
  };

  if (MOCK) {
    state.storage = new AA.MemoryAdapter(AA.FIXTURES);
    await state.storage.connect();
    // The autotest convention once more: a READ-ONLY handle on what mock mode
    // captured instead of writing, so a harness can show a gesture wrote
    // nothing (the contact list's clicks, which must never bind).
    window.__mockWrites = state.storage.written;
    el.connectBtn.style.display = "none";
    await loadAll();
    return;
  }

  // A local page in a browser with no File System Access API -- the one
  // remaining state chooseTransport reports no transport at all for.
  if (!picked.adapter) {
    setBanner(
      "This browser has no File System Access API -- the annotate surface needs Chrome or Edge, " +
      "served over http(s) (not file://). Try ?mock=1 for a demo with no folder grant.",
      "error"
    );
    el.connectBtn.style.display = "none";
    return;
  }

  state.storage = picked.adapter;

  // Read over HTTP: no Connect button and no grant prompt at boot -- a grant
  // the folder already holds is only LOOKED at (init asks the browser, it
  // never opens a picker), so the status can say "live" when it is. The look
  // runs BESIDE the reads, never before them (handoff the_3d_pane_loads_its_
  // models_whether_or_not_the_browser_answers_about_the_folder): a browser
  // that did not answer it held the whole pane empty. The status is redrawn
  // when the answer comes.
  if (AA.isServed(picked)) {
    servedTransport = true;
    document.body.classList.add("an--served");
    el.connectBtn.style.display = "none";
    const writer = state.storage.writer();
    if (writer) {
      writer.init().catch(() => null).then((answered) => {
        renderPaneStatus();
        if (answered === AA.STATE.READY) readIdentityThroughGrant();
      });
    }
    renderPaneStatus();
    await loadAll();
    return;
  }

  const initial = picked.state;
  el.connectBtn.onclick = async () => {
    try {
      await (initial === AA.STATE.NEEDS_REGRANT ? state.storage.reconnect() : state.storage.connect());
      el.connectBtn.textContent = "Connected";
      renderPaneStatus();
      await loadAll();
    } catch (err) {
      setBanner("Connect failed: " + err.message, "error");
    }
  };
  el.connectBtn.textContent = initial === AA.STATE.NEEDS_REGRANT ? "Re-grant folder" : "Connect folder";
  renderPaneStatus();
  if (initial === AA.STATE.READY) {
    el.connectBtn.textContent = "Connected";
    await loadAll();
  } else {
    setBanner("Click \"Connect folder\" and pick the tolstack repo root, grant read/write." +
      pendingDeepLinkNote(), "warn");
  }
}

if (!SHELL_URL) main();
