// THE ENUMERATION OF GUARDS -- the one place this repo answers "what guards
// does the tree declare, and which of them is witnessed?"
//
// Until 2026-09-23 those were two hand-kept lists. A guard lived in
// apps/viewer/tests.js; its mutation witness lived in a row of a single JSON
// table, joined to the guard by a hand-written `id` that named neither. The
// consequence was not that the table went wrong -- it was that "this guard has
// no witness" was a fact NOBODY COULD COMPUTE. It could only be noticed, by a
// reviewer, one guard at a time, and then written down in an issue
// (`docs/issues/` held fourteen of those at once). Six enrollment handoffs in
// eight days moved the number and never the rate.
//
// So the two lists become one enumeration: the guard declarations IN THE TREE
// are the source, and an entry under scripts/mutation_witnesses/ is a MUTATION
// SPEC attached to one of them. What each side owns:
//
//   derived   which guards exist, what they are called, which tier runs them,
//             and therefore the file name its spec must be written at
//   authored  the mutation itself -- the file, the exact snippet, the broken
//             version. Nothing can derive that; it is the honest residue, and
//             it is the whole of what enrolling a guard now costs.
//
// A renamed guard is therefore a LOUD orphan rather than a silent one: its
// spec's derived file name no longer matches any declaration, and
// tests/test_mutation_witnesses.py says so in under a second, naming the file
// to rename it to. That is `expect_red`'s old weakness closed -- it used to be
// checked by counting substrings of the check source, so a name that resolved
// inside a COMMENT resolved, and a name that had been reworded produced
// nothing until somebody spent a browser sweep on it.
//
//   node scripts/guard_enumeration.mjs            # the census, for a reader
//   node scripts/guard_enumeration.mjs --json     # the payload, for a machine
//   node scripts/guard_enumeration.mjs --executed # ...and run the two fast
//                                                 # tiers, to pair the scan
//                                                 # against what they ran
//
// The JSON payload is what tests/test_mutation_witnesses.py reads (it spawns
// this file; node is already a hard requirement of that suite through
// tests/test_viewer_js_suite.py). Keeping the enumeration on THIS side rather
// than duplicating the scanners in Python is deliberate: the runner needs the
// same answer, and the runner cannot call the venv interpreter -- venv-win/
// exists only in the main checkout, which is the one situation the tier is
// most often run from a worktree to escape.
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join, normalize } from "node:path";

const HERE = dirname(fileURLToPath(import.meta.url));
export const REPO = normalize(join(HERE, ".."));

// WHERE A GUARD IS DECLARED, per tier word. This is the same vocabulary
// `TIER_HARNESS` in run_mutation_witness_tests.mjs keys on -- that object says
// how to RUN a tier, this one says how to READ its guard names out of the tree
// -- and tests/test_mutation_witnesses.py pairs the two key sets on every
// pytest run. A field vocabulary is a module-level constant and never an
// inline literal (CLAUDE.md).
//
// `call` is the function a guard declaration is written as, and it is matched
// only where it is NOT a method (`errors.push(...)` is not a check; a bare
// `push(...)` inside a browser suite is). `skip` is a second call spelling
// carrying the same name for the arm of a guard that did not run -- only the
// `call` arm can ever print a FAIL line, so a `skip` occurrence is not a
// declaration and is passed over.
export const GUARD_SOURCES = {
  // The viewer's fast tier. Note the file is NOT the harness
  // (apps/viewer/run_tests.cjs): the harness runs the names, the suite it
  // loads declares them.
  fast: {
    file: "apps/viewer/tests.js", call: "test", skip: "skip",
    runner: "apps/viewer/run_tests.cjs",
  },
  // The annotate app's fast tier, which is both harness and name source --
  // it loads no separate suite. The asymmetry with the row above is real.
  annotate: {
    file: "apps/annotate/run_tests.cjs", call: "check", skip: null,
    runner: "apps/annotate/run_tests.cjs",
  },
  // The browser tier. Every suite opens `const push = (name, cond) =>
  // checks.push({ name, cond: !!cond });` and then calls that closure, so the
  // declaration is a BARE `push(`; the `checks.push(` inside the closure is a
  // method call and is passed over by the same rule that skips `errors.push(`.
  //
  // `printed` is that tier's second declaration shape, and it exists for
  // exactly one guard: the dispatch loop's own check that a suite reports the
  // registry key it was handed. It sits ABOVE every suite, so it has no
  // `push` closure to call and writes the tier's failure line itself. Keyed on
  // that line rather than on the one call site, because the line is what the
  // runner parses -- a second hand-written FAIL would be enumerated too.
  browser: {
    file: "scripts/run_viewer_browser_tests.mjs",
    call: "push",
    skip: null,
    printed: "FAIL sub-check: ",
    // ...and the one source whose scan cannot be paired against a run. Two
    // independent reasons, and the second is the one that matters: even with
    // unlimited time the relation would not be EQUALITY.
    //   cost      it needs a real Chrome and several minutes, so it cannot sit
    //             inside `pytest -q` the way the two fast runners do.
    //   relation  a declared name may be RUN BY MORE THAN ONE SUITE (which is
    //             why a browser spec has to name its `suite` by hand), and
    //             most of its template names interpolate a live number (see
    //             `interpolated` below), so the string the tier prints is not
    //             the string the scan read. Set equality between "declared"
    //             and "executed" is false here by construction, not by cost.
    // So the browser row is pinned (count, enrollable, digest) like the other
    // two and is NOT pair-checked, and `CENSUS_LIMITS.browser_scan_unverified`
    // is what says so out loud on every census.
    runner: null,
  },
  // `python` is deliberately absent, and the absence is a statement: pytest
  // has no one file its guards are written in, and -- unlike the three above
  // -- the set of python guards a witness could ever name is not cheaply
  // computable. A python entry may only name a suite the SHADOW can run (one
  // that reads nothing outside SHADOWED), and deciding that for a given test
  // file means running it. So a python guard is enrollable and enrolled the
  // same way as any other, and it is not censused.
  // ISSUE_20260923_the_guard_census_cannot_see_a_pytest_guard.md
};

