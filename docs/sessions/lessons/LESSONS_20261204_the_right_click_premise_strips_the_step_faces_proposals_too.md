# Lessons — the_right_click_premise_strips_the_step_faces_proposals_too (2026-12-04)

## Cause, confirmed

`premiseLog` cut the upper piston head's step face by `feature_key` only. The
face is addressed two ways: Jeff's accept `0147` by `feature_key`, and agent
proposal `0030` (edge `piston_head_upper_thickness`, end `to`, `confidence: high`)
by `stack_key`, read through to the same feature. The accept was stripped, the
proposal survived, and since 2026-12-02 an unanswered `high` proposal stands as
the feature's binding (`standing_proposal`), so the premise "one suggestion,
nothing bound" was false and the menu was not `edit,accept`.

Fold of the premised log for the step face (new check in the suite):

- before: the `high` proposal stands (`standing` set, one binding) — the row is bound-looking.
- after: `[{"proposals":1,"standing":null,"bindings":0}]`.

## The change

`premiseLog` now also cuts every non-proposal event on that edge end, and serves
the proposal itself at `medium` (a `medium` one does not stand,
`STANDING_CONFIDENCES = ["high"]`). The handoff said both "strip by `stack_key`"
and "re-serve `0030` as medium"; stripping the proposal would leave no
suggestion, so only non-proposal events on the end are cut. Still pure.
Proposal `0029` (the `from` end) is a different feature and is left alone.

The pure check lives in `testContextMenus` (`[real] the menus' premise leaves…`):
it folds a synthetic `high` stack-keyed proposal plus a feature-keyed accept,
after `premiseLog`, with the page's own `ViewerApp.foldIdentityEvents`. There is
no fast-tier home for it: the premise helpers live in the browser runner, which
runs everything on import. Its witness spec demotes nothing (`high` → `never`),
which stands the proposal. Browser pin: 809/782 → 810/783, names digest re-measured.

## Deliverable 3 — the other premise helpers

`premiseFirstBinding` / `premiseMapBinding` / `premiseFeatureForm` filter by one
key field (`stack_key` edge, or `feature_key`) and keep proposals. The same blind
spot would bite only if a `high` proposal sat on those edges. The live log has
none touching `hub_boss_in_tan_link_mount_pilot`, `tan_link_mount_fasteners_to_bore`,
`hub_boss_to_tan_link_mount_fasteners` or the pilot bore's edges (grepped
`confidence: high` among proposals), and both suites pass today. Not changed.
Exposure remains if an agent proposes `high` there.

## Class

`real_suite_gated_on_live_log_state`: a premise built by construction, read
through a fold whose rules moved afterwards. The new check pins the premise
against the fold itself.

## Tiers

- The whole browser tier and the witness `--changed-since` gate are the review's.
  Here: the menus suite three times (13/13 each; 12 + the new check) with
  `--repo C:/workspace/tolstack`, and the one new guard's witness (`--only`).
- Fast viewer tier shows 626/628: the two failures are the node-size-key fixture
  drift owned by the staged `the_viewer_fixtures_carry_the_node_size_keys`.
- The menus suite ran against the main checkout's projections rather than a
  scratch root rebuilt from this tree: the change is runner-only and the runner
  accepted them.
