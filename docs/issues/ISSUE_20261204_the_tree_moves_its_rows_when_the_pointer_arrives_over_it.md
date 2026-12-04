---
type: bug
priority: med
status: deferred
area: viewer/tree
reporter: agent
audience: tactical
found_by: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
class: layout_motion
defer_until: 2026-12-18
resolution: triage 2026-12-04: med beyond budget of 3, deferred 14d; class has no program, so a date; root cause unknown (investigation), the probes now wait for the row to settle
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

> **Review round 5, 2026-12-04 (the merged tree `fb81fb99`, root rebuilt from it).**
> Two things for whoever takes this:
>
> - With the probes reworked, "the tree holds still" is **5/5** on the merged
>   tree, where integration's own run of the old probes was 3/5. Its two
>   integration reds ("…selecting from the tree, a binding written from the
>   pane and a tree update from the pane keep the row under the pointer where
>   it was", "…closing the pane takes the structure out of the column…") now
>   pass. That is the probe waiting for the row to settle under the pointer
>   before it presses, so the suite no longer sees a row that moves on
>   arrival. Until this issue is closed, nothing in the browser tier does.
> - The map suite ran 32/32 three times on the merged tree (the whole tier
>   and twice `--only`), but **27/32** once, in the witness gate's clean run:
>   "ROW NOT HOVERED: the hub's part row" and "ROW NOT CLICKED: …
>   piston_head_upper_214698_002 -- the row was not on the page for 15000ms".
>   Rows missing from the column for seconds may be the same redraw.
