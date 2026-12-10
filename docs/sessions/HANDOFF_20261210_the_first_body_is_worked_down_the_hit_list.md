---
priority: high
depends_on: [every_feature_and_edge_is_on_a_hit_list]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-10 — the_first_body_is_worked_down_the_hit_list: verify, correct and sign every line of one body, and measure the rate

Source: Jeff, 2026-12-10: agents "verify/correct and sign off on each and every
one". Plan of record: `docs/PLAN_many_streams.md` (decision 2, acceptance A2).
Baseline: `every_feature_and_edge_is_on_a_hit_list` merged (read its lesson for
the sign-off script's commands and the lines per body). Scope:
`docs/topologies/topology_vpa_end_stop_v2.json` for corrections, sign-off events
through the script, crops through their builder. Do NOT touch `apps/`, the solver
(`tolerance_stack/`), or v1's topology.

## Why

No one knows how long the whole list takes. Three estimates of this effort were
wrong. This handoff does one body completely and records how long a line takes,
so the next batch is sized from a measurement.

## Deliverables

1. **Pick the body** that carries the largest share of the −7 stop's total in
   "Blade pitch at the end stops" (read it off the kinematic projection,
   `C:\workspace\tolstack\data\projections\viewer\kinematic\`; say which and why
   in the lesson). Work every line of that body: its features, and every edge
   with an end on it.
2. **Check each line against the source, not against the model's note.** Open
   the cited drawing's page render or the spec sheet and read the callout with
   vision. Drawing runs are under `C:\workspace\drawing-checker\data\runs\<run>\`
   (page PNGs and `*_pNN.json`, read-only); the PDFs under
   `C:\workspace\drawing-checker\data\inbox\drawings\`; specs under
   `C:\workspace\tolstack\data\inbox\specs\`. Answer every question the list
   asks. Where the line has a binding, look at the bound faces on the mesh (the
   feature's saved or derived view) and say whether they are that feature.
3. **Correct what is wrong, in the model, the same session**: a wrong value, a
   citation on the wrong callout, a feature with no size citation where the
   drawing gives one (the pilot bore `piston_cover_pilot_bore` is the known case:
   its fit needs both diameters cited). Follow `docs/SOP_TOLERANCE_STACK.md` for
   every citation. A correction is signed `corrected` with before and after.
   What you cannot settle is `needs Jeff` with one question a person can answer
   in a line, and a deep link to the feature.
4. **A binding you think is wrong is a proposal**, through
   `scripts/propose_bindings.py`, never an edit of Jeff's events. A high proposal
   on a feature he bound is a suggested correction and goes on his list
   (`docs/ANNOTATION_SURFACE.md`, "A high proposal stands until Jeff says
   otherwise").
5. **Record the rate.** For every line: minutes spent and the verdict. The lesson
   prints lines signed, corrected, wrong and needs-Jeff, the minutes per line
   (median and the slowest five with why), and the count of the whole list still
   unsigned.
6. **If the first body is done with budget left, take the next** by the same
   rule and say so. Never sign a line you did not open the source for.

## Definition of done

- Every line of at least one whole body is signed, visible on the Checklist at
  `http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2`
  once merged and rebuilt; each sign-off names the evidence it looked at.
- Every correction changes the study's numbers only where the drawing says so;
  the lesson lists each row of the study whose figure moved, before and after.
- Tests: default tier green in the main checkout after rebuilding the
  projections; pinned values that a correction moved are updated with the
  citation in the commit message.
- Lesson: deliverable 5's table, the corrections with a crop per correction (a
  picture per finding, arithmetic collapsed), and what in the list's questions
  was unclear or missing.
