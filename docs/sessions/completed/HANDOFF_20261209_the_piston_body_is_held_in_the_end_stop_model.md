---
priority: high
depends_on: [four_rules_derive_the_rows_that_wait_on_no_one]
model: opus   # topology authoring: which part holds which, cited
hitl: false
---

# HANDOFF 2026-12-09 — the_piston_body_is_held_in_the_end_stop_model: two stop rows are unreached because nothing in the model holds the piston body

Source: strategy session 2026-12-09, night 3 of the feature solver
(`docs/SCOPE_end_stop_feature_solver.md`). Two of the 16 rows the composed
study leaves open (study `vpa_end_stop_v2_blade_pitch_at_the_stops`, trunk,
built 2026-12-09T03:54Z) stop as `unreached`:

| row | callout | first cut, −7 / +72 | detail printed today |
|---|---|---|---|
| `piston_body_flange_to_top` | ±0.1 | 0.1728 / 0.1249 | "no path in vpa_pitch_linkage reaches piston_body_top_face, piston_body_plate_flange from pitch_plate's root: the part it is on is held by nothing that model draws" |
| `piston_body_shoulder_to_top` | 5.00 ±0.05 | 0.0864 / 0.0624 | the same, for `piston_body_top_face`, `piston_body_head_seat` |

They are rows of the older model (`vpa_pitch_linkage`), which never attaches
the piston body to the plate. The 2026-12-02 burndown decided the piston
body's edges are rooted "only if a composed row waits on it". Two do.

Baseline: `integration` with the handoff in `depends_on` merged. Scope: the
end-stop model's authored topology (`topology_vpa_end_stop_v2.json` and its
study file), the tests that read them, `docs/DAG_TOPOLOGY.md` if a statement
there changes. Do NOT touch `apps/`, Jeff's binding log, or the solver rules
(`tolerance_stack/feature_dof.py`, `body_propagation.py`), except a fix the
two rows cannot derive without, named in the lesson.

## Deliverables

1. **Author how the piston body is held**, in the end-stop model, from the
   drawings and the meshes: its seat on the plate (Jeff's 0158 bound the
   piston body's side of `piston_body_plate_flange_seat`; the plate's side
   stands on proposal 0127), and whatever locates it across the axis. Every
   edge cites its callout or is a named gap. Nothing is invented: a fit with
   no drawing in `C:\workspace\drawing-checker\data\inbox\drawings\` or
   `C:\workspace\tolstack\data\inbox\specs\` is a gap with the document named.
2. **The two rows move onto the end-stop model's own faces**, so each stop's
   chain reaches them, and they derive as shift and tilt like the other stop
   rows (`each_stop_is_a_contact_between_two_faces` is the pattern).
3. **Any piston-body surface the two rows need that is unbound gets a
   proposal** through `scripts/propose_bindings.py`, at the confidence the
   mesh supports. You never accept, unbind or edit an event in
   `C:\workspace\tolstack\data\inbox\feature-identity\`.
4. Rebuild into a scratch data root (never 8000) and print the two rows before
   and after at both stops beside their first cut.

## Definition of done

- Both rows are terms, or each is a gap whose reason names one document or one
  click, with the before/after table in the lesson.
- If a row derives, its figure is compared with the first cut; a difference
  over 5% is explained in one line.
- Default tier green; the map (`apps/viewer/topology.html`, end-stop model)
  still draws: one screenshot of the piston body's box and its new pins,
  looked at after it was made. No `apps/` code change.
- Lesson (`docs/sessions/lessons/LESSONS_20261209_the_piston_body_is_held_in_the_end_stop_model.md`):
  what holds the piston body, with each citation, and what you could not cite.
