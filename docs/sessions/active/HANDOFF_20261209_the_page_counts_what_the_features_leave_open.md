---
priority: high
depends_on: []
model: opus   # design-sensitive viewer change; the merged page is looked at with vision
hitl: false
---

# HANDOFF 2026-12-09 — the_page_counts_what_the_features_leave_open: the study's header counts the old first cut's refusals, so a half-closed study reads as untouched

Source: Jeff's note, 2026-12-08: "Loading up the new (non legacy) pitch
system model, blade pitch at the end stops, the contribution column says
'incomplete - 26 refused', tons of rows are still reporting 'no value' etc."
Measured 2026-12-09 on trunk
(`C:\workspace\tolstack\data\projections\viewer\kinematic\kinematic_studies.json`,
study `vpa_end_stop_v2_blade_pitch_at_the_stops`):

| what the page counts | what the feature study says |
|---|---|
| "incomplete · 26 refused": the first cut's rows (`stops[].rows`, 45) whose `display.refused` is true | `composed.stops[].rows` (54): −7 has 18 terms, 20 held at zero, **16 open**; +72 has 14, 24, **16** |
| a refused first-cut row prints no value | the features value 13 of those 26 (most are zeros Jeff ruled or a press fit holds) |

The count comes from `apps/viewer/views/kinematic.js` (`linkageRefused`,
around line 1105, and the foot at `refusedAtFoot`). So the number Jeff reads
did not move while the study behind it went from nothing to 38 of 54 rows.

Baseline: `integration`. Scope: `apps/viewer/` (the kinematic view, its
tests and fixtures) and `docs/` where the page is described. Do NOT touch
`tolerance_stack/`, the topology files or Jeff's binding log: four other
handoffs own them tonight and change what the projection holds, not its
shape. If you need a projection key that is not there, file it; do not add it.

## Deliverables

1. **The header and the foot count the feature study's open rows** wherever a
   study carries a composed block: "16 open" today, not the first cut's 26.
   A study with no composed block keeps today's count. The word is an
   everyday one, not "refused".
2. **Every row shows what the features say.** A term shows its figure, a row
   held at zero shows zero and why in two or three words (ruled zero, press
   fit, no play), an open row shows what it waits on. No row the features
   value prints "no value".
3. **An open row says who it waits on, in everyday words**, from the row's
   `reason` and `detail`: a tick of Jeff's (with the link that opens that
   surface's form), a drawing or datasheet not in hand (named), or work not
   built yet. Three groups at most, countable from the header: for example
   "16 open: 2 your tick · 3 a drawing · 11 being built". The mapping from
   reason to group is one table in the code, generated or paired like the
   other vocabularies (`CLAUDE.md`, "The JavaScript half of that class is not
   paired, it is generated").
4. **The first cut stays one click away, not in the way.** Its figure is
   already beside a derived row; keep that. It no longer drives any count,
   badge or "incomplete" word on a study that has a composed block.
5. **Jeff's UI rules bind**: no sentence explaining the page, no internal
   name where a plain word exists (a row's edge id stays on hover), every
   claim opens to its evidence, tables over prose.

## Definition of done

- On the merged tree, served on a spare port over a scratch copy of the data
  (never 8000), the end-stop model's "Blade pitch at the end stops" shows the
  new header, and you have looked at it with vision at 3840 × 2160: one shot
  of the header and the first screen of rows, one of an open row of each
  group, one of a row held at zero. Shots in
  `docs/sessions/lessons/shots/the_page_counts_what_the_features_leave_open/`.
- The older model's study (`vpa_pitch_linkage_blade_pitch_at_the_stops`, 6
  rows, no refusals) looks as it did: one shot.
- The exploratory click-around `CLAUDE.md` asks for, before the checks.
- Default tier, the two fast node tiers, and the browser runner with `--only`
  for each suite you changed. A fixture carries a composed block with all
  three row kinds and all three groups.
- Lesson (`docs/sessions/lessons/LESSONS_20261209_the_page_counts_what_the_features_leave_open.md`):
  the reason-to-group table as built, and any reason you could not place.