// WHAT EACH SOURCE DECLARES, pinned. Not decoration and not documentation: it
// is the whole gate. Adding a guard moves it, and a moved census is red -- in
// pytest in under a second, and in the tier -- with a message naming the file
// to write. That is the one mechanism that makes enrolling a guard the job of
// the session that WROTE the guard, rather than of a later enrollment handoff
// that has to rediscover what the guard was for. Six of those ran between
// 2026-09-15 and 2026-09-22 and the arrival rate of unenrolled guards did not
// move (docs/strategy/BRIEF_20260915_mutation_witness_enrollment.md).
//
// Raising a number without writing a spec is a legitimate move -- some guards
// cannot be witnessed, and the census counts those separately -- but it is now a
// line in a diff a reviewer reads, instead of nothing at all.
//
// THREE VALUES PER SOURCE, not one, since 2026-09-30. Until then the pin was a
// bare cardinality standing in for a SET, and three ways of arriving unenrolled
// moved no number at all
// (ISSUE_20260923_the_guard_census_pins_a_count_not_a_set_so_three_arrivals_are_silent).
// Each value closes a different one:
//
//   declared    how many guards the source declares. The readable half, and
//               the only one whose failure message can say anything useful on
//               its own ("516 declared, pinned at 517").
//   enrollable  how many of those a spec could ever name. It moves when a
//               SECOND declaration of an existing name appears: `enumerateGuards`
//               folds the two into one unattributable guard, so `declared`
//               holds still while an already-enrolled guard slides into the
//               population no entry can witness. Nothing pinned this before.
//   names       a digest of the sorted name set. This is the one that makes
//               the pin a SET rather than a count: one guard deleted and one
//               added in the same change leaves `declared` at 516 and moves
//               this. Sorted, so reordering a file is not a diff; twelve hex
//               characters, so the churn of a guard rename is one line and not
//               a merge conflict in a 516-name manifest (the option rejected
//               here -- see the lesson for the churn argument).
//
// The cost of the digest is that it says the set MOVED and not WHICH name
// moved; `CENSUS_LIMITS.digest_names_no_name` states that, and
// `node scripts/run_mutation_witness_tests.mjs --unenrolled` is what names the
// guard that needs a spec, which is the actionable half anyway.
export const DECLARED_GUARDS = {
  // 2026-10-28 (the_kinematic_study_reads_like_every_other_study_and_its_
  // plot_shows_both_tolerances): +7, the travel band's and the results
  // pane's checks, each with a spec -- re-measured at its review merge, on
  // top of the_active_study_is_a_compact_band_...'s +8.
  // Re-measured again at the same review's second merge, on top of
  // a_study_is_a_translucent_group_on_the_dag.
  // 2026-10-29 (the_plus72_stop_is_the_travel_datum): +1 -- three in (the
  // datum line, a zero x-interval draws no band, a declared gap's row), two
  // out (both stops carrying the band, only a driver study is a band) and
  // the live corner check renamed for the datum. Every new name carries a spec.
  // 2026-10-29 (a_face_is_picked_the_way_cad_picks_it): +3, the nav's width
  // (drag sign and floor/cap, its own remembered key) and the shell's Esc
  // reading a pressed mirrored row. All three carry a spec.
  // 2026-10-29 (a_rail_row_with_a_proposal_says_so_and_accepts_it_in_place):
  // +1, the shell's mirror marking a suggestion row. It carries a spec.
  // 2026-10-30 (the_annotator_has_no_front_door): two renamed -- the toolbar's
  // link and the mount-without-a-launcher check now say there is no link. Both
  // carry a spec.
  // 2026-10-30 (a_leader_starts_at_the_mark_it_names_on_every_tier): +1, a
  // hovered row lighting its two ends' leaders, and one renamed -- the render
  // draws only the DAG at the zoom. Both carry a spec.
  // 2026-10-30 (a_preview_pane_replaces_the_hover_popups_and_one_record_backs_
  // every_mark): -4 -- 31 out (the edge, node and component cards' models and
  // renderers, the grid's card triggers) and 27 in (the element record, the
  // Preview, the marks' names and label). Twelve of the new names carry a
  // spec; the other fifteen are the retired cards' checks re-pointed at the
  // record, which carried none under their old names either (the lesson lists
  // them) -- the pin is raised for them rather than a spec written.
  // 2026-10-30 (a_point_exports_its_xyz_against_angle): +6 -- the point export's
  // five builder checks and the live tangential-link check. Five carry a spec;
  // the [real] one reads the main checkout's published run and is the same
  // numbers the browser guard below witnesses, so the pin is raised for it.
  // 2026-10-30 (descending_leaders_take_a_path_that_cannot_cross): three
  // renamed, count unchanged -- the [real] leaders-cross witness turned into
  // its opposite across every view of every committed topology, the mock
  // band-tiling check now also asserting no crossings, and the angled-shape
  // check re-worded for the flat run out of the rails. The two crossing
  // guards carry a spec each (three mutations); the shape check carried none
  // under its old name either.
  // 2026-11-03 (each_stop_is_its_own_stack): eight swapped, count unchanged
  // -- the travel band, the zero x-interval, the x-axis note and the datum
  // line out; each stop's error bar, a reach bound's tick, the one-line zero
  // and the readouts' two sub-stacks and range in; four [real] checks
  // renamed for the per-stop stacks and S461-261, and the live closure check
  // renamed (one piece, no bridge). Every new name carries a
  // spec; the two retired concepts' specs are deleted.
  // 2026-11-03 (a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there): +1, the nav's twisty row
  // (a joint end's candidate list mirrored). It carries a spec.
  // (Re-pinned at the review merge onto integration's 631.)
  // 2026-11-03 (coaxial_ends_share_one_3d_node): +1, the scene's pointer on a
  // joint lighting every member in the pane. It carries a spec.
  // (Re-pinned at the merge of integration 0816cccf into the handoff branch.)
  // 2026-11-03 (the_kinematic_grid_is_a_stack_of_sub_stacks): count
  // unchanged -- the results pane's contributor table is retired, so its
  // checks are re-pointed at the grid's stack (the fold, the page shape, the
  // row's selection, SENSITIVITY and its curve, the gap sub-stack, the live
  // stack and its DAG field), the 3D-button check is gone with the button,
  // a [real] check for the opened travel is in, and the two row-tint checks
  // read the body's tint where they read the band parity. Every new name
  // carries a spec except the [real] pitch_system tint check, which is red
  // on integration before any mutation (its band pins,
  // ISSUE_20261103_the_slide_re_author_left_six_viewer_real_checks_red_on_integration.md);
  // the retired names' specs are deleted.
  // (Re-pinned at the merge of integration 8d8baf7a into the handoff branch.)
  // Review rework, 2026-11-04: +2 -- a sub-stack label's placement rule and
  // the [real] check that each label is inside the drawing and over every
  // mark. Both carry a spec.
  // the_joint_is_the_node_and_an_edge_says_only_lit_or_unlit, 2026-11-04: 0,
  // five renamed -- the bar's one channel (unenrolled before, a spec now), a
  // body named once and bridged, a joint's ends as its glyph, the form mark
  // beside its bar, and the live model's one container per body with the
  // glyph census. Each carries a spec; the old names' specs are deleted.
  // the_dag_is_coloured_by_a_chosen_attribute_and_spaced_to_taste, 2026-11-05:
  // +10 -- a part's group, borders with no fill by default, a body's repeat
  // name, the overlay table, the contribution ramp, the overlay's ink on the
  // marks, the remembered view settings and the width, the view popover, the
  // sourcing legend's named tints, and the scene's tint verb from the page.
  // Each carries a spec. (Re-measured at the review merge on integration's
  // 632: 642.)
  // the_grid_fits_the_screen_and_its_brackets_say_what_nests_in_what,
  // 2026-11-05: +2. Three added -- the brackets nest, a part's number and
  // description are two columns, every row's part cell selects its row; the
  // two crop-thumbnail guards became one (no row carries a crop; its crop is
  // in the Preview). Renamed: the row-tint render check, the jog grip's seam,
  // the bar's one channel, the gap row's mark and the live study's grid. Each
  // carries a spec; the old names' specs are deleted.
  // Merged with integration (review round 2, 2026-11-06): 644 + 2 - 1 -- the
  // sourcing legend's named tints is retired with its spec, since no grid row
  // wears a tint for it to name.
  // 2026-11-05 (the_piston_heads_and_cover_ride_with_their_bodies_in_the_kinematic_model): +1, the 3D part set pin, with a spec.
  // (Re-pinned at the review merge onto integration's 645.)
  // the_grid_and_the_dag_move_with_the_mechanism, 2026-11-06: +9, one renamed
  // -- a pose as a fractional point, the stack read at a pose, the stop rows
  // saying they are the stop's, the grid rewritten in place, the contribution
  // mode and the pose film, the pose control, the pose in the URL, and two
  // [real] checks (the stop poses print the per-stop fold; three bars at
  // |J| x band). The length-mode cycle check is renamed for its fourth mode
  // (unenrolled before, a spec now). Every one carries a spec.
  // Merged with integration (review of the_grid_and_the_dag_move_with_the_mechanism, round 2, 2026-11-06): re-pinned from the census of the merged tree.
  // the_rail_reads_as_a_tree_of_bodies_joints_and_faces, 2026-11-06: +1 -- a
  // mirrored row wears its kind and mark, its twisty and glyph columns, the
  // legend, and its control group before its checkbox. It carries a spec.
  // Merged with integration at its 645 (rework, 2026-11-06): 645 + 1.
  // Merged with integration (review of the rework, 2026-11-06): both sides +1 on 645 / 291.
  // a_part_with_many_interfaces_is_drawn_as_a_component_with_pins, 2026-11-06:
  // +9, one renamed -- the live model's blocks, a part's pins and chords, the gathered walk, a block's
  // sides and aspect, the cut at a split chord, the scaled pin spacing, a
  // pin's leader, the crossing count's inner pins and the page's blocks; the
  // view popover offers four settings now. Each carries a spec; the old
  // name's spec is deleted.
  // Review round 1 (REQUEST CHANGES, block body): +1 -- every block wears its
  // part's body and that body's field wraps it, with a spec. Re-measured on
  // the merge with integration's 646: 656.
  // Merged with integration again before hand-back (review round 1 rework,
  // 2026-11-06): integration's 656 + this branch's 10 = 666, measured.
  // Review merge (the_linkage_play_control_is_the_only_one_and_it_moves_everything,
  // 2026-11-08): the branch swapped guards one for one (count unchanged), so the
  // count is integration's 669 and the names digest is re-measured on the merge.
  // Review merge of model_v2_is_the_end_stop_linkage_... with that (2026-11-08):
  // integration's 669 (names swapped) + this branch's 3, digest re-measured.
  // 2026-11-08 (the_scene_draws_the_model_alone_and_every_node_it_places_has_a_
  // leader): one renamed -- the seam's leaders test now pins that with no study
  // every drawn node has a DAG end ("the whole walk has none" is retired). Its
  // spec moved with it and gained the mutation that puts the old rule back.
  // the_dag_and_grid_nest_coloured_bodies_and_compact_means_denser_rows
  // (2026-11-08): -1 -- the leader bands are gone, and with them the
  // leaderBands unit test; five band-asserting guards were reworded (the
  // three with specs re-keyed) and one rowPositions guard renamed, with a spec.
  // Review merge of the two (2026-11-09): counts summed against the merge base, names digest re-measured.
  // 2026-11-09 (the_demo_path_reads_cleanly_on_a_projector): +3 -- a part's
  // number said once, every value source's line in plain copy, and the HTTP
  // probe's first request. Each carries a spec.
  // the_model_is_derived_once_and_the_left_column_is_its_tree, 2026-11-10:
  // +2 net -- six out with the rows they pinned (the topology row and its
  // click hint, a stack's row and its two mark tests, the two live leaf rows,
  // the mirrored rail's chips), eight in (the model object, the tree, its
  // gestures, the picker twice, a loose stack as an option, the faces
  // layer's row pick, the grid's one break) and three renamed (the faces
  // layer's draw, the part-level break, a failing stack's status as a pure
  // rule). Every new name carries a spec; the retired names' specs are
  // deleted or renamed with their guard.
  // 2026-11-10 (one_selection_one_hover_and_leaders_off): +5 -- the leader
  // default (off) and the off geometry, a feature's body, the model's focus
  // resolvers, the tree lit in place, the pane's pointer telling the page;
  // the leader-default guard renamed. Every new name carries a spec.
  // 2026-11-12 (the_pane_follows_the_one_selection_both_ways): +2 net -- the
  // pressed-row Esc test out with VA.sceneRowsPressed, three in (the pane's
  // own armed word; one selection across the seam, read back from the pane;
  // an edge a highlight while a run is loaded). Every new name carries a
  // spec; the retired one's is deleted.
  // 2026-11-12 (a_binding_shows_the_moment_it_is_made_and_is_corrected_where_
  // it_is_shown): +4 -- a feature's body from the model, its render, the
  // orphan bindings line, and the log read (an unbind folded among its
  // cases). Every new name carries a spec.
  // 2026-11-12 (hover_and_select_light_the_same_things_on_all_four_surfaces_
  // and_nothing_goes_opaque): +1 -- the resolver pinned on the end-stop model
  // by id; seven hover guards, the resolver guard and the tree guard renamed
  // with the two-tier rule (each spec renamed and re-anchored). Every name
  // carries a spec.
  // 2026-11-13 (a_feature_is_bound_once_to_a_set_of_faces, review round 2):
  // +1 -- a disagreement's body: each face with Keep, and Pick a face. It
  // carries a spec.
  // 2026-11-14 (the_page_is_a_fixed_layout_and_nothing_scrolls_the_
  // document): 0 net -- three out with what they pinned (the JS header pin,
  // the jog grip's inset, a grid row lighting DAG-to-grid leaders), three in
  // (the Preview's height, the view in the URL, the settings bar's view
  // control); nine renamed with the region model (DAG-to-grid leaders are no
  // longer built), and the live-model render check reads seam rows. Every
  // new and renamed name carries a spec; the retired
  // three's are deleted.
  // 2026-11-14 (a_part_may_contain_parts): +7 -- the model's part tree, an
  // assembly's own tier, the tree's nested parts, the DAG's top-level part,
  // the grid's folded row in the plan and on the page, and the fold store
  // with its two shortcuts. Every new name carries a spec.
  // 2026-11-15 (the_hub_is_one_part_in_the_grid_and_the_dag): +2 -- a block
  // part's other edges gathered with it, and a part held back until every
  // edge can move up. Both carry a spec.
  // 2026-11-15 (a_suggestion_names_its_face_and_the_mating_side_ranks_the_candidates): +2 -- a suggestion line names the
  // surest proposal's face, and the ranked mates under a feature. Both carry a spec.
  // 2026-11-15 (a_pattern_is_bound_as_its_like_faces_and_a_face_can_be_added): +2 --
  // a bound set's body (Add a face, the pattern's fit line, Remove per face) and
  // the Parts filter; the feature body's guard renamed (it now names Add a face).
  // Every new and renamed name carries a spec.
  // 2026-11-16 (the_map_draws_the_end_stop_model): +9, the map's layout,
  // its drawing, its lighting, its view and its switch. Every one carries a spec.
  // 2026-11-16, round 2 of the same handoff: +1, a Classic paint releases the
  // map's Fit (the review's B1). It carries a spec.
  // 2026-11-17 (the_map_is_portrait_as_jeff_drew_it): +3 -- a part's name
  // clear of its jumpers, a child beside a route out of its parent's bottom,
  // and a right flank's label stepped below a level left one. Each carries a spec.
  // 2026-11-17 (a_joint_says_what_kind_it_is): +2 -- a connector's symbol is
  // its interface's kind alone, and a shared node's joint kind in words on the
  // tree, the Preview and Classic. Each carries a spec.
  // 2026-11-17 (the_map_is_the_only_drawing_and_classic_retires): -121 --
  // Classic retired, and with it the rails' geometry, the leaders, the
  // respine, the zoom box, the length modes, the overlays, the blocks, the
  // groups as drawn, the seam leaders and the switch: every guard of those
  // deleted with its spec. 19 renamed where the claim survives on the grid or
  // the map (the lesson's suite table), each spec following its guard.
  // 2026-11-18 (a_disagreement_is_settled_by_keep_or_let_go): +1 -- sets
  // that disagree are a line each, Keep naming the whole set. It carries a spec.
  // Review merge with a_joints_preview_says_what_the_joint_is (2026-11-18):
  // both +1 from 601, so 603; names digest re-measured on the merge.
  // 2026-11-18 (a_bound_pattern_offers_the_whole_pattern_on_the_other_part): +1 --
  // a pattern bound opposite is one line whose Take names the set. It carries a spec.
  // 2026-11-19 (a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_
  // it_waits): +1 -- a body press that writes reads pending in its own click.
  // It carries a spec.
  // 2026-11-19 (the_first_end_of_a_joint_offers_the_contact_faces_the_pane_already_holds): +1 --
  // a feature with both ends unbound lists the contact candidates. It carries a spec.
  // 2026-11-20 (an_assembly_is_an_outline_and_its_parts_may_sit_in_two_bodies): +2 --
  // an assembly with no feature is one named outline over the two-body fixture,
  // and the outline is the part's one drawing. Each carries a spec.
  // 2026-11-20 (the_groups_switches_reach_the_map_and_the_grid_brackets_an_assembly_in_two_bodies): +4 --
  // an assembly in two bodies bracketed once per run, each switch its own kind and the grid's
  // outermost bracket, the assembly's bracket drawn with its fold, and the map's class per
  // kind switched off. Each carries a spec.
  // 2026-11-20 (a_link_is_a_machined_part_and_two_bearings_each_two_races): +1 --
  // an assembly's dimension ends at its members' features. It carries a spec.
  // 2026-11-20 (the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack): +1 --
  // the map's drawn transform keeps the fit's scale. It carries a spec.
  // 2026-11-20 (the_viewer_says_nothing_about_itself): +1 -- with no study the
  // results pane is the "Pick a study" picker. Seven guards renamed with their
  // rewrite (each asserted a sentence that described the page, and now asserts
  // its absence); the picker and six of the seven carry a spec.
  // 2026-11-22 (the_viewer_node_suite_runs_inside_its_default_tier_timeout): +1 --
  // a repaint does not lay out again (the map's layout and the gathered walk
  // are remembered). It carries a spec.
  // 2026-11-22 (the_blade_pitch_study_folds_on_v2_and_names_what_v2_adds):
  // four added -- a study's own model, the borrowed badge, a borrowed leaf's
  // band, and the [real] v2 study and its map route -- each with its spec.
  // 2026-11-22 (the_lug_stacks_line_up_and_each_link_is_a_row_on_the_map): +2 --
  // a map box and connector wear their base class from the first paint, and
  // the route notes name a crossing, a touch and a symbol on another route.
  // Each carries a spec.
  // 2026-11-23 (editing_a_feature_opens_its_form_where_the_tree_was): -14 -- the
  // feature body and the mirrored rows retired (15 checks, their specs with them),
  // and the feature's form is one new check with its spec.
  // 2026-11-24 (right_click_offers_what_the_form_does_and_the_bar_over_the_canvas_
  // only_plays): +1 -- the menus' plans (a row's, a face's, the placement). It
  // carries a spec. (Comment added by the review; the pin was the author's.)
  // 2026-12-01 (the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_
  // holes_and_clamps_the_race_between_its_tabs): 0 -- v2's blade-pitch study
  // check renamed ("reads v1's numbers" -> "folds its own numbers"); its spec
  // re-keyed under the new name.
  // 2026-11-30 (an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d): +2 --
  // a fold across bodies says so; a sub-assembly's name on its run's last free row.
  // Each carries a spec.
  // 2026-11-30 (what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_
  // the_preview): +2 -- the Preview's "the value is the drawing's" line, shown and
  // not shown. Each carries a spec.
  // 2026-12-01 (the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows):
  // +1 -- a feature's form keeps its own width under its own key. It carries a spec.
  // 2026-12-02 (a_high_confidence_proposal_stands_until_jeff_says_otherwise): +1 -- a
  // feature standing on an agent's proposal says unchecked, and the Unchecked filter. It
  // carries a spec.
  // 2026-12-04 (the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount, review
  // round 4): one renamed -- the end-stop resolver pin's title counts the hub's new
  // features, dimensions and joints; its spec is renamed with it.
  // 2026-12-09 (the_page_counts_what_the_features_leave_open): +2 and one renamed --
  // every open reason has a group, and a composed study's rows and counts are the
  // features'; the composed header's guard now counts open rows by group. Each carries
  // a spec (the renamed one a new one: its old anchor is gone).
  // 2026-12-09 (the_study_prints_as_one_sheet): +3 -- the one sheet's model, its
  // drawing and the study page's control to it, and v2's sheet over the real
  // projection. Each carries a spec.
  // 2026-12-09 (a_suggestion_opens_on_its_own_view): +1 -- Next's run and the
  // form's view controls. It carries a spec.
  // 2026-12-10 (a_feature_shows_its_own_citation_or_none): +2 and four renamed --
  // a node's crop key reads by_topology_node; a spec crop lit on a row names the
  // cited cell. The part block, the node record, the node Preview and the [real]
  // part-picture checks now say a feature shows its own crop or none. Each of the
  // six carries a spec (the two renamed ones that had specs re-keyed with them).
  // 2026-12-10 (a_slice_of_the_model_reads_its_values_from_the_parsed_drawing): +4 --
  // a study's link counts as one line, a link's hover, a drawing-cited row's link
  // word, and the study pane's counts and link panel. Each carries a spec.
  // Review round 1: the row's link word moved from the element cell to the
  // sourcing cell, and its guard was renamed for it; its spec is renamed with it.
  // 2026-12-10 (every_feature_and_edge_is_on_a_hit_list): +1 -- the Checklist
  // prints a value and its limits as transcribed. It carries a spec.
  // 2026-12-10 (the_display_buttons_act_and_the_active_path_is_one_heavy_line):
  // +1 -- a study's route on the map: every entity lit or unlit, the route
  // closed over the interfaces between its features. It carries a spec.
  // Review merge (2026-12-10, round 2, second integration move): 634 on the
  // merge base, + 2 (a_feature_shows_its_own_citation_or_none), + 1
  // (every_feature_and_edge_is_on_a_hit_list), + 1 (the_display_buttons_act_
  // and_the_active_path_is_one_heavy_line), + 4 (this branch) = 642; names
  // digest re-measured on the merge.
  // 2026-12-10 (view_defaults_sit_outside_the_binding_menu_and_overrides_inside): +1 --
  // the form's view controls for one feature, its own marked, and the scene menu's
  // same controls. It carries a spec. Review merge onto integration (2026-12-11):
  // 642 + 1 = 643; names digest re-measured on the merge.
  // 2026-12-11 (the_small_findings_of_the_batch_1_walk_are_fixed): +2 -- a read
  // in flight says nothing, and a turned-down folder ask in everyday words.
  // Each carries a spec.
  // Same handoff, 0 -- one renamed: the pitch-link stack's [real] row check now
  // reads two untraced bands and the bushing traced. It had no spec and has none.
  // 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings): 0 -- one
  // renamed: the end-stop resolver's [real] check counts the hub's nine
  // features and ten dimensions and six joints to other bodies, the blade's
  // hinge node gone. Its spec moved with its name.
  // 2026-12-11 (the_grid_is_the_checklist): +7 -- the grid lists every line of
  // the hit-list, a count's filter, a row's three facts, a count as its filter
  // and its address, the deep link's filter, a line's 2D and verified words,
  // and a kinematic study's rows beside its hub chain. Each carries a spec.
  // Same handoff, 0 -- one renamed: DEEP_LINK_PARAMS is the documented eight
  // (`review`); its spec is renamed with it.
  // 2026-12-12 (the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered),
  // 0 -- one renamed: the end-stop resolver check now counts the hub's two bearing
  // shoulders and the inboard race's seat; its spec is renamed with it.
  // 2026-12-12 (a_sign_press_is_one_event_and_says_so_while_it_writes): +3 --
  // the review writer opens only the files the served log does not name,
  // refuses a second write while one is in flight, and re-numbers past a twin
  // seq that arrived meanwhile. Each carries a spec.
  // Review merge of the two (2026-12-13): 652 + 3 = 655; names digest re-measured on the merge.
  // 2026-12-13 (a_valueless_structural_edge_is_on_the_gap_list_and_never_reads_derived):
  // +3 -- an open dimension on the gap list, its Preview chip and row mark, and
  // the [real] list on both models. Each carries a spec, as does the derived
  // gap's row-mark check it changed.
  // 2026-12-14 (a_rate_and_a_stack_line_show_their_own_crop): one added -- an edge
  // that carries a rate shows its rate's crop and says so -- with its spec.
  // 2026-12-14 (a_no_frame_row_says_why_it_has_no_frame): one added -- a frame miss
  // names its own reason (off its axis, no mesh, a clocking no rule reads) -- with its spec.
  fast: { declared: 661, enrollable: 661, names: "fa3fd32c3f2f" },
  // 2026-10-29 (the_contributor_table_lives_in_the_results_pane_and_groups_are_
  // checkboxes): one swapped -- the Groups filter's four-state check for the
  // checkbox popover's -- with its spec.
  // 2026-10-28 (an_interface_suggests_the_faces_that_touch): annotate +2 and
  // browser +4, the contact suggestions' rows, words, colour, list, frame and
  // no-write guards. Every one carries a spec. Re-measured at the review merge.
  // 2026-10-29 (an_agent_proposes_a_face_binding_and_a_human_ratifies_it):
  // annotate +7 -- the proposal fold, accept/reject, the chip, the hollow
  // anchor, the outline and the shared shape-rule cases -- and one renamed
  // (the alert pairing now names its quiet states). Every one carries a spec.
  // 2026-10-29 (a_face_is_picked_the_way_cad_picks_it): +3, the armed pick's
  // part order, its click plan and its words. All three carry a spec.
  // 2026-10-29 (a_rail_row_with_a_proposal_says_so_and_accepts_it_in_place):
  // +8 -- an end's own proposals, the answer planner (accept, pick a
  // different face, the proposed face itself, reject and the agent guard),
  // a row's suggestion, a node feature's per-end state, `inspect feature` --
  // and the chip check renamed for its new words. Every one carries a spec.
  // 2026-10-30 (the_annotator_has_no_front_door): -3 +2 -- the command box, the
  // rail's width and the arrival menu's markup checks went with the standalone
  // page (their specs with them); two came in, the pane's markup carrying none
  // of its furniture and the redirect. Both carry a spec.
  // 2026-10-30 (a_preview_pane_replaces_the_hover_popups_and_one_record_backs_
  // every_mark): +1, the anchor hover and pick messages to the shell. It
  // carries a spec.
  // 2026-10-30 (a_point_exports_its_xyz_against_angle): +1, the export's load
  // order and the run's commit reaching its header. It carries a spec.
  // 2026-11-03 (a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there): +4, the end's candidate
  // list, its reasons, `hover face` and the [real] 55-of-55 reach. Each
  // carries a spec.
  // (Re-pinned at the review merge onto integration's 270.)
  // 2026-11-03 (coaxial_ends_share_one_3d_node): +5 -- a joint is one node:
  // the concentric measure, the chaining, the drawn graph, the bound feature
  // and the live P2 pin. Each carries a spec; the P2 pin's three witness the
  // two thresholds from both sides.
  // Review rework, same day: +1 -- a grid row's emphasis names its edge's two
  // ends, drawn or not (the joint's internal row lit nothing). It carries a spec.
  // (Re-pinned at the merge of integration 0816cccf into the handoff branch.)
  // 2026-11-05 (a_two_row_cylinder_band_fits_as_a_cylinder): +3 -- a one-band
  // cylinder is a cylinder by its nodes, a one-band sphere is still refused,
  // and six nodes are too few. Each carries a spec.
  // 2026-11-05 (everything_in_3d_is_transparent_until_an_action_needs_a_face):
  // +2 -- an action is looks (about solid, near ghost, rest faint), and two
  // occurrence keys overlap on one assembly path; the isolate-parts guard
  // renamed (its parts are ghost, not solid). Each carries a spec.
  // 2026-11-05 (the_rail_holds_still_and_takes_the_face_jeff_picked): +3 -- a
  // joint end's part, a run's links as bodies, and an edge feature not listed
  // as a joint's third row. Each carries a spec.
  // 2026-11-05 (the_dag_is_coloured_by_a_chosen_attribute_and_spaced_to_taste):
  // +1 -- the model verb's tint action. It carries a spec.
  // 2026-11-05 (the_piston_heads_and_cover_ride_with_their_bodies_in_the_kinematic_model): +1, the rider rule, with a spec.
  // (Re-pinned at the review merge onto integration's 291.)
  // 2026-11-06 (the_rail_reads_as_a_tree_of_bodies_joints_and_faces): +3 -- a
  // rail row's mark, an end's declared face, and the legend naming every
  // mark. Each carries a spec.
  // Merged with integration at its 291 (rework, 2026-11-06): 291 + 3.
  // Merged with integration (review of the rework, 2026-11-06): both sides +1 on 645 / 291.
  // 2026-11-08 (model_v2_is_the_end_stop_linkage_..., review rework): +1 -- an
  // event on a shared id is written on the source model's key; the read-through
  // check renamed (it no longer yields to a record of its own). Both carry a spec.
  // Review merge with integration (2026-11-08): integration's 297 + this branch's 5.
  // 2026-11-08 (the_bindings_projection_folds_the_events_jeff_accepted): +1 --
  // an accept numbered against a folder ahead of the projection. It carries a spec.
  // 2026-11-08 (the_scene_draws_the_model_alone_and_every_node_it_places_has_a_
  // leader): +1 -- a model is drawn alone. It carries a spec.
  // 2026-11-09 (a_folded_part_rides_its_own_body_in_the_sweep_and_the_bodies_
  // list): +2 -- the Bodies list reads the model's bodies, and a folded part
  // rides its own body's subject. Each carries a spec.
  // 2026-11-09 (the_demo_path_reads_cleanly_on_a_projector): +1, the pane's
  // status shown only once a write begins. It carries a spec.
  // Review merge of the two (2026-11-09): counts summed against the merge base, names digest re-measured.
  // 2026-11-12 (the_pane_follows_the_one_selection_both_ways): +1 -- the
  // pane's one selection (a node is its joint row's end and back); the
  // contributor alert's guard renamed (it no longer says what a retired Pick
  // does). Both carry a spec.
  // 2026-11-12 (a_binding_shows_the_moment_it_is_made_and_is_corrected_where_
  // it_is_shown): +5 -- an unbind event, the bound marks, the served log's
  // shape, the Bound faces setting, the identity message. Each carries a spec.
  // 2026-11-12 (hover_and_select_light_the_same_things_on_all_four_surfaces_
  // and_nothing_goes_opaque): +1, the page's light (its grammar, looks,
  // layers and emphasis); the action-looks guard renamed with the rule
  // (about keeps its resting look). Both carry a spec.
  // 2026-11-13 (a_feature_is_bound_once_to_a_set_of_faces, review round 2):
  // +1 -- a rail row's suggestion chip counts only proposals at unbound ends
  // (a proposal follows its feature). It carries a spec.
  // 2026-11-15 (a_suggestion_names_its_face_and_the_mating_side_ranks_the_candidates): +5 -- the mate ranking by value on
  // the blade bore, the occurrence pairs, the measured tolerances, flats, and
  // the planner's stage order. Each carries a spec.
  // 2026-11-15 (a_pattern_is_bound_as_its_like_faces_and_a_face_can_be_added): +2 --
  // a picked hole's pattern and a set of holes' fit, on the faces
  // tests/test_hole_pattern.py answers on. Both carry a spec.
  // 2026-11-17 (a_joint_says_what_kind_it_is): +1 -- a shared node's stated
  // joint kind asks a cylinder of the shape rule. It carries a spec.
  // 2026-11-18 (a_disagreement_is_settled_by_keep_or_let_go): +3 -- one Keep
  // settles Jeff's bore, one Unbind lets it go, an Add over the same bind
  // twice leaves one. Each carries a spec.
  // 2026-11-18 (a_bound_pattern_offers_the_whole_pattern_on_the_other_part):
  // +4 -- the opposite pattern on real v2 records: the size taken from five,
  // another diameter, 7 of 10, another solid. Each carries a spec.
  // 2026-11-19 (a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_
  // it_waits): +2 -- the inbox is read once per page, and a write runs once the
  // gate opens rather than behind the queue. Each carries a spec.
  // 2026-11-19 (the_first_end_of_a_joint_offers_the_contact_faces_the_pane_already_holds): +1 --
  // an end's contact candidates as sets. It carries a spec.
  // 2026-11-20 (the_viewer_says_nothing_about_itself): -1 -- the no-element and
  // the scoped instruction are one empty line now, so their two checks are one,
  // renamed. It carries a spec.
  // 2026-11-23 (a_seat_and_a_pattern_get_contact_suggestions_too): +1 -- a
  // seat's or a pattern's row reaches each side's feature. It carries a spec.
  // 2026-11-23 (editing_a_feature_opens_its_form_where_the_tree_was): +4 -- the
  // set a feature is edited as: the toggle, its lines in words, the tick, the
  // proposals the tick answers. Each carries a spec.
  // 2026-11-24 (right_click_offers_what_the_form_does_and_the_bar_over_the_canvas_
  // only_plays): -10 -- the bar's binding sentences, end choice, leader, help lines
  // and suggestion summary retired with their specs (11 checks); the still
  // right-click's message is one new check with its spec. (Comment added by the review.)
  // 2026-11-30 (the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_
  // about_the_folder): +1 -- a saved folder the browser never answers about. It
  // carries a spec. Integration's 330 (a_write_from_the_form_or_the_menu_never_
  // vanishes_without_a_word, +1) plus this one, re-measured at the review merge.
  // 2026-11-30 (an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d): +4 --
  // an assembly its members' meshes cover, the meshes that draw a part, a member
  // carried at its assembly's path, and v2's covered links on the real store. Each
  // carries a spec.
  // 2026-12-09 (the_same_faces_on_another_mesh_are_not_a_correction): +2 -- the
  // restated feature (fold, tick) and a correction's words, solid and drop hover.
  // Each carries a spec.
  // 2026-12-09 (a_suggestion_opens_on_its_own_view): +4 -- a feature's view:
  // the fold, the derived view, the part frame, what it draws. Each carries a spec.
  // 2026-12-10 (a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form): +2 --
  // a face's twin on the drawn mesh, and the tick that never lets go of what the
  // form did not show. Each carries a spec.
  // 2026-12-10 (view_defaults_sit_outside_the_binding_menu_and_overrides_inside): +2 --
  // a feature's view in two layers (the defaults, its own settings) and Save view
  // keeping each part's look. Each carries a spec.
  // 2026-12-11 (an_accepted_twin_stays_on_the_design_mesh): +1 -- an accepted
  // twin stays on the mesh the feature is bound on. It carries a spec.
  annotate: { declared: 348, enrollable: 348, names: "a5e27f404b5d" },
  // 2026-10-28 (the_scene_pane_is_one_flyout_that_reads_over_http): +14 on
  // integration's 699/666 (re-measured at the review merge) --
  // 19 names in, 5 renamed out. Every new name carries a spec but two: the
  // `[real] SKIPPED:` pushes of the hosted read-only half and of "the scene
  // pane reads over HTTP", whose condition is the literal `true`, so no
  // mutation can redden them.
  // 2026-10-28 (the_active_study_is_a_compact_band_...): +8 fast, +6 browser
  // on top, re-measured at that review's merge.
  // Then +2 (the_kinematic_study_reads_like_every_other_study_and_its_plot_
  // shows_both_tolerances): two new checks on the plot, and ten renamed for
  // the unbounded model, the results pane and the scene no longer standing
  // it down, and the leaders' hide count (the window holds twelve). Every
  // new name carries a spec but one, Fit's "in that mode",
  // which had none under its old name either. Re-measured at its review
  // merge.
  // Re-measured again at the same review's second merge, on top of
  // a_study_is_a_translucent_group_on_the_dag. Then +4
  // (an_interface_suggests_the_faces_that_touch, above).
  // 2026-10-29 (the_plus72_stop_is_the_travel_datum): one renamed, the live
  // plot's check -- the -7 band alone, joining the envelope with no step --
  // with its spec.
  // 2026-10-29 (a_face_is_picked_the_way_cad_picks_it): +22 -- four for the
  // nav's divider, seventeen for the armed pick on ?mock=1, one [real] for
  // Jeff's bore reproduction on P2. Every one carries a spec. Re-measured at
  // the review merge, on top of the_wheel_the_column_and_fit_behave's +6.
  // 2026-10-29 (the_rearrange_animates_and_centres_the_active_study): +3 on top of
  // the pick handoff -- landing, reduced-motion landing, never-blinks -- re-measured
  // at the review merge.
  // 2026-10-29 (a_rail_row_with_a_proposal_says_so_and_accepts_it_in_place):
  // +15, the rail-suggestion suite. Every one carries a spec but its
  // `[real] ... (skipped: ...)` push, whose condition is the literal `true`.
  // Both re-measured together at the rail_row review merge: 755 + 3 + 15.
  // 2026-10-30 (the_annotator_has_no_front_door): -8. The standalone page's
  // checks went (the dropdowns, the arrival menu's boxes and persistence, the
  // console, the transport line, the rail's resize, the full-page link) and the
  // same suites say what is true of the pane instead. Six names carry over
  // renamed with their spec; two specs retired with their guard. A few of the
  // new names carry no spec (see the lesson's list) -- the pin is raised for
  // them rather than a spec written, which is allowed and is this line.
  // 2026-10-29 (the_contributor_table_lives_in_the_results_pane_and_groups_are_
  // checkboxes): +2 -- the checkboxes' own check (replacing the four-state one)
  // and Unused leaving the results pane untouched -- one renamed for the
  // contributors' move. Every new name carries a spec.
  // 2026-10-30 (a_leader_starts_at_the_mark_it_names_on_every_tier): +5 in the
  // seam suite (the two screenshot rows at 1600x1000 and 1920x1080, the re-lay,
  // the pinned header, the reopen) and four renamed (a row's hover lighting its
  // ends' leaders; the zoom scaling the DAG alone, its zoom-out, and Fit leaving
  // the grid at its own scale). Every one carries a spec.
  // 2026-10-30 (a_preview_pane_replaces_the_hover_popups_and_one_record_backs_
  // every_mark): +13 -- the topology suite's hover-card block replaced by the
  // Preview's (hover, freeze, return, Escape, empty canvas, keyboard, names,
  // the label), the popover's own contracts moved to a new stack-page suite,
  // a suite for the scene's anchor hover and pick, the real scene's own
  // pointer on an anchor, and a contributor row's hover. Four specs
  // re-anchored with their guard, three moved suite with theirs, twelve new names
  // carry a spec; the rest are ports of checks that had none (the lesson
  // lists them), and the pin is raised for those.
  // 2026-10-30 (a_point_exports_its_xyz_against_angle): +7 -- one new suite,
  // the point export (a skip line and six checks: search, name, row count,
  // the tangential link's values, its fixed mount end, the remembered
  // choice). The plate-end values carry a spec; the rest ride the same
  // download and the pin is raised for them.
  // 2026-10-30 (descending_leaders_take_a_path_that_cannot_cross): two
  // renamed, count unchanged -- the angled path-shape checks (mock and real)
  // re-worded for the flat run out of the rails. Neither carried a spec under
  // its old name; the crossing rule itself is witnessed in the fast tier.
  // 2026-11-03 (the_dag_holds_still_and_the_filter_bar_stays_put): +6 -- the
  // study change as one continuous frame, the leaders' one ink on both tiers,
  // the first row clear at scroll 0, the three bars pinned, a click never
  // moving the drawing sideways. Every one carries a spec.
  // (Re-pinned at the review merge onto integration's 793/760.)
  // 2026-11-03 (each_stop_is_its_own_stack): two renamed -- the kinematic
  // plot's check now reads each stop's error bar, and the limit card's
  // S461-261. Both carry a spec.
  // 2026-11-03 (a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there): +8 -- the mock list, its
  // hover wash, the wash coming down and Take; the hub spindle end's real
  // list and wash; the armed row naming a real round face's class and
  // radius; the list crossing the seam into the shell's nav. Each carries a
  // spec.
  // (Re-pinned at the review merge onto integration's 801/768, with the_dag_holds_still's +6 on top.)
  // 2026-11-03 (coaxial_ends_share_one_3d_node): +5 and two renamed -- the
  // spindle joint as one dot, the link centres staying two, no unplaced node
  // drawn, the fan-in of the joint's leaders and the pointer on the joint;
  // the every-node and bind-mode checks re-worded for the lines a joint and
  // an unplaced node no longer draw. All seven carry a spec (the two renamed
  // under their new names).
  // Review rework, same day: +1 -- the real pointer on the grid row of an edge
  // inside the joint, or of one leaving it, emphasises the joint's one 3D dot.
  // It carries a spec.
  // (Re-pinned at the merge of integration 0816cccf into the handoff branch.)
  // Round 2 of its review, 2026-11-04: two renamed, count unchanged -- the
  // joint's fan-in (every member posted at the one dot; every LIT member's
  // leader ends there) and the pointer on the joint's edges, both re-derived
  // by rule after the slide re-author retired the names they read. Both specs
  // moved to the new names.
  // 2026-11-03 (the_kinematic_grid_is_a_stack_of_sub_stacks): +1 -- the
  // kinematic suite's table checks re-pointed at the grid's stack: the page
  // shape, Unused leaving the results pane (its stop picker) untouched, the
  // clicked term row and the sensitivity's curve renamed; the six-contributor
  // table and the travel group row out; the live stack, the travel fold and
  // the +72 stop in. Every one carries a spec, and two re-anchored with the
  // code they mutate. And one renamed for the rows' body tint (pitch_system's
  // bands and rows), which carried no spec under its old name either.
  // (Re-pinned at the merge of integration 8d8baf7a into the handoff branch.)
  // Review rework, 2026-11-04: +1 -- every sub-stack label whole inside the
  // drawing and the topmost hit at its centre, parked or not. It carries a spec.
  // the_joint_is_the_node_and_an_edge_says_only_lit_or_unlit, 2026-11-04: 0,
  // "an untraced bar is stroked in the untraced colour" swapped for "every
  // DAG bar is one ink and two weights", which carries a spec.
  // the_browser_tier_reds_left_after_the_slide_re_author, 2026-11-04: 0, one
  // renamed -- "the jog zone is measured against the product graph's own 61
  // leaders" lost its literal when the count moved to the plan; it carried no
  // spec under its old name either. (Comment added at review.)
  // 2026-11-05 (everything_in_3d_is_transparent_until_an_action_needs_a_face):
  // +3 -- the kinematic study at rest is translucent mesh by mesh, a hidden
  // body draws nothing on any part, and ticking it brings every copy back;
  // five renamed (a study ghosts its parts, the armed pick keeps its
  // neighbours ghost). Each carries a spec.
  // the_rail_holds_still_and_takes_the_face_jeff_picked, 2026-11-05: +7 --
  // the "annotate rail holds still" suite. Six carry a spec; its skip row (a
  // constant true, printed only when the projections are absent) has none,
  // like every other suite's.
  // the_dag_is_coloured_by_a_chosen_attribute_and_spaced_to_taste, review
  // round 1, 2026-11-05: +3 -- the scene draws each body part in its DAG ink,
  // a graph width widens the live DAG and survives a reload, a colour-by puts
  // the overlay on the bars and survives a reload. Each carries a spec.  // the_grid_fits_the_screen_and_its_brackets_say_what_nests_in_what,
  // 2026-11-05: -1. Three crop-on-the-row checks became one (no grid row
  // draws a crop) and one more went (an edge with no crop key's empty cell);
  // one added -- at 1600x1000 every row's part cell takes the click. The
  // sticky-rails checks are inverted and renamed (the rails scroll with the
  // grid now), as are the row-tint, component-cell, thumbnail and stack
  // checks. A study's landing keeps the band inside the pane rather than
  // centring it sideways, so its two landing checks are renamed. The
  // part-cell check, both scroll checks, the stack check and both landing
  // checks carry a spec; the sticky spec is deleted.
  // Merged with integration (review round 2, 2026-11-06): 836 - 1, then +2 --
  // no grid number and no part number clips, totals rows included; a pane
  // narrowed with no repaint takes its zoom box's floor with it. Each carries
  // a spec.
  // the_grid_and_the_dag_move_with_the_mechanism, review round 1, 2026-11-06:
  // +2 -- on the kinematic page Play moves the pose, and a second click
  // pauses it where it stopped. Each carries a spec.
  // Merged with integration (review of the_grid_and_the_dag_move_with_the_mechanism, round 2, 2026-11-06): re-pinned from the census of the merged tree.
  // the_rail_reads_as_a_tree_of_bodies_joints_and_faces (rework, 2026-11-06):
  // +7 -- on the live study the nav's rows carry their kind and mark, the
  // end taken this session reads picked now, the legend names every mark,
  // each level steps in a full indent, every kind draws a glyph, attention
  // keeps a row's words in ink, and an isolated part stays on one line, its
  // checkbox and buttons beside its name. Each carries a spec aimed at the
  // wiring or the rule.
  // a_part_with_many_interfaces_is_drawn_as_a_component_with_pins,
  // 2026-11-06: +7 -- the "parts as blocks" suite. Six carry a spec; its skip
  // row (a constant true, printed only when the projections are absent) has
  // none, like every other suite's.
  // (Re-measured on the merge with integration's 837, review round 1: 844.)
  // Review round 1 (REQUEST CHANGES, block body): +2 in "parts as blocks" --
  // every block inside its own body's field, and the grid's room at 1600
  // beside the strip. Each carries a spec.
  // Merged with integration again before hand-back (review round 1 rework,
  // 2026-11-06): integration's 846 + this branch's 9 = 855, measured.
  // 2026-11-08 (the_scene_draws_the_model_alone_and_every_node_it_places_has_a_
  // leader): +3 declared, +3 enrollable -- the end-stop model at rest draws its
  // parts and no context, and with P2 and no study every joint node has its
  // leader (each carries a spec); the suite's skip line is the third, left
  // unenrolled like the P2 seam suite's own skip line.
  // the_dag_and_grid_nest_coloured_bodies_and_compact_means_denser_rows
  // (2026-11-08): +4 in "the DAG zoom, Fit and the grid header" -- no band and
  // both layers outlined, one ink DAG and grid, Compact keeps pitch and
  // radius, Groups off means gone; each carries a spec. Three band checks
  // reworded to say no band is drawn (they had no spec before, nor now).
  // Review merge of the two (2026-11-09): counts summed against the merge base, names digest re-measured.
  // 2026-11-09 (a_folded_part_rides_its_own_body_in_the_sweep_and_the_bodies_
  // list): +2 in "the model drawn alone and led" -- the in-sweep drawn count
  // (was logged only) and every part of the model's bodies posed with its own
  // body. Each carries a spec.
  // 2026-11-09 (the_demo_path_reads_cleanly_on_a_projector): two out (the
  // flyout's "folder still needed" word at boot and its no-File-System-Access
  // SKIPPED push) and two in (no chip on a pane just opened; none while only
  // watching a sweep). Both new names carry a spec; the old word's mutation
  // moved to the scene-over-HTTP status check, which now sees the word after
  // a face is picked.
  // Review merge of the two (2026-11-09): counts summed against the merge base, names digest re-measured.
  // the_model_is_derived_once_and_the_left_column_is_its_tree, 2026-11-10:
  // -1 net -- the mirrored rail's checks left with it (the mechanism tree under
  // a study row, the type chips, a contributor row's click and keyboard, a
  // part row's second button, the pressed-Isolate line, the chain study's
  // nested elements) and the tree's own came in (the model's tree with the
  // pane open, a feature row's click and keyboard, the faces layer's rows, a
  // node picked in the scene, a body's fold, the bind-mode nest, the binding
  // strip); six renamed for the faces layer. Every new name carries a spec.
  // 2026-11-10 (one_selection_one_hover_and_leaders_off): +5 -- leaders off by
  // default (the default, the seam row with no leader, turned on, off keeps
  // the zone, the real graph's off stop), the feature row as the one title;
  // the legend check retired; sixteen of the nit's checks renamed with their
  // specs. Every new name carries a spec.
  // 2026-11-12 (the_pane_follows_the_one_selection_both_ways): +4 net -- five
  // in on the end-stop model with the run loaded (the selection told once with
  // one verb; the pane's let-go lets the page go; a grid row a highlight, no
  // goto; Escape with nothing armed; Escape with a pick armed), one out (every
  // contributor row carries Pick -- the Pick is retired); three renamed (the
  // goto that replaced re-pick, the return control after it, the gap popup
  // without Pick). Every new name carries a spec.
  // 2026-11-12 (a_binding_shows_the_moment_it_is_made_and_is_corrected_where_
  // it_is_shown): four swapped -- the pane's rows under a bound feature (sweep
  // and bind mode), the element row click and the bind bar give way to the
  // bound line in both modes, Correct arming the pick in bind mode, and Cancel.
  // Every new name carries a spec; the retired four's are deleted. Its review
  // round renamed one more: the taken end's picked-now mark on the pane's row
  // gives way to the taken end's bound line naming the face (rail holds still).
  // 2026-11-12 (hover_and_select_light_the_same_things_on_all_four_surfaces_
  // and_nothing_goes_opaque): +7 net -- the handoff's table on the end-stop
  // model (ten in: a part hovered and left, a part selected, a body selected,
  // the locating boss revealed, an interface hovered, a joint hovered, a gap
  // hovered from the grid, bind mode and its leave), the painted check in two
  // strengths in; the leg-glow checks (one span, the branch curve, that leg's
  // rows, the hot rail's halo) and the unbound-row note out; the body-row,
  // bound-row and armed-pick guards renamed with the rule. Every new name
  // carries a spec except one: `[real] a mid-rail point under the pointer
  // lights nothing on either surface` pins an absence no single edit can
  // reintroduce (a rail has no entry in the lighter's registry), so it is
  // declared without one -- said here, in the diff.
  // 2026-11-13 (the same handoff, round 2 after review): +2, Escape letting
  // go of a body selection and a real pointer on a body's field selecting
  // it -- the review's two blockers, each with a spec.
  // 2026-11-13 (a_feature_is_bound_once_to_a_set_of_faces, review round 2):
  // +1 -- the armed pick's click on a face with an interrupted like face
  // offers the group and writes nothing until it is answered. It carries a
  // spec.
  // 2026-11-14 (the_page_is_a_fixed_layout_and_nothing_scrolls_the_
  // document): -37 net. Out: the DAG-to-grid leader matrix (styles, the jog
  // zone's grip and drag, a row's leaders, their ink), the document-scroll
  // contract testHeightBudget pinned, the header pinned by JS, the preview
  // pane's width and the dot under the pinned header. In: the region
  // contract and the two re-purposed seams. Twelve renamed specs follow
  // their guards and eight are deleted with theirs; seven new names carry
  // specs (the region contract's scroll independence, the carried scroll and
  // the unshifted rows; the side and row dividers, the reload, the Preview's
  // default). The rest of the new names are rewordings of guards that had no
  // spec before ("every leader ..." read over zero leaders now, so it says
  // "every row keeps its bar") and are declared without one --
  // ISSUE_20261114_reworded_browser_guards_of_the_fixed_shell_carry_no_spec.md
  // lists them.
  // 2026-11-15 (a_suggestion_names_its_face_and_the_mating_side_ranks_the_candidates): +6 -- the suite's five checks, each
  // with a spec, and its "(skipped: ...)" line, which no mutation can redden
  // (it passes exactly when the data is absent) and so carries none.
  // 2026-11-15 (a_pattern_is_bound_as_its_like_faces_and_a_face_can_be_added): +12 --
  // the pattern suite: the filter count and what Unbound lists, the offer on face
  // 744, Take all, the fit in the body and the Preview, Add a face, two Removes,
  // Shift-click, and the count dropping by one. Each carries a spec; the suite's
  // "(skipped: ...)" line does not (it passes exactly when the data is absent).
  // 2026-11-16 (the_map_draws_the_end_stop_model): +28, the map suite -- the
  // default and the switch, the counts, the fit, the one selection and hover
  // against the tree, the grid and the scene both ways, the view. 26 carry a
  // spec; the suite's skip arm and its "nothing threw" absence cannot be
  // witnessed, so the pin is raised for those two.
  // 2026-11-16, round 2: +2, Fit and the 0 key are the rails' again after the
  // map, on the same page and on the legacy model (the review's B1), each
  // with a spec; and one renamed -- the app suites' "says nothing about a
  // classic view" now counts the word everywhere but the DAG region's own
  // switch (the review's B2), still without a spec.
  // 2026-11-17 (the_map_is_portrait_as_jeff_drew_it): +4 -- no jumper
  // crosses a name on the real map, a still click inside a box selects its
  // part, a press inside a box that moves pans, a district's field selects its
  // body. Each carries a spec.
  // 2026-11-17 (a_joint_says_what_kind_it_is): +1 -- the hub to blade joint
  // is the rotary joint on the real map and in the tree. It carries a spec.
  // 2026-11-17 (the_map_is_the_only_drawing_and_classic_retires): -133 --
  // three suites deleted whole (the respine, the leaders across the seam,
  // parts as blocks) and every rails-only check of the rest, each with its
  // spec; the checks that still hold re-pointed at the map and the grid, many
  // renamed, each spec following its guard (twenty with a new mutation, the
  // old anchor having gone with the rails). The lesson carries the table.
  // 2026-11-18 (a_bound_pattern_offers_the_whole_pattern_on_the_other_part): +5
  // -- the opposite pattern's line, head offer, hover and Take, each with a
  // spec, and the suite's `[real] ... (skipped: ...)` push, whose condition is
  // the literal `true`, so no mutation can redden it.
  // 2026-11-19 (a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_
  // it_waits): +3 -- the pitch plate's Keep reads pending in the frame and the
  // others wait; it writes one event and leaves nothing pending (each with a
  // spec); and the suite's `(skipped: ...)` push, the literal `true` again.
  // 2026-11-19 (the_first_end_of_a_joint_offers_the_contact_faces_the_pane_already_holds): +4 --
  // the first end lists the engine's candidate as one row and Take binds the set (each
  // with a spec), and the suite's `(skipped: ...)` pushes, the literal `true`.
  // 2026-11-20 (an_assembly_is_an_outline_and_its_parts_may_sit_in_two_bodies): +2 --
  // the two-body fixture drawn on the map's page: its outlines with no note,
  // and their names as the browser sets them. Each carries a spec.
  // 2026-11-20 (the_groups_switches_reach_the_map_and_the_grid_brackets_an_assembly_in_two_bodies): +10 --
  // the Groups switches on v2's page and the race-rows fixture: eight checks with a spec each;
  // the suite's `(skipped: ...)` push, the literal `true`; and "nothing threw on the Groups
  // page", which every one of the eight mutations leaves green and no plausible one reddens alone.
  // Round 2 of the same handoff: +2 -- a real pointer over a hidden box or district finds nothing,
  // and the fixture's hidden outline is not hit. Each carries a spec.
  // 2026-11-20 (the_viewer_says_nothing_about_itself): three pushes renamed with
  // their rewrite -- the empty Preview, an internal interface's Preview, the
  // totals' fold -- each asserting a page-describing sentence is gone. None
  // carried a spec before, and none is written: each is the browser twin of a
  // fast guard that carries one.
  // 2026-11-23 (editing_a_feature_opens_its_form_where_the_tree_was): -38 -- six
  // suites of the feature body, the offer bar and the bind form retired with their
  // specs, the faces layer's checks under the rail; the feature's form is one new
  // suite. Every new check carries a spec but the suite's `(skipped: ...)` push.
  // 2026-11-24 (right_click_offers_what_the_form_does_and_the_bar_over_the_canvas_
  // only_plays): +6 -- the right-click menus are one new suite (ten checks with
  // specs, and its `(skipped: ...)` push); five checks that read the bar's binding
  // lines retired with their specs. (Comment added by the review.)
  // 2026-11-30 (the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_
  // about_the_folder): +8 -- two new suites: a saved folder the browser never
  // answers about (a premise, the pane drawing, a tick both ways) and the grid's
  // handle in every view (three). Every new check carries a spec but the first
  // suite's `SKIPPED` push. Review round 1: +3 -- a saved folder the browser
  // answers about at once (a premise, the inbox replacing the served log, both
  // with specs, and its `SKIPPED` push).
  // Integration's 777/750 (a_write_from_the_form_or_the_menu_never_vanishes_without_a_word,
  // +4) plus these 11, re-measured at the review merge.
  // Review merge (the_real_browser_checks_hold_their_premise_by_construction): the menus
  // suite's skip line was renamed, so the name set moved with no change in count.
  // 2026-11-30 (an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d): +3 --
  // the pitch link drawn once at rest, isolated by its id and in the P2 run. Each
  // carries a spec.
  // 2026-11-30 (what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_
  // the_preview): +1 -- no menu, form or pane control offers Flip, owner-not-in-set
  // or a binding's optional fields. It carries a spec.
  // 2026-12-01 (the_annotate_browser_check_is_green_and_a_tier_runs_it): +1 -- the
  // annotate pane's own browser check runs as one suite of the whole tier. It carries
  // a spec.
  // 2026-12-01 (the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them):
  // +8 (on 793 from the line above) -- one new suite: a width change refits, an orbit is kept, Reset view, a
  // middle-click on a surface and over nothing, isolate off, the grid in a 1440
  // window. Every check carries a spec but the suite's `(skipped: ...)` push.
  // 2026-12-01 (the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows):
  // +8 -- one new suite: the form's width and the tree's in a drag each, the
  // camera with Frame the part being bound off and on, one occurrence lit on hover.
  // Every check carries a spec but the suite's `(skipped: ...)` push. The armed
  // pick's hover check renamed ("on every occurrence" -> "on the occurrence under
  // the pointer"); its spec re-keyed under the new name.
  // 2026-12-04 (the_right_click_premise_strips_the_step_faces_proposals_too): +1 -- the
  // menus' premise folded: one suggestion, none standing. It carries a spec.
  // 2026-12-09 (the_study_prints_as_one_sheet): +7 -- one new suite, the study's one
  // sheet: the page's control, the sheet in the shell's place, its figures and open
  // rows against the projection, one landscape letter page printed, no sheet for a
  // study the features do not compose. Every check carries a spec but the suite's
  // `(skipped: ...)` push.
  // 2026-12-09 (a_suggestion_opens_on_its_own_view): +5 -- "a feature opens on
  // its own view": Snap, Save view, the eased move, Next under Bound, each with
  // a spec; and its `[real] ... (skipped: ...)` push, whose condition is the
  // literal `true`, so no mutation can redden it.
  // 2026-12-10 (a_feature_shows_its_own_citation_or_none): 0, three renamed --
  // the fixture seat's, arm_tip's and the real boundary node's Preview checks now
  // say a node pictures no side and shows at most its own crop. None of the three
  // had a spec before the rename and none has one now; the fast tier's six
  // witnessed specs (the [real] walk among them) carry the contract.
  // 2026-12-10 (the_display_buttons_act_and_the_active_path_is_one_heavy_line):
  // +9 -- one new suite, a study's route and the toolbar's buttons: on each of
  // v2's studies one path, two strengths, Unused in place and no assembly
  // shortcut; Collapse and Expand all on the whole model; no Unused without a
  // study; Fit only off the fit; the rest of the bar. Every check carries a
  // spec but the suite's `(skipped: ...)` push.
  // 2026-12-10 (every_feature_and_edge_is_on_a_hit_list): +16 -- "the model's
  // Checklist": fifteen, each with a spec (the grid's selection among them), and
  // its `[real] ... (skipped: ...)` push, whose condition is the literal `true`.
  // Review merge of the two (2026-12-11): counts summed against the merge base, names digest re-measured.
  // 2026-12-10 (view_defaults_sit_outside_the_binding_menu_and_overrides_inside): +5 --
  // "a feature opens on its own view" gains its two layers: the controls at once,
  // a form's own Section and Other parts, Snap off and back, a default reaching an
  // open form and not an override, and an override read back after a reload. Each
  // carries a spec. Its review round: +1, Suggested view with Snap off. It carries a spec.
  // 2026-12-11 (the_small_findings_of_the_batch_1_walk_are_fixed): +8 -- the
  // one sheet's suite gains the held read (sheet, study and model pages quiet,
  // the sheet drawn once it answers) and the verdict lines at 1366 x 768; the
  // Checklist a cancelled pick; the toolbar suite the bar at 1900 and 1700 px
  // with the pane open. Each carries a spec.
  // 2026-12-11 (the_blade_root_is_a_line_through_its_two_bearings), review
  // round 1: 0, one renamed -- the map suite's "the hub to blade joint is the
  // model's rotary joint" read the node v2 no longer has, and now reads the
  // blade's hinge as its two bearing fits. It carries a spec.
  // 2026-12-11 (the_grid_is_the_checklist): +1 -- the Checklist suite became
  // the grid's: -6 (the nav's Checklist row, the table's rows and grouping, an
  // open row's facts, selecting in the grid from the table, the study's count
  // opening the table) and +7 (the model's grid has a row per node and edge, a
  // feature leads its part's run, a row's three facts, Sign holds the Preview,
  // a count filters the grid and keeps its address, the kinematic grid's rows
  // beside the hub chain and their facts). Each new one carries a spec; the
  // removed ones' specs are deleted; the suite's `[real]` skip line is renamed.
  // 2026-12-12 (a_sign_press_is_one_event_and_says_so_while_it_writes): +3 --
  // an unanswered press is refused at once with no folder asked, a press
  // turns Sign off and says it is signing, and one press with a second press
  // inside it lands one event carrying the answers given at the press. Each
  // carries a spec.
  browser: { declared: 865, enrollable: 838, names: "0a2b7dd0c604" },
};


