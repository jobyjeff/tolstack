---
type: bug
priority: med
status: resolved
area: tests
reporter: agent
found_by: docs/sessions/HANDOFF_20261201_a_features_deviation_reaches_every_joint_on_its_body.md
handoff: docs/sessions/HANDOFF_20261202_a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click.md
class: checkout_dependent_red
resolution: triaged 2026-12-02 (triage): one class-scoped handoff for the four [real] readers of the shared projections -- handoff completed 2026-12-02 -- closed automatically by dispatch when handoff `a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click` moved to completed/; not independently verified.
---

# A `[real]` test turns the suite red when Jeff accepts the lug's binding

`tests/test_body_propagation.py::test_real_the_lug_waits_on_its_binding` asserts
two things about `pitch_plate_link_flanged_bushing_height`: the edge is a
`no_frame` gap, and its first-cut contribution is 0.15554689. Both are read off
the main checkout's live data (`frames.json`, `kinematic_studies.json`). Its
docstring and the addendum on
`ISSUE_20261023_bind_the_pitch_plate_link_hole_in_the_annotator.md` say it is
*meant* to go red when Jeff accepts proposal event 0128. The red is the cue to
move the lesson's hand case to the lug.

The red does not land on the session that moves the hand case. It lands on
whichever branch next runs `pytest -q` after Jeff clicks Accept and the frames
rebuild, and that session's diff has nothing to do with it. This is the
canonical "a test bound to … a count live data can change" class. Jeff's
ordinary use of the annotator would break an unrelated agent's suite.

**Fix shape.** Keep the cue and drop the red. For example:

- skip with a message naming the follow-up once the edge is derived; or
- assert only that the edge is derived **or** a `no_frame` gap, and file the
  hand-case move as the follow-up this issue already is.

The hand-case move itself belongs on
`ISSUE_20261023_bind_the_pitch_plate_link_hole_in_the_annotator.md`, which
already names it.
