---
type: bug
priority: low
status: deferred
area: viewer/browser-tier (the Checklist suite)
reporter: agent
class: check_waits_on_any_text
found_by: docs/sessions/active/HANDOFF_20261212_the_pane_answers_a_hover_while_it_opens.md
defer_until: 2027-01-13
---

# The cancelled-folder-pick check reads "Signing…" under load

Found by the review of `the_pane_answers_a_hover_while_it_opens`,
2026-12-13. It was red in that review's whole browser tier on tree
`5bd94ff6` and green 20/20 with `--only "the grid is the checklist"` on both
that tree and integration `59d43c76`.

The sub-check is "a cancelled folder pick says no folder was granted and
nothing was written" (`scripts/run_viewer_browser_tests.mjs`). After the
press it waits for `.ck__said` to hold **any** non-empty text, then compares
it with "No folder was granted, so nothing was written.". Since
`a_sign_press_is_one_event_and_says_so_while_it_writes` (2026-12-12), the
press first sets `VA.REVIEW_SIGNING_WORDS` ("Signing…"), and the refusal
lands after the picker's promise rejects. Under the whole tier's load the
wait returns on "Signing…":

    the picker cancelled: "Signing…"

The product is right; the wait is too weak.

**Fix shape.** Wait for text that is not `VA.REVIEW_SIGNING_WORDS`, or for
the button to be enabled again, before reading `.ck__said`. Keep the
asserted words unchanged.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13.
