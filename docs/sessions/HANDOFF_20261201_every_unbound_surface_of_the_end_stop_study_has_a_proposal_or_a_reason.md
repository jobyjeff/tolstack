---
priority: high
depends_on: [a_bound_feature_has_a_frame_a_footprint_and_a_length]
model: opus   # face choices Jeff ratifies one click at a time; a wrong proposal costs his time
hitl: false
---

# HANDOFF 2026-12-01 — every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason: the agents' pass at the surfaces the solver still needs

Source: Jeff's note `20261201T180553_55uobx` ("Should we have the agents take
another attempt at binding all the faces or have they gotten as far as they
can without my input?") and the strategy session of 2026-12-01. **Read
`docs/SCOPE_end_stop_feature_solver.md` first**; this is row S12. The feature
solver reads each surface's frame from its bound faces, so the end-stop
study's unbound surfaces are now on the critical path. Baseline: trunk plus
the frames handoff (its coverage table is your work list). Scope:
`scripts/propose_bindings.py` and `tolerance_stack/interface_contact.py` only
where a proposal needs a rule they lack, their tests, and proposal events.
Do NOT touch: `apps/` (a parallel handoff is in the binding form),
`docs/topologies/`, `tolerance_stack/feature_geometry.py`, `kinematic.py`.

**The one write allowed into `C:\workspace\tolstack\data\inbox\feature-identity\`
is a proposal, through `scripts/propose_bindings.py`, exactly as
`docs/ANNOTATION_SURFACE.md` ("Proposals") describes.** No `bound`, no
`rejected`, no `retracted`, no edit of an existing file. Jeff accepts or
rejects each in the annotator.

## Where it stands (measured 2026-12-01)

- The study's 50 edges end on 58 features: 19 bound, 3 proposed, 36 neither.
- The log holds 48 open proposals in all; most are on v1 features.
- The frames projection's coverage table says, for each feature with no frame,
  which one binding would give it one (itself, or the nearest feature up its
  chain of fits that has a mesh). Many of the 36 need no binding of their own:
  a bolt shank takes its axis from the bore it sits in.

## Deliverables

1. **The work list**: from `frames.json`'s coverage table, the distinct
   surfaces that still need faces (after mate inheritance), each with its part,
   its mesh (or "no mesh"), and the edges of the study that wait on it.
2. **A proposal for each one that has a mesh.** Use the contact suggestions
   first (`data\projections\feature-identity\contact_suggestions.json`): where
   the mate is bound, the faces that touch it are the candidates. Otherwise the
   shape the end asks for, on the part the feature belongs to. Propose the
   whole feature: a split cylinder's every segment, both seats of an
   interrupted feature, a whole pattern (Jeff, 2026-11-10: a feature may be
   several faces). **Look at each proposal before writing it**: render the
   part with the proposed faces lit (the annotator's own scene, through the
   browser runner helper) and read the image. A proposal you would not accept
   yourself is not written; its row says why.
3. **A reason for each one that gets no proposal**: no mesh, two candidates
   you cannot tell apart (name both face sets), a part whose mesh is the
   assembly rather than the detail, a rejected feature (never re-propose what
   Jeff rejected).
4. **Jeff's list**: `docs/sessions/lessons/BIND_20261202_end_stop_surfaces.md`,
   one row per surface, ordered by part: the surface in the tree's words, the
   proposal (accept it) or the ask (pick it, with the candidate faces named),
   a link that opens the page on that feature
   (`http://127.0.0.1:8000/tolstack/viewer/topology.html` with the query the
   pane already takes for a feature), and a thumbnail of the lit faces. Count
   at the top: how many accepts, how many picks, how many need a mesh or a
   decision. This is the only thing Jeff has to do tomorrow for row S12; make
   it quick to walk.

## Definition of done

- Every surface on the work list has a proposal in the log or a reason on the
  list. The lesson states the counts.
- The binding log's existing files are byte-identical before and after (file
  count and a digest of the files that existed before, both printed); the new
  files are proposals only.
- Tests for any rule you added to the proposer or the contact engine. Default
  pytest green in the main checkout apart from tiers a worktree cannot run;
  rebuild the projections before the tiers.
- `BIND_20261202_end_stop_surfaces.md` exists and every link in it opens the
  named feature (check three by hand, say which).
- Lesson (`docs/sessions/lessons/LESSONS_20261201_every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason.md`):
  the counts; the surfaces with no mesh; where the contact engine gave nothing
  and why.
