---
type: bug
priority: high
status: open
area: topology/v2 pitch plate slide
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
---

# The slide ring on the piston heads is a third guide that v2 leaves out

**Fix in one line:** add 215256-001 to the pitch-plate body, a node on the
piston cover's Ø 56.972 bore (214958 datum B), and a slide gap between them;
then decide whether that slide or the two Slydrings set the plate's tilt.

217755 A.1 (PRELIM 2026-AUG-19) sheet 6, DETAIL W, find 94 is 215256-001
"SLIDE RING, PROPELLER GAS SPRING". It sits in the groove between the upper
head's Ø 52.528 step (214698) and the lower head's top face (214699), and it
runs in the piston cover's bore: Ø 56.972 +0.051/0, datum B, ⊥ 0.015 A
(214958 sheet 2). Two readers found it independently. The plate is therefore
guided at three places:

- the two Slydrings in 213668. The model has these, as
  `pitch_plate_slide_bushings_to_piston_body`, read by the two-support rule over
  `gas_spring_mount_ring_groove_spacing`;
- the ring on the heads, in the cover bore. The model does not have this one.
  It has no 215256 part, no node on the cover bore, and no slide edge there.

**Why it matters to the stop study:**
- The slide's tilt term is the one stop-chain row still open
  (`ISSUE_20261210_the_slide_row_has_both_ring_grooves_and_stops_on_a_contact_with_no_closed_form.md`).
- The heads sit about 35 to 40 mm beyond the lower Slydring. A Slydring tilt of
  about 0.1 over the 28.06 span would move the heads about 0.12 mm sideways.
- The bare lower head (Ø 56.884 ±0.012) has only 0.04 to 0.08 radial
  clearance in that bore, before the ring is counted.
- So the cover bore may bound the plate's tilt more tightly than the Slydring
  pair does. With three supports, the pair alone is not the axis the plate
  takes.

**What is missing:** 215256's drawing is in neither inbox, so the ring's
section and its radial play are unknown. That gap is filed separately
(`ISSUE_20261210_the_215256_slide_ring_drawing_is_in_neither_inbox.md`).

**Options:**
1. Model the third support, and let the tilt be the smallest that the pair and
   the head-in-bore allow. **Recommended**, because it is what the drawing
   shows.
2. Keep two supports and state, on the slide edge, why the ring never takes
   load.

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f01_slide_ring_third_guide.png`.
