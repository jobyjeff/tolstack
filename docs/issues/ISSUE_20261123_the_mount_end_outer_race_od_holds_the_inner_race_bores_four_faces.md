---
type: bug
priority: med
status: resolved
area: feature-identity/v2 bindings
reporter: agent
needs: jeff
ask: After the sealed bushing handoff lands, rebind the mount-end inner race's bore (0112 is on the outer race)
found_by: docs/sessions/HANDOFF_20261122_the_tree_sits_beside_the_3d_canvas_and_holds_still.md
todo: 20261125T125730_nqmtnw
resolution: resolved 2026-12-02 (strategy): Jeff rebound the mount-end inner race's bore to faces 30, 31 (r 2.41) on 2026-12-02, binding log events 0176 and 0177, superseding 0112
---

# The mount-end outer race's outside cylinder holds the inner race bore's four faces

> **Burndown #6, 2026-11-30 (strategy).** Measured: the wrong pick is 0112, not 0114. In `fits.json` the fit of `tan_link_lower_inner_race_bore` is a cylinder of radius 7.141 mm, the MS14101-3 outer race's outside diameter. Its axis is still right. The bushing handoff carries this and will name the face ids to rebind.

Two of Jeff's 2026-11-23 events bind the same four faces of the MS14101-3
mesh (`34f032f0…`, faces 0, 1, 20, 21) to two different features:

| event | feature | faces |
|---|---|---|
| `0112_tan_link_lower_inner_race_on_mount` | `tan_link_lower_inner_race@tan_link_lower_inner_race_bore` (the inner race's bore) | 0, 1, 20, 21 |
| `0114_tan_link_lower_outer_race_press_fit` | `tan_link_lower_outer_race@tan_link_lower_outer_race_od` (the outer race's outside cylinder) | 0, 1, 20, 21 |

A bore and an outside cylinder of the same bearing cannot be the same faces,
so one of the two picks is wrong -- most likely the second, made five minutes
after the first with the same set still in the pick. Nothing an agent can do
settles it: a binding is a person's (`docs/ANNOTATION_SURFACE.md`).

Since handoff `the_tree_sits_beside_the_3d_canvas_and_holds_still` both rows
say "shares a face" in the shell's tree, naming the other feature on hover.
The fix is a Correct on the outer race's outside cylinder (or on the bore,
if that was the wrong one); the note goes away when the two hold different
faces.
