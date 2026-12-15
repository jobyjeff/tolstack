---
type: bug
priority: med
status: resolved
area: contact-suggestions
reporter: agent
found_by: docs/sessions/HANDOFF_20261212_the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement.md
handoff: docs/sessions/HANDOFF_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md
resolution: 10d0cf2a pins hub_blade1_inboard_bearing_shoulder in V2_NODES_WITH_NOTHING -- the 212475-003 race is solid 49 of the hub's own mesh; the clamp seat and the bolt head seat are still empty (the two-line list was pytest's truncated repr)
---

# v2's contact suggestions, rebuilt from today's data, no longer match the pinned empty seats

`tests/test_contact_suggestions.py::test_real_v2s_seats_and_patterns_have_faces_but_the_two_named`
pins the v2 shared nodes that have no contact faces (`V2_NODES_WITH_NOTHING`:
`tan_link_upper_inner_race_flange_seat`, `tan_link_upper_inner_race_clamp_seat`,
`pitch_arm_bolt_head_seat`). On 2026-12-13 a projection was rebuilt by
`scripts/rebuild_projections.ps1 -Tree <worktree> -DataRoot <scratch>`. The
scratch root was copied from the main checkout's `data/` that day. The nodes
with nothing on it are:

```
hub_blade1_inboard_bearing_shoulder  -- both parts are one 3D model at one place; its faces are not compared with ea...
tan_link_upper_inner_race_flange_seat -- the parts meet, but no pair of faces passes the margins
```

So `hub_blade1_inboard_bearing_shoulder` is newly empty. Its note says its two
parts are one 3D model, so a mesh alias or an occurrence changed in the data.
`tan_link_upper_inner_race_clamp_seat` and `pitch_arm_bolt_head_seat` now have
faces.

The same day's default-tier run against the main checkout's own
`contact_suggestions.json` (built by master on 2026-12-11) did not fail it. That
run did not record whether the test passed or was skipped as stale. The
difference points at the data since then, not at code. The branch that found it,
`the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement`, changes
none of the modules `scripts/build_contact_suggestions.py` imports. It would go
red on the next batch merge's rebuild.

**To do:** read why the shoulder's two parts became one model. That is the real
question: was it a mesh alias in `docs/topologies/part_mesh_aliases.json`, or a
newly installed mesh? Then either repin `V2_NODES_WITH_NOTHING` with the reason
(the test's comment has the shape), or fix the data. The scratch root
`C:\workspace\tolstack\data\scratch\sfp` holds the rebuilt projection until it
is cleaned up.

**2026-12-14 (triage sweep):** reproduced on the batch-merge candidate and on trunk after the merge (`338cf1d3`), merged past as a known red. Fix staged: `docs/sessions/HANDOFF_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md`.

## 2026-12-14 triage sweep

Triaged into the_blade_chains_new_v2_rows_turn_three_real_checks_red (staged by this sweep's merge worker).

**2026-12-14 (resolved, the_blade_chains_new_v2_rows_turn_three_real_checks_red, `10d0cf2a`):** the shoulder's two parts really are one 3D model: `part_mesh_aliases.json` maps the hub and the 212475-003 race to the hub assembly's 214373-002 mesh (solid 0 and solid 49), at the hub's one place, and no 212475-003 mesh is installed. It joins the pin. `tan_link_upper_inner_race_clamp_seat` and `pitch_arm_bolt_head_seat` did **not** gain faces: they are empty on every rebuilt projection (this branch's, `sfp`, and the main checkout's post-merge build). The list above is pytest's repr truncated in the middle (`...ea...es the margins` hides the two middle entries). On a projection rebuilt from `10d0cf2a`, `tests/test_contact_suggestions.py` gives 25 passed. Lesson: `docs/sessions/lessons/LESSONS_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md`.
