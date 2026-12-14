---
priority: high
depends_on: [v1_is_worked_down_the_hit_list, the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement, the_pane_answers_a_hover_while_it_opens, the_rebuild_rail_takes_a_data_root]
model: fable
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-12 — batch_3_is_walked_counted_and_the_next_is_staged: use the page as Jeff does, re-measure the count, report, and stage batch 4

Source: Jeff's forge note `20261210T143025_hu14bf` (2026-12-10): "maybe we should
chain a Fable orchestrator at the end of each tranche/cluster of handoffs, who
reviews the results, gives a status update, proposes a path forward, and then
writes the next batch of handoffs (with another orchestrator/reviewer at the
end). Given that it usually takes me about 5 minutes of poking around to realize
that it is nowhere near done, it seems like a Fable agent would be able to come
to the same conclusion without my input, and then could come back to me for a
live test when they are confident it is actually ready/done." Baseline:
`integration` with batch 3 merged: lane A `the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered`
→ `two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap`
→ `v1_is_worked_down_the_hit_list`; lane B `a_sign_press_is_one_event_and_says_so_while_it_writes`
→ `the_page_says_it_in_the_readers_words`
→ `a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived`
→ `the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement`;
lane C `the_pane_answers_a_hover_while_it_opens`; lane D
`the_rebuild_rail_takes_a_data_root`. Batch 2's reviewer staged them on
2026-12-12 (`docs/sessions/reviews/REVIEW_20261212_batch_2.md`, the count
192 → 8; read it first, and batch 1's beside it for the arc). Scope: one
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
(`ISSUE_20261211_small_findings_of_the_batch_1_walk.md`); batch 2's found a
Sign button that wrote twin events and said nothing for minutes
(`ISSUE_20261212_small_findings_of_the_batch_2_walk.md`). Your job is to be
the five minutes.

## Deliverables

1. **Serve the merged tree and use it.** Build the projections from
   `integration` into a scratch copy of the data and serve that tree on a spare
   port, as batch 2's reviewer did (its lesson,
   `LESSONS_20261212_batch_2_is_walked_counted_and_the_next_is_staged.md`, has
   the commands and the driver; if `the_rebuild_rail_takes_a_data_root` landed,
   its one-line form replaces the hand-written build script). Never serve,
   rebuild or write port 8000's data, and never write Jeff's binding log or
   his sign-off log: print the digest and file count of
   `C:\workspace\tolstack\data\inbox\feature-identity\` and
   `C:\workspace\tolstack\data\inbox\model-review\` before and after.
2. **Walk the acceptance list, A1 to A8, on that page.** For each line: do what
   a person would do (click, hover, scroll, switch study, open a form, press
   Sign), look at the result with vision, and record pass or fail with one
   screenshot. A line you could not look at is "not looked at", never a pass.
   Do not take a handoff's lesson or tests as evidence for a line.
3. **Then ten minutes off the list.** Use the page with no script: click what a
   new reader would click, in both models and every study, and press every
   control that writes (Sign, a bind, a view save) against the scratch copy.
   Write down everything that is broken, confusing, slow, or says something
   untrue, each with a screenshot. This part has no pass mark; an empty list
   needs a sentence saying what you tried.
4. **Re-measure the count** exactly as the plan defines it (open rows of "Blade
   pitch at the end stops", hit-list lines not signed, acceptance lines failing)
   and add the row to the plan's table. If it went up, say so in the first line
   of the review and say why (batch 3's zone-rules handoff was told to turn a
   quiet zero into a gap, so the open rows may rise by design: say which).
   State the lines-not-signed figure both ways, v2 alone (the convention since
   12-10) and with v1, now that v1 has been worked.
5. **Measure the rate** from this batch's lessons: lines signed per agent hour,
   corrections per hundred lines, rows closed, wall-clock hours of the batch and
   where they went. Arithmetic on these is allowed and is labelled arithmetic.
   You give no estimate of your own and never write that a batch is the last,
   that the work is closing, or that it is nearly done.
6. **The review page**, `docs/sessions/reviews/REVIEW_<date>_batch_3.md`, read by
   Jeff. First line: the count, last time and now. Then one table: the eight
   acceptance lines, pass, fail or not looked at, each with its picture. Then
   the off-list findings, a picture each. Then the count's history and the rate.
   Then "not looked at". Long reasoning and arithmetic collapsed. No sentence
   that explains the page. Give the deep link for anything Jeff should open.
7. **Update the plan**: the State column of the nine links and the acceptance
   table's status, each as measured today. Nothing else in that file.
8. **Stage batch 4 in this repo**, unless a stop rule below applies. Start every
   handoff from `C:\workspace\dispatch\docs\strategy\HANDOFF_TEMPLATE.md` (read
   it; never model one on an existing handoff). Each is self-contained, carries
   `model:` by the template's rubric (opus for anything in `apps/` or a topology
   file, this repo's standing rule), names its scope and what it must not touch,
   and gives a definition of done seen on the served page. Chain handoffs that
   edit the same files; let disjoint ones run side by side. What goes in, in
   this order:
   - every acceptance line that failed today and every off-list finding that is
     a defect;
   - the study's open rows, only where the rule or ruling they wait on exists
     (Jeff's answers, if he gave them, are recorded in the plan or the scope
     doc; never guess one): on 2026-12-12 the slide row waits on the slide
     ring's drawing (`ISSUE_20261210_the_215256_slide_ring_drawing_is_in_neither_inbox.md`,
     his list), the lug seat on a strategy call
     (`ISSUE_20261211_the_tangential_lug_seats_tilt_stops_on_the_press_fit_that_holds_its_bushing.md`),
     the hub boss on a sheet neither 212966 dash gives;
   - the hit-list lines that batch 3 un-signed or left, and the five lines
     waiting on Jeff's click (his list; stage nothing for them);
   - the open issues with `audience: strategy` that a strategy session has
     since routed to batch 4 (read each in full; its `## Strategy disposition`
     says why), and none it has not;
   - **then Jeff's two asks of 2026-12-10, deferred by batch 1 and batch 2
     because each batch was already full**: edges coloured by contribution and
     animated with the mechanism, and a picture of each bound face in the
     Preview. They are next in the plan's order ("The loop") once the page
     fixes and the open rows are placed; stage them unless this batch's
     findings fill batch 4 again, and if they do, say so in the review's first
     paragraph so the strategy session can decide whether they jump the queue.
   The batch ends with `batch_4_is_walked_counted_and_the_next_is_staged`: this
   handoff's text with the batch number and the baseline list changed, and
   `depends_on` naming the ends of batch 4's chains.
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
   **Every batch 4 handoff that waits on nothing else names this handoff in
   its `depends_on`** (`batch_3_is_walked_counted_and_the_next_is_staged`).
   The chain launches a staged handoff once a handoff it names has completed,
   so batch 4 starts by itself when your review is merged, and not before your
   review page and issues are on `integration`. A handoff with an empty
   `depends_on` waits for Jeff's click.
