---
type: bug
priority: low
status: deferred
area: tests
reporter: agent
found_by: docs/sessions/HANDOFF_20261130_the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs.md
defer_until: 2026-12-31
class: unbounded_path_length
resolution: triage 2026-12-01: low, deferred by default 30 days
---

# A long handoff slug puts a cited lesson past MAX_PATH in the worktree suite

`tests/test_mutation_witnesses.py::test_the_issue_each_mutation_cites_is_in_the_tree`
fails in the worktree
`C:\workspace\tolstack-worktrees\the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs`
(a 144-character root):

    annotate__an-action-s-looks-the-parts-it-is-about-keep-their-resti__79a28e3b.json: cites
    docs/sessions/lessons/LESSONS_20261112_hover_and_select_light_the_same_things_on_all_four_surfaces_and_nothing_goes_opaque.md,
    which is not in the tree

The file is tracked (`git ls-files` finds it). Its absolute path from this
worktree is 261 characters, one past Windows' MAX_PATH, so `Path.exists()`
answers False. A review worktree (`<slug>-review`) is longer still. In the main
checkout the test is green.

The same class as `ISSUE_20261104_a_lesson_screenshot_name_overflows_max_path_in_the_shadow_concurrency_test.md`.
That site is a screenshot name; this one is a slug plus a lesson name.

Fix options: have `cited_file_exists` fall back to `git ls-files --error-unmatch` (or
the `\\?\` prefix) when the joined path is over 259 characters; or cap the
length of a handoff slug that dispatch accepts.

## Addendum 2026-12-01 (review)

Second sighting, from the review worktree (the same slug plus `-review`, a
143-character root): the same test failed on a different cited lesson,
`annotate__a-saved-folder-the-browser-never-answers-about-both-apps__abf1b1d5.json`
citing `docs/sessions/lessons/LESSONS_20261130_the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder.md`
(tracked; 143 + 1 + 122 = 266 characters). Which lesson trips depends on the root's length, so a fix that
shortens one cited path only moves the failure.

## Sighting 2026-12-13 (review of `a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`)

Review worktree root `C:\workspace\tolstack-worktrees\a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived-review`
(the longest slug yet). `tests/test_mutation_witnesses.py::test_the_issue_each_mutation_cites_is_in_the_tree`
failed on `browser__the-annotate-pane-s-mock-browser-check-passes-in-full-ev__43e290e5.json`,
citing `docs/issues/ISSUE_20261130_the_annotate_run_browser_check_mock_passes_fail_on_text_the_app_has_moved_past_and_two_real_suites_still_read_live_log_state.md`
— tracked and present; the full path is 264 characters. Environment, not the diff.
