---
priority: high
depends_on: [a_feature_shows_its_own_citation_or_none]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-10 — the_display_buttons_act_and_the_active_path_is_one_heavy_line: the map shows the selected study at a glance

Source: Jeff's forge note `20261210T143025_hu14bf` (2026-12-10): "The
dimming/hilighting of active parts of the model appears to be broken ... it's
extremely subtle (you can't even tell what's dimmed vs lit without switching
between studies) and there appear to be multiple 'level's of brightness. The lit
edges don't even seem to trace a complete, continuous path through the graph ...
The display buttons above the grid view seem to be completely broken. Unused:
dimmed/hidden, Collapse Assemblies etc do nothing when clicked. Need much more
pronounced line weights on the 'active' part of the graph for the selected
study." Plan of record: `docs/PLAN_many_streams.md`, acceptance lines A5 and A6.
Baseline: `a_feature_shows_its_own_citation_or_none` merged (it edits the same
app; this handoff waits on it only to avoid colliding). Scope: `apps/viewer/map.js`,
`apps/viewer/views/map.js`, `apps/viewer/map.css`, `apps/viewer/topology.js`,
`apps/viewer/topology_app.js`, `apps/viewer/views/topology.js` (the toolbar), their
tests. Do NOT touch `apps/annotate/`, `element_record.js`, the topology files or
the solver.

## Measured 2026-12-10, on the served page

Model v2, study "Blade pitch at the end stops", 1900 × 1150 window:

- **"Unused: dimmed"**: one click changes the label to "Unused: hidden". The
  computed opacity, stroke opacity and stroke width of every `path`, `line`,
  `rect` and `g` in the map's SVG are identical before and after. Nothing is
  hidden. (`views/topology.js` builds the button; `topology_app.js` near its
  `state.unlitStyle` handler cycles `VA.UNLIT_STYLES`.)
- **"Collapse assemblies"**: one click leaves the grid at 51 rows and the label
  unchanged. No console error.
- **Brightness**: edges render at four stroke opacities (0.45, 0.55, 0.85, 1.0),
  and 182 groups sit at opacity 0.35 beside 290 at 1.
- **Jeff's screenshot** of the same study shows lit edges with no lit edge
  connected to either end:
  `C:\workspace\forge\data\inbox\atomic-notes\attachments\20261210T143025_hu14bf\paste-20261210T135901.png`.
  The cause is not diagnosed. Find it before changing the drawing.

## Deliverables

1. **Every button in the toolbar changes what is shown, in the map and in the
   grid.** Walk the toolbar on the real projection with each model and with a
   study on and off: Rows, Fit, Side by side / 3D / DAG, Unused, Collapse
   assemblies, Expand all, Groups, View. A button that can do nothing in the
   current state is not drawn. A button whose label names a state shows the
   state that is on. List every button and what you found in the lesson.
2. **The lit set is the study's path, and it is continuous.** With a study
   selected, the edges and features its rows stand on are lit, from the first to
   the last, with no break. Diagnose the isolated lit edges first: is the lit
   set wrong (rows the study does not use, or uses and does not light), or is
   the path drawn through features the map does not connect? Fix the cause. If
   the study's rows really do not form one path (two chains, a branch), the map
   shows each chain whole, and the lesson says which.
3. **Two levels only.** Lit: a heavy line, clearly heavier than today, in the
   study's colour. Everything else: one dim level, the same for edges, pins,
   boxes and labels. With "Unused: hidden" the unlit part is not drawn at all,
   and the map keeps its layout (nothing jumps). No third brightness.
   `docs/DESIGN_TYPE_AND_COLOUR.md` binds for any CSS; numbers live in
   `apps/viewer/style.css`'s `:root`.
4. **The difference reads without switching studies.** A person who opens the
   page on one study can tell lit from dim in a still picture. Check it on the
   screenshot, at Jeff's window size and at half of it.

## Guards

None added.

## Definition of done

- On the served page after merge and rebuild, for each of v2's four studies: the
  lit path is one continuous heavy line (or the chains the lesson names), the
  rest is one dim level, "Unused" hides and shows it, and "Collapse assemblies"
  changes the grid's rows.
- A browser check, on the real projection, asserts for each study that every lit
  edge shares an end with another lit edge or is an end of the path, and that
  clicking each toolbar button changes the DOM it claims to (rows, or the
  computed opacity of an unlit edge).
- Default tier, the two fast node tiers, the browser runner `--only` for the
  suites touched, the witness runner once for guards added or changed.
- Click-around first; a still per study, before and after, and a filmstrip of
  the Unused toggle, under
  `docs/sessions/lessons/shots/the_display_buttons_act_and_the_active_path_is_one_heavy_line/`.
- Lesson: the cause of the isolated lit edges, the toolbar table from
  deliverable 1, and when each dead button stopped working (the commit, from
  `git log -S`), so the review can say why the tests did not notice.
