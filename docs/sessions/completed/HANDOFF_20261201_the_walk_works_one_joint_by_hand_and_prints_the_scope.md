---
priority: high
depends_on: [a_features_deviation_reaches_every_joint_on_its_body, every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason, the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows, every_fit_in_the_end_stop_study_cites_its_two_diameters]
model: opus   # reads the merged tree and the page with vision; writes what Jeff reviews
hitl: false
---

# HANDOFF 2026-12-01 — the_walk_works_one_joint_by_hand_and_prints_the_scope: the first night of the feature solver, read on the merged tree, for Jeff's morning review

Source: strategy session 2026-12-01. Jeff runs this effort in nights: chains
run, he merges, reviews quickly, the next night is staged from what he says.
His complaint, same day: parts of the plan "were completely dropped/removed
from scope without my knowledge" while he spot-checked the page. So the review
page's first job is to show the scope and what is true of each row, measured,
and its second is to let him check the arithmetic himself on one joint.
Baseline: `integration` with all eight of tonight's other handoffs merged
(seven in this repo; `linkage/a_stop_is_re_solved_with_its_geometry_moved` if
it has merged, otherwise say it has not). Scope: one new file,
`docs/sessions/lessons/REVIEW_20261202_one_joint_by_hand.md`, its shots
folder, and issues for what you find. **No code change.** Do NOT touch Jeff's
binding log, and do not press Rebuild on 8000 or serve anything there: serve
the merged tree on a spare port with projections rebuilt into a scratch data
root, as `LESSONS_20261130_the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page.md`
describes.

## The page, in this order

Write for Jeff: tables over prose, each claim with what backs it, no internal
names where a plain word exists, and nothing about the page itself.

1. **Five lines at the top**: what he can check this morning, and what he is
   asked to do (accept or pick the surfaces on `BIND_20261202_end_stop_surfaces.md`;
   answer `RULINGS_20261202_end_stop_values.md`), with the count of each.
2. **The scope ledger**, copied from `docs/SCOPE_end_stop_feature_solver.md`
   row for row (S1 to S14, then O1 to O7), with a Status column you measured
   on the merged tree tonight and one line of evidence per row (a file, a
   count, a test name). Use the file's status words. A row that tonight's
   handoffs were meant to move and did not is said plainly, with the reason.
   Update the Status column in the scope file itself to match, and nothing
   else in it.
3. **One joint by hand.** The plate's link lug
   (`pitch_plate_link_flanged_bushing_height`, 215735-A ⌖ Ø0.2 A B C on the
   flanged bushing bore), or the edge the propagation lesson worked if the
   lug had no frame. Lay it out so a person with a calculator can follow: the
   bore's frame and length from the bound faces (a shot of the faces lit in
   3D), the zone, the lever arm to the ball centre, the sweep's sensitivities
   used (name the parameters and print the numbers), the arithmetic to degrees
   at −7 and +72. Then what the code printed. Then what the first cut prints
   for the same row. Redo the arithmetic yourself from the projections; do not
   copy it from the lesson. Where yours and the code's differ, say so and file
   it.
4. **The three hand cases** from the zones module (a face tilting about its
   long and short direction, a short bore, a long bore), as arithmetic.
5. **Every edge, side by side**: the 50 edges of the study and its two axial
   stacks. Columns: the edge in plain words, its feature's frame (bound, from
   its mate, none), the rule that read it, the zone, degrees at −7 and at +72
   from the feature solver split into translation and tilt, degrees from the
   first cut, or the gap and its reason. Sort by the solver's −7 contribution.
   No total: the study is composed tomorrow.
6. **What is left to bind and to rule on**: the counts from the two lists, and
   which rows of table 5 each unblocks.
7. **The three binding-form fixes on the merged page**, each tried by you at
   3840 × 2160: drag the bar in both states, open a form and watch the camera,
   hover a face of a part used more than once. A shot or a filmstrip each.
8. **Decisions taken tonight without Jeff**, one line each, each reversible:
   collect them from the seven lessons (the freedoms of a hole pattern,
   flatness as a normal translation, each body's root, any closed form that
   differs from the suggested one, how a direction delta is sent to linkage).
9. **Questions for Jeff**, only the ones tomorrow night's staging depends on.

## Definition of done

- `REVIEW_20261202_one_joint_by_hand.md` exists with the nine parts; every
  number in it was read from the merged tree's projections or recomputed by
  you; every shot was read before it was cited.
- The binding log: file count and digest before and after, printed at the
  top, as the last walk did.
- Issues filed (with frontmatter) for every defect found; none fixed here.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_the_walk_works_one_joint_by_hand_and_prints_the_scope.md`):
  what the walk could not check and why.
