---
type: chore
priority: low
status: deferred
area: apps/annotate
reporter: agent
found_by: docs/sessions/lessons/LESSONS_20261201_the_annotate_browser_check_is_green_and_a_tier_runs_it.md
class: unowned_followup
defer_until: 2027-01-01
resolution: deferred 2026-12-02 (triage) -- low, deferred by default; the class has no un-landed program, so a date
---

# Rows 1 to 3 of the four sweep-mode gaps outlive the issue that holds them

`docs/issues/ISSUE_20261001_four_sweep_mode_gaps_the_handoff_left_and_nobody_owns.md`
names `the_annotate_browser_check_is_green_and_a_tier_runs_it` as its `handoff:`,
and dispatch advances an issue to `resolved` when that handoff completes. That
handoff did **row 4 only** (the browser check now runs as a suite of the whole
browser tier). Rows 1 to 3 stay open and would leave the process with the
issue, so they are carried here.

| # | what | state on 2026-12-01 |
|---|---|---|
| 1 | the `[real]` annotate guards over `data/inbox/linkage-sweeps/` carry no mutation spec, and the README has no sentence on witnessing a data-dependent guard that skips honestly | not examined by this handoff; open |
| 2 | the `gas_spring` is never placed (refused at 42.574 mm) | not examined; related issues exist (`ISSUE_20261029_the_gas_spring_sits_at_another_stroke_and_its_mount_has_no_placement.md`, `ISSUE_20261103_the_gas_spring_mesh_sits_at_another_stroke_from_the_plate.md`), so it probably belongs to them |
| 3 | sweep mode is not reachable from the viewer; no launcher listing runs by mechanism and date | possibly moot: `apps/viewer/viewer.js` (the `sweep` launch, ~line 196) and the pane's run picker (`apps/annotate/app.js`, "run picker") exist now. A triager should confirm against the live viewer before closing |

Done when each row is closed with its reason or merged into the issue that owns
it; row 1 wants its README sentence whichever way it goes.
