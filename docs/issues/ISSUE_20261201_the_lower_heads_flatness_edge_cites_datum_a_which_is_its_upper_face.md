---
type: bug
priority: low
status: deferred
area: topology/v2 citations
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_v2_cites_the_sheets_already_read.md
defer_until: 2026-12-31
class: citation_names_the_wrong_frame
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# The lower head's flatness edge cites datum A, which is the head's upper face

`piston_head_lower_face_flatness` (v1 and v2) reads "lower piston head lower
face flatness, as an offset" and cites 214699-002's `⏥0.05`, the frame that
makes datum A. On the sheet, datum A is the **upper** face:

- SECTION A-A has `⏥ 0.05` (datum A) on the face at the top of the section
  and `// 0.05 A` on the face at the bottom.
- The bore's 1.0 relief or chamfer is on the bottom face of the section. On the
  214699-002 mesh the bore's faces (1 and 2) run z 211.84 to 213.33, and the
  head spans z 210.835 to 213.326. So the 1.0 without the bore is at the low
  end, on the face that sits on the piston body's seat and on the mount's
  stop. That makes the section's bottom face the lower face (this is a
  measurement, used for identity only).

The band is the same 0.05 either way, because a parallelism zone also bounds
flatness. What is wrong is the callout: the lower face's frame is
`// 0.05 A`. Only the citation text and its note need to change, on v1 and
v2 together, and no number moves.

The same reading leaves `piston_head_lower_pilot_to_feather_stop` open:
the bore is `⊥ Ø0.2 A`, squared to the upper face, not to the stop.
