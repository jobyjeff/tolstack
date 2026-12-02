---
type: bug
priority: med
status: resolved
area: apps/viewer layout, side divider
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page.md
handoff: docs/sessions/HANDOFF_20261201_the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them.md
class: pane_state_lost_across_a_reader_gesture
resolution: triage 2026-12-01: staged the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them -- handoff completed 2026-12-01 -- closed automatically by dispatch when handoff `the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them` moved to completed/; not independently verified.
---

# A grid width remembered from a wider window runs past a narrower one

Seen on the 2026-12-01 walk (`docs/sessions/lessons/REVIEW_20261130_values_on_v2.md`,
row J7; shot `shots/the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page/55_3d_only_1440_before.png`).

**Repro.** At 2560 x 1300, open the 3D pane in the 3D view (the grid's
remembered width is then 1148 px, the default there). Resize the window to
1440 x 900, or reload at 1440 x 900 with that width remembered.

**What the page does.** `.tv__main` is capped by `topology.css`
(`max-width: calc(100vw - 420px)`), so it is 1020 px wide. But the tree takes
300 px and the pane keeps 176 px, so the grid starts at x 478 and ends at
1498: **58 px past the window's right edge.** The page does not scroll
sideways (the shell hides overflow), so the Reload button is cut to "Re" and
the CONTRIBUTION column is cut off. A reload at 1440 does not fix it, because
the remembered width is read again. A fresh browser (nothing remembered)
lays out at 1440 with a 560 px grid and fits.

**Expected.** The grid's right edge never leaves the window. The cap's 420 px
is less than what the tree and the pane's own floor take together.

**Sites.** Every pane view uses the same width (`state.sideWidth`): Side by
side, 3D and DAG were each measured at the same 1348 px at 2560. The closed
pane uses `.tv--nodag` / its own width rule and was not measured here.
