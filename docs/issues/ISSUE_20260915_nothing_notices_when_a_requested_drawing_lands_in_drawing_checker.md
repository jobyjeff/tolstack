---
type: feature
priority: med
status: resolved
area: spec_library
audience: strategy
reporter: agent
found_by: docs/sessions/active/HANDOFF_20260915_stack_fable_audit.md
strategy: docs/strategy/BRIEF_20260916_drawing_arrival_gap_join.md
needs: agent
resolution: an_open_dimension_says_where_its_drawing_stands (merged 2026-11-21, d77b2e19) gives every open dimension its drawing_status -- read in drawing-checker, read under another dash, not read, or no drawing -- on the grid row and the Preview, which is what this asked for (its brief was consumed into that handoff); triage 2026-11-21
---

# Nothing notices when a drawing a gap is waiting on lands in drawing-checker

The 2026-09-15 audit answered two operator-gated questions from drawings that
had been **sitting extracted in drawing-checker for weeks with nothing
noticing**:

- `212956-005-A` (run `20260904_184233`, eleven days old) — its parts list
  names both link eye bearings (MS14103-3 + MS14101-3), the exact fact the
  handoff queued an export request for.
- `215177-A` (run `20260813_180719`, a month old) — its parts list names
  NAS77A3-015A / NAS77A4-015A, closing the flanged-bushing identity that
  tan_link's elements carried as a wrong candidate (214936-002) the whole time.

This is the same defect class `spec_pile_gap_join` fixed for
`data/inbox/specs/` on 2026-08-13 ("nothing in the repo noticed that a new
document had made an existing gap closable"), one directory over:
`tests/debug_report_spec_pile_gaps.py` joins gaps against the spec pile but
not against **drawing-checker's runs/inbox**, where part drawings and
assembly extractions land. Gap texts name drawing numbers
(`213862-002`, `214943-002`, `214820-002`, ...) that a join could match
against run directories and inbox filenames the same range-aware way.

Needs design rather than a straight fix (hence `audience: strategy`): the
join crosses a repo boundary (read-only, main-checkout-only, like the
existing snapshot tooling), and the matching key is a drawing number embedded
in free gap prose — the spec-pile join solved the same shape for standards,
so the question is whether to extend that tool or grow a sibling.

## Addendum 2026-12-01 (handoff v2_cites_the_sheets_already_read)

Another instance: 214820-002 landed in drawing-checker's inbox on 2026-11-30
(run `20261130_161352_214820-002_A.1_…`, sha256 `2d6fdedd…5742`). v2's two
straight-bushing walls now cite it. v1's
`stack_pitch_link_to_pitch_plate.json` element `bushing_214820` still says
"The 214820-002 part drawing is not in this repo and never has been" and
stays `untraced` on Jeff's 2026-09-15 reading of 4.76 +0.00/-0.13. The sheet
prints that same band (zone E6), so the export can now be established and the
element traced. The crop builder prints the stale reason on every rebuild.
