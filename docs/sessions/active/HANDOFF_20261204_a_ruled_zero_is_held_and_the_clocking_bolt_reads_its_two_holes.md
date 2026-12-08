---
priority: med
depends_on: [the_viewer_fixtures_carry_the_node_size_keys]   # this handoff's DoD runs the viewer fast tier armed on a rebuilt root, which stays red on two fixture-shape checks until that one lands
model: opus
hitl: false
---

# HANDOFF 2026-12-04 — a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes: zone_rules reads what night 2 handed it

Source: the 2026-12-04 triage sweep, from two issues night 2 of the end-stop
feature solver filed against `tolerance_stack/zone_rules.py`, which every
night-2 handoff that changed its inputs was fenced from:
`docs/issues/ISSUE_20261202_zone_rules_reads_a_zero_by_ruling_as_an_edge_with_no_callout.md`
and
`docs/issues/ISSUE_20261204_the_clocking_bolts_clearance_rows_ask_for_a_pattern_the_holes_are_now_read_as_one_cylinder.md`.
The review of night 2 (`docs/sessions/lessons/REVIEW_20261203_the_composed_study.md`,
parts 1 and 6) counts both on the page Jeff reads. Below the brief bar: the
SOP already rules what a ruled value is (Step 5c, "A ruling"), and the
clocking reading is the one the model already uses for the same holes'
position row, so no policy is decided here.

