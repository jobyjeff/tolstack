---
priority: high
depends_on: [the_small_findings_of_the_batch_1_walk_are_fixed]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — the_grid_is_the_checklist: one table for a model's features and edges, with where each value comes from, its surface, and who verified it

Source: Jeff, 2026-12-10 16:25, after the hit-list's handoff had launched
(`docs/PLAN_many_streams.md`, "Jeff on the hit-list"): "The hit list should
really be a table that tracks the status of each feature/tolerance: It's 2D
source (manual citation or linked to PMI), 3d bound surface, and last date
verified ... this should just be a projection that can be generated from any
model ... the grid view and it's alert/status badges is already most of what I
just described". The plan binds two things on the batch after the hit-list
landed: one projection for any model, and **one surface**: "The hit-list's
columns and sign-off belong in the grid (or the grid's rows in the list), not
on a second page that says the same things differently." Batch 1 built the
second table; batch 1's reviewer did not stage the merge of the two. This is
that merge. Strategy session of 2026-12-11.

What is on the page today
(`docs/sessions/reviews/shots_20261211_batch_1/A2_page_vpa_end_stop_v2.png`,
look at it first): with **Checklist** chosen in the nav, the grid on the right
lists the model's edges (PART, DESCRIPTION, #, ELEMENT, NOMINAL, MIN, MAX,
SENSITIVITY, CONTRIBUTION, and a chip such as `linked` or `drawing`). Under it,
in the short results pane, a second table (`apps/viewer/views/checklist.js`)
lists 263 lines, the same edges again plus the 112 features, with its own
columns (state, NAME, KIND, VALUE, SIGNED) and its own words for things the
grid's chips already say. A checker scrolls 263 rows through about 450 px.

Baseline: `integration` with `the_small_findings_of_the_batch_1_walk_are_fixed`
merged (it edits the same files; you start from its tree). Scope:
`apps/viewer/` (the grid in `views/topology.js` and `topology.js`,
`views/checklist.js`, `views/kinematic.js`'s grid rows, `topology_app.js`,
`storage/review_writer.js` only as far as the control moves), their tests and
mutation specs, `apps/viewer/README.md`, and `tolerance_stack/model_review.py`
with `scripts/build_model_review_projection.py` only where a row needs a fact
the projection does not yet carry. Do NOT touch the topology files,
`tolerance_stack/zone_rules.py`, `kinematic.py`, `body_propagation.py`,
`apps/annotate/`, `scripts/rebuild_projections.ps1`, or the sign-off event
schema and its fold (a sign-off written before this handoff folds the same
after it).

## Deliverables

1. **One table.** On a model's page the grid lists every line of
   `data/projections/viewer/model-review/checklist.json`: each feature and
   each edge, grouped as the grid groups today (body, then part), a part's
   features with its edges. The second table under the grid goes. Decide what
   the nav's **Checklist** row becomes (the model's whole grid with its
   filter, or nothing if the model's own row already opens that) and say
   which in the lesson.
2. **The three things Jeff named, as columns or chips of that row**, in
   everyday words, each opening to its evidence:
   - where the value comes from in 2D: linked to a parsed callout, a hand
     reading, a spec or datasheet, or nothing cited. The crop is the row's
     own citation, as acceptance line A3 already requires;
   - its 3D surface: bound and checked by Jeff, an agent's proposal standing
     unchecked, or none;
   - last verified: who and when, and what moved if the sign-off no longer
     counts (the fold's `changed`).
   Where a grid chip and a checklist word say the same thing, one survives.
   Closes `ISSUE_20261210_the_checklist_does_not_yet_say_where_a_value_comes_from.md`.
3. **Signing happens in the row.** The questions and the Sign control open
   from the row (the row's own detail, or the Preview: your call, say which
   and why), written through the same `review_writer.js` path to the same
   event. Nothing about what a sign-off is changes.
4. **A filter that is the count.** The header's four numbers (lines, signed,
   wrong, need Jeff) stay, and each is the filter that shows those rows. A
   filtered grid keeps its grouping open on what it found. The filter has an
   address through `VA.DEEP_LINK_PARAMS` (the README's contract is paired by a
   test; change both). Closes
   `ISSUE_20261210_the_checklist_sits_in_the_short_results_pane_and_has_no_address.md`.
5. **A study's grid is the same rows.** With a study chosen, its rows carry
   the same three facts and the same sign control, since a study is a subset
   of the model. On "Blade pitch at the end stops" the grid lists every row
   the header counts: today it shows 5 of the 19 "being built" rows, the
   other 14 being the hub chain's
   (`ISSUE_20261209_the_kinematic_grid_shows_no_row_for_the_edges_beside_the_hub_chain.md`;
   acceptance line A1 is read on this grid). Group them under the hub chain's
   own row with the composed figure.
6. **Any model.** v1 (`vpa_pitch_linkage`, 178 lines, none signed) draws the
   same table with no special case. The two thermal-fit stacks are not
   topologies and are out of this handoff; say so in the lesson, not on the
   page.

Sites this reaches: the model page and every study page of both models, the
Preview where the sign control lands, the one-page summary only if it prints
the old table (say), the folder-granted and the served posture. The
standing copy rules bind: no sentence that describes the page or how to use
it, no internal names or ids on the page, a number in a table and not in
prose, every claim opens to its evidence, any camera move eased.

## Definition of done

- Seen on a page served from a scratch root built from this branch, at
  1900 × 1150 and at 1366 × 768, with vision, screenshots in
  `docs/sessions/lessons/shots/the_grid_is_the_checklist/`: v2's whole grid
  with a feature row and an edge row open; each filter; one line signed from
  its row (the scratch harness's grant, never Jeff's log: print the digest of
  `C:\workspace\tolstack\data\inbox\model-review\` and of
  `C:\workspace\tolstack\data\inbox\feature-identity\` before and after);
  the kinematic study's grid with the hub chain's rows; v1's grid.
- The count the plan defines still reads from `checklist.json` and is
  unchanged by this handoff: print lines, signed, wrong, need Jeff before and
  after.
- An exploratory click-around on the real projection before the checks
  (`CLAUDE.md`), and a filmstrip of any transition you added.
- Default pytest tier once; `node apps/viewer/run_tests.cjs` and
  `node apps/annotate/run_tests.cjs`; the browser runner with `--only` for
  each suite added or changed; the witness runner once with `--only` for each
  spec added or changed.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_the_grid_is_the_checklist.md`):
  what the nav's Checklist row became, where the sign control landed and why,
  which chip and which word were the same thing, and anything a checker of
  263 rows would still find slow.
