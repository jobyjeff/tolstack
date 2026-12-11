# Batch 1, walked and counted (2026-12-11)

**The count: 291 on 2026-12-10, 192 today** (20 open rows + 169 lines not signed + 3 acceptance lines failing). It fell by 99: 94 lines signed, 5 acceptance lines turned to pass, 0 study rows closed.

Walked on `integration` `aea1aff6`, every batch 1 handoff merged, served from a scratch copy of the data on port 8898 at 1900 × 1150 (your window). **None of batch 1's code is on trunk** (`git log integration ^master` is 116 commits), so 127.0.0.1:8000 still shows the page before the batch; the deep links below are for after the batch merge. Port 8000 was not served or rebuilt.

| | files | digest of `data/inbox/feature-identity/` |
|---|---:|---|
| before the walk | 211 | `26c911f08cdbf81ce05fb50039dec15de1a2d32da499c8fa0ed24be1b5f33b43` |
| after the walk | 211 | `26c911f08cdbf81ce05fb50039dec15de1a2d32da499c8fa0ed24be1b5f33b43` |

Your sign-off log (`data/inbox/model-review/`) is 95 files before and after. The one sign-off made from the page landed in the scratch copy only.

## The acceptance list, today

| # | Line | Today | Picture |
|---|---|---|---|
| A1 | Every row of "Blade pitch at the end stops" has a value or names what it waits on; none reads "being built" | **fails**: the header counts 20 open, 1 a drawing, 19 being built; the grid shows 5 of them | [header](shots_20261211_batch_1/A4_kinematic_header.png) · [the grid](shots_20261211_batch_1/A1_grid.png) · [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops) |
| A2 | Every line of the hit-list is signed off | **fails**: 94 of 263 signed on v2 (169 not), 0 of 178 on v1; 2 need you | [Checklist v2](shots_20261211_batch_1/A2_page_vpa_end_stop_v2.png) · [v1](shots_20261211_batch_1/A2_checklist_vpa_pitch_linkage.png) |
| A3 | The picture shown for a selected feature or row is its own citation, or there is none | **passes** on 8 features, 4 edges and 5 grid rows: the pilot bore shows its Ø 58.572, the clamped face shows no picture and says what it stands on, a datasheet value shows its row with the cell named | [pilot bore](shots_20261211_batch_1/A3_node_piston_cover_pilot_bore.png) · [clamped face](shots_20261211_batch_1/A3_node_tan_link_upper_inner_race_clamp_seat.png) · [race bore](shots_20261211_batch_1/A3_node_pitch_link_lower_inner_race_bore.png) · [a grid row](shots_20261211_batch_1/A6c_row_tangential_face.png) |
| A4 | Every value cited to a drawing is linked to a parsed element or is a named hand reading | **passes as written**: 0 values with neither; 13 of 107 linked (v2: 13 linked, 74 hand reading; v1: 0 and 20). By the 12-10 reading ("0 of 103 linked") it would still fail | [the hub study](shots_20261211_batch_1/A4_hub_totals.png) · [the header](shots_20261211_batch_1/A4_kinematic_header.png) |
| A5 | With a study selected, its path through the map is one continuous heavy line and everything else is one dim level | **passes** on all 4 v2 studies and 3 of v1's: lit marks at one strength (opacity 1, 9 px), unlit at one (0.22); one piece on every chain study, and on the kinematic study one piece plus the two link-length bars | [kinematic](shots_20261211_batch_1/A5_v2_vpa_end_stop_v2_blade_pitch_at_the_stops.png) · [feather stop](shots_20261211_batch_1/A5_v2_vpa_end_stop_v2_feather_stop_axial_position.png) · [v1](shots_20261211_batch_1/A5_v1_pitch_system_end_stop_minus7.png) |
| A6 | Every button on the page changes what is shown | **passes**: 31 controls clicked on the model, the kinematic study and a chain study, each changed something; Fit is drawn only off its fit, Collapse only where it folds a row | [Unused hidden](shots_20261211_batch_1/A6_kinematic_02_Unused.png) · [Groups](shots_20261211_batch_1/A6b_groups_one_off.png) · [palette](shots_20261211_batch_1/A6b_view_changed.png) · [stop buttons](shots_20261211_batch_1/A6c_plus72_pressed.png) |
| A7 | Binding views: defaults set outside the right-click menu, the menu holds the one binding's overrides | **passes**: Display → "When a feature opens" holds the three defaults; the form and the scene menu hold the same three for one feature; an override is marked and survives a default change; ↺ takes it back | [defaults](shots_20261211_batch_1/A7_1_display_defaults.png) · [scene menu](shots_20261211_batch_1/A7_3_scene_menu.png) · [override](shots_20261211_batch_1/A7_4_override_set.png) |
| A8 | A new export of a linked drawing dropped in the inbox changes the linked values and shows what changed | **fails, not built**: nothing runs drawing-checker's index or this repo's rebuild on a drop; 212966-006 has one export, so there is no change to show. The page's half (the list of changes) was proved on a copy of the index on 12-10, not today | [the hub study's links](shots_20261211_batch_1/A8_hub_study_links.png) |

