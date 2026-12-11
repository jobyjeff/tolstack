---
type: feature
priority: med
status: deferred
area: annotate/views
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261209_a_suggestion_opens_on_its_own_view.md
defer_until: 2026-12-24
class: curated_view_backlog
resolution: deferred (triage 2026-12-10): med beyond the 3-handoff budget, 14 days
---

# What of Jeff's curated-view design (2026-12-09) is not built

Handoff `a_suggestion_opens_on_its_own_view` built the view record, the derived
view, Snap, Other parts, Section, Save view and Suggested view, the eased camera,
Next over the Unchecked and Bound runs, an agent's view through
`scripts/propose_bindings.py`, and BIND-list pictures from the app
(`docs/ANNOTATION_SURFACE.md`, "A feature's view"). Left, each a design call:

| what | state | options (recommendation first) |
|---|---|---|
| the settings "in the binding context menu" | Snap, Other parts and Section sit in the pane's Display settings beside Frame the part being bound; the right-click menu holds none | (a) leave them in Display, since the menu offers only what the form or tree already does; (b) add them to the feature row's menu |
| no agent computes a view yet | the proposer takes a `view` on a report row, but nothing writes one; every agent proposal opens on its derived view | (a) leave it until a derived view is seen to be poor on a real proposal; (b) have the proposer write the derived view with each row (needs the JS rule in Python) |
| a saved view records parts the reader hid, and the feature's part's solids, but not a look per other part | `draw.parts` holds `hidden` for a part hidden while the form was open; isolate, ghost and the parts panel's checks are not read into it | read each open part's look into `draw.parts` at Save |
| the camera's roll | `up` is recorded; the orbit turns about the assembly's up, so a view never rolls | none needed unless a feature reads wrong upright |
| a view's solids on a part drawn a second time after the view opened | the solid overlay is built for the occurrences drawn when it opens | rebuild it on `_syncMarks` like a mark |
| Snap is off by default | so the 2026-12-01 rule ("the camera stays where the reader put it") still holds for a reader who has not asked | Jeff's call; one box |

## Addendum 2026-12-10 -- handoff `view_defaults_sit_outside_the_binding_menu_and_overrides_inside`

Three rows moved; status left to triage.

| row | now |
|---|---|
| the settings "in the binding context menu" | **built**: the Display panel holds the defaults ("When a feature opens"), and the form shows the same three controls for one feature, written as an `adjusted` feature-view event; the scene's right-click menu offers them as items while a form is open (`docs/ANNOTATION_SURFACE.md`, "A feature's view", the controls table) |
| a look per other part | **built, but for one look**: Save view keeps each other part's look where it differs from Other parts -- hidden, solid, see-through, wireframe (`AA.viewPartLooks`). A part *sectioned* while another is not is not built: the section is the renderer's one clipping plane, so it cuts every part or none. A per-part section needs per-material clipping in `scene.js` across every overlay material (marks, solids, hover, proposals), which share materials across parts |
| Snap is off by default | unchanged, and now a default the reader sets in one box; a feature can carry its own |

Still open as before: no agent computes a view; views do not roll; a view's
solids on a part drawn a second time after the view opened.
