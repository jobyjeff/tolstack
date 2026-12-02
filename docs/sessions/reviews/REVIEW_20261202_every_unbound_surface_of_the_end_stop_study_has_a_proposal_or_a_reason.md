---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason.md
reviewer: agent
date: 2026-12-02
verdict: APPROVE
blockers: 0
---

# Review — every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason

Branch `handoff/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason`
(4 commits, `97427628`..`17992f17`), merged into
`review/every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason`
cut from `integration` @ `73217c17`. Containment checked first: the handoff was
not already in `integration`. First review of this slug (no prior report on
the branch). Status letters: the lesson, the BIND list, the new issue and the
36 thumbnails arrive as `A`; `M` only on `scripts/propose_bindings.py`, its
test, `docs/ANNOTATION_SURFACE.md` and an addendum to an existing issue.

## What I verified

**The binding log (DoD 2).** In `C:\workspace\tolstack\data\inbox\feature-identity\`
I recomputed the author's digest myself: the 119 files that are not
`0119`–`0144` hash (`sha256sum <files> | sha256sum`) to
`d0907ef2fc86e969b22b939cd34a27bd74b01e5e2ca558d6b13d4c9e7f057362`, the
lesson's value; 145 files now. Each of the 26 new files is `verdict: proposed`,
`recorded_by: agent:<this slug>`. Nothing else was written there.

**The counts (DoD 1, lesson arithmetic).** Re-derived from
`data/projections/feature-geometry/frames.json` (`coverage`): 63 ends, by
source bound 20 / mate 9 / none 34. The 34 `none` rows collapse to **30**
distinct `bind` features. The four duplicates are the tangential-link bushing
bore, both inner-race bores and the pitch-arm link bore, each reached twice
through a mate. 29 of the 30 are `proposed: true`. The one that is not is
`pitch_arm_clocking_holes`, bound (0117) but unfittable, the BIND list's
"Nothing" row. 26 new plus 3 standing (0028/0029/0030) is 29. The BIND list's
rows count to 30 (29 accepts, 1 "nothing"), and its three *look first* rows
are exactly the three `confidence: medium` events (0130, 0131, 0136).

**Each proposal's geometry.** I fitted every new event's face set with
`feature_geometry.fit_face_set` / `fit_face` against the installed meshes.
Each one is one surface, of the class and radius the BIND list states: 7.144
(0119), 32.015 (0124), 2.413 (0125, four faces through both tabs), 3.975
(0128, 0129), 3.175 (0130, 12 faces through three solids), 32.000 (0131),
2.41 (0132, 0133), 7.141 (0134), 2.413 (0135, 0139, 0140), 2.4065
(0137, 0138), 3.983 (0141, 0144), and planar where a face is asked for. The
filed issue's claim checks out too: 0115's face 15 is a cylinder of radius
9.000, the outside of the eye.

**Thumbnails.** I read four: the pitch arm's link bore, the blade's clocking
holes, the race flange seat, and 0115's check image. Each shows the named
faces lit on the right part, as the row says.

**Links.** `node` and `topology` are real `VA.DEEP_LINK_PARAMS`, and
`topology_app.js:427` reads `pane=1`. The viewer has no feature-level
parameter, so `node=` is the query the pane takes. That a shared seat opens as
the interface with both sides is stated in the list's preamble. The author
opened all 30 links and read three by eye, naming which three. I did not
re-open them in a browser.

**"Ticking the new one ratifies both" (BIND list, lesson, ANNOTATION_SURFACE).**
True for the form's tick: `docs/ANNOTATION_SURFACE.md`'s gesture table says
the tick writes one more `bound` for each further proposal the set holds. The
fold checks `proposed <= bound`
(`tolerance_stack/feature_identity.py::_answered_proposals`). The two
proposals on `pitch_arm_link_bore` (0011, face 78; 0125, four faces) are
answered together that way. The other gesture behaves differently: a *pick*
(`AA.planAnswer("pick")`) accepts one proposal naming the picked face and
**rejects** every other open one at the end. The BIND list tells Jeff to take
the four-face suggestion, which is the form path, so the claim holds as
written.

**Trunk reads the new events.** I loaded the live inbox through a
`git archive master` export of `tolerance_stack/`, and all 144 events load.
Multi-face `proposed` events need no reader trunk lacks, so the overlay's
"schema extension into a shared inbox before the merge" window does not
apply here.

**The code.** `scripts/propose_bindings.py`, read whole in the diff:

- `face_ids` dedups, keeping `face_id` first.
- Each face's shape is judged before the set fit.
- The set must fit one surface or one pattern (`fit_face_set`).
- At a shared node the mesh must be the end's own feature's part. The feature
  key comes from `edge_end_feature`, and the `None` key path is already
  refused earlier as `no_such_key`.
- A rejected face anywhere in a set refuses the set.
- `already_there` is a subset test.

The scope fence held: no `apps/`, `docs/topologies/`, `feature_geometry.py`
or `kinematic.py` in the diff.

**New rules observed failing (guard check).** I broke each of the three new
rules in the worktree, one at a time, and restored it:

- the set-fit refusal reddens `test_faces_that_are_not_one_feature_are_refused`;
- the shared-seat part rule reddens `test_a_face_on_the_other_part_of_a_shared_seat_is_refused`;
- relaxing subset to overlap reddens `test_a_set_that_adds_a_face_to_an_open_proposal_is_new_and_a_smaller_one_is_not`.

Each run was 1 failed, 22 passed, naming the right test.

**Tactical record.** The record is consistent with the diff. It ran the default
tier in its worktree at `c7c51e57`: 1 failed (the deliberate worktree
`test_viewer_js_suite` red), 2789 passed, 1 skipped. It then re-ran the
doc-reading tests after the doc edits. Both fast node tiers ran, and no
browser suite or witness spec was added. Benefit of the doubt given.

## Tests

- **Pre-merge risky subset** (rows: Python under `tests/`, prose in a tracked
  doc, feature fits/frames), run in the review worktree on the merged tree:
  `tests/test_propose_bindings.py tests/test_feature_identity.py
  tests/test_feature_frames.py tests/test_fit_bound_features.py
  tests/test_mesh_route_doc_facts.py tests/test_tolerance_stack.py
  tests/test_provenance.py tests/test_thermal_exception_list.py
  tests/test_claims_registry.py tests/test_architecture_inventory.py`.
  Result: **349 passed, 1 skipped**.
- Fast tiers: `node apps/annotate/run_tests.cjs` **335/335**.
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` gave 521/522
  with the node-fs `[real]` tier refused. The cause is `results.json`,
  `topologies.json`, `crops.json` and `kinematic_studies.json`, built from
  `7dbab637` while `feature_geometry.py` and `feature_dof.py` have since
  changed on `integration`. Those changes came from a master sync, not from
  this diff. Re-run against a scratch root below.

