---
type: bug
priority: low
status: deferred
area: tests/browser
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read.md
defer_until: 2026-12-31
class: flaky_browser_suite
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# The right-click menus' "refused Unbind" check flaked once

`scripts/run_viewer_browser_tests.mjs`, suite `the right-click menus (…)`, sub-check
"[real] an Unbind from the row that the pane refuses is not silent: …"
(about line 11602). On tree `ff3a2d97` (2026-11-30, review of
`the_mount_is_215175_001_and_a_drawing_read_under_its_base_number_is_read`),
`--only "the right-click menus" --repo C:/workspace/tolstack` was **10/11**
once, then **11/11** on an immediate rerun of the same tree, printing
`said "not written — the log refused the write"; form open true`. The
failing run's console line was filtered out, so which condition failed is
unknown. The check waits up to 60 s for `#navform .navform__failed` and
then reads the pending marks with no wait, so a mark that lands after the
text is the likeliest cause. The suite's console line should print
`unbindMarked`/`okMarked`/the write count, so the next red says which one.
