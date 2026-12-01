---
type: bug
priority: med
status: deferred
area: viewer-browser-tests
reporter: agent
defer_until: 2026-12-15
class: flaky_browser_suite
found_by: dispatch/docs/sessions/lessons/LESSONS_20261201_triage_sweep.md
resolution: triage 2026-12-01: med beyond budget (3/3), deferred 14 days
---

# The 3D pane browser suite still fails one sub-check in about one run in three

Measured in review 2026-11-30 of `a_write_from_the_form_or_the_menu_never_vanishes_without_a_word`,
`--only "3D pane follows"`: on the merged tree 31/32, 32/32, 31/32; on a
`git archive integration` export 27/30, 30/30, 30/30. The failing sub-check
differs each run (feature-row click selecting its node, the row's pencil, the
keyboard Enter, "leaving it takes the light down", the bind-mode pencil), so it
is one class, not one check: a feature-row gesture that is lost in the pane's
first seconds. It is present without the reviewed diff, which fixed the twisty
case only. Check whether the deferred rebuild in `renderNav` also covers the
feature rows, or whether the pane's refold blocks the thread past the press.