9. **Work for another repo is an issue**, `audience: strategy`, with the handoff
   you would have written as its body. You stage nothing outside this repo.

## Stop rules (the plan's)

Do not stage batch 4, and file one issue with `needs: jeff` saying which rule
fired and what you would ask him, when: the acceptance list passes (he tests it
live); or this is the second batch running whose count did not fall (batch 2's
fell, 192 → 8, so this rule cannot fire for you; it fires for batch 4's reviewer
if neither batch 3 nor batch 4 lowers the count; a count that rose because a
quiet zero became a declared gap is a rise, and you print it as one); or this
would be the fourth batch since he last answered (he answered on 2026-12-10;
batch 3 is the third without him, so **batch 4 would be the fourth: this rule
fires for you unless Jeff has answered something since 2026-12-10**. Look for
his answers in the plan, the scope doc, the forge notes a strategy session
recorded, and the `needs: jeff` issues he closed; cite what you find. If he has
not, stop here, file the issue, and put in it the live test you would ask him
to run on 8000).

## Definition of done

- The review page exists with the count in its first line and a picture for
  every acceptance line and finding.
- The plan's count table has today's row; its State and status cells are
  today's.
- Batch 4 is staged and committed with its own closing reviewer, every handoff's
  frontmatter parses
  (`C:\workspace\dispatch\.venv\Scripts\python.exe -c "from dispatch.lifecycle import parse_frontmatter"`
  over each file; print what it returns), every `depends_on` names a real slug;
  or the stop issue is filed.
- No tracked file outside `docs/` changed; the two fast node tiers ran.
- Lesson: what the off-list ten minutes found that no acceptance line would
  have, and one change you would make to the acceptance list (for the strategy
  session; you do not make it).
