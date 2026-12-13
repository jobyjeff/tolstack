# Batch 2, walked and counted (2026-12-12)

**The count: 192 on 2026-12-11, 8 today** (5 open rows + 0 lines not signed + 3 acceptance lines failing). It fell by 184: 15 study rows closed, 169 lines signed (every v2 line), 0 acceptance lines turned. The same three lines fail as last time (A1, A2, A8). Counted v2 alone, as both earlier rows were; with v1's 178 unsigned lines it is 186.

Walked on `integration` `bf96371a`, every batch 2 handoff merged, served from a scratch copy of the data on port 8899 at 1900 × 1150 (your window) and 1366 × 768. **None of batch 2 is on trunk** (`git log integration ^master` is 113 commits), so 127.0.0.1:8000 still shows the page before the batch; the deep links below are for after the batch merge. Port 8000 was not served or rebuilt.

| | files | digest |
|---|---:|---|
| `data/inbox/feature-identity/` before the walk | 212 | `90253ff52b1bb606f89a77923f0614013ee30d72342d0ae905717e7a7433dabf` |
| `data/inbox/feature-identity/` after the walk | 212 | `90253ff52b1bb606f89a77923f0614013ee30d72342d0ae905717e7a7433dabf` |
| `data/inbox/model-review/` before and after | 268 | unchanged |

Every Sign pressed on the page landed in the scratch copy (eight events there, `0269` to `0276`; none in your log).

## The acceptance list, today

