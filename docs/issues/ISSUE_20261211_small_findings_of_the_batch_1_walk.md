---
type: bug
priority: med
status: resolved
area: viewer / annotate pane
reporter: agent
class: walk_findings
found_by: docs/sessions/HANDOFF_20261210_batch_1_is_walked_counted_and_the_next_is_staged.md
handoff: docs/sessions/active/HANDOFF_20261211_the_small_findings_of_the_batch_1_walk_are_fixed.md
resolution: handoff completed 2026-12-12 -- closed automatically by dispatch when handoff `the_small_findings_of_the_batch_1_walk_are_fixed` moved to completed/; not independently verified.
---

# Small findings of the batch 1 walk (2026-12-11)

Found in the ten minutes off the acceptance list, on `integration` `aea1aff6`
served from a scratch root at 1900 × 1150 and 1366 × 768. Pictures are in
`docs/sessions/reviews/shots_20261211_batch_1/`; the page is
`docs/sessions/reviews/REVIEW_20261211_batch_1.md`. Rows 1 to 5 are taken by
the batch 2 handoff `the_small_findings_of_the_batch_1_walk_are_fixed`; rows 6
to 9 are confusing rather than wrong and carry a suggestion each for that
handoff to take or leave.

| # | Where | What the page does | What it should do | Picture |
|---|---|---|---|---|
| 1 | "One-page summary" link, and `?sheet=1` direct | For about two seconds before the sheet draws, the page reads "No topology projection. It is built in the tolerance-stack repository." with two "Connect folder" buttons and "How to read this" wrapped one word a line | Say nothing (or a loading state) until the projection is read; the "no projection" words belong to a fetch that failed, not one in flight | `A6b_sheet.png` |
| 2 | Kinematic study header at 1366 × 768 | The +72 line wraps to three lines ("+72 deg / stop / (feather)") and the −7 verdict line is below the results pane's fold | Both stops' verdicts visible on a laptop; wrap the margin and RSS figures before the stop's name | `off_17_small_window.png` |
| 3 | Stack page `?stack=pitch_link_to_pitch_plate`, element 1 (bushing length) | The note says 214820-002's drawing "is still not in data/inbox/specs/, so nothing in this repo can re-read it" and the crop reads "no crop — unresolvable" | `214820-002 A.1 BUSHING, PLAIN, ALUMINUM BRONZE, .1900 ID X .1875 LONG.pdf` is in drawing-checker's inbox since 2026-12-09 (fresh read F14 row 12): cite it and resolve the crop, or say the drawing is in hand and unread | `off_15_stack_page.png` |
| 4 | Checklist sign-off, no folder granted, picker cancelled | Prints the browser's exception under Sign: "Failed to execute 'showDirectoryPicker' on 'Window': The user aborted a request." | Everyday words: the folder was not granted, so nothing was written | `off_40_sign_no_answers.png` |
| 5 | Toolbar at 1900 px with the pane open | The bar wraps: Groups and View sit alone on a second line once Side by side / 3D / DAG are drawn | One line at the window widths the pane is used at, or a deliberate second row | `A6b_groups_menu.png` |
| 6 | Tree, a part row clicked | The row lights; the Preview stays "PREVIEW"; the map and grid do not answer. Already seen on 2026-11-14 (`ISSUE_20261114_small_findings_of_the_merged_page_walk.md`, row 2, "a part or assembly has no Preview of its own") and still so | Suggestion: a part's Preview lists its features and its drawing link (a part has no picture by the 12-10 decision; it can have words) | `off_09_tree_part.png` |
| 7 | The address bar | Switching the model, picking a study, a node, an edge or a part leaves the URL as it was; only the pane view and the sweep pose are written (`writePaneViewUrl`, `writePoseUrl`). Reload keeps what the URL carried and loses the rest | Suggestion: write the selection into the URL with `replaceState` the way the pose is written, through `VA.DEEP_LINK_PARAMS` | `off_02_other_model.png` |
| 8 | Tree, Unchecked filter | The parts stay folded with counts ("1 of 3"); a reader opens each part to reach a line | Suggestion: the filter unfolds the parts it leaves | `off_10_filter_unchecked.png` |
| 9 | Tree, right-click while the pane loads | Nothing opens and nothing says why (three tries at 12 to 15 parts loaded; the fourth, at 17, opened the menu). `openRowMenu` returns nothing until `flyoutLoaded` | Suggestion: a one-item menu saying the 3D pane is still loading, or the row's own items that need no pane | `off_52_tree_menu_part.png`, `off_54_tree_menu_still_part.png` |

