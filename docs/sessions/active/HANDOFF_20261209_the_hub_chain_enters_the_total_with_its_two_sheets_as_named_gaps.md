---
priority: high
depends_on: [the_piston_body_is_held_in_the_end_stop_model]
model: opus   # composes a second chain into the study's total; topology and solver together
hitl: false
---

# HANDOFF 2026-12-09 — the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps: both stops are anchored to the blade bores

Source: strategy session 2026-12-09, night 3 of the feature solver
(`docs/SCOPE_end_stop_feature_solver.md`, row S10: "built, in part"). The
2026-12-04 review's first question was whether to compose the hub's chain
into the total now, with the two bearing sheets as named gaps, or wait for the
sheets. It recommended now. Jeff has not answered in five days and asked on
2026-12-08 for the study to be closed out, so the strategy session took the
recommendation; the walk prints it for him to overrule.

Today (trunk, study `vpa_end_stop_v2_blade_pitch_at_the_stops`, built
2026-12-09T03:54Z) the composed block carries the chain as one declared gap:
`composed.stops[].declared_gaps` = study
`vpa_end_stop_v2_blade_bores_to_tan_link_mount_face`, "The blade bearings' own
runouts and clearances wait on two sheets not in hand". The chain is authored
and cited on 212966-006 (three axial ±, the blade bores' position). The blade
root on its two bearings is two supports 70.6 apart in the model since
2026-12-03. Agent proposals 0182–0200 put the hub's and blade 1's surfaces in
Jeff's log; the high ones on features he has not bound stand.

Baseline: `integration` with the handoff in `depends_on` merged. Scope:
`tolerance_stack/kinematic.py` (the composition), the end-stop model's study
files, their tests, `docs/DAG_TOPOLOGY.md` where the composition is stated.
Do NOT touch `apps/` (the page reads what the projection carries; if a key
the page needs is missing, add it to the projection and name it in the lesson
for `the_page_counts_what_the_features_leave_open`), or Jeff's binding log
beyond new proposals.

## Deliverables

1. **The hub chain's rows are rows of the composed study**, at both stops,
   beside the 54 that are there: each one a term, a held zero or a gap with
   its reason, with shift and tilt like the rest. The total, the RSS and both
   S461-261 checks fold them.
2. **Each missing sheet is one named gap, in plain words, on the rows it
   stops**, and nowhere else: drawing 212475-003 and the KP52BFS428 bearing's
   datasheet (`ISSUE_20261203_the_blade_bearings_sheets_are_in_neither_inbox.md`),
   and the 214936-002 countersunk bushing's drawing
   (`ISSUE_20261202_the_214936_002_countersunk_bushings_drawing_is_in_neither_inbox.md`).
   Check both inboxes first (`C:\workspace\drawing-checker\data\inbox\drawings\`,
   `C:\workspace\tolstack\data\inbox\specs\`): if one has arrived, read it and
   cite it instead. **Both drawings arrived 2026-12-09 14:24**
   (`212475-003-B.pdf`, `214936-002-A.pdf` in drawing-checker's inbox; the
   workstation's eager pass processes them): read them and cite them. The
   KP52BFS428 datasheet has not arrived; Jeff is looking for it. RBC's own
   page says the KP-BS series is built to SAE AS7949; that names the
   governing sheet, it supplies no number. A bearing runout or clearance is
   never recalled from memory.
   **Jeff's ruling, 2026-12-09:** "RBC KP52BFS428 meets MS27642-52G, we use
   it because it also ensures that it uses Type 1 (lithium soap) MIL-G-23827
   grease, which is compatible with AMS3058 used throughout the propeller. A
   datasheet for MS27642-52 or MS27642-52G should be dimensionally identical
   (the grease is the only difference)." So the bearing's dimensions and
   their bands may be cited from the MS27642 sheet's -52 row, on that ruling
   (confidence `ruled`, his words quoted, dated). The sheet is public:
   MS27642G, 20 Jan 1998, "Bearing, Ball, Airframe, Extra Light Duty",
   superseded by SAE AS27642, and it calls up MIL-B-7949 for the rest. **It
   is in the specs inbox since 2026-12-09 15:00**:
   `C:\workspace\tolstack\data\inbox\specs\MS27642G.pdf` (27,480 bytes,
   sha256 `9b86fd81…6ff5`, fetched from everyspec with Jeff's leave; three
   pages, a text layer). The strategy session opened it: Table I has a -52
   row (bore, its tolerance with and without suffix S, outside diameter,
   both widths, radial internal clearance with and without suffix S) and
   Table II gives the eccentricities, radial and lateral, inner and outer
   ring, by dash-number group. So the bearing's bands, runout and clearance
   are all on this sheet and none of them is a gap. Read it yourself as a
   spec-library event and cite the cells; the table's merged cells make the
   group boundaries easy to misread (note 3/ names the groups "-16 thru -49"
   and "-52 thru -96"), so quote the row and say which group you took -52 to
   be in. Jeff's part number has no S, so the columns are "without suffix S".
   Requirement 2 on page 3 says the G is the MIL-G-23827 grease, as he said.
3. **What places the boss across the axis.** The review found nothing does
   (`ISSUE_20261203_212966_006_places_the_mounts_seat_and_pilot_from_none_of_its_datums.md`).
   Read 212966-006 again for the callout; if it is not on the sheet, that is
   one more named gap with the feature and the sheet named, not a guess.
4. **The study's "complete" follows its rows.** A stop is complete when no row
   is a gap; the declared-gap list goes when its rows are in the table. The
   check's `excluded_terms` lists every gap row, the hub's included.
5. Rebuild into a scratch data root (never 8000). Print the totals at both
   stops before and after, the hub rows with their figures, and the count of
   terms, zeros and gaps.

## Definition of done

- The before/after table. Before, measured 2026-12-09: −7 worst ±2.1208, RSS
  ±1.0076, margin −0.1291; +72 worst ±0.6862, RSS ±0.2452. The lesson says
  how much the hub rows that derived add at each stop.
- One hub row redone by hand in the lesson, inputs printed.
- Default tier green; the two fast node tiers if a projection key changed.
- Lesson (`docs/sessions/lessons/LESSONS_20261209_the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps.md`):
  the hub rows, which stand on an unchecked agent proposal, and exactly which
  numbers each missing sheet would supply.
