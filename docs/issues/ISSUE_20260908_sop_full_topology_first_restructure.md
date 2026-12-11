---
type: chore
priority: low
status: deferred
area: docs/SOP_TOLERANCE_STACK.md
reporter: agent
audience: strategy
strategy: dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md
needs: agent
class: sop_follows_the_solver
defer_until: 2026-12-16
resolution: re-triaged 2026-11-21: BRIEF_20260909 consumed 2026-11-19 as "not now" -- the SOP is rewritten from what F4 does, a step of the draft's order table; back-link repointed there | burndown #7 2026-12-02 (strategy): Parked to 2026-12-16. The SOP is rewritten from what the feature solver does once the composed study has landed and Jeff has reviewed it (scope rows S8 and S14 of docs/SCOPE_end_stop_feature_solver.md); rewriting it during nights 2 and 3 would describe a procedure that is still moving. Nobody is misled by the document's shape today (the issue's own last paragraph).
---

# `docs/SOP_TOLERANCE_STACK.md` still reads as a linear-stack document with a topology pointer, not a topology-first procedure

> **Burndown #7, 2026-12-02 (strategy).** Parked to 2026-12-16. The SOP is rewritten from what the feature solver does once the composed study has landed and Jeff has reviewed it (scope rows S8 and S14 of docs/SCOPE_end_stop_feature_solver.md); rewriting it during nights 2 and 3 would describe a procedure that is still moving. Nobody is misled by the document's shape today (the issue's own last paragraph).

Handoff `topology_schema_v1` (2026-09-08) asked that
`docs/SOP_TOLERANCE_STACK.md` "become the procedure for authoring a topology +
studies; the linear chain is presented as the degenerate case, not a separate
document class." That session added a framing section ("Topology first: a
stack is the linear degenerate case", right after the intro, before "The one
rule") that states the decision, says which document to start from, and
cross-links `docs/DAG_TOPOLOGY.md` — but deliberately did **not** restructure
the ~1000-line document itself: Steps 0–8 are still written and ordered as the
linear-stack procedure, with topology treated as a pointer-out rather than
folded in as the general case with the linear chain as a worked example of it.

**Why not done in that session**: the file is paired against the code by
several string-anchored tests (`tests/test_sop_vocabulary.py`'s two
pipe-list anchors, each requiring an exact single match; the traced-ratio
figures pinned elsewhere) and the handoff's own instruction was that "the
citation core... moves intact" — restructuring a long, heavily
cross-referenced procedural document under one session's time budget risked
breaking an anchor invisibly. A conservative framing-only edit was judged the
smaller, safer change; see that session's lesson,
`docs/sessions/lessons/LESSONS_20260908_topology_schema_v1.md`, "What I chose
not to do".

**What a fuller pass would involve**, if a strategy session decides it is
worth doing:

- Deciding whether Steps 1–6 should be rewritten generically over "an element"
  (covering both `StackElement` and topology's `Dimension`) with the linear
  case as a worked example, or left as-is with a topology appendix.
- Auditing every anchor `tests/test_sop_vocabulary.py` and
  `tests/test_tolerance_stack.py` read out of this file before moving any of
  the surrounding prose, so a restructuring pass does not silently orphan a
  pairing test.
- Deciding whether `docs/DAG_TOPOLOGY.md` should be folded into
  `SOP_TOLERANCE_STACK.md` outright, or stay a separate, cross-linked document
  (the current shape) — the handoff's wording is compatible with either
  reading.

Not urgent: the framing added 2026-09-08 already tells an agent correctly
which document to start from and that the citation core is shared, so nobody
is currently misled by the document's shape — this is a documentation-quality
follow-up, not a correctness gap.

## Strategy disposition, 2026-12-11 (burndown #8)

Kept until the linked procedure settles. Its trap 4 ("element_id / run_id stay null") now contradicts the SOP's own element_id bullet; batch 2's `four_more_drawings_are_linked_to_their_parsed_callouts` was amended to correct that line.
