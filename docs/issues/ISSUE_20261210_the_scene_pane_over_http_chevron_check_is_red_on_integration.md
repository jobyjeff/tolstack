---
type: bug
priority: med
status: resolved
area: viewer/browser tier (annotate pane)
reporter: agent
found_by: docs/sessions/HANDOFF_20261209_the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps.md
class: browser_check_timing_under_load
handoff: docs/sessions/HANDOFF_20261210_the_chevron_check_says_why_it_is_red.md
---

# The scene-pane-over-HTTP suite's chevron check is red on integration

`node scripts/run_viewer_browser_tests.mjs --only "the scene pane reads over HTTP"`
goes **9/10, FAIL** on one sub-check:

> `[real] the divider's chevron closes the pane and the seam's handle returns`

(`scripts/run_viewer_browser_tests.mjs`, the push under "the chevron closes,
the handle comes back"). It is red at the same sub-check, run alone and
unloaded, on two trees, 2026-12-10:

- **`integration` at `798cf0bc`**, on a root built from that tree (a
  detached worktree, every builder): 9/10 in 74.9 s.
- **The review merge of `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`**
  (`5491ba8f`, which touches no app code): 9/10 in 75.9 s, and the same in the
  whole tier.

So it is not that handoff's. The suspect is what moved under it:
`the_study_prints_as_one_sheet` (landed 2026-12-10) changed
`apps/viewer/topology_app.js`, `topology.html` and `topology.css`, the page
that holds the chevron (`#flyout-collapse`) and the handle (`#pane-handle`).
No earlier tree was measured.

The check clicks `#flyout-collapse` with a 5 s timeout and **swallows the
failure** (`.catch(() => {})`), then waits for `flyout-open` to go, also
swallowed. So the red says only "the pane is still open or the handle is
hidden", never which. Whoever takes this: run the suite with the two
`.catch`es printing, and look at whether the sheet's new markup covers the
divider or moved the chevron.

The whole browser tier also had two other suites red under load in the same
run (`a feature's form …`, `the right-click menus …`); both passed alone
(14/14, 13/13), so they are not part of this issue.
