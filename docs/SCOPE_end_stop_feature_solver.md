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

| # | In scope | Status 2026-12-10 | Night |
|---|---|---|---|
| S1 | A frame for every bound feature: origin, direction, footprint or axial length, per occurrence in the assembly | built: 158 frame records for 137 features, 86 bound; every bound bore has a length; a ring with cut-outs is round at its smallest reach (12-09); since 12-11 every bound plane has a footprint: a face that misses its corners is its rectangle at its smallest reach (the plate's tangential lug seat at 0.969 of its bounding rectangle, the pitch arm's datum A at 0.530; no other face moved) | 1 |
| S2 | A feature with no binding takes its frame from its mate where the fit makes them coaxial or coincident, and says so | built: 16 of the study's 84 ends framed from their mate, each naming the fit; none is left with no surface | 1 |
| S3 | Freedoms by feature class: plane 3, cylinder axis 4, sphere centre 3, hole pattern (axis, two translations, clocking) | built: plane 3, axis 4, sphere 3, hole pattern 3 (two shifts, clocking) | 1 |
| S4 | Callout to zone: a ± dimension between two faces, position of an axis, perpendicularity, parallelism, flatness, a general profile note | built: every callout in the study read; 12-11: the tangential lug's bore to its seat is a zone, its squareness as tilt over the seat's rectangle at its smallest reach, and the row stops in the propagation on the press fit that holds the bushing (`unresolved_loop`, filed); the seat's place along the bolt stays a named gap; 12-12: a face's ± and its orientation to the face it is measured from are one zone (`slab_and_orientation`), on no v2 face yet (the piston body's ∥ 0.05 A is carried by no edge, filed), and a profile Jeff ruled radial is a disk about its axis (`profile_radial`): the inboard race's two rows now stop on their frame | 1 |
| S5 | Fit to zone: seat, pin in bore (clearance over engagement length), press fit, spherical, fastener pattern clocking, the plate's slide in its two rings (tipping) | built: a press fit holds every freedom; a shaft held at two places is the line through its supports; the 4 ball joints are held (ruling 5); the slide has both ring grooves since Jeff's 0201 and stops on a rule (`contact_no_closed_form`: its tilt reaches the stop contact); 12-11: a face a pressed bushing's flange seats on is not one of the bushing's holding members, so the lug seat's tilt stops there (filed: the press alone, or the press and a seat); 12-12: a pattern held only in its clocking (the mount on the hub) is a gap naming its datum C, never a zero | 1 |
| S6 | A compound joint (seat, pilot, clocking fasteners) gives each fit the freedoms it holds | built: of the 4 rows that stopped on it on 12-04, the two lug bolts and the clamped race derive; the locating boss stops as `held_by_the_feature` and the root-side clocking clearance as `unresolved_loop` (both filed) | 1 |
| S7 | A feature's deviation reaches every joint on its body through lever arms; a link resolves to its length | checked: the lug's row redone by hand (12-04); the piston body's flange-to-top row redone by hand on the merged tree (12-10): 0.1 / 19.000 x 27.392 x 1.727892 = 0.249108, the code's to every digit | 1 |
| S8 | The study is composed from S1 to S7 and the sweep; no row is attached by hand | built: all 72 rows of the v2 study (54 plus the hub chain's 18) read off the feature layer through the one fold; -7: 30 terms, 22 held, 20 open, ±2.817 worst case; +72: 26, 26, 20, ±1.300; not on 8000 until the trunk merge | 2 |
| S9 | Each stop is a contact between two faces: axial position plus tilt over the contact's radius | checked: both stops are contacts; the six stack rows on v2's faces equal the first cut; the two piston-body rows derive on v2's chain, tilt-led (0.2491 / 0.1804 and 0.1246 / 0.0902), the first of them redone by hand (12-10) | 2 |
| S10 | The hub's chain from the blade bores to the tangential link mount (a declared gap until 2026-12-09) | built, in part: since the late 12-11 handoff `the_blade_root_is_a_line_through_its_two_bearings` the blade's hinge is the line through its two bearings on both bodies, and each blade bore moves per datum (A along the hub's axis, B across it), so the hub's datum rows, the outboard bearing and the three fits with no pin all derive; 3 stay open: 2 profile callouts with no rule, and the boss's place across the axis, which neither 212966-006 nor 212966-007 A.1 gives (both read 12-11), now said on `hub_boss_to_tan_link_mount_fasteners` | 2 |
| S11 | Every fit and callout the study needs is cited or is a named gap | built, in part: every fit in the study has both diameters cited; the bearing sheets are in (MS27642-52 on Jeff's ruling, 212475-003-B, 214936-002-A), and the bearing band reads eccentricity as MIL-B-7949E 4.5.2 defines it (12-11, spec-library events 0018 and 0019); all 3 shank straightness rows have a zone, the clocking bolts' since 12-11 by pairing the two shanks in pieces (12.38 each), and since the late 12-11 handoff the bolts carry the clocking joint they make, so that row and the root-side clearance derive (each bolt bowing on its own) | 1 to 3 |
| S12 | Every surface the study needs is bound, proposed for Jeff, or framed from its mate | built: of the study's 84 ends 68 bound (Jeff's or a standing high proposal) and 16 from their mate, none without a surface; no study row waits on Jeff's tick; 0180 and 0193 still on his list, neither moves a row | 1 to 3 |
| S13 | Checked two ways: hand cases for each zone, and linkage re-solving a moved geometry against the linear answer | checked: hand cases agree to every digit on the merged tree (12-04, 12-10); linkage re-solved five composed rows within 0.36% (12-04), not re-run on tonight's rows; no composed row past first order | 1 to 2 |
| S14 | On the page: a row opens to its translation and tilt parts and says where its direction came from; one sheet Jeff can send | built: the header counts what the features leave open and who each row waits on (20 open: 2 a drawing, 18 being built); the one sheet prints on one letter page; neither is on 8000 until the trunk merge | 2 to 3 |
| S15 | Pulled in from O7 by Jeff, 2026-12-09: each binding and suggestion opens on its own view, and Next steps through them. His words: "the agent would provide a view setting (... to control camera position/orientation/zoom) along with the binding suggestion. In the binding context menu there would be a few settings, to enable/disable 'snap to suggested view', and another one that controls the view filter (show only the active part, show other parts as transparent, wireframe, etc). Then I could basically use the existing 'next' button to step through all the suggestions with a curated view for each. Also controls to save/update the curated view"; and "please add smooth animations when switching between camera presets" | built: every feature opens on a view (derived, saved or an agent's), Snap and Other parts in Display, eased camera moves, Next walking Unchecked or Bound with n of m; a feature whose faces are on blade 1's mesh opens with an empty set and a view that does not light it (filed); not on 8000 until the trunk merge | 3 |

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
