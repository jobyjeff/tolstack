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

## Addendum 2026-12-01 — four more sightings, on both trees (review round 2 of the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them)

- Whole tier on the review merge (tree `37ad73f6`, `350b66f8`): 11/12, the refused-Unbind sub-check.
- `--only "the right-click menus"` on a `git archive` export of `integration` `62c19b3a`: 10/12, the refused-Unbind sub-check **and** "a feature with one suggestion and nothing bound offers Bind the suggested faces …". Then 12/12 on a second run.
- `--only` on the merge: 11/12, the Bind-the-suggested-faces sub-check alone. Then 12/12 on a second run.

So it is no longer "flaked once": two sub-checks fail, apparently at random, on a tree without the change under review. Neither run's console line said which condition failed.

## Addendum 2026-12-11 — the early page error again (review of an_accepted_twin_stays_on_the_design_mesh)

Whole tier on the review merge (tree `138f1526`): 1/1, the suite dying on `page.evaluate:
TypeError: Cannot read properties of null (reading 'getBoundingClientRect')` before its first
sub-check. `--only "the right-click menus"` on the same tree and scratch root straight after: 13/13.
This is the third review in two days with that signature (the two 2026-12-10 reviews,
`a_suggestion_opens_on_its_own_view` and `a_feature_shows_its_own_citation_or_none`, saw it too),
and it is not the refused-Unbind sub-check this issue was filed for: the suite reads an element's
box before the element exists, only when it runs after the rest of the tier.