Baseline: master `93a6ea28` with `the_viewer_fixtures_carry_the_node_size_keys`
merged. Scope: `tolerance_stack/zone_rules.py`, `tests/test_zone_rules.py`,
`tests/debug_zone_rules.py`, and the docs that state the rows' readings
(`docs/DAG_TOPOLOGY.md` where it names zone rules; the Status column of
`docs/SCOPE_end_stop_feature_solver.md` only if a count you change is stated
there). Do NOT touch: `tolerance_stack/body_propagation.py`,
`tolerance_stack/feature_geometry.py` (the blade root's own clocking holes
reading as "other" is a separate, deferred issue,
`ISSUE_20261203_the_blade_roots_clocking_holes_binding_frames_nothing.md`),
the topology documents (`topology_vpa_end_stop_v2.json`: no edge is
re-authored), `apps/`, `scripts/run_viewer_browser_tests.mjs`. Never write to
`C:\workspace\tolstack\data\inbox\feature-identity\`; build into a scratch root.

## Deliverables

1. **A ruled zero is a zero zone, not a missing callout.** Eighteen v2 edges
   carry a value Jeff ruled where no sheet prints one (`kind: "assumed"`,
   `confidence: "ruled"`, a 0 / 0 / 0 dimension, `callout: null`). The four
   ball joints already read right (`_spherical`, a zero half-range is
   `Held`). The fourteen structural rows go to `_structural` (line ~1072),
   which sees `callout is None` and returns `gap` / `no_callout_text`. Measured
   on the merged tree (`integration` `3194db7b`, scratch rebuild), **9 of the
   composed study's 25 "not derived yet" rows are these**, at both stops:
   `{pitch_link,tan_link}_{lower,upper}_outer_race_od_to_centre` (4),
   `{pitch_link,tan_link}_lower_inner_race_bore_to_ball` (2),
   `tan_link_upper_inner_race_face_to_ball`, and both
   `{pitch_link,tan_link}_flanged_bushing_wall`. The first cut carries each as
   a 0.0000 term, so no total moves; the page's "25 rows" and both checks'
   `incomplete` verdict count nine rows that add zero.
   - In `_structural`, before reading the callout: an edge whose citation is
     `confidence: "ruled"` and whose dimension is zero on both sides is a zone
     of zero — `Held` on the far feature's freedoms, with the citation and its
     `ruled` confidence carried through (`_confidence` already ranks the
     word). Key on the stack module's constant, not a string literal. A ruled
     edge with a **non-zero** band and no callout is not this case: leave it a
     gap and say in the detail that a ruled band has no callout to read a kind
     from (no such edge exists today; say so in the lesson).
   - Decision taken here, reversible: `Held` rather than "no zone at all",
     because a held row is counted and printed with its citation, which is
     what the page and the sheet Jeff will send need (Jeff's words lead the
     note). The rejected alternative — dropping the row from the study — hides
     a ruling the reader should see.
   - Sites: the composed study's row list and its "not derived yet" count
     (header "25 rows · 1 chain"), both composed checks' verdict line, the
     `debug_zone_rules.py` print. Each must read the new state after a
     rebuild; name each in the lesson with its before and after.
2. **The clocking bolt's clearance reads its two holes.** Since
   `a_shaft_held_at_two_places_takes_its_axis_from_both`, `fit_face_set` reads
   the pitch arm's two coaxial clocking holes as **one cylinder in two pieces**
   (`pieces_of: coaxial_holes`, span 66.81). `zone_rules._pattern` (line ~1572)
   still wants a `pattern` frame with a `pattern_radius`, so two composed rows
   stop at both stops: `pitch_arm_clocking_fastener_clearance`
   (`no_pattern_radius`, frame source `bound`) and
   `blade_root_clocking_fastener_clearance` (`no_pattern_radius`, frame source
   `mate`). Both fits have both diameters cited (the NAS6304U10D shank in the
   arm's 2X Ø6.35 and in 216332's Ø6.350), and the December 2 rulings made the
   two clocking bolts one part.
   - Decision taken here, reversible: when the hole's record is a cylinder in
     two pieces (`two_support_points(record)` is not `None`), `_pattern` hands
     the row to the two-support reading the pin-in-bore branch of `_fit`
     already uses (`_two_pieces(clearance / 2.0, …, rule="two_supports")`),
     the same reading `pitch_arm_bore_to_clocking_holes` carries today. A bolt
     held at two coaxial holes either side of the pitch axis turns the arm by
     about clearance over the span. The alternative the issue offers —
     `span / 2` as a pattern radius in `fd.Turn` — gives the same first-order
     number for symmetric holes but invents a pattern the fitter no longer
     reports; rejected for that reason. **Check the number by hand**: about
     0.0086° of pitch per 0.01 mm of clearance over 66.81 mm; compute the
     actual clearance from the two cited diameters and print both rows' zone
     beside the hand figure in the lesson.
   - The blade-root row's frame comes across the fit from the arm (`mate`).
     If the mate record carries no `piece_lengths`, `two_support_points` is
     `None` and the row stays a gap: then make its detail say so honestly
     ("framed from its mate, which carries no pieces"), do not widen into
     `feature_geometry.py`, and say in the lesson what would derive it.
   - **The detail must be a reason.** `_pattern` calls `_why_no_frame` for a
     record that has a frame, so the page prints "its frame's source is
     'bound'". Wherever a row still ends `no_pattern_radius`, the detail names
     what the record is (a cylinder in N pieces, a single hole, …), not where
     its frame came from.
3. **Tests.** One hand case per deliverable in `tests/test_zone_rules.py`, on a
   small model built in the test (the file's own pattern): a ruled 0/0/0
   structural edge is `Held` with confidence `ruled`; a ruled non-zero edge
   with no callout stays a gap; a fastener-pattern fit on a two-piece
   cylinder gives the two-support zone with half the clearance at each
   support; a one-piece cylinder still ends `no_pattern_radius` with a detail
   that is not a frame source. A `[real]` check pinning that the nine ruled
   rows are `Held` on the projection is welcome if it reads the projection the
   way the file's existing `[real]` checks do (skipped, with a reason, when
   the projection is master-built and older).

## Definition of done

- On a scratch root rebuilt from your tree with Jeff's log copied in
  (`C:\workspace\tolstack\data\inbox\feature-identity\` read-only, copied):
  the composed study's "not derived yet" count drops by the nine ruled rows,
  plus the clocking rows that now derive; both stops' totals are printed
  before and after (the ruled rows must not move a total; the clocking rows
  will, slightly — state by how much).
- Viewer: on the topology page served from that root
  (`http://127.0.0.1:<port>/tolstack/viewer/topology.html?topology=vpa_end_stop_v2`),
  the composed block's header and a ruled row opened show the new state; one
  screenshot of each in `docs/sessions/lessons/shots/a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes/`.
  Port 8000 is Jeff's; do not serve or rebuild it.
- `node apps/viewer/run_tests.cjs --repo <that root>` green with `[real]`
  armed; default tier green; name the counts.
- Resolve both source issues in their frontmatter (dispatch also auto-advances them).
- Lesson (`docs/sessions/lessons/LESSONS_20261204_a_ruled_zero_is_held_and_the_clocking_bolt_reads_its_two_holes.md`):
  the before/after counts and totals; the hand check of a clocking row; what
  the blade-root clocking row reads and why; any ruled edge that did not fit
  the zero case.
