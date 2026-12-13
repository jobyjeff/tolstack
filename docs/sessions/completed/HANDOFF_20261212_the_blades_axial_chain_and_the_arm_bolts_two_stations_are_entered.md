---
priority: med
depends_on: [batch_2_is_walked_counted_and_the_next_is_staged]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered: the fresh read's F4 and F11 go into v2

Source: the 2026-12-10 fresh read of the whole model
(`docs/sessions/reviews/REVIEW_20261210_the_whole_model_read_fresh.md`),
findings F4 and F11, each with a "fix in one line" in its issue:
`docs/issues/ISSUE_20261210_the_blades_axial_place_through_its_inboard_bearing_has_no_route.md`
and `docs/issues/ISSUE_20261210_the_pitch_arm_bolt_has_one_station_for_two_tabs.md`.
Both were left by batch 2 (the blade root handoff fenced F4 to "if it falls
out", and it did not; the last-three-bodies handoff signed F11's line
`needs_jeff`). Staged by `batch_2_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261212_batch_2.md`). Baseline:
`integration` with batch 2 merged (v2 at 261 hit-list lines, all signed; 5
open rows). Scope: `docs/topologies/topology_vpa_end_stop_v2.json`, the test
pins that count its nodes and edges, sign-off events through
`scripts/review_model.py` into `C:\workspace\tolstack\data\inbox\model-review\`
for the lines you add or change, `docs/DAG_TOPOLOGY.md` only where it lists
v2's joints. Do NOT touch `apps/`, `tolerance_stack/` (a route that needs a
new propagation rule is filed, not built here; the next handoff in this
lane, `two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap`,
owns `zone_rules.py` and `body_propagation.py`), v1's topology, or any
binding event.

## Why

F4: the inboard bearing is an angular-contact ball bearing that also sets
the blade's axial place (214373-003 sheet 2 note 6: the 212475-003 outer
race is seated on the hub's shoulder within 50 µm; 216231 B.1 sheet 3
SECTION C-C and its parts list find 3: 21 balls WB13/32SN2-1G5, 13/32 in,
10.319 mm, slot loaded, carrying the blade's axial load onto the integral
raceway of the 211395-007 inboard fitting). v2 has
`blade_root_inboard_race_on_outer_raceway` as a radial `pin_in_bore` and no
node on the hub's shoulder or on the race's end face, so where the pitch-link
bore sits along the blade axis (215071's tab from A) has no route back to
the hub. Facts gathered on 2026-12-11 for whoever builds it: 212966-006
sheet 4 DETAIL G (8:1) is the shoulder, the step from the Ø 92.030 bore
(datum D) down to a Ø 79.985 +0.000/-0.025 lip, 2.40 +0.05/-0.25 deep,
↗ 0.05 D-E; 212475-003 prints no axial place for its raceway's centre (note
3 defers to the model); 211395-007's DETAIL B gives a boxed 9.00 from face A
to the land/raceway boundary in blue, absent from the text layer, possibly a
markup, to be confirmed before use (if it cannot be confirmed from the sheet,
it is a gap, not a value).

F11: the pitch-arm bolt is held at two places with the race between them
(216231 sheet 4 SECTION H-H; 215071 sheet 2 shows two tabs, 2.50 ±0.10 and
3.22 ±0.15, one callout Ø 4.826 ±0.010 through both), yet v2 gives it one
station at "the link bore" and one at the race, so the straightness edge
`pitch_arm_bolt_shank_link_bore_to_race` runs from a station that surrounds
the race. Every other bolt stack has three stations. Jeff's rule: a pin held
at two places is a line through two points. The second half of F11, which of
the two slot edges (`pitch_arm_tab_slot_width` 7.14 +0.05/0 and
`pitch_link_lower_inner_race_width` 7.14 +0/-0.05, a loop of two values on
one node pair) places the far tab, is a question nobody has answered: it
stays a question.

## Deliverables

1. **The axial chain, as the drawings state it.** Nodes for the hub's shoulder
   (DETAIL G, datum D's step) and the 212475-003 race's seated end face; the
   seat between them as a `seat` interface (note 6's 50 µm is a note on the
   seat, not a band, unless the sheet prints a band); the race's end face to
   its raceway as an edge whose value is 212475-003's own if the sheet prints
   it and otherwise an `open` edge whose note says note 3 defers to the model;
   the raceway to the 211395-007 flange (face A's partner) through the balls,
   as the sheets state it, with 216231 find 3's ball cited where it is used.
   The inboard joint is named for what it is (an angular-contact ball bearing
   that carries axial load) in its note; its `kind` word stays one the
   constructor accepts (`tolerance_stack/topology.py`'s vocabulary; a new
   word is a module-level constant plus a regenerated JS vocabulary, which
   this handoff may add only if no existing word fits, saying so). Every new
   value cites a sheet, a zone and an export, or is an `open` edge with the
   absence stated. Nothing is inferred from the mesh.
2. **The arm bolt's two stations.** `pitch_arm_bolt_shank_at_link_bore` is
   split into a near-tab and a far-tab station on either side of the race, the
   straightness span runs between the two tab stations (the per-length rule
   of 2026-12-09 gives it the length the two places span, as the plate's four
   spans do), and the race station stays. The slot's two values stay as two
   edges; a new `open` edge, or the existing edge's note, states the question
   in one line: which slot edge places the far tab. No guess.
3. **The hit list.** The lines you add or change are signed through
   `review_model.py sign --actor agent:<this slug>` with their questions
   answered from the sheets, as the three body handoffs did; a line you
   un-sign by moving a shared node is listed in the lesson. F11's line
   `feature:pitch_arm_bolt_shank_at_link_bore` is gone with the split; the
   two new stations are signed `checked` or `needs_jeff` as the sheets allow,
   and `ISSUE_20261210_the_pitch_arm_bolt_has_one_station_for_two_tabs.md`
   gets the half that remains (the slot question) in a dated addendum, never
   a `handoff:` back-link that would close it unfixed.
4. **The study, before and after.** Build the projections into a scratch
   root from this branch before and after (the batch 1 reviewer's lesson has
   the eleven-builder script; `the_rebuild_rail_takes_a_data_root`, staged
   beside this handoff, may have landed a one-line form by the time you run)
   and print the −7 and +72 composed totals, the open count by reason, and
   every row whose figure or reason moved. A new row that stops in the
   propagation (`locates_no_joint`, an axial freedom no joint reads) is a
   named gap, listed in the lesson and filed against `body_propagation` with
   the reason; it is not a failure of this handoff.

Sites this reaches: v2's model, the map (two new nodes and their edges in the
blade and base districts), the hit list (new lines, one gone), the kinematic
study's rows if a new edge enters its `beside` list, the one-page sheet, and
`DAG_TOPOLOGY.md`'s v2 joint list. It does not reach v1, the bindings (no
new node is bound here; a proposal through `scripts/propose_bindings.py` is
allowed where a mesh face plainly is the new node's surface), or any
`apps/` file beyond test pins and fixtures that count v2's nodes (name each
pin you move in the lesson, as the blade root handoff did).

## Definition of done

- On a page served from the scratch root: `?topology=vpa_end_stop_v2&node=<the hub shoulder node>`
  opens its Preview with its citation and crop; the tree shows the two
  bolt stations under the pitch arm; the kinematic header's open count and
  totals are in the lesson with the before/after table. Shots in the
  lesson's folder.
- `review_model.py list --topology vpa_end_stop_v2 --state not_checked`
  prints only its count line, or every unsigned line is one this handoff
  could not sign and the lesson says why.
- Default tier once (the worktree's documented JS-suite reds aside), the
  two fast node tiers; every pin the model moves is named; no browser suite
  or guard changed, or its `--only` run and witness recorded.
- Lesson (`docs/sessions/lessons/LESSONS_20261212_the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered.md`):
  the sheets and zones behind every new value, the 9.00 of DETAIL B
  confirmed or not and how, the totals and open rows before and after, the
  pins moved, and the one line the far tab question now stands on.
