---
type: bug
priority: med
status: resolved
area: tests/browser (Checklist suite)
reporter: agent
class: real_suite_gated_on_live_log_state
found_by: docs/sessions/active/HANDOFF_20261210_the_first_body_is_worked_down_the_hit_list.md
---

# The Checklist browser suite needs an unsigned feature, and the plan signs them all

`scripts/run_viewer_browser_tests.mjs`, `testTheChecklist`: the page sign-off
check used to sign the fixed line `feature:hub_spindle_bore_axis`. The base
body's hit-list session (2026-12-10) signed that line for real. The suite then
went red, because the page's event superseded one its fake folder did not hold.

The fix in that handoff picks a different line. It takes the first feature that
has four questions and that the served log does not name:

```
const boss = (list.lines.find((l) => l.kind === "feature" && !signedLines.has(l.id) &&
  l.questions.length === 4) || {}).id;
```

The plan of record (`docs/PLAN_many_streams.md`, decision 2) is to sign every
line. After 2026-12-10, v2 still has 169 lines unsigned, so the suite
has candidates today. Once the last such feature is signed, `boss` is
`undefined`. The page then clicks `tr.ck__row[data-review-line="undefined"]`
and times out after 10 s. The failure names a selector, not the reason.
The suite fails because the work succeeded.

**The fix:** serve the page a filtered copy of the log for this check (the
existing advice for this class, `docs/prompts/REVIEW_AGENT.md`, "A `[real]`
suite gated on live log state…"). Or give the fake folder the event the page
supersedes, so a signed line can be re-signed. At the least, push a named
failure when no candidate is found, not a selector timeout.

Same class as
`ISSUE_20261118_the_opposite_pattern_browser_suite_skips_once_jeff_binds_the_tan_link_mounts_side.md`
and `ISSUE_20261122_two_annotate_browser_suites_assume_live_features_are_still_unbound.md`.
This time an agent's sign-offs flipped the suite's premise, not Jeff's click.

## 2026-12-11 — not fixed by the pitch plate's session; set back to open

This issue was triaged into `the_pitch_plate_is_worked_down_the_hit_list`, but
that handoff fences `scripts/` out and runs the suite only if its fixture is
touched, and it was not. That session signed the pitch plate's 100 lines.
After it, v2 still has 30 unsigned features with four questions (blade 45,
pitch link 11 and tangential link 11 lines unsigned in all), so `boss` still
finds a candidate. The `handoff:` back-link is removed and the status is
`open` again, so that handoff's Complete does not mark this resolved. The
blade's session is the one most likely to take the count near zero.

## 2026-12-12 — fixed by `the_last_three_bodies_are_worked_down_the_hit_list`

That session signed the last 71 lines of v2, so no four-question feature was left
unsigned and `boss` would have been `undefined`. `testTheChecklist` now takes an
unsigned feature if there is one. Otherwise it takes the first four-question
feature other than the pilot bore, and serves that page a copy of the log
without that line's events (`page.route` on `**/model-review/log.json`). This is
the fix recommended above. Run against a scratch root where all 261 lines are
signed, `--only "the model's Checklist"` gave 16/16. The page signed
`feature:hub_spindle_bore_axis` from the filtered copy.
