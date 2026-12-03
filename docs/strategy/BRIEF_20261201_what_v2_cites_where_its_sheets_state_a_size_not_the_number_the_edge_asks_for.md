# BRIEF 2026-12-01 — what v2 cites where its sheets state a size, a reference value or a datum the model does not start from

> **CONSUMED 2026-12-02 — burndown #7: all six questions are ruled or decided.** 1 (tipping band): Jeff ruled option A. 2 (standard-part rows): Jeff ruled zero eccentricity and a zero wall; the rest stay open. 3 (non-datum stars): the hub is re-rooted tonight, the piston body when a composed row waits on it, the rest stay. 4 (pitch arm): all five settled, no linkage column. 5 (mount end): the screw and the other cheek's bushing are authored, the mount is not split, 0106 is Jeff's re-pick. 6 (travel limit): the deflection is scope row O5, asked of Jeff. Each issue carries its line; the work is in `HANDOFF_20261202_the_december_2_rulings_are_entered`, `..._a_shaft_held_at_two_places_takes_its_axis_from_both` and `..._the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`.

> **Routing note.** Filed by the 2026-12-01 triage sweep. Six open issues from
> the 11-30 chain and its 12-01 walk (`docs/sessions/lessons/REVIEW_20261130_values_on_v2.md`)
> each end on a ruling no tactical session may make: how a v2 edge is banded
> when the sheet in hand prints a size, a reference-only value or a different
> datum than the edge names. One of them is `high` (the bushing-tipping band,
> the largest unfolded angular term of the blade-pitch study). They are one
> cluster because the answers share one SOP section ("What a term cites when
> its drawing does not band it") and one model; a strategy session that reads
> the review page can rule them together. Each issue keeps its own options,
> measurements and recommendation; this brief only lists the questions and
> points at them. Nothing here is decided.

## Why a brief

Each question is a domain-semantics call about what a drawing licenses, the
third leg of the brief bar (an ambiguity the issue itself says needs Jeff or a
strategy session). The answers become SOP rows that bind every later v2 edge,
so they are policy too. None is a task for Jeff's list: each answer is one an
agent then acts on.

## The questions, highest first

1. **The bushing-tipping band (high).**
   `docs/issues/ISSUE_20261201_the_bushing_tipping_band_needs_a_ruling_on_the_rings_spacing_and_the_reference_only_wall.md`.
   The rings' spacing is dimensioned nowhere (213668-002 sheet 2 gives each
   groove's width and diameter; 217755 sheet 6 DETAIL W dimensions nothing;
   note 5 makes the model the product definition, note 12 is ⌓1 UOS), and the
   Trelleborg catalogue's 1/16 wall is "for reference only". Options A (model
   spacing banded by note 12, wall at `inferred`), B (keep the gap), C (A with
   the groove inner faces as a conservative lever). The issue recommends A,
   centre to centre, and measures what each does to the −7 and +72 stops and
   to S461-261's reach (−7 goes from −0.442 to −1.361 marginal under A).
2. **The standard-part rows (med).**
   `docs/issues/ISSUE_20261201_v2s_standard_part_rows_wait_on_rulings_the_sheets_cannot_give.md`.
   20 rows on standard parts whose sheet is in hand but prints a size, not the
   number the edge asks for, in six classes (ball centre on the axis of D or
   B; W/2 as a reading or a derivation; a bushing wall from two catalogue
   diameters; a straightness rate over a modelled span; two pitch-arm rows
   whose sheet bands a different feature). The issue recommends leaving them
   open until a study folds one, then ruling the ball-centre classes first.
3. **Edges that start at a feature the drawing does not datum (med).**
   `docs/issues/ISSUE_20261201_v2s_open_edges_start_at_a_feature_the_drawing_does_not_datum.md`.
   19 v2 edges stay open because the model's star centre on four parts is not
   the drawing's datum. Options: re-root on the datum features, declare a
   two-zone composition rule in the SOP, or leave open. Recommendation:
   re-root the piston body and the hub, leave the rest.
4. **The pitch arm (med).**
   `docs/issues/ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md`.
   Whether the NAS6304U10D bolts are the clocking fasteners; whether the stop
   is read with the shoulder gap open or closed; whether the tab-slot clamp
   deflection is ever a term; whether linkage should publish a clocking-angle
   column; and whether to ask rotorkit for an NAS8703DU8 mesh. (The NAS8703
   sheet itself is Jeff's own action, filed as
   `ISSUE_20261201_the_nas8703_bolt_standard_is_not_in_the_specs_inbox.md`.)
5. **The mount end (med).**
   `docs/issues/ISSUE_20261130_the_mount_end_bushing_stack_leaves_three_questions.md`.
   The rest of the mount-end hardware (six STEP products, one meshed); whether
   the mount splits into 215175-001 and 215198-001 (rekeys seven of Jeff's
   bindings); and the shared id `tan_link_mount_bore`, which now names two
   cylinders in two models against `docs/DAG_TOPOLOGY.md`'s `ids_from`
   invariant (the review addendum). The rebind of event 0112 is already on
   Jeff's list as `ISSUE_20261123_the_mount_end_outer_race_od_holds_the_inner_race_bores_four_faces.md`.
6. **The travel limit (med).**
   `docs/issues/ISSUE_20261130_the_travel_limit_needs_the_stack_and_the_deflection_under_gas_spring_load.md`.
   Jeff, 2026-11-30: the S4ATS-2439 limit is "based on tolerance stack but
   also include deflection under gas spring load". To decide: where the
   deflection comes from (his hand calculation, an FEA result, or a unit
   measurement), whether it is a banded term of the travel study or a line
   beside it, and what atp-post reads. Adjacent to 1 to 5 rather than part of
   them (it is a load, not a citation reading), and carried here so the
   session that reads the v2 study meets it in the same place. It is also the
   dispatch strategy record's needs-Jeff item 110.

## Adjacent, not merged

- `ISSUE_20261201_a_face_bound_on_a_link_assemblys_mesh_has_no_drawn_surface.md`
  (four v1-era bindings on assembly meshes v2 does not draw) touches the same
  bindings as question 5 but asks a display question; deferred by the same
  sweep with its own recommendation (leave it).
- The low citation-text chores the same walk filed (v1's stale Slydring note,
  v1's 214820-002 element, the lower head's flatness callout) need no ruling
  and were deferred as tactical work.
