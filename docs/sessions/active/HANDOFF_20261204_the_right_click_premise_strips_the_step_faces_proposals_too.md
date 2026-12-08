---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-04 — the_right_click_premise_strips_the_step_faces_proposals_too: the right-click menus suite's premise holds under a standing high proposal

Source: the 2026-12-04 triage sweep, from
`docs/issues/ISSUE_20261203_the_right_click_menus_tree_accept_check_is_red_on_the_live_log_the_premise_keeps_a_high_proposal.md`
(its duplicate, `ISSUE_20261203_the_right_click_menus_trees_accept_writes_nothing_on_integration.md`,
is closed). Baseline: master `93a6ea28`. Scope:
`scripts/run_viewer_browser_tests.mjs` (the premise helpers and
`testContextMenus`), its witness specs if a guarded line moves. Do NOT touch:
`apps/annotate/` and `apps/viewer/` (the app's behaviour is right; the suite's
premise is wrong), `apps/viewer/fixtures.js` / `topology_fixtures.js` (owned
by the staged `the_viewer_fixtures_carry_the_node_size_keys`),
`tolerance_stack/`. Never write to
`C:\workspace\tolstack\data\inbox\feature-identity\`.

## The red

`testContextMenus` has 12 sub-checks; on the served log since 2026-12-03 the
last is red and the other 11 pass:

> `[real] a feature with one suggestion and nothing bound offers Bind the
> suggested faces, which writes exactly the events the form's tick writes …`
> — `accept from the tree []; the form's tick [{"verdict":"bound","ratifies":"proposal-0030-piston_head_upper_thickness-to", …}]`

Red on three trees with Jeff's log at 181+ events, including integration
`3ea8d2ed` alone (`data/scratch/rvd2_base.rightclick.log`), so no handoff's
diff caused it. Every review since has had to explain it.

## Cause (diagnosed in the issue, confirm before fixing)

`premiseLog` strips every event whose **`feature_key`** is the upper piston
head's step face. Proposal `0030` is keyed by **`stack_key`** (edge
`piston_head_upper_thickness`, end `to`) and is `confidence: high`, so it
survives the filter, while Jeff's accept of it (`0147`, keyed by
`feature_key`) is stripped. Since 2026-12-02 an unanswered high proposal
stands as the feature's binding (`standing_proposal`,
`docs/ANNOTATION_SURFACE.md`), so the premise "one suggestion and nothing
bound" no longer holds and the row's menu is no longer `edit,accept`.

## Deliverables

1. **Build the premise from what the fold reads, not from one key field.**
   Decision taken here, reversible: strip the step face's events by
   `stack_key` (the edge and end that address the same feature) as well as by
   `feature_key`, and re-serve proposal `0030` with `confidence: "medium"` so
   it is one suggestion and stands as nothing. The rejected alternative —
   picking another premise feature whose only proposal is not `high` — moves
   the subject to whatever Jeff has not touched yet, which is the shape that
   broke this suite twice (`ISSUE_20261124_the_right_click_menus_browser_suite_skips_once_jeff_binds_the_step_face_the_menu_offers.md`).
   Keep `premiseLog` pure and documented as it is.
2. **A fixture case for the premise itself**, in the fast tier beside
   whatever already exercises `premiseLog` (or a small pure check in the
   runner if none does): a log holding a high proposal keyed by `stack_key`
   and an accept keyed by `feature_key` on the step face, folded after the
   premise, leaves the feature with one suggestion and no standing binding.
   It is the check that turns red the next time the fold's rules move under
   this premise.
3. **Look once at the other premise helpers** (`premiseFirstBinding`,
   `premiseMapBinding`, `premiseFeatureForm`) for the same blind spot (a
   filter by one key field while the fold also reads a high proposal keyed by
   the other). Fix in place only if one is demonstrably red today on the live
   log; otherwise name what you found in the lesson.

## Definition of done

- `node scripts/run_viewer_browser_tests.mjs --only "the right-click menus" --repo <scratch root rebuilt from your tree, Jeff's log copied in>`:
  12/12, three runs; then the whole browser tier once, with its count.
- The fast tiers (`node apps/viewer/run_tests.cjs`, `node apps/annotate/run_tests.cjs`) and the default tier green.
- Resolve the source issue in its frontmatter (dispatch also auto-advances it).
- Lesson (`docs/sessions/lessons/LESSONS_20261204_the_right_click_premise_strips_the_step_faces_proposals_too.md`):
  the confirmed cause (with the fold's output before and after the premise
  change), what deliverable 3 found, and the class this belongs to
  (`real_suite_gated_on_live_log_state`: a premise built by construction,
  read through a fold whose rules moved afterwards).