// WHAT THIS CENSUS STILL CANNOT SEE, computed nowhere and stated here, printed
// by every census run and pinned key-for-key by
// tests/test_mutation_witnesses.py.
//
// A gate with known bypasses is worth having; an UNDOCUMENTED one is not. Each
// of the three arrivals the 2026-09-30 pass closed had been sitting in the
// mechanism since it was built, invisible until a reviewer went looking -- so
// what is left over is emitted by the tooling rather than left in a review
// report for the next reviewer to rediscover.
export const CENSUS_LIMITS = {
  python_not_censused:
    "the `python` tier is not censused at all: pytest has no one file its " +
    "guards are written in, so a pytest guard can arrive unenrolled and move " +
    "nothing here (ISSUE_20260923_the_guard_census_cannot_see_a_pytest_guard)",
  browser_scan_unverified:
    "the browser source's scan is pinned but never paired against a run by " +
    "equality -- the tier needs a real Chrome, and its declared names are " +
    "templates one suite or two may print, so `declared == executed` is false " +
    "there by construction. The other direction IS checked at the tail of every " +
    "browser run (`ran âŠ† declared`, `ranNotDeclared`), so a guard written in a " +
    "shape the scan does not match is reported by name; what stays unseen is a " +
    "declared guard that no run reached",
  incomplete_run_pairs_one_way:
    "a fast tier that reports a SKIP ran a SUBSET, so only `everything that " +
    "ran was declared` is checked and `everything declared ran` is not. This " +
    "is the normal state in a worktree, where data/ is gitignored and the " +
    "viewer's [real] tier has no projection -- tests/test_viewer_js_suite.py " +
    "is the red that says so for the viewer, and tests/test_annotate_js_suite.py " +
    "for the annotator",
  digest_names_no_name:
    "the `names` pin says the guard set moved, never which name moved -- run " +
    "`node scripts/run_mutation_witness_tests.mjs --unenrolled` for the guards " +
    "with no spec",
  pin_raised_without_a_spec:
    "raising a pin instead of writing a spec is allowed and is not detected " +
    "as anything: it is a line in a diff and a reviewer is the only check on it",
};

