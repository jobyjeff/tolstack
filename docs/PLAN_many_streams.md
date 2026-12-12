# Plan of record — the tolerance model on many streams

Written 2026-12-10 by the strategy session, after Jeff found the model's values
were typed in by agents and the drawing link had never been built. Jeff, the same
day: "The drawing checker acts as a parser, and that structured data (once linked
by agents) feeds the tolerance model, that way the tolerance model automatically
updates when an updated drawing is dropped in the drawing inbox." He read the
nine links below and said the plan "looks sound".

**This file is the plan of record.** `docs/SCOPE_end_stop_feature_solver.md`
stays the scope of the solver (links 7 and 8 here). A handoff may change a
State cell or add a row to the count history. Only Jeff, through a strategy
session, changes a link, an acceptance line or a rule of the loop.

## The nine links

| # | Link | State 2026-12-11 (measured on `integration` `aea1aff6`) |
|---|---|---|
| 1 | A drawing in drawing-checker's inbox is parsed into dimensions and feature control frames as text | built there (2026-12-10: 213 frames read, 112 present but unread); not re-measured 2026-12-11 |
| 2 | Each parsed element keeps its identity when the drawing is exported again | not built; a link event carries the parse it was made on, so a re-export is read against it |
| 3 | An agent links a model dimension to its parsed element; a link it is sure of stands, Jeff checks the rest | built for one drawing: 212966-006's 13 values linked (12 on the evidence, 1 after a look); the dry run over the other 90 says 29 would link on the evidence, 51 need a look, 10 have no parsed callout |
| 4 | The model's value is the parsed element's value; a hand reading is a named exception | built; 46 of 120 drawing-cited values linked on 2026-12-12 (v2: 46 linked, 52 hand reading, 2 waiting on Jeff; v1: 0, 20), every other one a named hand reading |
| 5 | A new revision in the inbox re-runs the linked values and shows what changed | the rebuild does (proved on a copy of the index, 2026-12-10); nothing triggers it, and the freshness stamp does not count the index or the link log, so a stale projection reads fresh |
| 6 | The picture shown for a thing is its own linked element's box, or none | built: a feature with no citation shows no picture and lists what it stands on; a sized feature shows its own size's crop; a datasheet value shows its row with the cited cell named (the row is lit, not the cell) |
| 7 | A bound 3D face gives the feature its frame, size and freedoms | built (scope S1 to S3); 158 frame records, 86 bound features |
| 8 | A callout is a zone on those freedoms, carried to the joints | built for most rows; 20 of the study's 72 rows open, unchanged since 12-10: 8 reach no joint the sweep moves, 3 fits with no pin, 2 profile callouts with no rule, 7 one each (held by its own feature, two shanks in pieces, a loop, a footprint, the slide's contact, a ruled band, the boss's place) |
| 9 | A parsed callout names the 3D feature it controls | not built |

Later, not now (Jeff, 2026-12-10): once an identity is linked to both a 3D
surface and a 2D tolerance, the tolerance can be written into the STEP geometry
as a 3D annotation and shown in the 3D pane. Build links 2, 3 and 9 so that
stays possible. It is not a priority.

## Jeff's decisions, 2026-12-10

1. **Two tracks side by side.** The hand-built model is carried on to a working
   stack. The identity work and a narrow linked slice of the model run beside
   it. His concern, to be measured and not argued: the gap in effort between a
   first linked slice and links that hold across the whole model.
2. **A hit-list.** Every feature and every edge of the current model on one
   checklist. Agents verify or correct each line and sign it off.
3. **One more agent read of the whole model**, fresh, against the drawings.
4. **Identity carries across exports by evidence, with a confidence.** His
   evidence: the tolerance's text and its leader sit in nearly the same place in
   the view's own coordinates; the leader lands on the same edge; the form is
   the same (still a true position, still the same datums); a whole view that
   moved on the sheet moved its elements with it. Below the threshold an agent
   looks, with vision, and re-links. The threshold starts high.
5. **The hand-built model helps the links**: its crops are the reference an
   agent uses to find the parsed element.
6. **A reviewer ends each batch** (his idea): it uses the page as he does,
   re-measures the count, reports, and stages the next batch. It comes to him
   when the acceptance list passes or the count stops falling.

## Jeff on the hit-list, 2026-12-10 (after its handoff had launched)

"The hit list should really be a table that tracks the status of each feature/tolerance: It's 2D source (manual citation
or linked to PMI), 3d bound surface, and last date verified, and maybe other things. Eventual goal is to migrate every
tolerance to a direct link. Actually this should just be a projection that can be generated from any model, that way we
can reuse it for future models to track progress. Though honestly, the grid view and it's alert/status badges is already
most of what I just described..."

What that binds, for the batch after `every_feature_and_edge_is_on_a_hit_list` lands:

- **One projection, built for any model**, not for v2 alone: a row per feature and per tolerance, with its 2D source
  (hand citation, or linked to a parsed callout), its bound 3D surface, the date it was last verified and by whom.
