---
type: bug
priority: med
status: open
area: viewer/tree
reporter: agent
audience: tactical
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
---

# The tree moves its rows when the pointer arrives over it

On the end-stop model (v2), once the hub carries ten features and the base
holds the blade's two bearings, the tree's column moves under a pointer that
has just arrived over it. The move is most of a row, and it happens after the
column had held still for half a second before the move. Hover itself only
changes a row's background (`apps/viewer/topology.css`, `.navtree__row--hot`),
so the move is the column being drawn again, not a style.

Seen twice on 2026-12-04, both with the main checkout's projections rebuilt
from the handoff's tip into a scratch root:

- **The tree holds still.** After the column was scrolled by 90 px and had
  settled, the gas-spring mount's twisty read at y 327 (centre 334). Once
  the pointer was there, the twisty sat at y 308, 19 px up. The press then
  landed on the row's body and selected the part instead of opening it.
- **The right-click menus.** The pilot bore's row was read at centre y 391
  and stayed there for 250 ms. A right-click pressed there (Playwright moves
  the pointer, then presses) opened the menu of the mount's base face, the
  row beside it. Its "Edit faces" opened the base face's form, and its
  Unbind retracted the base face's binding (`tan_link_mount_height`).

On integration (`2be2c060`) the same probes passed those checks in review
round 4's baseline runs, with the same app code. The model is the difference;
which part of it makes the column redraw is not known.

Both probes now move the pointer first, read the row again and press where
it is. That is honest for what they check, which is the press. It does not
fix what a reader sees: a row moving away as the mouse reaches it.

What would close it: find what draws the column again when the pointer
arrives (a hover the pane answers with a tree message, perhaps, which the
page re-renders) and keep the rows where they were, as the press and write
paths already do. A check would read a row's top before and after a
`mouse.move` onto it.
