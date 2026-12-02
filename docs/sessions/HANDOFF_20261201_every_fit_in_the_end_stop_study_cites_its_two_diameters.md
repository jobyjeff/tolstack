---
priority: high
depends_on: []
model: opus   # topology and spec-library authoring under cite-or-gap
hitl: false
---

# HANDOFF 2026-12-01 — every_fit_in_the_end_stop_study_cites_its_two_diameters: the values the fit rules will read, cited or named as gaps

Source: strategy session 2026-12-01 and Jeff's note `20261201T180553_55uobx`
("nearly every parameter just says 'no value'"). **Read
`docs/SCOPE_end_stop_feature_solver.md` first**; this is row S11. The study's
35 empty rows are 20 fits and 15 dimensions of bushings, bolts and bearing
races. A parallel handoff is writing the rule that turns a fit into a zone
from its two diameters (bore max minus pin min). This handoff makes sure the
two diameters, and the standard parts' own dimensions, are on the model with a
citation, or are a named gap. Baseline: trunk. Scope:
`docs/topologies/topology_vpa_end_stop_v2.json` (values, citations and notes
on existing edges and nodes; a new edge only where a diameter has no edge to
sit on), `docs/spec_library/` (parse events), `docs/tolerance_stacks/hardware_entries.json`,
crops, the tests that pin them. Do NOT touch: `tolerance_stack/` (three
parallel handoffs), `apps/`, the two `kinematic_study_*.json`, v1's topology,
the map's layout file except where a new edge needs a place, Jeff's binding
log.

**The repo's one rule binds here above all: a fastener or bearing dimension
recalled from memory is prohibited.** Every number comes from a file in
`C:\workspace\tolstack\data\inbox\specs\` or a drawing run, read tonight, with
page and table. What a sheet does not print is an **absence**; what it prints
illegibly is an **unreadable**; both are gaps with their reason.

## The rows (from `data\projections\viewer\kinematic\kinematic_studies.json`, v2 study, built 2026-12-01)

- **Pin in a bore (8) and the fastener clearance (1)**:
  `blade_root_boss_in_pitch_arm_bore`, `pitch_arm_bolt_in_link_bore`,
  `pitch_link_lower_inner_race_on_bolt`, `pitch_link_bolt_in_flanged_bushing`,
  `pitch_link_upper_inner_race_on_bolt`, `tan_link_lower_inner_race_on_mount`,
  `tan_link_bolt_in_flanged_bushing`, `tan_link_upper_inner_race_on_bolt`,
  `pitch_arm_clocking_fastener_clearance`. Each needs the bore's diameter band
  and the pin's, on the two features the fit joins.
- **Press fits (7)**: the four outer races in their links, the two flanged
  bushings in the plate, the sealed bushing in the mount. The rule gives a
  press fit no play, so what matters is that each is cited as a press fit
  (the flag note or the two diameters showing interference) and not assumed.
- **Ball joints (4)**: `pitch_link_lower_ball_joint`, `pitch_link_upper_ball_joint`,
  `tan_link_lower_ball_joint`, `tan_link_upper_ball_joint`. The bearing
  sheets (MS14101-3, MS14103-3; RBC's catalogue is in the inbox) either print
  a radial play or a no-load torque, or they do not. Record which.
- **Dimensions (14)**: the outer races' outside diameter to centre (4), the
  inner races' bore to ball (2) and face to ball (1), the bushing walls (3),
  the flanged bushing's flange thickness (1), the bolt shank between its two
  seats (1), `pitch_plate_tan_link_flanged_bushing_bore_to_seat` (1, the sheet
  gives a squareness; record it as what it is), and
  `pitch_arm_bore_to_clocking_holes` (1, already banded on 215071-C; leave it).
- Known on disk: `NAS6403-NAS6420 Rev 4`, `JB_NAS77.pdf` and the RBC NAS77
  page are in the specs inbox and not yet read into the spec library.
  **NAS8703 is not in the inbox** (Jeff has the ask); its rows are gaps naming
  that. ISO 2768-mK is not in the inbox either.
- `docs/issues/ISSUE_20261201_v2s_standard_part_rows_wait_on_rulings_the_sheets_cannot_give.md`
  and `ISSUE_20261201_v2s_open_edges_start_at_a_feature_the_drawing_does_not_datum.md`
  list what the last chain could not settle. Read both. Do not settle a ruling
  yourself: where a number needs one, the row stays a gap and the question
  goes on the list in item 3.

## Deliverables

1. **Each of the 9 clearance fits has both diameters on the model, cited**, on
   the feature that owns each (a bore's diameter on the bore, a shank's on the
   shank), as dimensions the rule table can read by following the gap edge's
   two ends. Read the sheets into the spec library first (one parse event per
   document read, with its three outcomes). The fit edge itself carries no
   typed-in clearance.
2. **Each press fit cites what makes it one.** Each ball joint cites its
   play, or records the absence.
3. **Each of the 14 dimensions is cited or is a gap with its reason**, and one
   list, `docs/sessions/lessons/RULINGS_20261202_end_stop_values.md`, holds
   every row that waits on Jeff: the row, what the sheet says (quoted), the
   options, and the one you would take. Keep it to what he must decide; a row
   an agent can close with a sheet already in the inbox is closed, not listed.
4. **Crops for every new citation are the callout, not the sheet.** Jeff, same
   note: "In many cases the 'crops' that are provided are not actually crops
   but rather screenshots of entire drawing sheets." For the rows you touch,
   the crop shows the cited row or callout with enough margin to place it. List
   the existing whole-sheet crops you find on the end-stop model's other rows
   (edge, document) in the lesson; fix them where it is the same mechanism,
   otherwise file one issue.

## Definition of done

- The lesson's table: all 35 rows, before and after (valued, cited absence,
  gap), with the document and page for each value.
- Rebuild the projections, then: the v2 study's count of rows with a value
  will not move tonight (the fit rule is not in the study yet); the **model
  grid's** count of valued dimensions does. State both, before and after.
- Tests pin each new value at its source, as this repo does. Default pytest
  green in the main checkout apart from tiers a worktree cannot run.
- On the page (`127.0.0.1:8000/tolstack/viewer/`, the v2 model's grid): each
  newly cited row opens to its crop. Three shots in the lesson's shots folder,
  read before citing.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_every_fit_in_the_end_stop_study_cites_its_two_diameters.md`):
  the table; what each sheet did not print; the whole-sheet crops found.
