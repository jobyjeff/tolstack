# LESSONS 2026-12-01: a_callout_or_a_fit_is_a_zone_on_a_features_freedoms

Delivered `tolerance_stack/zone_rules.py` (the rule table, the callout reader,
the compound-joint reduction, `edge_zones()`), `tests/test_zone_rules.py`,
`tests/debug_zone_rules.py` (the walk's printer: the rule table, the per-edge
result, the callouts as read), the `ARCHITECTURE.md` row and
`docs/DAG_TOPOLOGY.md`, "A callout is a zone". No page, no projection, no
topology edit. No word the apps render, so no generated vocabulary.

## The 50 edges, edge by edge

Run with `venv-win/Scripts/python.exe -X utf8 tests/debug_zone_rules.py`
against the main checkout's `data/projections/feature-geometry/frames.json`
(built by the unmerged frames branch). The models are those of the **fits
branch** (`every_fit_in_the_end_stop_study_cites_its_two_diameters`, read with
`--topologies` from a scratch copy), because that is the tree the walk will
see. On this branch's own models the only difference is that every fit
diameter is missing; the counts for both are below the table.

One row per statement. `no_zone` rows (a diameter's own band, a basic, a datum
label: the fit reads the diameter) are left out, except where an edge has
nothing else.

| Edge | Rule | Statement | Result | Size | Needed, or the gap's reason |
|---|---|---|---|---|---|
| `pitch_link_length` | link_length | (workbook band) | **band** ±0.03 | band half-width | the line between the two centres |
| `pitch_link_lower_outer_race_od_to_centre` | — | — | gap `no_value` | — | the edge carries no band |
| `pitch_link_lower_outer_race_press_fit` | press_fit | — | **none** | — | note: cited bands allow 0.019 loose |
| `pitch_link_upper_outer_race_press_fit` | press_fit | — | gap `no_frame` | — | not bound; same note |
| `pitch_link_upper_outer_race_od_to_centre` | — | — | gap `no_value` | — | |
| `pitch_arm_bore_to_link_bore` | position | ⌖ Ø0.13Ⓛ A B C | gap `no_frame` | Ø0.13, LMC carried | not bound |
| `blade_root_boss_in_pitch_arm_bore` | pin_in_bore (pilot: seat + pilot + pattern) | — | gap `no_diameter` | — | the boss has no size (ruling 1) |
| `pitch_arm_bore_to_clocking_holes` | position | ⌖ Ø0.03Ⓛ A B | gap `no_frame` | Ø0.03 | the fit is unreadable (two coaxial holes) |
| `pitch_arm_clocking_fastener_clearance` | fastener_pattern | — | gap `no_pin` | — | two holes; the fasteners are not in the model |
| `pitch_arm_bolt_in_link_bore` | pin_in_bore (pilot: seat + pilot) | — | gap `no_diameter` | — | NAS8703 shank |
| `pitch_arm_bolt_shank_link_bore_to_race` | — | — | gap `no_value` | — | |
| `pitch_link_lower_inner_race_on_bolt` | pin_in_bore | — | gap `no_diameter` | — | NAS8703 shank |
| `pitch_link_lower_inner_race_bore_to_ball` | — | — | gap `no_value` | — | |
| `pitch_link_lower_ball_joint` | spherical | — | gap `no_play` | — | no radial play cited |
| `pitch_plate_link_flanged_bushing_height` | position | ⌖ Ø0.2 A B C | gap `no_frame` | Ø0.2 | not bound |
| `pitch_plate_link_flanged_bushing_height` | axis_orientation | over Ø0.1 A | gap `no_frame` | Ø0.1 | not bound |
| `pitch_link_flanged_bushing_press_fit` | press_fit | — | gap `no_frame` | — | note: 0.013 loose |
| `pitch_link_flanged_bushing_wall` | — | — | gap `no_value` | — | |
| `pitch_link_bolt_in_flanged_bushing` | pin_in_bore | — | gap `no_frame` | clearance 0.0634 (4.864 less 4.801) | the bolt is not bound |
| `pitch_link_upper_inner_race_on_bolt` | pin_in_bore | — | gap `no_frame` | clearance 0.0254 | the bolt is not bound |
| `pitch_link_upper_ball_joint` | spherical | — | gap `no_play` | — | |
| `tan_link_length` | link_length | (the edge's ±0.05) | **band** ±0.05 | band half-width | the two centres |
| `tan_link_lower_outer_race_od_to_centre` | — | — | gap `no_value` | — | |
| `tan_link_lower_outer_race_press_fit` | press_fit | — | **none** | — | note: 0.019 loose |
| `tan_link_upper_outer_race_press_fit` | press_fit | — | **none** | — | note: 0.020 loose |
| `tan_link_upper_outer_race_od_to_centre` | — | — | gap `no_value` | — | |
| `tan_link_mount_height` | position | ⌖ Ø0.2 A B | **axis_tube** Ø0.2 over 0.30 | Ø0.2 | its length 0.30: see "Wrong but filed" |
| `tan_link_mount_sealed_bushing_press_fit` | press_fit | — | **none** | — | interference 0.005 to 0.055, no note |
| `tan_link_mount_sealed_bushing_wall` | position | ⌖ Ø0.03 A B | gap `no_length` | Ø0.03 | framed from its mate: no length |
| `tan_link_lower_inner_race_on_mount` | pin_in_bore | — | gap `no_pin` | — | two bores; the screw is not modelled (ruling 2) |
| `tan_link_lower_inner_race_bore_to_ball` | — | — | gap `no_value` | — | |
| `tan_link_lower_ball_joint` | spherical | — | gap `no_play` | — | |
| `pitch_plate_tan_link_flanged_bushing_radius` | position | ⌖ Ø0.2 A B | gap `no_frame` | Ø0.2 | not bound |
| `tan_link_flanged_bushing_press_fit` | press_fit | — | gap `no_frame` | — | note: 0.013 loose |
| `tan_link_flanged_bushing_wall` | — | — | gap `no_value` | — | |
| `tan_link_bolt_in_flanged_bushing` | pin_in_bore | — | gap `no_frame` | clearance 0.0634 | the bolt has no mesh |
| `tan_link_upper_inner_race_on_bolt` | pin_in_bore | — | gap `no_frame` | clearance 0.0254 | the bolt has no mesh |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | plus_minus | 3X 4.06 ±0.08 | gap `class_mismatch` | ±0.08 | runs from a bore: the ear's width, not this edge |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | position | ⌖ 0.2 A B C | gap `no_rule` | 0.2 | a position with no Ø (a centre plane) has no row |
| `pitch_plate_tan_link_flanged_bushing_bore_to_seat` | face_orientation | ⊥ 0.05 F | gap `no_frame` | 0.05 | not bound |
| `tan_link_flanged_bushing_flange_thickness` | plus_minus | +.00/-.13 mm | gap `no_frame` | ±0.065 about the band's middle | not bound |
| `tan_link_upper_inner_race_face_to_ball` | — | — | gap `no_value` | — | |
| `tan_link_upper_ball_joint` | spherical | — | gap `no_play` | — | |
| `pitch_plate_slide_bushings_to_piston_body` | cylindrical_slide | — | gap `no_diameter` | — | neither diameter cited; the bore is also fitted as one piece, so the two rings' span is not measured either |
| `tan_link_mount_overall_height` | plus_minus | 79.00 ±0.10 | **slab** ±0.1 | ±0.1 | rectangle 128.1 × 123.1, the bounding rectangle (flagged) |
| `gas_spring_mount_datum_a_to_end_stop` | plus_minus | 76.86 ±0.10 | **slab** ±0.1 | ±0.1 | round, R 28.48 |
| `piston_head_lower_face_flatness` | flatness | ⏥0.05 | gap `no_frame` | ±0.025 (decision printed) | not bound |
| `piston_body_shoulder_to_top` | plus_minus | 5.00 ±0.05 | gap `no_frame` | ±0.05 | not bound |
| `piston_body_flange_to_top` | plus_minus | 113.67, block X.XX = ±0.10 | gap `no_frame` | ±0.1 | not bound |
| `piston_head_upper_thickness` | general_profile | note 6, ⌓0.5 | gap `no_frame` | ±0.25 | not bound |
| `piston_head_lower_thickness` | plus_minus | 2.491 ±0.050 | gap `no_frame` | ±0.05 | not bound |
| `gas_spring_mount_flange_to_end_stop` | general_profile | note 12, ⌓ 1 | **slab** ±0.5 | ±0.5 | round, R 28.48 |
| `piston_cover_flange_to_end_stop` | plus_minus | 82.154 ±0.020 | **slab** ±0.02 | ±0.02 | round, R 27.49 |

### The counts

| | this branch's models | the fits branch's models |
|---|---|---|
| edges with at least one zone | 11 of 50 | 11 of 50 |
| results (one per statement): zone / gap / no_zone | 11 / 42 / 10 | 11 / 42 / 10 |
| gaps by reason | `no_frame` 15, `no_value` 10, `no_diameter` 8, `no_play` 4, `no_pin` 2, `no_length` 1, `class_mismatch` 1, `no_rule` 1 | `no_frame` 19, `no_value` 10, `no_diameter` 4, `no_play` 4, `no_pin` 2, `no_length` 1, `class_mismatch` 1, `no_rule` 1 |
| edges with no zone, by first gap | `no_frame` 13, `no_value` 10, `no_diameter` 8, `no_play` 4, `no_pin` 2, `no_length` 1, `class_mismatch` 1 | `no_frame` 17, `no_value` 10, `no_diameter` 4, `no_play` 4, `no_pin` 2, `no_length` 1, `class_mismatch` 1 |

The fits branch moves four fits from `no_diameter` to `no_frame`: their
clearances are now computed (0.0634 and 0.0254 mm) and wait only on a bound
bolt. **The largest single unblocker is binding**: 17 edges have nothing but a
missing frame. `no_value` is the ten open structural edges (ball-centre
offsets, bushing walls, the NAS8703 shank).

## Every callout, as the reader returned it

All 18 distinct callout texts the 50 edges cite were read; **none was
unreadable**. Pinned value by value in `tests/test_zone_rules.py`
(`REAL_CALLOUTS`). What the next link (callouts as authored kinds) would
author:

| Callout | Statements |
|---|---|
| Ø 4.826 ±0.010 (CF) with ⌖ Ø0.13Ⓛ A B C, 50.00 basic from datum B | size Ø4.826 ±0.01; position Ø0.13 LMC to A B C; basic 50.00 from B |
| 2X Ø 6.35 ±0.01 with ⌖ Ø0.03Ⓛ A B, datum C | size Ø6.35 ±0.01 (2X); position Ø0.03 LMC to A B; datum C |
| 5X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B C over Ø0.1 A | size Ø7.950 +0.015/−0 (5X); position Ø0.2 to A B C; composite lower Ø0.1 to A |
| 61.40 (basic, boxed) with ⌖Ø0.1 B on Ø 14.288 +/-0.006 | basic 61.40; position Ø0.1 to B; size Ø14.288 ±0.006 |
| Ø 12.290 ±0.010 with ⌖ Ø0.2 A B, datum C, INDIVIDUALLY | size; position Ø0.2 to A B; datum C |
| Ø 4.830 ±0.015 (CF) with ⌖ Ø0.03 A B | size; position Ø0.03 to A B |
| 3X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B, datum C | size (3X); position Ø0.2 to A B; datum C |
| 3X 4.06 ±0.08 with ⌖ 0.2 A B C over ⊥ 0.05 F, 3X INDIVIDUALLY | ± 4.06 ±0.08 (3X); position 0.2 (no Ø) to A B C; perpendicularity 0.05 to F |
| .062 in / 1.575 mm, +.000/-.005 in (+.00/-.13 mm) | ± 1.575 +0/−0.13 (the mm pair) |
| 79.00 ±0.10, 76.86 ±0.10, 5.00 ±0.05, 2.491 ±0.050, 82.154 ±0.020 | ± each |
| ⏥0.05 | flatness 0.05 |
| 113.67 (no tolerance printed); sheet 1 general-tolerance block X.XX = ±0.10 | ± 113.67 ±0.10 |
| 6. ⌓0.5 UNLESS OTHERWISE SPECIFIED. / 12. ⌓ 1 UNLESS OTHERWISE SPECIFIED. | general profile 0.5 (note 6) / 1 (note 12): read from the `note_number` field, the text only for the width |

## Questions for Jeff: where I chose between two readings

Each is printed on the row it affects and each is reversible.

1. **A composite position's lower segment** (`⌖ Ø0.2 A B C over Ø0.1 A`, the
   plate's link bores): read as orienting each bore to A, placing nothing (an
   `axis_orientation` of Ø0.1), beside the upper segment's tube. The other
   reading would be a second, tighter tube about the pattern. The model's own
   note on that edge says "orients and places nothing".
