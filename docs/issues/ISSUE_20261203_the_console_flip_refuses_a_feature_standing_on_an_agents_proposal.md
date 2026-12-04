---
type: bug
priority: low
status: deferred
area: annotate
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261202_a_high_confidence_proposal_stands_until_jeff_says_otherwise.md
class: second_write_path_unchecked
defer_until: 2027-01-03
resolution: triage 2026-12-04: low deferred by default (30d); class has no program, so a date
---

# The console `flip` refuses a feature standing on an agent's proposal

Since 2026-12-02 a feature nobody has checked can stand on an agent's `high`
proposal, and that proposal is the one entry of the feature's `bindings`
(`feature_identity.standing_proposal`, `VA.standingProposal`). The handoff
routed five write planners through `AA.humanBindings`, so they answer the
proposal (ratify or reject) and never supersede or retract it:
`answerSupersedes`, `buildFeatureSetEvent`, `buildLetGoEvent`,
`planFeatureWrite`'s own standing list and `planEditCommit`. `cmdUnbind` writes
a reject.

`cmdFlip` (`apps/annotate/app.js`, `const binding = t.standing[0];`) was left
out. It passes the standing proposal to `AA.planFeatureWrite` as `target`. The
planner then tries to take it back and throws `only a binding can be taken back`
(`apps/annotate/binding_state.js`, the `verdict !== "bound"` check). The throw
happens while the events are planned, so nothing is written. The verb fails
loudly and does nothing.

Reach: `flip` has had no control on the page since 2026-11-30
(`AA.BODY_VERB_WORDS`' comment in `commands.js`). Only the console command
reaches it, so this is `low`.

Fix shape: flip an unchecked surface the way Unbind does. Write the bound event
on the other end's feature, ratifying the proposal, rather than a retraction of
it. Or refuse with a sentence that names why. Add a fast-tier check that folds
the result, the way
`test_the_annotator_answers_an_unchecked_surface_and_never_supersedes_it` does
for the other planners.

Found by the review of `a_high_confidence_proposal_stands_until_jeff_says_otherwise`.
Its first attempt wrote the shape into the review overlay but filed no issue for
it.
