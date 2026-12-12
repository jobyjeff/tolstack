---
priority: high
depends_on: [the_blade_root_is_a_line_through_its_two_bearings]
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — the_last_three_bodies_are_worked_down_the_hit_list: verify, correct and sign the blade's, the two links' and the across-bodies lines

Source: Jeff, 2026-12-10: agents "verify/correct and sign off on each and every
one"; plan of record `docs/PLAN_many_streams.md` (decision 2, acceptance A2);
staged by `batch_1_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261211_batch_1.md`). Baseline: `integration`
with `the_pitch_plate_is_worked_down_the_hit_list` merged (read its lesson's
rate and its unclear questions first) and, since the strategy session of
2026-12-11, `the_blade_root_is_a_line_through_its_two_bearings` after it: the
blade root's bearing nodes and fits are re-authored there, so read its lesson
and count the blade's lines again before you start (the numbers below are
batch 1's). Where this handoff tells you to sign a blade-root line `wrong`
against the two-bearings issue, check the line as that handoff left it
instead. Scope: `docs/topologies/topology_vpa_end_stop_v2.json`
for corrections, sign-off events through `scripts/review_model.py` into
`C:\workspace\tolstack\data\inbox\model-review\`, crops through their builder.
Do NOT touch `apps/`, `tolerance_stack/`, `scripts/`, v1's topology, or a line
of the base or pitch-plate bodies.

## Why

After the base (94 lines, 2026-12-10) and the pitch plate (100 lines), 69
lines of v2 remain unsigned: body `blade` 45 (18 features, 27 edges), body
`pitch_link` 11 (6, 5), body `tan_link` 11 (6, 5) and the 2 edges under
"Across bodies" (`pitch_link_length`, `tan_link_length`). When this lands,
acceptance line A2 can be measured as a count of lines that *un-signed*
rather than lines never signed.

## Deliverables

1. **Every unsigned line of `vpa_end_stop_v2`, read against its source.**
   `review_model.py --data-root C:\workspace\tolstack\data list --topology vpa_end_stop_v2 --state not_checked`
   lists them; work body by body (`--body blade`, `--body pitch_link`,
   `--body tan_link`, then the two across-bodies edges). The procedure is the
   base body's lesson's (`LESSONS_20261210_the_first_body_is_worked_down_the_hit_list.md`):
   the sheet, not the note; `fits.json` matched on the node; pictures in the
   background.
2. **The blade's lines carry two known questions; sign them as what they are,
   do not resolve them.** `hub_blade1_root_bearing_bore` is a third spelling of
   the outboard bearing (fresh read F3, `ISSUE_20261202_the_blade_roots_two_bearings_are_one_node_...md`
   addendum): sign its lines `wrong` with the issue in the evidence, unless a
   strategy ruling has landed by then (check `docs/issues/` for its status
   first). `pitch_arm_bolt_shank_at_link_bore` has one station for two tabs
   (F11, `ISSUE_20261210_the_pitch_arm_bolt_has_one_station_for_two_tabs.md`):
   `needs_jeff` with the issue's question. The blade-root features whose
   standing faces are on blade 1's mesh answer `surface_is_this_feature` from
   the fit, not from an empty form.
3. **Correct what is wrong the same session**, as the previous slices did;
   a binding you doubt is a proposal and a `needs_jeff` line.
4. **Sign every line** through a report (`--from-report`, dry-run first).
5. **Record the rate** as before, and in the lesson compare the three bodies'
   rates side by side (base, plate, these): lines per minute of reading,
   corrections per hundred lines, the exceptions' share of the minutes.
6. **Rebuild into a scratch root and read the Checklist** served from it:
   no `not_checked` line left on v2 except those your corrections un-signed,
   each named; the end-stop header's signed count.

Sites a correction reaches: as the pitch plate handoff states. The two
across-bodies edges are read after `the_fresh_reads_sure_findings_are_entered_in_the_model`
made `pitch_link_length` traced; sign what is there.

## Definition of done

- `review_model.py list --topology vpa_end_stop_v2 --state not_checked` prints
  only lines your own corrections un-signed, or nothing.
- On a page served from a scratch root built from your branch:
  `?topology=vpa_end_stop_v2`, Checklist, every blade, link and across-bodies
  row signed; `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops`'s header
  count of signed lines; screenshots in the lesson's shots folder, a picture
  per correction.
- Default pytest tier once, the two fast node tiers; the browser Checklist
  suite only if its fixture moved.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_the_last_three_bodies_are_worked_down_the_hit_list.md`):
  the three-body rate comparison, every correction, every `needs_jeff` and
  `wrong` line with its issue, and the study figures that moved.
