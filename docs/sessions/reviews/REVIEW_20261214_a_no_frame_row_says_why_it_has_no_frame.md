---
type: review
handoff: docs/sessions/active/HANDOFF_20261214_a_no_frame_row_says_why_it_has_no_frame.md
reviewer: agent
date: 2026-12-14
verdict: APPROVE
blockers: 0
---

# Review — a_no_frame_row_says_why_it_has_no_frame

## Verified
- Merged `handoff/a_no_frame_row_says_why_it_has_no_frame` into the review branch; clean merge, no conflicts.
- Diff read in full: `zone_rules.GAP_REASONS` gains `no_mesh` and `frame_off_axis`; `_no_frame_reason(record)` derives `no_mesh` from the frames record's own reason at every `no_frame` writer; the `coaxial_miss` branch writes `frame_off_axis`; `no_clocking_rule` is added to `PROPAGATION_GAP_REASONS` and written by the unread-clocking gap. `no_frame` keeps its sentence for the absent-binding branch.
- `vocab.gen.js` regenerated; `tests/test_js_vocabulary_is_generated.py` green.
- Viewer: new `mesh` open-group ("a part's mesh"), `frame_off_axis` stays under "your tick", `no_clocking_rule` under "being built"; the sheet column follows. Header count goes 3 -> 2 "your tick" (lesson table).
- Ran here: pytest on test_zone_rules, test_body_propagation, test_js_vocabulary_is_generated, test_kinematic (383 passed, 18 skipped); viewer fast node tier 557/557.
- Enrolment: one new guard with its mutation spec; `guard_enumeration.mjs` pin bumped 660 -> 661.
- Source issue resolved; lesson lists words chosen, alternatives rejected, and every row before/after.

## Not re-run by me
Browser tier and witness runner (author's lesson records the sheet 11/11 and kinematic page 22/22 and the new guard 2/2 witnessed against a scratch root). The change touches only reason words and tables, so I did not repeat the ~20 min scratch rebuild.

## Findings
None blocking. Nit: a few edited comments/README lines run long; no action.
