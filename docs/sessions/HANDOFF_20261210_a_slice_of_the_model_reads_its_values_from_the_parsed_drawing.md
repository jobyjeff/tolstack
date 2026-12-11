---
priority: high
depends_on: [drawing-checker/a_parsed_callout_keeps_its_identity_across_exports]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-10 — a_slice_of_the_model_reads_its_values_from_the_parsed_drawing: one drawing's values linked to drawing-checker's parsed callouts, end to end

Source: Jeff, 2026-12-10: "we could pursue implementing a narrow subset of the
model with links to PMI/text, while continuing to build out the manually
constructed model. My concern mainly is that there could be a large difference
in effort between an MVP level implementation of linked tolerances to something
that is reliable enough to work across the full model with minimal
intervention. Also once the manual stack is created, the crops themselves can be
used by agents as a reference to create the links." Plan of record:
`docs/PLAN_many_streams.md`, links 3 to 6, acceptance lines A4 and A8. Baseline:
drawing-checker's `a_parsed_callout_keeps_its_identity_across_exports` merged
(read its lesson for the index's path and schema; the index is under
`C:\workspace\drawing-checker\data\`, read-only from here). Scope:
`tolerance_stack/` (the source reference and the place a value is resolved), one
script under `scripts/`, the citations of ONE drawing in
`docs/topologies/topology_vpa_end_stop_v2.json`, `docs/SOP_TOLERANCE_STACK.md`
(the `element_id` section), the viewer's citation display, tests. Do NOT touch
any other drawing's citations (the hit-list handoff corrects those), the solver's
rules, `apps/annotate/`, or any file in drawing-checker.

## Measured 2026-12-10

- All 202 cited values in the viewer's two models carry `element_id: null` and
  `run_id: null`. `tests/test_tolerance_stack.py` (near line 1336) asserts they
  are null; `docs/SOP_TOLERANCE_STACK.md` says "Do not fill them in" until
  "extraction can address a dimension durably". That day is this handoff.
- 103 values are cited to drawings. A rough match (same number, same sheet)
  finds a parsed callout for 63; 34 sit on 215735, 215071 and 214700-002, whose
  runs carried no parsed callouts on 2026-12-10 (drawing-checker's handoff
  re-derives them); 6 matched nothing.

## Deliverables

1. **Pick the drawing**: the part drawing in model v2 with the most cited values
   that match a parsed callout and that has two or more exports in
   drawing-checker (so a re-export can be tested). Say which, with the counts.
2. **A link is an event, proposed by an agent.** For each of that drawing's
   cited values, find the parsed callout it is: the existing citation's bbox and
   crop are the reference (Jeff's point 5 in the plan). Evidence for a link: the
   parsed value and band equal the cited ones, the callout's box overlaps the
   cited box on the same sheet and view, the form agrees. A link the evidence
   makes sure stands; anything else waits on Jeff's tick, the same rule as a
   binding proposal (`docs/ANNOTATION_SURFACE.md`, "A high proposal stands until
   Jeff says otherwise"). Through one script; Jeff's own link or rejection wins.
3. **A linked value is read from the parsed callout.** The model's value for a
   linked dimension is the callout's parsed value at the newest export of its
   drawing, resolved when the projections are built. The hand reading stays in
   the file as what was read and when. Where they disagree, the row says so in
   words and shows both; decide nothing silently. Jeff has not ruled which wins:
   until he does, the hand reading stands and the disagreement is listed for
   him (one line each, with the two crops).
4. **A hand reading is a named state**, not the default: every drawing-cited
   value reads "linked", "hand reading" or "link waits on Jeff" on its row and
   in the Checklist (if it has landed). The study's header counts them.
5. **The crop is the linked callout's own box** from the newest export.
6. **A new export changes the model.** With a second export of the chosen
   drawing in drawing-checker's data (a real one; never write to its inbox),
   rebuild and show: values that changed, links that carried, links that need a
   look. A page section lists what changed since the last export, value by
   value, old and new. If no second real export exists, prove it on a copy of
   the index in a scratch data root and say so.
7. **Retire the null pin honestly.** The test that asserts `element_id is None`
   becomes: null means hand reading, set means the id exists in drawing-checker's
   index. Rewrite the SOP's section to say what is true now.
8. **Measure Jeff's concern.** The lesson states, for this one drawing: values
   linked without help, linked after an agent looked, not linkable and why
   (frame unread, no parsed callout, callout split across spans), and the
   minutes per link. Then the same count projected over the other drawings from
   the rough match above, labelled as a projection.

## Guards

None. A disagreement or an unlinked value is a state on the page, never a
refusal to build.

## Definition of done

- On the served page after merge and rebuild
  (`http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2`):
  the chosen drawing's rows read "linked" with the parsed callout's crop, the
  study's totals are unchanged where the parsed and hand values agree, and every
  disagreement is listed.
- Deliverable 6 demonstrated, with before and after shots.
- Tests value-level; default tier green in the main checkout after a rebuild;
  the two fast node tiers; browser runner `--only` for suites touched; witness
  runner once for guards added or changed.
- Click-around first; shots under
  `docs/sessions/lessons/shots/a_slice_of_the_model_reads_its_values_from_the_parsed_drawing/`.
- Lesson: deliverable 8's table first; what drawing-checker's index lacked; what
  a whole-model version of this needs that the slice did not.