// The directory of mutation specs -- one file per witnessed guard, named for
// the guard it witnesses. One file rather than one table because the table was
// a collision surface: `HANDOFF_20260921_policy_free_brief_residues` shipped
// four guards and enrolled none of them, for the stated reason that the
// enrolling handoff was live in a sibling worktree and two agents editing one
// JSON file would have collided. Two agents enrolling two guards now touch two
// files that cannot collide, because neither of them chose the name.
export const SPEC_DIR = ["scripts", "mutation_witnesses"];

// Everything under SPEC_DIR that is NOT a spec. The prose that used to be the
// table's `about` block lives in the README beside them.
export const SPEC_DIR_README = "README.md";

/** Source text, LF-normalised -- the repo is checked out with CRLF on. */
export function sourceOf(repoRoot, relative) {
  return readFileSync(join(repoRoot, ...relative.split("/")), "utf8")
    .replace(/\r\n/g, "\n");
}

// A name too long for one source line is written as adjacent literals --
// `"the bar carries that one sentence " +\n  "and nothing else"` -- so the
// name a reader sees printed exists nowhere in the file as one string.
// Closing the seams before scanning is what makes the scan work at all; it
// deliberately misrepresents the file's text, joining exactly what the JS
// engine joins, and so is only ever used to read a NAME.
const SEAMS = [/"\s*\+\s*"/g, /`\s*\+\s*`/g];

