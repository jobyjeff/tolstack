---
priority: high
depends_on: []
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-10 — every_feature_and_edge_is_on_a_hit_list: one checklist of the model, with a sign-off per line

Source: Jeff, 2026-12-10 (forge note `20261210T143025_hu14bf` and his reply to the
strategy session): "what we really need is a hit-list, basically make a checklist
of every single feature/edge in the current topology, and then have agents
verify/correct and sign off on each and every one." The plan of record is
`docs/PLAN_many_streams.md` (read it first; this handoff is its decision 2 and
acceptance line A2). Baseline: trunk at the 2026-12-10 batch merge (`ec3e3f8e`).
Scope: a new stream under `C:\workspace\tolstack\data\inbox\`, a new script
under `scripts/`, a projection, and one new view in `apps/viewer/`. Do NOT touch
`docs/topologies/*.json` (the next handoff corrects the model), `apps/annotate/`,
`apps/viewer/element_record.js`, the map's drawing code or `views/topology.js`'s
toolbar (three page-fix handoffs staged the same day own those).

## Why

Three sessions told Jeff the study was nearly finished and each time he found
otherwise in five minutes on the page. Nothing lists what has been checked. On
2026-12-10 the pilot bore between the piston cover and the gas-spring mount
showed the end-stop dimension as its picture, and a "clamped face" showed a whole
datasheet row beside a bushing's bore. The hit-list is the one place that says,
per line, who looked and what they found.

## Deliverables

1. **The list.** One line for every node (feature) and every edge of model v2,
   `docs/topologies/topology_vpa_end_stop_v2.json`: 112 features and 151 edges
   on 2026-12-10 (re-count; do not pin these). Each line carries what a checker
   needs in one row: the part, the name, the kind, the value and its band where
   it has one, where the value came from (document, sheet, view, callout), the
   citation's own crop if it has one, the bound surface and whose binding it is,
   and which rows of "Blade pitch at the end stops" stand on it.
2. **What is checked on a line.** A fixed set of questions, each answered yes,
   no or does not apply, never free text alone:
   - the value and band are what the cited callout says (read the callout itself);
   - the callout is on the right feature (a bore's citation is a bore, not a
     length two views away);
   - the crop shows that callout and nothing else stands in for it;
   - the bound surface is this feature on this part;
   - the edge joins the two features it names, in the right kind (fit, dimension,
     contact, clocking).
   Suggestion, not binding: keep the questions as a module-level constant so the
   page, the script and the next handoff read one vocabulary (this repo's rule on
   field vocabularies).
3. **The sign-off, as an event.** One immutable file per sign-off in a new inbox,
   `C:\workspace\tolstack\data\inbox\model-review\`: the line, each question's
   answer, the verdict (`checked`, `corrected`, `wrong` with what is wrong,
   `needs Jeff` with the one question for him), the actor, and the evidence looked
   at (drawing run, sheet, crop file). Written only through one script, in the
   shape of `scripts/propose_bindings.py` (agents alter state through a script,
   never by writing the file). A later event on the same line supersedes the
   earlier one; history keeps both. A line whose value, citation or binding
   changed after its sign-off reads as not signed again, and says what changed.
4. **The page.** A "Checklist" entry under the model in the viewer's nav, at
   `http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2`.
   A table, one row per line, grouped by body then part: a mark for its state
   (not checked, checked, corrected, wrong, needs Jeff), who and when, and the
   count at the top (lines, signed, wrong, needs Jeff). A row opens to the
   questions with their answers and the evidence; clicking it selects the feature
   or edge on the map and in the grid. Jeff's copy rules bind: no sentence that
   explains the page, everyday words on the marks, every claim opens to its
   evidence, a table rather than prose with numbers. Jeff can sign or overrule a
   line from the row (his event wins over an agent's).
5. **The study's count reads the list.** The header of "Blade pitch at the end
   stops" shows how many of the lines its rows stand on are signed.

## Guards

None. A line that is not signed is a state on the page, never a refusal: nothing
stops a build, a merge or a study because a line is unsigned.

## Definition of done

- On the served page, the Checklist lists every feature and edge of v2 (the
  page's count equals a count taken from the topology file by a test), all "not
  checked".
- One real sign-off written through the script on the pilot bore
  (`piston_cover_pilot_bore`) with verdict `wrong` (its picture is the end-stop
  dimension 82.154 ±0.020, and it has no size citation of its own) shows on the
  page with its evidence, and survives a projection rebuild.
- Editing that feature's citation in a scratch copy turns its line back to not
  signed, naming the change (a test, not a hand edit of the real model).
- Tests value-level; default tier green in the main checkout; the two fast node
  tiers; the browser runner `--only` for the suite you add. `ARCHITECTURE.md`
  gets its row for any new module.
- Click-around on the real projection before the checks, shots under
  `docs/sessions/lessons/shots/every_feature_and_edge_is_on_a_hit_list/`.
- Lesson: the stream's schema, the script's commands in one block the next
  handoff can copy, the lines per body (the next handoff sizes its slice from
  it), and anything about the model you noticed while listing it.
