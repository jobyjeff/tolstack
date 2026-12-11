---
type: review
handoff: docs/sessions/active/HANDOFF_20261210_the_first_body_is_worked_down_the_hit_list.md
reviewer: agent
date: 2026-12-10
verdict: APPROVE
blockers: 0
---

# Review: the_first_body_is_worked_down_the_hit_list

Branch `handoff/the_first_body_is_worked_down_the_hit_list` (tip `ec9316de`,
6 commits). `integration` had not moved since the branch was cut (`93355537`
is the merge base), so the merge is a fast-forward with no conflict.

## What the work is

The base body's 94 hit-list lines (40 features, 54 edges) are signed through
`scripts/review_model.py`: 87 `checked`, 5 `corrected`, 2 `needs_jeff`. There
are four new cited sizes and one new per-length rate in
`docs/topologies/topology_vpa_end_stop_v2.json`. One zone was added and four
notes changed. Test pins moved where the corrections moved them. The lesson
records the rate.

## Provenance audit (the mandatory checks)

**1. Every new value traces to its document.** I opened each one myself, and
read each callout off a 250–300 dpi render of the cited PDF page:

| node / edge | callout read | sheet / zone | verdict |
|---|---|---|---|
| `gas_spring_mount_locating_boss` | Ø 220.37 0.00/−0.08 (CF), ⌖ Ø0.2 A B | 213668-002 sh 2, G7, DETAIL B | matches |
| `gas_spring_mount_cover_locating_boss` | Ø 58.458 ±0.013 (CF), no frame | 213668-002 sh 2, B5, DETAIL D | matches |
| `tan_link_mount_gas_spring_pilot_bore` | 2X Ø 220.42 +0.08/0.00, ⌖ Ø0.2 A B | 215198-A sh 1, G5, SECTION C-C | matches (the text starts on the 6/5 border, mostly in 5) |
| `piston_cover_pilot_bore` | Ø 58.572 ±0.025, ⌖ Ø0.05Ⓜ A B | 214958-002 sh 3, F7, SECTION CUT A-A | matches |
| `tan_link_mount_bore` (zone only) | Ø 12.290 ±0.010 | 215198-A sh 2, C11 | C11 is right |
| `…screw_shank_race_to_countersunk` | NAS1153 Z .0040 | spec sheet 2, TABLE II | `per_length` is byte-identical to its sibling `…sealed_to_race`, which was already reviewed |

- **min/max are transcribed, not computed.** Each node's min and max equal the
  printed limits: 220.29/220.37, 58.445/58.471, 220.42/220.50, 58.547/58.597.
  Each nominal is the printed basic size, not a midpoint. One-sided bands keep
  the nominal at the printed value. That is correct per the SOP.
- **The exports re-hash.** I re-hashed all four (213668-002 `dea285f5…`,
  215198-A `7b35fde1…`, 214958-002 `60ab1edc…`, NAS1151-NAS1158
  `5b380132…`). Every `runs` list equals the set of drawing-checker
  `runs.jsonl` rows that carry that sha. That is six runs for 213668, one for
  215198 and one for 214958. The spec's `runs: []` is correct.
- **The exports point outside this repo** (drawing-checker's drawings inbox).
  That is the same pattern every sibling v2 citation of these drawings uses, so
  it is not new to this diff and I did not file it again.
- **Confidence is honest.** All four sizes are `traced`, and each band is
  printed in the cited callout. No `parts_list` or `workbook` citation was
  added.

**I also spot-checked lines signed `checked`** against the source myself:
`hub_main_bearing_bore` (212966-006 sh 3: Ø 202.140 ±0.015, ⌭ 0.02, ⊥ Ø0.015 A,
datum B), `gas_spring_mount_flange_to_end_stop` (213668-002 sh 1 note 12,
⌓ 1 U.O.S.) and `piston_cover_flange_to_end_stop` (214958-002 sh 3:
82.154 ±0.020, D5). All three are as signed.

**The needs-Jeff claims hold.** `fits.json` fits the mount bore's binding at
r 2.415 (Ø 4.830, the bushing bore, not Ø 12.290). The hub side of the clocking
pattern fits r 2.75 (Ø 5.50) and the mount side r 2.90 (Ø 5.8). The lesson is
right that v2's features are filed there under v1's topology id.

**2. Signs, 2b. corners, 3. LMC/MMC, 5. nominal in band.** No term list
changed. The new sizes enter only gap edges' end diameters, and no study row
stands on those edges. Each size has `min ≤ nominal ≤ max`. No `lmc`/`mmc` was
added. `fold()` is untouched (no `tolerance_stack/` change).

**4. RSS / study figures.** The kinematic projection's −7 stop reads
±2.865733 worst case and ±1.063582 RSS, as the lesson says. The lesson says
132 figures are unchanged. That is consistent with the diff: no edge any study
folds gained or changed a value. The new per-length rate sits on a span that no
stop reads, per the lesson, and the stop totals are identical.

**6. Castellated hardware.** None in the changed lines. Exit.

**7. Traced ratio.** This handoff is not one of the stacks in the ratio. It
adds 4 `traced` sizes and 1 `traced` rate to v2's topology and no
`inferred`/`untraced` value.

**Fit arithmetic** in the lesson re-derives: 220.42−220.37 = 0.05 to
220.50−220.29 = 0.21, and 58.547−58.471 = 0.076 to 58.597−58.445 = 0.152.

## The lesson's numbers

I re-derived them from its own per-line table. There are 94 rows: 87 checked,
5 corrected, 2 needs_jeff, and 40 features. The median is 0.23 min, the mean
0.405 and the sum 38.1 min. 263 − 94 = 169 unsigned. The share table sums to
2.865, and 1.693 is 59.1% of it. The "7 lines carry 11.3 of 13.5 extra
minutes" figure depends on an unstated baseline, so I could not re-derive it.
I let it stand as the author's own measurement.

## Scope

- **`apps/viewer/tests.js`** sits inside the `apps/` fence. The lesson says so
  and gives the reason: the `[real]` crop walk used the pilot bore as its
  "no size, no crop" case, and the correction gave it a crop. Only a test pin
  moved, and no app code changed. I accept it.
- **`scripts/run_viewer_browser_tests.mjs`'s Checklist suite** now signs "the
  first unsigned feature". See finding 1.
- **The projections in the main checkout were rebuilt by hand from this
  branch.** Now that it fast-forwards onto integration, those stamps pair with
  the merged tree (the viewer tier printed `paired with this tree`).

## Findings

1. **should-fix — the Checklist browser suite runs out of subjects as the plan
   succeeds.** The suite now picks `list.lines.find(… !signedLines.has(l.id) …)`
   from the live log. Once every feature with four questions is signed, `boss`
   is `undefined`, and the suite times out on a selector with no reason given.
   This is the third sighting of the overlay's "`[real]` suite gated on live log
   state" class. Filed as
   `docs/issues/ISSUE_20261210_the_checklist_browser_suite_needs_an_unsigned_feature_the_plan_signs_them_all.md`.
   I added the sighting to the overlay entry.
2. **nit — `found_by:` in the two new issues** names
   `docs/sessions/HANDOFF_…` (the staged path). It resolves by slug, so I left
   it as is.

No blockers. No design surface changed (no app code, CSS or copy).

## Tests

TESTS_PLACEHOLDER

## Found on arrival

Main checkout `C:\workspace\tolstack`: clean, on `master` at `ae6007c7`.

## Fixed inline

Nothing in the work. My own artifacts: this report, one issue, and one overlay
sighting.
