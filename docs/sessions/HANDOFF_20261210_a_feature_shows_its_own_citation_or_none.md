---
priority: high
depends_on: []
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-10 — a_feature_shows_its_own_citation_or_none: the preview never shows another callout as a thing's picture

Source: Jeff's forge note `20261210T143025_hu14bf` (2026-12-10): "I clicked the
pilot bore between piston cover and gas spring mount, and the crop provided is
the end stop dimension, not even a circular feature ... either the wrong value is
being plugged into the model, or the crops themselves are just purely
cosmetic/fake, neither of which is correct." His second case: a "clamped face"
between the MS14103-3 inner race and the 214820-002 straight bushing showing a
whole row of the bearing datasheet beside the bushing's Ø4.826 bore. Plan of
record: `docs/PLAN_many_streams.md`, link 6 and acceptance line A3. Baseline:
trunk at the 2026-12-10 batch merge (`ec3e3f8e`). Scope: `apps/viewer/element_record.js`,
`apps/viewer/views/` (the preview, cards and detail), their tests and fixtures.
Do NOT touch the map's drawing code, `views/topology.js`'s toolbar, `apps/annotate/`
or the topology files (other handoffs staged the same day own them).

## Measured 2026-12-10

- `apps/viewer/element_record.js`, `partBlock`: "A part's picture is the first
  resolved crop of one of its OWN rows' citations". A feature's preview shows one
  such part picture for each of its parts. So a feature with no citation of its
  own shows whatever callout its part's first cropped row happens to cite.
- The pilot bore (`piston_cover_pilot_bore`, v2) has `size: null`,
  `size_crop_key: null`, `source_ref: null`. Its preview showed 214958-002's
  82.154 ±0.020, the end-stop length. No value was plugged in: the picture was
  decoration that reads as evidence.
- In v2, 53 of 112 features have a size with its own crop; 59 have none.

## Deliverables

1. **A selected feature or row shows only its own citation's crop.** A feature
   with a size citation shows that crop. An edge shows its own. A feature or
   edge with none shows no drawing picture, and says in a few words what it
   stands on instead (a fit between two cited sizes, a contact, a mesh
   measurement, nothing yet) with a link to each of those.
2. **The part's drawing is a link, not a picture**: the part number opening its
   drawing in drawing-checker, as the cards already do. No crop of another
   callout appears anywhere a reader could take it for the selected thing's
   evidence. Name every site: the preview pane, the hover card, the grid's inline
   thumbnails, the part card, the one-page sheet, the Checklist if it has landed.
   Say in the lesson which sites showed a part picture and which you left, and
   why.
3. **A spec citation highlights the cell it cites.** The clamped face showed a
   whole datasheet row lit. Where the citation names a cell, light the cell;
   where it names only a row, say "row" on the crop's caption. Do not invent a
   cell.
4. **A feature on a mating surface shows both sides' own citations**, labelled
   with the part each belongs to, or none.

## Guards

None added. This removes a picture; it refuses nothing.

## Definition of done

- On the served page (`http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2`
  after merge and rebuild): the pilot bore's preview shows no drawing crop and
  names what it stands on; `hub_spindle_bore_axis` (a feature with its own size
  citation) still shows its Ø215.900 callout; the clamped face shows no bushing
  bore.
- A test walks every feature and edge of the real projection and fails if a
  crop shown for it is not its own citation's crop key.
- Default tier, the two fast node tiers, the browser runner `--only` for the
  suites touched; the witness runner once for any guard added or changed.
- Click-around on the real projection first; shots (before and after for the
  three cases above) under `docs/sessions/lessons/shots/a_feature_shows_its_own_citation_or_none/`.
- Lesson: every site a part picture reached, and how many features now show
  nothing (that number is the size of link 6's remaining work).
