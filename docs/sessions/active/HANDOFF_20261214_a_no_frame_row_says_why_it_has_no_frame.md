---
priority: med
depends_on: [the_blade_chains_new_v2_rows_turn_three_real_checks_red]   # both edit the study's one-page sheet (apps/viewer/views/kinematic.js): that handoff re-fits it to one page, this one changes its "wait on a surface being bound" column; fitting first avoids fitting twice
model: sonnet
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-14 — a_no_frame_row_says_why_it_has_no_frame: an open row with no frame names its own reason on the page

Source: the 2026-12-14 triage sweep (`dispatch/docs/sessions/lessons/LESSONS_20261214_triage_sweep.md`),
from `docs/issues/ISSUE_20261212_two_new_open_rows_say_on_the_page_what_they_do_not_wait_on.md`
(med; filed by the review of `two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap`,
with a 2026-12-13 addendum from batch 3's walk). Item 3 of "What batch 4 would hold" in
`docs/sessions/reviews/REVIEW_20261213_batch_3.md` names this work. Baseline: trunk with
`the_blade_chains_new_v2_rows_turn_three_real_checks_red` merged. Scope: the gap vocabulary
(`tolerance_stack/zone_rules.py` `GAP_REASONS`, `_why_no_frame` and the `no_frame` writers;
`tolerance_stack/body_propagation.py` `PROPAGATION_GAP_REASONS` only if a word belongs there), the
regenerated `apps/viewer/vocab.gen.js`, the kinematic page's reason table, state line and one-page
sheet (`apps/viewer/views/kinematic.js`), the Preview's state line, their tests (`apps/viewer/tests.js`
pins "its surface is not bound" at about lines 9911-9962) and witness specs. Do NOT touch a topology
file, any binding or sign-off event, the map layout, or the grid's columns
(`the_page_says_it_in_the_readers_words`' rework owns those and is not staged).

## Deliverables

1. **A frame miss names its own reason.** Every `no_frame` row reads "waits on your tick · its
   surface is not bound" today, and the header counts it among "your tick". That sentence was true
   when every `no_frame` came from `_why_no_frame` (no binding, no mate). Three rows on
   `vpa_end_stop_v2_blade_pitch_at_the_stops` now stop for other reasons:
   - `blade_root_boss_to_inboard_bearing_race` and `blade_inboard_bearing_outer_race_od_to_raceway`
     (`profile_radial`, written by `zone_rules._profile_radial`): the race **is** bound, but off
     its axis ("its axis is 73.4 deg off it and its centre 168.9 mm from it"). The callout table
     under it reads "bound by Jeff", contradicting the state line.
   - `pitch_arm_bolt_shank_race_to_far_tab`: the far-tab station has no fit, and the bolt
     (`bolt_nas8703du8`) has no mesh of its own, so no tick of Jeff's can close it.

   Give each its own gap word (suggested: `frame_off_axis` for bound-but-not-coaxial;
   `no_mesh` or `no_fit_at_station` for the bolt; choose and record why), with a sentence that is
   true, in `zone_rules.GAP_REASONS`, regenerated into `vocab.gen.js`. Only a row that a tick of
   Jeff's can close is counted under "your tick"; the bolt row is counted with what it waits on.
   Sites: the kinematic page's state line and its hover, the header's open-count breakdown, the
   Preview's state line, and the one-page sheet's "N rows wait on a surface being bound" column
   (which must follow the new words). Leave the absent-binding branch's sentence as it is.
2. **The clocking row says what it waits on where it is read.**
   `hub_main_bearing_bore_to_tan_link_mount_fasteners` reads "being built · no rule for this
   callout yet"; the words naming what it waits on (the pattern's clocking, from datum C, which v2
   does not draw) are only in the cell's `title`. Show the detail's first clause on the state line
   wherever a `no_rule` row carries one (on the page and on the sheet), or give it a word of its
   own; say which and why in the lesson.

## Definition of done

- Rebuild the projections into a scratch data root from your tree
  (`scripts/rebuild_projections.ps1 -Tree <worktree> -DataRoot <scratch>`). On
  `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops` served from it: the three rows above and
  the clocking row each read their own reason on the state line, in the Preview and on the sheet;
  the header's "your tick" count is the number of rows a tick can close (print before and after).
  Shots in `docs/sessions/lessons/shots/a_no_frame_row_says_why_it_has_no_frame/` at 1900 x 1150.
- The sheet still prints on one landscape letter page:
  `node scripts/run_viewer_browser_tests.mjs --repo <scratch> --only "the study's one sheet"` green;
  `--only "kinematic study page"` green.
- `tests/test_js_vocabulary_is_generated.py` green after regenerating; default pytest tier green
  apart from known worktree-only reds; both fast node tiers; the witness runner `--only` for any
  guard you touch.
- Close the source issue with a `resolution:` naming the commit.
- Lesson (`docs/sessions/lessons/LESSONS_20261214_a_no_frame_row_says_why_it_has_no_frame.md`):
  the words chosen and the alternative rejected; every `no_frame` and `no_rule` row on both models
  with its reason before and after.
