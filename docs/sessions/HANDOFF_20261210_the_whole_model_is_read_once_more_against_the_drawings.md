---
priority: high
depends_on: []
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-10 — the_whole_model_is_read_once_more_against_the_drawings: a fresh read of model v2's structure, changing nothing

Source: Jeff, 2026-12-10: "probably worth one more agent pass at reviewing the
full model/topology. I *think* it's correct now, the last few times I've
inspected it I didn't find any topology errors." Plan of record:
`docs/PLAN_many_streams.md` (decision 3). Baseline: trunk at the 2026-12-10 batch
merge (`ec3e3f8e`). Scope: one review page and its shots under
`docs/sessions/reviews/`, and issues under `docs/issues/`. This handoff edits no
code, no topology file and no event stream. Do NOT sign hit-list lines (another
handoff does, line by line); this read is about structure.

## The question

Is model v2 (`docs/topologies/topology_vpa_end_stop_v2.json`, the end stop of the
217755-001 gas-spring configuration) the mechanism the drawings show? Read it
as someone who has not seen it: do not start from the model's notes or from
earlier review pages.

## Deliverables

1. **Every part and every joint, against the assembly.** For each part: is it in
   217755 where the model puts it, held by what the model says holds it? For each
   joint: is it the joint kind the meshes and the drawing show (a seat, a pilot,
   a pin in a bore, a spherical bearing as two bodies, a fastener pattern that
   clocks, a contact at a stop)? Sources, all read-only: the assembly drawing's
   runs under `C:\workspace\drawing-checker\data\runs\` (217755), the part
   drawings there and under `C:\workspace\drawing-checker\data\inbox\drawings\`,
   the meshes under `C:\workspace\tolstack\data\meshes\`, the bound faces in
   `C:\workspace\tolstack\data\inbox\feature-identity\`.
2. **What is missing.** A part in the load path that the model leaves out, a
   joint drawn that the model merges into another, a datum scheme on a drawing
   that the model's edges do not follow (an edge measured from a face the
   drawing does not dimension from).
3. **What is there and should not be.** A feature no drawing and no mesh shows,
   two features that are one surface, an edge that repeats another.
4. **Bodies.** Which parts move as one rigid body, checked against the joints:
   a body that holds a joint with play inside it is a finding.
5. **Jeff's own rules, checked across the whole model**: every spherical bearing
   is two bodies; each lug is a bolt stack; a pin, shaft or blade root held at
   two places is a line through two points; a shared node states its joint kind;
   215177 is only the container.
5a. **The spindle (Jeff, 2026-12-10, added after staging).** "The spindle doesn't
   interact with the gas spring/pitch plate (though it is coaxial in CAD)." The
   2026-12-10 review asked whether "the spindle takes" the pitch plate's tilt in
   its two Slydring grooves; that question had a wrong premise. Check everything
   in the model that names the spindle (`pitch_plate_spindle_bore_axis`,
   `hub_spindle_bore_axis` and any edge between them): say what each stands for
   on the drawings, and whether any joint, fit or guide in the model lets the
   spindle hold or steer the pitch plate. If one does, it is a finding. Then say,
   from the drawings and meshes, what does keep the plate square to the axis as
   it slides.
6. **The review page**, `docs/sessions/reviews/REVIEW_20261210_the_whole_model_read_fresh.md`.
   It opens with one table: finding, where, how sure, what it would change in
   the study. Then one picture per finding (the drawing crop beside the map or
   the mesh). Arithmetic and long reasoning collapsed. A section at the end:
   what was not read and why. If the model is right, the page says what was
   compared to reach that, part by part.
7. **Each finding that needs a change is an issue** in `docs/issues/` with
   frontmatter, naming the fix in one line, so the handoff that ends the batch
   can stage it. A finding only Jeff can settle is `needs: jeff` with one
   question.

## Definition of done

- The review page exists with the result table first and a picture for every
  finding; every part and joint of v2 appears in its "what was compared" list.
- No tracked file outside `docs/sessions/reviews/`, `docs/sessions/lessons/` and
  `docs/issues/` changed (`git diff --stat` in the lesson).
- A diff that touches only `docs/` runs the two fast node tiers and the default
  tier's document checks; say what ran.
- Lesson: how long each part took to read, which sources were hard to use, and
  whether the hit-list's questions would have caught each finding.
