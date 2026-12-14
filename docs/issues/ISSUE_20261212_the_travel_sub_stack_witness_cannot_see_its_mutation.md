---
type: bug
priority: low
status: deferred
area: tests/mutation-witness
reporter: agent
class: decayed_witness
found_by: docs/sessions/active/HANDOFF_20261211_the_contributor_row_preview_witness_is_witnessed_again.md
defer_until: 2027-01-13
---

# The travel sub-stack witness (#2) cannot see its mutation

Sibling check of `the_contributor_row_preview_witness_is_witnessed_again`:
`browser__real-the-travel-is-one-folded-sub-stack-that-opens-onto__5535fdc9#2`
reports `NOT WITNESSED (the witness cannot see the difference)` (1m29s, `--only`,
`--repo C:/workspace/tolstack`, from a worktree at the branch tip). Not bisected;
unknown whether it predates the branch. Five other entries of the suite
"kinematic study page (deep link, chart hover, contributors, no projection)"
were left unreached by the 30-min cap and are unchecked:
`real-toggling-unused-leaves-the-results-pane-s-dom-ident__42842da7`,
`real-with-no-kinematic-projection-the-nav-has-no-kinemat__1e5770ad`,
`the-kinematic-page-draws-the-model-in-the-dag-s-region-a__37b4af83`,
`the-nav-s-kinematic-row-brings-the-page-back-after-a-top__3f89b311`,
`the-tour-opens-a-kinematic-study-from-its-deep-link-one__f7583e73`.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13.
