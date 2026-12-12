---
type: bug
priority: low
status: open
area: feature-identity/pitch arm
reporter: agent
needs: jeff
ask: In the annotator, take or reject the suggested face for the pitch arm's face A; your binding sits on a small step facing away
found_by: docs/sessions/HANDOFF_20261211_the_last_three_bodies_are_worked_down_the_hit_list.md
---

# The pitch arm's face A is bound on a step, not the face on the shoulder

`pitch_arm_datum_a` carries Jeff's binding of 2026-12-02 (event 0118): face
187 of the 215071-001 mesh (`e1c41692`). Read off the mesh, at blade 1's
occurrence, in the frame the blade mesh records:

| face | x | facing | r | area |
|---|---:|---|---|---:|
| 187 (bound) | 92.95 | −x | 34.6 to 35.7 | 47 mm² |
| 250 (proposed) | 96.475 | +x | 35.2 to 36.4 | 231 mm² |
| blade root shoulder, 1079 | 96.5 | −x | to 36.6 | |

215071-C's datum A is "the face that sits against the blade root's shoulder"
(Jeff). Face 250 faces the shoulder, 0.025 from it. Face 187 is a small step
inside the ring. It sits 3.5 short of the shoulder and faces the same way as
the shoulder, so the two never meet. The node's own note already names face
250.

Proposal 0211 (`medium`) names face 250. It shows in the feature's form as a
suggested correction. The hit-list line is signed `needs_jeff` with this
question.

**No number waits on this.** No study row stands on `pitch_arm_datum_a`. What
the binding drives is the face's frame on the page, and the frame of the gap
`pitch_arm_on_blade_root_shoulder`, which carries no value.
