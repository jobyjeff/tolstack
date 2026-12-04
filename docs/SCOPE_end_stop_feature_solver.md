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

| # | In scope | Status 2026-12-02 | Night |
|---|---|---|---|
| S1 | A frame for every bound feature: origin, direction, footprint or axial length, per occurrence in the assembly | built: 133 frame records for 115 features; every bound one has a footprint or a length but the pitch arm's clocking holes (unreadable) | 1 |
| S2 | A feature with no binding takes its frame from its mate where the fit makes them coaxial or coincident, and says so | built: 9 of the study's 63 ends framed from their mate, each naming the fit | 1 |
| S3 | Freedoms by feature class: plane 3, cylinder axis 4, sphere centre 3, hole pattern (axis, two translations, clocking) | built: plane 3, axis 4, sphere 3, hole pattern 3 (two shifts, clocking) | 1 |
| S4 | Callout to zone: a ± dimension between two faces, position of an axis, perpendicularity, parallelism, flatness, a general profile note | built: all six read; a position with no Ø (a centre plane) has no rule | 1 |
| S5 | Fit to zone: seat, pin in bore (clearance over engagement length), press fit, spherical, fastener pattern clocking, the plate's slide in its two rings (tipping) | built: the rules exist; a press fit holds every freedom (Jeff, 12-02), and a pin framed from its bore takes the bore's length; a shaft held at two places is the line through its two supports (12-02), the slide over its rings' middles and a fit between two bodies the joint itself; the slide has no diameters and the ball joints no play | 1 |
| S6 | A compound joint (seat, pilot, clocking fasteners) gives each fit the freedoms it holds | built: shapes keyed on counts, and a part held by several: press, a race clamped by two faces and its bolt, seated on one part and located on another; a shaft the pin of two pilots on two parts is held at two supports, and its 2 rows stop until the far lug walls are bound (`unframed_support`) | 1 |
| S7 | A feature's deviation reaches every joint on its body through lever arms; a link resolves to its length | checked: 22 of 50 edges derived on Jeff's log (8 first order, 1 past it, 7 held, 6 locate no joint); the lug is one support of its bolt, its shift alone, 0.1574 / 0.1542, re-solved within 0.17%; the clocking holes turn the arm, one degree of pitch per degree; past first order is 0.3 mm of joint travel | 1 |
| S8 | The study is composed from S1 to S7 and the sweep; no row is attached by hand | built (12-04): every one of the v2 study's 54 edges read off the feature layer through the one fold, beside the first cut; +72 ±0.686 and -7 ±2.121 worst case with 25 rows not derived (the first cut's ±0.312 and ±0.432 for them) and the hub chain a declared gap | 2 |
| S9 | Each stop is a contact between two faces: axial position plus tilt over the contact's radius | checked: both stops read off the study (feather: the mount's face on the lower head's; -7: the cover's shoulder on the upper head's step); a face's shift closes the ring, its tilt the overlap's outer rim, after the slide re-poses the plate; the six stack rows on v2's faces equal the first cut (every face is at least as wide as its ring, so the shift governs); the two v1 piston-body rows are `unreached` (v1 never attaches the body to the plate); re-solved within 0.17% / 0.05% | 2 |
| S10 | The hub's chain from the blade bores to the tangential link mount (today a declared gap) | not started | 2 |
| S11 | Every fit and callout the study needs is cited or is a named gap | built, in part: 13 of 16 fits have both diameters cited, 3 have one; the study still values 6 of 41 rows; 7 rulings wait | 1 to 3 |
| S12 | Every surface the study needs is bound, proposed for Jeff, or framed from its mate | built, in part: 20 bound, 9 mate, 34 none of 63 ends; 30 hold a proposal; 3 bound ends look wrong | 1 to 3 |
| S13 | Checked two ways: hand cases for each zone, and linkage re-solving a moved geometry against the linear answer | checked: three hand cases pinned; linkage's re-solve agrees within 0.74% on two rows inside first order; on the composed study no row is past first order, and five of its largest re-solve within 0.36% (12-04) | 1 to 2 |
| S14 | On the page: a row opens to its translation and tilt parts and says where its direction came from; one sheet Jeff can send | built (12-04): the header prints both totals and both checks; a row opens to its shift, tilt, first cut, direction and lever arm; on the page after Jeff's merge; the sheet not started | 2 to 3 |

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
