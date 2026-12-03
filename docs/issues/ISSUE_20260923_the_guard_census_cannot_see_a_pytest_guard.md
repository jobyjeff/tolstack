---
type: chore
priority: med
status: closed
area: guards/mutation-witness
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20260923_mutation_witness_derived_enrollment_and_gating.md
class: guard_cannot_fail
needs: agent
resolution: woke 2026-10-17 -- guard_coverage_set_size_assertions completed; re-triage (reconciliation sweep 2026-10-17); triage 2026-10-21: deferred to 2026-11-04 -- med beyond this sweep's budget of 3; class program landed, so not re-deferrable onto it | woke 2026-11-04 -- date trigger passed; re-triage | re-deferred 2026-11-04 (triage): med beyond this sweep's budget of 3; class has no program or its program already landed, so a date | woke 2026-11-19 -- date trigger passed; re-triage | re-deferred 2026-11-19 (triage): med beyond budget of 3 (defect re-checked live on a0c7cc58) | burndown #7 2026-12-02 (strategy): Closed without action after four re-deferrals in 71 days. Enumerating about a thousand pytest guards so each can be made to need a witness is a gate with no dated wrong outcome behind it (Jeff's 2026-10-27 rule), and the witness tier already runs only what a change could reach (2026-10-26). Re-file with the outcome if an unenrolled Python guard ever lets a wrong number through.
---

# The guard census covers the three JS check sources and not pytest, so a Python guard can still arrive unenrolled in silence

> **Burndown #7, 2026-12-02 (strategy).** Closed without action after four re-deferrals in 71 days. Enumerating about a thousand pytest guards so each can be made to need a witness is a gate with no dated wrong outcome behind it (Jeff's 2026-10-27 rule), and the witness tier already runs only what a change could reach (2026-10-26). Re-file with the outcome if an unenrolled Python guard ever lets a wrong number through.

`scripts/guard_enumeration.mjs` (2026-09-23) makes "this guard has no mutation
witness" a computed fact for three of the four tiers: it reads the guard
declarations out of `apps/viewer/tests.js`, `apps/annotate/run_tests.cjs` and
`scripts/run_viewer_browser_tests.mjs`, pins the count per source
(`DECLARED_GUARDS`), and reddens `pytest -q` when a guard arrives without a
spec.

**`python` is not in that map, and the omission is deliberate rather than an
oversight** — the module says so where the row would be. Two reasons, and only
the first is cheap to fix:

1. **There is no single file a python guard's name is written in.** Every other
   tier has one check source; for pytest, the entry's own `suite` *is* the file.
   An enumeration would have to walk `tests/` — which is well defined, and would
   be ~1,000 more guards.
2. **Whether a given python guard could ever be witnessed is not cheaply
   decidable.** A `python` spec may only name a suite the shadow tree can run —
   one that reads nothing outside `SHADOWED` (`tests/`, `tolerance_stack/`, and
   the three named `docs/` subdirectories). A test file that reads `data/` or the
   rest of `docs/` comes back `TIER_ALREADY_RED`, and finding that out means
   running it. So a naive census would pin a large number of guards as
   "unenrolled" when many of them are *unenrollable*, and the pin would stop
   meaning anything.

## Why it matters

The census is the whole of the new gate: *a guard you add is enrolled in the
same change*. For a Python guard that rule is still only a sentence in
`CLAUDE.md` with nothing behind it — the same posture every JS guard had until
2026-09-23, which six enrollment handoffs in eight days failed to move
(`docs/strategy/BRIEF_20260915_mutation_witness_enrollment.md`). This repo writes
a lot of Python guards.

## What the answers look like, and why this is `audience: strategy`

They are not equivalent and the choice is a design one:

- **Census `tests/` wholesale** and accept that the pin is mostly
  unenrollable guards. Cheapest to build, and it does make a new Python test
  red until somebody acknowledges it — but "acknowledged" would become the
  normal outcome, which is how a pin stops being read.
- **Census only the test files that are already shadow-runnable** — the ones a
  `python` spec names today, plus any file a one-off sweep proves clean. A
  smaller, honest population, at the cost of a second hand-kept list (the thing
  the 09-23 rework existed to remove).
- **Make shadow-runnability declarable** — a marker in the test module itself,
  paired against an actual run in the tier. Then the population derives, like
  the JS one does, and the residue is the marker.

## Repro

```
node scripts/guard_enumeration.mjs
```

Three rows. There is no fourth, and nothing anywhere counts a Python guard that
arrived without a witness.
