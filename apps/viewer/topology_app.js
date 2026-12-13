// Boot + wiring for the ONE viewer page. Absorbed the stack viewer's own boot
// (formerly app.js, now deleted — index.html redirects here): most stacks in
// docs/tolerance_stacks/ have no topology re-expressing them (VA.looseStacks,
// topology.js), so this file has to be able to show a system EITHER way —
// rails + grid for one that has a topology, the elements table
// (views/stack.js, unchanged) for one that does not — not just the DAG.
//
// Same shape as the file it replaced: state at the top, one `render()`, and
// the only place views and adapters meet. Shares config.js, viewer.js, the
// storage adapters, views/dom, views/crop's vocabulary and now views/stack.js
// + views/detail.js + views/worksheet.js too — a second copy of any of their
// rendering would be a second place a rule could drift from the first.
(function (VA) {
  "use strict";

  var state = {
    connection: VA.STATE.DISCONNECTED,
    // True from boot until the first read settles, and while any load() is
    // in flight: with nothing read yet the page says nothing (VA.isWaiting),
    // rather than "no projection" and Connect folder for the two seconds a
    // served fetch takes (the batch 1 walk, 2026-12-11).
    loading: true,
    topologies: null,
    // The stacks projection (results.json) — read for the loose-stack nav and
    // for the stack view, never for anything the DAG renders.
    stacksResults: null,
    crops: null,
    // The kinematic studies' projection (views/kinematic.js), or null when it
    // is not built -- the ordinary state, in which its nav section is absent
    // and nothing else on the page changes.
    kinematic: null,
    // The feature-identity record -- the served log folded (identity_fold.js),
    // or bindings.json where no log is reached -- or null, the ordinary
    // "nothing bound" reading. Folded into one status per feature by the
    // model object (model.js). Replaced whole whenever the embedded pane
    // posts its merged record after a write ({type: "annotate:identity"}).
    identity: null,
    // The installed meshes' sha256 the log listed, or null where nothing
    // said: what a binding's face is checked against (VA.orphanBindings).
    installedMeshes: null,
    // The ONE model object per topology (VA.buildModels), built once per
    // loaded projection and never per paint. The left column is its first
    // reader (views/nav.js); the DAG's own derivations are a later handoff's
    // to move onto it.
    models: {},
    // Which tree rows the reader opened or closed, by the row's key; a row
    // the reader never touched takes its kind's default (views/nav.js).
    navOpen: {},
    // Parts hidden in the 3D scene from the tree's show/hide, by part id --
    // the page's own copy, re-posted whenever the scene reloads
    // (syncSceneVisibility), so a sweep ending cannot un-hide behind the tree.
    hiddenParts: {},
    // The ONE selection and the ONE hover (one_selection_one_hover_and_
    // leaders_off, 2026-11-10): each a model entity {kind, id} with kind one
    // of VA.FOCUS_KINDS (body, part, feature, dimension, interface, joint),
    // or null. Written by setSelected / setHovered ONLY; the tree, the DAG,
    // the grid, the Preview and the 3D scene all light from it (applyFocus),
    // after every paint as well as on every change, so a repaint loses
    // nothing. `selection` below is its element form, derived in the same
    // setter, never written elsewhere.
    focus: { selected: null, hovered: null },

    // Which of the three ways a page is being shown. Set only by
    // selectTopology()/selectStack()/selectKinematic(); the nav tree
    // (views/nav.js) reads it to decide which row, if any, is marked current.
    mode: "topology",
    // The kinematic study on screen in "kinematic" mode.
    kinematicId: null,

    topologyId: null,
    // null = no study; the whole topology is shown at full emphasis. A study
    // does NOT change which layout is drawn -- there is only one, the walk
    // (viewer_respine_whole_walk, 2026-09-15) -- it changes which of the
    // walk's elements are emphasized, which leaders are drawn and which rows
    // the grid beside them holds. The retired `layoutMode` used to live here.
    studyId: null,
    // {checklist, log}: the hit-list projection and the served copy of its
    // sign-offs (adapter.readModelReview), or null where none is built. A
    // sign-off made on this page replaces `log` with the inbox it wrote. The
    // grid is the hit-list (the_grid_is_the_checklist, 2026-12-11): a row
    // per line, the three facts on each, and the Preview's Sign.
    review: null,
    // The count over a model's grid that is chosen as its filter
    // (VA.REVIEW_FILTERS), or null: every row. The model's page only; its
    // address is `?review=<key>` (VA.DEEP_LINK_PARAMS).
    reviewFilter: null,
    // {axis: [value, ...]}: the nav's tag chips (VA.studyMatchesTags).
    tagFilter: {},
    // The Parts filter (VA.NAV_FILTERS): the page's, not the model's -- it
    // filters the tree and touches no selection, light or other surface.
    navFilter: VA.NAV_FILTERS[0],
    // The tree's grouping (VA.NAV_GROUPINGS): by part, the default, or by
    // joint. The page's, like the filter; a new model keeps it.
    navGroup: VA.NAV_GROUPINGS[0],
    // "comfortable" (26px rows) or "compact" (16px) — a display preference,
    // not a fact about a topology or a study, so selectTopology() never resets
    // it. See VA.ROW_DENSITIES (topology.js).
    rowDensity: "comfortable",
    // Experimental (default OFF, deliverable 4 of viewer_error_surface_and_
    // layout): an edge row's own label is just the concatenation of its two
    // adjacent node labels, so hiding it frees the row for values only, with
    // the description moved to hover. A display preference like rowDensity,
    // not a fact about a topology, so selectTopology() never resets it either.
    edgeValueOnly: false,
    // "dim" | "hide" -- what the DAG does with the model outside the page's
    // lit set (VA.UNLIT_STYLES, VA.DEFAULT_UNLIT_STYLE, topology.js). A
    // display preference, in-session, and kept
    // across every page that has a lit set: a chain study and a kinematic
    // study alike.
    unlitStyle: VA.DEFAULT_UNLIT_STYLE,
    // Which stop a kinematic page's grid shows its stack at (a stop id), or
    // null for the study's first. In-session, like the unlit style.
    kinematicStop: null,
    // Where on the sweep a kinematic page is read (VA.kinematicPose: a
    // fractional point index), or null for the stop's own point. The grid,
    // the DAG, the chart's cursor and the 3D pane all read it; `?pose=<angle>`
    // carries it in the URL (VA.POSE_PARAM).
    kinematicPose: null,
    // The view settings -- the palette (VA.readDagView, topology.js) --
    // remembered across sessions in one store entry, read at boot. A display
    // preference: selectTopology() never resets it.
    dagView: Object.assign({}, VA.DAG_VIEW_DEFAULTS),
    // How wide the column right of the DAG is -- the settings bar, the grid
    // and the Preview under it -- in px, or null for "as wide as the grid"
    // (Jeff, 2026-09-15: "the right preview pane is resizable. It's too
    // narrow"; the column since 2026-11-14). Remembered across sessions --
    // VA.readStoredPaneWidth/writeStoredPaneWidth own the storage and argue
    // there why this and none of the four above.
    sideWidth: null,
    // How tall the Preview under the grid is, in px, or null for "whatever
    // topology.css declares" -- the same contract over VA.PREVIEW_HEIGHT_KEY.
    previewHeight: null,
    // Which of the 3D pane and the DAG the middle shows while the pane is
    // open (VA.PANE_VIEWS): read at boot from `?view=`, else the remembered
    // choice, else side by side.
    paneView: VA.DEFAULT_PANE_VIEW,
    // How wide the left-docked annotator flyout is, in px, or null for
    // "whatever topology.css declares" — the same contract, the same reason
    // and the same remembered-across-sessions posture as `sideWidth` above,
    // over its own key (VA.FLYOUT_WIDTH_KEY). Jeff asked for the 3D panel
    // beside the DAG, and how much of the window a reader wants to give it is
    // exactly the kind of preference that means the same thing on every
    // topology.
    flyoutWidth: null,
    // How wide the nav is, in px, or null for "whatever topology.css
    // declares" -- the same contract again, over VA.NAV_WIDTH_KEY (handoff
    // a_face_is_picked_the_way_cad_picks_it: the scene's tree is drawn in the
    // nav and its names were clipped at the stylesheet's width).
    navWidth: null,
    // How wide a feature's form is, in px, or null for the stylesheet's --
    // the same contract over VA.FORM_WIDTH_KEY. The form has the column
    // while it is open, so the nav's divider drags this one then, and the
    // tree keeps its own.
    formWidth: null,
    // { kind: "node" | "edge", id } — what the preview pane is showing, in
    // topology mode: `focus.selected` as the element the DAG and the grid
    // draw (VA.focusElementOf), written by setSelected and read everywhere
    // a view keys by element. A part, a body or a joint selected is no one
    // element, and this is null while it is.
    selection: null,

    // Stack mode's own selection — the element whose full sourcing renders in
    // the right pane (views/detail.js). Reset whenever the stack changes, same
    // reason selection is reset on selectTopology().
    selectedStackId: null,
    // The stack page's ONE selection, and it is a ROW id rather than an
    // element id since 2026-09-18: the materials table became clickable when
    // its composite source cell was retired, and a material and an element are
    // two rows in two tables feeding one preview pane. views/detail.js
    // resolves the id against elements first, then materials.
    selectedRowId: null,
    showWorksheet: false,
    worksheetText: null,

    // Shared by both modes: the right pane's inline crop image, fetched by
    // whichever of loadTopoDetailImage/loadStackDetailImage last ran.
    detailImage: null,
    error: null,

    // What an inbound deep link asked for that this data could not deliver
    // (viewer_hover_cards_and_deep_links, deliverable 3): plain-words lines
    // for the banner, one per unresolvable id. Empty on a paramless boot and
    // on a link every id of which resolved.
    deepLinkNotices: [],

    // Served-mode rebuild-in-progress, driven by onRebuild/pollRebuild below
    // (viewer_rebuild_affordance). `error` is always a fixed plain sentence —
    // never the endpoint's own response text, which could name a script or a
    // path — see rebuildFailed()'s own comment for why.
    rebuild: { busy: false, error: null },

    // Whether ../annotate/ is served beside this page (study_3d_flyout):
    // probed at boot (VA.probeAnnotateMount), never assumed. true turns the
    // study/edge annotate affordances into flyout launchers; false leaves
    // the pre-flyout links exactly as they were — file://, or a server
    // without the sibling mount, degrades to a working link, not a broken
    // panel.
    annotateMount: false,
  };

  var adapter = null;
  // The inbound deep link (viewer_hover_cards_and_deep_links): parsed once at
  // boot, applied by the FIRST successful load() and then cleared — so it
  // works identically whether data arrives at boot (served / re-granted FSA /
  // mock) or only after the user clicks Connect, and a later Reload never
  // yanks the selection back to what the URL said.
  var pendingDeepLink = null;
  var paneWanted = false;
  // The `?pose=` the page was opened with (VA.parsePoseParam), until the
  // first load applies it.
  var poseWanted = null;
  // `?sheet=1` beside `?kinematic=` -- the study's one sheet in the shell's
  // place (views/sheet.js), for as long as the page is open on that address.
  var sheetWanted = false;
  var bootLoaded = false;
  // Which transport `adapter` is -- one of VA.TRANSPORT (storage/adapter.js),
  // never a literal spelled here -- for the banner's own plain-words line
  // (viewer_http_transport, deliverable 2). Read in exactly two places: the
  // banner state below, and the no-adapter branch in boot(), which has to tell
  // UNPUBLISHED (a served origin with nothing baked -- not an error) from a
  // file:// page with no File System Access API (a real dead end). Nothing
  // else may read it: views key off `adapter.capabilities()`, never off which
  // class an adapter happens to be.
  var transportKind = null;
  var nodes = {};
  var imageCache = {};      // "crops/x.png" -> {url} | null
  var openTrigger = null;   // whose popover is showing
  var openedAt = 0;         // guards the opening click from closing it again
  // Where the pointer is, and where it was one move ago -- the two points the
  // hover-intent corridor is computed from (VA.pointerHeadsFor). Null until
  // the first mousemove: a page that has never seen the pointer defers nothing.
  var pointerAt = null;
  var pointerWas = null;
  // A competing trigger's open, held while the pointer is travelling toward
  // the card already on screen: { trigger, run, timer }.
  var deferredOpen = null;
  // The trigger whose deferral has just EXPIRED, for exactly the length of the
  // re-entrant call that honours it. See defer() -- this is what stops an
  // expiry re-arming itself forever.
  var expiring = null;
  // What `position()` last left the popover's height at, so an image settling
  // afterwards can tell "the box grew" from "the box is exactly as measured".
  var placedHeight = 0;

  function boot() {
    markWaiting();
    nodes = {
      banner: document.getElementById("banner"),
      navtree: document.getElementById("navtree"),
      navform: document.getElementById("navform"),
      toolbar: document.getElementById("toolbar"),
      topojoint: document.getElementById("topojoint"),
      pane: document.getElementById("topopane"),
      topogrid: document.getElementById("topogrid"),
      shell: document.querySelector ? document.querySelector("main.tv") : null,
      left: document.querySelector ? document.querySelector(".tv__left") : null,
      main: document.querySelector ? document.querySelector(".tv__main") : null,
      sideDivider: document.getElementById("side-divider"),
      stackview: document.getElementById("stackview"),
      totals: document.getElementById("totals"),
      legendToggle: document.getElementById("legend-toggle"),
      legendDialog: document.getElementById("legend-dialog"),
      legendClose: document.getElementById("legend-close"),
      worksheetDialog: document.getElementById("worksheet-dialog"),
      worksheet: document.getElementById("worksheet"),
      worksheetToggle: document.getElementById("worksheet-toggle"),
      worksheetClose: document.getElementById("worksheet-close"),
      detail: document.getElementById("detail"),
      detailDivider: document.getElementById("detail-divider"),
      navDivider: document.getElementById("nav-divider"),
      crop: document.getElementById("croppop"),
      flyout: document.getElementById("annotate-flyout"),
      flyoutCollapse: document.getElementById("flyout-collapse"),
      flyoutDivider: document.getElementById("flyout-divider"),
      flyoutTitle: document.getElementById("flyout-title"),
      flyoutStatus: document.getElementById("flyout-status"),
      paneHandle: document.getElementById("pane-handle"),
      sheet: document.getElementById("sheet"),
    };
    applyDensity();
    state.dagView = VA.readDagView(widthStore());
    applyPalette();
    state.sideWidth = VA.readStoredPaneWidth(widthStore());
    applyPaneWidth();
    // ...and again whenever the tree or the pane beside the grid changes
    // size: the pane's floor in the 3D view is its head line's, which is
    // only known once the pane has drawn it (keepGridInWindow). The 3D view's
    // alone, as the clamp is: in side by side the nav's rebuilds resize the
    // tree several times a second and nothing here has anything to do.
    if (typeof ResizeObserver === "function") {
      var gridNeighbours = new ResizeObserver(function () {
        if (nodes.shell && nodes.shell.classList && nodes.shell.classList.contains("tv--view-3d")) applyPaneWidth();
      });
      [nodes.left, nodes.flyout].forEach(function (n) { if (n) gridNeighbours.observe(n); });
    }
    wireDivider(nodes.sideDivider, { kind: "pane" });
    state.previewHeight = VA.readStoredPreviewHeight(widthStore());
    applyPreviewHeight();
    wireDivider(nodes.detailDivider, { kind: "preview", axis: "y" });
    state.paneView = (typeof window !== "undefined" && window.location &&
        VA.parsePaneViewParam(window.location.search)) ||
      VA.readStoredPaneView(widthStore()) || VA.DEFAULT_PANE_VIEW;
    state.navWidth = VA.readStoredNavWidth(widthStore());
    applyNavWidth();
    state.formWidth = VA.readStoredFormWidth(widthStore());
    applyFormWidth();
    wireDivider(nodes.navDivider, { kind: "nav" });

    // The remembered width is the reader's PREFERENCE, kept as chosen (only
    // its own min/max applied -- a room of 0 is "no layout to go on"): at
    // boot the page has not loaded what it will show, so a clamp against this
    // first layout would bake in a page the reader is not on. Each page fits
    // it when the pane opens or follows (refitPane).
    flyoutWanted = VA.readStoredFlyoutWidth(widthStore(), 0, 0);
    state.flyoutWidth = flyoutWanted === null ? null
      : VA.clampFlyoutWidth(flyoutWanted, roomBesideFlyout(), graphNeed());
    applyFlyoutWidth();
    wireFlyoutDivider();

    // ONE handle (handoff the_scene_pane_is_one_flyout_that_reads_over_http):
    // the seam's tab opens the pane on whatever is selected -- no row needed --
    // and the chevron on the pane's own divider closes it. The tab is rendered
    // only where the mount probe passed (syncPaneHandle), so a page that
    // cannot embed the annotator shows nothing about it.
    if (nodes.paneHandle) nodes.paneHandle.onclick = function () { openPane(); };
    if (nodes.flyoutCollapse) {
      nodes.flyoutCollapse.onclick = function () { nodes.flyout.close(); };
      // A press on the chevron is a click, never the start of a resize drag
      // on the divider it sits in.
      nodes.flyoutCollapse.onpointerdown = function (event) {
        if (event && event.stopPropagation) event.stopPropagation();
      };
    }
    // The ONE seam every close path goes through. Not the button's handler:
    // `.close()` is also reachable from anywhere else that holds the element,
    // and a page left shifted with no panel on it would be a layout with no
    // way back. `display: none` and a margin both reverse exactly, so this is
    // the whole of "closing restores whatever it covered".
    nodes.flyout.addEventListener("close", function () {
      document.body.classList.remove("flyout-open");
      applyPaneView();
      repaintToolbar();
      // The scene's tree leaves the nav, and the structure with it; where the
      // reader had it scrolled comes back with it (launchAnnotate). Its folds
      // are state.navOpen's and stay as they were.
      sceneTree = null;
      closeFeatureForm(true);
      structScroll = nodes.navtree ? nodes.navtree.scrollTop : null;
      paneWasOpen = false;
      renderNav();
      // Closed is remembered as firmly as open: the pane stays where the
      // reader left it, either way, across a reload.
      VA.writeStoredFlyoutOpen(widthStore(), false);
      paneFollowed = null;
      clearPaneHover();
      // An anchor the pointer was on has gone with the scene.
      setHovered(null, "scene");
      syncPaneHandle();
      // The scene is told everything again on reopen.
      sceneModelPosted = null;
      sceneSelectPosted = null;
      sceneInspectHeld = null;
    });
    wirePageHover();
    wireNavPointer();
    wirePaneState();
    wireFormKeys();
    wireMenus();
    wirePreviewRelease();
    wireFitKey();

    // Probe for the sibling annotate mount (study_3d_flyout, feature 3) in
    // parallel with the transport probe below — measured, never assumed, and
    // the affordances upgrade in place when it lands after the first paint.
    // fetch is BOUND (native fetch brand-checks its receiver; the
    // viewer_http_transport lesson's own bug) and absent fetch reads as
    // "cannot probe" inside probeAnnotateMount itself.
    VA.probeAnnotateMount(
      typeof fetch === "function" ? fetch.bind(window) : null,
      window.location.protocol
    ).then(function (mounted) {
      if (mounted === state.annotateMount) return;
      state.annotateMount = mounted;
      render();
      // A pane the reader left open reopens -- on whatever this boot
      // selected, through the same rule a selection change uses.
      if (mounted && VA.readStoredFlyoutOpen(widthStore())) openPane();
      openWantedPane();
    });

    // The legend and the worksheet are both <dialog>s now (deliverable 2):
    // neither participates in the flex column that the DAG pane lives in, so
    // opening either can never shrink it. `showModal`/`close` are the whole
    // wiring; `state.showWorksheet` still tracks open/closed for the button's
    // own label, kept in step by the dialog's native `close` event so an Esc
    // or a backdrop click (either closes a <dialog>) does not leave it stale.
    nodes.legendToggle.onclick = function () { nodes.legendDialog.showModal(); };
    nodes.legendClose.onclick = function () { nodes.legendDialog.close(); };

    nodes.worksheetToggle.textContent = "Show worksheet";
    nodes.worksheetToggle.onclick = function () {
      state.showWorksheet = true;
      nodes.worksheetDialog.showModal();
    };
    nodes.worksheetClose.onclick = function () { nodes.worksheetDialog.close(); };
    nodes.worksheetDialog.addEventListener("close", function () {
      state.showWorksheet = false;
    });

    // The DAG normalizes itself into the window's height
    // (viewer_dag_spine_layout), which it measures at paint time -- so a
    // window that changes size after a paint leaves the picture fitted to a
    // viewport that no longer exists. Re-paint on resize, once things have
    // settled: WHICH rows are on screen never changes, only how tall their
    // slots are, so this is a render() like the density and length-mode
    // toggles are, never a rewind().
    //
    // The widths are re-clamped AT ONCE, in the event itself; only the paint
    // waits. A timer is a promise about when nothing else is running, and on a
    // cold page the 3D scene's own re-render at the new size held the main
    // thread for ~3 s, so a clamp behind the debounce left the map's region 0
    // wide for ~4 s. Clamped in the event, the scene's ResizeObserver sees
    // the final width and draws once, at that width.
    if (window.addEventListener) {
      var resizeTimer = null;
      window.addEventListener("resize", function () {
        applyPaneWidth();
        // The 3D view is clamped on load and on every open; a window that
        // shrinks under it needs the same clamp, or it keeps its pixel width
        // and the map's region is left 0 wide. Measured AFTER the grid's
        // column is re-applied (roomBesideFlyout reads it).
        if (nodes.flyout && nodes.flyout.open) refitPane();
        if (resizeTimer) window.clearTimeout(resizeTimer);
        resizeTimer = window.setTimeout(function () {
          resizeTimer = null;
          render();
        }, 150);
      });
    }

    // ?mock=1 gives a UI tour with no folder grant and no disk access at all —
    // the same escape hatch both retired pages had, now over one merged
    // fixture (mockFixture, below) so the tour demonstrates both modes.
    var mock = /[?&]mock=1\b/.test(window.location.search);

    // The inbound deep-link contract (apps/viewer/README.md documents it for
    // the sibling repo that consumes it): selection params, parsed once here
    // and applied by the first load(). Composes with ?mock=1 — mock picks the
    // dataset, these pick the selection within it.
    pendingDeepLink = VA.parseDeepLink(window.location.search);
    // ?pane=1 -- the old annotator page's redirect (annotate/commands.js's
    // AA.shellUrl): open the 3D pane on whatever the link selected, once the
    // selection is applied and the mount is known.
    paneWanted = /[?&]pane=1(&|$)/.test(window.location.search);
    // ?pose=<angle> -- a kinematic page's pose, as the measure there (the
    // blade angle), applied once the study it is a pose of is known.
    poseWanted = VA.parsePoseParam(window.location.search);
    sheetWanted = VA.parseSheetParam(window.location.search);

    chooseAdapter(mock).then(function (picked) {
      adapter = picked.adapter;
      transportKind = picked.kind;

      if (!adapter) {
        // Two very different no-adapter states, and only one of them is an
        // error. UNPUBLISHED is a served page whose origin publishes no data:
        // nothing is broken and there is nothing the reader can do, so the
        // banner states it in one sentence (views/banner.js) and this adds
        // no alarm on top. The other — file:// in a browser with no File
        // System Access API — genuinely is a dead end, and says so.
        if (transportKind !== VA.TRANSPORT.UNPUBLISHED) {
          state.error = "This browser cannot open a local folder — the viewer " +
            "needs Chrome or Edge. ?mock=1 still runs a demo.";
        }
        return;
      }

      // A click outside both the triggers and the popover closes it. Clicks
      // INSIDE must survive — handing you a link to the full reference is the
      // point. The 300 ms guard is what stops the very click that opened the
      // popover from closing it again: a click on a trigger can arrive with
      // target == body when the popover moved under the pointer mid-gesture.
      document.addEventListener("click", function (event) {
        if (!openTrigger || !event || !event.target) return;
        if (new Date().getTime() - openedAt < 300) return;
        var target = event.target;
        if (String(target.className || "").indexOf("crop-trigger") !== -1) return;
        // The hover-card triggers (chips, component cells) share the same
        // survival rule as the crop trigger: a click on one opens/re-opens,
        // never closes.
        if (String(target.className || "").indexOf("cardtrig") !== -1) return;
        if (nodes.crop.contains && nodes.crop.contains(target)) return;
        hideCrop();
      });
      // Escape closes an open popover; with none open it lets go of the
      // selection (unfreeze), unless something else on the page owns the
      // key right now -- a modal dialog, or an armed pick in the scene. It
      // reads the ONE focus state, not the element form: a body, a part or
      // a joint is selected with no element of its own (VA.focusElementOf),
      // and gating on `state.selection` left exactly those three un-releasable
      // (review of 2026-11-13, B1).
      document.addEventListener("keydown", function (event) {
        if (!event || event.key !== "Escape") return;
        if (nodes.crop && nodes.crop.style.display === "block") { hideCrop(); return; }
        hideCrop();
        if (modalOpen() || form || VA.scenePickArmed(sceneTree)) return;
        if (state.focus.selected) unfreeze();
      });
      // The pointer's own track, for the hover-intent corridor below. Cheap on
      // purpose: two numbers per move, and the only work beyond that happens
      // while a trigger is actually being held back.
      //
      // A move to the SAME coordinates is dropped rather than recorded, and
      // that is not a micro-optimisation: shifting `pointerWas` up to a
      // position identical to `pointerAt` leaves a zero vector, and
      // VA.pointerHeadsFor correctly refuses to guess a direction from one --
      // so the whole corridor goes dead. Two things produce that pair. A
      // browser emits repeat mousemoves at rest; and any harness that calls
      // VA.bootTopology() a second time (every real-data probe in tests/ does,
      // to install fixtures) registers a SECOND copy of this listener, whose
      // run immediately overwrites the first's reading with its own. Measured
      // 2026-09-16 in tests/debug_hover_deslop.mjs, where it made hover intent
      // untestable from a probe.
      document.addEventListener("mousemove", function (event) {
        var x = event.clientX, y = event.clientY;
        if (pointerAt && pointerAt.x === x && pointerAt.y === y) return;
        pointerWas = pointerAt;
        pointerAt = { x: x, y: y };
        if (deferredOpen && VA.pointerInside(pointerAt, cardBox())) {
          // The pointer got where it was going. The card it reached wins and
          // the trigger it crossed on the way never opens at all.
          cancelDeferred();
        }
      });

      state.connection = picked.state;
      return picked.state === VA.STATE.READY ? load() : null;
    }).catch(function (err) {
      state.error = String(err && err.message || err);
    }).then(function () {
      bootLoaded = true;
      state.loading = false;
      render();
      openWantedPane();
    });
  }

  // The pane a ?pane=1 link asked for: once, when both the selection (boot's
  // load) and the annotate mount are in.
  function openWantedPane() {
    if (!paneWanted || !bootLoaded || !state.annotateMount) return;
    paneWanted = false;
    openPane();
  }

  // The load-time transport probe (viewer_http_transport, deliverable 2):
  // served mode is tried FIRST whenever the page is not on file:// — a served
  // origin answering either of storage/http.js's candidates needs no folder
  // grant at all, unlike FSA.
  //
  // The decision itself is VA.chooseTransport (storage/adapter.js), not
  // inlined here: what happens when the served probe FAILS depends on the
  // page's origin, not on this page, and it is the half worth testing without
  // a browser. All this function adds is ?mock=1 — which short-circuits both
  // transports, because the tour reads a fixture and touches no disk at all.
  function chooseAdapter(mock) {
    if (mock) {
      var memory = new VA.MemoryAdapter(mockFixture());
      return memory.init().then(function (connState) {
        return { adapter: memory, kind: VA.TRANSPORT.MOCK, state: connState };
      });
    }
    // No `hostname`: this page passes the protocol ONLY, so the picker is
    // offered on file:// and nowhere else -- unchanged from
    // viewer_transport_honest_hosted. That is deliberate, not an omission
    // (chooseTransport's own comment): the viewer's legitimate local page IS
    // file://, since it is built to run by double-click, so it needs no
    // loopback carve-out the way apps/annotate/ does. Whether a loopback
    // viewer page with a failing probe should offer the picker rather than
    // saying "not published on this site" is a real open question, filed as
    // ISSUE_20260915_viewer_says_unpublished_on_a_loopback_origin_it_could_
    // offer_a_picker_for rather than decided here.
    return VA.chooseTransport({
      protocol: window.location.protocol,
      http: VA.HttpAdapter.isSupported() ? new VA.HttpAdapter() : null,
      fsa: VA.FsaAdapter.isSupported() ? new VA.FsaAdapter() : null,
    });
  }

  function mockFixture() {
    var t = VA.demoTopologyFixture();
    var s = VA.demoFixture();
    // `t` already re-expresses `demo_joint` (VA.demoTopologyFixture's own
    // comment: its three crop_keys address exactly that stack's entries), so
    // demo_joint is correctly COVERED — it appears nested under its topology
    // in the nav tree (VA.navTree, topology.js), not hidden and not a second
    // top-level leaf. A second copy of the same rich fixture, under an id no
    // topology's crop_key names, gives the tour (and the browser tier) a real
    // LOOSE stack too, as a top-level leaf — the shape the real repo is in
    // today: one stack a topology re-expresses, most that no topology does.
    var looseId = "demo_joint_standalone";
    var looseStack = Object.assign({}, s.results.stacks[0], { id: looseId });
    var looseCrops = (s.crops && s.crops.by_stack && s.crops.by_stack.demo_joint) || {};
    var byStack = Object.assign({}, (t.crops || {}).by_stack);
    byStack[looseId] = looseCrops;
    return {
      startState: VA.STATE.READY,
      topologies: t.topologies,
      results: Object.assign({}, s.results, { stacks: [s.results.stacks[0], looseStack] }),
      crops: {
        by_stack: byStack,
        summary: (s.crops || {}).summary,
        built_at: (s.crops || {}).built_at,
        provenance: (s.crops || {}).provenance,
      },
      images: Object.assign({}, t.images || {}, s.images || {}),
      texts: s.texts,
      kinematic: VA.demoKinematicFixture(),
    };
  }

  function load() {
    imageCache = {};
    state.loading = true;
    return settleLoading(Promise.all([
      adapter.readTopologies(), adapter.readCrops(), adapter.readResults(),
      // Every adapter implements it (storage/adapter.js); the guard is for a
      // test's hand-built fake, which may predate it and should read as "not
      // built" rather than throw.
      typeof adapter.readKinematic === "function"
        ? adapter.readKinematic() : Promise.resolve(null),
      // The feature-identity projection, where the transport reaches one;
      // null is "nothing bound", never an error (storage/adapter.js).
      typeof adapter.readIdentityProjection === "function"
        ? adapter.readIdentityProjection().catch(function () { return null; })
        : Promise.resolve(null),
      // ...and the LOG, which wins wherever it is reached: the projection is
      // the last rebuild's snapshot, the log is every event written since
      // (identity_fold.js folds it here, the page's own copy of the fold).
      typeof adapter.readIdentityLog === "function"
        ? adapter.readIdentityLog().catch(function () { return null; })
        : Promise.resolve(null),
      // The model's hit-list; null is "none built", and the nav offers no
      // Checklist then.
      typeof adapter.readModelReview === "function"
        ? adapter.readModelReview().catch(function () { return null; })
        : Promise.resolve(null),
    ]).then(function (all) {
      state.topologies = all[0];
      state.crops = all[1];
      state.stacksResults = all[2];
      state.kinematic = all[3] || null;
      state.review = all[6] || null;
      var identity = VA.identityFromSources(all[5], all[4], null,
        (state.topologies && state.topologies.topologies) || null);
      state.identity = identity.projection;
      state.installedMeshes = identity.installedMeshes;
      // One model object per topology, built here and only here.
      state.models = VA.buildModels(state.topologies, state.identity);

      // Apply the inbound deep link against the data just read — ids are
      // validated by VA.resolveDeepLink, and whatever it could not resolve
      // becomes a banner notice while the defaults below still apply.
      if (pendingDeepLink) {
        var linked = VA.resolveDeepLink(pendingDeepLink, state.topologies,
          state.stacksResults, state.kinematic);
        pendingDeepLink = null;
        state.deepLinkNotices = linked.notices;
        if (linked.mode === "kinematic") {
          selectKinematic(linked.kinematicId);
          setSelected(linked.selection
            ? VA.focusEntityOf(currentModel(), linked.selection.kind, linked.selection.id) : null);
          if (poseWanted !== null) {
            setPose(VA.kinematicPoseOfMeasure(
              VA.findKinematicStudy(state.kinematic, linked.kinematicId), poseWanted));
          }
        } else if (linked.mode === "topology") {
          selectTopology(linked.topologyId);
          state.studyId = linked.studyId;
          state.reviewFilter = linked.reviewFilter || null;
          setSelected(linked.selection
            ? VA.focusEntityOf(currentModel(), linked.selection.kind, linked.selection.id) : null);
        } else if (linked.mode === "stack") {
          selectStack(linked.stackId);
          state.selectedRowId = linked.elementId;
        }
      }

      var stillValid = state.mode === "kinematic"
        ? VA.findKinematicStudy(state.kinematic, state.kinematicId)
        : state.mode === "topology"
          ? VA.findTopology(state.topologies, state.topologyId)
          : VA.findStack(state.stacksResults, state.selectedStackId);
      if (!stillValid) {
        // The model the reader last opened, else the projection's first
        // (VA.bootModel); a deep link above has already won.
        var model = VA.bootModel(state.topologies, VA.readStoredModel(widthStore()));
        if (model) {
          selectTopology(model);
        } else {
          var loose = VA.looseStacks(state.topologies, state.stacksResults);
          if (loose.length) selectStack(loose[0].id);
        }
      }
      return Promise.all([loadWorksheet(), loadDetailImage()]);
    }));
  }

  // `promise`, with state.loading cleared however it settles.
  function settleLoading(promise) {
    return promise.then(function (value) {
      state.loading = false;
      return value;
    }, function (err) {
      state.loading = false;
      throw err;
    });
  }

  // Nothing read yet, and a read still to come: the page says nothing.
  function waiting() {
    return VA.isWaiting(state);
  }

  // The shell hidden while waiting (topology.css's html.page-waiting): from
  // boot, before the first paint, and at every paint after.
  function markWaiting() {
    var page = typeof document !== "undefined" ? document.documentElement : null;
    if (page && page.classList) page.classList[waiting() ? "add" : "remove"]("page-waiting");
  }

  // --- selection: topology mode ---------------------------------------------

  function selectTopology(topologyId) {
    // A count's filter is this model's, chosen again on another.
    if (state.topologyId !== topologyId) state.reviewFilter = null;
    state.mode = "topology";
    state.topologyId = topologyId;
    VA.writeStoredModel(widthStore(), topologyId);
    // A study id from the previous topology means nothing on this one, and a
    // selection pointing at its nodes means less than nothing — an id that
    // happens to exist in both would show the wrong element under the right
    // name.
    state.studyId = null;
    state.detailImage = null;
    // The tree's folds, its hidden parts and its selection are this model's;
    // another model starts from the defaults.
    state.navOpen = {};
    state.hiddenParts = {};
    setSelected(null);
  }

  // --- the ONE selection and the ONE hover (one_selection_one_hover_and_
  // leaders_off, 2026-11-10) --------------------------------------------------
  //
  // Until 2026-11-10 selection had five writers and two copies
  // (`state.selection`, the element, and `state.selectedFeature`, the row the
  // faces layer sat under) and hover had three mechanisms (the DAG's own
  // `hot` state, VA.lightTopoKeys from the tree and the scene, and three
  // Preview keys by source), two of which a full repaint cleared. Now:
  //
  //   state.focus.selected   one model entity or null  -- setSelected()
  //   state.focus.hovered    one model entity or null  -- setHovered()
  //
  // and applyFocus() lights every surface from the two: the DAG and the grid
  // (VA.lightTopoKeys over VA.focusElementKeysOf), the tree (VA.lightNavTree
  // over VA.focusNavRowsOf; the selected rows are drawn lit by the nav's own
  // render), the Preview (the hovered element, else the frozen one), the 3D
  // scene (syncPaneHover: the commands the pane answers) and the leaders
  // across the seam. It runs on every change and after every paint, so a
  // repaint loses nothing. Each surface can SET it: the tree's rows
  // (onNavFeature, onNavInterface, onNavHover), the DAG's and the grid's
  // marks (ctx.onSelect, ctx.onHot), the scene's anchors (onScenePick, the
  // hover message) and the pane's own rail (followScenePick). The pane is
  // told by message (`model select node`, `highlight`, `hover`, a rail
  // `activate`) and answers by message; what it keeps of its own is the
  // lesson's to list.
  function setSelected(entity) {
    var model = currentModel();
    // A new selection is the reader moving on from a Sign left open.
    reviewSigning = null;
    reviewDraft = null;
    state.focus.selected = entity || null;
    state.selection = VA.focusElementOf(model, entity);
    // Select REVEALS, and only the selected row (2026-11-22, the_tree_sits_
    // beside_the_3d_canvas_and_holds_still, rule 2): the folds on the path to
    // its row -- or, where this grouping lists no row for it, to the rows of
    // what it owns -- open, nothing else opens and nothing closes; after the
    // paint the row is scrolled to only if it is off screen, by the least
    // that shows it (revealLitRows). Hover opens nothing.
    if (entity && model) {
      VA.navSelectionPaths(VA.navPlan(model, state), model, entity).forEach(function (path) {
        path.forEach(function (key) { state.navOpen[key] = true; });
      });
      revealPending = true;
    }
  }

  // Select, fetch the element's image, paint.
  function selectEntity(entity) {
    setSelected(entity);
    loadDetailImage().then(render);
  }

  // A DAG mark, a grid row, a scene anchor, a part's or a body's container:
  // an element, selected as the entity it is.
  function selectElement(kind, id) {
    selectEntity(VA.focusEntityOf(currentModel(), kind, id));
  }

  // The selected feature's id, or null: the row whose body is open by default.
  function selectedFeatureId() {
    var sel = state.focus.selected;
    return sel && sel.kind === VA.FOCUS_KINDS.feature ? sel.id : null;
  }

  // Which surface set the hover ("dag", "tree", "scene", "page"): a set from
  // any surface wins (one pointer, one hover); a clear counts only from the
  // surface that set it, so a leave on one surface never takes down what
  // another has just lit.
  var hoverSource = null;

  function setHovered(entity, source) {
    if (!entity) {
      if (!state.focus.hovered) return;
      if (hoverSource && source && hoverSource !== source) return;
      state.focus.hovered = null;
      hoverSource = null;
    } else {
      if (VA.sameFocus(entity, state.focus.hovered) && hoverSource === source) return;
      state.focus.hovered = entity;
      hoverSource = source || null;
    }
    applyFocus();
  }

  // The hovered element's key (`node|<id>`, `edge|<id>`), or null: what the
  // Preview shows over the frozen element.
  function hoveredElementKey() {
    var el = VA.focusElementOf(currentModel(), state.focus.hovered);
    return el ? VA.elementKey(el.kind, el.id) : null;
  }

  // A paint rebuilt the DAG, the grid and the tree, and the new element under
  // a resting pointer fires no mouseenter -- nor does the old one fire a
  // mouseleave once it is gone. So after a paint the hover is kept only
  // where the pointer still is: what is under its last position (pointerAt,
  // the popover corridor's mousemove) is asked which entity it is, and a
  // hover on anything else is let go of. The scene is not repainted by this
  // page and keeps its own; a pointer that never moved has hovered nothing.
  function revalidateHover() {
    var h = state.focus.hovered;
    if (!h || hoverSource === "scene") return;
    var under = pointerAt && typeof document !== "undefined" && document.elementFromPoint
      ? document.elementFromPoint(pointerAt.x, pointerAt.y) : null;
    if (VA.sameFocus(entityUnder(under), h)) return;
    state.focus.hovered = null;
    hoverSource = null;
  }

  // The entity a page node is part of: a tree row's (body, part, feature,
  // interface, joint), or a DAG mark's / grid row's element as the entity it
  // is. Null for anything else -- a heading, a study row, a rail's hit path.
  function entityUnder(node) {
    if (!node || !node.closest) return null;
    var row = node.closest("[data-nav-kind][data-nav-id]");
    if (row && node.closest("#navtree")) {
      var kind = row.getAttribute("data-nav-kind");
      return VA.FOCUS_KINDS[kind] ? { kind: kind, id: row.getAttribute("data-nav-id") } : null;
    }
    // A map element is the entity it is drawn as (views/map.js).
    var mapEl = node.closest("[data-map-kind][data-map-id]");
    if (mapEl) {
      var mapKind = mapEl.getAttribute("data-map-kind");
      return VA.FOCUS_KINDS[mapKind] ? { kind: mapKind, id: mapEl.getAttribute("data-map-id") } : null;
    }
    // A leader's hit path is wired bare (no row kind): it is its node's.
    var leader = node.closest("[data-leader-id]");
    if (leader) return VA.focusEntityOf(currentModel(), "node", leader.getAttribute("data-leader-id"));
    // A part's or a body's container: its field, block or name on the DAG,
    // its bracket in the grid.
    var part = node.closest("[data-part], [data-block], [data-part-name]");
    if (part) {
      return VA.focusEntityOf(currentModel(), VA.FOCUS_KINDS.part, part.getAttribute("data-part") ||
        part.getAttribute("data-block") || part.getAttribute("data-part-name"));
    }
    var body = node.closest("[data-body]");
    if (body) return VA.focusEntityOf(currentModel(), VA.FOCUS_KINDS.body, body.getAttribute("data-body"));
    var brace = node.closest("[data-brace-kind]");
    if (brace) {
      return VA.focusEntityOf(currentModel(), brace.getAttribute("data-brace-kind"),
        brace.getAttribute("data-brace-entity"));
    }
    var mark = node.closest("[data-row-kind][data-id]");
    if (!mark) return null;
    var el = VA.parseElementKey(VA.elementKey(mark.getAttribute("data-row-kind"), mark.getAttribute("data-id")));
    return el ? VA.focusEntityOf(currentModel(), el.kind, el.id) : null;
  }

  function applyFocus() {
    var model = currentModel();
    // The one resolver's two tiers (VA.focusLightOf), in each surface's
    // terms: element and container keys for the DAG and the grid, row keys
    // for the tree, ids for the scene (syncPaneHover's `light`).
    if (VA.lightTopoKeys) VA.lightTopoKeys(VA.focusElementKeysOf(model, state.focus.hovered));
    // ...and the map, by entity (views/map.js).
    if (VA.lightMap) VA.lightMap(model, state.focus.hovered);
    if (VA.lightNavTree && nodes.navtree) VA.lightNavTree(nodes.navtree, model, state.focus.hovered);
    followHoverInPreview();
    syncPaneHover();
    syncSceneInspect();
  }

  // The open model's ONE model object (model.js), or null before the
  // projection is read or on a projection built without the model block.
  function currentModel() {
    return (state.models && state.models[state.topologyId]) || null;
  }

  // --- selection: stack mode -------------------------------------------------

  function selectStack(stackId) {
    state.mode = "stack";
    state.selectedStackId = stackId;
    state.selectedRowId = null;
    state.detailImage = null;
  }

  // --- selection: kinematic mode ---------------------------------------------

  // A kinematic study is a lit subset of its topology's one model
  // (2026-10-26), so its page has the topology open underneath it: the DAG
  // draws `state.topologyId`, and a selection on the page is an element of
  // that topology. No chain study is selected -- the lit set is the
  // kinematic study's own (VA.kinematicLitSet).
  function selectKinematic(studyId) {
    var study = VA.findKinematicStudy(state.kinematic, studyId);
    if (state.kinematicId !== studyId) {
      state.kinematicStop = null;
      state.kinematicPose = null;
      stopPlay();
    }
    state.mode = "kinematic";
    state.kinematicId = studyId;
    state.topologyId = study ? study.topology : null;
    VA.writeStoredModel(widthStore(), state.topologyId);
    setSelected(null);
    state.studyId = null;
    state.detailImage = null;
  }

  function selectStackRow(rowId) {
    state.selectedRowId = rowId;
    loadDetailImage().then(render);
  }

  // --- the nav tree's three handlers -----------------------------------------
  //
  // views/nav.js renders one tree over both projections; these three are the
  // whole of what a click on it does. onNavStudy takes the topology id
  // alongside the study id (not just the study, the way the retired <select>
  // could get away with) because the nav can jump to a study belonging to a
  // DIFFERENT topology than the one currently open in one click, which two
  // separate selects never had to handle — they only ever offered studies of
  // the topology already picked.

  // No click may leave the page wedged (deliverable 1,
  // viewer_nav_wedge_and_classic_retirement). Every nav handler moves `state`
  // FIRST and then awaits a worksheet read, so a rejected read with no catch
  // strands the page in the state it just moved to with no repaint at all --
  // the picture on screen is the node you clicked away from, the nav's
  // highlight is nowhere, and the only way out is F5. That is the same bug
  // shape as the 2026-09-09 silently-empty-DAG incident (render()'s own
  // comment names it), which was fixed for onReload and not here.
  //
  // So: whatever happens to the read, the page repaints. The paint is the
  // handler's own (a respine transition, or a plain render in stack mode) on
  // success, and always a plain render on failure -- animating INTO an error
  // would be a quarter-second of the page pretending the click worked.
  //
  // `state.worksheetText` is cleared rather than left alone, for the same
  // reason the banner is written: loadWorksheet() only ASSIGNS on success, so
  // the previous node's worksheet would otherwise still be sitting in the
  // dialog under this node's title.
  //
  // The read is called from INSIDE the try, not handed in as a promise: an
  // adapter whose readText throws before it ever returns one would otherwise
  // unwind straight out of the click handler, which is the wedge this exists
  // to stop, reached by a different door.
  //
  // WHICH adapters those are, narrowed 2026-09-16 from "a null adapter, an
  // unready handle -- VA.requireReady throws", which overstated the door in
  // both halves. FsaAdapter.readText and HttpAdapter.readText are `async`, so
  // a requireReady throw in either arrives as a REJECTION and is caught by the
  // handler below rather than by this try. The two that can throw
  // synchronously are the non-async ones: MemoryAdapter (requireReady, on an
  // unready handle) and NodeFsAdapter (whose `_io.readText` is a synchronous
  // filesystem read). A null `adapter` would throw as well, but boot() returns
  // before any nav row renders without one. So the guard is defence in depth
  // through a narrower door than it claimed -- kept, because those two doors
  // are real and the cost is one `try`. No tier reaches it today.
  function navigate(paint) {
    var pending;
    try {
      pending = loadWorksheet();
    } catch (err) {
      navFailed(err);
      return;
    }
    pending.then(function () {
      // A read that worked retires the banner a previous failure wrote. The
      // banner has no dismiss control, so an error left standing after the
      // page has demonstrably recovered is a sentence the reader cannot get
      // rid of -- and it would be sitting over a node it was never about.
      // Same rule as gesture() and the banner's own onReload.
      state.error = null;
      paint();
    }, navFailed);
  }

  function navFailed(err) {
    state.worksheetText = null;
    state.error = String(err && err.message || err);
    render();
  }

  function onNavTopology(topologyId) {
    selectTopology(topologyId);
    navigate(rewind);
  }

  // --- the hit-list in the grid (views/checklist.js, the_grid_is_the_
  // checklist) ----------------------------------------------------------------

  var reviewWriter = null;
  // The element key whose Sign is open in the Preview, or null: while it is,
  // the Preview stays on that row whatever the pointer crosses (previewKey).
  var reviewSigning = null;
  // What Sign holds so far for one element key ({key, answers, verdict,
  // text}): kept across a repaint of the Preview, dropped when the selection
  // moves or the sign-off is written.
  var reviewDraft = null;

  // A count over the model's grid chosen, or chosen again to show every row.
  function onReviewFilter(key) {
    state.reviewFilter = key && VA.REVIEW_FILTERS[key] ? key : null;
    writeReviewUrl();
    rewind();
  }

  // The filter's address, kept in the URL while it is on.
  function writeReviewUrl() {
    if (typeof window === "undefined" || !window.history || !window.history.replaceState ||
        !window.location) return;
    var search = VA.reviewSearch(window.location.search, state.reviewFilter,
      state.mode === "topology" ? state.topologyId : null);
    if (search === window.location.search) return;
    try {
      window.history.replaceState(window.history.state, "",
        window.location.pathname + search + (window.location.hash || ""));
    } catch (err) {
      // A page that cannot rewrite its URL (file://, a sandbox) still filters.
    }
  }

  // What the grid lists besides the walk's edges (VA.gridPlan's `extra`):
  // the hit-list's features -- every one on the model's page, the chain's
  // on a chain study's, the lines a kinematic study's rows stand on there --
  // and, on the model's page, the count filter.
  function gridRowsFor(reviewIdx, topoProj, study, kinematicStudy) {
    if (!reviewIdx) return null;
    var featureKeep = null;
    if (kinematicStudy) {
      featureKeep = function (line) {
        return (line.rows || []).some(function (r) { return r.study === kinematicStudy.id; });
      };
    } else if (study) {
      var lit = VA.studyLitSet(study, topoProj);
      featureKeep = function (line) { return !!(lit && lit.nodes && lit.nodes[line.element]); };
    }
    var filter = !study && !kinematicStudy ? state.reviewFilter : null;
    var keep = filter ? function (kind, id) {
      var line = reviewIdx.lineOf(kind, id);
      return !!line && VA.reviewFilterKeeps(filter, reviewIdx.folded[line.id]);
    } : null;
    return { features: reviewIdx.features(featureKeep), keep: keep };
  }

  // The event is built at the press, from what was pressed, and refused there
  // (an unanswered question, a verdict its answers contradict) before the
  // folder is asked for or read; the writer only numbers it.
  function signLine(line, form) {
    if (!reviewWriter) reviewWriter = new VA.ReviewWriter();
    var evidence = [line.crop ? { crop: line.crop } : { note: "the grid row as shown" }];
    var pressed;
    try {
      pressed = VA.buildReviewEvent({
        eventId: "review-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 8),
        seq: 1, createdAt: new Date().toISOString().slice(0, 19) + "+00:00",
        recordedBy: VA.reviewHumanActor(VA.CONFIG.reviewer),
        topologyId: state.topologyId, line: line, answers: form.answers, verdict: form.verdict,
        what: form.what, question: form.question, evidence: evidence, supersedes: form.supersedes,
      });
    } catch (err) {
      return Promise.reject(err);
    }
    var draft = reviewDraft;
    return reviewWriter.write(line.id, function (seq) {
      return Object.assign({}, pressed, { seq: seq });
    }).then(function (written) {
      state.review = { checklist: state.review.checklist,
                       log: { schema: VA.REVIEW_LOG_SCHEMA, files: written.files, events: written.events } };
      // The Sign this press came from closes; one the reader has moved on
      // to since is left as it is.
      if (reviewDraft === draft) {
        reviewSigning = null;
        reviewDraft = null;
      }
      render();
    });
  }

  function onNavStudy(topologyId, studyId) {
    // From another topology, or from a kinematic study's page -- which has
    // the topology open under it, so the id alone would match.
    if (state.mode !== "topology" || state.topologyId !== topologyId) {
      selectTopology(topologyId);
    }
    state.studyId = studyId || null;
    // Selecting a study drops the grid to the chain's rows. A study that
    // REFUSED has no chain, so it leaves the grid exactly as it was -- and
    // that is the same condition views/topology.js's `marking` tests, not a
    // second rule here.
    setSelected(null);
    state.detailImage = null;
    redrivePaneAfter(rewind);
  }

  // A navigation click, then the pane re-driven whether or not the paint ran
  // (a paint of the same view, and followSelection consumes
  // the flag only when it does).
  function redrivePaneAfter(paint) {
    forcePaneFollow = true;
    navigate(paint);
    if (forcePaneFollow) followSelection();
  }

  // A tag chip toggles one value on its axis; the nav and the DAG both read
  // `state.tagFilter` (VA.studyMatchesTags, VA.otherVariantParts), so a repaint
  // is the whole of the effect. Selecting a value never changes which study is
  // open: a study the filter hides stays on screen until the reader leaves it.
  function onNavTag(axis, value) {
    var values = (state.tagFilter[axis] || []).slice();
    var at = values.indexOf(value);
    if (at === -1) values.push(value); else values.splice(at, 1);
    if (values.length) state.tagFilter[axis] = values; else delete state.tagFilter[axis];
    navigate(render);
  }

  // "All · Unbound" on the Parts section: the tree, and only the tree.
  function onNavFilter(value) {
    if (VA.NAV_FILTERS.indexOf(value) === -1) return;
    state.navFilter = value;
    renderNav();
  }

  // "By part · By joint" at the tree's head: the tree, and only the tree.
  function onNavGroup(value) {
    if (VA.NAV_GROUPINGS.indexOf(value) === -1 || value === state.navGroup) return;
    state.navGroup = value;
    renderNav();
  }

  function onNavStack(stackId) {
    selectStack(stackId);
    hideCrop();
    navigate(render);
  }

  // The kinematic section's two rows (views/nav.js's kinematicSection). A
  // study row opens its page; the model row opens the 3D scene in sweep mode
  // on the topology's newest run -- the flyout where the mount probe passed,
  // the annotator in a new tab where it did not (file://, a server without the
  // sibling mount). It does not change what this page shows: the 3D scene IS
  // the model, and there is no page of it here to switch to.
  // A kinematic study's page draws its topology's model with the study's
  // lit set emphasized, so arriving on it from the same topology is a
  // respine like a chain study's (the walk stays; the emphasis moves).
  function onNavKinematic(studyId) {
    selectKinematic(studyId);
    hideCrop();
    redrivePaneAfter(rewind);
  }

  // A row's 3D control: the row's own selection, then the pane opened on it
  // (a pane already open is re-driven by the selection itself). Closing the
  // pane stays the reader's act.
  function onNav3D(select) {
    select();
    if (state.annotateMount && nodes.flyout && !nodes.flyout.open) openPane();
  }

  function onNavKinematicModel(topologyId, runId) {
    var params = { topologyId: topologyId, sweep: runId };
    if (state.annotateMount) {
      launchAnnotate(params);
    } else if (typeof window.open === "function") {
      window.open(VA.annotateLink(params), "_blank", "noopener");
    }
  }

  // --- the model tree's own gestures (the_model_is_derived_once_and_the_
  // left_column_is_its_tree) --------------------------------------------------
  //
  // A fold is the nav's alone: nothing else on the page moves, so only the
  // nav repaints. `open` is what the row showed when it was clicked (views/
  // nav.js passes it), so the reader's choice is the opposite of it.
  //
  // Opening is drawn and then eased open; closing eases shut and is then
  // drawn (navEase, below), so what was under the row is seen going.
  function onNavToggle(key, open) {
    if (open) {
      easeShut(key, function () {
        state.navOpen[key] = false;
        renderNav();
      });
      return;
    }
    state.navOpen[key] = true;
    navEaseOpen = key;
    renderNav();
  }

  // A feature row selects that feature: its node lights on the DAG, in the
  // grid, in the Preview and in the scene. A feature of a node already
  // selected is a new selection of the same element (a node two parts share
  // is one element, two rows).
  //
  // A second click on the same row soon after opens its form. Read here, not
  // as a dblclick: the first click repaints the tree, so the second lands on
  // a new row element, and Chrome counts clicks per element -- no dblclick.
  // Timed by each click's own stamp: the pane shares this thread, and its
  // work after the first click can hold the second click's handler back for
  // longer than a double-click lasts (measured: pressed 1 ms apart, handled
  // 617 ms apart).
  function onNavFeature(featureId, event) {
    var model = currentModel();
    if (!model || !model.feature(featureId)) return;
    var now = (event && event.timeStamp) || (typeof performance !== "undefined" ? performance.now() : Date.now());
    lastFeatureTouched = { fid: featureId, at: now };
    var again = lastFeatureClick && lastFeatureClick.fid === featureId && now - lastFeatureClick.at < VA.NAV_DOUBLE_CLICK_MS;
    lastFeatureClick = again ? null : { fid: featureId, at: now };
    if (again && VA.featureEditable(model, featureId)) {
      openFeatureForm(featureId);
      return;
    }
    selectEntity({ kind: VA.FOCUS_KINDS.feature, id: featureId });
  }

  // An interface row selects the interface: a shared node, or a gap edge.
  function onNavInterface(kind, id) {
    selectEntity({ kind: VA.FOCUS_KINDS.interface, id: id });
  }

  // A body's, a part's or a joint's row selects that entity (everything can
  // be selected, 2026-11-12); the twisty alone folds it.
  function onNavEntity(kind, id) {
    if (!VA.FOCUS_KINDS[kind]) return;
    selectEntity({ kind: kind, id: id });
  }

  // Show or hide a part, or every part of a body, in the 3D scene -- the
  // verbs the sweep rail's checkboxes used (`show` / `hide` by part). Only a
  // part with an installed mesh is ever named; the tree offers the box only
  // for those.
  function onNavVisibility(kind, id, shown) {
    var model = currentModel();
    if (!model) return;
    // A body's box covers every part it carries, an assembly's every part
    // inside it (a_part_may_contain_parts).
    var parts = kind === "body" ? model.allPartsOf(id) : model.subtreeOf(id);
    parts.forEach(function (partId) {
      if (!model.hasMesh(partId)) return;
      if (shown) delete state.hiddenParts[partId];
      else state.hiddenParts[partId] = true;
    });
    renderNav();
    syncSceneVisibility();
  }

  // Resting on a tree row is the one hover: a feature, a part, a body, an
  // interface or a joint (views/nav.js hands the entity), lit everywhere by
  // applyFocus -- the scene's part is syncPaneHover's.
  function onNavHover(target) {
    setHovered(target ? { kind: target.kind, id: target.id } : null, "tree");
  }

  // The one DOM write row density needs: VA.applyRowDensity (topology.js,
  // pure) owns VA.RAIL_METRICS.rowHeight, which the inline row heights and
  // the SVG geometry already read live; this is the other of the "three
  // places" — the CSS variable the grid's paint (padding, borders) reads.
  function applyDensity() {
    var preset = VA.applyRowDensity(state.rowDensity);
    document.documentElement.style.setProperty("--tv-row", preset.rowHeight + "px");
  }

  // The bodies' palette (VA.PALETTES) is one attribute on the document: the
  // DAG, the grid's brackets and the overlay's key all read the same
  // `--tv-body-ink-*`, so one write recolours every place a body is drawn.
  function applyPalette() {
    var root = document.documentElement;
    if (state.dagView.palette && state.dagView.palette !== "bold") {
      root.setAttribute("data-palette", state.dagView.palette);
    } else if (root.removeAttribute) {
      root.removeAttribute("data-palette");
    }
  }

  function currentTopology() {
    return VA.findTopology(state.topologies, state.topologyId);
  }

  function currentStudy() {
    return state.studyId ? VA.findStudy(currentTopology(), state.studyId) : null;
  }

  function currentStack() {
    return VA.findStack(state.stacksResults, state.selectedStackId);
  }

  // A worksheet's own field shape (`worksheet_file`, `worksheet_source`) is
  // identical on a stack projection and a topology projection (each builder's
  // own `worksheet_for`, the same two-rule convention) -- so which projection
  // to read it off is the only thing that depends on mode (deliverable 4,
  // viewer_v2_single_nav).
  //
  // In topology mode that is VA.worksheetSubject rather than the topology
  // itself: the selected study's stack when its chain re-expresses one (its
  // authored sheet lives nowhere else since the fold), otherwise the topology.
  // One function, read by both the fetch below and the toggle in paint(), so
  // the button and the dialog can never disagree about which sheet the page is
  // offering.
  function worksheetSubject() {
    if (state.mode === "kinematic") return null;
    return state.mode === "topology"
      ? VA.worksheetSubject(currentTopology(), currentStudy())
      : currentStack();
  }

  function loadWorksheet() {
    var segments = VA.worksheetSegments(worksheetSubject());
    if (!segments) {
      state.worksheetText = null;
      return Promise.resolve();
    }
    return adapter.readText(segments).then(function (text) {
      state.worksheetText = text;
    });
  }

  // The preview pane renders the crop INLINE, so the image is fetched as soon
  // as a selection changes — in whichever of the two modes is active. Only an
  // edge/element that resolves through `crop_key` (or, in stack mode, an
  // element id directly) has one.
  function loadDetailImage() {
    state.detailImage = null;
    var entry;
    // Both topology-shaped pages select topology elements; stack mode its rows.
    if (state.mode !== "stack") {
      var selection = state.selection;
      if (!selection) return Promise.resolve();
      // An edge's crop is its citation's; a node's, its own size's.
      var index = VA.topologyIndex(currentTopology());
      var thing = selection.kind === "edge" ? index.edges[selection.id]
        : selection.kind === "node" ? index.nodes[selection.id] : null;
      var key = thing && (selection.kind === "edge" ? thing.crop_key : thing.size_crop_key);
      if (!key) return Promise.resolve();
      entry = VA.cropForKey(state.crops, key);
    } else {
      var stackProj = currentStack();
      // A material row resolves to no crop entry here and that is correct:
      // the crop index is keyed by {stack, element}, and a material entry
      // cites a workbook or a drawing note, never a dimension.
      if (!stackProj || !state.selectedRowId) return Promise.resolve();
      entry = VA.cropFor(state.crops, stackProj.id, state.selectedRowId);
    }
    if (entry.status !== "resolved" || !entry.png) return Promise.resolve();
    // A balloon crop names a SECOND image, its parts-list row (the crop index's
    // `companion`), so the pane's fetch is a list rather than one blob. It is
    // awaited alongside the crop: a companion that arrived a paint later would
    // show the pane's "image not on disk" line for an instant on every
    // selection.
    var pngs = [entry.png];
    if (entry.companion && entry.companion.png) pngs.push(entry.companion.png);
    return Promise.all(pngs.map(cacheCropImage)).then(function () {
      state.detailImage = imageCache[entry.png] || null;
    });
  }

  // One PNG into `imageCache`, at most once. A fetch that fails caches `null`,
  // which is the same thing the surfaces read as "no image" — never a retry
  // loop on every repaint.
  function cacheCropImage(png) {
    if (Object.prototype.hasOwnProperty.call(imageCache, png)) {
      return Promise.resolve(imageCache[png]);
    }
    return adapter.readCropImage(png).then(function (image) {
      imageCache[png] = image;
      return image;
    }).catch(function () {
      imageCache[png] = null;
      return null;
    });
  }

  // --- crops: the hover/click popover, shared by both modes' triggers -------
  //
  // Ported verbatim from the retired stack viewer's app.js: every crop-trigger
  // button in this app now — the topology grid's thumbnail (views/topology.js)
  // and the stack view's row trigger (views/stack.js) alike — calls
  // `ctx.onCropShow` / `handlers.onCropShow`, which is this function either way.

  function showCrop(entry, trigger) {
    if (defer(trigger, function () { showCrop(entry, trigger); })) return;
    cancelDeferred();
    openTrigger = trigger;
    openedAt = new Date().getTime();
    var painted = false;
    var paint = function (image) {
      if (openTrigger !== trigger) return;   // a later hover won the race
      VA.renderCrop(nodes.crop, entry, image, VA.CONFIG, hideCrop, imageCache);
      // display first, then measure: offsetHeight is 0 while display is none.
      nodes.crop.style.display = "block";
      // The FIRST placement is unconditional -- the popover has just appeared
      // and has nowhere to be moved from. Every repaint after it is a
      // re-place, and goes through the guards.
      if (painted) replace(trigger); else position(nodes.crop, trigger);
      painted = true;
      // aspect-ratio already reserved the height, but OFFER a re-place once
      // the PNG has settled either way -- a broken image also changes the box.
      // Offer, not do: replace() decides, and declines while the pointer is on
      // the card.
      var img = nodes.crop.querySelector ? nodes.crop.querySelector("img") : null;
      if (img) {
        img.onload = function () { replace(trigger); };
        img.onerror = img.onload;
      }
    };
    if (entry.status !== "resolved" || !entry.png) { paint(null); return; }
    if (Object.prototype.hasOwnProperty.call(imageCache, entry.png)) {
      paint(imageCache[entry.png]);
      return;
    }
    // Paint the frame immediately so the popover never feels laggy, then swap
    // the image in when the blob resolves.
    paint(null);
    // The companion (a balloon crop's parts-list row) is fetched alongside, and
    // each arrival repaints — the same "paint once, repaint as PNGs land" shape
    // showCard below uses, and for the same reason: this popover can name two
    // images now.
    var pngs = [entry.png];
    if (entry.companion && entry.companion.png) pngs.push(entry.companion.png);
    pngs.forEach(function (png) {
      cacheCropImage(png).then(function () { paint(imageCache[entry.png]); });
    });
  }

  function hideCrop() {
    cancelDeferred();
    openTrigger = null;
    nodes.crop.style.display = "none";
  }

  // --- reaching an open popover with the mouse (deliverable 4) --------------
  //
  // Jeff, 2026-09-16: "sometimes the preview pop-up disappears when you try to
  // move the mouse over it, you have to do it just right." Nothing here closes
  // a popover on mouseleave -- see the design note in views/stack.js's
  // cropTrigger, where closing on leave was tried and rejected in 2026-08 --
  // so what the reader was seeing was the card being REPLACED by a trigger
  // crossed on the way to it, or MOVED by a late image. Both are fixed here;
  // the corridor arithmetic itself is VA.pointerHeadsFor (viewer.js), which is
  // where the reasoning and the two constants live.
  //
  // `defer` returns true when the caller should stand down for now. It never
  // drops the open: if the pointer has not reached the card by
  // VA.HOVER_INTENT_MS, the held trigger opens after all, so the worst case of
  // a wrong guess is a card a quarter-second late.

  function cardBox() {
    if (!nodes.crop || !nodes.crop.getBoundingClientRect) return null;
    if (nodes.crop.style.display === "none") return null;
    var box = nodes.crop.getBoundingClientRect();
    return box && box.width ? box : null;
  }

  function cancelDeferred() {
    if (!deferredOpen) return;
    if (deferredOpen.timer && typeof clearTimeout === "function") {
      clearTimeout(deferredOpen.timer);
    }
    deferredOpen = null;
  }

  function defer(trigger, run) {
    // An EXPIRY is the one caller that must never be deferred again, and
    // getting this wrong is not a lost quarter-second -- it is the card never
    // arriving at all (review, 2026-09-16, measured at 4.4s and counting).
    // `held.run()` re-enters showCard/showCrop, which calls straight back into
    // here; `pointerWas`/`pointerAt` are written ONLY by mousemove, so a reader
    // who crossed the trigger and then held still is still carrying the vector
    // that aimed at the open card, and the corridor test would hold the same
    // trigger again, and again. The token is cleared on the way through so it
    // covers exactly one call.
    if (expiring === trigger) {
      expiring = null;
      return false;
    }
    if (!openTrigger || openTrigger === trigger) return false;
    var box = cardBox();
    if (!box) return false;
    if (!VA.pointerHeadsFor(pointerWas, pointerAt, box)) return false;
    if (deferredOpen && deferredOpen.trigger === trigger) return true;
    cancelDeferred();
    var held = { trigger: trigger, run: run, timer: null };
    deferredOpen = held;
    held.timer = setTimeout(function () {
      if (deferredOpen !== held) return;
      deferredOpen = null;
      // The pointer never arrived. Honour the trigger it crossed -- but only
      // while it is still ON it, or a pointer that moved on somewhere else
      // entirely would be handed a card it has left behind.
      if (VA.pointerInside(pointerAt, cardBox())) return;
      var rect = held.trigger.getBoundingClientRect
        ? held.trigger.getBoundingClientRect() : null;
      if (rect && !VA.pointerInside(pointerAt, rect)) return;
      expiring = held.trigger;
      try {
        held.run();
      } finally {
        // Cleared here as well as in defer(), for the path where run() returns
        // before reaching it (a null card, a trigger that has been re-rendered
        // out from under the timer). A token left set would wave the NEXT
        // hover of that same trigger straight past the corridor.
        expiring = null;
      }
    }, VA.HOVER_INTENT_MS);
    return true;
  }

  // Re-place the open popover once one of its images has settled -- but only
  // when it actually needs re-placing. The decision is VA.popoverShouldMove
  // (viewer.js), which is where both guards and their reasoning live; this is
  // the wiring.
  //
  // EVERY re-place after the first paint goes through here, not just the
  // `img.onload` one: showCrop and showCard both re-run their own paint() as
  // each PNG blob resolves, and that path runs on the FIRST hover of every
  // card, which is the common case. Routing only the onload half would have
  // made "a card under the reader's pointer never moves" true of the rare
  // path and false of the usual one (review, 2026-09-16).
  function replace(trigger) {
    if (!nodes.crop || nodes.crop.style.display === "none") return;
    if (!VA.popoverShouldMove(pointerAt, cardBox(),
                              nodes.crop.offsetHeight, placedHeight)) return;
    position(nodes.crop, trigger);
  }

  // --- the hover reference cards (viewer_hover_cards_and_deep_links) ---------
  //
  // Same popover node, same position/close machinery as showCrop above — a
  // card IS a popover, only richer — but a card can name SEVERAL images (an
  // edge card's crop list, a component card's derived thumbnail), so the
  // fetch half paints once immediately out of the cache and repaints as each
  // missing PNG lands, rather than awaiting one blob the way showCrop does.

  function cardPngs(card) {
    var pngs = [];
    var add = function (entry) {
      if (!entry || entry.status !== "resolved") return;
      [entry.png, entry.companion && entry.companion.png].forEach(function (png) {
        if (png && pngs.indexOf(png) === -1) pngs.push(png);
      });
    };
    (card.crops || []).forEach(function (crop) { add(crop.entry); });
    (card.thumbs || []).forEach(function (thumb) { add(thumb.entry); });
    add(card.entry);
    return pngs;
  }

  // The card's own 3D affordance, routed the same way every other one is
  // (handoff annotate_affordances_flyout_and_mesh_gating): the ONE flyout
  // panel where the mount probe passed, a plain new-tab link where it did not
  // (views/cards.js decides which from this). The card closes on launch -- it
  // is hover chrome, and the panel it just opened supersedes it.
  function onCardAnnotate(params) {
    hideCrop();
    launchAnnotate(params);
  }

  function showCard(card, trigger) {
    if (!card) return;
    if (defer(trigger, function () { showCard(card, trigger); })) return;
    cancelDeferred();
    openTrigger = trigger;
    openedAt = new Date().getTime();
    var painted = false;
    var paint = function () {
      if (openTrigger !== trigger) return;   // a later hover won the race
      VA.renderHoverCard(nodes.crop, card, imageCache, VA.CONFIG, hideCrop,
        { mount: state.annotateMount, onAnnotate: onCardAnnotate });
      nodes.crop.style.display = "block";
      // First placement unconditional, every repaint through the guards --
      // see showCrop above, and replace().
      if (painted) replace(trigger); else position(nodes.crop, trigger);
      painted = true;
      // Offer a re-place once each PNG settles either way -- same reasoning,
      // and the same guards, as showCrop's single-image version.
      var imgs = nodes.crop.querySelectorAll ? nodes.crop.querySelectorAll("img") : [];
      Array.prototype.forEach.call(imgs, function (img) {
        img.onload = function () { replace(trigger); };
        img.onerror = img.onload;
      });
    };
    paint();
    cardPngs(card).forEach(function (png) {
      if (Object.prototype.hasOwnProperty.call(imageCache, png)) return;
      if (thumbFetches[png]) return;
      thumbFetches[png] = true;
      adapter.readCropImage(png).then(function (image) {
        imageCache[png] = image;
      }).catch(function () {
        imageCache[png] = null;
      }).then(function () {
        delete thumbFetches[png];
        paint();
      });
    });
  }

  // --- the Preview: hover previews, click freezes (a_preview_pane_replaces_
  // the_hover_popups_and_one_record_backs_every_mark) -------------------------
  //
  // Jeff, 2026-10-29: "a preview pane that shows the details (especially the
  // thumbnail crop for the source) for whatever element is hilighted. Clicking
  // the item then freezes the pane. If you then drag over other elements it
  // momentarily switches to the preview to the thing you're hovering over, but
  // if you don't click, then it returns to the last frozen item when you move
  // the mouse away."
  //
  // What is shown is ONE key: the pane's hovered or focused mark, else the
  // scene's hovered anchor, else the selection -- and the selection IS the
  // freeze (clicking selects; selection lights the chain; one action). The
  // body is the element's record (VA.renderTopoDetail over VA.elementRecords);
  // the head says "Preview" and, while something is frozen, a pin and its name.
  // A hover repaints the Preview and nothing else on the page.
  var preview = null;          // { box, head, body, ctx, records }
  var previewShown = undefined;
  var previewReturn = null;    // the timer that hands the Preview back

  function selectionKey() {
    return state.selection ? VA.elementKey(state.selection.kind, state.selection.id) : null;
  }

  // The one hover's element, else the one selection's (applyFocus).
  function previewKey() {
    return reviewSigning || hoveredElementKey() || selectionKey();
  }

  function mountPreview(ctx) {
    var box = VA.el("section", "detail__preview");
    var head = VA.el("div", "detail__previewhead");
    var body = VA.el("div", "detail__previewbody");
    box.appendChild(head);
    box.appendChild(body);
    nodes.detail.appendChild(box);
    preview = {
      box: box, head: head, body: body,
      ctx: Object.assign({}, ctx, { cropImages: imageCache }),
      records: VA.elementRecords(ctx.topoProj, VA.previewRecordOptions(ctx)),
    };
    // From the one state: the hover a repaint happened under is still the
    // hover, and the Preview shows it.
    paintPreview(true);
  }

  function unmountPreview() {
    preview = null;
    previewShown = undefined;
  }

  // The Preview follows the one hover: at once when something is hovered,
  // and back to the frozen element a beat later when nothing is, so a
  // pointer crossing the gap between two marks does not flash it in between.
  function followHoverInPreview() {
    if (previewReturn !== null) {
      clearTimeout(previewReturn);
      previewReturn = null;
    }
    if (hoveredElementKey()) { paintPreview(); return; }
    previewReturn = setTimeout(function () {
      previewReturn = null;
      paintPreview();
    }, VA.PREVIEW_RETURN_MS);
  }

  function paintPreview(force) {
    if (!preview) return;
    var key = previewKey();
    if (!force && key === previewShown) return;
    previewShown = key;
    var frozen = selectionKey();
    renderPreviewHead(frozen);
    VA.renderTopoDetail(preview.body, Object.assign({}, preview.ctx, {
      previewKey: key,
      record: key ? (preview.records[key] || null) : undefined,
    }));
    preview.body.className = "detail__previewbody";
    var el = key ? VA.parseElementKey(key) : null;
    var composedRow = el && el.kind === "edge" && preview.ctx.kinematicStudy
      ? VA.kinematicComposedRow(preview.ctx.kinematicStudy, el.id, preview.ctx.decimals)
      : null;
    if (composedRow) {
      // Above the record's drawing crop, under its name: the figures first.
      var crop = null;
      Array.prototype.forEach.call(preview.body.querySelectorAll("h4"), function (h) {
        if (!crop && h.textContent === "Drawing crop") crop = h.parentNode;
      });
      var block = VA.renderKinematicComposedRow(composedRow);
      if (crop && crop.parentNode === preview.body) preview.body.insertBefore(block, crop);
      else preview.body.appendChild(block);
    }
    previewFitLines(key).forEach(function (text) {
      var line = VA.el("div", "detail__where", text);
      line.setAttribute("data-fit", "true");
      line.setAttribute("title", text);
      preview.body.appendChild(line);
    });
    // The row's line of the hit-list: who verified it, the answers, and the
    // Sign (the_grid_is_the_checklist, deliverable 3) -- above the drawing
    // crop the questions are about, so Sign is on screen with the row's name
    // and values and the picture is the next thing down.
    var reviewIdx = preview.ctx.review;
    var reviewLine = el && reviewIdx ? reviewIdx.lineOf(el.kind, el.id) : null;
    if (reviewLine) {
      if (!reviewDraft || reviewDraft.key !== key) reviewDraft = { key: key, answers: {} };
      var reviewCrop = null;
      Array.prototype.forEach.call(preview.body.querySelectorAll("h4"), function (h) {
        if (!reviewCrop && h.textContent === "Drawing crop") reviewCrop = h.parentNode;
      });
      var reviewAt = function (block) {
        if (reviewCrop && reviewCrop.parentNode === preview.body) preview.body.insertBefore(block, reviewCrop);
        else preview.body.appendChild(block);
      };
      reviewAt(VA.renderReviewBlock(reviewLine, reviewIdx.folded[reviewLine.id], {
        draft: reviewDraft,
        events: reviewIdx.events,
        onSign: VA.ReviewWriter && VA.ReviewWriter.isSupported() ? signLine : null,
        signOpen: reviewSigning === key,
        onSignOpen: function (open) {
          if (open === (reviewSigning === key)) return;
          reviewSigning = open ? key : null;
          if (!open) paintPreview();
        },
      }));
    }
    // What a reader -- and the browser tier -- can ask of the section without
    // reading its prose: which element it shows, and why.
    preview.box.setAttribute("data-preview-key", key || "");
    preview.box.setAttribute("data-preview-state",
      !key ? "empty" : key === frozen ? "frozen" : "hover");
    fetchPreviewImages(key);
  }

  // What the pane read a previewed feature's bound set as, when it is a hole
  // pattern (the tree's `fits`, apps/annotate/app.js's setFitWords): one line
  // per feature at the previewed node -- the line the feature's body shows.
  function previewFitLines(key) {
    var el = key ? VA.parseElementKey(key) : null;
    var model = currentModel();
    var fits = sceneTree && sceneTree.fits;
    if (!el || el.kind !== "node" || !model || !fits) return [];
    return (model.features || []).filter(function (f) {
      return f.node === el.id && fits[f.id];
    }).map(function (f) { return fits[f.id]; });
  }

  // "Preview", and while something is frozen, a pin and the frozen element's
  // name: the pin is the way to let go (as Esc and a click on empty canvas
  // are), so the control a reader needs is the glyph that says why it exists.
  function renderPreviewHead(frozen) {
    var head = preview.head;
    VA.clear(head);
    head.appendChild(VA.el("span", "detail__previewlabel", "Preview"));
    var record = frozen ? preview.records[frozen] : null;
    if (!frozen) return;
    var name = record ? record.title : state.selection.id;
    var unpin = VA.el("button", "detail__unpin");
    unpin.appendChild(VA.pinGlyph());
    unpin.setAttribute("title", "kept — click, or press Esc, to let go");
    unpin.setAttribute("aria-label", "let go of " + name);
    unpin.onclick = function () { unfreeze(); };
    head.appendChild(unpin);
    var label = VA.el("span", "detail__frozen", name);
    label.setAttribute("title", name);
    head.appendChild(label);
  }

  // The pictures a record shows: its own crop (and a balloon crop's
  // parts-list companion) -- an edge's citation's, a node's size's. An edge's
  // is usually cached already, and one that is not is fetched and the Preview
  // repainted if it is still showing the same element.
  function fetchPreviewImages(key) {
    var record = key && preview ? preview.records[key] : null;
    if (!record || !adapter) return;
    var entries = [];
    if (record.crop) entries.push(record.crop.entry);
    var pngs = [];
    entries.forEach(function (entry) {
      if (!entry || entry.status !== "resolved") return;
      [entry.png, entry.companion && entry.companion.png].forEach(function (png) {
        if (png && !Object.prototype.hasOwnProperty.call(imageCache, png) &&
            pngs.indexOf(png) === -1) pngs.push(png);
      });
    });
    if (!pngs.length) return;
    Promise.all(pngs.map(cacheCropImage)).then(function () {
      if (previewShown === key) paintPreview(true);
    });
  }

  // Let go of the frozen element: the selection goes, and with it the lit
  // chain's emphasis on the element and its leaders -- the same one action.
  function unfreeze() {
    if (!state.focus.selected) return;
    setSelected(null);
    state.detailImage = null;
    render();
  }

  function modalOpen() {
    return [nodes.legendDialog, nodes.worksheetDialog,
            document.getElementById("crop-lightbox")].some(function (dialog) {
      return !!(dialog && dialog.open);
    });
  }

  // A click on a scene anchor: the scene's own rule is that a second click on
  // the selected anchor lets it go, and the page follows it.
  function onScenePick(msg) {
    if (!msg.kind || !msg.id) return;
    var topoProj = currentTopology();
    var index = VA.topologyIndex(topoProj);
    var known = msg.kind === "node" ? index.nodes[msg.id] : index.edges[msg.id];
    if (!known) return;
    var key = VA.elementKey(msg.kind, msg.id);
    if (key === selectionKey()) { unfreeze(); return; }
    selectFromScene(msg.kind === "node" ? featureEntityOfNode(msg.id)
      : VA.focusEntityOf(currentModel(), msg.kind, msg.id));
  }

  // A selection the scene made -- an anchor clicked, a rail row selected --
  // brings its tree row into view (revealPending): the reader's hand was on
  // the scene, not on the column. A click in the column itself never scrolls
  // it (Jeff, 2026-11-10: "the whole menu jumps").
  var revealPending = false;

  function selectFromScene(entity) {
    selectEntity(entity);
  }

  // A node the scene named, as the feature its rows are drawn under: the
  // feature already selected where it is that node's, else the node's first
  // (a node two parts share is one element and two rows; the body opens
  // under one).
  function featureEntityOfNode(nodeId) {
    var model = currentModel();
    if (!model) return VA.focusEntityOf(model, "node", nodeId);
    var sel = state.focus.selected;
    var kept = sel && sel.kind === VA.FOCUS_KINDS.feature ? model.feature(sel.id) : null;
    if (kept && kept.node === nodeId) return sel;
    var features = model.featuresOfNode(nodeId);
    return features.length ? { kind: VA.FOCUS_KINDS.feature, id: features[0] }
      : VA.focusEntityOf(model, "node", nodeId);
  }

  // A click on the model's empty canvas lets go too: on the pane, anywhere
  // that is not a mark, a row or a control, and not the end of a drag (the
  // map pans under a pressed pointer). Both listeners are on the CAPTURE
  // phase: the map stops a mark's click and its own pan press at the SVG
  // (views/map.js), so a bubbling listener here would keep the press before
  // the last one and read the next empty click as a pan.
  var PREVIEW_KEEPERS = "[data-row-kind], [data-map-kind], button, a, input, select, " +
    "label, summary, th, [role=\"button\"], [role=\"separator\"], .tvgrip, tr";
  function wirePreviewRelease() {
    if (!nodes.pane || !nodes.pane.addEventListener) return;
    var down = null;
    nodes.pane.addEventListener("pointerdown", function (event) {
      down = { x: event.clientX, y: event.clientY };
    }, true);
    nodes.pane.addEventListener("click", function (event) {
      var moved = down && (Math.abs(event.clientX - down.x) > VA.PREVIEW_CLICK_SLOP_PX ||
        Math.abs(event.clientY - down.y) > VA.PREVIEW_CLICK_SLOP_PX);
      down = null;
      if (moved || !state.selection) return;
      var target = event.target;
      if (target && target.closest && target.closest(PREVIEW_KEEPERS)) return;
      unfreeze();
    }, true);
  }

  // --- crops: the grid's inline thumbnails (viewer_leader_line_grid) ---------
  //
  // The thumbnail column renders synchronously out of `imageCache`; this is
  // the asynchronous half — fetch every RESOLVED crop the open topology's
  // edges address that is not cached yet, then re-render once so the text
  // triggers upgrade to images. Called from paint()'s topology branch, and
  // safe there: the second call finds everything cached (or in flight) and
  // returns without scheduling another render, so it cannot loop. An edge
  // whose crop does not resolve is never fetched — its trigger stays the
  // stateful text button, and an edge with no crop_key gets nothing at all.
  var thumbFetches = {};    // png -> true while a read is in flight

  function ensureThumbImages(topoProj) {
    if (!topoProj || !adapter) return;
    var wanted = [];
    (topoProj.edges || []).forEach(function (edge) {
      if (!edge.crop_key) return;
      var entry = VA.cropForKey(state.crops, edge.crop_key);
      if (entry.status !== "resolved" || !entry.png) return;
      if (Object.prototype.hasOwnProperty.call(imageCache, entry.png)) return;
      if (thumbFetches[entry.png]) return;
      if (wanted.indexOf(entry.png) === -1) wanted.push(entry.png);
    });
    // ...and the link panel's pictures: a disagreement's two, a change's one.
    VA.linkCropPngs(state.crops, topoProj).forEach(function (png) {
      if (Object.prototype.hasOwnProperty.call(imageCache, png)) return;
      if (thumbFetches[png] || wanted.indexOf(png) !== -1) return;
      wanted.push(png);
    });
    if (!wanted.length) return;
    Promise.all(wanted.map(function (png) {
      thumbFetches[png] = true;
      return adapter.readCropImage(png).then(function (image) {
        imageCache[png] = image;
      }).catch(function () {
        imageCache[png] = null;
      }).then(function () { delete thumbFetches[png]; });
    })).then(render);
  }

  // Place the popover below the trigger, or above it when there isn't room —
  // a crop of a whole drawing sheet is tall, and one that renders off the bottom
  // of the window is a hover that shows nothing.
  //
  // VIEWPORT coordinates, no scroll offsets: the popover is position: fixed
  // (viewer_hover_cards_and_deep_links) — absolute positioning let a card
  // opened near the bottom lengthen the document, and the scrollbar that
  // summoned reflowed the panes, which is exactly the layout disturbance
  // hover-only chrome must not cause.
  function position(pop, trigger) {
    if (!trigger.getBoundingClientRect) return;
    var box = trigger.getBoundingClientRect();
    pop.style.left = Math.max(8, Math.min(
      box.left, window.innerWidth - pop.offsetWidth - 16)) + "px";
    // Measure at the card's NATURAL height: clear the cap the previous
    // placement may have left on the shared popover node first, or a card
    // opened once in a tight spot stays squeezed everywhere after.
    pop.style.maxHeight = "";
    var height = pop.offsetHeight || 400;
    // The room on each side, already net of the 8px gap to the trigger and the
    // 8px margin to the window edge, so `height <= room` means "fits".
    var roomBelow = window.innerHeight - box.bottom - 16;
    var roomAbove = box.top - 16;
    // Below by default; above when the card does not fit below and above is
    // the roomier side. That subsumes the original rule (above only when it
    // genuinely fits there) and additionally picks the better side when it
    // fits neither.
    var goAbove = height > roomBelow && roomAbove > roomBelow;
    // The 80px floor is for the degenerate case only -- a trigger hard against
    // an edge, or scrolled out of the window entirely, where the roomier side
    // still measures near zero or negative. A stub of a card that scrolls
    // beats a cap the browser rejects as invalid and a card at full height.
    var room = Math.max(80, goAbove ? roomAbove : roomBelow);
    // A card that fits neither below nor above is CAPPED to the room on its
    // side, not nudged back up into the trigger
    // (viewer_popover_clamp_and_rebuild_terminal_state, 2026-09-14). Before
    // the cap it rendered below anyway and its footer -- on the edge card, the
    // citation line and the crop-key claim -- sat past the window bottom,
    // unreachable: a `position: fixed` element cannot be scrolled into view,
    // and `max-height: calc(100vh - 24px)` did not bite because the card was
    // already shorter than the WINDOW; it was the room beside its TRIGGER it
    // overran. Measured at 1600x700 on ?mock=1, the base_thickness edge card:
    // trigger 418.5-444.5, card 527.5 tall placed at top 452.5, bottom at 980
    // on a 700px window -- 280px of it off the bottom, with nothing scrolling
    // inside it. Capped to the room (402.5, the side above being the roomier
    // one) it opens at top 8 and ends at 410.5, and `.croppop`'s existing
    // `overflow-y: auto` is what makes the rest of it reachable.
    //
    // Moving the card instead -- the obvious clamp, top = min(top, innerHeight
    // - height - 8) -- is the wrong fix, and measurably so: a below-placed
    // card is already only 8px under its trigger, so ANY upward move puts the
    // card over the trigger, and then hiding the card (Escape, the close box)
    // hands the pointer straight back to the trigger underneath, whose
    // mouseenter re-opens it. Undismissable, which is worse than an
    // unreachable footer. Measured 2026-09-14 in the browser tier: with that
    // clamp, the topology suite could not dismiss the citation card and every
    // later hover timed out behind it.
    if (height > room) {
      pop.style.maxHeight = room + "px";
      height = pop.offsetHeight || height;
    }
    pop.style.top = Math.max(8, goAbove
      ? box.top - height - 8
      : box.bottom + 8) + "px";
    // The height this placement was computed FOR, so replace() can tell a box
    // that grew under a settling PNG from one that is exactly as measured.
    placedHeight = pop.offsetHeight || height;
  }

  // --- the 3D pane (study_3d_flyout; a pane since 2026-10-20) ---------------
  //
  // One iframe, created lazily on the first launch and KEPT across launches:
  // the annotator's folder grant, loaded meshes and camera are session state
  // worth preserving, so a later launch drives the open panel over
  // postMessage -> AA.exec (the annotator's own command vocabulary, the same
  // verbs the boot URL's params run) instead of reloading it. Only reachable
  // when the boot-time probe found ../annotate/ served beside this page;
  // everywhere else the views render the pre-flyout links and none of this
  // runs.
  //
  // Since handoff the_3d_pane_opens_in_the_mode_the_study_wants it is a PANE:
  // once open it stays open across the page's own navigation and FOLLOWS the
  // selection (followSelection, after every paint), through the one rule
  // VA.annotateParamsFor -- a kinematic study opens sweep mode on its run, a
  // chain study or an edge the goto its row would post. Open/closed and the
  // width are remembered per browser.
  var flyoutFrame = null;
  var flyoutLoaded = false;
  // The selection the open pane was last driven to, serialised, so a paint
  // that changed nothing the pane cares about posts nothing. null while the
  // pane is closed: reopening always re-drives.
  var paneFollowed = null;
  // The width the reader last chose for the pane (a drag, or the remembered
  // one at boot), or null for the stylesheet's -- what refitPane fits to each
  // page, as against state.flyoutWidth, which is what the current page allows.
  var flyoutWanted = null;

  // What the pane follows: the page's view, and the run the pane says it has
  // loaded (VA.annotateEdgeIsHighlight reads it).
  function paneView() {
    return {
      mode: state.mode,
      topologyId: state.topologyId,
      studyId: state.studyId,
      selection: state.selection,
      kinematicStudy: state.mode === "kinematic"
        ? VA.findKinematicStudy(state.kinematic, state.kinematicId) : null,
      paneRunTopology: paneRun ? paneTopology : null,
    };
  }

  function currentAnnotateParams() {
    return VA.annotateParamsFor(paneView());
  }

  function paramsKey(params) {
    return params ? JSON.stringify(params) : "";
  }

  // The seam's tab, and a pane the reader left open reopening after a
  // reload: open on the current selection, no row needed.
  function openPane() {
    launchAnnotate(currentAnnotateParams());
  }

  // After every paint: an open pane follows a selection that moved.
  //
  // A study row the reader clicks re-drives the pane even when its params did
  // not change (`forcePaneFollow`): the pane may have left the selection by a
  // gesture of its own, and the page beside it is always a way back.
  var forcePaneFollow = false;

  function followSelection() {
    var forced = forcePaneFollow;
    forcePaneFollow = false;
    if (!nodes.flyout || !nodes.flyout.open || !state.annotateMount) return;
    var params = currentAnnotateParams();
    var key = paramsKey(params);
    if (key !== paneFollowed || forced) {
      paneFollowed = key;
      if (params) drivePane(params);
      refitPane();
    }
    // While the scene shows a sweep -- a kinematic page's, or a run loaded on
    // this topology -- a selected edge is HIGHLIGHTED there instead
    // (VA.annotateEdgeIsHighlight): the same `highlight` a hover posts, never
    // a `goto`, which would take the scene out of the sweep.
    if (VA.annotateEdgeIsHighlight(paneView())) syncPaneHover();
    if (state.mode === "kinematic") {
      // ...and posed where the page is read (syncPanePose).
      var study = poseStudy();
      var at = poseIndex(study);
      if (at !== null) syncPanePose(study, VA.kinematicPose(study, at));
    }
  }

  // The edge selected while the scene shows a sweep, as a hover target: what
  // the scene shows highlighted while the pointer rests on nothing in
  // particular.
  function selectedPaneTarget() {
    if (!state.selection || state.selection.kind !== "edge" ||
        !VA.annotateEdgeIsHighlight(paneView())) return null;
    return { topologyId: state.topologyId, edgeId: state.selection.id };
  }

  // The page under a pane that stays changes shape -- a stack page has no
  // DAG, a chain or kinematic study has one and a drawing -- so the pane's
  // width is re-fitted to the new page from the width the reader CHOSE, not
  // from whatever the last page squeezed it to. Not remembered: a width the
  // layout imposed is not a preference (the same rule launchAnnotate keeps).
  function refitPane() {
    state.flyoutWidth = VA.clampFlyoutWidth(
      flyoutWanted !== null ? flyoutWanted : flyoutDefaultWidth(),
      roomBesideFlyout(), graphNeed());
    applyFlyoutWidth();
  }

  // `params` null (a stack page asks the pane for nothing) opens the annotator
  // on no element at all.
  function launchAnnotate(params) {
    if (!state.annotateMount) return;
    // An explicit launch -- a row's 3D control, the model row -- is what the
    // pane shows now. The selection it was launched FROM is marked followed,
    // so the paint after it does not re-drive the pane straight back to that
    // selection's own goto.
    paneFollowed = paramsKey(currentAnnotateParams());
    drivePane(params);
    // The drawing measured BEFORE the page shifts, so `keep` is this study's
    // own rails width and not a width taken after the pane narrowed under them.
    var keep = graphNeed();

    // show(), not showModal(): the page beside the panel stays clickable, so
    // the nav and every row's 3D control keep driving the open panel.
    if (!nodes.flyout.open) nodes.flyout.show();
    // The scene is a column of the page's own row, between the nav and the
    // DAG (topology.css's `body.flyout-open`); the preview pane keeps its own
    // column to the right (2026-10-28). The class comes off again in the
    // dialog's own `close` event, wired once at boot.
    document.body.classList.add("flyout-open");
    applyPaneView();
    repaintToolbar();
    VA.writeStoredFlyoutOpen(widthStore(), true);
    syncPaneHandle();
    // The nav grows the structure tree and the slots the scene's rows are
    // drawn into -- at the scroll it was left at when the pane last closed.
    // The first open starts at the top: the tree appears above the studies,
    // and holding the studies row still would scroll past the whole tree.
    var wasOpen = paneWasOpen;
    paneWasOpen = true;
    renderNav();
    if (!wasOpen && nodes.navtree) {
      nodes.navtree.scrollTop = structScroll === null ? 0 : structScroll;
      structScroll = null;
    }

    // The panel's width, clamped to the room the page can spare, EVERY time it
    // opens -- and AFTER show(), which is not a detail: a closed <dialog> is
    // `display: none`, so flyoutWidthNow() would measure 0 and fall back to
    // VA.FLYOUT_WIDTH.min, opening the first launch at the floor instead of at
    // the width the stylesheet asked for.
    //
    // topology.css declares the width it WANTS; this is what keeps that a wish
    // rather than a promise the layout cannot keep. Not remembered: a width the
    // layout imposed is not a preference the reader expressed, so
    // rememberWidth() is deliberately not called here.
    state.flyoutWidth = VA.clampFlyoutWidth(
      flyoutWanted !== null ? flyoutWanted : flyoutDefaultWidth(),
      roomBesideFlyout(), keep);
    applyFlyoutWidth();
  }

  // Point the pane at `params`: boot the iframe on them, re-point a document
  // still loading, or post them to a booted one.
  function drivePane(params) {
    var href = params ? VA.annotateLink(params) : VA.ANNOTATE_PAGE;
    // The iframe boots embedded (the annotator's rail is drawn in this page's
    // nav); the full-page link below keeps the plain url.
    var embedHref = VA.annotateEmbedHref(href);
    // The tree in the nav is the scene's answer about what it is showing,
    // like the head line: gone until the re-driven scene sends its own.
    sceneTree = null;
    partScopePosted = null;
    // A re-driven scene has let any edit go.
    closeFeatureForm(true);
    if (!flyoutFrame) {
      flyoutFrame = document.createElement("iframe");
      flyoutFrame.className = "flyout__frame";
      flyoutFrame.setAttribute("title", "3D annotation panel");
      flyoutFrame.addEventListener("load", function () {
        flyoutLoaded = true;
        // A pane that (re)loaded answers nothing it was asked before.
        formWrite = null;
        reopenRowMenu();
      });
      flyoutFrame.src = embedHref;
      nodes.flyout.appendChild(flyoutFrame);
    } else if (!flyoutLoaded) {
      // The iframe exists but its document is still loading, so its message
      // listener may not be registered yet and a postMessage would be lost --
      // re-point the boot URL at the new params instead.
      if (params) flyoutFrame.src = embedHref;
    } else if (params) {
      VA.annotateExecCommands(params).forEach(postToPane);
    }
    // The head line says what the ANNOTATOR reports it is showing
    // (annotate:state, wirePaneState) and nothing this page composed, so
    // until that reply lands it goes back to its resting words rather than
    // naming the subject the pane just left.
    setPaneTitle(null);
  }

  // True when the command reached a loaded frame; a hover that did not is
  // not remembered as posted, so it goes again once the pointer moves.
  function postToPane(command) {
    if (!flyoutFrame || !flyoutLoaded || !flyoutFrame.contentWindow) return false;
    flyoutFrame.contentWindow.postMessage(
      { type: "annotate:exec", command: command }, window.location.origin);
    return true;
  }

  // The seam's tab is rendered only where the pane can exist, and only while
  // it is closed: open, the divider's chevron is the way back.
  function syncPaneHandle() {
    if (!nodes.paneHandle) return;
    var open = !!(nodes.flyout && nodes.flyout.open);
    nodes.paneHandle.style.display = state.annotateMount && !open ? "" : "none";
  }

  // The annotator's status, as it says it ({type: "annotate:status", word,
  // tone, sentence}): the word beside a dot coloured by `tone`, the sentence
  // on hover. All three are the annotator's (AA.PANE_STATUS); nothing here is
  // composed.
  function setPaneStatus(msg) {
    var node = nodes.flyoutStatus;
    if (!node) return;
    node.textContent = msg.word || "";
    node.setAttribute("title", msg.sentence || "");
    node.setAttribute("data-tone", msg.tone || "");
    node.style.display = msg.word ? "" : "none";
  }

  // --- what the pane says it is showing (deliverable 4) ----------------------
  //
  // The annotator posts {type: "annotate:state", mode, topology, study, run,
  // title} after every sweep / goto / trace it completes, whoever asked for it
  // (this page, its own run picker, its console). `title` is the annotator's
  // own one line -- "vpa pitch chunk2 p2" -- and this page prints it
  // verbatim: nothing here composes it from the viewer's state, which could
  // only disagree with what the scene actually holds (a command that failed,
  // a topology the reader kept).
  var paneTitleAtRest = null;

  function setPaneTitle(title) {
    if (!nodes.flyoutTitle) return;
    if (paneTitleAtRest === null) paneTitleAtRest = nodes.flyoutTitle.textContent;
    var text = title || paneTitleAtRest;
    nodes.flyoutTitle.textContent = text;
    // The line can be clipped by a narrow pane; the whole of it on hover.
    nodes.flyoutTitle.setAttribute("title", text);
  }

  function wirePaneState() {
    if (typeof window === "undefined" || !window.addEventListener) return;
    // Esc cancels an armed pick (a_face_is_picked_the_way_cad_picks_it) even
    // when focus is HERE -- the reader pressed Pick on a mirrored row, so the
    // keypress lands in this document and never reaches the scene's frame.
    // Armed is the annotator's own word for it, on its tree message
    // (VA.scenePickArmed). Nothing here knows the verb's meaning beyond its name.
    if (document.addEventListener) {
      document.addEventListener("keydown", function (event) {
        // While a feature's form is open its Esc is the form's X
        // (wireFormKeys), which lets the pane go itself.
        if (!event || event.key !== "Escape" || !sceneTree || form) return;
        if (VA.scenePickArmed(sceneTree)) postToPane(["arm", "off"]);
      });
    }
    window.addEventListener("message", function (event) {
      if (!flyoutFrame || event.source !== flyoutFrame.contentWindow) return;
      if (event.origin !== window.location.origin) return;
      var msg = event.data;
      if (msg && msg.type === "annotate:tree") {
        sceneTree = msg;
        formFollowsTree(msg);
        followScenePick(msg);
        // The pane's rows are what the page's selection is drawn as there:
        // a fresh tree is asked to agree with it.
        syncSceneInspect();
        // A rebuilt rail may have taken the pane's light down with it (its
        // bodies keep anchoring for seconds after a run loads, F1a's lesson),
        // so what the page remembers as posted is stale: the light is posted
        // again.
        paneLightPosted = null;
        syncPaneHover();
        return;
      }
      // The scene's pointer on an anchor is the one hover: previewed, lit on
      // the DAG, in the grid, in the tree and along its leader. A click on one
      // freezes it (or lets it go, the scene's own second-click rule).
      if (msg && msg.type === VA.SCENE_HOVER_MESSAGE) {
        setHovered(sceneHoverEntity(msg), "scene");
        return;
      }
      if (msg && msg.type === VA.SCENE_PICK_MESSAGE) {
        onScenePick(msg);
        return;
      }
      if (msg && msg.type === VA.SCENE_CONTEXT_MESSAGE) {
        openSceneMenu(msg);
        return;
      }
      if (msg && msg.type === "annotate:result") {
        onFormWriteResult(msg);
        return;
      }
      if (msg && msg.type === "annotate:status") {
        setPaneStatus(msg);
        return;
      }
      // The pane wrote (or read) the log: its merged record replaces the
      // page's, the models are rebuilt from it, and the tree repaints -- the
      // status marks and the bodies change at once, with no reload.
      if (msg && msg.type === VA.SCENE_IDENTITY_MESSAGE) {
        onPaneIdentity(msg);
        return;
      }
      // The pane's transport moved the pose (onPanePose).
      if (msg && msg.type === "annotate:pose") {
        onPanePose(msg);
        return;
      }
      if (!msg || msg.type !== "annotate:state") return;
      var runWas = paneRun, topologyWas = paneTopology;
      paneRun = msg.run || null;
      paneTopology = msg.topology || null;
      // A run loaded or left changes what a selected edge asks of the pane
      // (VA.annotateEdgeIsHighlight). What the pane now shows is the pane's
      // own doing, so it is what the page follows from here -- not a reason
      // to drive it back out of the run it just loaded.
      if (paneRun !== runWas || paneTopology !== topologyWas) {
        paneFollowed = paramsKey(currentAnnotateParams());
        paneHighlightPosted = null;
        // ...and the scene reloaded: its rail holds nothing the page told it.
        sceneInspectHeld = null;
      }
      setPaneTitle(msg.title || null);
      // What the scene shows changed: its anchors are asked for afresh, and
      // the page keeps drawing from the last ones until they land -- they are
      // still where the scene draws its nodes.
      postToPane(["model", "anchors"]);
      // The scene has just (re)loaded what it shows: it is told the page's
      // lit set and dim-or-hide word again, whatever it was told before --
      // and the pose (syncPanePose).
      panePosePosted = null;
      paneDriver = null;
      if (state.mode === "kinematic" && poseIndex(poseStudy()) !== null) {
        syncPanePose(poseStudy(), VA.kinematicPose(poseStudy(), poseIndex(poseStudy())));
      }
      sceneModelPosted = null;
      sceneSelectPosted = null;
      sceneVisibilityPosted = null;
      sceneFilterPosted = null;
      syncSceneModel();
      // ...and the light it was showing, onto what it shows now.
      paneLightPosted = null;
      syncPaneHover();
    });
  }

  // The entity under the scene's pointer. A joint's one dot stands for every
  // node it merged (`members`: coaxial ends drawn as one 3D node), and those
  // nodes are the two ends of the edge that joins them -- so the entity is
  // that edge's (a gap interface: its bar, its two dots and its row light);
  // several such edges that are one model joint's constraints are that
  // joint. Else the node's own entity.
  function sceneHoverEntity(msg) {
    if (!msg || !msg.kind || !msg.id) return null;
    var model = currentModel();
    var members = Array.isArray(msg.members) && msg.members.length > 1 ? msg.members : null;
    if (members && msg.kind === "node") {
      var index = VA.topologyIndex(currentTopology());
      var joining = Object.keys(index.edges || {}).sort().filter(function (id) {
        var edge = index.edges[id];
        return edge && members.indexOf(edge.from) !== -1 && members.indexOf(edge.to) !== -1;
      });
      if (joining.length) {
        var joints = joining.map(function (id) {
          var iface = model ? model.interface(id) : null;
          return iface && iface.joint ? iface.joint : null;
        });
        var one = joints[0];
        if (model && one && joints.every(function (j) { return j === one; }) && model.joint(one) &&
            joining.length > 1) {
          return { kind: VA.FOCUS_KINDS.joint, id: one };
        }
        return VA.focusEntityOf(model, "edge", joining[0]);
      }
    }
    return VA.focusEntityOf(model, msg.kind, msg.id);
  }

  // --- the scene's tree, under the study row (the_shell_seats_the_scene_
  // beside_the_model, deliverable 3) -----------------------------------------
  //
  // The annotator, embedded, sends the rows its own rail has just rendered
  // ({type: "annotate:tree"}, app.js's postEmbedTree) and this page draws them
  // in the nav under the row the scene is showing (views/nav.js's
  // renderSceneTree). A gesture on one goes back as {type: "annotate:rail",
  // key, act, index?} and the annotator runs it on the row it mirrors -- so
  // what a row says and what it does are both the annotator's, and this page
  // keeps no copy of either. The type chips' state is the annotator's too.
  var sceneTree = null;
  // The column's scroll when the pane closed, put back when it reopens.
  var structScroll = null;
  var paneWasOpen = false;

  // --- a feature's form, in the tree's place (handoff editing_a_feature_
  // opens_its_form_where_the_tree_was, 2026-11-23) ---------------------------------
  //
  // A double-click on a feature's row, its pencil, or Enter on the selected
  // row opens its form: the tree is hidden, the form drawn in its column
  // (VA.renderFeatureForm), and the pane is armed at the feature's end --
  // which is the pane's edit (apps/annotate/app.js's openEdit): a click in
  // the scene puts a surface in or out, and the pane's tree message carries
  // the set (`edit`). The tick and Enter write (`edit ok`), the X and Esc
  // discard (`arm off`); leaving puts the tree back with the same row at the
  // same place on screen (takeNavAnchor, saved at the open). The pane ending
  // the edit itself -- its own Esc or Enter, an Unbind -- closes the form too.
  //
  // `form` is {fid, anchor, seen, next}; `formWrite` the tick in flight or
  // failed ({id, state, reason}).
  var form = null;
  var formWrite = null;
  var formWriteCount = 0;
  var lastFeatureClick = null;
  var lastFeatureTouched = null;

  function formModel() {
    return form ? currentModel() : null;
  }

  // `then`, from a menu: what to do once the pane's edit is open (formThen).
  function openFeatureForm(fid, then) {
    var model = currentModel();
    if (!model || !VA.featureEditable(model, fid) || !nodes.navform) return;
    if (!(nodes.flyout && nodes.flyout.open)) return;
    // Already open on it (the second click and the dblclick both ask): stay.
    if (form && form.fid === fid) {
      if (then) { form.then = then; formThen(sceneTree && sceneTree.edit); }
      return;
    }
    if (form) closeFeatureForm(false);
    var at = VA.featureFormEnd(model, fid);
    var feature = model.feature(fid);
    // Leaving comes back to this row: select it first, then take its place.
    if (!VA.sameFocus(state.focus.selected, { kind: VA.FOCUS_KINDS.feature, id: fid })) {
      selectEntity({ kind: VA.FOCUS_KINDS.feature, id: fid });
    }
    // The run Next walks is the one this form opened into: Next carries it
    // on, so "3 of 14" counts the same run as the binds go by.
    var run = (then && then.run) || VA.formRun(model, fid, state.navFilter);
    form = { fid: fid, anchor: takeNavAnchor(), seen: false, next: false, then: then && then.run ? null : (then || null),
      run: run };
    formWrite = null;
    navColumn();
    renderForm();
    postToPane(["arm", at.edgeId, at.end, state.topologyId, feature.part]);
  }

  // Back to the tree. `quiet`: the pane has already let the edit go (or will
  // be told by whoever called), so nothing is posted.
  function closeFeatureForm(quiet) {
    if (!form) return;
    var was = form;
    form = null;
    formWrite = null;
    if (!quiet) postToPane(["arm", "off"]);
    postToPane(HOVER_CLEAR);
    VA.clear(nodes.navform);
    navColumn();
    navAnchorOverride = was.anchor;
    renderNav();
    if (was.next) {
      var model = currentModel();
      var next = model ? formNext(model, was) : null;
      if (next) openFeatureForm(next, { run: was.run });
    }
  }

  // The column is the tree's or, while one is open, the feature's form's:
  // never both. The one place either is shown or hidden.
  function navColumn() {
    nodes.navtree.style.display = form ? "none" : "";
    if (nodes.navform) nodes.navform.style.display = form ? "" : "none";
  }

  // The feature after this one in the form's run that can still be edited,
  // or null past the last.
  function formNext(model, f) {
    var run = f.run || [];
    for (var i = run.indexOf(f.fid) + 1; i > 0 && i < run.length; i++) {
      if (VA.featureEditable(model, run[i])) return run[i];
    }
    return null;
  }

  function renderForm() {
    if (!form || !nodes.navform) return;
    var model = currentModel();
    var edit = sceneTree && sceneTree.edit;
    var plan = VA.featureFormPlan(model, form.fid, edit, model ? formNext(model, form) : null);
    if (plan) plan.run = { index: Math.max(0, (form.run || []).indexOf(form.fid)), count: (form.run || []).length };
    VA.renderFeatureForm(nodes.navform, plan, {
      onSaveView: function () { postToPane(["view", "save"]); },
      onResetView: function () { postToPane(["view", "clear"]); },
      onViewSetting: function (key, value) { postToPane(["view", "set", key, value]); },
      onOk: formOk,
      onCancel: function () { closeFeatureForm(false); },
      onDrop: function (key) { postToPane(["edit", "drop", key]); },
      onTake: function (key) { postToPane(["edit", "take", key]); },
      onDismiss: function (id) { postToPane(["edit", "dismiss", id]); },
      onHover: formHover,
      onUnbind: function () {
        var e = sceneTree && sceneTree.edit;
        if (!e) return;
        formPress(["unbind", e.edgeId, e.direction, e.topologyId]);
      },
    }, formWrite);
  }

  // The pane's newest tree, for the form: the edit opened, changed or ended.
  function formFollowsTree(tree) {
    if (!form) return;
    var edit = tree && tree.edit;
    if (edit && edit.featureId === form.fid) form.seen = true;
    else if (form.seen && !edit) { closeFeatureForm(true); return; }
    renderForm();
    formThen(edit);
  }

  function formOk(next) {
    if (!form || (formWrite && formWrite.state === VA.WRITE_PRESS_STATES[0])) return;
    form.next = !!next;
    // NEXT NEVER LETS A FEATURE GO (2026-12-10): an empty set over a feature
    // that holds faces is the tick's let-go, and walking the Unchecked run a
    // feature whose standing faces are on another mesh opens empty -- one
    // press rejected an agent's proposal unasked. Next moves on, writing
    // nothing; the tick still lets go.
    var e = sceneTree && sceneTree.edit;
    if (next && e && e.featureId === form.fid && e.holds && !(e.lines || []).length) {
      closeFeatureForm(false);
      return;
    }
    formPress(["edit", "ok"]);
  }

  // A press that writes: pending until the pane answers it by id
  // (onFormWriteResult); the pane's tree closes the form when it lands.
  function formPress(cmd) {
    var id = "form-write-" + (++formWriteCount);
    if (!postToPaneWithId(cmd, id)) return;
    formWrite = { id: id, state: VA.WRITE_PRESS_STATES[0], reason: null, verb: String(cmd[0]) };
    renderForm();
  }

  function postToPaneWithId(command, id) {
    if (!flyoutFrame || !flyoutLoaded || !flyoutFrame.contentWindow) return false;
    flyoutFrame.contentWindow.postMessage(
      { type: "annotate:exec", id: id, command: command }, window.location.origin);
    return true;
  }

  // The pane's answer to the tick: done (its tree has closed the form, or
  // will), or not written -- an error, or dropped behind another write.
  function onFormWriteResult(msg) {
    if (!formWrite || msg.id !== formWrite.id) return;
    var busy = msg.ok && msg.result && msg.result.action === "busy";
    if (msg.ok && !busy) {
      formWrite = null;
      // A tick that changed nothing ends the edit without a write; the tree
      // that says so may already have closed the form.
      if (form && form.seen && !(sceneTree && sceneTree.edit)) closeFeatureForm(true);
      return;
    }
    formWrite = { id: formWrite.id, state: VA.WRITE_PRESS_STATES[1], verb: formWrite.verb,
      reason: busy ? VA.FEATURE_FORM_WORDS.failed : String(msg.error || VA.FEATURE_FORM_WORDS.failed) };
    if (form) form.next = false;
    renderForm();
  }

  // A line hovered lights its faces in the scene (`hover face`, several at
  // once); leaving it lets them go.
  function formHover(face) {
    if (face && face.sha256) {
      var drops = (face.dropIds || []).length ? ["drop"].concat(face.dropIds.map(String)) : [];
      postToPane(["hover", "face", face.sha256].concat((face.faceIds || []).map(String), drops));
      return;
    }
    postToPane(HOVER_CLEAR);
  }

  // Esc is the X and Enter the tick while the form is open, wherever focus
  // is on this page but a field or a button of the form's own.
  function wireFormKeys() {
    if (typeof document === "undefined" || !document.addEventListener) return;
    // A double-click on a feature's row, read where it lands: the first
    // click repaints the tree, so when the second press's release lands on a
    // newer row the browser sends no click there (onNavFeature's two-click
    // read misses it), but the dblclick still reaches the column.
    if (nodes.navtree && nodes.navtree.addEventListener) {
      nodes.navtree.addEventListener("dblclick", function (event) {
        var hit = event.target && event.target.closest ? event.target : null;
        var row = hit ? hit.closest('div.navtree__row[data-nav-kind="feature"]') : null;
        if (row && row.isConnected) { openFeatureForm(row.getAttribute("data-nav-id")); return; }
        // The row the first click selected, repainted since: the feature it was.
        // Timed by the event's own stamp: the pane shares this thread, and its
        // work after the first click can hold this handler back for seconds.
        var at = event.timeStamp || (typeof performance !== "undefined" ? performance.now() : Date.now());
        if (lastFeatureTouched && at - lastFeatureTouched.at < 3 * VA.NAV_DOUBLE_CLICK_MS) {
          openFeatureForm(lastFeatureTouched.fid);
        }
      });
    }
    document.addEventListener("keydown", function (event) {
      if (!form || !event) return;
      var t = event.target;
      var tag = t && t.tagName ? t.tagName.toLowerCase() : "";
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if (event.key === "Escape") {
        if (event.preventDefault) event.preventDefault();
        closeFeatureForm(false);
      } else if (event.key === "Enter" && tag !== "button" && tag !== "summary") {
        if (event.preventDefault) event.preventDefault();
        formOk(false);
      }
    });
  }

  // --- the right-click menus (handoff right_click_offers_what_the_form_does_
  // and_the_bar_over_the_canvas_only_plays, 2026-11-24) ---------------------------
  //
  // One menu for a tree row and for a face in the scene, drawn here and placed
  // inside what it was opened over (VA.placeMenu). Which items it holds is
  // VA.rowMenuPlan's and VA.sceneMenuPlan's; each runs a handler the form or
  // the tree already has, so a menu is a shortcut and never the only way. It
  // closes on a choice, on Esc (before the form's Esc), and on focus leaving it
  // -- a click anywhere else, the scene's included, takes focus with it.
  // `menu` is {node, light} while one is open; `light` the face it lit.
  var menu = null;

  function menuNode() {
    var node = document.getElementById("ctxmenu");
    if (node) return node;
    node = document.createElement("div");
    node.id = "ctxmenu";
    node.className = "ctxmenu";
    node.style.display = "none";
    // Inside the pane's dialog when the scene opens it: a dialog shown is
    // drawn over the page, and a menu outside it would be drawn under it.
    document.body.appendChild(node);
    node.addEventListener("focusout", function (event) {
      if (!menu) return;
      var to = event.relatedTarget;
      if (to && node.contains(to)) return;
      closeMenu();
    });
    return node;
  }

  // Open `items` at page point `at` inside `bounds` (a DOMRect-like box);
  // `host` is the element the menu is drawn in. `light`, a face the menu
  // lights in the scene while it is open.
  function openMenu(items, at, bounds, host, light) {
    closeMenu();
    if (!items.length) return false;
    var node = menuNode();
    if (node.parentNode !== host) host.appendChild(node);
    VA.renderContextMenu(node, items, runMenuItem, closeMenu);
    node.style.display = "";
    node.style.left = "0px";
    node.style.top = "0px";
    // position: fixed (topology.css): the point is the viewport's, in either host.
    var r = node.getBoundingClientRect();
    var place = VA.placeMenu(at, { w: r.width, h: r.height }, bounds);
    node.style.left = place.x + "px";
    node.style.top = place.y + "px";
    menu = { node: node, light: light || null };
    if (light) postToPane(["hover", "face", light.sha256, String(light.faceId)]);
    var first = node.querySelector(".ctxmenu__item");
    if (first) first.focus();
    return true;
  }

  function closeMenu() {
    if (!menu) return;
    var was = menu;
    menu = null;
    was.node.style.display = "none";
    VA.clear(was.node);
    if (was.light) postToPane(HOVER_CLEAR);
  }

  // A row of the tree, right-clicked: the row is selected, as a click
  // selects it, and its menu opens at the pointer inside the column.
  function openRowMenu(kind, id, event) {
    var model = currentModel();
    var paneUp = !!(nodes.flyout && nodes.flyout.open);
    var items = VA.rowMenuPlan(model, kind, id, {
      canEdit: paneUp && !!state.annotateMount, canView: paneUp, loading: paneUp && !flyoutLoaded,
      hidden: state.hiddenParts,
    });
    if (!items.length) return false;
    var entity = kind === "feature" ? { kind: VA.FOCUS_KINDS.feature, id: id } : { kind: kind, id: id };
    if (!VA.sameFocus(state.focus.selected, entity)) selectEntity(entity);
    var nav = nodes.navtree.getBoundingClientRect();
    var bounds = { left: nav.left, top: nav.top, right: Math.max(nav.right, nav.left + 240),
      bottom: Math.min(nav.bottom, window.innerHeight) };
    var at = { x: event.clientX, y: event.clientY };
    var opened = openMenu(items, at, bounds, document.body, null);
    // Opened while the pane loads: offered again, in place, once it has.
    if (opened && !flyoutLoaded) menu.row = { kind: kind, id: id, at: at };
    return opened;
  }

  // The pane has loaded: a row menu opened meanwhile gets the items that
  // needed it, where it is.
  function reopenRowMenu() {
    var row = menu && menu.row;
    if (!row) return;
    openRowMenu(row.kind, row.id, { clientX: row.at.x, clientY: row.at.y });
  }

  // The scene's still right-click ({type: "annotate:context"}): its point is
  // the pane's own, so it is moved by where the pane's frame sits.
  function openSceneMenu(msg) {
    if (!flyoutFrame) return;
    var model = currentModel();
    var items = VA.sceneMenuPlan(model, {
      face: msg.face, parts: msg.parts, onPart: msg.onPart,
      form: form ? form.fid : null, edit: sceneTree && sceneTree.edit, selected: selectedFeatureId(),
      hidden: state.hiddenParts,
    });
    var frame = flyoutFrame.getBoundingClientRect();
    var at = { x: frame.left + msg.x, y: frame.top + msg.y };
    var host = nodes.flyout && nodes.flyout.open ? nodes.flyout : document.body;
    openMenu(items, at, frame, host, msg.face && items.length ? msg.face : null);
  }

  // One item chosen: the handler its form or tree twin runs.
  function runMenuItem(item) {
    var A = VA.MENU_ACTS;
    closeMenu();
    var model = currentModel();
    if (!model) return;
    if (item.act === A.add || item.act === A.remove) {
      postToPane(["edit", "click", String(item.faceId)]);
    } else if (item.act === A.bind) {
      openFeatureForm(item.fid, { click: { sha256: item.sha256, faceId: item.faceId } });
    } else if (item.act === A.edit) {
      openFeatureForm(item.fid);
    } else if (item.act === A.accept) {
      openFeatureForm(item.fid, { accept: true });
    } else if (item.act === A.unbind) {
      // Through the form, like the tick of "Bind the suggested faces": a write
      // the pane refuses is then answered where the reader is (formWrite).
      openFeatureForm(item.fid, { unbind: true });
    } else if (item.act === A.isolate) {
      var keep = VA.menuPartsOf(model, item.kind, item.id);
      state.hiddenParts = {};
      model.parts.forEach(function (p) {
        if (model.hasMesh(p.id) && keep.indexOf(p.id) === -1) state.hiddenParts[p.id] = true;
      });
      renderNav();
      syncSceneVisibility();
    } else if (item.act === A.hide || item.act === A.show) {
      onNavVisibility(item.kind, item.id, item.act === A.show);
    } else if (item.act === A.showAll) {
      state.hiddenParts = {};
      renderNav();
      syncSceneVisibility();
    } else if (item.act === A.goTo) {
      selectEntity({ kind: item.kind, id: item.id });
    } else if (item.act === A.viewSet) {
      // The form's own control, pressed from the menu.
      postToPane(["view", "set", item.key, item.value]);
    }
  }

  // What a menu asked of a form it opened, once the pane's edit for it has
  // read its faces: a face put in the set (Bind to), or the one suggested set
  // taken and ticked (Bind the suggested faces), or the feature let go (Unbind)
  // -- the very verbs a click in the scene, a click on the line, the tick and
  // the form's Unbind send. A form whose
  // suggestions are not one set is left open with nothing done.
  function formThen(edit) {
    var then = form && form.then;
    if (!then || !edit || !edit.read || edit.featureId !== form.fid) return;
    form.then = null;
    if (then.unbind) {
      formPress(["unbind", edit.edgeId, edit.direction, edit.topologyId]);
      return;
    }
    if (then.click) {
      var held = (edit.lines || []).some(function (l) { return l.faces.indexOf(then.click.faceId) !== -1; });
      if (edit.sha256 === then.click.sha256 && !held) postToPane(["edit", "click", String(then.click.faceId)]);
      return;
    }
    if (then.accept) {
      var proposed = (edit.suggestions || []).filter(function (s) { return !!s.proposal; });
      if (proposed.length !== 1) return;
      postToPane(["edit", "take", proposed[0].key]);
      formOk(false);
    }
  }

  function wireMenus() {
    if (typeof document === "undefined" || !document.addEventListener || !nodes.navtree) return;
    nodes.navtree.addEventListener("contextmenu", function (event) {
      var hit = event.target && event.target.closest ? event.target : null;
      var row = hit ? hit.closest("div.navtree__row[data-nav-kind]") : null;
      if (!row) return;
      if (openRowMenu(row.getAttribute("data-nav-kind"), row.getAttribute("data-nav-id"), event)) {
        event.preventDefault();
      }
    });
    // The column scrolled, or the page resized: what the menu was opened
    // over has moved, so it goes.
    nodes.navtree.addEventListener("scroll", closeMenu);
    window.addEventListener("resize", closeMenu);
  }

  function onPaneIdentity(msg) {
    if (!VA.paneIdentityWins(state.identity, msg)) return;
    // The pane read what this page read (its first post, usually): the same
    // events fold to the same record, so nothing is rebuilt under the pointer.
    var mine = (state.identity && state.identity.built_from_events) || [];
    var meshesSame = !Array.isArray(msg.installedMeshes) ||
      JSON.stringify(msg.installedMeshes) === JSON.stringify(state.installedMeshes);
    if (state.identity && msg.eventIds.length === mine.length && meshesSame) return;
    var started = typeof performance !== "undefined" ? performance.now() : 0;
    state.identity = msg.projection;
    if (Array.isArray(msg.installedMeshes)) state.installedMeshes = msg.installedMeshes;
    state.models = VA.buildModels(state.topologies, state.identity);
    renderNav();
    // ...and the Preview's records, which read the bindings too (a tick in
    // the form turns a cited dimension's "the value is the drawing's" on).
    if (preview) {
      preview.ctx.identity = state.identity;
      preview.records = VA.elementRecords(preview.ctx.topoProj, VA.previewRecordOptions(preview.ctx));
      paintPreview(true);
    }
    // How long the page took to take the pane's record in (the bind-latency
    // probe and the browser tier's timing line read it; nothing else does).
    if (typeof window !== "undefined" && started) {
      window.__identityApplied = { events: msg.eventIds.length, ms: Math.round(performance.now() - started) };
    }
  }

  // Select reveals (rule 2 of the_tree_sits_beside_the_3d_canvas_and_holds_
  // still, 2026-11-22): once per selection change (revealPending, set by
  // setSelected), after the paint that opened its path, the selection's own
  // row -- or, where the grouping lists none, the first row of what it owns
  // (VA.navSelectionRows) -- is brought into the column only if it is off
  // screen, and then by the least scroll that shows it. Never on a refresh
  // or a rebuild, which hold still instead (takeNavAnchor). Until 2026-11-22
  // the touching rows were revealed too, and the column moved for a row the
  // reader had not picked.
  function revealLitRows() {
    if (!revealPending) return;
    revealPending = false;
    var nav = nodes.navtree;
    var model = currentModel();
    var sel = state.focus.selected;
    if (!sel || !model || !nav || !nav.querySelectorAll || !nav.getBoundingClientRect) return;
    var keys = VA.navSelectionRows(VA.navPlan(model, state), model, sel);
    var row = navRows().filter(function (r) { return keys.indexOf(navRowKey(r)) !== -1; })[0];
    if (!row) return;
    var n = nav.getBoundingClientRect();
    var b = row.getBoundingClientRect();
    if (b.top < n.top) nav.scrollTop -= n.top - b.top + 8;
    else if (b.bottom > n.bottom) nav.scrollTop += b.bottom - n.bottom + 8;
  }

  // One selection across the seam. The page tells the pane what it has
  // selected with one verb, `model select node <id>` (syncSceneModel), which
  // in sweep mode is the rail's end row for that node; the pane's trees say
  // back whether it holds that row or has let go of it (VA.sceneInspectStep),
  // and a pane that let go is the reader letting go here too (unfreeze, the
  // one way to). With the pane closed no tree arrives, and none of this runs.
  var sceneInspectHeld = null;

  function syncSceneInspect() {
    if (!sceneTree || !flyoutLoaded) return;
    var sel = state.selection;
    var step = VA.sceneInspectStep(sceneTree, sel && sel.kind === "node" ? sel.id : null, sceneInspectHeld);
    sceneInspectHeld = step.held;
    if (step.letGo) unfreeze();
  }

  // --- the light crosses the seam (deliverable 3; the one hover since
  // 2026-11-10; the one resolver since 2026-11-12) ---------------------------
  //
  // The scene is told the page's ONE hover and ONE selection from the state,
  // never from the pointer (applyFocus -> syncPaneHover), as ONE verb:
  // `light <json>` (VA.sceneLightCommand) carries what the resolver says each
  // lights, in its two tiers -- the parts to glow at their resting look, the
  // bound faces to overlay, the elements to emphasise -- and the pane draws
  // exactly that, in either mode (apps/annotate/app.js's cmdLight). Until
  // 2026-11-12 the page posted `hover part|body|feature` for a tree row and
  // `highlight` for a hovered edge, sweep mode only, and the pane decided
  // what each lit and made its parts solid. The selected EDGE on a kinematic
  // page (or with a run loaded on this topology) still posts `highlight`: the
  // pick tint in the colour buffer that the rail's own selection wears
  // (selectedPaneTarget); nothing else does.
  //
  // Debounced (VA.PANE_HOVER_DEBOUNCE_MS, trailing) and computed from the
  // state when the timer fires: a pointer sweeping down a table posts
  // nothing until it settles, a command already posted is never posted
  // twice, and a clear is never cancelled by a later move, because the last
  // timer to fire computes it.
  var CLEAR_KEY = VA.annotateHighlightCommand().join(" ");
  var HOVER_CLEAR = ["hover", "clear"];
  var paneHoverTimer = null;
  var paneHighlightPosted = CLEAR_KEY;
  var paneLightPosted = null;

  function paneHighlightCommand() {
    var target = selectedPaneTarget();
    return target ? VA.annotateHighlightCommand(target.topologyId, target.edgeId)
      : VA.annotateHighlightCommand();
  }

  function paneLightCommand() {
    var model = currentModel();
    return VA.sceneLightCommand(VA.sceneLightOf(model, state.focus.hovered),
      VA.sceneLightOf(model, state.focus.selected));
  }

  function syncPaneHover() {
    if (paneHoverTimer !== null) clearTimeout(paneHoverTimer);
    var post = function () {
      var highlight = paneHighlightCommand();
      var key = highlight.join(" ");
      if (key !== paneHighlightPosted && postToPane(highlight)) paneHighlightPosted = key;
      var light = paneLightCommand();
      var lightKey = light.join(" ");
      if (lightKey !== paneLightPosted && postToPane(light)) paneLightPosted = lightKey;
    };
    // Nothing hovered posts its clears at once -- a pointer leaving a row
    // and arriving on the next within the debounce would otherwise coalesce
    // the clear away, and the pane would be told the same hover it already
    // holds (or has since dropped). A hover waits for the pointer to settle.
    if (!state.focus.hovered) { paneHoverTimer = null; post(); return; }
    paneHoverTimer = setTimeout(function () { paneHoverTimer = null; post(); }, VA.PANE_HOVER_DEBOUNCE_MS);
  }

  function clearPaneHover() {
    if (paneHoverTimer !== null) clearTimeout(paneHoverTimer);
    paneHoverTimer = null;
    paneHighlightPosted = CLEAR_KEY;
    paneLightPosted = null;
  }

  // A row anywhere else on the page that names an element hovers through one
  // delegated listener; the DAG's and the grid's marks register their own
  // (views/topology.js's hotHover, through ctx.onHot) and the tree's rows
  // theirs (views/nav.js, through onNavHover). A pointer arriving on nothing
  // -- outside the DAG pane and the tree, on no element's row -- lets any
  // hover this page set go, whichever surface set it: there is one pointer,
  // and it is demonstrably here (a mark rebuilt under the pointer by a paint
  // fires no mouseleave when the pointer later leaves it). The scene's own
  // hover is the scene's to clear.
  function wirePageHover() {
    if (typeof document === "undefined" || !document.addEventListener) return;
    document.addEventListener("mouseover", function (event) {
      var target = event.target;
      if (!target || !target.closest) return;
      if (target.closest("#topopane") || target.closest("#navtree")) return;
      var row = target.closest("[data-row-kind][data-id]");
      var el = row ? VA.parseElementKey(VA.elementKey(row.getAttribute("data-row-kind"),
        row.getAttribute("data-id"))) : null;
      if (el) {
        setHovered(VA.focusEntityOf(currentModel(), el.kind, el.id), "page");
      } else if (state.focus.hovered && hoverSource !== "scene") {
        setHovered(null, hoverSource);
      }
    });
  }

  // --- what the scene was told ----------------------------------------------
  //
  // What the scene was last told, so a paint that changed nothing posts nothing.
  var sceneModelPosted = null;
  var sceneSelectPosted = null;
  // The study-parts filter (`isolate parts …`) last posted. Not reset by the
  // pane's own state replies (its reply to this command would re-post it
  // forever): only by a re-drive, whose goto/sweep clears the pane's scope.
  var partScopePosted = null;
  // The selection the grid was last scrolled to, and the scene tree's last
  // selected row: both act on a CHANGE only.
  var seamScrolledTo = null;
  var sceneTreeSelected = null;

  // The page's lit set, as the pane emphasizes it: a kinematic study's own,
  // a chain study's chain, or null (the whole walk).
  function pageLitSet() {
    var topoProj = currentTopology();
    if (state.mode === "kinematic") {
      return VA.kinematicLitSet(VA.findKinematicStudy(state.kinematic, state.kinematicId),
        topoProj);
    }
    return state.mode === "topology" ? VA.studyLitSet(currentStudy(), topoProj) : null;
  }

  // --- side by side · 3D · DAG (VA.PANE_VIEWS) -------------------------------
  //
  // The middle's view is a class on the shell, and only while the pane is
  // open: closed, the DAG has the middle whatever the choice.
  function applyPaneView() {
    if (!nodes.shell || !nodes.shell.classList) return;
    var open = !!(nodes.flyout && nodes.flyout.open);
    nodes.shell.classList.toggle("tv--view-3d", open && state.paneView === "3d");
    nodes.shell.classList.toggle("tv--view-dag", open && state.paneView === "dag");
    // A view takes its floor from different neighbours: the grid re-fitted.
    applyPaneWidth();
  }

  function setPaneView(id) {
    if (!VA.isPaneView(id) || id === state.paneView) return;
    state.paneView = id;
    VA.writeStoredPaneView(widthStore(), id);
    writePaneViewUrl(id);
    applyPaneView();
    // The toolbar's pressed button and the map at its region's new width.
    render();
  }

  function writePaneViewUrl(id) {
    if (typeof window === "undefined" || !window.history || !window.history.replaceState ||
        !window.location) return;
    var search = VA.withPaneViewParam(window.location.search, id);
    if (search === window.location.search) return;
    try {
      window.history.replaceState(window.history.state, "",
        window.location.pathname + search + (window.location.hash || ""));
    } catch (err) {
      // A page that cannot rewrite its URL (file://, a sandbox) still switches.
    }
  }

  // The toolbar again, with the handlers of the last paint: the pane opening
  // or closing adds or takes away the view control and the leaders' state.
  var repaintToolbarFn = null;
  function repaintToolbar() { if (repaintToolbarFn) repaintToolbarFn(); }

  function bodyInk(tint) {
    try {
      var v = window.getComputedStyle(document.documentElement)
        .getPropertyValue("--tv-body-ink-" + tint);
      return v ? v.trim() : null;
    } catch (err) {
      return null;
    }
  }

  function syncSceneModel() {
    if (!nodes.flyout || !nodes.flyout.open || !flyoutLoaded) return;
    // ...and each part in its body's DAG ink, so one palette is seen in the
    // DAG, the grid and the scene.
    var model = [VA.sceneLitCommand(pageLitSet()), ["model", "unlit", state.unlitStyle],
      VA.sceneTintCommand(currentTopology(), bodyInk)];
    var key = JSON.stringify(model);
    if (key !== sceneModelPosted && model.every(postToPane)) sceneModelPosted = key;
    var scope = VA.partScopeCommand(VA.litPartIds(currentTopology(), pageLitSet()));
    var scopeKey = scope.join(" ");
    if (state.mode !== "stack" && scopeKey !== partScopePosted && postToPane(scope)) {
      partScopePosted = scopeKey;
    }
    var sel = state.selection && state.selection.kind === "node"
      ? ["model", "select", "node", state.selection.id] : ["model", "select", "clear"];
    var selKey = sel.join(" ");
    if (selKey !== sceneSelectPosted && postToPane(sel)) sceneSelectPosted = selKey;
    // The pane scopes its own element list to the selected node
    // (`filter-element`): in bind mode its list is otherwise the open
    // study's elements, which need not touch the node at all (measured
    // 2026-11-11: the pitch link's lower centre under the pitch-link joint
    // study -- none of its seven elements). The page then cuts a feature's
    // rows out of that list by the edges at its node (VA.sceneRowsForFeature),
    // so the selected feature's body is exactly its node's elements; a second
    // feature row opened in bind mode without being selected has none to
    // show, and the lesson says so. No node selected lifts the scope.
    var scopeTo = state.selection && state.selection.kind === "node"
      ? ["filter-element", state.selection.id] : ["filter-element"];
    var scopeToKey = scopeTo.join(" ");
    if (state.mode !== "stack" && scopeToKey !== sceneFilterPosted && postToPane(scopeTo)) {
      sceneFilterPosted = scopeToKey;
    }
    syncSceneVisibility();
  }

  // The tree's hidden parts, onto the scene: hide what is newly hidden, show
  // what came back, by part id (the pane resolves a part id to its mesh as
  // `isolate parts` does). Posted again from nothing whenever the scene
  // reloads (sceneVisibilityPosted is cleared with the other posted keys).
  var sceneVisibilityPosted = null;
  var sceneFilterPosted = null;
  function syncSceneVisibility() {
    if (!nodes.flyout || !nodes.flyout.open || !flyoutLoaded) return;
    var model = currentModel();
    if (!model) return;
    var hidden = Object.keys(state.hiddenParts).filter(function (p) { return model.hasMesh(p); }).sort();
    var key = hidden.join(" ");
    if (key === sceneVisibilityPosted) return;
    var before = (sceneVisibilityPosted || "").split(" ").filter(Boolean);
    var ok = true;
    before.forEach(function (p) { if (hidden.indexOf(p) === -1) ok = postToPane(["show", p]) && ok; });
    hidden.forEach(function (p) { if (before.indexOf(p) === -1) ok = postToPane(["hide", p]) && ok; });
    if (ok) sceneVisibilityPosted = key;
  }

  // A selection made anywhere brings its grid row into view in the grid's
  // region -- an edge's own row, a node's the row its seam is above -- by the
  // grid's own scroller (the map brings its own element into view,
  // views/map.js). Never the document, which does not scroll: `scrollIntoView` would also move every
  // scrolled ancestor, sliding another row under a pointer that has not moved,
  // and that row's hover would take the scene's highlight off the selection.
  function scrollSelectionIntoView() {
    var sel = state.selection;
    var key = sel ? sel.kind + "|" + sel.id : null;
    if (key === seamScrolledTo) return;
    seamScrolledTo = key;
    if (!sel) return;
    var edgeId = sel.id;
    var grid = gridScroller();
    // A feature's own row, where the grid lists features
    // (the_grid_is_the_checklist); else the row its seam is above, off the
    // paint's own plan.
    var row = grid && sel.kind === "node"
      ? grid.querySelector('tr.tvrow[data-row-kind="node"][data-id="' + sel.id + '"]') : null;
    if (!row && sel.kind === "node") {
      var seams = VA.lastTopoRender && VA.lastTopoRender.boundaryEdge;
      edgeId = seams ? seams[sel.id] || null : null;
    }
    if (!row) row = grid && edgeId ? grid.querySelector('tr.tvrow[data-row-kind="edge"][data-id="' + edgeId + '"]') : null;
    if (row) {
      var head = grid.querySelector(".tv__head");
      bringIntoView(grid, row, head ? head.offsetHeight : 0);
    }
  }

  // Scroll `box` the least that puts `node` inside it, under a `top` inset.
  function bringIntoView(box, node, inset) {
    if (!box.getBoundingClientRect || !node.getBoundingClientRect ||
        !(box.scrollHeight > box.clientHeight)) return;
    var b = box.getBoundingClientRect();
    var top = b.top + inset;
    var bottom = b.top + box.clientHeight;
    var r = node.getBoundingClientRect();
    if (r.top < top) box.scrollTop -= top - r.top;
    else if (r.bottom > bottom) box.scrollTop += Math.min(r.bottom - bottom, r.top - top);
  }

  // A pick in the scene selects its row in the scene's rail, and the tree it
  // sends here marks that row: a newly selected row naming an element of this
  // page's topology selects it here (VA.sceneRowElement), so the pick and a
  // click on its contributor row arrive at the same state.
  function followScenePick(tree) {
    var found = null;
    var walk = function (rows) {
      (rows || []).forEach(function (row) {
        if (row.selected) found = row.key;
        walk(row.rows);
      });
    };
    walk(tree && tree.rows);
    if (found === sceneTreeSelected) return;
    sceneTreeSelected = found;
    // A bind-mode element row the pane selected is the pane's own binding
    // step ("select this element, then click a face"), under the feature
    // whose body lists it -- not a selection of the edge here, which would
    // close that feature's row over it. (Until 2026-11-11 the mirror's key
    // for an element row carried no edge, so this was the behaviour by
    // accident; it is the behaviour on purpose now.)
    if (String(found || "").indexOf(VA.SCENE_ELEMENT_ROOT) === 0) return;
    var target = VA.sceneRowElement(found, currentTopology(), pageLitSet());
    if (!target) return;
    // The end row of the node already selected here is the pane answering
    // this page's own `model select node` -- an interface stays the
    // interface, not the first feature of its node.
    if (target.kind === "node" && state.selection && state.selection.kind === "node" &&
        state.selection.id === target.id) return;
    // A joint end the pane selected is that node's FEATURE here (the row its
    // body is drawn under, featureEntityOfNode); a contributor or a bind-mode
    // element is its edge. The same entity already selected is nothing new.
    var entity = target.kind === "node" ? featureEntityOfNode(target.id)
      : VA.focusEntityOf(currentModel(), target.kind, target.id);
    if (!entity || VA.sameFocus(entity, state.focus.selected)) return;
    hideCrop();
    selectFromScene(entity);
  }

  // After every paint: the scene told, the grid row brought up.
  function followSeam() {
    syncSceneModel();
    scrollSelectionIntoView();
  }

  // --- Fit and the `0` key ------------------------------------------------------
  //
  // The map owns its own view -- the wheel zooms it about the pointer and a
  // drag pans it (views/map.js) -- and Fit fits the whole map to its region
  // again (`mapFit`). `0` is Fit, from anywhere on the page but a field.

  // The grid's scroller, in its own region.
  function gridScroller() {
    return nodes.topogrid && nodes.topogrid.querySelector
      ? nodes.topogrid.querySelector(".tv__gridscroll") : null;
  }

  function fitDag() {
    if (nodes.pane && typeof nodes.pane.mapFit === "function") nodes.pane.mapFit();
  }

  // Fit can do nothing while the map is at its fit, so it is not shown then
  // -- hidden in its place, so the buttons beside it do not move as the
  // reader pans (views/map.js reports each view through `onMapView`).
  function showFit() {
    var fit = nodes.toolbar && nodes.toolbar.querySelector && nodes.toolbar.querySelector("#dag-fit");
    var view = nodes.pane && typeof nodes.pane.mapView === "function" ? nodes.pane.mapView() : null;
    if (fit) fit.style.visibility = view && view.auto ? "hidden" : "";
  }

  // The context the pane was last painted from.
  var paneCtx = null;

  // Wired once per document: a harness that boots the page a second time
  // (every real-data probe does, to install fixtures) would otherwise stack
  // a second copy of the listener, and one key would fit twice.
  var fitKeyWired = false;

  function wireFitKey() {
    if (typeof document === "undefined" || !document.addEventListener || fitKeyWired) return;
    fitKeyWired = true;
    document.addEventListener("keydown", function (event) {
      if (event.key !== "0" || event.ctrlKey || event.metaKey || event.altKey) return;
      var t = event.target;
      var tag = t && t.tagName ? t.tagName.toLowerCase() : "";
      if (tag === "input" || tag === "textarea" || tag === "select" ||
          (t && t.isContentEditable)) return;
      fitDag();
    });
  }

  // --- the two resize drags (viewer_leader_grid_legibility) ----------------
  //
  // The pane renders the grips (views/topology.js's resizeGrip); the drag
  // itself has to live out here, because the listeners belong on the DOCUMENT
  // rather than on the grip. Every pointermove re-renders the pane, which
  // destroys the node the pointer went down on -- a pointer capture on the
  // grip would end the drag on its own first frame.
  //
  // What the drag measures FROM is snapshotted at pointerdown (resizeFrom
  // below) and the delta is applied to that, never to the live value: a
  // re-render mid-drag rebuilds the grip carrying the new numbers, and
  // reading them back per move compounds every frame into a runaway.
  var resizeFrame = null;

  // One paint per animation frame, not one per raw pointermove: a real
  // topology's pane is a full SVG plus a row per edge, and a browser fires
  // moves far faster than it can rebuild that.
  function scheduleResizePaint() {
    if (resizeFrame !== null) return;
    var raf = (typeof window !== "undefined" && window.requestAnimationFrame)
      ? window.requestAnimationFrame.bind(window)
      : function (fn) { return setTimeout(fn, 16); };
    resizeFrame = raf(function () { resizeFrame = null; render(); });
  }

  // localStorage, or null where there is none to have (the node fast tier's
  // DOM shim, a browser with storage disabled, a file:// page in a
  // configuration that throws on access). Reaching for it is wrapped here as
  // well as inside the read/write pair: on some file:// configurations even
  // TOUCHING window.localStorage throws, which is before either of those
  // functions gets a chance to catch anything.
  //
  // Shared by every remembered size (the column's, the Preview's, the nav's,
  // the flyout's); the KEYS are the pure layer's, one per control.
  function widthStore() {
    try {
      return (typeof window !== "undefined" && window.localStorage) || null;
    } catch (err) {
      return null;
    }
  }

  // The remembered width onto the column right of the DAG, or -- with none
  // remembered -- the grid's own width, so the grid fits it with no sideways
  // scroll (Jeff, 2026-11-09: "The gridview ideally would fully fit with no
  // horizontal scroll bar"). The window still caps it (topology.css).
  //
  // The default leaves the middle room for the 3D pane beside a DAG a drawing
  // can be read in (MIDDLE_KEEPS, with the tree's own column): at 1600 wide
  // the grid's whole width would leave the DAG under 100px.
  function applyPaneWidth() {
    if (!nodes.main || !nodes.main.style) return;
    var w = state.sideWidth;
    if (w === null) {
      var room = (typeof window !== "undefined" && window.innerWidth) || 0;
      w = VA.topoTableWidth() + GRID_GUTTER;
      if (room > 0) w = Math.min(w, Math.max(PANE_DEFAULT_MIN, room - MIDDLE_KEEPS));
    }
    nodes.main.style.width = w + "px";
    keepGridInWindow();
  }

  // The grid's right edge never leaves the window (ISSUE_20261201_a_grid_
  // width_remembered_from_a_wider_window_runs_past_a_narrower_one): a width
  // remembered at 2560 is wider than a 1440 window leaves once the tree and
  // the 3D pane's floor have theirs, and the stylesheet's cap cannot know
  // either. So the overrun is MEASURED, off the laid-out row, and taken off the
  // grid -- never written back, so a wider window gets the remembered width
  // again. Run on read, on every window resize and on every view change
  // (applyPaneView). Taken off the width as laid out, which the stylesheet's
  // cap may already have cut below the one written. Nothing to measure (the
  // DOM shim): nothing done.
  //
  // The 3D view only, where the pane's floor is its own min-content and
  // nothing re-clamps it afterwards. In side by side the pane is the one that
  // gives way (refitPane, after this on a window resize): measured before it
  // does, the row's overrun is the pane's stale width, and taking it off the
  // grid left the map 155 px instead of 485 after a 5120-to-1920 shrink.
  function keepGridInWindow() {
    if (!nodes.main.getBoundingClientRect || typeof document === "undefined" ||
        !document.documentElement) return;
    if (!nodes.shell || !nodes.shell.classList || !nodes.shell.classList.contains("tv--view-3d")) return;
    var edge = document.documentElement.clientWidth;
    var box = nodes.main.getBoundingClientRect();
    var over = box.right - edge;
    if (!(edge > 0) || !(over > 0)) return;
    nodes.main.style.width = Math.max(0, Math.floor(box.width - over)) + "px";
  }
  // The grid region's vertical scrollbar, beside the table it scrolls.
  var GRID_GUTTER = 16;
  // What the default column width leaves the tree and the middle: the tree's
  // own 300px, the 3D pane with room to be resized, and a readable DAG beside
  // it (at 1920 the pane was pinned at its floor with 1060). Never below the
  // 560px the results' chart is drawn for (the kinematic page's).
  var MIDDLE_KEEPS = 1260;
  var PANE_DEFAULT_MIN = 560;

  // The remembered height onto the Preview, or nothing at all -- the
  // stylesheet's own height stands.
  function applyPreviewHeight() {
    if (!nodes.detail || state.previewHeight === null) return;
    nodes.detail.style.height = state.previewHeight + "px";
  }

  function previewHeightNow() {
    var measured = nodes.detail && nodes.detail.offsetHeight;
    if (typeof measured === "number" && measured > 0) return measured;
    if (state.previewHeight !== null) return state.previewHeight;
    return VA.PREVIEW_HEIGHT.min;
  }

  // The height the Preview and the grid share: the column less every child
  // that does not give way to them. The study's summary scrolls itself and
  // gives way to nothing here, so it counts as what it takes now.
  function previewRoom() {
    var h = nodes.main && nodes.main.clientHeight;
    if (!(typeof h === "number" && h > 0)) return 0;
    var kids = nodes.main.children || [];
    for (var i = 0; i < kids.length; i++) {
      if (kids[i] === nodes.detail || kids[i] === nodes.topogrid) continue;
      var k = kids[i].offsetHeight;
      if (typeof k === "number" && k > 0) h -= k;
    }
    return Math.max(0, h);
  }

  // The remembered nav width onto the nav, fitted to the window it is shown
  // in (VA.clampNavWidth's half-window cap) -- or nothing, leaving the
  // stylesheet's width standing.
  function applyNavWidth() {
    if (!nodes.navtree || state.navWidth === null) return;
    var room = (typeof window !== "undefined" && window.innerWidth) || 0;
    nodes.navtree.style.width = VA.clampNavWidth(state.navWidth, room) + "px";
  }

  function navWidthNow() {
    var measured = nodes.navtree && nodes.navtree.offsetWidth;
    if (typeof measured === "number" && measured > 0) return measured;
    if (state.navWidth !== null) return state.navWidth;
    return VA.NAV_WIDTH.min;
  }

  // The form's width onto the form, the nav's way. Written whether or not a
  // form is open, so the next one opens at it.
  function applyFormWidth() {
    if (!nodes.navform || state.formWidth === null) return;
    var room = (typeof window !== "undefined" && window.innerWidth) || 0;
    nodes.navform.style.width = VA.clampNavWidth(state.formWidth, room) + "px";
  }

  function formWidthNow() {
    var measured = nodes.navform && nodes.navform.offsetWidth;
    if (typeof measured === "number" && measured > 0) return measured;
    if (state.formWidth !== null) return state.formWidth;
    return VA.NAV_WIDTH.min;
  }

  // What a drag on the divider measures FROM. In a browser the pane's own
  // laid-out width, which is what makes the first drag continuous with
  // whatever the stylesheet declared; the remembered width where there is one;
  // and the clamp's minimum in the DOM shim, which has no layout to measure.
  function paneWidthNow() {
    var measured = nodes.main && nodes.main.offsetWidth;
    if (typeof measured === "number" && measured > 0) return measured;
    if (state.sideWidth !== null) return state.sideWidth;
    return VA.TOPO_PANE_WIDTH.min;
  }

  // The divider is static markup (topology.html), so it is wired once at boot
  // rather than per render -- which also means a re-render mid-drag cannot
  // destroy the node the gesture started on, the problem the column grip's own
  // re-focus dance exists to work around. Every divider on this page is that
  // shape, so they share one wiring function and differ only in the spec they
  // carry; a row divider (`axis: "y"`) takes the up and down arrows.
  function wireDivider(divider, spec) {
    if (!divider) return;
    var keys = spec.axis === "y" ? ["ArrowUp", "ArrowDown"] : ["ArrowLeft", "ArrowRight"];
    divider.onpointerdown = function (event) {
      if (event && event.preventDefault) event.preventDefault();
      onResizeStart(spec, event);
    };
    divider.onkeydown = function (event) {
      var key = event && event.key;
      if (keys.indexOf(key) === -1) return;
      if (event.preventDefault) event.preventDefault();
      onResizeNudge(spec, (event.shiftKey ? 40 : 8) * (key === keys[1] ? 1 : -1));
    };
  }

  function wireFlyoutDivider() {
    wireDivider(nodes.flyoutDivider, { kind: "flyout" });
  }

  // How much window there is to divide between the flyout and THE DAG: the
  // window, less the left column and less the column right of the DAG (the
  // settings bar, the grid and the Preview), neither of which is the scene's
  // to take.
  //
  // Read at the moment of the gesture, never cached: every term moves (a
  // reader can resize the window, and each column has its own divider), so a
  // remembered number would be honest only until one was touched. 0 where
  // there is nothing to measure (the DOM shim), which the clamp reads as "no
  // layout to go on" and answers with its px max. Deliberately reads neither
  // the panel nor the DAG, so there is no circularity.
  function roomBesideFlyout() {
    var room = (typeof window !== "undefined" && window.innerWidth) || 0;
    if (!room) return 0;
    var taken = 0;
    [nodes.left, nodes.main, nodes.sideDivider, nodes.navDivider].forEach(function (node) {
      var w = node && node.offsetWidth;
      if (typeof w === "number" && w > 0) taken += w;
    });
    return Math.max(0, room - taken);
  }

  // How much of that has to be left for the page beyond the clamp's own
  // floor: nothing. The DAG region draws the map, which fits itself to
  // whatever region it is given (views/map.js, VA.mapFitView), so it has no
  // width of its own to protect; VA.clampFlyoutWidth reads 0 as "nothing
  // measured" and keeps its reserve (VA.FLYOUT_WIDTH.reserve) for the region.
  // Until the rails retired (2026-11-17) this measured their SVG's width.
  function graphNeed() {
    return 0;
  }

  // The remembered flyout width onto the dialog, or nothing at all -- same
  // contract as applyPaneWidth: an unset preference leaves the stylesheet's
  // own width standing rather than overwriting it with a number from JS.
  function applyFlyoutWidth() {
    if (!nodes.flyout || state.flyoutWidth === null) return;
    nodes.flyout.style.width = state.flyoutWidth + "px";
  }

  // What a drag on the flyout's divider measures FROM -- the same three-way
  // fallback paneWidthNow uses, and for the same reasons.
  // With no width the reader chose, the pane takes half of the middle -- the
  // window less the left column and the grid's column -- and the DAG the other
  // half (the shell sizes the pane's region; ISSUE_20261112_at_3840_the_3d_
  // pane_is_a_narrow_strip_under_the_sweep_bar). No layout to measure: what
  // the stylesheet declared.
  function flyoutDefaultWidth() {
    var room = roomBesideFlyout();
    return room > 0 ? Math.round(room / 2) : flyoutWidthNow();
  }

  function flyoutWidthNow() {
    var measured = nodes.flyout && nodes.flyout.offsetWidth;
    if (typeof measured === "number" && measured > 0) return measured;
    if (state.flyoutWidth !== null) return state.flyoutWidth;
    return VA.FLYOUT_WIDTH.min;
  }

  function resizeFrom(spec) {
    if (spec && spec.kind === "pane") {
      return { kind: "pane", width: paneWidthNow() };
    }
    if (spec && spec.kind === "preview") {
      return { kind: "preview", height: previewHeightNow(), room: previewRoom() };
    }
    if (spec && spec.kind === "flyout") {
      return { kind: "flyout", width: flyoutWidthNow() };
    }
    // The nav's divider sizes whichever of the tree and the form has the
    // column (navColumn): never the hidden one.
    if (spec && spec.kind === "nav" && form) {
      return { kind: "form", width: formWidthNow() };
    }
    if (spec && spec.kind === "nav") {
      return { kind: "nav", width: navWidthNow() };
    }
    if (spec && spec.kind === "column") {
      var column = VA.topoColumn(spec.cls);
      return { kind: "column", cls: spec.cls, width: column ? column.width : 0 };
    }
    return null;
  }

  // The arithmetic is the pure layer's (VA.setTopoColumnWidth and the
  // *AfterDrag functions): this shell holds no resize maths of its own, and
  // the column width is written into the ONE COLUMNS array the head table and
  // the body table both take their <col> widths from.
  function applyResize(from, dx) {
    if (!from) return;
    if (from.kind === "column") {
      VA.setTopoColumnWidth(from.cls, from.width + dx);
    } else if (from.kind === "pane") {
      // The sign inversion (the pane is RIGHT of its divider) is
      // VA.paneWidthAfterDrag's, not this shell's -- same division of labour
      // as the other two branches. Applied to the node immediately rather
      // than waiting for the render this drag schedules: the pane's width is
      // pure layout, and moving it a frame early is what makes the drag feel
      // attached to the pointer even while a big topology repaints.
      state.sideWidth = VA.paneWidthAfterDrag(from.width, dx);
      applyPaneWidth();
    } else if (from.kind === "preview") {
      // BELOW its divider: dragging up makes it taller (the pure layer's sign).
      state.previewHeight = VA.previewHeightAfterDrag(from.height, dx, from.room);
      applyPreviewHeight();
    } else if (from.kind === "flyout") {
      // The OPPOSITE sign inversion to the pane's, and for the same structural
      // reason: this panel is LEFT of its divider, so dragging right widens it.
      // Both live in the pure layer (VA.flyoutWidthAfterDrag), not here.
      state.flyoutWidth = VA.flyoutWidthAfterDrag(from.width, dx, roomBesideFlyout(), graphNeed());
      applyFlyoutWidth();
    } else if (from.kind === "nav") {
      // LEFT of its divider, like the flyout: dragging right widens it.
      state.navWidth = VA.navWidthAfterDrag(from.width, dx,
        (typeof window !== "undefined" && window.innerWidth) || 0);
      applyNavWidth();
    } else if (from.kind === "form") {
      // The same column, the same sign.
      state.formWidth = VA.navWidthAfterDrag(from.width, dx,
        (typeof window !== "undefined" && window.innerWidth) || 0);
      applyFormWidth();
    }
  }

  // Does a resize of this kind change what the PAGE paints? The pane and the
  // grid's columns do -- they are part of the page's own layout, and the pane's
  // content is re-serialised at its new width. The flyout does not: it is a
  // position: fixed dialog whose only child is an iframe, so a repaint of the
  // DAG on every pointermove of its seam would be a full SVG rebuild per frame
  // for no visible difference.
  // The Preview's height neither: it is a box in a flex column, and nothing the
  // pane draws depends on it.
  function resizeRepaints(kind) {
    return kind !== "flyout" && kind !== "preview";
  }

  function onResizeStart(spec, event) {
    var from = resizeFrom(spec);
    // A row divider measures the pointer's travel down the page.
    var axis = spec && spec.axis === "y" ? "clientY" : "clientX";
    var start = event && typeof event[axis] === "number" ? event[axis] : 0;
    var move = function (ev) {
      applyResize(from, ev[axis] - start);
      if (resizeRepaints(from.kind)) scheduleResizePaint();
    };
    var end = function () {
      document.removeEventListener("pointermove", move);
      document.removeEventListener("pointerup", end);
      document.removeEventListener("pointercancel", end);
      document.body.classList.remove("tv-resizing");
      document.body.classList.remove("tv-resizing-row");
      // What the drag resized (`from`), which for the nav's divider is the
      // form while one is open.
      rememberWidth(from);
    };
    document.addEventListener("pointermove", move);
    document.addEventListener("pointerup", end);
    document.addEventListener("pointercancel", end);
    // A drag across a grid is otherwise a text selection, and the cursor
    // reverts to whatever it is over the moment it leaves the 7px grip.
    document.body.classList.add("tv-resizing");
    if (axis === "clientY") document.body.classList.add("tv-resizing-row");
  }

  // The keyboard path: the grip is focusable and the arrow keys nudge it (with
  // shift for a coarse step), so neither resize needs a pointer at all.
  //
  // The re-focus is not a nicety. render() rebuilds the header, which destroys
  // the very node the keydown came from, so focus falls back to <body> and the
  // SECOND arrow press goes nowhere -- one nudge per tab-to-the-grip, which
  // reads as the control being broken. The grips carry `data-resize` for
  // exactly this (and for a test to find them by what they resize rather than
  // by their position in the header).
  function onResizeNudge(spec, dx) {
    var from = resizeFrom(spec);
    applyResize(from, dx);
    if (resizeRepaints(spec.kind)) render();
    rememberWidth(from);
    // The dividers are static markup and survive a render, so each keeps its
    // own focus and needs none of what follows -- which exists because
    // render() rebuilds the column header and destroys the grip the keydown
    // came from.
    if (spec.kind === "pane" || spec.kind === "preview" || spec.kind === "flyout" ||
        spec.kind === "nav") return;
    var key = spec.kind + (spec.cls ? ":" + spec.cls : "");
    var grip = document.querySelector('[data-resize="' + key + '"]');
    if (grip && grip.focus) grip.focus();
  }

  // Written at the END of a gesture, never per pointermove: a drag fires
  // hundreds of moves and a localStorage write is synchronous.
  function rememberWidth(spec) {
    if (!spec) return;
    if (spec.kind === "pane" && state.sideWidth !== null) {
      VA.writeStoredPaneWidth(widthStore(), state.sideWidth);
    } else if (spec.kind === "preview" && state.previewHeight !== null) {
      VA.writeStoredPreviewHeight(widthStore(), state.previewHeight);
    } else if (spec.kind === "nav" && state.navWidth !== null) {
      VA.writeStoredNavWidth(widthStore(), state.navWidth);
    } else if (spec.kind === "form" && state.formWidth !== null) {
      VA.writeStoredFormWidth(widthStore(), state.formWidth);
    } else if (spec.kind === "flyout" && state.flyoutWidth !== null) {
      flyoutWanted = state.flyoutWidth;
      VA.writeStoredFlyoutWidth(widthStore(), state.flyoutWidth,
        roomBesideFlyout(), graphNeed());
    }
  }

  // --- render ----------------------------------------------------------------

  // The one error seam (deliverable 1, viewer_error_surface_and_layout): every
  // path that reaches `render` -- the boot chain, a reload, a gesture, a click
  // -- now goes through this wrapper instead of the real paint() directly, so
  // a throw from ANYWHERE inside a render (not just a rejected promise before
  // it) is caught in exactly one place rather than needing a try/catch in
  // every view. This is what the 2026-09-09 incident's silently-empty DAG
  // pane was missing: `onReload`'s `.then(render)` had nothing after it, so a
  // throw from inside render() itself became an unhandled rejection and the
  // page just sat there looking unchanged.
  function render() {
    try {
      paint();
    } catch (err) {
      renderCrash(err);
    }
  }

  function renderCrash(err) {
    // A crash is said whether or not anything was read.
    var page = document.documentElement;
    if (page && page.classList) page.classList.remove("page-waiting");
    VA.renderCrashBanner(nodes.banner, err);
  }

  // A repo document's link from this page, which sits at apps/viewer/ --
  // offered only where the transport reaches docs/ at all (paint's
  // `canReadWorksheets`, the worksheet's own test).
  function docsHref(path) {
    return "../../" + path;
  }

  function pageIsMock() {
    return typeof window !== "undefined" && window.location &&
      /[?&]mock=1/.test(window.location.search);
  }

  // The study's one sheet, drawn in the shell's place when the address asks
  // for it and the study has one; true when it is drawn. Anything else --
  // no data yet, a folder still to connect, a study with no sheet -- is the
  // page as it always is.
  function paintSheet() {
    var study = sheetWanted && state.mode === "kinematic"
      ? VA.findKinematicStudy(state.kinematic, state.kinematicId) : null;
    var model = study ? VA.kinematicSheet(study, {
      decimals: state.kinematic && state.kinematic.display_decimals,
      topologies: state.topologies, crops: state.crops, config: VA.CONFIG,
    }) : null;
    var root = document.documentElement;
    if (sheetWanted && waiting() && nodes.sheet) {
      // The sheet's own blank page until the study is read: never the shell.
      VA.clear(nodes.sheet);
      nodes.sheet.hidden = true;
      if (root && root.classList) root.classList.add("sheet-on");
      return true;
    }
    if (!model || !nodes.sheet) {
      if (nodes.sheet) nodes.sheet.hidden = true;
      if (root && root.classList) root.classList.remove("sheet-on");
      return false;
    }
    VA.renderKinematicSheet(nodes.sheet, model, {
      backHref: VA.viewerLink({ kinematic: study.id, mock: pageIsMock() }),
      onPrint: function () { window.print(); },
    });
    nodes.sheet.hidden = false;
    if (root && root.classList) root.classList.add("sheet-on");
    // The print dialog names its file after the page.
    document.title = model.title;
    return true;
  }

  function paint() {
    // Nothing read yet: the shell keeps its place and shows nothing -- not
    // a squeezed title, a toolbar or an empty tree (topology.css).
    markWaiting();
    if (paintSheet()) return;
    VA.renderBanner(nodes.banner, bannerState(), {
      // Guarded: the banner only ever offers these when an FSA adapter exists,
      // but a no-adapter boot still renders a banner, and a button whose
      // handler throws is worse than one that is absent.
      onConnect: function () { if (adapter) gesture(adapter.connect()); },
      onReconnect: function () { if (adapter) gesture(adapter.reconnect()); },
      // `.catch` before `.then(render)`, the same shape gesture() already has
      // below: a rejected load() (the adapter losing the folder mid-session,
      // say) used to be an unhandled rejection with a no-op Reload button --
      // now it lands in state.error and the banner says so.
      onReload: function () {
        load().catch(function (err) {
          state.error = String(err && err.message || err);
        }).then(render);
      },
      onRebuild: onRebuild,
    });

    renderNav();

    var topoProj = currentTopology();
    var study = currentStudy();
    var stackProj = currentStack();
    var showTopology = state.mode === "topology";
    var showKinematic = state.mode === "kinematic";
    var showStack = !showTopology && !showKinematic;
    var kinematicStudy = showKinematic
      ? VA.findKinematicStudy(state.kinematic, state.kinematicId) : null;
    // The kinematic page draws its topology's model (2026-10-26): the same
    // DAG a chain study's page draws, with the kinematic study's lit set in
    // place of a chain, its contributor table under it and its results in the
    // right-hand pane (2026-10-28). A study whose topology the projection does
    // not carry has no model to draw.
    var showDag = showTopology || (showKinematic && !!topoProj);
    var livePoseIndex = showKinematic ? poseIndex(kinematicStudy) : null;
    // A pose this page wrote into the URL leaves with the study.
    if (!showKinematic && poseUrlWritten) writePoseUrl(null, null);
    var kinematicStack = showKinematic && topoProj
      ? VA.kinematicStack(kinematicStudy, topoProj, state.kinematicStop,
          state.kinematic && state.kinematic.display_decimals,
          VA.readSubStackFolds(widthStore(), state.kinematicId), livePoseIndex)
      : null;

    nodes.toolbar.style.display = showDag ? "" : "none";
    nodes.topojoint.style.display = showTopology ? "" : "none";
    nodes.pane.style.display = showDag ? "" : "none";
    if (nodes.topogrid) nodes.topogrid.style.display = showDag ? "" : "none";
    // A page with no DAG (a stack, a study with no model) gives the column
    // right of it the middle too.
    if (nodes.shell && nodes.shell.classList) nodes.shell.classList.toggle("tv--nodag", !showDag);
    applyPaneView();
    nodes.totals.style.display = showTopology ? "" : "none";
    nodes.stackview.style.display = showStack ? "" : "none";

    // The legend ("how to read the map and the grid") is a topology-mode concept, always
    // offered there. The worksheet is offered wherever the SELECTED node
    // carries one -- a topology's own `worksheet_file` (deliverable 4) reads
    // through the identical field a stack's does, so the same toggle serves
    // both -- and a selected study whose chain re-expresses a folded stack
    // offers that stack's sheet instead (VA.worksheetSubject). A
    // subject with none either way hides the toggle exactly as a
    // worksheet-less stack always did. Close whichever
    // dialog no longer has anything to show: switching modes or nodes with one
    // open is a real path (click a nav row while reading either) and a stale
    // dialog sitting open would be confusing about which page it is even
    // talking about.
    // Neither mode offers a control it cannot service (viewer_http_transport,
    // the same "capabilities(), never the adapter's type" rule forge's own
    // two-transport apps use): the sibling-data-mount served candidate cannot
    // reach docs/ at all, so a worksheet is unreachable no matter what
    // worksheet_file says. An adapter with no capabilities() method (FSA,
    // memory, node-fs) is read as fully capable.
    var canReadWorksheets = !adapter || typeof adapter.capabilities !== "function" ||
      adapter.capabilities().worksheets !== false;
    var sheet = worksheetSubject();
    var hasWorksheet = canReadWorksheets && !!(sheet && sheet.worksheet_file);
    nodes.legendToggle.style.display = showTopology ? "" : "none";
    nodes.worksheetToggle.style.display = hasWorksheet ? "" : "none";
    if (!showTopology && nodes.legendDialog.open) nodes.legendDialog.close();
    if (!hasWorksheet && nodes.worksheetDialog.open) nodes.worksheetDialog.close();

    repaintDag = null;
    repaintToolbarFn = null;
    if (showDag) {
      // Which containers the map and the grid draw (VA.GROUP_KINDS): the
      // reader's own set for this topology, else every kind; and which of a
      // body and an assembly the grid's outermost bracket is where both are
      // on (VA.gridGroupKinds).
      var groupKinds = topoProj ? VA.readGroupKinds(widthStore(), topoProj.id) : null;
      // The model's hit-list, folded once for this paint: the grid's rows
      // carry its facts and the Preview its Sign.
      var reviewIdx = topoProj ? VA.reviewIndex(state.review, topoProj.id) : null;
      var modelPage = showTopology && !study;
      var ctx = {
        review: reviewIdx,
        gridRows: gridRowsFor(reviewIdx, topoProj, showTopology ? study : null,
          showKinematic ? kinematicStudy : null),
        // The four numbers over the model's grid, each its filter.
        reviewCounts: modelPage && reviewIdx
          ? { counts: reviewIdx.counts, active: state.reviewFilter, onFilter: onReviewFilter } : null,
        // A feature's 3D word opens the pane on it, where the pane is mounted.
        onSurface: state.annotateMount ? function (nodeId) {
          onNav3D(function () { selectElement("node", nodeId); });
        } : null,
        // The grid's own region (VA.renderTopoPane): the map's is nodes.pane.
        gridRoot: nodes.topogrid,
        // Nothing read yet: the region draws nothing (VA.renderTopoPane).
        waiting: waiting(),
        groupKinds: groupKinds,
        gridOuter: topoProj ? VA.readGridOuter(widthStore(), topoProj.id) : null,
        topoProj: topoProj, study: showTopology ? study : null, crops: state.crops,
        // Which dimensions a binding names, for the Preview's "the value is
        // the drawing's" line (VA.elementRecord's `drawingWins`).
        identity: state.identity,
        // The kinematic page's lit set; a chain study's is read off `study`.
        lit: showKinematic ? VA.kinematicLitSet(kinematicStudy, topoProj) : null,
        // Where a contributor borrows its band from another edge, the
        // preview pane says so and links to it (VA.kinematicBandEdges).
        bandEdges: showKinematic ? VA.kinematicBandEdges(kinematicStudy) : null,
        // ...and the study a kinematic page's records read their contributor
        // rows from (VA.elementRecord's `kinematicStudy`).
        kinematicStudy: showKinematic ? kinematicStudy : null,
        decimals: state.kinematic ? state.kinematic.display_decimals : undefined,
        unlitStyle: state.unlitStyle,
        // The grid's folded assemblies, remembered per topology
        // (a_part_may_contain_parts): each is one rolled-up row.
        // A filtered grid keeps its grouping open on what it found.
        collapsedAssemblies: topoProj && !(modelPage && state.reviewFilter)
          ? VA.readCollapsedAssemblies(widthStore(), topoProj.id) : null,
        onToggleAssembly: function (partId, open) {
          if (!topoProj) return;
          var folded = VA.readCollapsedAssemblies(widthStore(), topoProj.id);
          if (open) folded[partId] = true;
          else delete folded[partId];
          VA.writeCollapsedAssemblies(widthStore(), topoProj.id, folded);
          render();
        },
        subStacks: showKinematic ? VA.kinematicSubStacks(kinematicStudy,
          state.kinematic && state.kinematic.display_decimals) : null,
        // The kinematic page's grid: its stack at the chosen stop
        // (VA.kinematicStack), folded as this reader left it. The grid's
        // header row for a sub-study reads the open state (`openSubStacks`,
        // off the stack) and writes the one store.
        stack: kinematicStack,
        openSubStacks: VA.stackOpenMap(kinematicStack),
        onToggleSubStack: toggleSubStack,
        // The same config the stack pane and the popovers get: since the
        // preview pane started rendering the crop's links through the shared
        // VA.cropReference (viewer_component_names_and_reference_copy) it
        // needs the drawing-checker base URL like every other crop surface.
        config: VA.CONFIG,
        selection: state.selection,
        // The selection's two tiers, for the DAG's and the grid's marks and
        // containers (views/topology.js's selectedTier).
        selectedKeys: VA.focusElementKeysOf(currentModel(), state.focus.selected),
        detailImage: state.detailImage, edgeValueOnly: state.edgeValueOnly,
        // The lit-set rule's second reason: parts of a body tagged with a
        // variant the reader did not select (VA.otherVariantParts).
        otherVariantParts: VA.otherVariantParts(topoProj, state.tagFilter,
          state.topologies && state.topologies.variant_axis),
        // The grid's column grips call back through onResizeStart/
        // onResizeNudge below.
        onResizeStart: onResizeStart,
        onResizeNudge: onResizeNudge,
        // The grid's thumbnail column reads fetched crop PNGs out of this
        // cache synchronously (views/topology.js's edgeCropCell); the fetch
        // itself is ensureThumbImages below, fired after this paint.
        cropImages: imageCache,
        onSelect: selectElement, onCropShow: showCrop,
        // The grid's hover, told to the page: the Preview shows whatever is
        // hovered or focused on any tier and returns to the frozen element
        // when nothing is.
        onHot: function (key) {
          // A row's element, or a part's or a body's bracket, as the entity
          // it is (VA.focusKeyEntity).
          setHovered(VA.focusKeyEntity(currentModel(), key), "dag");
        },
        // The map (views/map.js, the_map_draws_the_end_stop_model): the model
        // it lights from, the selection as the entity it is, and its own
        // pointer's entity -- the map draws every entity once, so it hovers
        // and selects by entity rather than by element key.
        model: currentModel(),
        selectedEntity: state.focus.selected,
        onHotEntity: function (entity) { setHovered(entity, "dag"); },
        // Every view the map takes, its first paint's included: Fit shows
        // only once the reader has moved off the fit (showFit).
        onMapView: showFit,
        onSelectEntity: selectEntity,
        // A paint rebuilt the marks: lit again from the one state.
        onPainted: function () { applyFocus(); },
        // The hover reference cards (viewer_hover_cards_and_deep_links): the
        // crop trigger, the merged component cell and the confidence chip all
        // open one through this, into the same positioned popover node.
        onCardShow: showCard,
        // The flyout (study_3d_flyout): the detail pane's "attach to 3D"
        // renders only when the mount probe passed AND a launcher exists.
        annotateMount: state.annotateMount,
        onAttach3d: launchAnnotate,
      };
      var toolbarHandlers = {
        groupKinds: groupKinds,
        // The two assembly shortcuts (a_part_may_contain_parts): fold every
        // assembly to one row, or open them all. Only on a model that has an
        // assembly; remembered as the fold set itself.
        assemblies: topoProj ? Object.keys(VA.assemblyIds(topoProj)) : [],
        onAssemblies: function (fold) {
          var folded = {};
          if (fold) Object.keys(VA.assemblyIds(topoProj)).forEach(function (id) { folded[id] = true; });
          VA.writeCollapsedAssemblies(widthStore(), topoProj.id, folded);
          render();
        },
        // The view popover (VA.PALETTES).
        dagView: Object.assign({}, state.dagView),
        // A setting re-renders, and the popover is put back open.
        onDagView: function (setting, value) {
          state.dagView[setting] = value;
          VA.writeDagView(widthStore(), state.dagView);
          if (setting === "palette") applyPalette();
          render();
          var menu = typeof document !== "undefined" && document.getElementById &&
            document.getElementById("dag-view");
          if (menu && menu.setAttribute) menu.setAttribute("open", "");
        },
        // One kind's checkbox: the map and the grid repaint, nothing else on
        // the page depends on which containers are drawn. A body or an
        // assembly switched on becomes the grid's outermost bracket.
        onGroupKind: function (kind, on) {
          groupKinds[kind] = on;
          VA.writeGroupKinds(widthStore(), topoProj.id, groupKinds);
          if (on && VA.GRID_OUTER_KINDS.indexOf(kind) >= 0) {
            ctx.gridOuter = kind;
            VA.writeGridOuter(widthStore(), topoProj.id, kind);
          }
          repaintDag(false);
        },
        // Density changes how tall the rows already on screen are, not WHICH
        // rows are on screen — so a plain render(), not rewind(): see
        // rewind's own comment for why that distinction matters.
        onDensity: function () {
          state.rowDensity = state.rowDensity === "compact" ? "comfortable" : "compact";
          applyDensity();
          render();
        },
        // Same reasoning as density: which rows are on screen is unchanged,
        // only how an edge row prints itself.
        onEdgeValueOnly: function () {
          state.edgeValueOnly = !state.edgeValueOnly;
          render();
        },
        // Fit the map to its region (views/map.js's mapFit).
        onFit: fitDag,
        // Side by side · 3D · DAG (VA.PANE_VIEWS), while the pane is open.
        onPaneView: setPaneView,
        // "View in 3D" (study_3d_flyout): the toolbar builds the params
        // (topology + study + trace), this just launches them.
        onStudy3d: launchAnnotate,
        // Dim or hide the model outside the lit set: which rows are on
        // screen changes, so the pane goes back to the top -- rewind().
        onUnlitStyle: function () {
          var style = VA.UNLIT_STYLES[state.unlitStyle];
          state.unlitStyle = style ? style.next : VA.DEFAULT_UNLIT_STYLE;
          ctx.unlitStyle = state.unlitStyle;
          repaintDag(true);
        },
      };
      // What the toolbar reads off the pane each time it is drawn: the pane
      // opens and closes between paints (repaintToolbar).
      // The assembly shortcuts are drawn only where they would change the
      // grid (VA.gridAssemblyFolds), which the pane's paint measures: a paint
      // that changes what they could do draws the toolbar again (afterPane).
      var drawnFolds = null;
      var foldsNow = function () {
        var r = VA.lastTopoRender;
        return r && topoProj && r.topologyId === topoProj.id ? r.assemblyFolds || null : null;
      };
      repaintToolbarFn = function () {
        toolbarHandlers.paneOpen = !!(nodes.flyout && nodes.flyout.open);
        toolbarHandlers.assemblyFolds = foldsNow();
        drawnFolds = JSON.stringify(toolbarHandlers.assemblyFolds);
        VA.renderTopoToolbar(nodes.toolbar, state, topoProj, toolbarHandlers);
        showFit();
      };
      var afterPane = function () {
        if (JSON.stringify(foldsNow()) !== drawnFolds) repaintToolbarFn();
      };
      repaintToolbarFn();
      // The region's and the grid's own repaint, for the controls that change
      // only what they draw (Unused, Groups): the pane (and, for Unused, its toolbar
      // label and the 3D scene's copy of the word), never the results, the
      // nav or the preview -- the results are a different component and
      // re-rendering the page around them was what coupled the two.
      repaintDag = function (rewound) {
        if (rewound) repaintToolbarFn();
        VA.renderTopoPane(nodes.pane, ctx);
        afterPane();
        if (rewound) scrollRegionsToTop();
        syncSceneModel();
        applyFocus();
      };
      if (showTopology) VA.renderTopoJoint(nodes.topojoint, topoProj, study);
      paneCtx = ctx;
      VA.renderTopoPane(nodes.pane, ctx);
      afterPane();
      if (showTopology) {
        VA.renderTopoTotals(nodes.totals, topoProj, study, VA.topologyIndex(topoProj),
          function (studyId) { onNavStudy(topoProj.id, studyId); },
          { crops: state.crops, images: imageCache });
      }
    }
    // The right-hand pane, on every page with a model or a study: the page's
    // RESULTS first -- a kinematic study's name, verdicts, chart, readouts and
    // provenance; a chain study's verdict chips, the same component (its
    // totals stay at the grid's foot) -- and the selection's preview under
    // them. One page shape for every study kind (2026-10-28).
    if (showDag || showKinematic) {
      VA.clear(nodes.detail);
      // Split: the results scroll above, the Preview stays below (topology.css).
      nodes.detail.className = showDag ? "detail detail--split" : "detail";
      if (showKinematic) {
        var kinematicCtx = {
          kinematic: state.kinematic,
          study: kinematicStudy,
          topologies: state.topologies,
          selection: state.selection,
          selectedKeys: VA.focusElementKeysOf(currentModel(), state.focus.selected),
          // Which stop the grid's stack is shown at, and the control that
          // picks it -- which puts the pose on that stop.
          stackStop: kinematicStack ? kinematicStack.stop.id : null,
          onStackStop: function (stopId) {
            stopPlay();
            state.kinematicStop = stopId;
            setPose(VA.kinematicStopPose(kinematicStudy, stopId));
            render();
          },
          // The pose read-out (VA.kinematicPose): where the page is read, and
          // a typed angle, which pauses the pane and seeks it there.
          pose: livePoseIndex !== null ? VA.kinematicPose(kinematicStudy, livePoseIndex) : null,
          onPose: function (index) {
            stopPlay();
            setPose(index);
            render();
          },
          // One muted line when the pane is on another run's frames.
          poseNote: paneRunMismatch
            ? "The 3D pane shows run " + paneRunMismatch + ", not this study's; its poses are not applied"
            : null,
          annotateMount: state.annotateMount,
          // How many of the hit-list's lines the study's rows stand on are
          // signed (views/checklist.js), or null where none is built.
          reviewCount: kinematicStudy
            ? VA.reviewStudyCount(state.review, kinematicStudy.topology, kinematicStudy.id) : null,
          // The study's one sheet, where it has one (views/sheet.js).
          sheetHref: VA.kinematicSheetHref(kinematicStudy, pageIsMock()),
          onAttach3d: launchAnnotate,
          onCardShow: showCard,
          // The repo's documents are reachable exactly where a worksheet is.
          docsHref: canReadWorksheets ? docsHref : null,
          // The run's own file, where this transport serves one (the export
          // control is absent where it does not).
          readSweep: typeof adapter.readDataJson === "function"
            ? function (runId) {
              return adapter.readDataJson("kinematic/sweeps/" + runId + ".json");
            } : null,
        };
        nodes.detail.appendChild(VA.renderKinematicResults(VA.el("section"), kinematicCtx));
      } else if (study) {
        var chainResults = VA.el("section", "detail__results");
        chainResults.appendChild(VA.verdictStrip(VA.chainVerdictItems(study), { onCardShow: showCard }));
        nodes.detail.appendChild(chainResults);
      }
      if (showDag) {
        // The Preview (a_preview_pane_replaces_the_hover_popups_and_one_
        // record_backs_every_mark): under a rule, below the results. It shows
        // whatever is hovered or focused on any tier -- a DAG mark, a grid
        // row, a 3D anchor -- and the frozen (selected) element otherwise.
        mountPreview(ctx);
        ensureThumbImages(topoProj);
      } else {
        unmountPreview();
      }
    }
    if (!showDag && !showKinematic) unmountPreview();
    if (showStack) {
      VA.renderStack(nodes.stackview, stackProj, state.crops, {
        onCropShow: showCrop,
        onCardShow: showCard,
        onRowSelect: selectStackRow,
        selectedRowId: state.selectedRowId,
      });
      VA.renderDetail(nodes.detail, stackProj, state.selectedRowId,
        state.crops, state.detailImage, VA.CONFIG, imageCache);
    }

    VA.renderWorksheet(nodes.worksheet, sheet, state.worksheetText);

    // The seam's tab, and an open pane following what was just selected --
    // after the paint, so the views' own state is settled.
    syncPaneHandle();
    followSelection();
    followSeam();
    // Everything just drawn, lit from the one selection and the one hover --
    // the hover kept only where the pointer still is (revalidateHover).
    revalidateHover();
    applyFocus();
  }

  // The one nav (deliverable 1, viewer_v2_single_nav): every topology with its
  // studies as children, and every stack no topology re-expresses as a leaf of
  // the same tree (VA.navTree, topology.js). Replaces both the TOPOLOGY/STUDY
  // <select> pickers and the flat stack rail (the retired views/list.js) at
  // once; views/nav.js does the rendering, this is only the three clicks it can
  // make.
  //
  // Still three handlers, not two, with no stack child rows left to click
  // (viewer_nav_wedge_and_classic_retirement): onNavStack serves the leaves —
  // the stacks no topology re-expresses — and an inbound deep link at
  // `?stack=<id>`, which resolves against the projection rather than the nav
  // and so still reaches a covered stack the rail no longer offers.
  function renderNav() {
    // A press on a row and its release must land on the same element, or the
    // browser sends no click; and a fold's ease drives the element it found.
    // So while either is under way the redraw waits, and runs when it ends.
    if (navHeld()) { navRepaintPending = true; return; }
    navRepaintPending = false;
    if (state.connection !== VA.STATE.READY) {
      VA.clear(nodes.navtree);
      nodes.navtree.style.display = "none";
      if (nodes.navDivider) nodes.navDivider.style.display = "none";
      return;
    }
    // A feature's form has the column while it is open.
    navColumn();
    if (nodes.navDivider) nodes.navDivider.style.display = "";
    var tree = VA.navTree(state.topologies, state.stacksResults, state.kinematic);
    var paneOpen = !!(nodes.flyout && nodes.flyout.open);
    // The tree holds still (deliverable 2): the row under the pointer -- or,
    // with none, the selected row, else the top row on screen -- is where it
    // was after the redraw as before it (takeNavAnchor, below).
    // While a feature's form has the column the tree is hidden and holds no
    // anchor; closing the form hands back the one it saved.
    var anchor = navAnchorOverride || (form ? null : takeNavAnchor());
    navAnchorOverride = null;
    VA.renderNavTree(nodes.navtree, tree, state, {
      onTopology: onNavTopology,
      onStudy: onNavStudy,
      onTag: onNavTag,
      onNavFilter: onNavFilter,
      onNavGroup: onNavGroup,
      onStack: onNavStack,
      onKinematic: onNavKinematic,
      onKinematicModel: onNavKinematicModel,
      // The model tree's own gestures (views/nav.js).
      onToggle: onNavToggle,
      onFeature: onNavFeature,
      onInterface: onNavInterface,
      onEntity: onNavEntity,
      onHover: onNavHover,
      // Show/hide in 3D: only while the scene is open, where it means something.
      onVisibility: paneOpen ? onNavVisibility : null,
      // The structure tree sits beside the 3D scene and is drawn only with it
      // (deliverable 1); with the scene closed the map is the structure view.
      structure: paneOpen,
      // The 3D control on each row: only where the scene is mounted.
      on3D: state.annotateMount ? onNav3D : null,
      // The study row's consolidated ⚠ opens into the SAME popover node every
      // other hover card on this page uses (viewer_nav_alert_badge_and_angled_
      // default): one node, one placement, one close story. The rail is
      // `overflow-y: auto` and 300px wide, so a popup rendered inside a row
      // would be clipped -- and the shared node is `position: fixed`, which is
      // the reason it is not.
      onCardShow: showCard,
      // A feature's form, in the tree's place: only beside the open scene.
      onEditFeature: paneOpen && state.annotateMount ? openFeatureForm : null,
      // Standing bindings that name an edge no model has, or a mesh not
      // installed: one line at the foot of the tree (VA.orphanBindings).
      orphans: VA.orphanBindings(state.identity, state.topologies, state.installedMeshes),
    });
    restoreNavAnchor(anchor);
    if (form) return;
    revealLitRows();
    if (navEaseOpen) {
      easeOpen(navEaseOpen);
      navEaseOpen = null;
    }
  }

  // --- the tree holds still (the_tree_sits_beside_the_3d_canvas_and_holds_
  // still, deliverable 2) -------------------------------------------------------
  //
  // The tree is rebuilt whole on every paint, fold, filter, write and pane
  // message; what keeps it still is that every one of those goes through
  // takeNavAnchor / restoreNavAnchor: before the redraw, one row and its
  // screen y; after it, the same row (by kind and id) put back at that y by
  // the column's scroll. The row is the one under the pointer, where the
  // pointer is over the column -- so a fold moves only the rows below it --
  // else the selected row on screen, else the top row on screen. A selection
  // made elsewhere then scrolls only if its own row is off screen
  // (revealLitRows). Until 2026-11-22 nothing saved the column's scroll, and
  // a rebuild landed wherever the new heights put it.
  var navPointer = null;
  var navAnchorOverride = null;

  // The redraw that waited (renderNav): a button held over the column, or a
  // fold easing. A press is never held past NAV_PRESS_HOLD_MS (the pane's own
  // work can keep this thread busy for seconds mid-press), so a release the
  // page never heard cannot freeze the tree.
  var NAV_PRESS_HOLD_MS = 10000;
  var navPressAt = null;
  var navEasingCount = 0;
  var navRepaintPending = false;

  function navHeld() {
    if (navEasingCount > 0) return true;
    return navPressAt !== null && now() - navPressAt < NAV_PRESS_HOLD_MS;
  }

  function now() {
    return typeof performance !== "undefined" && performance.now ? performance.now() : Date.now();
  }

  // After the release's own click (same task) has been dispatched.
  function navFlushPending() {
    if (navRepaintPending && !navHeld()) renderNav();
  }

  function navPressEnded() {
    if (navPressAt === null) return;
    navPressAt = null;
    setTimeout(navFlushPending, 0);
  }

  function wireNavPointer() {
    var nav = nodes.navtree;
    if (!nav || !nav.addEventListener) return;
    nav.addEventListener("pointermove", function (event) {
      navPointer = { x: event.clientX, y: event.clientY };
    });
    nav.addEventListener("pointerleave", function () { navPointer = null; });
    nav.addEventListener("pointerdown", function () { navPressAt = now(); });
    if (typeof window !== "undefined" && window.addEventListener) {
      window.addEventListener("pointerup", navPressEnded, true);
      window.addEventListener("pointercancel", navPressEnded, true);
      window.addEventListener("blur", navPressEnded);
    }
  }

  function navRows() {
    var nav = nodes.navtree;
    return nav && nav.querySelectorAll
      ? Array.prototype.slice.call(nav.querySelectorAll("div.navtree__row[data-nav-kind][data-nav-id]")) : [];
  }

  function navRowKey(row) {
    return row.getAttribute("data-nav-kind") + ":" + row.getAttribute("data-nav-id");
  }

  // The row the pointer is on, or -- on a feature's body -- that feature's row.
  function navRowUnderPointer() {
    var nav = nodes.navtree;
    if (!navPointer || typeof document === "undefined" || !document.elementFromPoint) return null;
    var el = document.elementFromPoint(navPointer.x, navPointer.y);
    if (!el || !nav.contains(el) || !el.closest) return null;
    var row = el.closest("div.navtree__row[data-nav-kind][data-nav-id]");
    if (row) return row;
    var item = el.closest("li.navtree__item");
    return item ? item.querySelector("div.navtree__row[data-nav-kind][data-nav-id]") : null;
  }

  function takeNavAnchor() {
    var nav = nodes.navtree;
    if (!nav || !nav.getBoundingClientRect || !nav.querySelectorAll) return null;
    var box = nav.getBoundingClientRect();
    var onScreen = function (row) {
      var r = row.getBoundingClientRect();
      return r.height > 0 && r.bottom > box.top && r.top < box.bottom;
    };
    var row = navRowUnderPointer();
    if (!row) {
      var rows = navRows().filter(onScreen);
      row = rows.filter(function (r) { return r.classList.contains("navtree__row--on"); })[0] || rows[0] || null;
    }
    return { scroll: nav.scrollTop, key: row ? navRowKey(row) : null,
      top: row ? row.getBoundingClientRect().top : 0 };
  }

  function restoreNavAnchor(anchor) {
    var nav = nodes.navtree;
    if (!anchor || !nav) return;
    nav.scrollTop = anchor.scroll;
    if (!anchor.key) return;
    var row = navRows().filter(function (r) { return navRowKey(r) === anchor.key; })[0];
    if (!row) return;
    var moved = row.getBoundingClientRect().top - anchor.top;
    if (moved) nav.scrollTop += moved;
  }

  // --- opening and closing is seen (deliverable 3) ------------------------------
  //
  // What is under a row eases open from nothing and shut to nothing, over
  // `--tree-ease` (apps/viewer/style.css), and not at all for a reader who
  // asks for reduced motion. Driven by requestAnimationFrame and the page's
  // own clock, so scripts/filmstrip.mjs's stepped clock films it frame by
  // frame. The rows above never move; the rows below follow the height.
  var navEaseOpen = null;
  var navEasing = {};

  function navEaseMs() {
    if (typeof window === "undefined" || !window.getComputedStyle || !document.documentElement) return 0;
    if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return 0;
    var ms = parseFloat(window.getComputedStyle(document.documentElement).getPropertyValue("--tree-ease"));
    return isFinite(ms) && ms > 0 ? ms : 0;
  }

  // What is drawn under the row with fold `key`: its children or its body.
  function navUnder(key) {
    var nav = nodes.navtree;
    if (!nav || !nav.querySelectorAll) return null;
    var all = nav.querySelectorAll("[data-nav-under]");
    for (var i = 0; i < all.length; i++) if (all[i].getAttribute("data-nav-under") === key) return all[i];
    return null;
  }

  function easeHeight(el, from, to, ms, done) {
    var start = performance.now();
    el.style.overflow = "hidden";
    el.style.height = from + "px";
    navEasingCount++;
    var step = function () {
      var t = Math.min(1, (performance.now() - start) / ms);
      var k = 1 - Math.pow(1 - t, 3);
      el.style.height = (from + (to - from) * k) + "px";
      if (t < 1) { window.requestAnimationFrame(step); return; }
      el.style.height = "";
      el.style.overflow = "";
      navEasingCount--;
      if (done) done();
      navFlushPending();
    };
    window.requestAnimationFrame(step);
  }

  function easeOpen(key) {
    var ms = navEaseMs();
    var el = ms ? navUnder(key) : null;
    if (!el) return;
    var h = el.getBoundingClientRect().height;
    if (h > 0) easeHeight(el, 0, h, ms, null);
  }

  function easeShut(key, done) {
    var ms = navEaseMs();
    var el = ms ? navUnder(key) : null;
    if (!el) { done(); return; }
    // A second press while it is closing is the same press.
    if (navEasing[key]) return;
    navEasing[key] = true;
    easeHeight(el, el.getBoundingClientRect().height, 0, ms, function () {
      delete navEasing[key];
      done();
    });
  }

  // Re-render with the rows/rows-equivalent scrolled back to the top. Only the
  // controls that change WHICH rows or WHICH stack are on screen do this;
  // clicking a row also re-renders, and yanking the reader back to the top for
  // that would be its own bug (rewind's original comment, topology.js).
  // Set by each paint that draws the DAG, cleared by each that does not.
  var repaintDag = null;

  // A kinematic page's sub-stack opened or closed, from the DAG's label or the
  // grid's header row: the reader's choice for this study, remembered
  // (VA.writeSubStackFolds), one repaint, both surfaces follow. `open` is the
  // state asked for; absent, the opposite of what the page shows now.
  function toggleSubStack(id, open) {
    var study = VA.findKinematicStudy(state.kinematic, state.kinematicId);
    if (!study) return;
    var choices = VA.readSubStackFolds(widthStore(), study.id);
    if (open === undefined) {
      var shown = VA.stackOpenMap(VA.kinematicStack(study, currentTopology(),
        state.kinematicStop, state.kinematic && state.kinematic.display_decimals, choices,
        poseIndex(study)));
      open = !shown[id];
    }
    choices[id] = !!open;
    VA.writeSubStackFolds(widthStore(), study.id, choices);
    render();
  }

  // --- the pose (the_grid_and_the_dag_move_with_the_mechanism) ---------------
  //
  // One pose per kinematic page (state.kinematicPose), and four readers of it:
  // the grid's numbers, the DAG (in the contribution length mode its bars are
  // the contributions at the pose; a contribution colouring reads them too),
  // the chart's cursor and the 3D pane, which is told the pose's driver value
  // with its own `seek`. A settled pose -- a typed angle, a slider's release,
  // a stop button, a pause -- is a plain render(). A MOVING one -- a drag, a
  // frame of play -- is livePose(): the grid's text rewritten in place
  // (VA.applyStackText) and the control's marks moved (VA.syncPoseControl).
  // No pane rebuild per frame: the map does not move with the pose.
  var panePosePosted = null;
  // The URL as the page was opened, so a pose written into it can be taken
  // back out when the page leaves the study.
  var poseUrlWritten = false;

  function poseStudy() {
    return state.mode === "kinematic"
      ? VA.findKinematicStudy(state.kinematic, state.kinematicId) : null;
  }

  // The pose the page is read at: the one the reader set, else the shown
  // stop's own point.
  function poseIndex(study) {
    if (!study || !VA.kinematicPoseCount(study)) return null;
    if (typeof state.kinematicPose === "number") return state.kinematicPose;
    var stops = study.stops || [];
    if (!stops.length) return null;
    return VA.kinematicStopPose(study, state.kinematicStop || stops[0].id);
  }

  // A settled pose: held, its stop taken as the grid's when it is on one, and
  // written into the URL (VA.poseSearch) so a link -- a lesson's, a
  // filmstrip's -- can cite it.
  function setPose(index) {
    var study = poseStudy();
    state.kinematicPose = typeof index === "number" ? index : null;
    var pose = study && state.kinematicPose !== null
      ? VA.kinematicPose(study, state.kinematicPose) : null;
    if (pose && pose.stop) state.kinematicStop = pose.stop;
    writePoseUrl(study, pose);
  }

  function writePoseUrl(study, pose) {
    if (typeof window === "undefined" || !window.history || !window.history.replaceState ||
        !window.location) return;
    var search = VA.poseSearch(window.location.search, study ? study.id : null,
      study && pose ? VA.kinematicNumber(pose.measure, VA.KINEMATIC_POSE.angleDecimals) : null);
    if (search === window.location.search) return;
    poseUrlWritten = !!(study && pose);
    try {
      window.history.replaceState(window.history.state, "",
        window.location.pathname + search + (window.location.hash || ""));
    } catch (err) {
      // A page that cannot rewrite its URL (file://, a sandbox) still poses.
    }
  }

  // The 3D pane told the pose: its driver value, through the pane's own
  // `seek` -- posted only when it moved, and again after the pane reloads
  // what it shows (wirePaneState forgets what was posted).
  function syncPanePose(study, pose) {
    if (state.mode !== "kinematic" || !pose || typeof pose.driver !== "number") return;
    // An index read against another run's frames is a silent wrong frame.
    if (paneRun && study && study.sweep && study.sweep.run_id && paneRun !== study.sweep.run_id) {
      return;
    }
    // The pane is the clock while it plays, and a pose it already holds is
    // not told back to it.
    if (panePlaying || (paneDriver !== null && Math.abs(paneDriver - pose.driver) < 1e-6)) return;
    var text = String(pose.driver);
    if (text === panePosePosted) return;
    if (postToPane(["seek", text])) panePosePosted = text;
  }

  // A pose for a frame: on a stop's point it is that stop only when the pane
  // on screen is drawn at it -- the two stops' stacks are different rows, and
  // a frame of play never changes rows. The settled render that follows does.
  function framePose(study, index, drawnStop) {
    var pose = VA.kinematicPose(study, index);
    return pose && pose.stop && pose.stop !== drawnStop
      ? Object.assign({}, pose, { stop: null }) : pose;
  }

  // A moving pose, one frame of it.
  function livePose(index, fromPane) {
    var study = poseStudy();
    var topo = currentTopology();
    if (!study || !topo || !paneCtx || !paneCtx.stack) return;
    state.kinematicPose = index;
    var drawnStop = paneCtx.stack.stop.id;
    var pose = framePose(study, index, drawnStop);
    var decimals = state.kinematic && state.kinematic.display_decimals;
    var folds = VA.readSubStackFolds(widthStore(), study.id);
    var stack = VA.kinematicStack(study, topo, drawnStop, decimals, folds, pose);
    // The pane's own ctx follows, so a repaint mid-play draws this pose.
    paneCtx.stack = stack;
    // The rows are in the grid's own region (the fixed shell, 2026-11-14).
    VA.applyStackText(nodes.topogrid, stack);
    VA.syncPoseControl(nodes.detail, study, VA.kinematicPose(study, index), panePlaying);
    // The pane's own pose is not told back to it: it is the one moving it.
    if (!fromPane) syncPanePose(study, pose);
  }

  // The pane's transport is the transport (the_linkage_play_control_is_the_only_
  // one_and_it_moves_everything): it owns the clock and the one pose, and tells
  // this page where it is ({type: "annotate:pose", run, index, driver,
  // playing}) on every frame, seek and step. A frame of it is livePose(); the
  // pose it stops at is settled -- held, put in the URL, rendered -- once the
  // pane has paused or a scrub has gone quiet. There is no second loop here, so
  // a pause cannot reach one reader and miss another.
  var POSE_SETTLE_MS = 160;
  var panePlaying = false;
  var paneRun = null;
  // The topology the pane's run plays on (its `annotate:state`).
  var paneTopology = null;
  var paneDriver = null;
  var settleTimer = null;
  // The run the pane reported when it is not the study's: the page refuses its
  // poses and says so in one muted line.
  var paneRunMismatch = null;

  // The pane posts a pose on every one of its frames, and a page that drew
  // each one in turn would fall behind the pane the moment a draw took longer
  // than a frame (the messages queue; the page then shows frames the pane left
  // long ago). So the page keeps the LATEST pose it was told and draws it once
  // per display frame -- never behind the pane by more than the one it is
  // drawing, whatever the draw costs.
  var panePoseLatest = null;
  var panePoseScheduled = false;

  function onPanePose(msg) {
    panePoseLatest = msg;
    if (panePoseScheduled) return;
    panePoseScheduled = true;
    poseFrame(function () {
      panePoseScheduled = false;
      var latest = panePoseLatest;
      panePoseLatest = null;
      if (latest) applyPanePose(latest);
    });
  }

  function poseFrame(fn) {
    if (typeof window !== "undefined" && window.requestAnimationFrame) {
      window.requestAnimationFrame(fn);
    } else {
      setTimeout(function () { fn(Date.now()); }, 16);
    }
  }

  function applyPanePose(msg) {
    var study = poseStudy();
    if (!study) return;
    var runId = study.sweep && study.sweep.run_id;
    var mismatch = runId && msg.run && msg.run !== runId ? msg.run : null;
    if (mismatch !== paneRunMismatch) {
      paneRunMismatch = mismatch;
      if (mismatch && typeof console !== "undefined" && console.warn) {
        console.warn("annotate:pose: the pane is on run " + mismatch + " and this study " +
          "was folded from " + runId + "; its poses are not applied");
      }
      render();
    }
    if (mismatch) return;
    var index = typeof msg.driver === "number" ? VA.kinematicPoseOfDriver(study, msg.driver) : null;
    if (index === null) return;
    var was = panePlaying;
    panePlaying = !!msg.playing;
    // What the pane holds, so the page never seeks it back to where it is.
    panePosePosted = String(msg.driver);
    paneDriver = msg.driver;
    if (panePlaying) {
      cancelSettle();
      try { livePose(index, true); } catch (err) { panePlaying = false; renderCrash(err); }
    } else if (was) {
      cancelSettle();
      setPose(index);
      render();
    } else if (!heldPoseIs(study, index)) {
      // A scrub or a step with the pane paused: moved live, settled when quiet.
      livePose(index, true);
      cancelSettle();
      settleTimer = setTimeout(function () {
        settleTimer = null;
        if (typeof state.kinematicPose === "number" && poseStudy() === study) {
          setPose(state.kinematicPose);
          render();
        }
      }, POSE_SETTLE_MS);
    }
  }

  // Whether the page already holds this pose -- by what it holds (the default
  // stop's pose included), not by what it has written to the URL. A pane that
  // only repeats it (its first message after it reports its state) moves and
  // writes nothing: the reader has done nothing yet.
  function heldPoseIs(study, index) {
    var held = poseIndex(study);
    return typeof held === "number" && Math.abs(held - index) <= 1e-6;
  }

  function cancelSettle() {
    if (settleTimer !== null) { clearTimeout(settleTimer); settleTimer = null; }
  }

  // Pauses the pane's transport -- a reader setting the pose another way (a
  // typed angle, a stop) takes it from the clock; true when it was playing.
  function stopPlay() {
    cancelSettle();
    if (!panePlaying) return false;
    panePlaying = false;
    postToPane(["pause"]);
    return true;
  }

  function rewind() {
    render();
    scrollRegionsToTop();
    if (nodes.stackview) nodes.stackview.scrollTop = 0;
  }

  // The grid's scroller back to its top: which rows are on screen changed.
  function scrollRegionsToTop() {
    var gs = gridScroller();
    if (gs) gs.scrollTop = 0;
  }

  // --- rebuild (viewer_rebuild_affordance): the banner's button, end to end -
  //
  // Only reachable when the banner offered it at all (capabilities().rebuild),
  // so a caller passing through here already knows adapter.requestRebuild
  // exists. Click -> POST -> poll GET .../status until it stops being busy ->
  // reload the projections on success. `REBUILD_POLL_MS` is a plain interval,
  // not backoff: tolstack_mount_rebuild_endpoint's own rebuild is a one-shot
  // script run, seconds long, not a job queue worth backing off against.
  var REBUILD_POLL_MS = 1500;

  // The endpoint's own state vocabulary, read from the server that answers it
  // rather than guessed: drawing-checker's `webui/tolstack_rebuild.py` STATES
  // = idle | queued | running | done | failed, with the status dict's `busy`
  // true for exactly queued and running. `done` is the ONLY state that means a
  // rebuild finished, which is why pollRebuild tests for it instead of
  // accepting the complement of `failed`
  // (viewer_popover_clamp_and_rebuild_terminal_state, 2026-09-14): a server
  // restarted mid-poll has no memory of the run and answers a terminal `idle`,
  // and reading that as success reloads a projection that was never rebuilt
  // and presents it as a fresh one.
  var REBUILD_DONE = "done";

  function onRebuild() {
    if (!adapter || typeof adapter.requestRebuild !== "function" || state.rebuild.busy) return;
    state.rebuild = { busy: true, error: null };
    render();
    adapter.requestRebuild().then(pollRebuild).catch(rebuildFailed);
  }

  function pollRebuild(status) {
    if (status && status.busy) {
      setTimeout(function () {
        adapter.readRebuildStatus().then(pollRebuild).catch(rebuildFailed);
      }, REBUILD_POLL_MS);
      return;
    }
    // Only the server's own completion state is success. Anything else that
    // has stopped being busy -- a terminal `idle` from a restarted server, or
    // a state this client has never heard of -- is not evidence that the
    // rebuild finished, so it takes the failure exit: no reload, and the
    // reader is told to try again. An unknown status is not a success.
    if (!status || status.state !== REBUILD_DONE) {
      rebuildFailed();
      return;
    }
    state.rebuild = { busy: false, error: null };
    load().catch(function (err) {
      state.error = String(err && err.message || err);
    }).then(render);
  }

  // Deliberately a fixed sentence, never the endpoint's own error/tail text:
  // that text can name a script or a filesystem path (a Python traceback's
  // ordinary shape), which is exactly what this handoff exists to keep out of
  // the banner. The failure is real and worth saying; the diagnostic detail
  // belongs in the server's own log, not this page.
  function rebuildFailed() {
    state.rebuild = {
      busy: false,
      error: "The rebuild failed. Try again, or ask whoever runs the server " +
        "to check its logs.",
    };
    render();
  }

  function gesture(promise) {
    promise.then(function (connection) {
      state.connection = connection;
      state.error = null;
      return load();
    }).catch(function (err) {
      state.error = VA.folderAskWords(err, false);
    }).then(render);
  }

  // The banner is views/banner.js's, unchanged, and it reads `results`. This
  // page's PRIMARY projection is topologies.json (the rails, every study chain
  // and every total come out of it) — a missing stacks projection instead
  // shows up as an empty nav tree (VA.navTree tolerates a null `results`)
  // rather than a second banner branch, because "which tree built what" only
  // ever needs answering for the one projection every page load actually
  // needs.
  function bannerState() {
    return {
      connection: state.connection,
      projection: "topologies",
      results: state.topologies,
      crops: state.crops,
      error: state.error,
      // Nothing read yet: the banner is quiet (views/banner.js).
      waiting: waiting(),
      extraAlarms: VA.orphanStudyAlarms(state.topologies),
      // What an inbound deep link asked for that this data could not deliver
      // — its own plain-words lines, NOT extraAlarms: those render under the
      // "needs a rebuild" headline, and a mistyped link is not a stale
      // projection.
      notices: state.deepLinkNotices,
      // Which transport is live (viewer_http_transport, deliverable 2): the
      // connect-folder banner already disappears on its own once state is
      // READY, so this is only the one line served mode adds — FSA mode gets
      // no new line at all, unchanged from before this handoff.
      transport: transportKind,
      // What this adapter can actually do (viewer_rebuild_affordance): an
      // adapter with no capabilities() method (FSA, memory, node-fs) reads as
      // null here, same as views/topology_app.js's own worksheet check reads
      // "no capabilities() means fully capable" — the banner's own
      // `caps && caps.rebuild` guard treats null/undefined identically to
      // `{ rebuild: false }`.
      capabilities: adapter && typeof adapter.capabilities === "function"
        ? adapter.capabilities() : null,
      rebuild: state.rebuild,
    };
  }

  VA.bootTopology = boot;
  if (typeof document !== "undefined" && document.addEventListener) {
    document.addEventListener("DOMContentLoaded", boot);
  }
})(window.ViewerApp = window.ViewerApp || {});
