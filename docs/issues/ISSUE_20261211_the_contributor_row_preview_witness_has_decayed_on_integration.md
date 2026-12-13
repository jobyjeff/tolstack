---
type: bug
priority: med
status: resolved
area: tests/mutation-witness
reporter: agent
class: decayed_witness
found_by: docs/sessions/active/HANDOFF_20261210_a_slice_of_the_model_reads_its_values_from_the_parsed_drawing.md
handoff: docs/sessions/HANDOFF_20261211_the_contributor_row_preview_witness_is_witnessed_again.md
resolution: handoff completed 2026-12-13 -- closed automatically by dispatch when handoff `the_contributor_row_preview_witness_is_witnessed_again` moved to completed/; not independently verified.
---

# The contributor-row Preview witness has decayed on integration

`browser__pointing-at-a-contributor-row-previews-its-edge-s-record__dbc9b669`
is **NOT WITNESSED**: the tier stays green with its declared mutation applied.
The mutation drops `hotHover(hot, el, hotKey("edge", planRow.id));` before
`nameRow` in `apps/viewer/views/topology.js`, and the guard
("pointing at a contributor row previews its edge's record", suite "kinematic
study page (deep link, chart hover, contributors, no projection)") still
passes.

## Evidence

- Review gate of `a_slice_of_the_model_reads_its_values_from_the_parsed_drawing`
  (round 2, review tree `e2728e1d`): `--changed-since integration --budget-min
  10` selected it because the branch has a hunk about 55 lines from the anchor.
  It was NOT WITNESSED in 2m54s.
- **Baseline on integration alone** (`7882cffb`, a `git archive` export):
  `node scripts/run_mutation_witness_tests.mjs --repo <export> --only
  browser__pointing-at-a-contributor-row-previews-its-edge-s-record__dbc9b669`
  was also NOT WITNESSED. So the decay is on integration, not that branch.

## Where to look

The guard hovers the first `tr.tvrow--edge` row's `td.tvcell--name` and waits
for `.detail__preview[data-preview-key]` to equal the row's id. Something other
than the removed `hotHover` call now sets that Preview on hover. Candidates are
another listener on the grid row or the cell, or the map's lead from a
selection or route change. Find that path. Then either re-anchor the mutation
to it (if the row's own hover is still the contract), or tighten the guard so
that it reads the row's hover alone.

No bisect was made: the witness's last WITNESSED run is not on the ledger
this review read.
