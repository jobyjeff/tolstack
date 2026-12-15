---
type: bug
priority: med
status: resolved
area: viewer/browser-tier
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261212_the_pane_answers_a_hover_while_it_opens.md
handoff: docs/sessions/HANDOFF_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md
resolution: 10d0cf2a moves the 212475-003 race under the hub on v2's map (the map 32/32) and prints the sheet's rulings in its side column (the sheet 11/11)
---

# Two [real] browser checks are red on integration since the blade's axial chain landed

Found by the review of `the_pane_answers_a_hover_while_it_opens`, 2026-12-13.
Both reproduce on integration alone (`59d43c76`, detached worktree, scratch
root built from it, `--only` each). On this review's merged tree they fail
the same way, so they are not that handoff's. The last whole tier on record
with 56/56 was `a_sign_press_is_one_event_and_says_so_while_it_writes`'s, on
tree `7e818fac`. Since then integration took
`the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered`
(`632ffcaa`, merged by dispatch at Complete as `9cb57a52`; its review did not
land the merge). That handoff changed v2's topology, which is what both
checks read. Nothing else that landed in that window touches the map or the
sheet.

1. **"the map (the counts on both models …)"**, 31/32. The red sub-check:
   `[real] the map draws the model's counts: … each once, and the layout
   reports no defect`. The counts match (`bodies 5, parts 40, features 139,
   dimensions 115, interfaces 67`). The defect is the layout's own note:
   `interfaces pitch_link_bolt_in_straight_bushing and
   pitch_link_straight_bushing_transition_fit cross`.
2. **"the study's one sheet (one landscape letter page …)"**, 10/11. The red
   sub-check: `[real] the sheet prints on one landscape letter page`. The
   study's sheet no longer fits one page.

To reproduce:

    node scripts/run_viewer_browser_tests.mjs --repo <root built from integration> --only "the map (the counts on both models"
    node scripts/run_viewer_browser_tests.mjs --repo <root built from integration> --only "the study's one sheet"

The fix is either the map layout file and the sheet's fit, or the checks, if
the new rows are meant to be there. That is the blade-chain handoff's own
follow-up.

**2026-12-14 (triage sweep):** reproduced on the batch-merge candidate and on trunk after the merge (`338cf1d3`), merged past as a known red. Fix staged: `docs/sessions/HANDOFF_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md`.

## 2026-12-14 triage sweep

Triaged into the_blade_chains_new_v2_rows_turn_three_real_checks_red (staged by this sweep's merge worker).

**2026-12-14 (resolved, the_blade_chains_new_v2_rows_turn_three_real_checks_red, `10d0cf2a`):** the map's crossing was always in the layout's first pass and was cleared by its twelve repair tries; the hub shoulder's shared run with the race's shrink fit sorted first and spent them. Under the hub the race's two routes are apart from the first pass, and the map is 32/32. The sheet overflowed by about 55 px; the rulings now print in its side column, and the sheet is 11/11 on one page. Both on a root rebuilt from `10d0cf2a`. Lesson: `docs/sessions/lessons/LESSONS_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md`.
