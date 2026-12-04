---
priority: high
depends_on: [the_study_is_composed_from_features_and_a_row_opens]
model: opus   # reads the merged tree and the page with vision; writes what Jeff reviews
hitl: false
---

# HANDOFF 2026-12-02 — the_walk_reads_the_composed_study_and_prints_the_scope: night 2 of the feature solver, read on the merged tree, for Jeff's morning review

Source: strategy session 2026-12-02. Jeff runs this effort in nights: chains
run, he merges, reviews, the next night is staged from what he says. His
verdict on the first review page (`REVIEW_20261202_one_joint_by_hand.md`):
**"Dense text and hard to follow, but I didn't see any major issues."** So
this page is shorter and led by pictures and one table. Baseline:
`integration` with all of tonight's tolstack handoffs merged (list which
are, and which are not, in the page's first lines). Scope: one new file,
`docs/sessions/lessons/REVIEW_20261203_the_composed_study.md`, its shots
folder, the Status column of `docs/SCOPE_end_stop_feature_solver.md`, issues
for what you find, and `RULINGS_20261203_*.md` / `BIND_20261203_*.md` only if
something new needs Jeff. **No code change.** Do NOT touch Jeff's binding
log, and do not rebuild or serve on 8000: serve the merged tree on a spare
port with projections rebuilt into a scratch data root, as last night's walk
lesson describes.

## The page, in this order

Tables and pictures. A paragraph is at most three lines. Arithmetic goes
inside a collapsed `<details>` block under the picture it belongs to. No
internal names where a plain word exists; nothing about the page itself.

1. **The answer, as one table**: each stop, the requirement (S461-261),
   the composed total worst case and RSS, the first cut's, pass or miss and by
   how much, and how many rows the composed total is still missing.
2. **What Jeff is asked to do**, as a short list with counts and links: what
   to bind (medium, low and suggested corrections only), what to rule on.
3. **The scope ledger**, copied from `docs/SCOPE_end_stop_feature_solver.md`
   row for row (S1 to S14, O1 to O7) with the Status you measured tonight and
   one line of evidence each. A row tonight's handoffs were meant to move and
   did not is said plainly with the reason. Update the scope file's Status
   column to match, nothing else.
4. **The five largest rows of each stop**, one picture each: the part with the
   feature's faces lit, the joint it moves marked, the lever arm drawn, and
   under it shift part, tilt part, first cut. Redo one of them by hand from
   the projections (inputs printed, in the collapsed block) and say whether
   yours and the code's agree.
5. **The two-support joints**: the table from
   `a_shaft_held_at_two_places_takes_its_axis_from_both`'s lesson, with its
   pictures, and for each whether it is two supports or one. Jeff asked
   whether the plate's lug is one side of a double-shear joint; answer it
   with the section shot.
6. **Every row, side by side**, sorted by the composed −7 contribution:
   plain-word edge, where its frame came from, rule, zone, shift, tilt,
   total, first cut, or the gap and its reason. Then the gaps by reason.
7. **The page**: three rows opened on the merged page at 3840 × 2160, and the
   binding tree's checked / not-checked words and filter. A shot each.
8. **Decisions taken tonight without Jeff**, one line each, collected from
   tonight's lessons. Include the composite position's reading (the lower
   segment bounds a bore's tilt only) as the strategy session's, his to
   overrule.
9. **Questions for Jeff**, only those night 3 depends on. Then, once, the
   seven out-of-scope rows (O1 to O7) with one line each on what pulling it
   in would cost, and ask which he wants.

## Definition of done

- The page exists, every picture in it was looked at by you after it was
  made, and every number in it was read from the merged tree's projections
  tonight.
- The digest of `C:\workspace\tolstack\data\inbox\feature-identity\` before
  and after the walk, as last night's page printed it.
- The whole browser tier is not yours to run; say which tier results you
  cite.
- Lesson: what was hard to show in a picture and why.
