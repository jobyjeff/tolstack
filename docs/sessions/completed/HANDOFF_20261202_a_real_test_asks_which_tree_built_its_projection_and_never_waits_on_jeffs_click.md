---
priority: med
depends_on: []
model: sonnet
hitl: false
---

# HANDOFF 2026-12-02 — a_real_test_asks_which_tree_built_its_projection_and_never_waits_on_jeffs_click: the `[real]` readers of the shared projections check the stamp

Source: the 2026-12-02 triage sweep, class-scoped. Four live issues share one
shape. A test or check compares something tracked in this tree with a
gitignored projection in the main checkout's shared `data/projections/`. That
projection was built from whatever tree last ran `scripts/rebuild_projections.ps1`,
or it changes when Jeff clicks in the annotator. So the red lands on an
unrelated branch, or the green agrees with a stale artifact.

- `docs/issues/ISSUE_20261202_a_real_test_turns_the_suite_red_when_jeff_accepts_the_lug_binding.md` (med)
- `docs/issues/ISSUE_20261202_the_zone_rules_real_test_pairs_this_trees_study_edges_with_a_frames_projection_built_from_another.md` (low)
- `docs/issues/ISSUE_20261103_the_contact_suggestions_real_test_pairs_this_tree_with_a_projection_built_from_another.md` (med)
- `docs/issues/ISSUE_20260924_other_real_tiers_still_read_the_shared_projection_untested_for_freshness.md` (med: the annotate runner's two `[real]` checks and `tests/claims_registry.py`'s `smallest_chain` source)

Baseline: trunk `151443f7` (2026-12-02 batch merge). Scope: the tests and
checks those four issues name (`tests/test_body_propagation.py`,
`tests/test_zone_rules.py`, `tests/test_contact_suggestions.py`,
`tests/claims_registry.py`, `apps/annotate/run_tests.cjs`), plus a shared
helper under `tests/` or `scripts/projection_provenance.py`. Do NOT touch the
builders' output schemas, `tolerance_stack/` (night 2 of
`docs/SCOPE_end_stop_feature_solver.md` owns it),
`tolerance_stack/topology.py`, `scripts/build_topology_projection.py` and
`scripts/build_viewer_crops.py` (handoff
`a_features_size_is_a_field_the_loader_reads_and_the_projection_carries` owns
them).

## Deliverables

1. **One freshness rule, one helper.** The viewer's fast tier already does
   this: `apps/viewer/run_tests.cjs` reads each projection's provenance stamp
   (`scripts/projection_provenance.py`, `stamp()`), asks git whether the inputs
   the stamp names still match the tree under test, and makes a stale answer
   a failed check plus a skipped tier (handoff
   `fixture_pairing_reads_a_fresh_projection`, 2026-09-24). Expose that
   question once for pytest (a fixture or helper: "is this projection fresh
   for this tree?") and once for the annotate runner, reusing the viewer's
   logic rather than writing it again.
2. **Port it to every site the four issues name.** A stale projection makes
   the check **skip with a reason naming the stamp's sha and the inputs that
   moved**. It never fails, and never passes silently. Sites:
   `test_real_every_study_edge_returns_a_zone_or_a_gap` (zone rules),
   `test_real_the_live_projection_has_the_schema_and_a_row_per_gap_edge`
   (contact suggestions), the annotate runner's `planStudyTrace over every
   real study` and the live pitch-link face-suggestion check, and
   `claims_registry.py`'s `smallest_chain` re-derivation, including its
   absolute-path fallback to the main checkout from a worktree.
3. **No test waits on Jeff's click.** `tests/test_body_propagation.py::test_real_the_lug_waits_on_its_binding`
   (~line 432) asserts that `pitch_plate_link_flanged_bushing_height` is a
   `no_frame` gap and that its first-cut contribution is 0.15554689, both read
   off live data. It is meant to go red when Jeff accepts proposal event 0128.
   That red lands on whichever branch next runs `pytest -q`. Turn it into a
   test that holds either way: assert the edge is `no_frame` **or** derived
   with a finite value, and keep the first-cut number pinned. Move the "this is
   the cue to move the hand case" signal to a place a person reads (the
   addendum on `ISSUE_20261023_bind_the_pitch_plate_link_hole_in_the_annotator.md`
   already says it). Grep `tests/` for other `[real]` assertions that pin a
   binding state (`no_frame`, `not_bound`, `unbound`, a bound count) and list
   them in the lesson. Fix them in the same way only where the fix is the same.

This adds no new refusal. Every change turns a misfiring red into a skip with
a reason. That is the direction the guard rule allows.

## Definition of done

- In a worktree with a deliberately stale projection (edit a study edge in a
  scratch copy, don't rebuild), each ported site skips and names the stamp.
  In the main checkout after `scripts/rebuild_projections.ps1`, each one runs
  and passes. Record both runs in the lesson.
- The lug test is green with today's data, and green against a scratch
  `frames.json` in which the lug is bound (build one under
  `C:\workspace\tolstack\data\scratch\<slug>\`, never Jeff's binding log).
- Default tier and both fast node tiers green. New guards get their mutation
  specs.
- Lesson: the site list as ported, the grep list from item 3, and anything
  left over.
