---
type: chore
priority: low
status: deferred
area: tolerance stacks/v1
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_v2_cites_the_sheets_already_read.md
defer_until: 2026-12-31
class: citation_authoring_gap
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# v1's 214820-002 bushing element can now cite the drawing that has landed

`docs/tolerance_stacks/stack_pitch_link_to_pitch_plate.json`, element
`bushing_214820`, is `untraced`. Its export is marked unestablished: "The
214820-002 part drawing is not in this repo and never has been". The band it
uses is Jeff's 2026-09-15 reading of 4.76 +0.00/-0.13.

The drawing landed in drawing-checker's inbox on 2026-11-30, as
`214820-002 A.1 BUSHING, PLAIN, ALUMINUM BRONZE, .1900 ID X .1875 LONG.pdf`
(sha256 `2d6fdedda07fcb0d83056e2a601a8046440554564e4d3b63870954af0f2f5742`,
run `20261130_161352_214820-002_A.1_BUSHING,_PLAIN,_ALUMINUM_BRONZE,_.1900_ID_X_.1875_LONG`).
Sheet 1, SECTION A-A, zone E6, prints the same band: 4.76 0.00/-0.13. v2's
straight-bushing walls already cite this export. The fix is to establish the
export on the element and trace it. The traced ratio moves. The crop builder
prints the stale reason on every rebuild.
