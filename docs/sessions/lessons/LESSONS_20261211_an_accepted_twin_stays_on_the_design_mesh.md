# LESSONS 2026-12-11 — an_accepted_twin_stays_on_the_design_mesh

## What `_answers` guards, and how the change keeps it

The handoff called it `_answers`; the code is
`feature_identity._answered_proposals` (added in `51b9a194`, the proposal lane).
Its ratification check refuses a `ratifies` that does not bind the proposed
faces, because "an accept that names a proposal and binds something else
would record a human agreeing to a face nobody proposed". That is the
guard. It is about the **surface agreed to**, not the mesh. A fingerprint
twin (same area, same centroid in the part's frame, within the
`revalidate` tolerances) is the same surface. So binding the twin does not
weaken the guard, provided the twin is proven rather than assumed.

How it is kept:

- The accept names each pair it went through: `twins`, an object of
  proposed face token -> bound face token (`GeometryKey.token`). I used an
  object, not a list of `{proposed, bound}` records, so there is no new
  side-name vocabulary to generate into `apps/viewer/vocab.gen.js`, which
  was fenced off for this handoff.
- `_twinned` takes a paired face out of the proposed set only when the pair
  names a face the proposal actually proposes **and** `face_matches(bound
  face, proposed face)`. Without `twins`, the old exact rule applies
  unchanged. The tests show the check still refuses a bare accept, a pair
  that does not fingerprint, and a pair naming a face nobody proposed.
- The event checks itself: `twins` is allowed only on a v1 accept. Each
  bound side must be one of the event's own faces, each proposed side must
  be on another mesh, and no face may be paired twice.

## Decisions not in the handoff

- **"Bound mesh" means the mesh of the feature's human bindings**
  (`editHome`). It is null when there are none or they span two meshes. The
  set stays on the drawn mesh only when that is the home mesh. A feature
  that stands only on an agent's proposal on blade 1's mesh still has the
  tick write blade 1's faces, which is the handoff's "behaviour unchanged".
- **0010/0013 read as agreeing (accepted), not `rejected`.** Once the set
  stays on the design mesh, their face (140) is inside it. A `rejected`
  would be false, and it would also bar face 140 from ever being proposed
  for that feature again. No new code was needed for this: the tick already
  answers every open proposal its set holds, one event each. The twin-aware
  `AA.editAnswers` also answers old drawn-mesh proposals when the set goes
  to the other mesh (they are held through the reversed pair).
- **The handoff's DoD names the wrong feature.** It asked that "accepting
  0196 leaves `pitch_link_lower_race_bore` on `b221f534`". 0196 is
  `pitch_link_upper_sphere_centre` (v1 model, part `pitch_link`).
  `pitch_link_lower_race_bore` is the v2 model's feature on `afcc3c14`, and
  its open proposal 0197 does not twin. I measured the feature 0196 actually
  names, and 0195's sibling as well.

## DoD measurement (scratch copy of the live log, read-only on Jeff's)

Before (fold of `data/inbox/feature-identity/`, copied to the session
scratchpad):

    pitch_link_upper_sphere_centre  bound  one  faces [b221f534:140]
      open proposals: 10 [b221f534:140], 13 [b221f534:140], 196 [99d065c9:62, 99d065c9:63]

After the page's own planner (`AA.twinPlan` + `AA.planEditCommit`, driven in
node) accepts 0196 on its twins 140/141:

    wrote 9001 ratifies 0010, 9002 ratifies 0013, 9003 ratifies 0196 with twins {99d065c9:62 -> b221f534:140, 99d065c9:63 -> b221f534:141}
    pitch_link_upper_sphere_centre  bound  set  faces [b221f534:140, b221f534:141]
      open proposals: []   accepted: [2, 10, 13, 196]

0195 gives the same result: `pitch_link_lower_sphere_centre` is bound on
b221f534 104/105, with 1, 8, 12 and 195 accepted.

## Gotchas

- A heredoc whose body holds `'''` fails in the Bash tool (unexpected EOF).
  Write the edit script with the Write tool, as the memory note says.
- `apps/annotate/binding_state.js` is CRLF. `grep` calls it binary (its
  `·`), so use `grep -a`.
- The witness run took about 2.5 min per mutation because the default tier
  was running beside it. It reached and witnessed all three.
- Changing the lines of the tick broke three existing witness anchors:
  `annotate__a-tick-answering-several-proposals…70876882` and the two
  `browser__real-…` specs that anchored on `faces: editPlanFaces(e),`. Only
  `tests/test_mutation_witnesses.py` caught them. Before running the whole
  tier, grep `scripts/mutation_witnesses/` for every line you rewrote. I
  re-pointed all three. The annotate one is witnessed again. The two browser
  `[real]` ones cannot run from a worktree.
- Changing `tolerance_stack/feature_identity.py` makes `topologies.json` an
  input from another tree. So `tests/test_annotate_js_suite.py` is red in a
  worktree as well as the viewer's: its two `[real]` checks refuse the stale
  projection. That red is expected and is not a regression.

> **Correction (review, 2026-12-11):** "each proposed side must be on another
> mesh" overstates `_check_twins`. It refuses a proposed token that is one of
> the event's own faces (`tolerance_stack/feature_identity.py`, "a twin is on
> another mesh"); a proposed face on the same mesh with another face id passes
> the shape check and is left to `face_matches` in `_twinned`.
