# Scope — the feature solver under "Blade pitch at the end stops"

Written 2026-12-01 by the strategy session, after Jeff found that the solver he
was told about on 2026-10-16 had never been built. **This file is the scope of
record.** A handoff may change a row's Status. Only Jeff, through a strategy
session, changes what is In or Out. Every review page of this effort reprints
the ledger below with its Status column as measured that day, so nothing leaves
scope without him seeing it.

## What is being built

A deterministic solver. Its inputs are the model (parts, features, dimensions,
fits), the drawings' callouts, the bound CAD surfaces, and linkage's published
sweep. Nothing in the chain from a callout to a degree of blade pitch is
attached by hand.

1. **Every feature has a frame**, read from its bound faces: where it is, which
   way it points, and how big it is (a plane's footprint, a bore's axial
   length), in the assembly frame.
2. **Every feature deviates only in its own freedoms**, in its own frame: a
   plane in 3 (one translation along its normal, two tilts), a cylinder's axis
   in 4 (two translations across it, two tilts), a sphere's centre in 3.
3. **A callout or a fit is a zone on those freedoms.** A tilt is bounded by the
   tolerance over the footprint or the length, so a small face tilts further
   than a large one under the same callout.
4. **A feature's deviation is carried to every joint it locates** by rigid-body
   arithmetic: a translation moves the joint, a tilt moves it by the lever arm
   between the feature and the joint, and turns the joint's axis.
5. **linkage's sweep turns a joint's movement into blade pitch.** Its sweep
   already publishes the sensitivity of pitch to every joint centre and joint
   axis (60 parameters).
6. **Worst case and RSS are closed form** over each zone. No azimuth is swept
   and no corner is enumerated.

What exists today (the "first cut", 2026-10-16) is step 5 and a stand-in for the
rest: each tolerance is attached by hand to one solver parameter, as a band on
one base-frame coordinate (22 rows of the v2 study), a ball at a joint centre
(18) or a disk (1). It has no tilt and no lever arm, and reads no bound face.
The first cut keeps printing beside the new solver until Jeff retires it.

## The ledger

Status words: `not started`, `staged`, `built`, `on the page` (Jeff can see it
at 127.0.0.1:8000), `checked` (a hand case or a re-solve agrees).

