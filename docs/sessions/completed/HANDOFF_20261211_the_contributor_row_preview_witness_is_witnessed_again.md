---
priority: med
depends_on: [the_grid_is_the_checklist]
model: sonnet
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — the_contributor_row_preview_witness_is_witnessed_again: the contributor-row Preview guard fails when its own hover is removed

Source: `docs/issues/ISSUE_20261211_the_contributor_row_preview_witness_has_decayed_on_integration.md`
(med, class `decayed_witness`; read it in full). Baseline: master after
`the_grid_is_the_checklist` lands — **sequenced behind it because that handoff
reworks the grid rows this guard hovers** (`apps/viewer/views/topology.js`, the
contributor rows), so re-anchoring before it lands would anchor to code about to
move. Scope: the guard's browser suite, its mutation-witness registry entry, and
— only if the contract really moved — the hover wiring in
`apps/viewer/views/topology.js`. Do NOT change what the page does on hover beyond
what the contract below needs.

## The defect

`browser__pointing-at-a-contributor-row-previews-its-edge-s-record__dbc9b669`
is NOT WITNESSED: with its declared mutation applied (drop
`hotHover(hot, el, hotKey("edge", planRow.id));` before `nameRow`), the guard
"pointing at a contributor row previews its edge's record" in suite "kinematic
study page (deep link, chart hover, contributors, no projection)" still passes.
Reproduced on integration alone at `7882cffb`, so the decay predates the branch
that found it. Something other than the row's own hover sets
`.detail__preview[data-preview-key]`.

## Deliverables

1. **Find the other path** that sets the Preview (another listener on the row
   or cell, or the map's lead following a selection or route change) and name it
   in the lesson.
2. **Restore the witness.** If the row's own hover is still the contract,
   tighten the guard so only that hover can satisfy it (e.g. assert the Preview
   was empty, or showed another key, immediately before the hover). If the
   contract moved to the other path, re-anchor the mutation there and say so.
   Do not loosen the guard to make the witness pass.
3. Check the sibling entries in the same suite for the same decay with
   `--only`, and report each one's verdict.

## Definition of done

- `node scripts/run_mutation_witness_tests.mjs --changed-since master` (the
  branch's own merge-tier spelling) reports the entry **witnessed**, and the
  guard green without the mutation.
- Default tier and the viewer fast tier green.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_the_contributor_row_preview_witness_is_witnessed_again.md`):
  the second path and which way the contract went.