/** `sourceOf` with every adjacent-literal seam closed. */
export function joinedSource(repoRoot, relative) {
  return SEAMS.reduce((text, seam) => text.replace(seam, ""), sourceOf(repoRoot, relative));
}

/**
 * Every guard declaration in `text`, as `{name, interpolated, at}`.
 *
 * A declaration is `<call>(` -- not preceded by a `.` or a word character, so
 * a method of the same name is not one -- whose first argument is a string or
 * template literal. `skipCall` is the same, and its occurrences are recorded
 * so the caller can subtract them.
 */
function declarationsIn(text, call, skipCall) {
  const found = [];
  const pattern = new RegExp(
    String.raw`(^|[^.\w$])(` + call + (skipCall ? "|" + skipCall : "") +
    String.raw`)\(\s*(?:"((?:[^"\\\n]|\\.)*)"|\x60([^\x60]*)\x60)`, "gm");
  // A name continued by a literal of the OTHER quote kind (`"a " + `b ${x}``)
  // is not closed by SEAMS, so the first literal alone would read truncated.
  // Found by the browser runner's `ran âŠ† declared` tail check: 13 printed names
  // the scan had cut at the seam.
  const continuation = /^\s*\+\s*(?:"((?:[^"\\\n]|\\.)*)"|\x60([^\x60]*)\x60)/;
  for (const m of text.matchAll(pattern)) {
    let raw = m[3] !== undefined ? m[3] : m[4];
    let interpolated = m[4] !== undefined && raw.includes("${");
    for (let rest = text.slice(m.index + m[0].length), more;
         (more = continuation.exec(rest)); rest = rest.slice(more[0].length)) {
      const piece = more[1] !== undefined ? more[1] : more[2];
      raw += piece;
      interpolated = interpolated || (more[2] !== undefined && piece.includes("${"));
    }
    found.push({
      name: unescapeLiteral(raw),
      // A template literal that interpolates resolves to a different string on
      // every run, so no entry can declare it: the runner compares the printed
      // name for EQUALITY. Measured, not assumed -- 46 of the browser tier's
      // 54 template names carry a live number
      // (ISSUE_20260922_forty_five_browser_check_names_are_interpolated_...).
      interpolated,
      skipped: m[2] === skipCall,
      at: m.index,
    });
  }
  return found;
}