A4 is the line the list should re-word: it passes today by its own words and fails by the number the plan watches (13 of 107 on a direct link).

## Off the list

Ten minutes with no script, both models, every study, the pane, the Checklist, a stack page, a small window. Each line has a picture.

| # | What | Picture |
|---|---|---|
| 1 | **"One-page summary" shows an untrue page for about two seconds.** Before the sheet loads the page reads "No topology projection. It is built in the tolerance-stack repository." with two "Connect folder" buttons and a wrapped "How to read this". The sheet then appears and is right. | [2 s after the click](shots_20261211_batch_1/A6b_sheet.png) · [the sheet](shots_20261211_batch_1/A6d_sheet_direct.png) |
| 2 | **At 1366 × 768 the study header loses the −7 verdict.** The +72 line wraps to three lines and the −7 line is below the fold of the results pane, so a laptop reader sees one stop. | [1366 × 768](shots_20261211_batch_1/off_17_small_window.png) |
| 3 | **The pitch-link stack says a drawing is missing that is in hand.** "Pitch link to pitch plate grip length", element 1: "that drawing is still not in data/inbox/specs/, so nothing in this repo can re-read it" and "no crop — unresolvable". `214820-002 A.1` has been in drawing-checker's inbox since 2026-12-09 (fresh read F14, row 12). | [the stack page](shots_20261211_batch_1/off_15_stack_page.png) |
| 4 | **Clicking a part in the tree shows nothing.** The row lights, the Preview stays "PREVIEW", the map and grid do not answer. A part has no picture by design (12-10); it also has no words. | [a part selected](shots_20261211_batch_1/off_09_tree_part.png) |
| 5 | **The address never follows what is selected.** Switching the model, picking a study, a node, an edge or a part leaves the URL as it was; only the pane view and the sweep pose are written. Reload keeps what the URL carried and loses the rest; a copied link does not show what the reader saw. | [v1 chosen, URL unchanged](shots_20261211_batch_1/off_02_other_model.png) |
| 6 | **The Unchecked filter folds what it finds.** It leaves the parts closed with counts ("1 of 3"), so a reader opens each part to reach a line; Next walks them only once a form is open. | [Unchecked](shots_20261211_batch_1/off_10_filter_unchecked.png) |
| 7 | **A cancelled folder pick shows the browser's exception.** Signing a Checklist line with no folder granted prints "Failed to execute 'showDirectoryPicker' on 'Window': The user aborted a request." under the Sign button. With a folder the refusal reads "answer every question" and a signed line reads "jeff · 12-11" whoever signed it. | [exception](shots_20261211_batch_1/off_40_sign_no_answers.png) · [refusal](shots_20261211_batch_1/off_46_sign_unanswered.png) · [signed](shots_20261211_batch_1/off_47_after_sign_granted.png) |
| 8 | **The grid lists 5 of the 19 "being built" rows.** The other 14 are the hub chain's, which the kinematic grid does not list (filed 2026-12-09, `ISSUE_20261209_the_kinematic_grid_shows_no_row_for_the_edges_beside_the_hub_chain.md`); the sheet lists all 19. | [grid](shots_20261211_batch_1/A1_grid.png) · [sheet](shots_20261211_batch_1/A6d_sheet_direct.png) |
| 9 | **A right-click on a tree row showed nothing in three tries and worked in the fourth.** The three were while the pane reported 12 to 15 parts loaded, the fourth at 17; the menu needs the pane loaded and says nothing until then. | [nothing](shots_20261211_batch_1/off_52_tree_menu_part.png) · [the menu](shots_20261211_batch_1/off_54_tree_menu_still_part.png) |
| 10 | **The toolbar wraps** to a second line at 1900 px once the pane's three view buttons are drawn, with Groups and View alone below. | [toolbar](shots_20261211_batch_1/A6b_groups_menu.png) |
| 11 | At half of your window the map is a 117 px strip (filed 12-10, `ISSUE_20261210_at_half_of_jeffs_window_the_map_region_is_a_strip_120px_wide.md`). | [half window](shots_20261211_batch_1/A5_half_window_kinematic.png) |

