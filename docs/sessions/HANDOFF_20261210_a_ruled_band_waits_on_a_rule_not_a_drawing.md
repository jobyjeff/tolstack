---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-10 — a_ruled_band_waits_on_a_rule_not_a_drawing: the study sheet stops telling its reader a document is missing

Source: the 2026-12-10 triage sweep, from
`docs/issues/ISSUE_20261210_a_ruled_band_with_no_callout_is_counted_as_waiting_on_a_drawing.md` (med).
Jeff sends this sheet, so its wording matters. Baseline: master after the 2026-12-10 batch merge.
Scope: the kinematic composer's gap reasons (Python side), `apps/viewer/views/kinematic.js`
(`VA.KINEMATIC_COMPOSED_GAP_REASONS`), and their tests. Do NOT touch the topology page's
chevron/divider. The staged `the_chevron_check_says_why_it_is_red` owns that.

## Deliverables

1. **A ruled band with no callout is "being built", not "a drawing".** On the merged tree, the
   study page's header reads "20 open: 2 a drawing · 18 being built". The one-page sheet then lists
   `blade_outboard_bearing_od_to_bore` ("KP52BFS428 ball bearing, blade 1 outboard: outer ring to
   inner ring bore") under "2 rows wait on a drawing". The drawing is in hand: MS27642G is in the
   specs inbox (fetched 2026-12-09), and Jeff ruled the bearing equal to MS27642-52 that day. The
   row is a composed gap with reason `no_callout_text`. What it actually waits on is a rule that
   reads a ruled band's kind. `VA.KINEMATIC_COMPOSED_GAP_REASONS` maps `no_callout_text` to
   `drawing`. That mapping was right for a citation that quotes no callout text, and it is wrong
   for a ruled band.
   Suggested fix (the issue's): have the composer emit a distinct reason for a ruled band with no
   callout, and map it to `built`. Keep `no_callout_text` → `drawing` for the citation case. The
   fact reaches every site: the page header's counts, the sheet's grouped list, the row's own
   open-reason text, and any count pin or fixture that restates "2 a drawing". Name them all.
2. **Leave the band's own reading alone.** It is filed separately as
   `ISSUE_20261209_the_outboard_bearings_ruled_band_reads_ms27642s_eccentricity_as_a_centre_distance_on_no_sheet.md`.
   Cross-reference it in the lesson, and do not fix it here.

## Definition of done

- After `scripts/rebuild_projections.ps1` in your worktree (CLAUDE.md: rebuild BEFORE the tiers),
  the study page header and the one-page sheet show the row under "being built" with the new
  reason. Include a screenshot in the lesson.
- The default pytest tier, the two fast node tiers, `--only` browser runs for the kinematic study
  page suite, and the witness runner with `--only` for any spec you touch, per CLAUDE.md.
- Lesson (`docs/sessions/lessons/LESSONS_20261210_a_ruled_band_waits_on_a_rule_not_a_drawing.md`).