Seen and not filed again: the grid lists 5 of the 19 "being built" rows
(`ISSUE_20261209_the_kinematic_grid_shows_no_row_for_the_edges_beside_the_hub_chain.md`);
the map at half the window is a 117 px strip
(`ISSUE_20261210_at_half_of_jeffs_window_the_map_region_is_a_strip_120px_wide.md`).

## Addendum 2026-12-11 -- `the_small_findings_of_the_batch_1_walk_are_fixed`

| # | Disposition |
|---|---|
| 1 | **Done.** Until the first read answers, the page shows nothing of its own (`VA.isWaiting`): the banner is empty, the topology region draws nothing, and a `?sheet=1` address keeps the shell hidden. A failed read still says "No topology projection". Pinned by the one-sheet browser suite, with `topologies.json` held open on a served page (sheet, study and model pages). |
| 2 | **Done.** The verdict strip's figures wrap first, at their " · ", and a stop's name wraps only past 14em. Pinned at 1366 × 768 by the one-sheet suite: both verdict lines inside the results' box, each name on one line. |
| 3 | **Done.** `bushing_214820` cites 214820-002 rev A SECTION A-A at an established export and is `traced`; gap 3 is closed. The stack reads 5 traced / 1 inferred / 2 untraced of 8 (was 4 / 1 / 3). |
| 4 | **Done.** A turned-down folder ask reads "No folder was granted, so nothing was written." under Sign, and "No folder was granted." on Connect folder or Re-grant. The pane's bind refusal uses the same words. |
| 5 | **Done**, as a deliberate second row. The bar has two groups (the grid's rows; what the middle draws). Each keeps its own line, so a narrow column puts the second group on a second row at the bar's left edge. Pinned at 1900 and 1700 px with the pane open. |
| 6 | **Left.** A part's Preview listing its features and its drawing link needs its own record shape (`VA.elementRecord` has no part record). Still open here. |
| 7 | **Left.** Writing the selection into the URL touches every selection writer and the deep-link reader's precedence over a stored model. Still open here. |
| 8 | **Taken.** Under a filter every fold it leaves starts open, and a fold the reader set still wins (`views/nav.js`'s `planItem`). |
| 9 | **Left.** The part and body rows' menu needs the loaded pane. Saying so needs a new menu word, or the menu needs items that do not depend on the pane. Still open here. |

Rows 6, 7 and 9 keep this issue open.

## Row 9, 2026-12-12 -- the_pane_answers_a_hover_while_it_opens

Not reproduced, on this branch or on its base. The right-clicks were scripted
(`data/scratch/pane1212/tools/menu_probe.mjs`), with the click → menu time
read off the page's own `contextmenu` event and the menu node:

- End-stop model: right-clicks at 2 s and 10 s after the pane's iframe
  appeared.
- v1's kinematic page: right-clicks at 6, 10, 14, 18 and 22 s, while the
  pane was loading.

A part row's menu (Isolate, Hide) opened every time, 17-632 ms after the
click, in both trees. `flyoutLoaded` is the iframe's own `load` event, true
about a second after the pane appears, so it was not what held the walk's
menu. The walk's driver waited 1.2 s after its click, on a thread the pane's
loading kept busy, so the likeliest explanation is a menu that opened after
the screenshot.

Built anyway, as the handoff's fallback for the window before the iframe has
loaded:

- A part or body row offers its show and hide items as soon as the pane is
  open (they are the page's own state, posted when the pane answers).
- A feature row, whose form needs the loaded pane, shows one unavailable line
  ("3D pane still loading").
- A menu opened before the iframe loaded is opened again in place once it has.

Shots: `docs/sessions/lessons/shots/the_pane_answers_a_hover_while_it_opens/*_menu_*`.
