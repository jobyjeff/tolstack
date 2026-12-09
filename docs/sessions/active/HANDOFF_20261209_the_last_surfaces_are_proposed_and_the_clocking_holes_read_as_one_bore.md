---
priority: high
depends_on: [the_clocking_bolts_carry_both_clearances_into_the_propagation]
model: opus   # mesh geometry with measured thresholds; proposals land in Jeff's live log
hitl: false
---

# HANDOFF 2026-12-09 — the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore: five study rows wait on surfaces nobody proposed

Source: strategy session 2026-12-09. Jeff, 2026-12-08: "the contribution
column says 'incomplete - 26 refused', tons of rows are still reporting 'no
value' ... Please review and get this closed out." Measured 2026-12-09 on
trunk (`C:\workspace\tolstack\data\projections\viewer\kinematic\kinematic_studies.json`,
built 2026-12-09T03:54Z, study `vpa_end_stop_v2_blade_pitch_at_the_stops`,
`composed.stops[].rows`): 54 rows, 16 of them `kind: gap` at each stop. This
is the first of seven handoffs that close them (night 3). Five of the 16 wait
on a surface with no frame:

| row | reason today | what it waits on |
|---|---|---|
| `pitch_link_bolt_in_flanged_bushing` | `unframed_support` | `pitch_link_straight_bushing_bore`, `pitch_plate_link_straight_bushing_bore` unbound |
| `tan_link_bolt_in_flanged_bushing` | `unframed_support` | `tan_link_straight_bushing_bore`, `pitch_plate_tan_link_straight_bushing_bore` unbound |
| `tan_link_mount_sealed_bushing_wall` | `no_frame` | `sealed_bushing_214723_002@tan_link_mount_sealed_bushing_bore` unbound, no proposal |
| `tan_link_mount_screw_in_sealed_bushing` | `no_frame` | the screw has no mesh; it takes its mate's frame once the bushing bore has one |
| `blade_root_clocking_fastener_clearance` | `no_pattern_radius` | Jeff's binding 0161 (twelve faces) fits nothing |

Baseline: `integration` with `the_clocking_bolts_carry_both_clearances_into_the_propagation`
merged. Scope: `scripts/propose_bindings.py` and its inputs,
`tolerance_stack/feature_geometry.py` (the coaxial-piece reading only), their
tests, new proposal events in `C:\workspace\tolstack\data\inbox\feature-identity\`,
the three issues named below. Do NOT touch `apps/` (owned tonight by
`the_page_counts_what_the_features_leave_open`), `tolerance_stack/feature_dof.py`
or `body_propagation.py` (owned by `four_rules_derive_the_rows_that_wait_on_no_one`),
or any existing event in Jeff's log: you add proposals, you never accept,
unbind or edit.

## Deliverables

1. **Propose the plate lugs' far walls.** The plate mesh (`0d6f23ee…`,
   215735-001) has both: coaxial with the Ø7.95 bores, Ø8.52, 2.2 long (pitch
   link, faces 1380/1381) and 2.7 long (tangential link, faces 1370/1371).
   `ISSUE_20261202_the_plate_lugs_far_walls_are_unbound_so_both_lug_bolts_stop_as_unframed_supports.md`
   has the measurements and the scratch-root result (0.02671 / 0.02617 and
   0.00821 / 0.01287 deg at −7 / +72). Check the faces on the mesh yourself,
   then write a proposal for each unbound feature the two rows name, at the
   confidence the evidence supports. The drawing for the 214820-002 straight
   bushing arrived (`C:\workspace\drawing-checker\data\inbox\drawings\214820-002 A.1 BUSHING, PLAIN, ALUMINUM BRONZE, .1900 ID X .1875 LONG.pdf`):
   cite it where a diameter was a named gap.
2. **Propose the sealed bushing's bore.** Faces 1569–1572, 1597, 1598 of the
   215175-001 mesh (`9913d0cf…`), per
   `ISSUE_20261204_the_sealed_bushings_bore_has_no_proposal_and_its_faces_are_on_the_mount_bore.md`.
   Jeff's 0179 put 1569–1572 on `tan_link_mount_bore`; proposal 0180 (medium)
   already offers r 6.145 for that feature and stays as it is. Say in the
   lesson whether your proposal stands under the high-confidence rule
   (`docs/ANNOTATION_SURFACE.md`, "A high proposal stands until Jeff says
   otherwise") or waits for his tick, and why.
3. **The screw takes its mate's frame.** With the bushing bore framed,
   `tan_link_mount_screw_in_sealed_bushing` should frame from its mate (scope
   S2). If it still stops, find why and fix it in the frames builder; a mesh
   for NAS1153E14D is not required for this row.
4. **Twelve faces of one bore through three bonded layers read as one
   cylinder.** `feature_geometry.fit_face_set` reads Jeff's 0161 as "not one
   cylindrical surface and not one pattern"
   (`ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`
   has the piece-by-piece table). Trace why solid 25's pieces will not join
   solid 29's under `COAXIAL_TOLERANCES`, and make overlapping coaxial pieces
   of one radius read as one cylinder. Any threshold you move is re-measured
   over every bound face set in the log and the before/after table goes in the
   lesson; no other binding may change its fit class. If the twelve cannot be
   read honestly as one bore, say so and leave the row on proposal 0193.
5. **Rebuild and report.** Rebuild the projections into a scratch data root
   (as `LESSONS_20261202_the_walk_reads_the_composed_study_and_prints_the_scope.md`
   describes; never rebuild or serve on 8000) and print, for the five rows, the
   kind, reason and contribution at both stops before and after.

## Definition of done

- The five rows' before/after table, read from the scratch rebuild. A row
  that still stops is named with its new reason.
- The digest of Jeff's log before and after (`sha256sum *` piped through
  `sha256sum`), with the list of files you added; no existing file changed.
- Default tier green; new value-level tests for the coaxial reading (Jeff's
  twelve faces, and one set that must stay "other").
- The three issues carry `status: resolved` with a `resolution:` line, or stay
  open with what is left.
- Lesson (`docs/sessions/lessons/LESSONS_20261209_the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore.md`):
  each proposal's id, faces, confidence and whether it stands; a section shot
  of each far wall and of the bushing bore, looked at after it was made.
