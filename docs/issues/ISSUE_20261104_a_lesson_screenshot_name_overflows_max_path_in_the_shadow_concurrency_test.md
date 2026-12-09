---
type: bug
priority: low
status: deferred
area: tests / mutation-witness shadow
reporter: agent
class: unbounded_path_length
found_by: docs/sessions/reviews/REVIEW_20261103_coaxial_ends_share_one_3d_node.md
defer_until: 2027-01-07
resolution: triage 2026-11-05: low deferred by default (30d; class row has no program, so a date) | woke 2026-12-08 -- date trigger passed; re-triaged (triage 2026-12-08): low, no new evidence; 30 days
---

# A lesson screenshot's name overflows MAX_PATH in the shadow-concurrency test

`tests/test_mutation_witness_shadow_concurrency.py::test_two_different_repo_roots_both_still_succeed`
copies the tree into pytest's temp directory. On 2026-11-04 the copy failed:
`shutil.Error ... [WinError 3] The system cannot find the path specified`. It
failed on two files that `4c0b7c62` (`every_study_opens_in_3d_showing_only_its_parts`,
already on `integration`) put at the top of `docs/sessions/lessons/`:

- `LESSONS_20261103_every_study_opens_in_3d_showing_only_its_parts_5_switch_back_to_the_kinematic_study_pane_already_open.png`
- `LESSONS_20261103_every_study_opens_in_3d_showing_only_its_parts_6_switch_to_the_cotter_hole_study_pane_already_open.png`

The destination path came to **263 characters**:
`...\pytest-of-jeff.cortes\pytest-12590\test_two_different_repo_roots_0\second_repo\docs\sessions\lessons\<name>`.
That is over Windows' 260 limit. The same test passed in a full run earlier
the same day, so whether it fails depends on the length of pytest's run
counter.

The shots also break the lessons convention, which puts screenshots under
`docs/sessions/lessons/shots/<slug>/`. Moving the two files there shortens
the path. A guard on the longest tracked path would keep this from coming
back.

## Recurrence 2026-11-10 (handoff the_gas_spring_mount_sits_on_the_tan_link_mount_in_the_end_stop_model)

`tests/test_mutation_witness_shadow_concurrency.py::test_two_different_repo_roots_both_still_succeed`
was red from the worktree at basetemp `pytest-13373`, on the same two
`LESSONS_20261103_every_study_opens_in_3d_…_pane_already_open.png` files
(`[WinError 3]`). It was green in two full runs earlier the same day. It
depends on how many digits pytest's temp counter has, not on the change
under test.