| # | In scope | Status 2026-12-04 | Night |
|---|---|---|---|
| S1 | A frame for every bound feature: origin, direction, footprint or axial length, per occurrence in the assembly | built: 159 frame records for 138 features, 78 bound; every bound bore has a length and every bound plane a footprint or a rectangle; since 12-09 a ring with cut-outs is round at its smallest reach (9 faces); the plate's tangential lug seat (rounded corners) and the pitch arm's datum A have no footprint | 1 |
| S2 | A feature with no binding takes its frame from its mate where the fit makes them coaxial or coincident, and says so | built: 15 of the study's 67 ends framed from their mate, each naming the fit | 1 |
| S3 | Freedoms by feature class: plane 3, cylinder axis 4, sphere centre 3, hole pattern (axis, two translations, clocking) | built: plane 3, axis 4, sphere 3, hole pattern 3 (two shifts, clocking) | 1 |
| S4 | Callout to zone: a ± dimension between two faces, position of an axis, perpendicularity, parallelism, flatness, a general profile note | built: every callout in the study read; one ± measures another feature than its edge spans (`class_mismatch`) | 1 |
| S5 | Fit to zone: seat, pin in bore (clearance over engagement length), press fit, spherical, fastener pattern clocking, the plate's slide in its two rings (tipping) | built: a press fit holds every freedom; a shaft held at two places is the line through its supports; the 4 ball joints are held (zero play, ruling 5); the slide waits on its second ring groove (proposal 0181, `no_ring_span`) | 1 |
| S6 | A compound joint (seat, pilot, clocking fasteners) gives each fit the freedoms it holds | built: a part held by several resolves; 4 rows stopped on it on 12-04: 2 far lug walls unbound (`unframed_support`), 1 race clamped by two faces (`faces_disagree`, derives since 12-09: a clamp with one floating face), 1 boss bound on another blade's mesh (`other_occurrence`) | 1 |
| S7 | A feature's deviation reaches every joint on its body through lever arms; a link resolves to its length | checked: the lug's row redone by hand on the merged tree (12-04), 0.157368 / 0.154195, the code's to every digit; the clocking holes turn the arm one degree of pitch per degree | 1 |
| S8 | The study is composed from S1 to S7 and the sweep; no row is attached by hand | built (12-04): all 54 rows of the v2 study read off the feature layer through the one fold: 18 terms, 20 held, 16 not derived at -7 (since 12-04 the 9 rows Jeff ruled zero are held, `ruled_zero`, and no total moved); +72 ±0.686 and -7 ±2.121 worst case; not on 8000 until the trunk merge | 2 |
| S9 | Each stop is a contact between two faces: axial position plus tilt over the contact's radius | checked: both stops are contacts; the six stack rows on v2's faces equal the first cut; the two piston-body rows derive on v2's own chain since 12-09, tilt-led (0.2491 / 0.1804 and 0.1246 / 0.0902, first cut 0.1728 / 0.1249 and 0.0864 / 0.0624: the top face is narrower than the ring it tilts); the -7 general profile row redone by hand (12-04), 0.5 x 1.7279 = 0.8639 | 2 |
| S10 | The hub's chain from the blade bores to the tangential link mount (a declared gap until 2026-12-09) | built, in part: since 2026-12-09 its edges are rows of the composed study, both bearings and the countersunk bushing cited off their sheets (MS27642-52 on Jeff's ruling, 212475-003-B, 214936-002-A); the boss across the axis stays a named gap (212966-006 ties it to no datum); the four axial rows and the bores' places derive nothing yet, because the blade hinge's base side hangs from the boss and not from its two supports (filed for strategy) | 2 |
| S11 | Every fit and callout the study needs is cited or is a named gap | built, in part: every fit in the study has both diameters cited (no `no_diameter` left); the rulings are entered; the 3 shank straightness rates are cited per inch and read over the span (12-09), 1 of them waiting on the blade root's holes on blade 1; the 9 ruled zeros are held (12-04) | 1 to 3 |
| S12 | Every surface the study needs is bound, proposed for Jeff, or framed from its mate | built, in part: of 67 ends 50 bound (3 on a standing agent proposal), 15 mate, 2 none (the screw has no mesh; the sealed bushing's bore has no proposal); 14 surfaces on Jeff's lists; the 4 far lug walls and the sealed bushing's bore not proposed | 1 to 3 |
| S13 | Checked two ways: hand cases for each zone, and linkage re-solving a moved geometry against the linear answer | checked: two hand cases agree to every digit on the merged tree (12-04); linkage re-solved five composed rows within 0.36% (12-04); no composed row past first order | 1 to 2 |
| S14 | On the page: a row opens to its translation and tilt parts and says where its direction came from; one sheet Jeff can send | built (12-04): the header prints both totals and both checks, reading incomplete; a row opens to shift, tilt, first cut, direction and lever arm; on 8000 after the trunk merge; the sheet not started | 2 to 3 |
| S15 | Pulled in from O7 by Jeff, 2026-12-09: each binding and suggestion opens on its own view, and Next steps through them. His words: "the agent would provide a view setting (... to control camera position/orientation/zoom) along with the binding suggestion. In the binding context menu there would be a few settings, to enable/disable 'snap to suggested view', and another one that controls the view filter (show only the active part, show other parts as transparent, wireframe, etc). Then I could basically use the existing 'next' button to step through all the suggestions with a curated view for each. Also controls to save/update the curated view"; and "please add smooth animations when switching between camera presets" | built (handoff `a_suggestion_opens_on_its_own_view`, 12-10): a view derived from the faces for every feature, Save view and Suggested view, an agent's view with its proposal, Snap and Other parts in Display, every app camera move eased, Next walking the Unchecked or Bound run with "n of m"; a BIND list's pictures taken from the same views | 3 |

## Out of scope, by name (each is Jeff's to pull in)

| # | Out | Why | What the study does instead |
|---|---|---|---|
| O1 | A datum feature's own form error moving the frame every other callout hangs from (beyond the seat, pilot, clocking order of S6) | the hard part of datum reference frames; named as deferred on 10-16 | a gap row naming the callout |
| O2 | MMC and LMC bonus tolerance | zone size depends on actual size | the zone at the stated size; the modifier is printed on the row |
| O3 | Profile of a surface that is not a plane, cylinder or sphere | no study surface needs it today | a gap row |
| O4 | Temperature | needs per-body expansion in linkage | named as excluded on the verdict |
| O5 | Deflection under the gas spring's load (the travel limit) | needs a load case and a source for stiffness | named as excluded on the verdict |
| O6 | Monte Carlo and as-built distributions | follows the linear model | worst case and RSS |
| O7 | Any new page, map or binding feature that S12 and S14 do not need | the effort that displaced the solver | not staged |

## Decisions the first night takes without Jeff (each reversible, each printed on the review page)

- Zones are closed forms, each pinned against a brute-force check in its test.
- Flatness on a seat enters as a normal translation of half its value; it does
  not tilt.
- A fit whose two diameters are not both cited is a gap, never an estimate.
- A proposal is the only thing an agent writes into the binding log's folder.
  Accepting or rejecting one is Jeff's click.

## The nights

| Night | Lanes that run side by side | Ends on |
|---|---|---|
| 1 (12-01) | freedoms and zones → fit and callout rules → propagation; frames → proposals; binding form fixes; fit diameters cited; linkage re-solve verb | `REVIEW_20261202_one_joint_by_hand.md`: the plate's link lug worked by hand and by the code, the ledger, the surfaces left to bind |
| 2 | the study composed from the feature layer, beside the first cut; stops as contacts; the hub chain; callouts read as kinds; the re-solve check | the first end-stop numbers from the solver, row by row against the first cut |
| 3 | the row on the page and the sheet; what night 2's review turned up; the last citations and bindings | the study Jeff can send |
