---
priority: med
depends_on: [the_page_says_it_in_the_readers_words]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived: an open dimension of a named part is a gap a reader finds, and only a study's residual says "derived"

Source: `docs/issues/ISSUE_20260930_a_valueless_structural_edge_is_invisible_to_the_gap_list.md`
(routed to batch 3 by the 2026-12-11 strategy burndown: "v2's open
structural edges read DERIVED, the quantity a study computes, beside their
own Open note, and the gap list skips them"; four sightings, 09-30, 10-26,
11-20, 11-23). Staged by `batch_2_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261212_batch_2.md`). Baseline: `integration`
with batch 2 and `the_page_says_it_in_the_readers_words` merged. Scope:
`scripts/build_topology_projection.py` (`TOPOLOGY_GAP_KINDS`,
`topology_gaps()`, `value_source`), `scripts/js_vocabulary.py` and the
regenerated `apps/viewer/vocab.gen.js`, `apps/viewer/views/topology.js`
(`gapsPanel`, the Preview's value-source chip, the row badges), their fast
and browser tests and witness specs, the SOP's one sentence on `derived`.
Do NOT touch `apps/annotate/`, a topology file, `tolerance_stack/`, the grid's
hit-list columns and Sign block (`views/checklist.js`), or the URL writers
(the page handoff before this one in the lane owns those).

## Why

`topology_gaps()` skips any edge whose `dimension` is `None`, with a comment
that is right for a `gap`-kind edge (the residual a study computes) and
wrong for a `structural` edge with no value, which is a dimension of a named
part nobody has a number for. `value_source` returns `derived` for every
edge with no dimension, so the Preview's chip reads "DERIVED, the quantity a
study computes" on an edge whose own note two lines below says "Open ... no
band is cited" (`pitch_link_lower_outer_race_od_to_centre`, `pitch_arm_radius`,
`pitch_plate_attach_height`, `tan_link_mount_height`, seen on the walks). On
v2 the panel under the grid used to say "Nothing is recorded as missing for
this assembly" while the grid wore 75 drawing-status chips on open
dimensions; batch 2 took the 19 "being built" rows into the kinematic
header's count, but the model page's gap list is still the surface a reader
goes to for "what is missing here", and it still skips every open structural
edge. Re-measure on the merged tree first: how many v2 and v1 edges have no
dimension, by kind, and how many of them are `open` statements (the
2026-12-04 and later handoffs added `open` to many).

## Deliverables

1. **A gap kind for an open structural edge.** One new word in
   `TOPOLOGY_GAP_KINDS` (the issue suggests `no_value_recorded`; pick the
   word that reads beside `no_tolerance_recorded` and `unverified_value`),
   reported for a `structural` edge with no dimension and never for a
   `gap`-kind one. An edge with an `open` statement reports it with the
   statement's words as its line (what it waits on: a drawing, a ruling, a
   measurement), so the list says the same thing the kinematic header's
   "a drawing / being built / your tick" count says, through the same
   vocabulary where one exists (do not write a second one). The word is a
   module-level constant; `scripts/js_vocabulary.py` already registers
   `GAP_KINDS` from it, so regenerate `vocab.gen.js` and add the reader-facing
   words in the viewer's table (the page throws at load on a missing key,
   which is the point). Decide, and say in the lesson, whether it sorts above
   `unverified_value` (the issue's design question): the recommendation is
   above, since a missing number is a stronger gap than a number with nothing
   behind it.
2. **`derived` means a study's residual, and nothing else.** `value_source`
   returns `derived` only for a `gap`-kind edge; a valueless structural edge
   gets its own word (`open`, or the one item 1 chose), and the Preview's chip
   and the grid's row badge read that word with a one-line gloss in everyday
   words. Where an edge's `open` statement names what it waits on, the chip
   says that. `VA.needsAnnotation` keeps counting it.
3. **The gap list on both models' pages** lists these edges under their own
   heading, each line linking to its edge (the existing list's shape), with
   the count in the heading. The "Nothing is recorded as missing" sentence
   (a negation on the surface, which the prose budget rules out on its own)
   is gone for good: an empty list shows nothing.
4. **The study pages are unchanged in meaning**: a kinematic study's header
   already counts its open rows; this handoff does not add a second count
   there. Check that no study page now prints the same edge twice (once as an
   open row, once as a gap) and say so.

Sites this reaches: both models' pages (the gap list, every valueless edge's
Preview chip and row badge), the kinematic and chain study pages' Previews
for the same edges, the one-page sheet if it prints `value_source` words
(check `views/sheet.js`), the SOP's sentence on `derived`, and the
`GAP_KINDS` vocabulary in both apps' generated file. It does not reach the
annotator (the pane reads no gap list), the hit list's columns, or the
builders of any other projection.

## Definition of done

- On a page served from a scratch root built from this branch:
  `?topology=vpa_end_stop_v2` shows the gap list with the open structural
  edges under their heading and the count; `?topology=vpa_end_stop_v2&edge=pitch_link_lower_outer_race_od_to_centre`
  opens a Preview whose chip no longer says "derived" and whose words agree
  with the note under it; `?topology=vpa_pitch_linkage` lists its valueless
  edges (28 on 2026-09-30; re-count). Shots of each in the lesson's folder.
- The fast tier's fixture and the browser suite that reads the gap list
  (`scripts/run_viewer_browser_tests.mjs`, "topology http" or the suite that
  pins `gapsPanel`) pin: a `gap`-kind edge with no value is NOT on the list;
  a structural one IS; the chip words. Every new guard has its witness spec;
  the witness runner `--only` for each; `node apps/viewer/run_tests.cjs`
  and `node apps/annotate/run_tests.cjs` green; default tier once
  (`tests/test_js_vocabulary_is_generated.py` is red until you regenerate).
- Lesson (`docs/sessions/lessons/LESSONS_20261212_a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived.md`):
  the counts by model and kind before and after, the word chosen and where
  it sorts, and the sheet's answer (item 4).