What worked without a note: the map by mouse (a box, a pin, an edge each open their Preview), hover lights the row, Reset view after an orbit, Next through 17 → 20 of 21 Unchecked with Snap on, the pane's collapse and handle, Side by side / 3D / DAG, Export points' panel, the lightbox, the "4 older" exports, "attach to 3D", Reload with a deep link, the v1 studies, the Checklist's row and its sign-off with a folder, and no console error on any page.

Items 1, 2, 3, 7 and 10 are defects (filed, and in batch 2's page handoff); 4, 5, 6 and 9 are confusing (filed with a suggestion each); 8 and 11 are known.

## The count

| Date | Open rows | Lines not signed | Acceptance failing | Count | By |
|---|---:|---:|---:|---:|---|
| 2026-12-10 | 20 | 263 (112 features, 151 edges of v2) | 8 | 291 | strategy session |
| 2026-12-11 | 20 | 169 (v2: 94 of 263 signed; v1's 178 not counted) | 3 (A1, A2, A8) | 192 | batch 1's reviewer |

The 20 open rows by reason: 8 `locates_no_joint` (hub datum rows), 3 `no_pin`, 2 `no_rule` (profile), and one each of `held_by_the_feature`, `no_length`, `unresolved_loop`, `no_footprint`, `contact_no_closed_form`, `no_ruled_rule`, `no_value`. −7: ±2.817 worst case (misses by 0.825), ±1.059 RSS (meets by 0.933); +72: ±1.300 / ±0.358. Unchanged since 12-10.

## The rate (arithmetic on batch 1's lessons and the board's clock)

| Measure | Value | From |
|---|---:|---|
| Lines signed | 94 | the first body |
| Lines per agent hour, reading alone | 171 | 94 lines / 33 min of session clock (the lesson's own measurement) |
| Lines per handoff hour, review included | 63 | 94 / 1.50 h from staged → active to active → completed |
| Corrections per hundred lines | 5.3 | 5 corrected of 94; plus 2.1 per hundred `needs_jeff` |
| Links made per drawing | 13 | 212966-006: 12 on the evidence in 0.1 s, 1 after a 2-minute look |
| Rows closed | 0 of 20 | no batch 1 handoff worked a study row |
| Batch wall clock | 12.4 h | 2026-12-10 16:14 → 2026-12-11 04:37 PST, first launch to last completion |
| Handoff hours, summed | 25.1 h | seven handoffs, up to three in parallel |
| Review rounds | 1, 1, 1, 1, 2, 2, 3 | the hit-list, the slice and the view defaults needed more than one |
| Test-tier hours on the ledger | 15.7 h | 121 rows; 8.6 h are the review's merge tiers, one whole browser tier ran 70 min (over its 30-min budget) |

<details><summary>Per handoff: clock from launch to completion</summary>

| Handoff | Launched | Completed | Hours | Rounds |
|---|---|---|---:|---:|
| a_feature_shows_its_own_citation_or_none | 12-10 16:14 | 12-10 18:52 | 2.65 | 1 |
| every_feature_and_edge_is_on_a_hit_list | 12-10 16:14 | 12-10 20:19 | 4.09 | 2 |
| the_whole_model_is_read_once_more_against_the_drawings | 12-10 16:26 | 12-10 17:10 | 0.74 | 1 |
| a_slice_of_the_model_reads_its_values_from_the_parsed_drawing | 12-10 18:24 | 12-11 00:47 | 6.38 | 2 |
| the_display_buttons_act_and_the_active_path_is_one_heavy_line | 12-10 18:53 | 12-10 22:02 | 3.15 | 1 |
| the_first_body_is_worked_down_the_hit_list | 12-10 20:20 | 12-10 21:50 | 1.50 | 1 |
| view_defaults_sit_outside_the_binding_menu_and_overrides_inside | 12-10 22:02 | 12-11 04:37 | 6.58 | 3 |

Times are the board commits on `integration` (`board: <slug> staged -> active` and `active -> completed`). The view-defaults handoff's 6.6 h hold two review rounds overnight; the slice's 6.4 h hold one. Where the hours went, by role: the test ledger holds 4.1 h of tactical runs and 11.6 h of review runs for these seven.
</details>

<details><summary>How batch 2 is sized from it</summary>

The pitch plate (100 lines) at 171 lines an hour of reading is 0.6 h plus its exceptions; the base body's exceptions (7 of 94 lines) took 83% of its extra minutes. One session each for the plate and for the last three bodies (69 lines). Four more drawings at the slice's rate (21 sure links in seconds, 16 looks at 2 minutes) is under an hour of reading. Four open rows that wait on nothing but work are one session of rule-writing.
</details>

## Not looked at

- A8's drop itself: no second export of a linked drawing exists, so no change list was seen today; the 12-10 proof ran on a copy of the index.
- Your own sign-off on 8000 with a real folder grant: the one sign-off here used the scratch harness's grant.
- v1's 178 hit-list lines are not in the count (the 12-10 row counted v2 only); they stand at 0 signed.
- The whole browser tier and the witness gate (the review's); the real-geometry passes of the annotate check.
- The page as printed from the sheet, any browser but Chrome, any width under 1366.
- Jeff's two asks of 12-10 (edges coloured by contribution and animated; a picture of each bound face in the Preview) are not in batch 2: the fixes, the fresh read's findings, the hit-list and the open rows filled it. They stay next in the plan's order.

## Batch 2, staged

Eight handoffs: seven in three lanes, and one closing reviewer. They are committed at this branch's `docs/sessions/` root, not the main checkout's: the worktree guard refused the `git add` there (`ISSUE_20261211_a_batch_reviewer_cannot_stage_the_next_batch_in_the_main_checkout.md`, `audience: strategy`), so the board sees them once this branch is merged. Lane A (the topology file, in order): `the_fresh_reads_sure_findings_are_entered_in_the_model` → `four_open_rows_close_on_what_is_already_in_hand` → `the_pitch_plate_is_worked_down_the_hit_list` → `the_last_three_bodies_are_worked_down_the_hit_list` → `four_more_drawings_are_linked_to_their_parsed_callouts`. Lane B (the two web apps): `the_small_findings_of_the_batch_1_walk_are_fixed`. Lane C (the rebuild rail): `a_projection_reads_stale_when_a_linked_drawing_is_re_exported`. Then `batch_2_is_walked_counted_and_the_next_is_staged`.

Work for another repo, filed with `audience: strategy`: drawing-checker's index build runs by hand (A8's first gap), already `ISSUE_20261210_what_drawing_checkers_callout_index_lacks_for_linking.md` and the trigger issue.