(Post-merge results are appended below as they land.)

## Findings

**Blockers:** none.

**Should-fix:** none.

**Nits**

1. *Fixed inline* (`7b10e5ed`). The module docstring of
   `scripts/propose_bindings.py` said "a set no larger than an open one is
   `already_there`". The code refuses a set **contained in** an open one, so a
   same-size, different set is a new proposal. The docstring now says that.
   The refusal list in that docstring and `docs/ANNOTATION_SURFACE.md` already
   said it correctly. The lesson's "One no larger is `already_there`" carries
   the same imprecision; a correction blockquote is added there.
2. Deliverable 1 asked the work list to name, per surface, "the edges of the
   study that wait on it". Neither the lesson nor the BIND list carries that
   column. The lesson gives part and mesh, with "no surface lacks a mesh"
   stated and the no-mesh mates named. The edges are derivable in one read of
   `frames.json` (`coverage.rows[].bind.via` and the study's edges), and the
   DoD does not ask for them. Recorded, not filed: it is a missing column in
   a one-shot list whose consumer, the proposal pass, is done.
3. The author rebuilt four main-checkout projections from the handoff branch
   at `4d8fb40e`: `feature-identity/bindings.json`, the served
   `viewer/feature-identity/log.json`, `fits.json` and `frames.json`. This
   was necessary, since the annotator reads proposals from the served log and
   Jeff's list depends on it. Until the batch merge moves trunk, though, those
   stamps name a commit `master` does not contain, so a trunk rebuild in the
   main checkout will refuse to overwrite them (exit 3) rather than guess.
   That is the gate working; noted so the refusal is not a surprise.

## Note for the next reviewer

A handoff that writes several proposals for one feature relies on the
*form's* tick to ratify them all. A *pick* at the same end rejects the
others. When a lesson says "ticking X ratifies both", check which gesture the
BIND list tells Jeff to use.
