---
type: chore
priority: med
status: resolved
area: projections/kinematic
class: stale_projection
reporter: agent
found_by: docs/sessions/HANDOFF_20261125_the_pane_opening_browser_suites_are_green_every_run.md
resolution: triage 2026-12-01: fixed already: the 2026-12-01 batch merge rebuilt the main checkout's projections; kinematic_studies.json provenance reads head 4e208b8d, dirty: false
---

# The main checkout's kinematic projection is stamped dirty, so the fast viewer tier's [real] half refuses on every tree

`node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` (2026-11-30, from
the handoff branch at `879d3fd1`) ran 517/518: the one failure is
`[real] the projection this tier reads was built from this tree`, and the
node-fs tier is SKIPPED. The reason it prints:

    kinematic/kinematic_studies.json was built from 2a4e62d07878 by a tree with
    UNCOMMITTED changes (its own stamp says dirty: true)

`data/projections/viewer/kinematic/` in the main checkout is dated 2026-11-25
12:47. `2a4e62d0` is `sync: merge master into integration`. So a session built the
kinematic step while its tree was dirty. The stamp now names no commit, and every
branch's fast `[real]` tier refuses it until someone rebuilds. The main checkout
is clean on `master` at `f6001f0a` today, so a rebuild there clears it.

Not rebuilt by the session that found it. A rebuild rewrites the shared
projections under any other agent's in-flight `[real]` run. The browser tier
does not refuse this stamp and ran green against it (that handoff's lesson).

**Fix:** run `powershell -ExecutionPolicy Bypass -File scripts/rebuild_projections.ps1`
in the main checkout, with nothing else running a `[real]` tier, and check that
every `*.build.log` reads `dirty: false`.