/**
 * Every guard whose name is written into the tier's failure line directly.
 *
 * Same shape as `declarationsIn`, so the caller cannot tell them apart -- the
 * literal is found with its seams already closed, which is the only reason a
 * name spread over four `" + "` continuations reads as one string here.
 */
function printedIn(text, marker) {
  const found = [];
  const pattern = new RegExp(
    String.raw`"\s*` + marker.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") +
    String.raw`((?:[^"\\\n]|\\.)*)"`, "g");
  for (const m of text.matchAll(pattern)) {
    found.push({ name: unescapeLiteral(m[1]), interpolated: false,
                 skipped: false, at: m.index });
  }
  return found;
}

/** The two escapes a check name actually uses. Not a JS string parser. */
function unescapeLiteral(raw) {
  return raw.replace(/\\(["\\`])/g, "$1");
}

/**
 * Every guard the tree declares, per tier.
 *
 * `enrollable` is false where no entry could ever name the guard, and `why`
 * says which of the two reasons it is. Both are computed rather than listed:
 * a population whose enrollment cost is infinite used only to show up as an
 * author transcribing a paste-ready row and finding pytest red.
 */
export function enumerateGuards(repoRoot = REPO) {
  const out = [];
  for (const [tier, source] of Object.entries(GUARD_SOURCES)) {
    const text = joinedSource(repoRoot, source.file);
    const declared = declarationsIn(text, source.call, source.skip)
      .filter((d) => !d.skipped)
      .concat(source.printed ? printedIn(text, source.printed) : []);
    const timesNamed = new Map();
    for (const d of declared) timesNamed.set(d.name, (timesNamed.get(d.name) || 0) + 1);
    for (const d of declared) {
      const twice = timesNamed.get(d.name) > 1;
      out.push({
        tier,
        source: source.file,
        name: d.name,
        enrollable: !d.interpolated && !twice,
        why: d.interpolated
          ? "its name is built by interpolation, so it is a different string on every run"
          : twice
            ? `its name is declared ${timesNamed.get(d.name)} times, so a red cannot be attributed to it`
            : null,
      });
    }
  }
  // Deduplicate the twice-declared ones down to one row each: the enumeration
  // is of GUARDS, and two declarations of one name are one unattributable
  // guard, not two.
  const seen = new Set();
  return out.filter((g) => {
    const key = `${g.tier}\u0000${g.name}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

/**
 * A guard name SET, as twelve hex characters.
 *
 * Sorted before hashing, so moving a guard within its file is not a diff and
 * only the membership of the set is pinned. Twelve characters rather than the
 * whole digest because this is read and retyped by people: it has to fit on
 * the line it is pinned on, and 48 bits is far more collision headroom than a
 * set that changes a few times a week will ever spend.
 */
export function guardNameDigest(names) {
  // NUL-joined, not space-joined: a guard name is a prose sentence, so any
  // separator a name could itself contain would let two different sets hash
  // alike. The same separator the census keys (tier, name) on.
  return createHash("sha256")
    .update([...names].sort().join("\u0000"))
    .digest("hex").slice(0, 12);
}

// THE LINE SHAPE BOTH FAST RUNNERS PRINT, and the one this file parses to find
// out which guards a tier ACTUALLY RAN. `apps/viewer/run_tests.cjs` and
// `apps/annotate/run_tests.cjs` each print `PASS  <name>` / `FAIL  <name>`,
// two spaces, with any detail indented under it; a tier that could not run
// prints `SKIP  <name>` instead, and that run is a subset.
//
// `run_mutation_witness_tests.mjs`'s `TIER_HARNESS` holds the FAIL half of the
// same shape, for its own purposes. The two copies are paired on every pytest
// run through the runner PATH -- `GUARD_SOURCES[tier].runner` against that
// object's `script` -- rather than by sharing a regex, because the two files
// cannot import each other: the runner already imports this one.
export const RESULT_LINE = /^(?:PASS|FAIL) {2}(.+)$/;
export const SKIP_LINE = /^SKIP {2}(.+)$/;
// The runner's own arithmetic: `<ran - failed>/<ran> passed`, possibly with a
// skipped-tier clause after it. Read so the parse above is CHECKED against the
// runner's count rather than trusted -- see `pairExecuted`.
export const TOTAL_LINE = /^(\d+)\/(\d+) passed/;

/** Run one source's tier and return its stdout, or the reason it did not. */
function runTier(repoRoot, runner) {
  const proc = spawnSync(
    process.execPath, [join(repoRoot, ...runner.split("/"))],
    { cwd: repoRoot, encoding: "utf8", maxBuffer: 1 << 26, timeout: 300000 });
  if (proc.error) return { stdout: "", failure: String(proc.error.message) };
  if (typeof proc.stdout !== "string") {
    return { stdout: "", failure: `${runner} printed nothing on stdout` };
  }
  return { stdout: proc.stdout.replace(/\r\n/g, "\n"), failure: null };
}

/**
 * The scan, paired against what the tier actually ran.
 *
 * THIS IS WHAT MAKES THE SCANNER FALSIFIABLE. Everything else here trusts
 * `declarationsIn` to have found every guard: the pin says how many the scan
 * found, never whether the scan is right. A guard written in a shape the regex
 * does not match -- `test('â€¦')` in single quotes, or a name handed in by a
 * helper or a loop -- is invisible in BOTH directions at once: not censused,
 * therefore not enrollable, therefore never printed by `--unenrolled`.
 * Measured 2026-09-23: zero such declarations exist, which is a fact with a
 * shelf life and not a property of the mechanism.
 *
 * A reviewer established this pairing by hand on 2026-09-23 -- 516/516 and
 * 151/151, exact agreement twice. This is that measurement made to happen on
 * every run instead of once.
 *
 * Note what is NOT read: the exit code. A guard that ran and FAILED still ran,
 * and whether the fast tiers are green is `tests/test_viewer_js_suite.py`'s
 * question rather than this one. This function asks only *which names the tier
 * put on its own output*, so a legitimately red suite does not also produce a
 * spurious census failure -- and so spawning the annotate runner here does not
 * quietly become the gate
 * tests/test_annotate_js_suite.py is.
 *
 * Two directions, and only one of them survives an incomplete run:
 *
 *   ran but not declared   always checked. A subset run is still a subset, so
 *                          a name the tier printed that the scan never found
 *                          is a scanner miss whatever else was skipped.
 *   declared but not run   checked only when the tier reported no SKIP. From a
 *                          worktree the viewer's [real] tier has no projection
 *                          and ~94 checks do not run at all, so this direction
 *                          would say nothing there but "you are in a worktree"
 *                          -- which pytest already says, once, through
 *                          tests/test_viewer_js_suite.py.
 */
export function pairExecuted(repoRoot = REPO) {
  const guards = enumerateGuards(repoRoot);
  return Object.entries(GUARD_SOURCES).map(([tier, source]) => {
    const declared = new Set(
      guards.filter((g) => g.tier === tier).map((g) => g.name));
    const row = {
      tier, source: source.file, runner: source.runner,
      declared: declared.size, paired: false, complete: false,
      executed: null, ranNotDeclared: [], declaredNotRun: [], ranTwice: [],
      skipped: [], failure: null,
    };
    if (!source.runner) return row;
    const { stdout, failure } = runTier(repoRoot, source.runner);
    if (failure) return { ...row, failure };

    const ran = [];
    for (const line of stdout.split("\n")) {
      const hit = RESULT_LINE.exec(line);
      if (hit) ran.push(hit[1]);
      const skip = SKIP_LINE.exec(line);
      if (skip) row.skipped.push(skip[1]);
    }
    // The parse, checked against the runner's own arithmetic before anything
    // is concluded from it. A scan that finds nothing satisfies every subset
    // test there is; and a FAIL whose error text begins a line with `PASS  `
    // would otherwise be read as a guard nobody declared.
    const totals = [...stdout.matchAll(new RegExp(TOTAL_LINE.source, "gm"))];
    const reported = totals.length ? Number(totals[totals.length - 1][2]) : null;
    if (reported !== ran.length) {
      return { ...row, failure:
        `read ${ran.length} PASS/FAIL lines out of ${source.runner}, which ` +
        `reports ${reported === null ? "no total line at all" : reported + " ran"}` +
        ". The line shape this file parses (RESULT_LINE) and the one that " +
        "runner prints have parted company, so the pairing would be measuring " +
        "its own parse." };
    }

    const counted = new Map();
    for (const name of ran) counted.set(name, (counted.get(name) || 0) + 1);
    return {
      ...row,
      paired: true,
      complete: row.skipped.length === 0,
      executed: ran.length,
      ranNotDeclared: [...counted.keys()].filter((n) => !declared.has(n)).sort(),
      ranTwice: [...counted].filter(([, n]) => n > 1).map(([name]) => name).sort(),
      declaredNotRun: row.skipped.length
        ? [] : [...declared].filter((n) => !counted.has(n)).sort(),
    };
  });
}

/**
 * `ran âŠ† declared` for a source that cannot be paired both ways: every name in
 * `ran` that the scan neither found as a declaration nor can account for as an
 * interpolated template.
 *
 * This is the one direction that survives what makes the browser tier
 * unpairable by equality -- one declared name may be run by several suites, and
 * 46 of its names carry a live number -- because a name the tier put on its own
 * output that the scan never found is a scanner miss however many suites ran
 * it. An interpolated declaration is a template (`${...}` is a different string
 * on every run), so a ran name is accounted for when it matches one; those are
 * the guards the enumeration already flags `enrollable: false`.
 */
export function ranNotDeclared(ran, tier = "browser", repoRoot = REPO) {
  const mine = enumerateGuards(repoRoot).filter((g) => g.tier === tier);
  const exact = new Set(mine.map((g) => g.name));
  const templates = mine.filter((g) => g.name.includes("${")).map((g) =>
    new RegExp("^" + g.name.split(/\$\{[^}]*\}/)
      .map((part) => part.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("[\\s\\S]*") + "$"));
  return [...new Set(ran)].filter((name) =>
    !exact.has(name) && !templates.some((t) => t.test(name))).sort();
}

/** Every way one source's pairing came out wrong, in words. */
export function pairingFaults(row) {
  const faults = row.failure ? [row.failure] : [];
  for (const name of row.ranNotDeclared) {
    faults.push(`ran, and the scan never found it: ${JSON.stringify(name)}`);
  }
  for (const name of row.ranTwice) {
    faults.push("ran more than once, so a red cannot be attributed to it: " +
      JSON.stringify(name));
  }
  for (const name of row.declaredNotRun) {
    faults.push(`the scan found it and the tier never ran it: ${JSON.stringify(name)}`);
  }
  return faults;
}

/**
 * The file name a spec for this guard must be written at.
 *
 * Derived, and derived HERE only -- the Python half reads it out of this
 * file's `--json` rather than reimplementing it, because two slug functions
 * that agree today is the same bug as two hand-kept lists that agree today.
 * The trailing digest is what makes the name unique when the readable part is
 * truncated, and what makes a reworded guard's spec land at a different name
 * instead of silently keeping the old one.
 *
 * THE UNIT IS THE GUARD, NOT THE MUTATION, and that is why a spec file holds a
 * LIST of mutations. Five guards in the table this replaced were named by more
 * than one entry -- three ways to break the topology switch, two to break the
 * command-table ban -- because a guard worth witnessing is often worth
 * witnessing from more than one direction. Keying the file on the guard alone
 * keeps the name fully derived (nothing in it is chosen, so nothing in it can
 * collide), and makes "this guard has n mutations" the thing a reader sees
 * rather than n rows that happen to share a string.
 */
export function specFileName({ tier, expect_red }) {
  // The digest covers the tier and the guard's NAME and nothing else. NOT the
  // suite: a browser guard's name is declared once in the source and may be run
  // by two suites, so the enumeration -- which reads declarations -- cannot know
  // which suite a given guard belongs to. Keying on what the enumeration CAN see
  // is what lets `--unenrolled` print the exact file name to write for a guard
  // that has no spec yet, which is the difference between a census and an
  // instruction. (Measured before it was relied on: no two specs in the table
  // this replaced shared a tier and a name while differing in suite.)
  const digest = createHash("sha256")
    .update(`${tier}\u0000${expect_red}`)
    .digest("hex").slice(0, 8);
  return `${tier}__${slug(expect_red, 56)}__${digest}.json`;
}

function slug(text, cap) {
  const flat = text.toLowerCase().replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
  return (flat.length > cap ? flat.slice(0, cap).replace(/-+$/, "") : flat) || "unnamed";
}

/** Every mutation spec on disk, each carrying the file it was read from. */
export function readSpecs(repoRoot = REPO) {
  const dir = join(repoRoot, ...SPEC_DIR);
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((n) => n.endsWith(".json")).sort()
    .map((name) => ({
      ...JSON.parse(readFileSync(join(dir, name), "utf8")),
      specFile: name,
    }));
}

/**
 * The enumeration and the specs, joined.
 *
 * `enrolled` is a guard with a spec, `unenrolled` a guard without one and
 * `orphans` a spec naming a guard the tree does not declare -- which is what a
 * rename looks like from here, and the whole reason the join exists.
 */
export function census(repoRoot = REPO) {
  const guards = enumerateGuards(repoRoot);
  const specs = readSpecs(repoRoot);
  const key = (tier, name) => `${tier}\u0000${name}`;
  const declared = new Map(guards.map((g) => [key(g.tier, g.name), g]));
  const spec_of = new Map();
  const orphans = [];
  for (const spec of specs) {
    const k = key(spec.tier, spec.expect_red);
    // A `python` entry names no censused source, so it can never be an orphan
    // here; its pairing is against its own suite file, in the Python half.
    if (spec.tier !== "python" && !declared.has(k)) {
      orphans.push(spec);
      continue;
    }
    spec_of.set(k, spec);
  }
  const rows = Object.keys(GUARD_SOURCES).map((tier) => {
    const mine = guards.filter((g) => g.tier === tier);
    const enrolled = mine.filter((g) => spec_of.has(key(tier, g.name)));
    const pin = DECLARED_GUARDS[tier];
    return {
      tier,
      source: GUARD_SOURCES[tier].file,
      declared: mine.length,
      // `pinned` stays the bare count it always was, and the two new pins sit
      // beside it under their own names: `pinsMoved` (below) reads all three off
      // these rows, and the mutation tier's exit code is computed from it.
      pinned: pin.declared,
      enrollable: mine.filter((g) => g.enrollable).length,
      pinnedEnrollable: pin.enrollable,
      names: guardNameDigest(mine.map((g) => g.name)),
      pinnedNames: pin.names,
      enrolled: enrolled.length,
      mutations: enrolled.reduce(
        (n, g) => n + spec_of.get(key(tier, g.name)).mutations.length, 0),
    };
  }).map((row) => ({
    // The line to paste back when a pin moves, carried on the row so the
    // remedy is written HERE -- where the literal it replaces lives -- and not
    // re-derived by every reader that has to print one.
    ...row, pinLine: pinLine(row),
  }));
  return {
    guards: guards.map((g) => ({
      ...g,
      spec: spec_of.get(key(g.tier, g.name))?.specFile ?? null,
    })),
    specs,
    orphans,
    rows,
    // The pins, answered -- all three of them, per source. Nothing else in
    // this payload is a pass/fail.
    censusHolds: rows.every((r) => !pinsMoved(r).length),
  };
}

/** Every pin of one source that its tree no longer agrees with, in words. */
export function pinsMoved(row) {
  const moved = [];
  if (row.declared !== row.pinned) {
    moved.push(`${row.declared} declared, pinned at ${row.pinned}`);
  }
  if (row.enrollable !== row.pinnedEnrollable) {
    moved.push(`${row.enrollable} enrollable, pinned at ${row.pinnedEnrollable}` +
      " -- a guard has moved into or out of the population no spec can name, " +
      "which `declared` alone does not show");
  }
  if (row.names !== row.pinnedNames) {
    moved.push(`the guard NAME SET is ${row.names}, pinned at ${row.pinnedNames}` +
      (row.declared === row.pinned
        ? " -- the count did not move, so this is a guard swapped for another " +
          "or a guard renamed"
        : ""));
  }
  return moved;
}

/** The line to paste back into DECLARED_GUARDS, for the source that moved. */
export function pinLine(row) {
  return `  ${row.tier}: { declared: ${row.declared}, ` +
    `enrollable: ${row.enrollable}, names: "${row.names}" },`;
}

/** One line per source, for a human. Numbers right-aligned, no chrome. */
export function censusReport(rows) {
  const width = (pick) => Math.max(...rows.map((r) => String(pick(r)).length));
  const w1 = Math.max(...rows.map((r) => r.source.length));
  const w2 = Math.max(width((r) => r.declared), 8);
  return rows.map((r) => {
    const moved = pinsMoved(r);
    return `  ${r.source.padEnd(w1)}  ${String(r.enrolled).padStart(w2)} enrolled` +
      ` / ${String(r.enrollable).padStart(w2)} enrollable` +
      ` / ${String(r.declared).padStart(w2)} declared` +
      moved.map((why) => `\n  ${" ".repeat(w1)}  <-- ${why}`).join("");
  }).join("\n");
}

/** What the census cannot see, for a human. One line per limit. */
export function limitsReport() {
  return Object.entries(CENSUS_LIMITS)
    .map(([key, why]) => `  ${key}\n${wrap(why, 72, "    ")}`).join("\n");
}

function wrap(text, cap, indent) {
  const lines = [];
  let line = indent;
  for (const word of text.split(" ")) {
    if (line.length > indent.length && line.length + 1 + word.length > cap) {
      lines.push(line);
      line = indent;
    }
    line += (line.length > indent.length ? " " : "") + word;
  }
  return lines.concat(line).join("\n");
}

/** The pairing of scan against run, for a human. */
export function pairingReport(pairs) {
  return pairs.map((p) => {
    const faults = pairingFaults(p);
    if (!p.runner) {
      return `  ${p.source}\n    not paired against a run -- see ` +
        "CENSUS_LIMITS.browser_scan_unverified";
    }
    const how = p.complete
      ? `${p.executed} ran, ${p.declared} declared, both directions checked`
      : `${p.executed} of ${p.declared} ran (${p.skipped.length} SKIP), so only ` +
        "`everything that ran was declared` was checked";
    return `  ${p.source}\n    ${p.failure ? "COULD NOT PAIR" : how}` +
      faults.map((f) => `\n    <-- ${f}`).join("");
  }).join("\n");
}

if (process.argv[1] && normalize(process.argv[1]) === normalize(fileURLToPath(import.meta.url))) {
  const state = census();
  // The pairing runs the two fast tiers, so it is opt-in on BOTH modes rather
  // than something every reader of the census pays a few seconds for.
  const pairs = process.argv.includes("--executed") ? pairExecuted() : null;
  if (process.argv.includes("--json")) {
    console.log(JSON.stringify({
      sources: GUARD_SOURCES,
      pinned: DECLARED_GUARDS,
      limits: CENSUS_LIMITS,
      specDir: SPEC_DIR.join("/"),
      specDirReadme: SPEC_DIR_README,
      guards: state.guards,
      rows: state.rows,
      pairs,
      orphans: state.orphans.map((s) => ({
        specFile: s.specFile, tier: s.tier, expect_red: s.expect_red })),
      specNames: Object.fromEntries(
        state.specs.map((s) => [s.specFile, specFileName(s)])),
    }));
  } else {
    console.log(censusReport(state.rows));
    const moved = state.rows.filter((r) => pinsMoved(r).length);
    if (moved.length) {
      console.log("\nthe pins to write back into DECLARED_GUARDS:");
      console.log(moved.map(pinLine).join("\n"));
    }
    if (pairs) {
      console.log("\nthe scan, paired against what the tier ran:");
      console.log(pairingReport(pairs));
    }
    // ALWAYS printed, pairing or no pairing. The honest limits are not a
    // verbose mode: the three arrivals closed on 2026-09-30 had each been
    // sitting in this mechanism unnamed until a reviewer went looking, and a
    // gate whose bypasses are only in a review report grows a fourth.
    console.log("\nwhat this census cannot see:");
    console.log(limitsReport());
  }
}
