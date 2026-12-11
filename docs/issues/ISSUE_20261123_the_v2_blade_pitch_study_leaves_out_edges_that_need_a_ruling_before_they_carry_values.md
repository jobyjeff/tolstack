---
type: feature
priority: low
status: deferred
area: kinematic
audience: strategy
reporter: agent
found_by: docs/sessions/HANDOFF_20261122_the_blade_pitch_study_folds_on_v2_and_names_what_v2_adds.md
class: stack_term_double_count
defer_until: 2026-12-25
resolution: deferred 2026-11-25 (triage) -- low, deferred by default
---

# The v2 blade-pitch study leaves out edges that need a ruling before they carry values

`kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json` has a `route_of` row
(no value, sensitivity shown) for each v2 edge between a contributor's edge and the ball
centre its sweep columns move. Some v2 edges near those routes were left out. Each needs a
decision before its drawing or datasheet is cited, because the obvious move would double
count or fold the wrong direction. The lesson
(`docs/sessions/lessons/LESSONS_20261122_the_blade_pitch_study_folds_on_v2_and_names_what_v2_adds.md`)
has the full table.

1. **The link bodies' bore to bore** (`pitch_link_race_bores`, `tan_link_race_bores`).
   The length contributors borrow v1's band, which is the link body's bore-to-bore
   callout. When 213861-002 / 213863-004-A is cited on v2, that band belongs on the
   `*_race_bores` edge. The `*_length` contributor then becomes the sum of it and the four
   outer-race rows. Recommendation: move the contributor's band to the race-bores edge as
   a `route_of` row and leave `*_length` with no band of its own. Never band both.
2. **The straight bushing's route at each lug** (`*_straight_bushing_transition_fit`,
   `*_straight_bushing_wall`, `*_bolt_in_straight_bushing`,
   `pitch_plate_*_bushing_bores_position`, `*_straight_bushing_bore_to_end`). The race sits
   between two supports of one bolt. How they share its position at the race is a
   two-support question (a tilt the sweep has no column for). The rows follow the
   flanged bushing's route only.
3. **Along the pitch link's bolt** (`pitch_plate_link_flanged_bushing_bore_to_seat`,
   `pitch_link_flanged_bushing_flange_thickness`, `pitch_link_upper_inner_race_face_to_ball`,
   the bolt shank segments). These move `pitch_link.point_a[0]` (the bolt is radial). The
   study folds only `point_a[2]`, as v1 does. Its in-plane component is v1's named
   excluded term. When that component is folded, these become rows on it.
4. **v2 has no radial edge from a plate-end inner race's bore to its ball.** Only
   `*_upper_inner_race_face_to_ball` (along the bolt) exists, while the arm and mount ends
   have `*_lower_inner_race_bore_to_ball`. So "the race bore to its ball" has no row at
   either plate lug. Recommendation: author `pitch_link_upper_inner_race_bore_to_ball` and
   `tan_link_upper_inner_race_bore_to_ball` as their lower twins are, then add them as
   rows.
5. **v1's stop chains on v2's grid.** Two leaves of the feather stop chain
   (`piston_body_shoulder_to_top`, `piston_body_flange_to_top`) are not v2 edges. They
   enter the fold but have no grid row on v2, so the sub-stack header's term count (5)
   exceeds its visible rows (3). This closes when v2's own stop stacks are authored.

## Addendum 2026-11-23 (handoff v2_reads_the_pitch_plate_the_pitch_arm_and_the_tangential_link_sheets)

- **Item 1, tangential link:** `tan_link_race_bores` now carries 213863-004-A's
  61.40 ±0.05. The study's `tan_link_length` keeps its inline band, now paired
  to `tan_link_race_bores` instead of to v2's `tan_link_length` (same callout,
  same half-width), so nothing counts twice. v2's `tan_link_length` edge still
  carries the same citation at the sphere centres (copied from v1); the
  recommendation above (band only the race-bores edge) is still open.
- **Item 3, and its tangential twin:** both `*_flanged_bushing_bore_to_seat`
  edges now carry 215735-A's ⊥ 0.05 G / ⊥ 0.05 F on the lug ear, a
  *squareness* (±0.025, inferred), which is what the edges' own notes said they
  were. The study's row `pitch_plate_tan_link_flanged_bushing_bore_to_seat`
  reads them as a place *along the bolt*, which a squareness is not, so it stays
  a gap (reworded). The sheet places the ear along the bolt by its ⌖ 0.2 A B C,
  from the plate's datums: a v2 edge from those datums to the seat would be the
  one that row can fold.

## Addendum 2026-12-01 (handoff v2_cites_the_sheets_already_read)

Three study rows now sit on edges that carry a band. The study does not read
any of them, so no term moved (the study file is outside that handoff's scope):

- **Item 1, pitch link:** `pitch_link_race_bores` now carries 213861-002's
  basic 106.0 with ⌖ Ø0.15 B, ±0.075 (traced). The study's `pitch_link_length`
  still reads v2's `pitch_link_length` (v1's band at the sphere centres). The
  same question as the tangential link: band one of the two, or both.
