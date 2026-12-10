---
type: bug
priority: low
status: deferred
area: viewer/annotate pane
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261209_the_walk_reads_the_closing_study.md
defer_until: 2027-01-09
class: walk_findings
resolution: deferred (triage 2026-12-10): low by default, 30 days
---

# Small findings of the closing-study walk (2026-12-10)

All of these were seen on the merged tree (`integration` `076158ec`), served on
port 8897 at 3840 × 2160 over a scratch copy of the data. The shots are in
`docs/sessions/lessons/shots/the_walk_reads_the_closing_study/`.

| # | What | Where it shows | Shot |
|---|---|---|---|
| 1 | Under the tree's Unchecked filter, the first feature row (`blade_root_pitch_arm_shoulder`) opens as "5 of 21", so Next's run does not follow the tree's order. A reader starting at the top cannot tell that four come before it. | the form's run count | `t7_unchecked_next_1.png` |
| 2 | The form opens before the scene has loaded (about 20 s on the end-stop model). For that time the Faces box is empty even on a bound feature. On the locating boss it filled in once the meshes arrived. It reads as "nothing bound" while it waits. | the form at 6 s after load | (not kept; the 20 s shot is `t6_boss_on_its_view.png`) |
| 3 | Next from the blade root's shoulder to its outboard bearing seat looks like a cut: the frame at 50 ms already shows the new part, and the rest of the glide is a slow turn. Next from the seat to the pitch link's outer race glides the whole 550 ms. The first move may be the "Other parts" emphasis switching at once while the camera's move is small. | the filmstrips | `t8_next_filmstrip_a.png`, `t8_next_filmstrip_b.png` |

Not refiled: an Unchecked feature whose faces are on blade 1's mesh opens with
an empty set and a view that does not light it
(`ISSUE_20261210_an_unchecked_feature_whose_faces_are_on_another_mesh_opens_with_an_empty_set.md`).
The grid shows 5 open rows while the header says 20, because the hub chain's
rows are not in the grid
(`ISSUE_20261209_the_kinematic_grid_shows_no_row_for_the_edges_beside_the_hub_chain.md`).
