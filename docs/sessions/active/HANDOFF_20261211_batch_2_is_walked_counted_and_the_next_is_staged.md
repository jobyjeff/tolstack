---
priority: high
depends_on: [four_more_drawings_are_linked_to_their_parsed_callouts, the_grid_is_the_checklist, a_projection_reads_stale_when_a_linked_drawing_is_re_exported]
model: fable
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — batch_2_is_walked_counted_and_the_next_is_staged: use the page as Jeff does, re-measure the count, report, and stage batch 3

Source: Jeff's forge note `20261210T143025_hu14bf` (2026-12-10): "maybe we should
chain a Fable orchestrator at the end of each tranche/cluster of handoffs, who
reviews the results, gives a status update, proposes a path forward, and then
writes the next batch of handoffs (with another orchestrator/reviewer at the
end). Given that it usually takes me about 5 minutes of poking around to realize
that it is nowhere near done, it seems like a Fable agent would be able to come
to the same conclusion without my input, and then could come back to me for a
live test when they are confident it is actually ready/done." Baseline:
`integration` with batch 2 merged: `the_fresh_reads_sure_findings_are_entered_in_the_model`,
`four_open_rows_close_on_what_is_already_in_hand`, `the_pitch_plate_is_worked_down_the_hit_list`,
`the_last_three_bodies_are_worked_down_the_hit_list`,
`four_more_drawings_are_linked_to_their_parsed_callouts`,
`the_small_findings_of_the_batch_1_walk_are_fixed` and
`a_projection_reads_stale_when_a_linked_drawing_is_re_exported`, and the two
the strategy session of 2026-12-11 added: `the_blade_root_is_a_line_through_its_two_bearings`
(lane A, between the pitch plate and the last three bodies; 13 of the 20 open
rows) and `the_grid_is_the_checklist` (lane B, after the small findings; Jeff's
12-10 ruling that the hit-list and the grid are one surface, which batch 1's
reviewer did not stage). Batch 1's reviewer
staged them on 2026-12-11 (`docs/sessions/reviews/REVIEW_20261211_batch_1.md`, the count
291 → 192; read it first). Scope: one
review page with shots, `docs/PLAN_many_streams.md` (State cells, the acceptance
table's status column, one new row of the count), new handoffs in this repo's
sessions root, issues. You change no code.

## Read first

`docs/PLAN_many_streams.md`, all of it. It is the plan of record: nine links, the
acceptance list, the count, and the rules of this loop. You may not change a
link, an acceptance line or a rule.

## Why you exist

Three strategy sessions read review pages that checked the study's arithmetic,
told Jeff the work was nearly finished, and were wrong each time. On 2026-12-10
he found, in five minutes on the page: rows reading "being built", a feature
showing another callout as its picture, lit edges that joined nothing, and two
buttons that did nothing. Every one of those was on the page while its handoff's
tests were green. Batch 1's reviewer found nine more in ten minutes
(`ISSUE_20261211_small_findings_of_the_batch_1_walk.md`). Your job is to be the
five minutes.

## Deliverables

1. **Serve the merged tree and use it.** Build the projections from
   `integration` into a scratch copy of the data and serve that tree on a spare
   port, as `the_walk_reads_the_closing_study` and batch 1's reviewer did (its lesson,
   `LESSONS_20261211_batch_1_is_walked_counted_and_the_next_is_staged.md`, has the
   commands and the driver). Never serve, rebuild or write port 8000's data, and never write
   Jeff's binding log: print the digest of
   `C:\workspace\tolstack\data\inbox\feature-identity\` before and after.
2. **Walk the acceptance list, A1 to A8, on that page.** For each line: do what
   a person would do (click, hover, scroll, switch study, open a form), look at
   the result with vision, and record pass or fail with one screenshot. A line
   you could not look at is "not looked at", never a pass. Do not take a
   handoff's lesson or tests as evidence for a line.
3. **Then ten minutes off the list.** Use the page with no script: click what a
   new reader would click, in both models and every study. Write down everything
   that is broken, confusing, slow, or says something untrue, each with a
   screenshot. This part has no pass mark; an empty list needs a sentence
   saying what you tried.
4. **Re-measure the count** exactly as the plan defines it (open rows of "Blade
   pitch at the end stops", hit-list lines not signed, acceptance lines failing)
   and add the row to the plan's table. If it went up, say so in the first line
   of the review and say why.
5. **Measure the rate** from this batch's lessons: lines signed per agent hour,
   corrections per hundred lines, rows closed, wall-clock hours of the batch and
   where they went. Arithmetic on these is allowed and is labelled arithmetic.
   You give no estimate of your own and never write that a batch is the last,
   that the work is closing, or that it is nearly done.
6. **The review page**, `docs/sessions/reviews/REVIEW_<date>_batch_2.md`, read by
   Jeff. First line: the count, last time and now. Then one table: the eight
   acceptance lines, pass, fail or not looked at, each with its picture. Then
   the off-list findings, a picture each. Then the count's history and the rate.
   Then "not looked at". Long reasoning and arithmetic collapsed. No sentence
   that explains the page. Give the deep link for anything Jeff should open.
7. **Update the plan**: the State column of the nine links and the acceptance
   table's status, each as measured today. Nothing else in that file.
8. **Stage batch 3 in this repo**, unless a stop rule below applies. Start every
   handoff from `C:\workspace\dispatch\docs\strategy\HANDOFF_TEMPLATE.md` (read
   it; never model one on an existing handoff). Each is self-contained, carries
   `model:` by the template's rubric (opus for anything in `apps/` or a topology
   file, this repo's standing rule), names its scope and what it must not touch,
   and gives a definition of done seen on the served page. Chain handoffs that
   edit the same files; let disjoint ones run side by side. What goes in, in
   this order:
   - every acceptance line that failed today and every off-list finding that is
     a defect;
   - the findings of the whole-model read that need a change (its issues);
   - the next slices of the hit-list, sized from the measured rate so each fits
     one session;
   - the study's open rows, only where the rule or ruling they wait on exists
     (Jeff's answers, if he gave them, are recorded in the plan or the scope
     doc; never guess one);
   - the issues the 2026-12-11 backlog burndown routed to batch 3, each read
     in full first (its `## Strategy disposition` section says why):
     `ISSUE_20261209_the_piston_body_rows_read_their_tilt_off_the_top_face_and_the_sheets_parallelisms_are_carried_by_no_edge.md`
     (a wrong number: the composed −7 worst case is overstated by about
     0.115 deg; its option (b));
     `ISSUE_20261119_a_hover_waits_behind_the_pane_opening_its_model_before_the_scene_lights_it.md`
     (the pane's opening queue: a hover lights nothing and a tree right-click
     shows nothing while the pane loads; takes
     `ISSUE_20261105_3d_pane_follows_selection_suite_flakes_under_the_witness_runner.md`
     and `ISSUE_20261119_the_first_write_of_a_page_still_opens_every_event_file_to_find_the_next_seq.md`
     with it);
     `ISSUE_20260930_a_valueless_structural_edge_is_invisible_to_the_gap_list.md`
     (v2's open structural edges read "DERIVED" on the page and are missing
     from the gap list);
     `ISSUE_20261202_design_a_ruled_rows_preview_prints_a_lessons_file_name_and_spec_event_ids.md`
     (internal names on the page);
     `ISSUE_20261110_rebuild_projections_cannot_run_from_a_worktree_so_a_handoff_cannot_prove_a_projection_input_change.md`
     (the rebuild script takes a data root, so no handoff composes a scratch
     build by hand);
   - then, if the above is small: edges coloured by contribution and animated
     with the mechanism, and a picture of each bound face in the preview pane
     (both Jeff's, 2026-12-10).
   The batch ends with `batch_3_is_walked_counted_and_the_next_is_staged`: this
   handoff's text with the batch number and the baseline list changed, and
   `depends_on` naming the ends of batch 3's chains.
   Write the files into the main checkout's sessions root
   (`C:\workspace\tolstack\docs\sessions\`) and commit them there, and only
   there: never on your branch as well, or the batch merge brings a second
   copy back to the staged root after the first has run. The worktree guard
   lets this through since 2026-12-11 (dispatch `9aa2cfbe`) in exactly this
   form, each file named, no glob, no other flag:
   `git -C C:\workspace\tolstack add docs/sessions/HANDOFF_<a>.md docs/sessions/HANDOFF_<b>.md`
   then `git -C C:\workspace\tolstack commit -m "<one line>"`. It refuses an
   add of anything else and a commit that would hold anything else; the server
   commits to that checkout too, so never amend and never reset. If it still
   refuses, say what you ran in the lesson and file an issue with
   `audience: strategy`; then, and only then, commit them on your branch.
   **Every batch 3 handoff that waits on nothing else names this handoff in
   its `depends_on`** (`batch_2_is_walked_counted_and_the_next_is_staged`).
   The chain launches a staged handoff once a handoff it names has completed,
   so batch 3 starts by itself when your review is merged, and not before your
   review page and issues are on `integration`. A handoff with an empty
   `depends_on` waits for Jeff's click.
9. **Work for another repo is an issue**, `audience: strategy`, with the handoff
   you would have written as its body. You stage nothing outside this repo.

## Stop rules (the plan's)

Do not stage batch 3, and file one issue with `needs: jeff` saying which rule
fired and what you would ask him, when: the acceptance list passes (he tests it
live); or this is the second batch running whose count did not fall (batch 1's
fell, 291 → 192, so this rule cannot fire for you; it fires for batch 3's reviewer
if neither batch 2 nor batch 3 lowers the count); or this would be the fourth
batch since he last answered (he answered on 2026-12-10; batch 3 would be the
third without him, batch 4 the fourth).

## Definition of done

- The review page exists with the count in its first line and a picture for
  every acceptance line and finding.
- The plan's count table has today's row; its State and status cells are
  today's.
- Batch 3 is staged and committed with its own closing reviewer, every handoff's
  frontmatter parses
  (`C:\workspace\dispatch\.venv\Scripts\python.exe -c "from dispatch.lifecycle import parse_frontmatter"`
  over each file; print what it returns), every `depends_on` names a real slug;
  or the stop issue is filed.
- No tracked file outside `docs/` changed; the two fast node tiers ran.
- Lesson: what the off-list ten minutes found that no acceptance line would
  have, and one change you would make to the acceptance list (for the strategy
  session; you do not make it).
