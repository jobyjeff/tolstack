---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
reviewer: agent
date: 2026-12-10
verdict: APPROVE
blockers: 0
---

# Review: the_whole_model_is_read_once_more_against_the_drawings

The deliverable is a review page about model v2
(`docs/sessions/reviews/REVIEW_20261210_the_whole_model_read_fresh.md`), 14 pictures,
ten new issues, three addenda and a lesson. No code, no topology and no event
stream changed. This is a review of that work, not of v2.

## What was verified

- **Scope (DoD 2).** `git diff --name-status integration...handoff/<slug>`: 29
  paths, all under `docs/issues/`, `docs/sessions/reviews/` and
  `docs/sessions/lessons/`. The three `M` paths are the existing issues that got
  addenda. Their diffs contain only `+` lines, so nothing earlier was rewritten.
  The two review files have different names: the deliverable is
  `…_the_whole_model_read_fresh.md`, and this report is `…_<slug>.md`.
- **Page shape (DoD 1).** It opens with the result table. There is one picture
  for each of F1–F14, and the long arithmetic is collapsed. The page closes with
  a "not read" section. The "what was compared" tables cover every part and
  joint.
- **The page's counts, re-derived from `docs/topologies/topology_vpa_end_stop_v2.json`**
  through `load_topology`. There are 40 parts, 112 nodes, 151 edges (109
  structural and 42 gap) and 5 bodies. 25 nodes are shared: 19 seats, 5
  fastener patterns and 1 revolute, which is `hub_blade1_root_bearing_bore`. Of
  the 42 gap edges, 34 have an `edge_body` (pin_in_bore 19, press_fit 9,
  fastener_pattern 3, transition_fit 2, planar 1). The 8 between bodies are
  exactly the four ball joints, the slide, the travel, and the two blade
  bearings. Every number the page and lesson state matches.
- **Findings spot-checked against the sources:**
  - **F1.** In the 217755 runs whose parts list is the gas-spring configuration
    (45 = GR04WB328AT11, 93 = 214699-002), find 94 is 215256-001 "SLIDE RING,
    PROPELLER GAS SPRING". These are 17 of the runs from 07-23 to 08-19. Other
    runs give find 94 as MS124696 or 218066-001, so the page's reading is the
    consistent one. I added an overlay entry for this trap.
  - **F3.** `blade_root_bearing_to_pitch_arm_shoulder` and `…_boss` both cite
    216332 sh4 "⌖ Ø0.08 A B with ⌭ 0.03 on the bearing land (CC)".
    `blade_root_boss_to_outboard_bearing_seat` and `hub_blade_axis_offset` are
    open. Confirmed.
  - **F5.** `pitch_link_length` is workbook B31, ±0.03, `untraced`.
    `pitch_link_race_bores` is 213861-002 106.0 ⌖ Ø0.15 B → ±0.075. 0.075/0.03 =
    2.5. Confirmed.
  - **F6.** The text of note 8 in the 217755 run reads "…PRESS FIT". The F6
    picture shows flag 8 beside find 48 (214936-002). The page marks the 214820
    straight pair as "a judgement", and the issue asks for a ruling on it. That
    is the honest framing.
- **Issue frontmatter.** All ten new issues have `type`, `priority`, `status:
  open`, `area`, `reporter: agent` and `found_by`. Neither `needs: jeff` issue
  is missing its `ask:`. The two `found_by` values that cite the handoff use the
  root-path form the contract shows.
- **Duplicates.** Each new issue's subject was searched on `integration` by its
  edge ids and key words (215256, slide ring, note 8, the edge ids of F7, F9, F11
  and F13, VPA rod). One overlap turned up, under nit 2.
- **Lesson audit.** "Ten new issues, three addenda" matches the diff's 10 `A`
  and 3 `M`. "5 bodies, 40 parts, 112 nodes, 151 edges" matches. One claim is
  wrong (nit 1).

## Tests

The diff touches nothing outside `docs/`, so the overlay's rule applies: the two
fast tiers plus the document checks. These ran in the review worktree after
merging the handoff branch:

| tier | result |
|---|---|
| `node apps/viewer/run_tests.cjs` | 531/531 passed, 1 tier skipped (`[real]`: no projection in a worktree; no projection input changed) |
| `node apps/annotate/run_tests.cjs` | 341/341 passed |
| `pytest -q tests/test_tolerance_stack.py tests/test_provenance.py tests/test_thermal_exception_list.py tests/test_claims_registry.py` | 222 passed |

The tactical lesson records a full default-tier run in its worktree: 2 failed,
3202 passed, 591 s. The two failures were the worktree-only `[real]` wrappers.
That record matches the diff. No browser run or witness run is owed, since no
guard or surface changed.

## Findings

No blockers and no should-fix. Three nits; the first two were fixed inline.

1. **Nit, fixed inline (lesson).** The lesson said of slide ring 94 that
   "nothing in the repo had named it before". In fact
   `docs/sessions/lessons/REVIEW_20261117_the_models_parts_against_the_product_structure.md`
   lists "215256-001 slide ring" as "not in v2" in group P3-214700. That review
   did not read the part as a guide, so the finding's novelty holds. I appended
   a correction blockquote under the claim.
2. **Nit, fixed inline (issue cross-reference).**
   `ISSUE_20261210_v1_still_says_the_pitch_plate_rides_on_the_spindle.md`
   repeats the subject of deferred
   `ISSUE_20261107_one_edge_only_should_claim_the_plate_slide_interface.md`,
   which covers the same edge, `hub_to_pitch_plate_spindle_coaxiality`, and the
   same fix of dropping its slide word. It also reopens item 2 of resolved
   `ISSUE_20261103_linkages_plate_slide_still_joins_the_hub_and_the_plate.md`.
   The new issue's evidence (Jeff's 2026-12-10 statement) is genuine, so I kept
   it. I appended a "Related" paragraph naming both issues and the test that
   depends on the edge (`tests/test_contact_suggestions.py::test_real_the_hub_and_pitch_plate_coaxiality_is_judged_as_axes`),
   so the fix is not mistaken for a note-only change.
3. **Nit, left for triage.** `ISSUE_20261210_the_vpa_bolt_at_the_plate_centre_may_hold_the_plate_sideways.md`
   is `needs: jeff` with "Tell us whether…". The handoff asked for exactly that
   ("`needs: jeff` with one question"). The canonical issue contract, though,
   says an ask whose answer an agent must then act on belongs in the strategy
   backlog. Triage applied that rule to the sibling VPA-facts issue
   (`ISSUE_20261016_two_vpa_part_facts_the_pitch_stacks_wait_on.md`). I did not
   change it, because it follows the handoff. Triage may route it either way.

## Inline edits made by this review

- The lesson: one correction blockquote (nit 1).
- The v1 spindle issue: one "Related" paragraph (nit 2).
- `docs/prompts/REVIEW_AGENT.md`: two Recurring-bugs entries. One covers
  217755's find numbers differing by configuration across runs. The other says
  to grep a model-read issue's edge ids across every status before accepting it
  as new.

## Note for the next reviewer

The F2 and F1 questions (the VPA rod, the 215256 drawing) are Jeff's. F1's issue
is `priority: high` and `audience: strategy`, and it is the one that could move
the open tilt row of the stop chain.
