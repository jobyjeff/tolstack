---
type: bug
priority: low
status: resolved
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

## Addendum 2026-12-03 (handoff each_stop_is_a_contact_between_two_faces)

Read for the stop's contact (deliverable 5 of that handoff). The edge's ends are
**not** the wrong way round for the contact, so nothing is filed for the
model:

- The propagation takes the moving end from the graph, not from the edge's
  direction. The zone's feature is the head's seat zone, which is how the
  head is held, so the head moves by the inverse. The feather-contact zone,
  and the upper head seated on it, move by the zone's 0.025.
- Reversed, the contact zone would move by the same 0.025. The derived row is
  0.0432 at -7 and 0.0312 at +72, which is the first cut's.
- If the callout is corrected to `// 0.05 A`, the rule reads an orientation:
  tilts only, over the lower face's own 27.442. The feather ring's outer
  radius is that same 27.442, so the tilt reaches the contact by
  0.025 / 27.442 × 27.442 = 0.025. That is the same number through the tilt
  instead of the shift.

The citation fix this issue names still stands, and no number moves.

## Addendum 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`): v2 entered, v1 left frozen

v2's `piston_head_lower_face_flatness` now cites `∥0.05 A` (214699-002 sheet 1, zone B6, bbox [347.0, 637.6, 409.1, 653.8]). The band, ±0.025 inferred, is unchanged; the dimension's name now says parallelism. The feature layer reads the new callout as an orientation to A, not a flatness shift. The composed −7 row moves 0.0432 → 0.0431, and the +72 row is unchanged.

v1 keeps `⏥0.05`, because the handoff froze v1 apart from two edges. `tests/test_kinematic.py` now pins the edge under `TEN_COPIED_THEN_RECITED`: the same band and another callout. v1's half is what remains here.


## Addendum 2026-12-13 (review of `v1_is_worked_down_the_hit_list`): v1's half entered — resolved

v1's `piston_head_lower_face_flatness` now cites `∥0.05 A` as v2's does (214699-002 sheet 1, B6; the same ±0.025 band), and the edge is back in `TEN_COPIED` (`tests/test_kinematic.py`; `TEN_COPIED_THEN_RECITED` is empty). The reviewer re-computed B6 from the crop builder's grid at bbox [347.0, 637.6, 409.1, 653.8] and saw both frames on the crop: ⏥ 0.05 over datum A on the upper face, ∥ 0.05 A on the lower. No v1 number moved (the scratch roots' `kinematic_studies.json` and `sensitivities.json` compared by path). Nothing named here is left, so the status is `resolved`.
