---
type: chore
priority: low
status: resolved
area: drawings inbox
reporter: agent
needs: jeff
ask: Export the 214936-002 countersunk bushing drawing into the drawing-checker inbox
found_by: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
todo: 20261204T145007_yp7wwe
resolution: triage 2026-12-09 -- Jeff exported it; 214936-002-A.pdf is in drawing-checker data/inbox/drawings (arrived 2026-12-09 14:24, strategy 2026-12-09), todo retired; reading its bands rides the hub chain handoff, which was told the drawings are in
---

# The 214936-002 countersunk bushing's drawing is in neither inbox

The mount end's other cheek now carries the 214936-002 countersunk bushing
(`countersunk_bushing_214936_002` in `topology_vpa_end_stop_v2.json`, 217755-001
find 47, "BUSHING, PLAIN, COUNTERSUNK, .1900\" ID X .1875\" LONG"). Neither
`C:\workspace\tolstack\data\inbox\drawings\` nor drawing-checker's inbox has
a 214936 drawing, so three things wait on it:

| node or edge | what it needs |
|---|---|
| `tan_link_mount_countersunk_bushing_od` (`size_gap`) | the outer cylinder's band, for its fit in 215198-A's Ø 9.000 +0.015/0.000 bore |
| `tan_link_mount_countersunk_bushing_bore` (`size_gap`) | the bore's band, for the NAS1153E14D screw's fit |
| `tan_link_mount_countersunk_bushing_wall`, `..._bore_to_race_face` | the bore's position from the outer cylinder, and the inner end's squareness |

The parts list's ".1900\" ID X .1875\" LONG" is a description, not a band, and
is not cited. Once the PDF is in drawing-checker's inbox an agent reads it the
way 211395-007-A and 213399-016-A were read on 2026-12-02. If the drawing makes
it a press fit, `tan_link_mount_countersunk_bushing_fit`'s interface changes too.
