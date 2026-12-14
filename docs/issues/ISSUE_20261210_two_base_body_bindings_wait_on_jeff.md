---
type: chore
priority: low
status: open
area: feature-identity/v2 base body
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_first_body_is_worked_down_the_hit_list.md
needs: jeff
ask: On the base body's Checklist, answer the two bindings marked Needs Jeff (mount attachment bore, hub mount-bolt holes)
todo: 20261211T123620_rym805
---

# Two base-body bindings wait on Jeff

The base body's hit-list was worked line by line on 2026-12-10. Two lines are
signed `needs_jeff`, because each is a binding he wrote and only his tick
changes it.

| line | what the check found | his click |
|---|---|---|
| `feature:tan_link_mount_bore` ([open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_mount_bore&pane=1)) | His binding (event 0179, 2026-12-03), faces 1569–1572 of the 215175-001 mesh, fits Ø 4.830: the pressed-in sealed bushing's bore. The feature is 215198-A's Ø 12.290 ±0.010 bore, which faces 768/769 fit (r 6.145), on the same axis. Proposal 0180 offers them (medium); it is already on `BIND_20261209_last_end_stop_surfaces.md`. The study's figure is the same on either coaxial bore. | Keep his faces, or take 0180. |
| `feature:tan_link_mount_fastener_clocking` ([open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=tan_link_mount_fastener_clocking&pane=1)) | The mount's side binds all ten Ø 5.8 holes (20 faces); the hub's side binds one Ø 5.50 hole (faces 743/744) of 212966-006's ten (DETAIL M, 10 PLACES). | Add the hub's other nine holes, or say one is enough. |

When both are answered, the two lines read not checked (their binding moved)
and the next session re-signs them.

## 2026-12-13 — v1's line waits on the same click

`v1_is_worked_down_the_hit_list` signed v1's `feature:tan_link_mount_bore`
`needs_jeff` for the same reason: event 0179's faces 1569–1572 fit Ø 4.830, the
bushing's bore. Proposal 0180 is keyed on v1's feature (`vpa_pitch_linkage`), so
one Accept or Reject answers both models' lines. v1's node now carries 215198-A's
Ø 12.290 ±0.010 (C11) as its size, entered that session. No second proposal was
written.
