---
type: bug
priority: high
status: resolved
area: feature-identity/v2 bindings
reporter: agent
needs: jeff
ask: Re-pick the pitch link's arm-end race bore in the 3D pane: it is bound to the outside of the eye
found_by: docs/sessions/HANDOFF_20261201_every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason.md
todo: 20261202T141418_mt6pts
resolution: resolved 2026-12-02 (strategy): Jeff retracted 0115 and bound faces 14, 16, 36, 37 (the r 7.144 bore) on 2026-12-02, binding log events 0174 and 0175
---

# The pitch link's arm-end race bore is bound to the outside of the eye

Event `0115_pitch_link_lower_outer_race_press_fit` (Jeff, 2026-12-01) binds
`vpa_end_stop_v2:pitch_link_213861_002@pitch_link_lower_race_bore` to face 15 of
the 213861-002 mesh (`afcc3c14…`). Face 15 is a cylinder of radius 9.000 about
the arm-end eye's axis, area 211.7, and it is the eye's **outside** (rendered in
the annotator's scene: `docs/sessions/lessons/shots/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason/check_pitch_link_lower_race_bore.jpg`).
The bore the MS14101-3 outer race (OD radius 7.141) is pressed into is the eye's
radius-7.144 cylinder: faces 14, 16, 36 and 37, the arm-end twin of the plate-end
bore's 54, 56, 72, 73 that this handoff proposed.

Why it matters now: the frames projection takes the arm-end outer race's OD frame
from this binding across the press fit (`source: mate`), so that frame carries a
9.000 radius. The axis is the same, so a position fold is unaffected; anything
reading the radius or the press fit's diameters off the frame is not. An agent
cannot correct a binding (`docs/ANNOTATION_SURFACE.md`, "Proposals"), and a
proposal for a bound feature is refused, so this waits on Jeff's re-pick.
