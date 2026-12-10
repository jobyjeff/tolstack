# LESSONS 2026-12-09 — the_same_faces_on_another_mesh_are_not_a_correction

Jeff was asked to tick 0192, and the form could not show him anything to
tick. 0192 names the same four boss surfaces he bound in 0162, on blade 1's
own mesh instead of the design blade's. Now a high proposal like that stands
without a tick, and the feature stays **checked**. Three features stand this
way on his log today: 0191, 0192 and 0209. The study row the handoff named,
`blade_root_boss_in_pitch_arm_bore`, is no longer `other_occurrence`. It now
stops one step further on, at a propagation limit this handoff was not allowed
to touch.

## The rule and its tolerance

`feature_identity.restating_proposal`, paired with `VA.restatingProposal` in
`apps/viewer/identity_fold.js`. A proposal restates a human binding when all
of these hold:

- the feature has a human binding and no disagreement;
- the proposal is open, at a standing confidence (`high`), and was written
  after every binding it repeats;
- the proposal's faces are all on one mesh, and that mesh is not the one the
  binding's faces are on;
- the two sets are the same size, and each proposed face pairs with its own
  bound face by `face_matches`: area within `FACE_AREA_TOLERANCE` and every
  centroid coordinate within `FACE_CENTROID_TOLERANCE`, both 1e-3, in the
  part's own frame.

A restating proposal goes first in `bindings`, and his binding stays beside
it. That is on purpose: `build_feature_sensitivities.direction_from` still
finds a person behind the fit, so the row's direction reads `jeff`. The
record's `faces` and `outcome` come from the proposal alone, and `restating`
names it. `standing` stays `None`, so `checkOf` says `checked` with no change
to the viewer.

**Where 1e-3 comes from:** it is the identity tolerance `revalidate` already
uses, and I checked it against every open proposal on a feature Jeff bound
(script output, not a guess):

| pairs | largest difference |
|---|---|
| faces that are one surface (0191, 0192, 0209: 18 face pairs) | 0, to the log's six decimals |
| faces that are one surface (0196 face 62 vs his 140) | 4e-6 on a centroid coordinate |
| the nearest pair that is not one surface (0180 face 769 vs his 1571) | 2.72 mm on a centroid coordinate |

So 1e-3 sits about 250 times above the largest match and about 2700 times
below the nearest miss.

> **Correction, 2026-12-10 (review).** 0180 face 769 against his 1571 is
> not the nearest miss. By the rule's own measure, the largest centroid
> coordinate difference, the nearest is face 768 against his 1570, at
> 1.896 mm. Face 769 against 1569 is 1.956 mm. On centroid alone the margin
> is about 1900 times, not 2700. The rule needs area and centroid together.
> On that measure every other face is at least 28 off, in mm² or mm, from
> each face he bound (nearest: 0181 face 53). This was re-derived from the
> review's scratch `bindings.json`, over every open proposal on a feature
> with a human binding, and 25 faces match at 0. The conclusion stands.

**Partial matches stay corrections.** That covers a face more, a face fewer,
one face off by more than the tolerance (pinned in
`tests/test_same_faces_on_another_mesh.py` and the annotate tier), a
`medium` proposal, a proposal written before his binding, and a proposal on
the same mesh.

## Deliverable 2: every open proposal on a feature Jeff bound

The live log runs through 0210. Links use the page Jeff uses (port 8000).

**Stands now: the same surfaces on blade 1's own mesh.**

| proposal | feature | his binding | evidence |
|---|---|---|---|
| 0191 | `hub_blade1_root_bearing_bore` | 0081, design blade 4033/4034 | 2 faces (4156/4157), area and centroid identical to six decimals |
| 0192 | `blade_root_pitch_arm_locating_boss` | 0162, design blade 1060/1061/6439/6440 | 4 faces (1060/1061/8742/8743), identical |
| 0209 | `blade_root_pitch_arm_clocking_holes` | 0161, twelve faces on the design blade | 12 faces, identical |

The strategy session expected 0191, 0192 and 0195 to 0198 to be this kind.
0191 and 0192 are, and so is 0209. **0195 to 0198 are not** (next table).

**Still his tick: different surfaces.** The "form" column says whether the
correction can be seen in the feature's form today.

