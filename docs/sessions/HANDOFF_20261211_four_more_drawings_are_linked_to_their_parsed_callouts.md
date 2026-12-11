---
priority: med
depends_on: [the_last_three_bodies_are_worked_down_the_hit_list]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — four_more_drawings_are_linked_to_their_parsed_callouts: 215735, 215198, 214700-002 and 214699-002's values read from the parsed drawing

Source: `docs/PLAN_many_streams.md` links 3 and 4 and acceptance line A4; the
number to watch is the share of tolerances on a direct link (13 of 107 on
2026-12-11). Staged by `batch_1_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261211_batch_1.md`) from
`ISSUE_20261210_ninety_drawing_cited_values_are_still_hand_readings.md`.
Baseline: `integration` with `the_last_three_bodies_are_worked_down_the_hit_list`
merged (the hit-list slices correct citations; link after them so a link is
made on a checked citation). Scope: `scripts/propose_callout_links.py` runs
only; the link events it writes into `C:\workspace\tolstack\data\inbox\callout-links\`;
the `element_id`/`run_id` fields it writes into
`docs/topologies/topology_vpa_end_stop_v2.json`. Do NOT edit the topology
file by hand, touch `apps/`, `tolerance_stack/`, drawing-checker's files, or
sign any Checklist line.

## Why

The slice (`a_slice_of_the_model_reads_its_values_from_the_parsed_drawing`,
2026-12-10) linked 212966-006's 13 values: 12 on the evidence in 0.1 s, one
after a two-minute look. Its dry run over the other 90 values says 29 would
link on the evidence alone, 51 need a look (mostly the parser naming another
view), 10 have no parsed callout. The four drawings with the most to gain are
215735-A (9 sure, 7 looks), 215198-A (4, 5), 214700-002 (4, 4, 3 with no
candidate) and 214699-002 (4 sure): 21 sure links and 16 looks, about 40 agent
minutes by the slice's measured 2 minutes a look.

## Deliverables

1. **Propose, per drawing**, in this order: 215735, 215198, 214700-002,
   214699-002:
   `C:\workspace\tolstack\venv-win\Scripts\python.exe scripts/propose_callout_links.py --data-root C:\workspace\tolstack\data --topology vpa_end_stop_v2 --drawing <n> --by four_more_drawings_are_linked_to_their_parsed_callouts propose`
   (dry-run first; print the table). A sure proposal stands and the value
   reads from the parse; a proposal below the threshold waits.
2. **Look at every waiting value**: render the sheet round the parsed callout
   (drawing-checker's venv has PyMuPDF; run it with `-I`), compare value, box
   and form with the hand citation's crop, and record `look --saw "<what you
   saw>"` only when the callout is plainly the citation's. A parse that
   disagrees with the hand reading (the dry run found 4) is **not** linked:
   leave it waiting and list it in the lesson with both readings; Jeff has
   not ruled which wins.
3. **The ten with no candidate** stay hand readings; list them per drawing
   with what the parser would need (the frame or dimension unread), and append
   that list to `ISSUE_20261210_what_drawing_checkers_callout_index_lacks_for_linking.md`
   as a dated addendum (it is drawing-checker's work).
4. **Rebuild into a scratch root and read the page**: each linked row's
   sourcing cell reads "linked", its crop is the callout's own box, the study
   headers' "From drawings" pairs; the Checklist line's fingerprint does not
   move on a link (the slice says the read part, not the export runs, is
   fingerprinted: confirm the signed count before and after).
5. **Measure**: links made on the evidence, after a look, left waiting, left
   as hand readings; minutes per look; the share on a direct link for the
   whole model after this (of 107 on 2026-12-11; the base body's four added sizes moved it from 103).

Sites a link reaches: the value's citation in the topology file (the two
fields), the topology and kinematic projections' link states, the grid's
sourcing cell, the Preview's "read from the parsed callout" line and crop,
the headers' counts, and the ninety-values issue (update its counts). A value
whose parse disagrees reaches only the lesson and the issue.

Added by the strategy session of 2026-12-11 (backlog burndown): in
`docs/SOP_TOLERANCE_STACK.md`, the trap that still tells an author that
`element_id` and `run_id` stay null contradicts the SOP's own `element_id`
bullet since 2026-12-10. Correct that trap to the linked procedure in this
handoff (one passage, nothing else in the SOP), since an agent following it
would undo your links.

## Definition of done

- The link log holds one event per proposal and per look, all
  `recorded_by` this handoff's slug; `propose --dry-run` run again proposes
  nothing new for the four drawings.
- Seen on a page served from a scratch root built from this branch:
  `?topology=vpa_end_stop_v2&study=vpa_end_stop_v2_feather_stop_axial_position`
  and `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops` show the new
  "From drawings" counts and at least one 215735 row reading "linked" with its
  callout's crop; screenshots in the lesson's shots folder.
- Default pytest tier once (the `[real]` callout-links check against the main
  checkout's log), the two fast node tiers; no browser suite changes.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_four_more_drawings_are_linked_to_their_parsed_callouts.md`):
  the per-drawing table (sure, looked, waiting, none), each disagreement with
  both readings, minutes per look, and the model's share on a direct link.
