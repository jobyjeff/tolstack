---
type: feature
priority: med
status: deferred
area: studies/travel between end stops
reporter: agent
audience: strategy
found_by: dispatch/docs/strategy/HANDOFF_20261122_strategy.md
strategy: docs/strategy/BRIEF_20261201_what_v2_cites_where_its_sheets_state_a_size_not_the_number_the_edge_asks_for.md
resolution: triage 2026-12-01: brief BRIEF_20261201_what_v2_cites... (question 6, adjacent; also the strategy record's needs-Jeff 110) | burndown #7 2026-12-02 (strategy): Kept as one ask. The stack half is the feature solver's composed travel (after night 2). The deflection half is row O5 of docs/SCOPE_end_stop_feature_solver.md, out of scope until Jeff pulls it in; what he is asked (ASKS_20261202_jeff_sends.md) is where the deflection number comes from: a hand calculation of his, an FEA result, or a measurement on a unit. atp-post is on hold, so nothing downstream is waiting this week. -- triage 2026-12-04: its strategy: brief BRIEF_20261201_what_v2_cites... is consumed, so treated as open; the deflection half is scope row O5 (out until Jeff pulls it in, review question O5); design for strategy; med beyond budget of 3, deferred 14d; class has no program, so a date
class: domain_rule_awaiting_strategy
defer_until: 2026-12-18
---

# The travel limit needs the stack and the deflection under gas-spring load

> **Burndown #7, 2026-12-02 (strategy).** Kept as one ask. The stack half is the feature solver's composed travel (after night 2). The deflection half is row O5 of docs/SCOPE_end_stop_feature_solver.md, out of scope until Jeff pulls it in; what he is asked (ASKS_20261202_jeff_sends.md) is where the deflection number comes from: a hand calculation of his, an FEA result, or a measurement on a unit. atp-post is on hold, so nothing downstream is waiting this week.

Jeff, 2026-11-30, asked what the actuator travel limit for S4ATS-2439 should
be (the spec says 65 mm; acceptance-test units read 64.90, 65.03, 65.07,
65.07, 65.18 and 66.81 mm against the model's 64.44 mm): "don't know yet.
need to determine based on tolerance stack but also include deflection under
gas spring load."

So the limit is an output of this repo, and it has two parts:

1. **The tolerance stack**: travel between the end stops on v2
   (`vpa_end_stop_v2_travel_between_end_stops`), which the 11-30 chain is
   filling with cited values.
2. **Deflection under the gas spring's load**: the mounts and the stops move
   under load, so the travel a unit shows on the stand is the stack's travel
   plus that deflection. Nothing in the model carries a load or a stiffness
   today. On 2026-11-19 the gas-spring mount's compliance was put at about
   1 mm, from memory, not from a source.

What a strategy session has to decide before this is a handoff: where the
deflection comes from (a hand calculation Jeff supplies, an FEA result, or a
measurement on a unit), whether it is a term of the study with a band or a
separate line beside the stack's result, and what the page shows atp-post so
its travel check reads a limit with a tolerance instead of a bare 65 mm.

Until then atp-post keeps flagging travel over 65 mm as it does today
(`C:\workspace\atp-post\docs\issues\ISSUE_20261001_two_live_flags_now_rest_on_readings_only_the_ats_owner_can_settle.md`).
