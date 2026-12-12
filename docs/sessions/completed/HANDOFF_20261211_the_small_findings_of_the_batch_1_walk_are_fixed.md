---
priority: high
depends_on: [batch_1_is_walked_counted_and_the_next_is_staged]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — the_small_findings_of_the_batch_1_walk_are_fixed: five defects and four confusions the walk found on the page

Source: `docs/sessions/reviews/REVIEW_20261211_batch_1.md`, "Off the list", and
`docs/issues/ISSUE_20261211_small_findings_of_the_batch_1_walk.md` (its table
is the list; its pictures are the evidence). Plan of record:
`docs/PLAN_many_streams.md` ("The loop": every off-list finding that is a
defect goes in the next batch). Baseline: `integration` with batch 1 merged
(`aea1aff6` or later). Scope: `apps/viewer/` and `apps/annotate/`, their tests
and mutation specs, `docs/tolerance_stacks/stack_pitch_link_to_pitch_plate.json`
for one note, `apps/viewer/README.md` where a rule changes. Do NOT touch
`tolerance_stack/`, `scripts/build_*.py`, the topology files or the event
streams; lane A of this batch owns the topology file and lane C the rebuild
rail.

## Why

Jeff's five minutes on the page (2026-12-10) found what green tests had not.
This walk's ten minutes found nine more things: five untrue or broken, four
confusing. They are small, they are on the page he uses, and they are the
kind that make a finished-looking page read as unfinished.

## Deliverables

Rows 1 to 5 of the issue's table are required; rows 6 to 9 carry a suggestion
each, and you take or leave each one with a sentence in the lesson saying
which.

1. **The sheet's loading state (row 1).** Opening `?kinematic=<id>&sheet=1`
   (the "One-page summary" link) shows "No topology projection. It is built
   in the tolerance-stack repository." and two "Connect folder" buttons for
   about two seconds before the sheet draws. The no-projection words belong
   to a fetch that failed; while one is in flight the page shows nothing, or
   a loading state. Check the plain study page and the model page for the
   same two seconds. The "a page never describes itself" rule binds: no
   sentence about loading, a quiet state is enough.
2. **The study header at 1366 × 768 (row 2).** Both stops' verdict lines
   visible on a laptop window: the "+72 deg stop (feather)" cell wraps to
   three lines and pushes the −7 line under the results pane's fold. Decide
   what wraps first (the margin and RSS figures before the stop's name, or
   the chips) and pin it with a browser check at 1366 × 768 that reads both
   verdict lines' boxes inside the pane.
3. **The pitch-link stack's note (row 3).** In `stack_pitch_link_to_pitch_plate.json`,
   element 1's note says 214820-002's drawing is not in the repo and nothing
   can re-read it; the drawing has been in drawing-checker's inbox since
   2026-12-09 (`214820-002 A.1 BUSHING, PLAIN, ALUMINUM BRONZE, .1900 ID X .1875 LONG.pdf`).
   Cite it if its SECTION A-A prints the 4.76 +0.00/−0.13 (then the crop
   resolves and the element may become `traced`: say so and move the stack's
   counts in the lesson), otherwise say the drawing is in hand and the value
   is still a hand reading. Do not restate history in the note
   (`tests/test_topology_prose_for_a_reader.py`'s rule).
4. **A cancelled folder pick (row 4).** `apps/viewer/storage/review_writer.js`
   or the Checklist's sign handler: when `showDirectoryPicker` is aborted,
   the line under Sign reads in everyday words that no folder was granted and
   nothing was written, never the browser's exception text. The same words
   wherever the viewer asks for the folder.
5. **The toolbar's second line (row 5).** At 1900 px with the pane open the
   bar wraps and Groups and View sit alone below. Either the bar fits one line
   at 1900 and at 1700 with the pane's three buttons drawn, or the second row
   is deliberate and aligned. A browser check reads the bar's height.
6. **Suggestions (rows 6 to 9), take or leave:** a part's Preview lists its
   features and its drawing link (a part has no picture by the 12-10 decision,
   it can have words); the selection is written into the URL with
   `replaceState` through `VA.DEEP_LINK_PARAMS`, as the pose already is, so
   Reload and a copied link show what the reader saw; the Unchecked filter
   unfolds the parts it leaves; a right-click on a tree row while the pane
   loads says so instead of opening nothing.

Sites each fix reaches: 1 reaches every page state before its projection is
read (model, study, sheet) and both the served and the folder-granted
postures; 2 reaches the kinematic header on both models and the chain
studies' totals card if it shares the layout; 3 reaches the stack page, its
worksheet and `results.json`'s counts; 4 reaches every folder ask the viewer
makes (the Checklist's and the pane's); 5 reaches the toolbar on every page
with the pane open. Say in the lesson which of these you reached and which you
left.

## Definition of done

- Seen on a page served from a scratch root built from this branch:
  `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops&sheet=1` filmed with
  `node scripts/filmstrip.mjs` from the click to the sheet, no "No topology
  projection" frame; the same study page at 1366 × 768 with both verdict
  lines in the pane; `?stack=pitch_link_to_pitch_plate` element 1 with its
  note and crop as decided; the Checklist's Sign with the picker cancelled
  (the browser harness can refuse the picker) reading the new words; the
  toolbar at 1900 px with the pane open. Screenshots in the lesson's shots
  folder.
- Default pytest tier once; `node apps/viewer/run_tests.cjs` and
  `node apps/annotate/run_tests.cjs`; the browser runner with `--only` for
  each suite added or changed; the witness runner once with `--only` for each
  spec added or changed; one mutation spec per new guard.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_the_small_findings_of_the_batch_1_walk_are_fixed.md`):
  each row's fix or the sentence that leaves it, the stack's counts before and
  after if element 1 moved, and the issue's rows marked done or left (a dated
  addendum on the issue).
