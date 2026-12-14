---
priority: med
depends_on: [a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement: a hit-list signature covers everything the line certifies

Source: `docs/issues/ISSUE_20261211_a_per_length_rate_is_outside_the_sign_off_fingerprint.md`
(a bug: a `per_length` rate, a node's `fit_role` and an edge's `open`
statement are outside the snapshot a sign-off pins, so changing any of them
un-signs nothing; eight spans, six `fit_role` nodes of which four signed, and
one `open` statement on a signed edge, all on v2 today); the question-set
half is `docs/issues/ISSUE_20261211_the_hit_list_questions_miss_the_same_four_cases_two_bodies_running.md`,
whose cases 1 and 2 of its 2026-12-12 addendum are derived checks this
handoff can make (a zone-less citation, a note that says a source is missing
when it is in the inbox). Staged by
`batch_2_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261212_batch_2.md`). Baseline: `integration`
with batch 2, `the_page_says_it_in_the_readers_words` and
`a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`
merged (every v2 line signed, 5 with Jeff; v1 may be mid-signing in lane A,
which writes events, not code). Scope: `tolerance_stack/model_review.py`
(the snapshot, `fingerprint`, `REVIEW_SNAPSHOT_FIELDS`' source constant),
`scripts/review_model.py`, `scripts/build_model_review_projection.py`, the
regenerated `apps/viewer/vocab.gen.js`, the words for the new fields in
`apps/viewer/views/checklist.js` (`VA.REVIEW_SNAPSHOT_FIELDS` table, the
"Changed" line), their tests and witness specs, the SOP's hit-list
paragraph, and the re-signing of the lines the new fields un-sign (events
through `scripts/review_model.py` into
`C:\workspace\tolstack\data\inbox\model-review\`). Do NOT touch a topology
file, `zone_rules.py` or `body_propagation.py`, the grid's layout or the
Preview beyond the "Changed" words, or any binding event.

## Why

A sign-off pins a line's snapshot (`value`, `citation`, `binding`, `ends`)
and a later change to the line un-signs it. For
`edge:pitch_link_bolt_shank_straight_to_race` the snapshot written on
2026-12-11 is `{"value": null, "citation": null, "binding": null, "ends":
{...}}`: the rate (NAS6403's .0040 TIR per inch), its reading, its library
pointer and its citation are absent, so someone could edit the rate and the
Checklist would keep the line `corrected`. The two value questions can only
be answered `does_not_apply` on these lines, so the signature says nothing
about the rate it was meant to certify. The same for a node's `fit_role`
(it decides which end of a fit is the pin, so whether the fit has a zone at
all) and an edge's `open` statement (what the edge waits on). Batch 2
signed all 261 v2 lines with these facts in hand but outside the pin.

## Deliverables

1. **The snapshot carries what the line certifies.** For an edge: its
   `per_length` block (characteristic, rate, reading, library pointer, the
   citation's document and cell) and its `open` statement; for a node: its
   `fit_role`. Each is a new entry of the snapshot-fields constant that
   `REVIEW_SNAPSHOT_FIELDS` is generated from, with reader-facing words for
   the "Changed" line (`checklist.js` reads the generated table and throws
   on a missing key). The fingerprint covers them. A line with none of them
   keeps its fingerprint unchanged, so no signed line un-signs for nothing:
   prove it by counting signed lines before and after the builder runs on
   the main checkout's log (expect exactly the lines that carry one of the
   three to read `changed`, and list them).
2. **The value and citation questions apply to a rate.** `value_is_the_callout`
   and `crop_shows_the_callout` are asked of a `per_length` edge against its
   rate and its library citation's crop, no longer `does_not_apply` by
   construction. The question words in `scripts/review_model.py show` and
   the Preview's Sign block say what is being asked of a rate.
3. **Two derived checks on the line**, from the question-set issue's
   addendum: a citation whose crop is `located_by: sheet_full` (no zone)
   shows that fact on the line and in `show`, so `crop_shows_the_callout`
   cannot pass unnoticed on a whole-sheet crop; and a note containing "not
   in data/inbox" or "in neither inbox" whose named document IS in
   drawing-checker's or this repo's inbox is flagged on the line (a one-line
   "the sheet is in hand" mark). Both are facts beside the questions, not
   new questions; the question set itself is the strategy issue's and is not
   changed here.
4. **Re-sign what the new pin un-signs.** The lines that read `changed`
   after item 1 (the eight spans, the four signed `fit_role` nodes,
   `hub_boss_to_tan_link_mount_fasteners`) were read against their sources by
   batch 2 with these facts in hand; re-read each rate, role and statement
   against its source (the spec-library event or the sheet) and sign them
   again with `--actor agent:<this slug>`, answering the now-applicable
   questions. A rate the source does not support is signed `wrong` with the
   reason, not re-signed `checked`. Jeff's five `needs_jeff` lines stay his.
5. **The test** the issue asks for: edit a signed span's rate in a fixture
   and assert the line reads `not_checked`; the same for a `fit_role` and an
   `open` statement; and the converse, a line with none of them keeps its
   fingerprint across the change.

Sites this reaches: the Checklist builder's lines and counts (both models),
the grid's verified cell ("changed" and its hover), the Preview's Sign block
and "Changed" line, `review_model.py list/show/sign`, the generated
vocabulary, the SOP's hit-list paragraph, and the served sign-off log (new
events). It does not reach the kinematic header's signed count beyond what
the builder recounts, the annotator, or any topology value.

## Definition of done

- On a page served from a scratch root built from this branch, after the
  builder runs over the main checkout's log plus your re-signing events:
  `?topology=vpa_end_stop_v2` counts 261 lines, 261 signed (5 need Jeff), and
  `?topology=vpa_end_stop_v2&edge=pitch_link_bolt_shank_straight_to_race`
  opens a Preview whose Sign block shows the rate's two questions answered;
  a line with a whole-sheet crop shows the mark. Shots in the lesson's
  folder. Before your events, the same page shows exactly the `changed` lines
  of item 1 (shot and list).
- Default tier once (`tests/test_js_vocabulary_is_generated.py` red until
  regenerated; the model-review `[real]` pins re-pointed at the scratch
  root); both fast node tiers; `node scripts/run_viewer_browser_tests.mjs --only "the grid is the checklist"`
  and `--only "the model's Checklist"`; every new guard's witness spec and
  the witness runner `--only` for each.
- `C:\workspace\tolstack\data\inbox\model-review\` gains only this handoff's
  events; print the file count and the served log's signed count before and
  after. The binding log is untouched (print its digest before and after).
- Lesson (`docs/sessions/lessons/LESSONS_20261212_the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement.md`):
  the lines that un-signed and how each was re-read, any rate signed
  `wrong`, and the two derived checks' hit counts on both models.
