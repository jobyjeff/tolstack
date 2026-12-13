---
priority: high
depends_on: [a_sign_press_is_one_event_and_says_so_while_it_writes]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — the_page_says_it_in_the_readers_words: the batch 2 walk's page findings, the internal names, the address, and the 1366 window

Source: the batch 2 walk, 2026-12-12 (`docs/sessions/reviews/REVIEW_20261212_batch_2.md`,
off the list; filed as `docs/issues/ISSUE_20261212_small_findings_of_the_batch_2_walk.md`),
with the page rows batch 2 left open: `ISSUE_20261211_small_findings_of_the_batch_1_walk.md`
rows 6 and 7 (a part's Preview; the address never follows the selection),
`ISSUE_20261212_the_review_filter_stays_in_the_address_after_the_reader_leaves_the_models_page.md`,
`ISSUE_20261212_the_grids_three_facts_are_past_the_default_column_at_1900.md`
(its option 2, the recommendation), and
`ISSUE_20261202_design_a_ruled_rows_preview_prints_a_lessons_file_name_and_spec_event_ids.md`
(routed to batch 3 by the 2026-12-11 strategy burndown: "Jeff's copy rule
already decides it, no internal names on a page"). Staged by
`batch_2_is_walked_counted_and_the_next_is_staged`. Baseline: `integration`
with batch 2 and `a_sign_press_is_one_event_and_says_so_while_it_writes`
merged. Scope: `apps/viewer/` (views, `topology_app.js`, `style.css` under
`docs/DESIGN_TYPE_AND_COLOUR.md`'s rules, the fast fixtures and the browser
suites that pin what changes, their witness specs), `apps/viewer/README.md`'s
deep-link table. Do NOT touch `apps/annotate/` (the hover handoff of this
batch owns it), the Sign block's write path (the handoff before this one),
`scripts/build_topology_projection.py` and the gap list (the handoff after
this one, `a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`,
owns `TOPOLOGY_GAP_KINDS`, `value_source` and `gapsPanel`), a topology
file, or `tolerance_stack/`.

## The findings, each with its picture in the review page

| # | Where | What the page does | What it should do |
|---|---|---|---|
| 1 | Model page and stack page, top of the right column | A disclosure "The joint" opens to the words "no joint block" when nothing is selected | Show nothing when there is no joint to show; when a joint is selected, the block it has today (`sv__joint`) |
| 2 | The kinematic header's "incomplete" chip | Its hover reads "… this joint needs selection at assembly, not a clean analytical answer" | No verdict sentence: the sheet prints both figures and calls neither the answer (Jeff, 2026-12-10). The hover says what the chip means (open rows, nominal in, worst case out) and stops |
| 3 | Preview evidence and provenance, everywhere a sign-off or a note is printed | Internal names on the surface: `scripts/bind_list_pictures.mjs`, `at bbox [117.0, 637.2, …]`, `(signed wrong, event 0001)`, handoff slugs and a solver commit under "Where these numbers come from", `RULINGS_20261202_end_stop_values.md row 5` on 18 ruled edges, `NAS1149 is still not in data/inbox/specs/` on the pitch-link stack page | Jeff's copy rule: no file, script, event id, path or slug on a page. Evidence prints document · revision · sheet · view · zone and the reader's words; the rest folds behind one provenance disclosure per card or is dropped. The notes are authored data: fold them or re-word them, and say in the lesson which (the 12-02 issue leaves that choice to you) |
| 4 | Model grid at 1366 × 768 (and 1900) | ELEMENT starts at 1172 in a column that ends at 1366; the 2D, 3D and VERIFIED words need a sideways scroll at both widths | Option 2 of the three-facts issue: narrower identity columns by default (DESCRIPTION 140 → about 90, the full words on hover, per the truncated-text rule), so the three facts fit the default column at 1900 and ELEMENT and 2D fit at 1366; then option 1 only if 1366 still needs it |
| 5 | Kinematic page at 1366 × 768 | The stops table (first cut · from the features · open) sits below the fold; a laptop reader sees the verdict rows and not the open count | The open count stays in view with the verdicts (one line beside them, or the table above the fold) |
| 6 | Kinematic grid | The hub chain's three open rows sit inside a folded sub-stack whose header says "3 open"; at rest the grid shows two "being built" rows under a header that counts five | A sub-stack with open rows opens by default, or the header's open count is a control that opens it |
| 7 | Every selection; the model `<select>`; the count filters | The address follows only the pane view and the sweep pose; `?review=` outlives the filter when a study or the other model is chosen; a reload or a copied link loses the model, study, node or edge the reader was on | Write the selection into the address with `replaceState` through `VA.DEEP_LINK_PARAMS` the way the pose is written, and clear `review` wherever the filter stops applying (`selectTopology`, a study chosen). The README's deep-link table is the contract: every param it lists is both read and written |
| 8 | Tree, a part row clicked | The row lights and the Preview stays "PREVIEW" | A part's Preview in words: its number and name, its drawing link and status, its features (a part has no picture by the 12-10 decision; `VA.elementRecord` needs a part shape) |
| 9 | Page load | Nothing is drawn for about 11 to 12 s on the walk's served root (3 MB topologies, 2 MB kinematic, 0.9 MB checklist, the identity log, the crops index), the shell hidden by design since batch 2 | Measure where the seconds go (fetch, parse, fold, first paint) and take the cheap ones: fetch the reads in parallel, defer what the first paint does not need (the kinematic projection on a model page, the crops index until a crop is shown). Print the before/after in the lesson. If the first paint cannot come under about 3 s on this box, a one-line loading state is allowed (the one exception to "a page never describes itself", since an empty page for ten seconds reads as broken) |

Jeff's design rules bind on every row (the tactical prompt, "Web-UI design
rules", "Visual hierarchy", "Prose budget"); a row fixed with a sentence on
the surface is not fixed.

Sites this reaches: both models' pages, every chain and kinematic study page
(the header, the grid, the Preview), the pitch-link stack page (row 3), the
one-page sheet if it prints any of the words in row 3 (check
`views/sheet.js`), the address bar on every page, and the fast fixtures and
browser suites that pin the words and the deep links. It does not reach the
annotator, the gap list and its words (the next handoff), the Sign block's
writer (the previous handoff), or any projection builder (an authored note
re-worded in a topology file is a correction for the hit list, filed, not
made here).

## Definition of done

- On a page served from a scratch root built from this branch, at 1900 ×
  1150 and 1366 × 768: each row's "should" is seen and shot (nine rows, a
  picture each, in the lesson's folder); `?topology=vpa_end_stop_v2&node=pitch_arm_datum_a`
  reloads to the same selection and so does a study and an edge; the
  review-filter address leaves with the filter; no page prints a path, a
  script name, an event id, a bbox or a slug (a grep of the served pages'
  `innerText` for `scripts/`, `docs/`, `.mjs`, `.py`, `.md`, `event 0`,
  `bbox` and `data/inbox` finds nothing on the model, study, sheet and stack
  pages of both models; print the grep).
- Row 9's before/after timing table.
- `node apps/viewer/run_tests.cjs`, `node apps/annotate/run_tests.cjs`; the
  browser runner `--only` for each suite changed (deep links http, topology
  http, kinematic study page, the one sheet, the grid's handle, a study's
  route and the toolbar); every new guard enrolled and its witness `--only`
  run; default tier once.
- Lesson (`docs/sessions/lessons/LESSONS_20261212_the_page_says_it_in_the_readers_words.md`):
  the nine rows' dispositions (taken, or left with why and an issue), row
  3's choice (fold or re-word) and the list of notes it touched, the timing
  table, and the four issues' addenda (small findings of batch 1 rows 6 and
  7, the review-filter issue, the three-facts issue, the 12-02 design issue
  each marked done or left).
