---
priority: high
depends_on: [batch_1_is_walked_counted_and_the_next_is_staged]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — the_fresh_reads_sure_findings_are_entered_in_the_model: six findings of the whole-model read become edits to v2 and v1

Source: `docs/sessions/reviews/REVIEW_20261210_the_whole_model_read_fresh.md`
(the fresh read of 2026-12-10), staged by `batch_1_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261211_batch_1.md`). Plan of record:
`docs/PLAN_many_streams.md`, decision 3. Baseline: `integration` with batch 1
merged (`aea1aff6` or later). Scope: `docs/topologies/topology_vpa_end_stop_v2.json`,
`docs/topologies/topology_vpa_pitch_linkage.json` (one edge), the tests that pin
the facts you move. Do NOT touch `apps/`, `tolerance_stack/`, `scripts/`, the
event streams under `data/inbox/`, or `docs/PLAN_many_streams.md`. The hit-list
slices (`the_pitch_plate_is_worked_down_the_hit_list` and the one after it) are
chained after you and sign the lines you change; do not sign any line.

## Why

Fourteen findings of the fresh read are issues. Six of them are sure, each a
one-line fix the issue already states, and none has an owner. Entering them
before the next hit-list slices means a checker signs the corrected line once
instead of signing the wrong one and un-signing it later.

## Deliverables

1. **F5 — the pitch link's length is stated once, traced.**
   `ISSUE_20261123_the_v2_blade_pitch_study_leaves_out_edges_that_need_a_ruling_before_they_carry_values.md`,
   addendum of 2026-12-10. `pitch_link_length` carries the 260825 workbook's
   untraced ±0.03; `pitch_link_race_bores` carries 213861-002's traced ±0.075
   (basic 106.0, ⌖ Ø 0.15 B). Make `pitch_link_length` cite 213861-002 with
   the traced band, or make it a `dimension_ref` to `pitch_link_race_bores`
   (suggestion: the ref, so one edge owns the number). The tangential link's
   pair (`tan_link_length` / `tan_link_race_bores`) already agree; make them
   one statement the same way. Re-measure the end-stop study's −7 and +72
   totals before and after and record the change in the lesson: the composed
   study's `pitch_link_length` row will move.
2. **F6 — note 8's press fits.** `ISSUE_20261210_note_8_makes_three_v2_bushings_press_fits.md`.
   `tan_link_mount_countersunk_bushing_fit` becomes `press_fit` (217755 A.1
   flag 8 on find 48, sheet 5 DETAIL F), its note stops saying there is no
   press-fit note and cites find 48, not 47. The two 214820 straight bushings'
   `transition_fit` edges keep their kind (their limits are a transition) and
   their notes say note 8 calls them press fits and that
   `214820-002 A.1 ... .1900 ID X .1875 LONG.pdf` is in the drawings inbox.
   Record in the lesson which study rows change kind and whether any figure
   moves.
3. **F7 — the piston body is rooted on its own datums.**
   `ISSUE_20261210_the_piston_bodys_re_root_on_its_own_datums_has_no_owner.md`.
   214700-002 dimensions from A (the flange face) and B (the Ø 47.574 outer
   cylinder). Re-root `piston_body_id_datum_to_od`, `_to_flange`,
   `_to_fasteners` and `_to_head_boss` on B and A as option 1 of
   `ISSUE_20261201_v2s_open_edges_start_at_a_feature_the_drawing_does_not_datum.md`
   chose. Every edge keeps a citation to the sheet's callout that places it.
4. **F9 — the boss's position is a position.**
   `ISSUE_20261210_213668s_boss_position_is_read_as_squareness_to_the_seat.md`.
   Give `gas_spring_mount_locating_boss` an edge to the guide axis
   (`gas_spring_mount_bushing_bore`, datum B) carrying 213668-002 sheet 2
   DETAIL B's ⌖ Ø 0.2 A B (±0.1 on the axis). `gas_spring_mount_boss_to_seat`
   keeps only what the sheet gives it.
5. **F13 — v1's spindle edge.** `ISSUE_20261210_v1_still_says_the_pitch_plate_rides_on_the_spindle.md`.
   In `topology_vpa_pitch_linkage.json`, re-note `hub_to_pitch_plate_spindle_coaxiality`
   as no joint (Jeff, 2026-12-10: "The spindle doesn't interact with the gas
   spring/pitch plate") rather than retire it: feature-identity events 0003 and
   0005 stand on it and ids are join keys. v1 is otherwise frozen; touch nothing
   else in it.
6. **F14 — twelve notes and citations.**
   `ISSUE_20261210_small_findings_of_the_fresh_model_read.md`'s table, all twelve
   rows, exactly as the "what the sheet says" column reads. Row 7
   (`gas_spring_mount_datum_a_to_end_stop`) is one of the ten v2 edges that
   must equal v1's field for field (`test_real_the_ten_copied_edges_carry_v1s_dimension_exactly`);
   fix it in both files in the same change.
7. **Close the issues you empty.** Each issue above whose every row is entered
   moves to `status: resolved` with a dated line naming this handoff; an issue
   you enter only in part gets a dated addendum saying which rows remain.

Not yours (strategy, filed): F1 the slide ring as a third guide, F2 the VPA
bolt, F3 the root bearing bore's third spelling, F4 the blade's axial place,
F10 the bearing's play inside ground, F11 one station for two tabs. Do not
model them.

Sites each fact reaches: a value or kind you change reaches the v2 topology
projection, the composed study's row for that edge, the one-page sheet, the
Checklist line's fingerprint (the line un-signs itself; that is the design) and
the grid of every study the edge is on. A note reaches the Preview's text
alone. Say in the lesson which lines un-signed (the builder prints
`<n> signed` before and after).

## Definition of done

- `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q` green in the
  main checkout's terms (the worktree's two JS-suite reds are the documented
  ones), with the pins that named the old facts moved to the new ones.
- Projections rebuilt from this branch into a scratch root
  (`--data-root C:/workspace/tolstack/data/scratch/<slug>`), and seen on a page
  served from it: `?topology=vpa_end_stop_v2&edge=pitch_link_length` shows the
  traced band and its 213861-002 crop; `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops`
  shows the new totals; `?topology=vpa_end_stop_v2&edge=tan_link_mount_countersunk_bushing_fit`
  reads press fit. Screenshots of those three in the lesson's shots folder.
- The two fast node tiers; no browser suite changes, so none to run; the
  witness runner only if a guard's anchor moved.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_the_fresh_reads_sure_findings_are_entered_in_the_model.md`):
  the −7 and +72 totals before and after, each row whose figure or kind moved,
  the number of Checklist lines un-signed, and which issues closed.