- **`tan_link_mount_height`** (the mount's z contributor) reads
  `dimension_ref` `tan_link_mount_overall_height`, 215198-A's 79.00 ±0.10
  between the two base faces. Its own edge (hub face to the attachment bore)
  now carries 215198-A DETAIL B's ⌖ Ø0.2 A B on the Ø 12.290 bore, ±0.1. The
  half-width is the same, so pointing the row at its own edge would move no
  number. It is the band the row means.
- **`tan_link_mount_sealed_bushing_wall`**, a term-less route row of that
  contributor (gap "not yet read from its drawing or datasheet"), now has
  214723-002's ⌖ Ø0.03 A B, ±0.015. Making it a term on the same coefficient
  would add 0.015 × the mount-height sensitivity at each stop. That is a
  change to the term set, so it needs a ruling.

> **Addendum 2026-12-02 (`a_shaft_held_at_two_places_takes_its_axis_from_both`), row 2.**
> The two-support question now has a rule: a bolt held at two places takes its
> axis from the line through its two supports, and the feature layer carries
> it (`docs/DAG_TOPOLOGY.md`, "A shaft held at two places takes its axis from
> both"). No sweep column is needed: the race on the bolt moves by the line,
> read midway between its two faces. Row 2's edges -- the straight bushing's
> fit, its bolt fit and `pitch_plate_*_bushing_bores_position` (⌖ Ø0.03 to G)
> -- are each one support's own row and could join the study once the far lug
> walls are bound (`pitch_plate_link_straight_bushing_bore`,
> `pitch_plate_tan_link_straight_bushing_bore`); until then the support has no
> frame and the rows stop as `unframed_support`.


## Addendum 2026-12-03 (handoff each_stop_is_a_contact_between_two_faces)

**Item 5 now blocks two feature-layer rows.** The feature layer reads each
stop as a contact between two faces. With that, every row of both stops'
axial stacks that sits on v2's faces derives, and each equals the first cut.
The two v1 leaves (`piston_body_shoulder_to_top`, `piston_body_flange_to_top`)
cannot derive. v1's graph never attaches the piston body to the plate, so they
stop as `unreached`. v2 locates the shoulder and the flange from the bore datum
(`piston_body_id_datum_to_head_seat`, `piston_body_id_datum_to_flange`), not
from a top face, and v2 has no `piston_body_top_face` node.

What the model must supply for the rows to derive, and which option is right
depends on 214700-002's own dimensioning:

- (a) v2's own feather-stop chain on v2's edges. This is the bore-datum pair
  above, each with a band. Today `id_datum_to_head_seat` has none, and its
  note calls it a derivation.
- (b) v2 carries v1's top face and the two dimensions to it.

Recommendation: (a) if the sheet's flange-to-shoulder length is read through
datum A (the flange), as the 2026-12-01 reading of section A-A says. The
feature layer then propagates them with no code change.

## Addendum 2026-12-09 (handoff the_piston_body_is_held_in_the_end_stop_model): item 5 closed

Option (b) was taken, because the sheet supports it. 214700-002 A SECTION A-A
dimensions the body from its top face: 113.67 from the flange face (datum A) to
the top, and 5.00 ±0.05 from the shoulder to the top.

What v2 carries now:

- `piston_body_top_face`, v1's id, keyed to Jeff's binding 0152;
- `piston_body_shoulder_to_top`, v1's edge;
- `piston_body_flange_seat_to_top`, the 113.67 from v2's seat.

The open edge `piston_body_id_datum_to_head_seat` is gone. The feather stop's
chain is now v2's own study, `study_vpa_end_stop_v2_feather_stop_axial_position.json`,
and both rows derive at both stops. They come out tilt-led:
`ISSUE_20261209_the_piston_body_rows_read_their_tilt_off_the_top_face_and_the_sheets_parallelisms_are_carried_by_no_edge.md`.

## Addendum 2026-12-10 (the_whole_model_is_read_once_more_against_the_drawings)

Item 1 reads as a structural repeat in the model, not only a study choice.

- **Each link's length is stated twice inside one body.** There is
  `*_length` (sphere centre to sphere centre) and there is the path sphere
  centre → race outside → `*_press_fit` → `*_race_bores` → press fit → race
  outside → sphere centre. Both run inside the link's body.
- **The two pitch-link statements disagree.** `pitch_link_length` carries the
  260825 workbook's untraced ±0.03. `pitch_link_race_bores` carries 213861-002's
  traced ±0.075 (⌖ Ø 0.15 B). A fold that takes the `*_length` path understates
  that band 2.5× and cites nothing.
- **The tangential link's two agree.** `tan_link_length` repeats 213863's
  citation, so the values match, but it is still a repeat.
- **Only the machined parts carry a length.** The link assemblies' sheets
  (213862, 212956) give reference lengths only.

The fix the item already names (make `*_length` the sum, or drop it) closes
both repeats.
Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f05_pitch_link_length_twice.png`.

## Strategy disposition, 2026-12-11 (burndown #8)

Item 1 is batch 2's (`the_fresh_reads_sure_findings_are_entered_in_the_model`, F5); items 3 and 4 and the sealed-bushing wall stay open.

## Addendum 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`): item 1 entered, items 3 and 4 remain

Item 1 (F5) is entered. `pitch_link_length` now carries 213861-002's ⌖ Ø0.15 B about the basic 106.0, as ±0.075 about zero, traced. That is the callout `pitch_link_race_bores` carries about 106.0. `tan_link_length` and `tan_link_race_bores` already agreed. For both links, `tests/test_kinematic.py::test_each_links_length_and_its_race_bores_state_one_callout` now fails if a link's two statements part. A topology `dimension_ref` names a stack file, not another edge, and a kinematic band must sit about zero. So the length edge keeps its own copy of the callout and the test pairs the two. The study's totals moved: −7 ±2.866 → ±2.937 worst case, +72 ±1.173 → ±1.242. Items 3, 4 and the sealed-bushing wall stay open.