- **One surface.** The grid and its badges already show most of this. The hit-list's columns and sign-off belong in
  the grid (or the grid's rows in the list), not on a second page that says the same things differently. The reviewer
  that ends batch 1 looks at what landed and stages the merge of the two.
- **The number to watch over time** is the share of tolerances on a direct link; it starts at 0 of 103.

## Jeff's three answers, 2026-12-10 (to part 8 of `REVIEW_20261210_the_closing_study.md`)

1. **Worst case or RSS on the sheet: both, and no verdict yet.** "completely irrelevant until the model is verified to be
   correct (it clearly isn't), realistically we have to report both values and make a judgement call. It is not uncommon
   for large assemblies to fail in worst case, so it becomes a question of yield rate (driven by monte carlos with
   production inspection data etc). We'll cross that bridge when we get there." The sheet prints both figures against the
   requirement and calls neither the answer. Verifying the model (the hit-list) comes before any verdict.
2. **MIL-B-7949: "yes fetch it".** Done the same day: `MIL-B-7949E.pdf` and `MIL-B-7949E_AMENDMENT-1.pdf` are in
   `C:\workspace\tolstack\data\inbox\specs\`. Paragraph 4.5.2 says how eccentricity is measured; the outboard
   bearing's issue carries the quotation.
3. **The slide: the question was wrong.** "The spindle doesn't interact with the gas spring/pitch plate (though it is
   coaxial in CAD)." So nothing but the plate's own guides limits its tilt. What those guides are, and whether the
   tilt reaches the −7 stop, is for the fresh read of the model to state from the drawings; it is not yet answered.

## The acceptance list

Checked on the served page, the way Jeff uses it, by the reviewer that ends each
batch. A line passes only when it was looked at that day.

| # | Line | 2026-12-10 | 2026-12-11 |
|---|---|---|---|
| A1 | In "Blade pitch at the end stops", every row has a value or names the document or ruling it waits on. No row reads "being built". | fails: 18 being built | fails: 19 being built, 1 a drawing (the grid shows 5 of the 19) |
| A2 | Every line of the hit-list is signed off | no hit-list yet | fails: 94 of 263 signed on v2, 0 of 178 on v1; 2 need Jeff |
| A3 | The picture shown for a selected feature or row is that thing's own citation, or there is none | fails: the pilot bore shows the end-stop dimension | passes on 8 features, 4 edges and 5 grid rows |
| A4 | Every value cited to a drawing is linked to a parsed element or is a named hand reading | fails: 0 of 103 linked | passes as written (0 values with neither); 46 of 120 on a direct link (2026-12-12) |
| A5 | With a study selected, its path through the map is one continuous heavy line and everything else is one dim level | fails: four stroke opacities, isolated lit edges | passes: lit marks at one strength, unlit at one level, one piece on all 7 studies looked at |
| A6 | Every button on the page changes what is shown | fails: "Unused" and "Collapse assemblies" change nothing | passes: 31 controls clicked, each changed what is shown |
| A7 | Binding views: the defaults are set outside the right-click menu, and the menu holds the overrides for the one binding | fails | passes |
| A8 | A new export of a linked drawing dropped in the inbox changes the linked values and shows what changed | not built | fails: not built (nothing runs the index or the rebuild on a drop; no second export exists to show) |

## The count

One number, re-measured by each reviewer on the merged tree and printed even
when it went up: **open rows of the study + hit-list lines not signed off +
acceptance lines failing.**

| Date | Open rows | Lines not signed | Acceptance failing | Count | By |
|---|---:|---:|---:|---:|---|
| 2026-12-10 | 20 | 263 (112 features, 151 edges of v2) | 8 | 291 | strategy session |
| 2026-12-11 | 20 | 169 (v2: 94 of 263 signed; v1's 178 not counted) | 3 (A1, A2, A8) | 192 | batch 1's reviewer |

## The loop

- A batch ends on one handoff that walks, counts and stages the next batch.
- It stages only inside this repo. Work for another repo is filed as an issue
  with `audience: strategy`.
- It never calls a batch the last one and gives no estimate. It prints the
  count, the measured rate (lines signed per agent hour, rows closed per batch)
  and what it did not look at.
- **It stops and names Jeff** when the acceptance list passes, when two batches
  in a row did not lower the count, or after three batches without him.
- Waiting for the next batch, in this order once the page fixes land: the
  study's open rows (three answers of Jeff's from `REVIEW_20261210_the_closing_study.md`
  part 8 decide four of them); the rest of the hit-list; edges coloured by
  their contribution, animated with the mechanism; a 3D picture of each bound
  face in the preview pane.

## Where the plan was first written (the trail)

| Date | Where | What it says |
|---|---|---|
| 2026-07-06 | `dispatch/docs/strategy/HANDOFF_20260706_tolerance_analysis_strategy.md` | "Input contract: drawing-checker's structured JSON ... is the intended feed"; a new revision updates the existing stacks |
| 2026-08-03 | Jeff's note `20260803T153839_cwzuzq` | "for now we can just have the agent brute force it" |
| 2026-08-04 | Jeff's note `20260804T173624_vwb8ia` | drawing-checker parses, this repo analyses, overrides follow identity across revisions |
| 2026-08-04 | `docs/SOP_TOLERANCE_STACK.md`, on `element_id` | "the reserved slot ... a re-exported drawing will re-run the stack with no re-transcription"; "Do not fill them in" |
| 2026-08-13 | `dispatch/docs/strategy/HANDOFF_20260813_identity_strategy.md` | feature identity is "phase 2"; never scheduled after |
| 2026-09-04 | drawing-checker `dimension_fcf_extraction` | the parser lands; nothing here reads its values |
