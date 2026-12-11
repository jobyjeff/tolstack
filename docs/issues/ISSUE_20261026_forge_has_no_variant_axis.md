---
type: feature
priority: med
status: deferred
area: topology/tags
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261026_bodies_and_studies_carry_forge_tags.md
defer_until: 2026-12-24
resolution: deferred 2026-10-27 (triage) -- med beyond BUDGET=3; needs: jeff demoted (a decide question, fails the two-part test) -> audience: strategy | woke 2026-11-10 -- date trigger passed; re-triage | deferred 2026-11-10 (triage) -- med beyond BUDGET=3 | woke 2026-11-25 -- date trigger passed; re-triage | deferred 2026-11-25 (triage) -- med beyond BUDGET=3 | woke 2026-12-10 -- date trigger passed; re-triage | re-deferred (triage 2026-12-10): med beyond the 3-handoff budget
class: forge_identity_axis_missing
---

# forge's identity.toml has no axis for "variant"

forge declares `component` (single), `purpose` (multi) and `phase` (multi). None
fits "gas-spring vs hydraulic-brake": `component` is single-valued and already
carries the propeller subsystem on every body; `variant-of` exists only as a
*relation*, not an axis.

Until it is answered, `tolerance_stack/topology.py` accepts `variant` as the one
provisional axis (`PROVISIONAL_AXES`) and the model tags `gas_spring` / `hydraulic_brake`
bodies and the two gas-spring studies with it. Options: add a `variant` axis in
forge (recommended: single-valued), or express it as `variant-of` edges and
derive the tag. Once decided, empty or rename `PROVISIONAL_AXES`/`VARIANT_AXIS`
and re-tag the model.

## Strategy disposition, 2026-12-11 (burndown #8)

Kept: a registry edit, so a strategy session's (a single-valued `variant` axis in forge's identity.toml), then a small tolstack chore. Not done on 2026-12-11.
