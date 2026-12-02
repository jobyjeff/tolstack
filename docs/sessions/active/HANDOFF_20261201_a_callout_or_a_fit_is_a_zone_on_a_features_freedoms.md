---
priority: high
depends_on: [a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them]
model: opus   # the rule table that decides what every tolerance in the study means
hitl: false
---

# HANDOFF 2026-12-01 — a_callout_or_a_fit_is_a_zone_on_a_features_freedoms: one rule table from what an edge says to the zone it is

Source: strategy session 2026-12-01. **Read
`docs/SCOPE_end_stop_feature_solver.md` first**; this is rows S4, S5 and S6.
The first link built the zones (`tolerance_stack/feature_dof.py`). This one
decides, for every edge of the end-stop model, which zone it is, on which
feature, held from which other feature, and of what size. Baseline: trunk plus
the first link. Scope: one new module `tolerance_stack/zone_rules.py`, its
tests, its `ARCHITECTURE.md` row, a section in `docs/DAG_TOPOLOGY.md`, and the
generated JS vocabulary if you add a word the apps will render. Do NOT touch:
`docs/topologies/*.json`, `docs/spec_library/`, `docs/tolerance_stacks/` (the
fits handoff is editing them tonight; you read them), `kinematic.py`,
`feature_geometry.py`, `apps/`.

## What an edge says today (measured 2026-12-01, `topology_vpa_end_stop_v2.json`)

- 121 edges. 88 are `structural` (a dimension inside one part), 33 are `gap`
  with an `interface`: `pin_in_bore` 16, `press_fit` 7, `spherical` 4,
  `transition_fit` 2, `planar` 1, `fastener_pattern` 1, `cylindrical_slide` 1,
  `clearance` 1.
- A structural edge with a value carries `dimension` (`nominal`, `min`, `max`)
  and a `source_ref` whose `callout` is the drawing's own text, for example
  `5X Ø 7.950 +0.015/0.000 with ⌖ Ø0.2 A B C over Ø0.1 A`. The callout's kind
  is not a field; it is in that text and in the edge's notes.
- A node two parts share is an interface and states its kind
  (`docs/DAG_TOPOLOGY.md`).

## Deliverables

1. **The rule table, as data in the module** (a module-level constant, paired
   against `docs/DAG_TOPOLOGY.md` by a test, as vocabularies are here). Each
   row: what the edge is, the class of the feature it bounds, the zone from
   `feature_dof`, how the zone's size is read, and what it needs from the
   feature's frame (footprint, length). The rows the end-stop study needs:

   | The edge is | Bounds | Zone | Size | Needs |
   |---|---|---|---|---|
   | a ± dimension from one face to another on one part | the far face, from the near one | `slab` | the band's half-width | the far face's footprint |
   | a general profile note standing in for a ± (Jeff, 2026-10-22) | same | `slab` | half the note's width | footprint |
   | a position callout on a bore or a boss | its axis, from the datum frame | `axis_tube` | the callout's diameter | the feature's length |
   | perpendicularity or parallelism of a face | the face's tilts | `orientation` | the callout's width | footprint |
   | perpendicularity or parallelism of an axis | the axis's tilts | `axis_orientation` | the callout's diameter | length |
   | flatness of a seat | the face, along its normal | `band` | half the callout | none (strategy decision: it does not tilt; print it on the review page as a decision) |
   | a centre-to-centre length of a link | the length | `band` | the band | none |
   | a seat (`planar`, or a shared mating surface) | nothing: it holds the normal translation and both tilts | `none` on those three | — | — |
   | `pin_in_bore`, `clearance`, `transition_fit` | the pin's axis in the bore | `axis_tube` | the largest diametral clearance: bore max minus pin min, from the two cited diameters; zero if that is negative | the engaged length |
   | `press_fit` | nothing | `none` | — | — |
   | `spherical` | the ball's centre in its race | `ball` | the bearing's radial play from its sheet, else a gap | none |
   | `fastener_pattern` | the part's turn about the pattern's axis | `turn` | half the largest diametral clearance over the pattern's radius | the pattern's radius |
   | `cylindrical_slide` (the plate on its two guide rings) | the slide's axis | `axis_tube` | the largest diametral clearance | the distance between the two rings (this is the bushing tipping term) |

   Where a row needs something the table cannot read (a callout kind it does
   not list, a modifier Ⓜ or Ⓛ, a datum frame whose order matters), the result
   is a **gap with its reason**, never a guess. Ⓜ and Ⓛ: the zone at the stated
   size, with the modifier carried on the result so the page can print it
   (scope row O2).
2. **Reading the callout's kind.** An edge's kind comes from a field where one
   exists and otherwise from its `source_ref.callout` text by a small explicit
   reader (the GD&T symbol or the ± form). The reader returns the kind, the
   number and the datum letters, or says it could not read it. Do not edit the
   topology to add a field tonight; print, per edge of the end-stop study, what
   the reader returned, so the next link (callouts as authored kinds) knows
   what to author. A callout that states two things (a size and a position, as
   in the example above) yields two zones on the same feature.
3. **A compound joint gives each fit the freedoms it holds.** Where two parts
   meet at a seat, a pilot and a fastener pattern (the common joint here: hub
   to mount, mount to mount, arm to blade root), the seat holds the normal
   translation and both tilts, the pilot holds the two translations across its
   axis, and the pattern holds the turn about the seat's normal. The pilot's
   `axis_tube` therefore contributes its two translations only when a seat is
   in the same joint (its tilt is the seat's), and the pattern contributes the
   turn only. State this as a function from the set of interfaces between two
   parts to the freedoms each one's zone keeps; where the set is not one of
   the shapes you recognise, return the zones unreduced and flag the joint.
4. **One function the next link calls**: given the model, an edge, and the
   frames projection's record for the bounded feature, return the zone (or
   zones), sized, in the feature's frame, with what it was held from, its
   citation carried through unchanged, and its confidence; or a gap and its
   reason. No file is written.
5. **`docs/DAG_TOPOLOGY.md` gains "A callout is a zone"**: the table, and one
   paragraph on what is out (scope rows O1 to O3). Follow `CLAUDE.md` on
   declared claims: state no checkable number in prose.

## Definition of done

- For each of the 50 edges of the end-stop study and its two axial stacks, the
  function returns a zone or a gap. The lesson carries the table: edge, rule
  row, zone, size, what it needed, gap reason. Expect many gaps tonight (fits
  with no diameters, features with no frame); count them by reason.
- Tests: one per rule row on a synthetic edge; the callout reader on every
  distinct callout text of the 50 edges (a `[real]` check, value by value);
  the compound-joint reduction on the three shapes named above.
- Default pytest green in the main checkout apart from tiers a worktree cannot
  run. A guard, if you add one, has its mutation spec.
- The surface is tonight's walk, which prints the rule table and the per-edge
  result.
- Lesson (`docs/sessions/lessons/LESSONS_20261201_a_callout_or_a_fit_is_a_zone_on_a_features_freedoms.md`):
  the per-edge table; every callout the reader could not read, quoted; each
  place you chose between two readings of a callout, as a question for Jeff.