2. **A position with no Ø** (`⌖ 0.2 A B C` on the 4.06 ear): a centre-plane
   zone. The table has no row, so it is a gap. Should it be a slab of ±0.1 on
   the ear's mid-plane?
3. **The `3X 4.06 ±0.08` on an edge from the bore to the ear's face**: the ±
   is the ear's thickness, between two faces this edge does not span, so it is
   a gap (`class_mismatch`), not a slab on the seat.
4. **A general-tolerance block** (`113.67`, X.XX = ±0.10) is read as a ± row.
5. **A press fit whose cited bands could clear** (six of them: 0.013 to
   0.020 loose) stays `none` by the table, with the clearance printed. Should a
   swaged race or a NAS77 bushing whose bands allow clearance be a pilot?
6. **A bolt under its head** (`pitch_arm_bolt_head_seat` with the bolt in the
   link bore) reduces as seat + pilot, so the bolt's tilt is held by its head.
   Right for a clamped bolt.
7. **The footprint of a face that is not round** is the frames projection's
   rectangle, which is the bounding rectangle round the face. A face that does
   not fill it tilts further than the zone says. Flagged on the one zone it
   reaches tonight (`tan_link_mount_overall_height`).
8. **A link's length** takes the edge's authored band, not the position
   callout in its text (`tan_link_length`: ⌖Ø0.1 B taken as ±0.05 along the
   line, as the model already does).