| # | Line | Today | Picture |
|---|---|---|---|
| A1 | Every row of "Blade pitch at the end stops" has a value or names what it waits on; none reads "being built" | **fails**: 5 open at each stop, 1 a drawing (the hub boss's place, which neither 212966 dash gives), 4 being built (the slide, the lug seat, two race profiles waiting on a rule). The grid shows two of the four at rest; the other three sit in the folded hub sub-stack | [header](shots_20261212_batch_2/A1_study_page.png) · [grid](shots_20261212_batch_2/A1_grid.png) · [sub-stack open](shots_20261212_batch_2/offb_30_hub_substack_rows.png) · [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops) |
| A2 | Every line of the hit-list is signed off | **fails on v1**: v2 is 261 of 261 signed (231 checked, 25 corrected, 0 wrong, 5 need you); v1 is 0 of 178. The grid is the list now, with its 2D, 3D and verified columns and the four counts over it | [v2 grid](shots_20261212_batch_2/A2_page_vpa_end_stop_v2.png) · [need you](shots_20261212_batch_2/A2_need_jeff_rows_vpa_end_stop_v2.png) · [v1](shots_20261212_batch_2/A2_page_vpa_pitch_linkage.png) · [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&review=needs_jeff) |
| A3 | The picture shown for a selected feature or row is its own citation, or there is none | **passes** on 10 features, 8 edges and 5 grid rows: the pilot bore shows its Ø 58.572, the clamped face and the pitch arm's face A show no picture and say what they stand on, a race bore shows its RBC row with the cell named, a linked 215735 edge shows the parsed callout's own box | [pilot bore](shots_20261212_batch_2/A3_node_piston_cover_pilot_bore.png) · [clamped face](shots_20261212_batch_2/A3_node_tan_link_upper_inner_race_clamp_seat.png) · [linked edge](shots_20261212_batch_2/A3_edge_pitch_plate_link_flanged_bushing_bore_to_seat.png) · [race bore](shots_20261212_batch_2/A3_node_pitch_link_lower_inner_race_bore.png) |
| A4 | Every value cited to a drawing is linked to a parsed element or is a named hand reading | **passes as written**: 0 values with neither; **46 of 120 on a direct link** (v2: 46 linked, 52 hand reading, 2 waiting on you; v1: 0 of 20). The study header reads 11 linked · 10 hand reading · 1 waits on you; the two waiting values are listed under "Linked values to look at" with why | [header](shots_20261212_batch_2/A6c_plus72_pressed.png) · [hub study](shots_20261212_batch_2/A4_hub_totals.png) · [the two waiting](shots_20261212_batch_2/offb_09_linked_values_open.png) |
| A5 | With a study selected, its path through the map is one continuous heavy line and everything else is one dim level | **passes** on all 4 v2 studies and 3 of v1's: lit marks at one strength (opacity 1, 9 px), unlit at one (0.22); one piece on every chain study, and on each kinematic study one piece plus the two link-length bars | [v2 kinematic](shots_20261212_batch_2/A5_v2_vpa_end_stop_v2_blade_pitch_at_the_stops.png) · [hub study](shots_20261212_batch_2/A5_v2_vpa_end_stop_v2_blade_bores_to_tan_link_mount_face.png) · [v1](shots_20261212_batch_2/A5_v1_vpa_pitch_linkage_blade_pitch_at_the_stops.png) |
| A6 | Every button on the page changes what is shown | **passes**: 27 controls clicked across the model, the kinematic study and a chain study, each changed something; Fit draws only after a zoom; the stop buttons swap the pose and the rows; the three pane views move the pane; the one-page summary no longer shows an untrue page first | [stop pressed](shots_20261212_batch_2/A6c_plus72_pressed.png) · [Groups](shots_20261212_batch_2/A6b_groups_one_off.png) · [sheet](shots_20261212_batch_2/A6b_sheet.png) · [pane view](shots_20261212_batch_2/A6c_paneview_3D.png) |
| A7 | Binding views: defaults set outside the right-click menu, the menu holds the one binding's overrides | **passes**: Display → "When a feature opens" holds the three defaults; the form and the scene menu hold the same three for one feature; an override is marked and survives a default change; ↺ takes it back | [defaults](shots_20261212_batch_2/A7_1_display_defaults.png) · [scene menu](shots_20261212_batch_2/A7_3_scene_menu.png) · [override](shots_20261212_batch_2/A7_4_override_set.png) |
| A8 | A new export of a linked drawing dropped in the inbox changes the linked values and shows what changed | **fails, not built**: nothing runs drawing-checker's index or this repo's rebuild on a drop; each of the five linked drawings has one export in the inbox, so there is no change to show. Since 12-11 the projection's stamp hashes the index and the link log, so the tiers read a stale build as stale; the page's banner cannot (`ISSUE_20261211_the_page_cannot_say_a_linked_drawing_was_re_exported.md`) | [hub study links](shots_20261212_batch_2/A8_hub_study_links.png) |

A4 is still the line the list should re-word (batch 1 said so): it passes by its words with 74 of 120 values read by hand.

## Off the list

Ten minutes with no script, both models, every study, the pane, the grid's Sign, a stack page, the sheet, a small window. Each line has a picture. The Sign block's writer is filed on its own (`ISSUE_20261212_a_sign_press_says_nothing_while_it_writes_and_every_press_in_that_window_writes_a_twin.md`); the rest are one issue (`ISSUE_20261212_small_findings_of_the_batch_2_walk.md`).

| # | What | Picture |
|---|---|---|
| 1 | **A Sign press says nothing, and every press made while it writes lands as its own event with the same number.** The button stays live and the row stays unsigned; the event landed 45 s later on a quiet box and about two minutes later while other steps ran, through the walk's folder grant (the writer reads all 268 files of the log on every press). Two presses gave two events both `seq 269`; three gave three events all `seq 271`; a press with nothing answered wrote a sign-off carrying the answers clicked afterwards. Your own grant is faster than the walk's, but the race and the late-read answers are the same at any speed. Your log was not touched | [filled](shots_20261212_batch_2/offb_41_sign_filled.png) · [after](shots_20261212_batch_2/offb_42_after_sign.png) · [unanswered press](shots_20261212_batch_2/offb_60_unanswered_press.png) · [one press](shots_20261212_batch_2/offb_70_after_one_press.png) |
| 2 | **The page draws nothing for 11 to 12 s** on the served root (the shell is hidden until the first read answers; the reads are 3 MB of topologies, 2 MB of kinematic studies, 0.9 MB of hit-list, the identity log and the crops index). Measured twice: the grid at 10.9 s and at 12.2 s | [at 2 s](shots_20261212_batch_2/offb_50_page_at_2s.png) · [first paint](shots_20261212_batch_2/offb_51_page_first_paint.png) |
| 3 | **"The joint" opens to "no joint block".** A disclosure at the top of the right column on the model page and the stack page, with nothing selected | [the joint](shots_20261212_batch_2/offb_02_model_page_settled.png) |
| 4 | **The "incomplete" chip's hover draws a verdict**: "… No single build is guaranteed — this joint needs selection at assembly, not a clean analytical answer", on a model you said is not verified and a sheet that calls neither figure the answer | [chip](shots_20261212_batch_2/offb_22_incomplete_clicked.png) |
| 5 | **Internal names on the page**: `scripts/bind_list_pictures.mjs` and `(signed wrong, event 0001)` in a signed row's evidence; `at bbox [117.0, 637.2, …]` on the arm bolt's edge; a handoff slug and a solver commit under "Where these numbers come from"; `not in data/inbox/specs/` on the pitch-link stack page (the washer, still untraced) | [evidence](shots_20261212_batch_2/A2_signed_row_preview_vpa_end_stop_v2.png) · [bbox](shots_20261212_batch_2/A3_edge_pitch_arm_bolt_head_to_shank.png) · [stack](shots_20261212_batch_2/offb_12_stack_untraced_rows.png) |
| 6 | **At 1366 × 768 the model grid's ELEMENT column runs past the column's edge** (1172 to 1392 in a column ending at 1366), so the 2D, 3D and verified words need a sideways scroll there and the three facts do at 1900 too (filed 12-12); **the kinematic page's stops table is below the fold** at 768, so a laptop reader sees the verdicts and not "5 open" | [grid](shots_20261212_batch_2/offb_24_1366_model_grid.png) · [kinematic](shots_20261212_batch_2/offb_25_1366_kinematic.png) |
| 7 | **"5 open" over two rows.** The hub chain's three open rows sit inside the folded sub-stack "Blade-root bores to the tan link mount · 3 open"; the header counts five and the grid shows two until the sub-stack is opened (it opens on a click in view) | [at rest](shots_20261212_batch_2/A1_grid.png) · [opened](shots_20261212_batch_2/offb_30_hub_substack_rows.png) |
| 8 | **A valueless edge still reads "DERIVED — the quantity a study computes"** beside its own "being built" or "waits on a drawing" (filed 2026-09-30; four sightings since) | [being built](shots_20261212_batch_2/offb_21_open_row_bushing_cylinder.png) · [a drawing](shots_20261212_batch_2/offb_31_open_row_fastener.png) |
| 9 | **The address never follows what is selected**, and the `?review=` filter stays in it after a study or the other model is chosen (batch 1's row 7, left; filed again 12-12) | [filter kept](shots_20261212_batch_2/offb_23_v1_after_filter.png) · [Pick a study](shots_20261212_batch_2/offb_10_pick_a_study.png) |
| 10 | A part row's Preview stays "PREVIEW" (batch 1's row 6, left) | [part](shots_20261212_batch_2/off_09_tree_part.png) |

What worked without a note: every feature and edge opened to its own crop or to "Stands on"; the count filters and their address; the 2D word opening the row's crop and the 3D word opening the pane on the feature; Reset view after an orbit once the pane had its parts; Next through Unchecked; the pane's three views; the stop buttons, Export points, the one-page sheet with no untrue page before it; Display defaults and the form's overrides; the hub sub-stack opening on a click; a tree right-click while the pane loads now opens a two-item menu; a Sign that did land turned its row and the counts; the v1 studies; no console error on any page.

Items 1, 2, 3, 4, 5, 6, 8 are defects (filed, and in batch 3's lane B); 7, 9, 10 are confusing (in the same handoff). Batch 1's rows 1 to 5 and 8 are fixed on this tree: the sheet no longer shows an untrue page, the verdict figures wrap whole, the bushing's drawing is cited, a cancelled folder pick reads in everyday words, the toolbar's second row is deliberate, and the Unchecked filter opens its folds.

## The count

| Date | Open rows | Lines not signed | Acceptance failing | Count | By |
|---|---:|---:|---:|---:|---|
| 2026-12-10 | 20 | 263 (112 features, 151 edges of v2) | 8 | 291 | strategy session |
| 2026-12-11 | 20 | 169 (v2: 94 of 263 signed; v1's 178 not counted) | 3 (A1, A2, A8) | 192 | batch 1's reviewer |
| 2026-12-12 | 5 | 0 (v2: 261 of 261 signed, 5 need Jeff; v1's 178 not counted) | 3 (A1, A2, A8) | 8 | batch 2's reviewer |

The 5 open rows by reason: 2 `no_rule` (the inboard race's profile on 211395-007 and 212475-003, which you ruled a radial band on 12-02), 1 `contact_no_closed_form` (the plate's slide in its rings), 1 `unresolved_loop` (the tangential lug seat's tilt, stopping on the press fit that holds its bushing), 1 `no_value` (the hub boss's place from A B C, on neither 212966 sheet). The 15 that closed are the blade root's: the hinge is now the line through the two bearings, so the hub's eight datum rows, the three fits with no pin, the outboard bearing's band, the clocking bolts' straightness and the boss in the arm's bore all derive.

−7: ±3.661 worst case (misses by 1.670), ±1.099 RSS (meets by 0.892); +72: ±2.135 / ±0.459 (worst case misses by 0.135, RSS meets by 1.541). Both rose from 12-11 (±2.817 / ±1.300) because every row that was a gap is now a term, and +72's worst case now misses where it met. Neither figure is a verdict (your answer 1 of 12-10). One row the propagation counts as closed reads zero with its clocking unread (`ISSUE_20261212_the_mounts_fastener_pattern_row_derives_zero_with_its_clocking_unread_and_says_nothing.md`); batch 3 is told to make it a gap, which will raise the open count by one.

## The rate (arithmetic on batch 2's lessons, the board's clock and the test ledger)

| Measure | Value | From |
|---|---:|---|
| Lines signed | 171 | the pitch plate 100, the last three bodies 71 (v2 is 261 of 261) |
| Lines per agent hour, reading alone | 265 | 171 / (17.5 + 21.2 min) of session clock; the plate alone 343, the last three bodies 201 |
| Lines per handoff hour, review included | 37 | 171 / 4.57 h from staged → active to active → completed for the two |
| Corrections per hundred lines | 11.7 | 20 of 171 (the plate 16 per hundred, the last three 5.6); 1.8 per hundred `needs_jeff` (3) |
| Links made | 33 | 21 on the evidence, 12 after a look (12 looks in under 3 minutes, batched); 2 wait on you, 1 has no candidate; 13 → 46 of 120 |
| Rows closed | 15 of 20 | all by `the_blade_root_is_a_line_through_its_two_bearings`; `four_open_rows_close_on_what_is_already_in_hand` closed 0 (its three rules stop one layer later) |
| Batch wall clock | 30.6 h | 2026-12-11 12:27 → 2026-12-12 19:03 PST, first launch to last completion |
| Handoff hours, summed | 47.0 h | nine handoffs, up to three in parallel; 20.7 h without the small-findings handoff, whose board move came 21 h after its review landed |
| Review rounds | 2, 1, 1, 2, 1, ?, 1, 1, 1 | the fresh read and the blade root needed two; the four-drawings handoff has no review page in the tree |
| Test-tier hours on the ledger | 14.6 h | 116 rows: 10.0 h review, 4.6 h tactical; 8.2 h are whole browser tiers (seven at 61 to 65 min, each over the 30-min budget) and witness gates; every one of the 17 default-tier rows is over its 10-min budget (636 to 1161 s) |

<details><summary>Per handoff: clock from launch to completion</summary>

| Handoff | Launched | Completed | Hours | Rounds | Lines | Rows closed |
|---|---|---|---:|---:|---:|---:|
| the_small_findings_of_the_batch_1_walk_are_fixed | 12-11 12:27 | 12-12 14:50 | 26.38 | 1 | — | — |
| the_fresh_reads_sure_findings_are_entered_in_the_model | 12-11 12:28 | 12-11 15:35 | 3.11 | 2 | 0 (one un-signed) | — |
| a_projection_reads_stale_when_a_linked_drawing_is_re_exported | 12-11 12:29 | 12-11 13:17 | 0.81 | 1 | — | — |
| four_open_rows_close_on_what_is_already_in_hand | 12-11 15:35 | 12-11 18:53 | 3.30 | 1 | 0 (one un-signed) | 0 |
| the_pitch_plate_is_worked_down_the_hit_list | 12-11 18:54 | 12-11 20:59 | 2.10 | 1 | 100 | 0 |
| the_blade_root_is_a_line_through_its_two_bearings | 12-11 20:59 | 12-12 00:52 | 3.87 | 2 | 0 (two gone with the node) | 15 |
| the_last_three_bodies_are_worked_down_the_hit_list | 12-12 00:52 | 12-12 03:20 | 2.48 | 1 | 71 | 0 |
| four_more_drawings_are_linked_to_their_parsed_callouts | 12-12 03:21 | 12-12 04:07 | 0.77 | no page | 0 | 0 |
| the_grid_is_the_checklist | 12-12 14:51 | 12-12 19:03 | 4.21 | 1 | 0 | — |

Times are the board commits on `master` (`board: <slug> staged -> active` and `active -> completed`). The small-findings handoff's review landed on `integration` at 12-11 17:47; the board moved it 21 h later, by hand ("merged" without "by the chain"), and the grid handoff that depended on it waited those hours. The four-drawings handoff reached `completed/` with no `REVIEW_*` file anywhere in the tree (`ISSUE_20261212_a_handoff_reached_completed_with_no_review_page_in_the_tree.md`).
</details>

<details><summary>How batch 3 is sized from it</summary>

v1's 178 lines at the three bodies' rates (2.8 to 5.7 lines a minute of reading, half the minutes in the exceptions) is 30 to 65 minutes of reading plus its corrections: one session. The two zone rules and the clocking gap are one `tolerance_stack` session with hand cases, as the four-open-rows handoff was. The page findings are two sessions in one lane (the Sign writer; the words, the address and the window), followed by the gap list and the sign-off fingerprint, which share the same files. The pane's opening queue and the rebuild rail are each one session beside them. Ten handoffs, four lanes.
</details>

## Not looked at

- A8's drop itself: each linked drawing has one export, so no change list was seen; the 12-10 proof ran on a copy of the index.
- Your own sign-off on 8000 with your real folder grant: every Sign here went through the walk's HTTP-backed grant, which is why the write took minutes; the race in finding 1 does not depend on that.
- v1's 178 hit-list lines are not in the count (the 12-10 row counted v2 only); they stand at 0 signed and batch 3 works them.
- The whole browser tier and the witness gate (the review's); the real-geometry passes of the annotate check; a bind from the pane into the scratch log (batch 1 did; this walk bound nothing).
- The page as printed from the sheet, any browser but Chrome, any width under 1366.
- Your two asks of 12-10 (edges coloured by contribution and animated; a picture of each bound face in the Preview) are not staged for the second batch running: the walk's defects, the fresh read's F4 and F11, the two rules you already ruled, v1's lines and the five routed issues fill batch 3. They stay next in the plan's order, and batch 3's reviewer is told to stage them unless its findings fill batch 4 too.
- The slide row and the lug seat are not staged: the slide waits on the 215256 drawing on your list and on whether the slide ring is a third guide (F1); the lug seat's reading (the press alone, or the press and its flange) is a strategy call the 12-11 burndown kept.

## Batch 3, staged

Ten handoffs: nine in four lanes, and one closing reviewer, committed at the main checkout's sessions root. Lane A (the model and its rules, in order): `the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered` → `two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap` → `v1_is_worked_down_the_hit_list`. Lane B (the viewer, in order): `a_sign_press_is_one_event_and_says_so_while_it_writes` → `the_page_says_it_in_the_readers_words` → `a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived` → `the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement`. Lane C (the pane): `the_pane_answers_a_hover_while_it_opens`. Lane D (the rail): `the_rebuild_rail_takes_a_data_root`. Then `batch_3_is_walked_counted_and_the_next_is_staged`, which the plan's third stop rule reaches: batch 4 would be the fourth batch since you last answered (12-10), so it stops and asks you for a live test unless you have answered something by then.

Work for another repo, filed with `audience: strategy`: A8's trigger (drawing-checker's index build runs by hand, and nothing rebuilds here when it changes) stands in `ISSUE_20261210_what_drawing_checkers_callout_index_lacks_for_linking.md` and the 12-11 addendum to `ISSUE_20261210_a_new_drawing_export_does_not_rebuild_the_linked_values.md`.
