---
type: feature
priority: med
status: deferred
area: kinematic/composed study
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261202_the_study_is_composed_from_features_and_a_row_opens.md
class: domain_rule_awaiting_strategy
defer_until: 2026-12-18
resolution: triage 2026-12-04: end-stop design call for the night-3 strategy chain (docs/SCOPE_end_stop_feature_solver.md), not staged by triage so it does not race that chain; med beyond budget of 3, deferred 14d; class has no program, so a date
---

# A past-first-order row has no re-solved figure on the rail, and the sendable sheet needs three things the page lacks

Two pieces of work this handoff left, each with no other owner once it is
complete.

## 1. The re-solved figure beside a past-first-order row (deliverable 3)

The composed study (`kinematic.compose_at_stop`) marks a row
`past_first_order` when the feature layer says so, and its total uses the
linear figure. On 2026-12-04 **no row of the v2 study is past first order**
(the layer's summary: 18 first order, 11 held, 0 past), so no row needed a
re-solved figure and none is printed. Nothing yet carries one onto the page
when a row does become past first order: the re-solve
(`python -m linkage.resolve`, another repo's interpreter) was run by hand
(`data/scratch/comp1204/tools/mkcases.py`, five rows, within 0.36 % at 1x).

Options:

- (a) a rail step after the sensitivities that writes the cases for every
  `past_first_order` row, runs linkage's verb, and writes a small projection
  the kinematic builder prints beside the row;
- (b) linkage publishes the re-solve with its sweep;
- (c) keep it by hand, and the row says "past first order, not re-solved".

Recommendation: (c) until a row is flagged, then (a). Whichever lands, the
case maker must turn each lever's move into the sweep's own frame
(`body_maps[body].rotation`, transposed): the blade is 72 degrees about X
from CAD there, and an as-modelled move re-solves to the wrong number (0.0086
against 0.0279 for `pitch_arm_bolt_in_link_bore`) with every case `ok`.

## 2. What a sendable one-sheet summary (S14, night 3) needs that the page does not hold

- **The two checks in one sentence each, with what they leave out named in
  words.** The page has the margins and the "not derived yet" counts; the
  rows are internal names on hover. The sheet needs each of the 25 rows' gap
  in everyday words, grouped (9 callouts with no quoted text, 2 unbound
  surfaces, 2 unreached v1 rows, and so on), and the hub chain's two missing
  sheets.
- **Exclusions by name** (scope O4 temperature, O5 deflection, O2 bonus
  tolerance): stated nowhere on the composed block.
- **Provenance in one line**: the sweep run, the tree the layer was built
  from (in the projection as `composed.built_from`, not printed), and the date.

## Addendum 2026-12-09 (handoff `the_study_prints_as_one_sheet`)

Section 2 is built: `topology.html?kinematic=<id>&sheet=1` prints the
composed result, the open rows by group, the chains not authored, the
exclusions by name, the largest rows and the rulings
(`apps/viewer/views/sheet.js`). The sheet reads the projection as it is, so
four things the handoff asked for are not on it, each for want of a key.
Section 1 is untouched.

| asked for | why it is not printed | the key that would carry it |
|---|---|---|
| the first cut's date ("first cut, 2026-10-16: …") | the projection carries no date for the first cut; v2's study was authored 2026-11-22 and the sweep is 2026-11-05 | a `first_cut` date (or the handoff that wrote the first-cut fold) on the study |
| the press-fit ruling's date | the seven press-fit rows have no citation on the first-cut row or the topology edge, so the line reads "held by their fit · 7 rows" with no date (the ball joints and the zero offsets carry a ruled `forge note 20261202…` citation, and theirs is printed) | a `source_ref` with `confidence: ruled` on the press-fit edges, as the zeros have |
| "the composite position's lower segment bounding tilt only" | `composed.edges[].statements` carries the upper segment alone (`⌖ Ø0.2 A B C`); the lower segment's `no_zone` statement (zone_rules) is not in the projection | the lower segment's statement, with its status, in `composed.edges[].statements` |
| the exclusions, from the projection | the composed block names none of O1 to O6; the sheet holds them in a page table (`VA.SHEET_EXCLUSIONS`) paired to the scope's O rows by `tests/test_sheet_exclusions_are_paired.py` | an `excluded` list on `composed`, written by the builder, which the sheet would read instead |

Recommendation: the second and third are builder changes in
`tolerance_stack/` (fenced out of that handoff); the fourth is a nice-to-have,
since the pairing test already holds the two lists together.