| proposal | conf. | feature | what differs | form | link |
|---|---|---|---|---|---|
| 0180 | medium | `tan_link_mount_bore` | r 6.145 bore instead of his four r 2.415 faces (adds 2, takes out 4) | yes | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_pitch_linkage&node=tan_link_mount_bore&pane=1) |
| 0181 | high | `gas_spring_mount_bushing_bore` | adds face 53 to his 109/610/628 (his 0201 came later) | yes | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_pitch_linkage&node=gas_spring_mount_bushing_bore&pane=1) |
| 0193 | medium | `blade_root_pitch_arm_clocking_holes` | 4 of the 12 faces (takes out 8) | yes, now that the form opens on blade 1's mesh | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_pitch_arm_clocking_holes&pane=1) |
| 0051–0054 | high | `pitch_plate_spindle_bore_axis` | face 439 instead of his 487 (old edge-end proposals) | yes | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_pitch_linkage&node=pitch_plate_spindle_bore_axis&pane=1) |
| 0190 | medium | `blade_root_inboard_bearing_race` | different surfaces on blade 1's mesh, where his 0210 is on the design blade | **no** | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=blade_root_inboard_bearing_race&pane=1) |
| 0195 | high | `pitch_link_lower_sphere_centre` | adds the ball's other half: face 26 = his 104 exactly, face 27 is 5.47 mm away | **no** | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_pitch_linkage&node=pitch_link_lower_sphere_centre&pane=1) |
| 0196 | high | `pitch_link_upper_sphere_centre` | the same, plate end (62 = his 140, 63 is 5.48 mm away) | **no** | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_pitch_linkage&node=pitch_link_upper_sphere_centre&pane=1) |
| 0197 | high | `pitch_link_lower_race_bore` | a different link part (546293-002), 2 faces against his 4; the nearest of his differs by 46.5 mm² and 4.55 mm | **no** | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_lower_race_bore&pane=1) |
| 0198 | high | `pitch_link_upper_race_bore` | the same, plate end | **no** | [open](http://127.0.0.1:8000/tolstack/viewer/topology.html?topology=vpa_end_stop_v2&node=pitch_link_upper_race_bore&pane=1) |

The five marked **no** are on another mesh than his binding, and the form
lists only proposals on the mesh it is open on. They are filed as
`ISSUE_20261209_a_correction_on_another_mesh_of_the_part_never_reaches_the_form.md`.

**Not corrections: already his set, on the same mesh.** These are old open
proposals naming exactly the face he bound: 0008, 0012 (face 104), 0010,
0013 (140), 0021, 0025 (64), 0023, 0026 (0), 0034 (1080) and 0058–0061 (487).
The BIND list's definition already leaves them out. A tick on those features
closes them, as before (`AA.tickAnswers` still answers a proposal equal to
the set).

## The study row (DoD 1)

Two roots were rebuilt, and nothing was rebuilt or served on 8000.
`before` is the dependency's `data/scratch/last1209/final/` (tree `10b7babd`,
log through 0209). `after` is `data/scratch/same1209/after/`, built from this
branch @ `9f1711b6` by `data/scratch/same1209/tools/build.sh` over a copy of
the live log through 0210. No event of Jeff's was added. Study
`vpa_end_stop_v2_blade_pitch_at_the_stops`, composed rows:

| row | before −7 / +72 | after −7 | after +72 |
|---|---|---|---|
| `blade_root_boss_in_pitch_arm_bore` | gap `other_occurrence`, 0 | gap `held_by_the_feature`, 0 | gap `held_by_the_feature`, 0 |
| `blade_root_clocking_fastener_clearance` | gap `other_occurrence`, 0 | gap `unresolved_loop`, 0 | gap `unresolved_loop`, 0 |

No other row moved at either stop; I diffed all 54 rows. The gap count stays
11, because each row went from one gap reason to another.

- **The boss** is now framed at blade 1's declared occurrence. The
  propagation then stops on it: the boss is the pilot that holds the blade
  root, and the blade root is its body's root part. Filed as
  `ISSUE_20261209_the_locating_boss_framed_on_blade_1_stops_as_held_by_the_feature.md`
  (`body_propagation.py` was fenced out of this handoff).
