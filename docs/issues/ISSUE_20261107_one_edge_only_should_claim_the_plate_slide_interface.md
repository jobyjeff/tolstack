---
type: chore
priority: low
status: deferred
class: one_fact_written_twice
area: topology/interface
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261106_the_kinematic_study_reads_the_republished_sweep_and_its_checks_match_by_id.md
resolution: triage 2026-11-08: low, default 30-day defer | defer_until backfilled 2026-11-15 (triage) -- the 11-08 sweep deferred without a trigger, so it could never wake | woke 2026-12-08 -- date trigger passed; re-triaged (triage 2026-12-08): low, no new evidence; 30 days
defer_until: 2027-01-07
---

# Two edges still carry `cylindrical_slide`: the real slide and the hub coaxiality

Linkage asked that only `pitch_plate_slide_bushings_to_piston_body` claim to be the plate slide. `hub_to_pitch_plate_spindle_coaxiality` still has `interface: cylindrical_slide` because `AXIS_INTERFACES` in `tolerance_stack/interface_contact.py` judges an edge as axes by that word, and `test_real_the_hub_and_pitch_plate_coaxiality_is_judged_as_axes`, the annotate and browser suites depend on it.

Option: add a separate interface word for an axis-to-axis comparison, move `AXIS_INTERFACES` to it, and change the coaxiality edge. It touches the vocabulary (`INTERFACE_KINDS`, generated JS, glyphs). Recommendation: do it only if the hub edge reading as a slide confuses a reader; otherwise leave.

## Strategy disposition, 2026-12-11 (burndown #8)

Batch 2's `the_fresh_reads_sure_findings_are_entered_in_the_model`, deliverable 5, re-notes this v1 edge as no joint. Close when it lands.