9. **Datum order** is carried as letters and not read. The table's "a datum
   frame whose order matters is a gap" is met only by the seat-pilot-pattern
   order of S6. Anything further is scope row O1.

## Decisions taken without the handoff

- **A ± statement is sized from its own text**, not the edge's authored band.
  Where the two differ (another statement of the callout set the edge's band),
  the row says so. A lopsided band (+0/−0.13) is a slab about the band's
  middle, flagged.
- **A fit's confidence is `inferred`** when both diameters are `traced`: the
  clearance is derived, and the derivation is printed on the row.
- **The clearance is a two-term `fold()`** (`largest_clearance`), so the module
  declares no exception to the one-fold rule. The walker that holds
  `thermal.py` to it runs on this module too. It caught a note string that
  accumulated two element values in one function, a false positive in spirit.
  I restructured the note rather than moving it behind a function boundary the
  walker cannot see.
- **A sphere's frame** is the base axes at its centre: the frames projection
  writes no direction for a sphere, and its three shifts are the same in any
  triad.
- **`index_frames` takes the first record per token.** A feature with several
  occurrences (the pitch link at four blades) gets the zone of the first. The
  zone is the same at every occurrence and its frame is not, so the
  propagation should pass each occurrence's record.
- **A gap that is missing several inputs names the first.** Diameters are
  checked before the frame, so a fit with neither counts as `no_diameter`.
- Joints are flagged as unrecognised only on rows a reduction changes (seat,
  pin in bore, pattern). Press fits beside a flange seat would otherwise flag
  noise on every bushing.

## Wrong but filed

- `tan_link_mount_height`'s one zone is an `axis_tube` over **0.30 mm**: the
  frames projection's `tan_link_mount_bore` is the sealed bushing's Ø4.83
  bore, not the mount's bore. Already filed
  (`ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`,
  named in the frames lesson). The zone is right for the frame it was handed.
- The fits branch's `ISSUE_20261201_a_features_own_size_is_on_the_node_and_no_loader_carries_it.md`:
  `zone_rules.Model` reads the node `size` off the raw document, so this
  module is one reader that carries it. The loader still drops it. Not filed
  again: the issue is not on integration yet.

## Filed

- `docs/issues/ISSUE_20261202_five_joints_of_the_end_stop_model_are_not_a_shape_the_compound_joint_reduction_knows.md`
  (strategy): the upper piston head seats on another part, a race clamped
  between two tabs, and two press-plus-seat bushings; and the bolt-head
  reading in question 6.
- `docs/issues/ISSUE_20261202_which_edges_a_kinematic_study_names_is_read_in_two_places_once_the_frames_builder_lands.md`:
  `zone_rules.study_edges` and the frames builder's copy.

## Gotchas

- **MAX_PATH bites a scratchpad copy of the topologies.** The session
  scratchpad path plus `kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json`
  is over 260 characters, and `open()` reports a plain FileNotFoundError.
  Copy into `C:\workspace\tolstack\data\scratch\` instead.
- **A regex `\s*` before an optional group eats the space** the next group's
  `\s+` needs, and the match still succeeds with zero datums. Datum letters
  vanished on every frame without a modifier until the optional group carried
  its own whitespace.
- **Writing a Python edit script in a Bash heredoc** that itself holds triple
  quotes breaks the shell. Write the script with the Write tool (the memory
  note says so too).

## Verification record

- Default tier, in this worktree, on `1dad4f34` (the final code):
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider --durations=15`
  gave **1 failed, 2826 passed, 1 skipped, 4 deselected**, in 548 s, inside budget (recorded).
  The one failure is `tests/test_viewer_js_suite.py`, which is red by design in a
  worktree: the viewer's `[real]` tier reads `data/projections/` and
  reports a skip. That tier belongs to the review, after the merge and the rebuild.
- `node apps/viewer/run_tests.cjs`: 521/521 passed, 1 tier skipped (the same `[real]` tier).
  `node apps/annotate/run_tests.cjs`: 335/335 passed.
- Not run, nothing to run: no browser suite and no mutation spec was added or
  changed. The new tests are pytest, which the witness census does not cover.
