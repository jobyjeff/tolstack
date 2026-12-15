---
priority: high
depends_on: []
model: opus
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-14 — the_blade_chains_new_v2_rows_turn_three_real_checks_red: three [real] checks the blade's axial chain turned red are made green on what the chain now says

Source: the 2026-12-14 triage sweep's batch merge (`dispatch/docs/sessions/lessons/LESSONS_20261214_triage_sweep.md`),
which merged past these reds into trunk at `338cf1d3`, plus two open issues:
`docs/issues/ISSUE_20261213_v2s_contact_suggestions_rebuilt_from_todays_data_no_longer_match_the_pinned_empty_seats.md`
and `docs/issues/ISSUE_20261213_two_real_browser_checks_red_on_integration_since_the_blades_axial_chain_landed.md`.
Baseline: trunk `338cf1d3` (integration fast-forwarded to it). All three reds arrived with
`the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered` (`632ffcaa`), which changed v2's
topology (`docs/topologies/topology_vpa_end_stop_v2.json`); none of them is red on the trunk before
that merge (`88ceea99`). Scope: `tests/test_contact_suggestions.py`, the v2 map layout and the
study sheet's fit (`apps/viewer/`, the layout/sheet builders under `scripts/`), and
`docs/topologies/` only where a fact is wrong. Do NOT touch the drawing-checker repo, or any other
topology's entries.

## Deliverables

1. **The contact-suggestions pin reads what v2 now holds.**
   `tests/test_contact_suggestions.py::test_real_v2s_seats_and_patterns_have_faces_but_the_two_named`
   pins `V2_NODES_WITH_NOTHING` = (`tan_link_upper_inner_race_flange_seat`,
   `tan_link_upper_inner_race_clamp_seat`, `pitch_arm_bolt_head_seat`). On a projection rebuilt at
   the merged tree (batch-merge candidate `c19e16b9`, 2026-12-14, inputs bridged from the main
   checkout) the nodes with nothing are:

   ```
   hub_blade1_inboard_bearing_shoulder   -- both parts are one 3D model at one place; its faces are not compared with ea...
   tan_link_upper_inner_race_flange_seat -- the parts meet, but no pair of faces passes the margins
   ```

   `hub_blade1_inboard_bearing_shoulder` is the blade-chain handoff's new node: "hub and the
   212475-003 race, **one node**", DETAIL G's face with the race's datum A seated on it, mesh face
   118, x 112.500 (that handoff's lesson). Its note says its two parts are one 3D model at one
   place. Decide which is true and say why in the lesson: (a) the node really is one 3D model
   (then it belongs in the pin, with a reason line in the comment's existing shape), or (b) the
   race should have its own mesh or occurrence (a `docs/topologies/part_mesh_aliases.json` alias
   or a missing install), and the data is what is wrong. Also say why
   `tan_link_upper_inner_race_clamp_seat` and `pitch_arm_bolt_head_seat` now have faces (the
   pin's comment says the NAS8703DU8 bolt has no mesh; the blade-chain handoff split its shank
   node into two tab stations). Do not drop an entry from the pin without that reason.
2. **The map draws v2 with no crossing interfaces.** Browser suite "the map (the counts on both
   models …)", 31/32. Red sub-check: `[real] the map draws the model's counts: … each once, and the
   layout reports no defect`. Counts match (`bodies 5, parts 40, features 139, dimensions 115,
   interfaces 67`); the defect is the layout's own note: `interfaces
   pitch_link_bolt_in_straight_bushing and pitch_link_straight_bushing_transition_fit cross`. Fix
   the layout so they do not cross. Do not loosen the check.
3. **The study's sheet prints on one landscape letter page again.** Browser suite "the study's
   one sheet (one landscape letter page …)", 10/11. Red sub-check: `[real] the sheet prints on one
   landscape letter page`. The new rows made it overflow. Make it fit by layout (density, columns,
   what is disclosed on hover rather than printed), not by dropping rows or shrinking type below
   the sheet's own floor. Keep the screenshots in `docs/sessions/lessons/shots/<slug>/`.

## Definition of done

- Rebuild the projections into a scratch data root built from your tree
  (`scripts/rebuild_projections.ps1 -Tree <worktree> -DataRoot <scratch>`, per CLAUDE.md), then:
  the contact test passes; `node scripts/run_viewer_browser_tests.mjs --repo <scratch> --only "the map (the counts on both models"`
  32/32 and `--only "the study's one sheet"` 11/11.
- Default pytest tier green apart from the known worktree-only reds; the two fast node tiers green;
  the witness runner once with `--only` for any guard you touched.
- Close both issues above with a `resolution:` naming the commit.
- Lesson (`docs/sessions/lessons/LESSONS_<YYYYMMDD>_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md`):
  which of (a)/(b) held for the shoulder node and the evidence; what the map's crossing was and
  how the layout now avoids it; the sheet's before/after height. Also say why the blade-chain
  handoff's own review did not catch these three (its review did not land the merge, per the
  browser issue).
