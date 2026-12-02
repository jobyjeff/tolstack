---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-01 — the_answered_folder_suite_sets_its_own_fetch_order: "the inbox replaces the served log" makes the served fetch come first instead of waiting for it to win

Source: triage sweep 2026-12-01 (batch merge `d4671de1` → `306607a3`), routing
`docs/issues/ISSUE_20261201_the_inbox_replaces_the_served_log_suite_loses_its_premise_race_in_a_whole_tier_run.md`
(med, class `premise_won_from_a_race`). The issue names
`the_real_browser_checks_hold_their_premise_by_construction` as the fix. That
handoff completed on 2026-11-25, before this suite existed (2026-11-30), so
the suite has no owner. Baseline: trunk at or after `4e208b8d`. Scope:
`scripts/run_viewer_browser_tests.mjs` (`testAnsweredFolderReadsTheInbox`,
around line 12154, and any sibling found in deliverable 2), and its witness
specs under `scripts/mutation_witnesses/`. Do NOT touch app code under `apps/`
except to expose a read hook the test needs. Do NOT touch the pane's load or
grant logic (`apps/annotate/storage/fsa.js`, `apps/viewer/storage/fsa.js`):
the behaviour the suite pins has held in every run, and only its premise
fails.

## Deliverables

1. **The premise holds by construction.** The suite's first sub-check,
   `[real] premise: a served page with a saved folder the browser answers
   granted for, the served copy of the log read first`, requires
   `fetched.some((p) => p.endsWith("/feature-identity/log.json"))` to be true
   by the time the inbox event has folded. Nothing in the test makes the
   served fetch happen first. It waits, and under whole-tier load it loses.
   Three sightings on 2026-12-01, each 1/2 in a whole-tier run and 2/2 when
   the same tree ran `--only "a saved folder the browser answers"`. Each time
   the log line read `served log fetched false, inbox event folded true`:
   - review worktree, merged tree `af11e1d5`, ledger row `2026-12-01T07:44:34Z`
     (alone `07:54:12Z`, 2/2);
   - review, merged tree `28518d60`, ledger row `2026-12-01T18:54:15Z`
     (alone `18:55:15Z`, 2/2);
   - triage batch merge, main checkout at `4e208b8d` (tree `f8cfdb47`), ledger
     row `2026-12-01T23:12:42Z`. The same suite alone straight afterwards was
     2/2.

   Suggested direction, so investigate before committing to it: hold back the
   folder's permission answer, or the inbox read, until the served
   `log.json` response has resolved. A `page.route` on the served log that
   records the fetch, or a gate on `queryPermission`, would make the order
   deterministic. The second sub-check ("the folder's own inbox replaces the
   served log") must still be able to fail when the inbox does not replace
   the served copy. Prove that with this suite's witness spec still
   `WITNESSED` (`node scripts/run_mutation_witness_tests.mjs --only <guard>`).
2. **The class, not just the instance.** Grep the runner for other `[real]`
   premises that read a request log (`fetched.some(`, `page.on("request"`) or
   an ordering between two loads, and wait for it rather than setting it up.
   Fix each one found the same way and name it in the lesson. If there are
   none, say so in the lesson.

## Definition of done

- `node scripts/run_viewer_browser_tests.mjs` (whole tier, main checkout, or
  `--repo C:/workspace/tolstack` from the worktree) shows this suite 2/2.
  Also run the suite `--only` five times in a row and get 2/2 each time.
  Record both in the lesson.
- The witness specs for the suite's guards stay `WITNESSED`.
- Default pytest tier and the two fast node tiers are green. The sweep's
  numbers on `306607a3` were 2721 passed / 1 skipped, viewer 622/622 and
  annotate 335/335.
- Advance the issue above to `status: resolved` with a `resolution:` line
  naming the whole-tier run that went 2/2.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_the_answered_folder_suite_sets_its_own_fetch_order.md`):
  the mechanism that fixed the order, why it cannot invert under load, and
  the class grep's result.