- **The clocking row** reads `unresolved_loop`, as the dependency's simulated
  tick of 0209 predicted. The addendum is on
  `ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md`.
- 0191 moves no row of this study.

## The two suggestions Jeff found wrong (deliverable 4)

Both lines come from the **mating rank** (`AA.rankMatingFaces`, "coaxial with
pitch arm, Ø64.00 vs Ø64.03"). Both are real CAD faces, coaxial with the pitch
arm's bound bore:

- **r 32.0000 · 2 segments**: design blade faces 6666/6667 on solid 19 (blade
  1: 8969/8970, solid 31). 3.03 mm² each, about 0.03 mm long, at x 110.5,
  25 mm past the boss.
- **r 32.1920 · 4 segments**: 1016/1018 (solid 2) and 6407/6408 (solid 17).
  On blade 1 it is 1016/1018 and 8710/8711 (solid 29). 2.68 mm² each, about
  0.03 mm long, at x 110.4.

Neither is a subset of the bound faces. The form already leaves a suggestion
out when the set holds all of it (`put` in `editSuggestions`), so "a subset
is not offered" was true before this handoff. I left the ranking alone. One
candidate rule is "a cylinder shorter along its axis than the mesh's 0.1 mm
linear deflection is an edge band". I did not count it over every feature's
suggestions, so I did not adopt it:
`ISSUE_20261209_hair_thin_coaxial_bands_are_ranked_as_mating_faces.md`.
What did change is that each line now leads with its solid
(`solid 31 · round · r 32.0000 mm · 2 segments`), so the sliver reads apart
from the bound `solids 2, 29 · …`.

**Gotcha found while looking.** The boss's form at first showed no mating
suggestions at all. The arm now opens on blade 1's mesh, but
`rankMatesAt` ranked on the part's alias mesh (the design blade), and
`editSuggestions` drops rows from another mesh. The slivers had vanished by
accident, not by a rule. The armed end now ranks on the mesh it is armed on
(`armMates` passes `targets[0].mesh`).

## The form (deliverables 3 and 5): what changed and what I saw

The shots are in `shots/the_same_faces_on_another_mesh_are_not_a_correction/`.
They come from `tests/debug_walk_merged_page_20261114.mjs --root
data/scratch/same1209/after --port 8873`. The page shows a "data is older than
the latest code" banner because I committed docs after the build.

- `02`, `03`: the boss opens **checked**, on blade 1's mesh, with its four
  faces as one line, `solids 2, 29 · round · r 32.0000 mm · 4 segments`.
  There is no pending correction, and the tick is drawn quiet
  (`data-form-idle`, titled "nothing changed: close"). `02` was taken before
  the solid moved to the front of the line, and the clipped "so…" in it is
  why it moved.
- `04`: hovering the set line lights the four boss faces alone (yellow band).
- `05`, `06`, `07`: a real correction, 0180 on the tangential link mount bore,
  reads "suggested · medium · adds 2 · takes out 4". Hovering it washes the
  r 6.145 bore yellow and his four r 2.415 faces grey (`06`, framed close).
  Taking it makes the set `solid 0 · round · r 6.1450 mm · 2 segments` and
  turns the tick active (`07`). I cancelled, and the scratch log still had
  211 events.
- `08_*`: the clocking holes open checked on blade 1's mesh, and 0193 reads
  "takes out 8". Before the fix below, the tick there was **active** on his
  unchanged set.

**Decisions not in the handoff:**

1. **An unchanged set on a feature he bound accepts no correction it merely
   holds** (`AA.tickAnswers`). Before, a tick on the twelve clocking holes
   unchanged would have ratified 0193, a proposal to take eight of them out,
   because the set contained its four. A proposal naming exactly the set is
   still answered. A changed set answers by containment, as before.
2. **Taking a correction replaces the set.** Taking any other suggestion
   still adds to it. A correction is any proposal on a feature with a human
   binding.
3. **The arm opens a feature on the mesh its faces are on**, when that is
   another installed mesh of its part. Before, every feature held on blade
   1's mesh opened on the design blade with an **empty set**. That included
   two that already stood on high proposals
   (`blade_root_outboard_bearing_seat`, `blade_root_pitch_arm_shoulder`), and
   a tick there would have let them go.
4. **Unbind and an emptied set over a restated feature** let his binding go
   and turn the agent's proposal down, both in one press.
5. **The drop colour is a neutral grey** (`DROP_COLOR` 0x9aa3ad in
   `scene.js`). Every hue is already taken by a claim, and red, amber and
   green mean state.
6. **The meshes carry no solid names**, only `solid_id` in `manifest.json`,
   so a solid is named by its number.

**Sites:**

- The rule reaches both folds, so the tree's checked mark, the form, the
  fitter, the frames and the sensitivities all follow it.
- The arm, the tick, the unbind and the suggestion lines are all in
  `apps/annotate/app.js` and `binding_state.js`.
- **Not reached:** `scripts/propose_bindings.py` refuses a proposal naming
  exactly a feature's faces. A restatement names other (sha, face) keys, so
  it is still accepted, and that is right.
- **BIND lists** are written by hand, and no script filters them. The
  morning-list definition in `docs/ANNOTATION_SURFACE.md` and the docstring
  of `propose_bindings.py` now leave restating proposals out of "suggested
  corrections". `FeatureBindings.restating` names the restating proposal for
  the next agent who writes a BIND list.

## Jeff's live log

`C:\workspace\tolstack\data\inbox\feature-identity\` has 211 files. Their
sha256-of-sha256s was
`77156d9c8da8a7b510d856b5cac9e69def2e6498abebb48e2e2eea27fe9739ea` at
2026-12-10T00:33Z, before any build, and the same at the end of the walk.

## Gotchas

- **The Bash tool turns `\\n` into `\n` before a quoted heredoc sees it.** A
  Python edit script written inline wrote a literal newline into a JS string
  in `app.js`. Write edit scripts with the Write tool (the memory note was
  right).
- **GNU sed `-i` under Git Bash rewrote a CRLF file as LF.** Git normalises
  the line endings, so the diff stayed clean, but check `git diff --stat`
  after any sed edit.
- **The main checkout's `data/projections` were older than integration**
  (16 study gaps where the dependency's tip gives 11). A "before" read
  there would have credited this change with four rows it did not move. Use
  the dependency's own root instead.

## Test record

- **Default tier**, worktree: `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
  Result: 3 failed, 3145 passed, 23 skipped, 4 deselected in 498 s, which is
  inside budget and on the ledger. The three failures:
  - `test_viewer_js_suite` and `test_annotate_js_suite` are the worktree
    `[real]` skip class (see CLAUDE.md).
  - `test_mutation_witnesses::test_every_anchor_resolves_to_exactly_one_place`
    was mine. My `} else if (line)` rotted the anchor of
    `browser__real-hovering-the-suggestion-lights-its-faces-in-the-sce__58573bdd`.
    I re-pointed it, and the file then passed (49 passed).
- **Viewer fast tier**: `node apps/viewer/run_tests.cjs --repo data/scratch/same1209/after`
  (a root built from this branch, with this tree's `docs/` copied in).
  Result: 628/628, `[real]` included.
- **Annotate fast tier**: `node apps/annotate/run_tests.cjs`.
  Result: 335/335. **2 `[real]` checks skipped** (`planStudyTrace over the
  real projection`, `face suggestions over the live pitch-link joint`). They
  read the main checkout's `topologies.json`, which is built from trunk, and
  this runner takes no `--repo`. They are the review's to run after the merge.
- **Browser**: `node scripts/run_viewer_browser_tests.mjs --repo data/scratch/same1209/after --only "the annotate pane's browser check"`.
  Result: 1/1, with 79/79 sub-checks.
- **Witness**: `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack --only <the two new guards>`.
  Result: 6/6 witnessed in 4m04s.

## Re-run 2026-12-10: review round 1 (REQUEST CHANGES, two blockers)

I merged `review/the_same_faces_on_another_mesh_are_not_a_correction`, which brings the reviewer's harness fix, the lesson blockquote and integration @ `c67d305d`.

**Blocker 1. The arm's "pick on the held mesh" branch is reverted.** The page draws the mesh a part names, and the arm has to stay on it. When the pitch link's end was armed on blade 1's instrumented mesh, that mesh is drawn once and nowhere near the posed occurrence, so the framing check went red. Decision 3 of the first run ("the arm opens a feature on the mesh its faces are on") is withdrawn, along with the matching `rankMatesAt` change. The cost: a feature that stands only on an agent's proposal on blade 1's mesh (`blade_root_outboard_bearing_seat`, `blade_root_pitch_arm_shoulder`) opens on the design blade with an empty set again, as it did before this handoff. That is filed as `ISSUE_20261210_a_feature_standing_on_blade_1s_mesh_opens_an_empty_form.md`.

**Blocker 2. A restated feature is drawn on his faces.** `VA.drawnFaces(r)` returns `faces`, plus the human binding's faces when the feature restates. Four readers now use it:

- the end view, so marks and the hub's hover light the design blade's bore again;
- the model's shared-face check;
- the form's held set (`editRecord`);
- the console drop-face.

`planEditCommit` treats the set as unchanged when it equals either his set or the restatement's, so opening the boss form on the design blade and ticking writes nothing. The fit, the frames and the sensitivities still read `faces` alone. This is the reviewer's option (a), and it rests on the rule's premise that the two sets are one surface. The design blade's form now shows his four faces; the shots `02`–`04` from the first run show the reverted blade-1 form.

**Nits fixed:**

- `flip` counts and moves his binding, not the restatement.
- The docstring and the doc now say 1.9 mm.
- `face_matches` refuses a centroid that is not three long.

The witness spec swapped its tick anchor and gained a `drawnFaces` mutation.

**Tests (round 2):**

- **Default tier**, worktree: 2 failed (the worktree `[real]` class), 3161 passed, 23 skipped, in 618 s. That is over budget by 18 s; the measurement is on the ledger and appended to the deferred `ISSUE_20261022`.
- **Viewer fast tier**, `--repo data/scratch/same1209/after` (rebuilt from `760f6cd6`, all nine builders exit 0): 630/630.
- **Annotate fast tier**: 335/335. Its two `[real]` checks skip, because they read the main checkout's trunk projection.
- **Study rows** on that root: boss `held_by_the_feature` and clocking `unresolved_loop` at both stops, with 7 gaps, the same as the review's root.
- **Browser**, each with `--only`: `annotate rail holds still` 9/9, `the model drawn alone` 25/25, `a feature's form` 14/14, the annotate pane's check 1/1. Note that the runner honours only the first of several `--only` flags, so run them one at a time.
- **Witness**: my spec 5/5 (`--repo` main). The re-pointed `58573bdd` 1/1 (`--repo` the root, 6m22s).

## Re-run 2026-12-10: review round 2 (REQUEST CHANGES, one blocker)

I merged the review branch, which brings integration @ `0c6f1ec0`.

**The blocker:** the scene's bound marks (`AA.planBoundMarks`) mapped over `r.faces` alone, so 0191, 0192 and 0209 drew no mark on the design blade. It now maps over `VA.drawnFaces(r)`. The restated case is planted beside the existing bound-marks assertions: with the alias mesh open it marks his faces, and with the other mesh open it marks the restatement's. The witness mutation went into the bound-marks guard's own spec (`2ae7e150`) rather than `a42b6d23`, because a mutation has to redden its own spec's guard.

**The `.faces` sweep** (`git grep -n "\.faces\b" -- apps/annotate apps/viewer`). Of the readers that take a feature record:

- `setFitWords` reads `faces` for the fit words, which is the right set;
- `cmdDropFace` and `editRecord` both read `drawnFaces`;
- `identity_fold`'s own fold reads `faces`.

Every other hit is a plan, light, line or pattern structure, not a record.

**Tests (round 3):**

- **Root:** rebuilt from `ef7ba709`, all nine builders exit 0.
- **Viewer fast tier** (`--repo` the root): 633/633.
- **Annotate fast tier:** 335/335.
- **Browser**, each with `--only`: the annotate pane's check 1/1, `the model drawn alone` 25/25.
- **Witness** (`--only` bound marks and `a42b6d23`, `--repo` main): 7/7.
- **Default tier:** 2 failed (the worktree `[real]` class), 3175 passed, 23 skipped, in 628 s. That is over by 28 s; it is on the ledger and in `ISSUE_20261022`.
