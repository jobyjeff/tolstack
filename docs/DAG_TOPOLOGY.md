# Tolerance topology — the model, the rule, and the formats

The repo's **third archetype**, added 2026-08-31 by handoff
`dag_topology_format`. The first two archetypes ask *"what does this joint stack
up to"* (`SOP_TOLERANCE_STACK.md`) and *"what does this fit do over
temperature"* (`ARCHETYPE_thermal_fit.md`). This one asks a different shape of
question: **"where in this mechanism does position error come from, and which
path did you mean?"**

Design reference: the locked brief
`dispatch/docs/strategy/HANDOFF_20260831_tolstack_dag_strategy.md`, which
carries Jeff's own statement of the model. Implementation:
`tolerance_stack/topology.py`. Tests: `tests/test_topology.py`.

> **If you are here to add a feature, read "Not a solver" first.** It is the
> locked decision this whole archetype is fenced by, and it rules out the most
> natural-looking next step.

---

## The model

- **A node is an interface** — a mating surface where two parts meet, or a
  located feature on one part.
- **An edge is a dimension.** Either a **structural dimension** (on one part,
  between two of that part's own interfaces) or a **gap** (between interfaces
  that share no part — a distance across a clearance).
- **An edge may carry a transform**: a constant sensitivity saying what one unit
  of that edge's value is worth in the quantity being measured. The default is
  the identity.
- **A study is a human-lassoed chain** through one topology: a set of edge ids
  plus the two locations the sum runs between. Summing a study means ordering
  that selection, applying the transforms, and folding.

One topology per system; many studies over it. A study is a separate document
that references node and edge ids — nothing is copied.

### What a hard contact is *not*

Two clamped members touching face to face are **one node**, not two nodes with a
zero-length gap edge between them. The interface *is* the shared surface, and it
carries both parts' ids. A `gap` edge is for a real distance across a clearance
— `shank_out` (how far a bolt's full shank protrudes past the clamped stack) and
`end_stop_clearance` (piston end to the stop feature) are the two committed
examples, and they are the two cases worth comparing: one is derived and one is
toleranced.

---

## Not a solver

Parallel load paths in a mechanism are **statically redundant**. Which path
carries the load — which one *binds* — is a mechanics question that depends on
stiffness, preload, fit and assembly sequence.

> **This tool does not answer it, and must not learn to.** A study is a
> *human*-lassoed subset. The code orders the selection, applies the declared
> transforms, sums, and reports. It never chooses a branch.

Concretely, in `tolerance_stack/topology.py`:

- a selection that reaches a node with two unconsumed selected edges raises
  `BranchAmbiguity`, naming the node and both candidates. It does not pick the
  shorter path, the first-listed one, or the stiffer one.
- a selection that is not a single chain between the study's endpoints raises
  `BrokenChain`. It does not path-find the gap closed.
- a selection that closes a ring raises `CycleDetected` before the walk starts.
- `Topology.branch_nodes()` *reports* where the choices are. That is navigation,
  not resolution.

The DAG is topology, bookkeeping and navigation. If a future layer wants to
*propose* which path binds, it sits above this module and writes a study
document a human then owns.

### The fence moved: composing a cited sensitivity is not solving (2026-12-01)

Handoff `a_features_deviation_reaches_every_joint_on_its_body` (row S7 of
`docs/SCOPE_end_stop_feature_solver.md`) moves this fence, in writing.
tolstack **still never solves or differentiates a mechanism**. linkage does:
its sweep is the solved assembly at every point and the implicit-function
sensitivity of the measure to every joint centre, joint axis and link length,
and tolstack cites it. What tolstack now does on top of that citation is
**rigid-body arithmetic inside one body**: a feature's deviation moves the
joints located through it -- a translation by itself, a tilt by the lever arm to
the joint, an axis by turning it -- and those motions times the cited
sensitivities are the measure per unit of each of the feature's freedoms
(`tolerance_stack/body_propagation.py`, the section "A deviation reaches every
joint on its body" below). It chooses no load path: which fit holds which
freedom is the compound-joint reduction's, and a loop that reduction does not
resolve is a gap naming its interfaces, never a guess. **The one-fold rule
stands**: the module produces coefficients, one per zone, and never adds two
contributors together.

### The other half of the rule: it will not add unlike things

`summarize()` refuses to sum contributions whose transforms land in different
units (`UnitMismatch`). This is not pedantry about labels — it is the mechanised
form of a finding this repo already wrote down by hand. The end-stop workbook's
raw-millimetre total (`docs/tolerance_stacks/WORKSHEET_end_stop_graft.md`,
section 2f) sums vertical and tangential contributors in one column, and that
number is not physically meaningful. Converting every contributor into one
common output quantity before summing is the author's job; refusing to add
millimetres to degrees is the least the code can do about it.

---

## One `fold()`

A study's total goes through `tolerance_stack.stack.fold`, the same fold every
other archetype's totals go through — and, outside the exceptions ARCHITECTURE.md
declares in "Where computation may live", the only place element values are
combined (ARCHITECTURE.md, "Why one `fold()`"; this archetype adds no exception
of its own). The traversal produces exactly two things and both map onto
`Term`'s existing fields:

| the traversal produces | it becomes | why that is not a second combiner |
|---|---|---|
| direction | `Term.sign` | an edge crossed from its `from` to its `to` enters `+1`, against its orientation `-1` |
| transform | `Term.coefficient` | a positive per-term weight, exactly like the thermal archetype's `2`, `1 + ΔT·α` and `k` |

```claim
metric: one_fold_rule
exceptions: workbook_corner
```

**No sign is authored in any topology or study document.** They are read off the
graph. That is the one arithmetic thing this archetype makes *safer* than a
hand-written term list: a sign error now requires getting an edge's orientation
wrong, which a reader can check against the physical part, rather than getting a
`-1` wrong in a column of them.

`transform.ratio` must be `> 0`, for the same reason `Term.coefficient` must:
direction lives in the sign, and giving it a second home is how it gets to be
backwards in two places. An edge that "subtracts" is an edge oriented the other
way.

---

## The vocabularies

Each tuple in `tolerance_stack/topology.py` is **the definition**; the list below
is what an author reads, and `tests/test_topology.py` pairs them word for word,
in order. A word must reach both.

`kind` on a node is one of `mating_surface | datum_feature`.

- `mating_surface` — two parts meet here, and `parts` names both.
- `datum_feature` — a located feature on one part that nothing mates to: the end
  of a bolt's full cylindrical shank, a datum face, a gear pitch line. Without
  it a chain has nowhere to *end*, and "how far does the shank stick out" is
  inexpressible.

`kind` on an edge is one of `structural | gap`.

- `structural` — a dimension of one part. It names that `part`, and both its
  interfaces must list the part.
- `gap` — its two interfaces share no part. It names no part.

`kind` on a transform is one of `identity | ratio | linear_to_rotary`.

- `identity` — ratio `1.0`, units unchanged. The default.
- `ratio` — a constant scalar within one unit (a lever arm, a 2:1 wedge).
- `linear_to_rotary` — a constant sensitivity converting a length into an angle.
  Units must differ.

`kind` on a body is one of `body | link`.

- `body` — parts that move together: ground, the blade, the pitch plate. A part
  the mechanism does not place is a body of its own.
- `link` — a two-force member between two bodies, posed by its two joint
  centres: the pitch link, the tangential link.

`walk_order` on a topology is one of `nearest_fork | authored`.

Optional; absent reads as the first. It orders the DAG's walk ("Bodies on the
DAG"), never a fold.

- `nearest_fork` — a node's edges in document order, and the deferred edge
  whose fork is nearest walked next.
- `authored` — the document's `bodies[]` order, and each body's `parts` order
  inside it, is the order the page reads in.

`interface` on a gap edge is one of `planar | pin_in_bore | spherical | cylindrical_slide | thread | clearance | revolute | fastener_pattern | press_fit | transition_fit`.

Optional in v0 and refused on a structural edge. What each word draws is the
table in "Joint symbols" below; a joint that states none leaves its ends plain
dots and puts a "contact kind not stated" row on the gap list.

`interface` on a node two parts share is one of `pin_in_bore | spherical | cylindrical_slide | thread | revolute | fastener_pattern | press_fit | transition_fit`.

Since 2026-11-17 (handoff `a_joint_says_what_kind_it_is`). The two parts
touch at such a node, so the two words for free space between them are
refused: `clearance` is a gap edge, and `planar` — two flat faces across a
clearance — would be a second spelling of the seat a shared node already is
when it states nothing. A node of one part states no interface at all.
`tolerance_stack/model_view.py` gives the interface built from the node its
stated word as its kind, and `contact` when it states none.

`kind` on a form callout is one of `element | modifier`.

The rule is the SOP's ("A form callout", `docs/SOP_TOLERANCE_STACK.md`), stated
there once: an `element` is a structural edge of nominal 0 and plus or minus half
the callout's zone; a `modifier` sits on a size band it can only tighten.

Both node kinds and both edge kinds are **derivable** from the part membership,
and are therefore checked: a document whose label disagrees with its graph does
not load. The label is carried anyway rather than derived silently, because the
author writing down what they think an edge is turns a mis-assigned interface
into a message at load time instead of a wrong colour on a rail three handoffs
later.

`role` on a dimension is **optional**, and when present must be one of
`stack.py`'s `ELEMENT_ROLES` — the grip-stack vocabulary, shared and not forked.
A re-expressed stack element keeps its own word; a pitch link's length simply has
none, because which part a topology dimension belongs to is structural (read off
its edge's `part`) rather than a label.

## Bodies

Added 2026-10-26 (handoff `pitch_system_folds_into_the_pitch_linkage_model`).
A topology may say which of its parts move as one rigid body, which the
linkage solver's sweeps already name and the DAG had no way to know:

```json
"bodies": [
  { "id": "pitch_link", "name": "pitch link", "kind": "link",
    "parts": ["pitch_link", "spherical_bearing_pitch_link"] },
  { "id": "ring_gear", "name": "ring gear", "kind": "body",
    "parts": ["ring_gear"],
    "note": "One part on its own: the linkage mechanism does not place it, ..." }
]
```

- **All or nothing.** `bodies` is optional, and a document that declares one
  declares them all: every part with no parts of its own in exactly one body,
  an assembly in the one body all its parts are in or in none (below), every
  body's parts declared, ids unique. `tolerance_stack/topology.py`'s `Body` and the
  `Topology` constructor refuse anything else, naming the part.
- **Honest grouping only.** A body groups parts the mechanism moves together.
  A part whose motion is not recorded is a body of its own, named after the
  part, rather than placed in a guessed one.
- **The five mechanism bodies are linkage's.** `topology_vpa_pitch_linkage.json`'s
  and `topology_vpa_end_stop_v2.json`'s
  `base`, `blade`, `pitch_plate`, `pitch_link` and `tan_link` carry the part
  lists `C:\workspace\linkage\linkage\vpa.py` names (`BODY_PARTS`,
  `LINK_PARTS`), paired by `tests/test_topology.py` when that repo is on disk.
  One difference is declared there rather than hidden: the tangential link's
  two bearings are in its body here, because they are pressed into the
  212956-005 assembly and move with it; linkage lists the assembly alone because
  its mesh already draws them.
- **Read by the projections, never by `fold()`.** The topology projection
  carries `bodies[]` per topology — `{id, name, kind, parts, note, tags, rides_with, joint_nodes}`, every key
  present — and the kinematic projection carries each contributor row's `body`:
  the body its edge's part moves with, `null` for a gap edge. The DAG draws
  each body as a container (next section).
- **A body may ride with another** (2026-11-05,
  `the_piston_heads_and_cover_ride_with_their_bodies_in_the_kinematic_model`).
  `"rides_with": "<body id>"` says a body moves with another that is posed and
  stays a body of its own: the container, the walk and the stack's rows are
  unchanged, and only the 3D model reads it, posing the rider's parts with the
  host's (`apps/annotate/app.js`, `anchorSweepBodies`). The host is a declared
  body that is not itself a rider and not a link. Prefer folding a part into
  the body it moves with; a rider is for the part whose fold would reshape the
  walk -- folding the piston heads and the cover into the pitch plate and the
  base widened the product model's walk by a column and raised every kind of
  crossing, so they ride instead. That was measured on v1's 40-part graph and
  does not bind model v2's 15 parts, which fold all three into their bodies
  and declare no rider; v1 keeps them. It is still a claim about motion, not a pose:
  the 3D model puts a rider at the one recorded occurrence it has, or the one
  recorded beside its host's own parts, and refuses a part it cannot place.
- **A folded part rides its own body** (2026-11-09,
  `a_folded_part_rides_its_own_body_in_the_sweep_and_the_bodies_list`). A part
  a body lists and the run's part list for that body does not (v2's piston
  heads in `pitch_plate`, its cover in `base`; v1's plate and base hardware)
  is posed exactly as a rider is, on the same occurrence rule; a link is
  never a host (`AA.sweepRidingParts`). The 3D pane's Bodies list in sweep
  mode lists each body's declared parts in `bodies[]` order, links among them,
  as the DAG does (`AA.sweepModelTree`).
- **A part may contain parts** (2026-11-14, `a_part_may_contain_parts`). A
  part may name a `"parent": "<part id>"`; a part with children is an
  assembly. The parent is declared and no part is its own ancestor
  (`Topology` refuses each, naming the part); depth is not limited. A body
  still lists every part it carries, children included. The model view
  gives each part `parent`, `children` and `depth`, a body's `parts` its
  top-level parts -- those whose assembly is not in the body -- and
  `all_parts` every part in the one tree order — an assembly, then each
  child's subtree in authored order (`Topology.tree_order`). Selecting an assembly lights it and every part
  inside it as its own. The grid folds an assembly to one row whose numbers
  are the study's own fold of the assembly's and its parts' terms
  (`topology.assembly_rollups`, carried as a study's `result.assemblies`), so
  the total is the same folded or open; the DAG draws a part inside an
  assembly as the assembly's. Model v2's pitch link and 212956-005 assemblies
  hold their bearings, and 215177 (2026-11-18) its plate and the two flanged
  bushings the model reaches -- since 2026-11-20 as a container that owns no
  feature (rule 1, below); 215175 stays a single part, and its sealed
  bushing (2026-11-30) a top-level part beside it; v1 declares no
  parent.
- **An assembly and a body are two groupings of the same parts, and neither
  nests in the other** (2026-11-19,
  `an_assembly_is_an_outline_and_its_parts_may_sit_in_two_bodies`; Jeff's note
  of that day: *"the spherical bearing itself is two bodies joined by the
  spherical joint"*, and a link assembly is *"a single rigid body plus part of
  two other rigid bodies"*). The tree (`parent`) says what is built into what;
  a body says what moves as one. Three rules follow, each refused by name in
  `Topology`:
  1. **A part's parent may be in another body, or in none.** A part with no
     parts of its own is in exactly one body. An assembly is listed in a body
     when every part under it is in that body, and only then; an assembly
     whose parts sit in two bodies or more is listed in none, which is not an
     error (`Topology.body_of` is `None` for it). **An assembly carries no
     node** (2026-11-20, handoff
     `the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack`):
     it is a container, and its features are its parts' -- the merged page of
     2026-11-19 drew 215177-001's own box beside its plate, and it read to
     Jeff as a second pitch plate. So a part in no body, which is always such
     an assembly, carries none either: a feature moves with one body.
  2. **An assembly may own a dimension between its parts' features.** A
     structural edge's `part` may be an assembly over the part on each end,
     where both ends' parts are in one body -- a link's centre-to-centre,
     called out on the link assembly's drawing, between its two outer races'
     centres. Its end parts are `Topology.dimension_ends`, and it is in that
     one body.
  3. **A finer model may state a shared feature on the member that carries
     it.** Where a model reuses another's ids ("Models", below), a node the
     other puts on part P may sit here on a part inside P, and an edge's
     `part` likewise; everything else the shared-id check holds stays held.
- **Not a solver input.** Nothing here poses a body, and declaring two parts one
  body asserts only that they move together.

### Bodies in the walk and on the map

Since 2026-10-26 (handoff `the_dag_draws_bodies_as_containers_and_joints_as_symbols`).

- **Which body an element is in.** A structural edge is in its part's body
  (an assembly's, in the one body its two end parts share). A
  node is in its parts' bodies — one, or two for a **joint node**, a mating
  surface between two bodies. A gap edge is in a body when both its ends are on
  that body alone (a bearing's ball centre and the link it is pressed into);
  otherwise it is a **joint** and in none. `Topology.edge_body`,
  `Topology.node_bodies`, `Topology.joint_nodes`.
- **The walk is body-major.** The layout walks one body to the end before it
  crosses a joint, so every body's rows are one block. A joint, or another
  body's edge at a joint node, is deferred and walked from its node once the
  body is done (`scripts/build_topology_projection.py`, `serialize_topology`).
  Each row carries `body`; `layout.bodies` lists each body's block as
  `{body, start, end, lo, hi}`. The walk is no longer drawn (the rails retired
  with Classic, 2026-11-17, below); it is the grid's row order.
- **A model may read in its authored order** (2026-11-08,
  `the_end_stop_model_names_its_datums_right_and_folds_its_riders`).
  `"walk_order": "authored"` starts the walk on the first body's first part,
  takes a node's edges by the `parts` order of the part each leads into, and
  after a body is done crosses into the earliest authored body not yet drawn
  -- so the author re-orders the grid by re-ordering `bodies[]` and `parts`.
  It only breaks ties the walk leaves open, and it is not the default.
- **On the map a body is a district** in its own ink, assigned one per body
  (`VA.bodyTint`; `docs/DESIGN_TYPE_AND_COLOUR.md` says where the inks live),
  and in the grid a bracket over its rows ("The map", below).
- **A sub-stack is a header row in the grid.** On a kinematic page, the chain
  a `study_ref` names is a header row over its terms, folded to one row with
  the study's title and its folded interval (shown, never reused — the chain
  rule enters the sub-study's terms one by one), opened and closed from that
  row (the_kinematic_grid_is_a_stack_of_sub_stacks).

### One part, one run in the grid

Since 2026-11-06 (handoff `a_part_with_many_interfaces_is_drawn_as_a_component_with_pins`),
when the rails drew such a part as a block with pins; since 2026-11-17 the
grid's order alone. The page gathers each part's rows to where the walk first
reaches the part and re-lays the walk (`VA.gatherParts`): a node on one part
is that part's pin, a contact face on two parts the pin of the one with more
faces (`VA.partPins`), and a part's edges between two of its own pins (its
chords) and its other edges -- a dimension on its drawing that ends on another
part's pin, like the hub's two to the tangential-link mount on v2 -- follow
its pins. So a part the depth-first walk visited three times is one run of
grid rows under one bracket. An edge moves only to where one of its nodes is
above it, so a part with an edge that cannot move up yet is held back, whole,
until all of them can. A study's lit rows are then made one band, with the
rest of the walk above and below it (`VA.bandLayout`); a kinematic page's band
keeps its stack order. The re-laid walk's columns are still searched for the
fewest crossings (`VA.layoutCrossings`), which breaks ties in the row order
the grid shows; nothing draws the columns.

### Joint symbols — what a joint is drawn as

Since 2026-11-04 (handoff `the_joint_is_the_node_and_an_edge_says_only_lit_or_unlit`,
Jeff's mock-up C) a joint is drawn as the contact it is; since 2026-11-17 that
drawing is the map's (the rails' glyphs, `apps/viewer/interface_glyphs.js`,
retired with them). Each `interface` word is one symbol on the map, drawn on
the connector between the joint's two pins (`VA.MAP_SYMBOLS`, "The map" below
has its table); a node two parts share that states its own word (since
2026-11-17) is drawn as that word, and one that states none is the seat. The
words are printed in everyday words wherever the page names one
(`VA.INTERFACE_KIND_WORDS` in `apps/viewer/topology.js`, enumerated against
`INTERFACE_KINDS` by `tests/test_topology_projection.py`).

| `interface` | one element that states it |
| --- | --- |
| `planar` | none on a committed topology yet: a face-to-face seat is one node, not a gap edge (see "What a hard contact is *not*") |
| `pin_in_bore` | `gas_spring_rod_to_pitch_plate` |
| `spherical` | `pitch_arm_link_joint` |
| `cylindrical_slide` | `hub_to_pitch_plate_spindle_coaxiality` |
| `thread` | none on a committed topology yet |
| `clearance` | `end_stop_clearance` |
| `revolute` (a reader's "rotary") | the node `hub_blade1_root_bearing_bore` (v1; v2 draws the blade's hinge as its two bearings' fits, "A joint drawn as a line") |
| `fastener_pattern` | the nodes `pitch_arm_blade_root_clocking` (v1) and `tan_link_mount_fastener_clocking` (v2) |
| `press_fit` | `pitch_link_flanged_bushing_press_fit` (v2): a bushing held in its bore by interference |
| `transition_fit` | `pitch_link_straight_bushing_transition_fit` (v2): a bushing whose fit may close either way, so it is held by the fastener |

linkage's joint types suggest the word: `tolerance_stack/kinematic.py`'s
`LINKAGE_JOINT_INTERFACES` maps each one, and an authored edge at a swept joint
that disagrees with it fails `tests/test_topology.py`.

### The same graph in 3D: a joint is one node

Since 2026-11-03 (handoff `coaxial_ends_share_one_3d_node`, Jeff's ruling).
The scene draws this graph on its parts (`docs/ANNOTATION_SURFACE.md`, "The
model in the scene"), and there **a joint is one 3D node**: when the two ends
of an edge are concentric features — a spindle and the plate that slides on
it, a bore and the bushing in it, a ball and its seat — the scene draws one
dot for all of them, and the edges between them (a bushing's thickness, a
clearance to a fastener, a coaxiality) are **2D-only**: they have no length
to show, and the map and the grid keep them apart exactly as before. Edges
leaving the joint attach to its one dot, and every member's 2D node leads to
it. **A node with nothing to place it on is absent from the scene, never drawn
at the origin**; the scene's head line counts them. Which features count as
concentric, and the two thresholds that decide it, are
`apps/annotate/model_layer.js`'s (`AA.modelJointGroups`).

## Which face an end is

A node may declare `face`: `{"part": <one of its parts>, "surface": <a
fitted surface class>}` (`NODE_FACE_FIELDS`; the classes are
`feature_geometry.FITTED_SURFACE_CLASSES`). Added 2026-11-03 (handoff
`the_slide_joint_is_the_mounts_bushings_against_the_piston_body`). Without
it, an end is bound on the part its node names first, and its class is
guessed from the words in its name. Jeff's pick on the pitch plate's
"spindle bore" lit a plate with no bore on it: the feature is a broken
pilot *boss*.

- **Where it is declared, it answers first.** `scripts/build_contact_suggestions.py`
  takes the part and the class from it. `scripts/propose_bindings.py`
  refuses a face on any other part, or of any other class.
  `feature_geometry.end_surface_class(..., declared)` reports `where:
  "declared"`.
- **The part is one of the node's own.** A rigid body's other members are
  not candidates. A face that belongs to hardware the node's part only holds
  (a bushing in a groove) is bound on the holding part. The hardware is
  named in `hardware_ref`, an id in `docs/tolerance_stacks/hardware_entries.json`
  (the SOP's Step 4 convention). `tests/test_topology.py` resolves it.
- **Declared on the ends that needed it**: the slide's two ends, the plate's
  boss axis and the plate's pilot. Every other node still answers by its
  words.
- Both fields reach the topology projection's node rows. The annotator does
  not read them yet.

## A node's own size (2026-12-02)

A node may carry `size`, a dimension of the feature itself (a bore's or a
shank's diameter): `id`, `name`, `nominal`, `min`, `max`, a `source_ref`, and,
for a spec-library value, `library`: `{subject, field}`
(`NODE_SIZE_LIBRARY_FIELDS`). Or it carries `size_gap`, the reason no size is
cited. Added 2026-12-01, carried by the loader since 2026-12-02 (handoff
`a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`).

- **The fit rule reads it.** A fit edge carries no clearance of its own: the
  largest diametral clearance is bore max less pin min, read off the fit's two
  end nodes (`docs/SCOPE_end_stop_feature_solver.md`, S5).
- **A node carries one or the other.** Both on one node is a `TopologyError`
  naming the node; neither is allowed, and says nothing.
- **The loader reads it as a `Dimension`** (`Node.size`); `library` rides on
  `Node.size_library`, since `Dimension` has no such field.
- **The projection carries both** on the node row (`size` with its `library`
  inside, `size_gap`), `null` where absent. The crops builder scans each
  `size.source_ref` into `crops.json`'s `by_topology_node`, keyed
  `{topology, node}`.

## Tags

A body and a study may carry `tags`: `{axis: value}`, one value per axis, on the
identity axes forge declares in its `identity.toml`. The point is one vocabulary
for grouping and filtering across the workspace -- the nav's chips here read as
drawing-checker's container tree does (OR within an axis, AND across).

* **The axes come from forge, and are read, never copied.** A tag on an axis
  that file does not declare is a load error naming the axis and the file. With
  the file not on disk nothing is checked, and the projection build says so
  once. Axis values are free strings, as forge has them.
* **The variant rule.** Selecting a value on the variant axis dims every body
  tagged with a *different* value of it -- the rows of their parts,
  stated on the surface as "other variant" -- and hides the studies tagged the
  other way. A body or study with no variant tag is shared and stays lit.
  This is the lit-set rule's second dimming reason; "off the study's path" is
  the first.
* **There is no schema slot for a variant.** A variant is still a tag and a
  note, not a structure: the gas-spring and brake branches are parallel
  branches of the one topology, and nothing swaps one for the other.
* **The variant axis is provisional.** forge declares `component`, `purpose`
  and `phase` and no variant axis; `VARIANT_AXIS` in `tolerance_stack/topology.py`
  is accepted beside them until forge answers
  `docs/issues/ISSUE_20261026_forge_has_no_variant_axis.md`.

### A `part`'s `drawing` names the design part, not the test article

**Ruled 2026-10-01 (Jeff), and it applies to every topology.** When a build
carries an instrumented variant of a part — a link with a proving ring in it, a
blade with strain gauges on it — the topology part names the **design,
non-instrumented** drawing, and `docs/topologies/part_mesh_aliases.json` points
its row at the design part's mesh. A topology describes the mechanism; an
instrumented article is one build of it, and the document would go stale the
day the instrumentation came off.

Two consequences the reader of a topology needs. The **geometry** behind a node
may still have been fitted on the instrumented article, because that is the
occurrence the mechanism's joint centres sit inside — the `part`'s `note` says
so where it is true. And a **design mesh drawn at the instrumented occurrence**
takes its placement from the instrumented mesh's provenance, since the design
mesh's own instances are the other occurrences; that substitution is only sound
when the two share a local frame, which is a measurement the alias row records
rather than an assumption anyone makes. `pitch_link` and `blade_root` in
`topology_vpa_pitch_linkage.json` are the worked instance of all three.

---

## The formats

Two schemas, both `/v0`, both filesystem JSON — no SQLite, by locked decision.

| schema | you write it? | what it is |
|---|---|---|
| `joby.tolerance_stack/topology/v0` | **yes** — one per model | `parts`, `nodes`, `edges`, named `transforms`, plus an optional `description`, `bodies`, `joint`, `ids_from`, `provenance` and `notes` |
| `joby.tolerance_stack/study/v0` | **yes** — one per question | a `selection` of edge ids, two endpoints, an optional per-study `transforms` map, an optional `closes`, an optional `checks` list (or a `no_checks_reason` saying why there is none), an optional `configuration` block, an optional `description` |

### Models — one topology per model (2026-11-08)

**One topology per model; the model is the top node of the nav.** Since
2026-11-08 (handoff `model_v2_is_the_end_stop_linkage_in_five_bodies_and_the_nav_switches_models`,
Jeff: *"trying to mash all of these studies … into one is just creating way
too much unnecessary complexity"*) a product may have more than one model, and
every study is a subset of exactly one of them. The viewer's nav lists the
models under one heading; the open one lists its studies and its kinematic
studies beneath it, so choosing a model switches everything below, and the
page reopens on the model the reader last chose.

- **v1**, `topology_vpa_pitch_linkage.json` — the whole pitch system: every
  joint, the fastener grip stacks and their hardware, the gas spring, the VPA,
  and the studies and the kinematic study over them.
- **v2**, `topology_vpa_end_stop_v2.json` — only the kinematic end stop: five
  bodies and no riders (the piston heads are the pitch plate's parts, the
  cover the base's), as one blade, one pitch link and one tangential link,
  the two stops, and no tolerances yet. It declares `"walk_order": "authored"`,
  so its DAG and grid read in its `bodies[]` and `parts` order. It leaves out the gas spring, the VPA
  and its piston, the ring gear, the hydraulic brake, every fastener and
  washer, every bushing but the four at the pitch link's and the tangential
  link's plate attachments, and blades 2 to 5.

**`ids_from` — a model that reuses another's ids.** v2 declares
`"ids_from": "vpa_pitch_linkage"`: every node and edge id it shares with v1
names the same feature there, so **a shared id has one `feature-identity/v0`
key, v1's.** Every event about it — an agent's proposal, a bind, a re-pick, an
accept, a reject, a correction — is written under v1's key whichever model is
open (`tolerance_stack.topology.identity_topology_id`; the annotator's
`AA.identityKey` and `scripts/propose_bindings.py` both apply it). The fold
refuses a `supersedes` that points across keys, so a v2-keyed re-pick of a
v1 binding would leave the log unrebuildable; the one key is what rules that
out (review of 2026-11-08). An edge id only v2 has keeps v2's key. On the
read side the 3D surface shows v1's record on a shared id as v2's, both ends
of it (`AA.identityReadThrough`), and a linkage sweep published against v1
plays on v2 when v2 is open (`AA.sweepPlaysOn`), so the P2 run binds without a
republish. The builder lists a model ahead of the model it reuses ids from
(`in_model_order`), which is why v2 is the nav's default.
`tests/test_topology.py` holds every shared id to the same kind, ends and
parts in both documents (`topology.check_shared_ids`; a part may be one
inside the other model's, "Bodies" rule 3), and `tests/test_feature_identity.py` folds the events
every annotator answer path writes on a shared id through the Python rules.

### The model view — the entities, derived once (2026-11-10)

**A model is the set of entities in the workspace; a study scopes a subset of
it** (Jeff, 2026-11-09). Until 2026-11-10 the page had no object that *was*
the model: the viewer answered "which part is in which body, which rows are
one part, which part owns a face two parts share" with nine rules of its own,
each reading `nodes[].parts`, `edges[].part` and `bodies[].parts` again, and
the 3D pane with four more (the strategy session's read,
`dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md`,
"2026-11-09 — the fresh read"). Handoff
`the_model_is_derived_once_and_the_left_column_is_its_tree` derives the answer
once, in Python (`tolerance_stack/model_view.py`), from `Topology`'s own
`body_of` / `node_bodies` / `edge_body`, and the topology projection carries
it per topology as `model`, beside `bodies`. The browser builds one model
object from it (`apps/viewer/model.js`) and the left column is its first
reader; nothing written since reads the raw arrays to decide membership again.

The entities:

- **bodies** — the authored rigid bodies, in authored order, each listing its
  parts in authored order.
- **parts** — every part, with the body it moves with, its label (below), its
  features, its dimensions, and the mesh and occurrence facts the projection
  already resolves.
- **features** — a node *as seen on one part*: a node on two parts is two
  features, one per part, so a face two parts share is a pin on each. Its id
  is `<part>@<node>` — a view id, not a feature-identity key; bindings stay
  keyed by edge end.
- **dimensions** — the structural edges, each on one part between two of its
  features -- or, an assembly's, between features of two parts inside it.
- **interfaces** — both authored shapes for "two parts meet" in one list: a
  node on two parts (`source: "node"`, kind = its `interface` word, or
  `contact` when it states none) and a gap edge
  (`source: "edge"`, kind = its `interface` word), each with its two ends as
  features, its two parts, the bodies they move with and `within` — the one
  body it sits inside, or `null` for a joint between two bodies.
- **joints** — interfaces between the same two parts, grouped: one joint with
  several constraints. The tangential link mount on the hub is a seat, a pilot
  and a clocking (Jeff, 2026-11-10: most joints in this mechanism are that
  compound style, and the map he wants draws them as parallel paths).

A gap edge's end is a feature on its node's first-listed part; neither
committed model has a gap edge ending on a node two parts share, so the view
states no rule for that case. `tests/test_model_view.py` pins v2's counts
value by value and re-derives every `body`, `bodies` and `within` the view
emits from `Topology`, so a second membership rule cannot creep in there.

**A part's label is one rule, on every surface** (`model_view.part_label`,
written on every projected part as `label`): its drawing number, then its
everyday name — `214698-002 upper piston head` — or the everyday name alone
for a part with no drawing. The everyday name is `display_name` where the
title block gave one, else `name`, with any number at its head or tail
stripped so the number is said once (Jeff, 2026-10-20: a label carries the
everyday name beside its number, because numbers get renumbered and nobody
memorises them).

### The map — the DAG region's drawing (2026-11-16; the only one since 2026-11-17)

Since handoff `the_map_draws_the_end_stop_model` (Jeff, 2026-11-10: *"Yes I
like your tube map"*, with his own sketch) the DAG's region draws the model as
a map, and since 2026-11-17 (handoff
`the_map_is_the_only_drawing_and_classic_retires`; Jeff: *"I really like the
new subway map style dag/graph, let's go ahead and make it permanent"*) it is
the region's only drawing, for every model: the rails drawing beside it
("Classic"), the switch between the two, the respine animation, the leaders
across the seam to the 3D pane and the view controls only the rails used are
gone. **The map is a drawing of the model and never a second model**: it
reads the model view above (`model`) and the model's layout -- an authored
file, `docs/topologies/map_<model id>.json`, or the places the builder
computes where there is none -- and nothing from the walk's
`layout {columns, rows, rails}`, which is the grid's row order and nothing
drawn.

**What is placed** is one thing: a part's place on a coarse grid —
`places: {<part>: [column, row]}`, an entry for every top-level part and
any other part the file chooses to place. A child part (a bearing in its
link) with no entry sits in its parent's cell. **An assembly with no feature
of its own is drawn as its outline and has no box** (below), so a part under
it has no cell to sit in: where the file leaves one unplaced, it takes the
assembly's own place, the next one the cell under it and so on down that
column in tree order, passing over a cell another part's box takes; a nested
outline's unplaced parts continue the same column, and a nested outline with
a place of its own starts its parts there (`_places_inside_outlines`). The
builder adds those places to `places` and names them in `computed_places`.
**A model with no layout file has its places computed** (`computed_map_places`): each
body a column, in the order the model declares its bodies, its top-level
parts -- and the parts of an outline, which is never placed -- stacked down
the column in tree order; a top-level part in no body takes one more
column, and a model that declares no bodies is that one column. The projection marks such a layout `computed: true`. **An authored
file overrides the computed places and nothing else changes**: what a joint
is drawn as is never authored here: it is the interface's kind, from the
model (since 2026-11-17 a shared node states its own, so the `symbols`
override that named the clocking a pattern until then is gone, and the
builder refuses a file that still carries one). The builder ships an authored
file verbatim as the topology's `map` and refuses one that leaves a top-level
part unplaced, leaves an outline's parts with no place to start from, or
places a part the model has not
(`build_topology_projection.load_topology_map`): the map's whole claim is
that nothing in the model is left undrawn. v1 has no file: its parts sit one column
per body, and its routes are not yet arranged by hand (a route drawn through a box it does not end on is a defect note of the
layout's, `notes`). The file is not named `topology_<id>.map.json` because
every reader of the directory globs `topology_*.json` for the models.

**There is one arrangement per model, and v2's is tall** (Jeff, 2026-11-17: *"flip the
map/dag to be portrait instead of landscape so it fits in the side-by-side
view mode more nicely"*; handoff `the_map_is_portrait_as_jeff_drew_it`). v2's
places follow his sketch of 2026-11-10: three columns by seven rows (five since 2026-11-18, below), the base
body a column on the left read upward as the hardware stacks (hub, tangential
link mount, gas-spring mount, piston cover), the pitch plate body a column on
the right in the same sense (pitch plate, piston body, lower head, upper
head), so the end-stop route runs across the top and the feather stop and the
slide cross the middle; the tangential link between its mount and the pitch
plate; the pitch link, the pitch arm and the blade down the right below the
plate, the hub ↔ blade joint along the bottom. Side by side at 3840 × 2160 it
fits the region's height. Since 2026-11-18 the pitch plate assembly's members
run in a row to the plate's right (two more columns, rows 1 to 3, inside the
pitch plate's district): the tangential link's flanged bushing, then the
machined plate, with the pitch link's flanged bushing under the plate and the
two straight bushings above the row; the sketch's places are unchanged.
Since 2026-11-19 (handoff `a_link_is_a_machined_part_and_two_bearings_each_two_races`)
each link is five boxes -- its machined part, two outer races in its district
and an inner race at each end in the neighbour's district beside its outer
race, so each bearing's outline straddles the border -- and since a district
and a link's outline are each one rectangle, the five are laid where they
enclose no other box: the tangential link as a Z under the mount's row, the
pitch link down a fifth column, and the blade, the pitch arm and the hub along
a bottom row, five columns by nine rows. Since 2026-11-20 (handoff
`the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack`) the
215177 container is its outline round one row -- the two flanged bushings
either side of the plate -- with each lug's bolt, straight bushing and inner
race under it and each race on the pitch plate district's bottom edge beside
its link: seven columns by ten rows, no route in the region crossing another
(the file's `provenance.arrangement`). Since 2026-11-22 (handoff
`the_lug_stacks_line_up_and_each_link_is_a_row_on_the_map`; Jeff: line the
lug stacks up, draw each link as the two-force member it is, fewer crossings)
**each link is five boxes in one line and each lug stack a column**: the
tangential link a row from the mount end's inner race, beside the mount, to
the plate end's under its bolt; the pitch link down the seventh column to the
blade's row; each lug's inner race, bolt and flanged bushing in a column with
the plate beside the flanged bushing, and each straight bushing in the
plate's column under it. The same seven by ten, and no route crosses another.
**A lug stack cannot be one straight line through the plate while each body
is one rectangle**: the plate's two inner races sit in the pitch plate's
district, so each link leaves that rectangle from a corner, and the
gas-spring mount must meet the piston, which pins the rectangle to the base's
side; and the plate has four sides for the five parts that meet it. The
handoff's lesson shows the search; `tests/debug_map_arrangement.mjs` scores
an arrangement the way the page lays it out.
Nothing in the layout code assumes either shape: a
pin's side is decided in cell units, a part's name takes whichever corner of
its box its jumpers leave clear, and a child's row moves aside for a route
out of its parent's bottom (below).

**What is computed** (`apps/viewer/map.js`, pure; drawn by
`apps/viewer/views/map.js`):

- **A box per part**, centred in its cell, sized by its pins: as wide as the
  pins on its top or bottom need, as tall as those on its left or right, never
  under a minimum; its number and everyday name inside, the name wrapped and
  cut with the whole label as its tooltip. **The name keeps clear of the
  part's jumpers, pins and marks**: it takes the first corner of the box
  (top-left, top-right, bottom-left, bottom-right, then mid-height), at the
  box's width or wrapped to half of it, that none of them reaches, and where
  no corner has room the box is drawn taller until one does
  (`placeName`; the walk of 2026-11-16 found a jumper struck through three
  parts' numbers). A child's small boxes sit in a row under the parent --
  centred, or beside the routes that leave the parent's bottom, so no route
  runs through a child it does not end on. A child joined to its parent sits
  far enough under it for the connector's symbol to sit between the two boxes.
- **A pin per interface a feature ends** (2026-11-19, Jeff: "multiple edges
  coming out of one node"): each on the side of the box that faces that
  interface's own partner, so a feature with partners on two sides has a pin
  on each and two interfaces toward one side leave from two pins. The side
  is the partner's cell's direction; a part between in one column or row
  sends it to that line's outer flank (below); a child with no place and its
  parent meet on the parent's bottom and the child's top, and a child's other
  pins never take its top, which the parent covers. Every pin of a feature
  names it, and the feature is one entity — one hover lights all its pins.
  The pins of one side are evenly spaced, ordered by the
  partner's position (two partners tied on it: the nearer at the end toward
  them, so their routes do not cross), then by the constraint's place in its
  joint, so a
  joint's constraints leave **parallel pins in the same order at both ends**
  — that is the bundle — then by the ids, so **the order of `edges[]` never
  moves a pin**. They are centred on the side, unless some meet a partner
  straight across (the same row, for a flank; the same column, for the top
  or bottom): then those are centred, and the box grows to hold the rest, so
  a line of parts is one straight line (2026-11-22). A bundle that detours
  round a part between leaves both its parts from one flank, and the far
  end takes its order reversed, so its lanes nest. A parent's pin toward its own child sits straight over the
  child's. A feature that ends no interface (a dimension's end on the part
  alone) is an inner mark. A pin's short label shows on hover and when lit.
- **A jumper per dimension**, inside the box between the two ends it
  measures — of a feature with several pins, the one nearest the other end;
  two ends on one side bow into the box, and on a child's small box a jumper
  between two sides runs inside the border, clear of the name.
- **A connector per interface**, routed from pin to pin: out of each pin
  square to its side, then a 45° leg for the shorter axis and a straight leg
  for the rest, with the **joint's symbol drawn large** where the route passes
  nearest the midpoint between its pins — the gap between two districts, never
  a border. Heavier between two bodies than inside one. **Two parts of one
  column with another part between them** (2026-11-17: the upper piston head
  on the piston body, the lower head between) have no straight route that
  misses it, so a feature whose every interface is such a pair takes a
  flank of the column -- the one with fewer parts beside the span, and on a
  tie the outer one (2026-11-22) -- and its route runs out to a lane beside
  the boxes between and back. A joint's earlier constraints take the outer lanes, so its
  bundle nests (`detour`). **Two parts of one row with another part between
  them** are the same case on its side (2026-11-18: the pitch plate
  assembly's bushings in a row beside it): a flank of the row -- the one with
  fewer parts beside the span, and on a tie the bottom from the middle row
  down and the top above it -- and a lane under or over the boxes between
  (`rowDetour`). A child joined to its parent sits more than
  two stubs under it (`VA.MAP.child.joined`), so the route is the short drop
  between the two facing pins and never doubles back. **A route that would cross a box**
  first tries its bend the other way round, then a way through one or two
  corners of the cell grid (or a symbol's width beside one) that crosses no
  box, shares no run, passes no symbol and keeps a stub's length from every
  other pin — the shortest, in a bounded
  search (`viaCorners`, `VA.MAP.budget`). Where one still crosses, its two
  pins try the other sides of their parts, kept only where the notes fall.
  Routes are laid in id order, so none depends on the order of `edges[]`.
- **The notes** (`geo.notes`; the route ones in one place,
  `VA.mapRouteNotes`): a part with no place, a box that outgrows its cell,
  districts that overlap, a route through a box it does not end on, **a
  route that crosses a box it ends on past its stub**, **a symbol inside a
  box** and **two interfaces' routes on one collinear run** (2026-11-19: the
  last three are the merged page Jeff reviewed that day), **two interfaces'
  routes that cross**, or where one turns on the other, and **a symbol on
  another interface's route** (2026-11-22, Jeff: *"Minimizing line crossings
  whenever possible is also helpful"* -- one note per pair, so the count is
  the page's own), and for an outline
  **a box it takes in that is not one of its parts** and **a name with no
  corner clear of another**, and **an assembly's dimension with no jumper
  clear of every box**. They fire in tests
  and on an agent's scoring of a layout, never on the page; model v2's map
  is held at none.
- **A district per body**: the body's parts' boxes, padded, held inside the
  union of its cells inset — so two adjacent bodies' districts never touch and
  a body with one small part has a small district; named at its corner. **An
  assembly's outline** round its own box and its children's small boxes
  (three nested outlines: body, assembly, part).
- **An assembly with no feature of its own is its outline** (2026-11-19, Jeff:
  *"215177-001 IS the pitch plate assembly, yet is shown as a child of the
  assembly collector, parallel to the 215735-001 pitch plate part"*): no box,
  and an outline round its parts' boxes and its nested assemblies' outlines,
  named at its top-left as a district is -- its number first and its everyday
  name beside it (the part's label) -- and told from a district's name by
  type, italic and regular against upright and bold, in no body's ink. Where
  the top-left would meet a district's name or another outline's, the name
  takes the top-right. Its parts sit where their bodies put them, so the
  outline may cross a district's border; both stay legible. The outline and
  its name are the part's one drawing, its control and its count (`VA.mapOutlined`
  is the rule, `build_topology_projection.outlined_assemblies` the builder's
  reading of it). An assembly's own dimension runs between its two
  features' pins -- straight where that crosses no box, else out of each pin
  and along a lane past the boxes it spans (under, over, left or right, the
  first that crosses none) -- inside the outline. Since 2026-11-22 a lane is
  drawn as a dimension is on a drawing (the 11-19 walk: *"each link's length
  is a long lane that reads as another box"*): hairline extension lines out
  of its two ends, a little past the dimension line, and the dimension line
  between them with an open arrowhead at each end. A district's name is drawn
  above every outline. An assembly
  that still owns a node kept its box inside the plain outline until
  2026-11-20, when the model began refusing one ("Bodies", rule 1): every
  assembly is now its outline.
- **The view**: fitted to the region on the first paint, never past a cap,
  then the reader's wheel zooms about the pointer, a drag pans, Fit and the
  `0` key re-fit; a selection made elsewhere is panned into view when it is
  off the region, and only then -- a box wholly on screen at the fit's edge
  does not move the map it was clicked on (2026-11-19). The view outlives a
  repaint, not the page.
- **The pointer**: a whole box is its part's control -- border, interior and
  name -- and a district's field selects its body on a click but lights
  nothing as the pointer crosses it. A press on a box's interior, a
  district's field or the empty drawing that moves past a few pixels is a
  pan and its click is swallowed; one that does not move is a click.

**The symbol table** (`VA.MAP_SYMBOLS`; the `INTERFACE_KINDS` through the
generated vocabulary, plus the view's `contact`; `VA.mapSymbolOf` reads an
interface's kind and nothing else):

| word | drawn as |
| --- | --- |
| `contact` (a node two parts share) and `planar` | the capacitor mark — two plates across the route, the route broken between them |
| `pin_in_bore` | a closed circle and a dot: a boss in a hole |
| `spherical` | a cup and a ball, the cup open toward the far end |
| `revolute` (a rotary joint) | the boss-in-hole circle and dot with a turning arrow round it, the rotary sibling of the slide's straight double arrow |
| `fastener_pattern` | a ring of dots |
| `press_fit` | the boss-in-hole circle with the boss filling it |
| `transition_fit` | the boss-in-hole circle and dot with a faint ring between them |
| `cylindrical_slide` | a hollow bar with the double arrow along the slide |
| `clearance` | two stops with the travel arrow between them |
| `thread` | a hollow block crossed by the flanks |

A gap edge that states no interface word is drawn as a bare connector; the
gap list names it, as before.

**Every entity once, keyed by the model's ids.** Each drawn thing carries its
entity's kind and id (`data-map-kind`, `data-map-id`), and districts, boxes,
pins, jumpers and connectors are counted against `model.counts` (a part
with no box by its outline) -- the fast
tier on the fixture, the browser tier on the real model. Hover and select go through the page's
one store and the one resolver (`VA.focusLightOf`, read by `VA.mapLightKeys`),
by entity rather than by element key — a node two parts share is two pins,
one per feature — in the two strengths every surface wears, and nothing goes
opaque. Every curve takes `fill: none` in the markup and in the stylesheet.

**A study's route** (2026-12-10, `the_display_buttons_act_and_the_active_path_is_one_heavy_line`;
Jeff: the lit part was "extremely subtle", in "multiple levels of
brightness", and its edges did not "trace a complete, continuous path").
With a study on -- a chain study's lit set (`VA.studyLitSet`) or a kinematic
page's (`VA.kinematicLitSet`) -- every drawn entity is on its route or off
it (`VA.mapRouteKeys`), and those are the map's only two strengths: the
route's jumpers and connectors one heavy line in the study's colour (its
kind's `--group-*`, as the grid's bracket is) and its pins in it too;
everything else -- edges, pins, boxes, names, districts -- at one dim
strength, or, under **Unused: hidden**, not drawn and not hit, in place, so
nothing on the route moves. The two numbers are `--map-route-width` and
`--map-unlit` in `apps/viewer/style.css`'s `:root`. The route is the lit
set's dimensions and interfaces with their features, **closed over the
interfaces between its features**: a node two parts share is one node in
the walk, so the lit set runs through it with no edge, but the map draws
it as a feature on each part and an interface between them, and unclosed
each part's lit dimensions stood as an island -- the isolated lit edges of
the 2026-12-10 note. The parts its features sit on, every assembly round
them and their bodies are on it. Every study on both models is one piece
on the map this way; the browser suite reads it per study on v2.

**Not drawn yet**, each a later handoff: a fold control on an assembly's
outline (`ISSUE_20261114_assembly_folding_left_out_of_three_surfaces`); a
chain study's order along its route (`ISSUE_20261116_what_the_map_does_not_draw_yet`); a
hand arrangement of v1's routes; and the compound joints the model does not
author yet (the map draws each as it is authored).

### The Groups switches — the containers the map and the grid draw (2026-11-19)

Since handoff `the_groups_switches_reach_the_map_and_the_grid_brackets_an_assembly_in_two_bodies`
(Jeff's note `20261119T142516_ci28ci`). The settings bar's **Groups** popover
has three switches, `VA.GROUP_KINDS`: **Bodies**, **Assemblies**, **Parts**.
They are kept per model in the browser as the kinds switched *off*, so a
choice stored before the Assemblies switch existed reads it on.

**On the map** a kind switched off is hidden in place by a class on the
drawing (`tv__map--no-<kind>`, `apps/viewer/map.css`): Bodies takes the
districts' borders, fields and names; Assemblies every assembly's outline and
its name; Parts every box and its name. Pins, symbols, jumpers and connectors
stay, and stay where they were: the layout is the whole model whatever is
switched off, so the drawn counts still find a district per body and a box
per part.

**In the grid** an assembly is a bracket round its own rows and the rows of
every part inside it, dotted and its name in italic as on the map
(`VA.gridBraces`, kind `assembly`). Bodies and assemblies do not nest: an
assembly whose parts sit in two bodies has rows in both. So the grid's
outermost bracket is a body **or** an assembly, never both
(`VA.gridGroupKinds`): with both switched on it draws the one switched on
last (`VA.GRID_OUTER_KEY`, per model; the bodies until one is), and the map
draws both. With the assemblies outermost, a top-level assembly's name takes
the strip a body's would, and one assembly is one bracket per unbroken run of
its rows; a sub-assembly (a bearing round its races) is a bracket inside it
whose name, where a part inside it starts the row, is on the last row of a
run of two or more that no bracket inside it labels, and otherwise on its
fold's hover alone (2026-11-30). A
part in no assembly sits where the parts in one do. The fold is the part's,
so folding one run folds them all into the one row the fold always made.
With the bodies outermost, a folded assembly whose rows are in two or more
bodies sits in the first one's bracket and says "across N bodies" in its
row's muted count, the bodies named on hover (`VA.gridBraces`' `across`).

`VA.gridBraces` still models both at once -- an assembly cut into one
bracket per run inside each body -- and the fast tier pins that model on the
race-rows fixture (`tests/fixtures/topology_assembly_in_two_bodies_rows.json`).
Drawn, it put the link assembly in ground and in the arm as brackets with no
name, and stacked three caps on a race's one row; the shots are in the lesson.

### Naming a feature (2026-11-10)

Model v2's names were rewritten under one rule when the left column became
the model's tree (nested: body › part › feature), and a new model follows it:

- **A feature's name says the feature**, in GD&T's words — a bore, a face, a
  boss, a shoulder, a bearing centre — and never "axis" (Jeff: *"we aren't
  really selecting an axis, we're selecting a feature"*). It is nested under
  its part, so it carries no part name: `pilot bore`, `attachment bore`,
  `step face`.
- **A feature two parts share names the part that seats on it**
  (`tangential link mount base face`, `piston cover flange`,
  `pitch arm clamp face`): under the other part that is what tells two seats
  apart, and under its own part the redundancy is the price of one name per
  node.
- **A dimension is `<from> to <to>`** in exactly those feature words, so a
  dimension's name and the two features it joins agree by construction; a
  gap edge's name says the joint the same way (`locating boss in pilot bore`,
  `bushing bores on outer cylinder`).
- **One spelling of each term**: `locating boss`, `end stop`,
  `tangential link`, `pitch link`; `gas-spring` keeps its hyphen because the
  parts' drawing titles do.
- **Ids are frozen.** A rename moves no id; what the old name said beyond the
  feature is kept in the node's `note`.

The face-suggestion words (`tolerance_stack/feature_geometry.py`,
`SUGGESTION_RULE_WORDS`) still classify a node by its name where no `face`
block is declared, so a renamed feature keeps a classifying word (`bore`,
`face`, `shoulder`, `centre`, `diameter`) or declares its face.

### Naming a topology or a study

**One rule, and it lives in the SOP:** `docs/SOP_TOLERANCE_STACK.md`, "Titling
an artifact". A title is a short noun phrase naming the thing; what it sheds is
demoted to the optional one-line `description` beside it, which the viewer's
nav shows on hover. It applies to a topology and a study exactly as it does to
a stack — the rail lists all three side by side — so it is written once, there,
and this section does not restate it.

The two traps this archetype in particular walked into (2026-09-14, handoff
`stack_title_style_pass`, which retitled all five topologies and all twenty
studies): **"… as a topology"** in a topology's own name, which distinguishes
nothing now that every joint here is one; and a study's **output unit in
parentheses**, which the result already carries. The `id` is unaffected by any
retitle — a study id is a deep link (`?study=`), not a name.

### Versioning: additive fields stay `/v0` (2026-09-08, handoff `topology_schema_v1`)

Every field this handoff added — `Topology.joint`, `Study.configuration`,
`checks[].limit` becoming optional — is optional, defaults to an empty value,
and is read by nothing `fold()`/`traverse()`/`summarize()` touches. A topology
or study authored before any of them exist still loads and folds identically:
there is nothing for it to be missing. That is the same shape
`hardware_entry/v0` already used for `values_source` ("`hardware_entry` stays
`/v0` because the field is additive and no reader breaks on it",
`docs/SOP_TOLERANCE_STACK.md` Step 4) — additive-and-optional does not need a
version bump, only a mandatory field with no safe default would. Both existing
topologies and all eight studies load and fold to the identical numbers before
and after this handoff; `tests/test_topology.py` pins every one of them, so
this is a checked claim, not a promise.

`Topology.description` and `Study.description` (2026-09-14, handoff
`stack_title_style_pass`) are the same shape and stayed `/v0` for the same
reason: optional, defaulting to `null`, read by nothing `fold()`/`traverse()`/
`summarize()` touches.

### A topology, in outline

```json
{
  "schema": "joby.tolerance_stack/topology/v0",
  "id": "vpa_pitch_linkage",
  "title": "...",
  "description": "...",
  "units": "mm",
  "transforms": [
    { "id": "pitch_arm_linear_to_rotary", "kind": "linear_to_rotary",
      "ratio": 1.67, "units_in": "mm", "units_out": "deg",
      "properties": { "pitch_arm_radius_mm": 50, "blade_root_radius_mm": 32 },
      "source_ref": { "kind": "workbook", "cell": "D10",
                      "confidence": "untraced", "note": "PLACEHOLDER ..." } }
  ],
  "joint": {
    "assembly_drawing": "217755", "assembly_revision": "A.1",
    "sheet": 5, "view": "DETAIL X", "zone": "C10",
    "description": "...", "scope": "grip length only"
  },
  "bodies": [ { "id": "blade", "name": "...", "kind": "body",
                "parts": ["blade_root", "pitch_arm"] } ],
  "parts": [ { "id": "pitch_arm", "name": "pitch arm", "drawing": "215071-001" } ],
  "nodes": [
    { "id": "pitch_arm_blade_root_clocking", "name": "...",
      "parts": ["pitch_arm", "blade_root"], "kind": "mating_surface" }
  ],
  "edges": [
    { "id": "pitch_arm_link_hole_to_clocking_hole", "name": "...",
      "kind": "structural", "part": "pitch_arm",
      "from": "pitch_arm_link_bore", "to": "pitch_arm_blade_root_clocking",
      "transform": "blade_root_tangential_to_rotary",
      "properties": {},
      "dimension": {
        "id": "...", "name": "...",
        "nominal": 0.0, "min": -0.015, "max": 0.015,
        "source_ref": { "kind": "workbook", "confidence": "untraced" } } }
  ]
}
```

`units` is the unit **every** stored dimension is in; a topology does not mix
them.

A `part` may carry `"occurrence": "<instance path>"` — one of the assembly
occurrences its mesh sidecar records, the `instance_path` joined with `/`
(2026-11-08). The 3D surface then draws that part there and nowhere else, in
sweep mode and out of it; a part without one is drawn at every occurrence
(`docs/ANNOTATION_SURFACE.md`, "Where a part is drawn"). Additive, so `/v0`.
`fold()` never reads it. What a *study's* output unit is depends on the transforms it crosses.

`joint` is optional and free-form: the same assembly/context block a stack's
own `joint` carries (`assembly_drawing`, `assembly_revision`, `sheet`, `view`,
`zone`, `zone_note`, `description`, `scope`), added 2026-09-08 (handoff
`topology_schema_v1`) for a topology that re-expresses, or documents, one
physical joint. Before 2026-10-27 `topology_vpa_output_to_pitch_plate.json` carried one that
mirrored its stack's field for field, since both documents described the same
joint; `topology_vpa_pitch_linkage.json` carries none, because it is not one
joint — it is a whole product (the four stacks' blocks are in its
`provenance.grip_stack_joints`). Prose, not a toleranced value: nothing here is
`fold()`'s to read, and there is no `dimension_ref`-style resolution for it —
if the topology's and the stack's ever disagree, the stack's wins, the same
rule `provenance.structure`'s reading of element order already follows.

### Where an edge's value comes from

Four cases, and the difference matters:

1. **`dimension`, inline** — topology-first authoring, for a system with no
   stack behind it. This is what `topology_vpa_pitch_linkage.json` does.
2. **`dimension_ref`** — `{"stack": "<repo-relative path>", "element": "<id>"}`,
   resolved out of the stack file at load time, citation and `role` included.
   This is what the four fastener grip stacks do inside `topology_vpa_pitch_linkage.json`
   (and what `topology_vpa_output_to_pitch_plate.json` did before they folded in),
   and it is what makes the L1 proof mean something: those edges contain **no numbers at
   all**, so it cannot drift away from the stack it re-expresses.
3. **neither**, on a `gap` edge — a **derived gap**: the quantity a study
   computes. It is a real edge (two real interfaces) and it is refused inside a
   study's `selection`, because a study cannot sum the answer it is being asked
   for. Name it in `closes` instead.
4. **neither**, on a `structural` edge — an **open** dimension: a dimension of
   a named part nobody has a number for. Its value source is `open`, never
   `derived` (until 2026-12-13 the page called it "the quantity a study
   computes"), and the model's gap list carries it as `no_value_recorded`,
   above the values with nothing behind them.

A structural edge with no value because its sheet does not give one may say so
in words in `open` (2026-12-09): the feature and the sheet that leaves it
unplaced. The zone rules carry it as that edge's `no_value` reason, and the
model's gap list and its Preview chip read it too (2026-12-13), so the gap
row reads it (the end-stop model's `hub_boss_to_tan_link_mount_fasteners`:
212966-006 ties the boss to none of its datums; until 2026-12-11 it was
`hub_blade_axis_offset`, which went with the joint node it ran to).

### A study, in outline

```json
{
  "schema": "joby.tolerance_stack/study/v0",
  "id": "vpa_output_shank_out",
  "topology": "vpa_pitch_linkage",
  "from": "bushing_far_face",
  "to": "shank_full_dia_end_vpa_out",
  "closes": "shank_out_vpa_out",
  "selection": ["straight_bushing_vpa_out", "...", "fastener_grip_vpa_out"],
  "transforms": { "<edge id>": "<transform id>" },
  "configuration": { "load_case": "..." }
}
```

- **`selection` is a lasso, not a path.** Its order is not trusted for anything.
  If it were, the branch check would be dead code — a fork would get resolved by
  accident of the order someone happened to tick rows off in. A test shuffles it.
- **`transforms` is an override map**, layered over each edge's own default. It
  exists because the same topology gets summed under different sensitivities:
  the end-stop workbook runs *two* parallel result columns over one set of rows
  (worst-case and full-sweep-average motion ratio), and that is one topology
  with two transform sets, not two topologies.
- **`closes` names the derived gap this study computes.** It is the bridge to the
  stack vocabulary: a stack's *check* ("fastener grip minus the clamped stack")
  is topologically the closure of a loop, and the residual is a gap edge.
- **`checks`, added 2026-09-06 by handoff `endstop_location_stack`, is the same
  bridge for a target that is not another edge of the study's own graph** — a
  requirement pulled from Polarion, most concretely. Each entry is the same raw
  spec shape a stack's `checks` list already uses (`check_id`, `label`,
  `configuration`, `criterion`, `workbook_cells`, `guidance`, `complete`,
  `excluded_terms`), plus an *optional* `limit` — `{"value": ..., "units": ...,
  "source_ref": {...}}` — the budget the study's own total is checked against,
  when there is one:
  - **With a `limit`** — `check_study()` folds exactly two terms through the
    one `fold()`: the limit (sign `+1`) and the study's own total (sign `-1`)
    — the L1 grip-check pattern, with a `StudyResult` standing in for the
    clamped stack.
  - **With no `limit`** (added 2026-09-08, handoff `topology_schema_v1`,
    deliverable 1's acid test) — the criterion applies directly to the study's
    own total, which is already the output of the one `fold()` inside
    `summarize()`. This is the shape for a study whose chain already sums to
    the exact quantity a check evaluates, as `vpa_output_shank_out`'s does:
    its `worst_case_shank_out` check has no `limit`, and `check_study()`
    reproduces `stack_vpa_output_to_pitch_plate.json`'s own published
    `worst_case_shank_out` — interval, verdict and criterion, exactly — which
    is the acid test deliverable 1 asked for. **This is what makes `checks`
    equivalent in power to `StackDefinition.checks`**: a stack's own check is
    just as often a pure combination of its elements/paths (no external
    number at all) as it is a budget, and now so is a study's.

  `complete`/`excluded_terms` are **authored**, never scanned for, for
  the same reason a stack check's are: an excluded term has no element to read
  a gap off of. See `study_pitch_system_end_stop_minus7.json` and
  `study_pitch_system_end_stop_plus72.json`, whose one check each cites S461-607
  (a blade-to-blade pitch-variation limit, `SourceRef.kind: "requirement"`) as
  the numeric budget and S461-241 (the two nominal stop angles) as the
  non-arithmetic `context_ref` naming which operating point the study is about.
  Both checks are `complete: false` — the chain still crosses two `assumed`
  placeholders and one unresolved-identity edge, and neither study's borrowed
  sensitivity (the source sheet's "-5 deg worst case" or "full-sweep average"
  columns) is characterised at the requirement's actual -7/+72 deg operating
  points — so both checks render as a *budget*, never a hardware verdict,
  exactly as `CheckResult`'s `complete` flag already requires everywhere else in
  this repo.
- **`configuration`, added 2026-09-08, closes "What v0 cannot do" gap 3** (load
  cases, below). Free-form and descriptive only — nothing in `traverse()` or
  `summarize()` reads it, the same as a stack check's own `configuration`.
  Today which load case a study represents (collective vs. cyclic, which
  branch a parallel path stands for) lives entirely in *which edges a human
  put in* `selection`, unlabelled; this gives that a place to be written down.
  See `study_pitch_system_gas_spring_branch.json`.
- **`no_checks_reason`, added 2026-09-15 by handoff `stack_fable_audit` — a
  study with no checks says why.** The full-pass audit found five studies with
  an empty `checks` and no recorded reason; each reason existed, scattered
  through `notes` or nowhere, which no scan can see. The field is one authored
  sentence-or-more naming why no criterion is citable — a reference dimension a
  check would dress as a requirement (`study_pitch_link_thread_region_t`), a
  criterion that lives on a byte-identical twin study
  (`study_pitch_system_blade_angle_*` vs the end-stop pair), or a quantity no
  in-repo document states a limit for (the two millimetre studies). Exactly one
  of `checks` / `no_checks_reason` may be present, enforced by
  `tests/test_topology.py::test_every_study_has_checks_or_says_why_not`.
  Additive and optional, read by nothing that folds (`Study.from_dict` drops
  it — the file is the contract), so the schema stays `/v0`.
- **`completeness`, added 2026-10-22 by handoff
  `a_study_says_it_is_incomplete_without_inventing_a_check` — derived, never
  authored.** A study's fold carries `completeness: {complete, reason,
  open_terms}`. `complete` is false when any selected edge is a `gap`, or its
  value's `source_ref` is `kind: assumed` or `confidence: untraced` (or absent);
  `open_terms` lists those edge ids in selection order and `reason` is a generated
  sentence naming the count and the first two. It is the fold of **all** the
  study's terms, with or without checks, so a study with a `no_checks_reason`
  can say it is incomplete without inventing a limitless check. A check's own
  `complete` / `excluded_terms` keep their meaning — that check's coverage of
  *its* terms — and are still authored. A study file that writes `completeness`
  by hand is refused (`Study.from_dict`): the derivation is the authority.

**A check whose terms combine several *named* term lists — the way a stack's
own `checks` mix an element with a `{"path": id, "sign": -1}` term
(`stack_tan_link_to_pitch_plate.json`'s `shank_out__13_thick` folds a `path`
plus two individually-signed elements) — has no topology equivalent, and
deliverable 4 fences that rather than building one (investigated, not shipped;
2026-09-08, handoff `topology_schema_v1`).** A stack's `path` is a name
resolved by a local dict lookup inside the *same file* (`StackDefinition.
paths`); a topology's nearest analogue is a `Study`, and by design each study
is its own document — nothing here indexes studies by id the way a stack
indexes its own paths. Building that lookup, and then combining two studies'
totals under independently authored signs, reopens exactly the question
`traverse()`'s branch/cycle guards exist to refuse: two chains over one
topology may share edges or nodes, and nothing would then check whether their
combination is two independent contributions or one physical quantity counted
twice — a guarantee `fold()` gets for free inside *one* chain (the cycle guard)
and would not get across two. **Path-referencing check terms stay stack-side.**
`linear_stack_conversions` should read this verdict before converting
`tan_link_to_pitch_plate`: a stack whose checks reference named paths this way
does not carry over to a topology's `checks` unchanged, and needs either a
flattened per-check term list or to keep its checks on the stack side of a
`dimension_ref` re-expression.

### Where a sensitivity belongs

A sensitivity is a property of the **study's output quantity**, not of an edge
alone — the same millimetre at the pitch plate is worth a different number of
degrees depending on which quantity is being rolled up, which is why the
end-stop workbook has three sensitivity columns over one set of rows. So:

- an edge's **default** transform stays `identity`, and a study declares the
  conversions;
- **unless the conversion is intrinsic to the part**, which in this repo is the
  pitch arm and nowhere else: a displacement across
  `pitch_arm_link_hole_to_clocking_hole` *is* an angle at the blade. That is the
  only edge in the repo carrying a non-identity default, and a test holds it to
  one so that a second one has to re-make the argument.

### A worksheet home (deliverable 3, 2026-09-08)

A stack locates its worksheet by two rules
(`scripts/build_viewer_projection.py`'s `worksheet_for()`): a declared
`provenance.worksheet` wins, else `stack_X.json` matches `WORKSHEET_X.md` by
name. A topology reuses the **same two rules**, read by
`scripts/build_topology_projection.py`'s own `worksheet_for()` — declared
first, then `topology_X.json` -> `WORKSHEET_X.md` by name — because a
topology's worksheet is usually named for the *source workbook*, not the
system: `topology_vpa_pitch_linkage.json` declares (its pitch-system half's, since
the 2026-10-26 fold)
`provenance.worksheet: "docs/tolerance_stacks/WORKSHEET_end_stop_graft.md"`,
which shares no stem with `vpa_pitch_linkage` at all, so only the declared rule
finds it. Emitted into the projection as `worksheet_file`/`worksheet_source`,
the same field names `results.json` already carries for a stack. The worksheet
lives on the **topology**, not the study: a source workbook documents the
whole system's rows, and several studies over one topology share one
worksheet, the same many-studies-one-topology relationship the format already
has everywhere else.
The one exception is a study whose chain is a grip stack folded into the
model: the projection carries that stack's own sheet and `joint` block on the
study row (`stack`, resolved by `build_topology_projection.py`'s
`study_stack` from the study's `dimension_ref` edges and
`provenance.grip_stack_joints`), and the viewer offers them while that study
is selected (2026-10-27).

---

## The committed examples

### L1 — `study_vpa_output_shank_out.json` (its own topology until 2026-10-27)

The proof. Its topology, `topology_vpa_output_to_pitch_plate.json`, folded into the product model on 2026-10-27; `tests/fixtures/topology_vpa_output_to_pitch_plate_before_the_fold.json` is the frozen copy the format tests read. A reviewed, committed grip stack
(`docs/tolerance_stacks/stack_vpa_output_to_pitch_plate.json`) re-expressed as a
graph: 6 parts, 7 interfaces, 7 edges, 0 branch points, 1 grounded loop and
1 gap edge. Five clamped members run in series between six of those interfaces;
the seventh is the end of the bolt's full shank, where the grip edge — the loop's
other arm — lands, and the derived residual is the gap between the two. Every
transform is the identity.

`tests/test_topology.py` asserts the study folds to the **identical** numbers
that stack's own `worst_case_shank_out` check publishes — every field, exactly,
no tolerance — and separately asserts that the topology copies no value, because
without that second check the first would be comparing a number against itself.

### L2 — the seven pitch-system studies

The structure: the pitch system's branch points and grounded loops (pitch
links, gas spring, ring gear, and the hydraulic-brake alternative to the gas
spring), the end-stop gap, and the linear↔rotary coupling at the pitch arm.
Authored 2026-08-31 as `topology_pitch_system.json`; since 2026-10-26 it is
the pitch-system half of `topology_vpa_pitch_linkage.json` (below), whose
`provenance.pitch_system_ids` names every id that came from it, and these
seven studies are studies of that one graph. File names and study ids are
unchanged; every total, band and check verdict is unchanged. The fold added
one thing to the four studies that cross the pitch link: the link's two
joints, which the old document drew as one interface each, are joint gaps
in the linkage half, and they now carry an `assumed` zero so a chain crosses
them and says it is incomplete there.

- `study_pitch_system_vertical_hub_to_pitch_arm.json` — the millimetre baseline,
  hub A datum to the pitch-arm link bore. Stops before the coupling on purpose.
- `study_pitch_system_blade_angle_worst.json` — crosses the coupling; totals in
  degrees at the worst-case sensitivity.
- `study_pitch_system_blade_angle_average.json` — same graph, same selection,
  the other sensitivity set.
- `study_pitch_system_gas_spring_branch.json` — the parallel path, summed on its
  own. Nothing compares it to the pitch-link path.
- `study_pitch_system_end_stop_minus7.json` / `study_pitch_system_end_stop_plus72.json`
  — added 2026-09-06 by handoff `endstop_location_stack`, one per S461-241's two
  named stop angles. Each is `study_pitch_system_blade_angle_worst.json` /
  `_average.json`'s exact selection and transform set, re-titled and given one
  requirement-cited `checks` entry — separate documents, not edits of the two
  above, because a study's numbers, once committed, are not touched by a later
  handoff without a reason of their own. Handoff `mechanical_stroke_stack`
  (2026-09-06) later **appended** a second `checks` entry to each of these two
  files (citing S461-617/639, not S461-607) — additive, not an edit of either
  study's `selection`/`transforms`/first `checks` entry, and the distinction
  those two handoffs draw is the one this bullet states: a study's *numbers* are
  fixed once committed; its `checks` list is reusable schema, and growing it is
  not touching them.
- `study_pitch_system_gas_spring_mechanical_stroke.json` — added 2026-09-06 by
  handoff `mechanical_stroke_stack`, over one new node and one new edge
  (`gas_spring_full_extension_stop`, `gas_spring_mechanical_stroke`) representing
  the gas spring's own internal mechanical stroke and stops
  (S461-610/636/516/637/616/617/638/639) — a quantity the pre-existing
  gas-spring edges (external body height, mounting position) did not represent.
  The stroke edge's `to` end reuses the existing `gas_spring_mount_flange` node
  as a stand-in for the piston's own full-retraction stop (see the edge's own
  `properties` note for why, and for why a second brand-new node was rejected —
  it would have disconnected the graph, which the viewer's projection builder
  assumes never happens); a millimetre study, one edge long.

**Its values are placeholders and its structure is the deliverable.** At
founding every dimensioned edge was a workbook cell that traces nothing (0 of
43, per `WORKSHEET_end_stop_graft.md`); handoff `endstop_location_stack`
(2026-09-06) re-cited six of those edges against drawings instead
(`provenance.retrace_update_20260906`), and handoff `mechanical_stroke_stack`
(same day) added one more, `kind: "assumed"` for want of any source at all
(`provenance.mechanical_stroke_extension_20260906`). The `kind: "assumed"` group alone says
`PLACEHOLDER` in their notes, which a test enforces. Every dimension in it is
**variation-only** — `nominal: 0.0`, band `±w/2` about an unstated nominal —
because the source holds tolerance widths, not dimensions. Do not quote a number
out of it without reading its own `source_ref.confidence` first.

### The four fastener grip stacks, inside the model

Handoff `linear_stack_conversions` (2026-09-08) re-expressed four reviewed
linear stacks as four topologies of their own, each `dimension_ref`-only, no
copied numbers. Handoff `the_fastener_stacks_join_the_model` (2026-10-27)
folded all four into `topology_vpa_pitch_linkage.json` the way
`pitch_system` was: parts, interfaces and edges kept their ids except where
one id named a different thing in each stack (`head_bearing_face`,
`shank_full_dia_end`, `washer_far_face`, `shank_out`, `fastener_grip` and a few
more), which took a joint suffix (`_pitch_link`, `_rotor`, `_tan_link`,
`_vpa_out`). Their fourteen studies are studies of the one graph; every total,
band and check verdict is unchanged. Each stack is its own component of that
graph, with no edge to the mechanism (an edge there would be a value nobody
sourced), but its hardware is declared in a body, so a grip study draws inside
the plate's container with the rest of the model dimmed, and the kinematic
study draws the grip chains dimmed.

- Pitch link to plate: `study_pitch_link_shank_out.json`,
  `study_pitch_link_cotter_hole_clearance.json`,
  `study_pitch_link_thread_region_t.json` (the stack's own "provenance
  cross-check", no `checks` entry).
- Rotor balance-mass bolt: nine studies, `study_rotor_fastener_grip_u2h.json`, `study_rotor_fastener_grip_u3h.json`, `study_rotor_fastener_grip_u4h.json`, `study_rotor_fastener_grip_u5h.json`, `study_rotor_fastener_grip_u6h.json`, `study_rotor_fastener_grip_u7h.json`, `study_rotor_fastener_grip_u8h.json`, `study_rotor_fastener_grip_u9h.json`, `study_rotor_fastener_grip_u10h.json`, one per as-drawn NAS6403 grip
  option, all naming one part (`fastener_family`); a study selecting two of
  the nine is refused by `BranchAmbiguity`, which is the model's mechanical
  form of "exactly one dash is ever installed". Nine studies, not one:
  `check_study`'s `limit` shape folds an external budget as a zero-width point
  value and would drop each fastener's own band.
- Tangential link to plate, take 2: `study_tan_link_take2_worst_case_protrusion.json`.
  The take-1 stack is not converted; its checks reference paths in a way "A
  study, in outline" fences (`docs/sessions/lessons/LESSONS_20260908_linear_stack_conversions.md`).
- VPA output to plate: `study_vpa_output_shank_out.json`, the L1 proof above.

The four stacks' `joint` blocks (assembly drawing, sheet, view, zone) live in
the model's `provenance.grip_stack_joints`, since the document is a whole
product and carries no `joint` of its own. Each study over one of them carries
its stack's block in the projection (`stack`), so the page shows it with
the study.

### `topology_vpa_pitch_linkage.json` + ten studies and a kinematic study

**One topology per model, and every study is a subset of it; the model is the
top node of the nav (2026-11-08, "Models" above).** This is model v1, the
propeller pitch system's (Jeff, 2026-10-26: "all of the studies are just
subsets of a single global model representing the actual product"). The
graph: 35 parts, 79 interfaces, 99 edges, 24 branch points, 25 grounded loops,
17 gap edges. Its studies are the seven pitch-system chains above, the
end-stop travel and the feather stop's axial position below, and the kinematic study ("A kinematic study reads its
sensitivity from a published sweep"); it declares its rigid bodies ("Bodies",
above).

Handoff `vpa_pitch_linkage_topology_and_feature_fits` (2026-09-30) founded it
as the first committed topology with **no study at all**: the propeller pitch
linkage's joints at 72 degrees blade pitch — the two pitch-link
spherical-bearing centres, the hub and plate spindle bores, the blade-1 root
bearing bore, the gas spring, and the tangential link as a declared phase 2.
Handoff `pitch_system_folds_into_the_pitch_linkage_model` (2026-10-26) folded
`topology_pitch_system.json` into it, ids preserved except where one physical
feature had two (the linkage half's id won) and where one id named two features
(`tan_link_mount_overall_height` is the pitch-system half's mount height); the
session lesson carries the collision table. The two halves still model some
joints at two granularities — "What v0 cannot do", the sixth item.

Two things about the linkage half are unlike every section above.

**Its joints hold almost no numbers, and that is the deliverable.** Of the
mechanism's joint edges only the two link lengths and the plate's tangential-link
radius carry a value, each cited; every other joint edge carries **no dimension
at all** and says, in its own `note`, what would close it — a named drawing, or a
fit of a named mesh. That is the repo's cite-or-gap rule applied to a document
whose numbers have not been acquired: an `untraced` band of `0.000` would put a
plausible number in front of a reader who cannot tell a placeholder zero from a
measured one. The cost is worth knowing before you read the DAG page: the gap
list reports an edge whose dimension is *unverified*, not one that has no
dimension, because a valueless edge there has always meant "the quantity a study
computes" — so this document's gaps show on its edges rather than in the gap
list (`ISSUE_20260930_a_valueless_structural_edge_is_invisible_to_the_gap_list.md`).

**Three of its parts are piece parts rather than links in the chain.** The
spherical bearings each carry their own small sub-graph — a ball centre against
its seat and against its bore — because they are the features that can actually
be selected today: the pitch-link bearing is the one part of this linkage with
an installed mesh. Each is tied into the mechanism by a `gap` edge saying *this
joint centre is that part's ball centre*, which is nominally zero and is the
only thing in the document that tells a reader which geometry to click for a
centre. They were a separate component until the viewer's `[real]` tier showed
what a disconnected topology does to the rail serialisation; `Topology.cycle_rank`
counts components rather than assuming one either way.

**The one piece that does carry numbers is the end-stop travel chain** (handoff `the_travel_between_the_end_stops_is_a_study`, 2026-10-16): the two piston heads, the piston cover and the gas-spring mount's stop face, summed by `study_vpa_pitch_linkage_travel_between_end_stops.json`. Its sibling `study_vpa_pitch_linkage_feather_stop_axial_position.json` (2026-11-03) places the feather contact itself, from the tangential link mount's hub face through both mounts and the piston body to its flange on the plate: the feather stop's axial stack in the kinematic study, and with the travel added, the low stop's. Model v2 has its own `study_vpa_end_stop_v2_travel_between_end_stops.json` over the same four edges (2026-11-23, each carrying v1's dimension), read by v2's kinematic study, and since 2026-12-09 its own `study_vpa_end_stop_v2_feather_stop_axial_position.json` (handoff `the_piston_body_is_held_in_the_end_stop_model`): v1's five bands on v2's edges, the piston body placed as 214700-002 dimensions it -- from the flange face that seats on the plate up to the top face (113.67), then down to the shoulder the lower head seats on (5.00 ±0.05) -- so both stops' chains are v2's own. Later the same day both stops' stacks took the hub's chain, `study_vpa_end_stop_v2_blade_bores_to_tan_link_mount_face.json` (handoff `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`; a declared gap until then): the blade 1 outboard bore placed from 212966-006's datum A, and A to the mount's seat face F (103.35 ±0.10, 18.00 ±0.05, 12.05 ±0.05 subtracted). A chain is one line of cited bands and the blade root sits on two bearings through fits that carry none, so the stack entry names the rest `beside` the chain -- the outboard bearing (MS27642-52, on Jeff's ruling), the inboard support, both bores across the hub's axis from datum B, the boss the mount pilots on (open: the sheet ties it to no datum) and the mount on it: rows of the study composed from the features, never leaves of the first cut. Since 2026-10-22 every band in it is a drawing's: two dimensions, and two general profile notes banding a mesh-fit nominal (the SOP's "What a term cites when its drawing does not band it"); a third mount edge, 213668-002's datum-A height, is recorded and selected by no study. And `docs/tolerance_stacks/WORKSHEET_gas_spring_end_stop_travel.md` carries the face order, the fits and the signs. It is modelled as a clearance at the second stop, not a contact, because a hard contact is one node and a walk that ended on one would close a ring.

### `topology_vpa_end_stop_v2.json` — model v2, the end stop in five bodies

Handoff `model_v2_is_the_end_stop_linkage_in_five_bodies_and_the_nav_switches_models`
(2026-11-08): the first rung of the reset in
`dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md`.
The graph: 40 parts, 114 interfaces, 157 edges, 58 branch points, 44 grounded
loops, 42 gap edges. No edge carried a dimension at founding, and each said what
would close it. Its one study is the blade-pitch kinematic study on borrowed bands
(2026-11-22, "A kinematic study on a model that reuses another's ids", below);
for it the plate gained `pitch_plate_link_flanged_bushing_height`, datum A to
the pitch link lug's bore, standing where v1's `pitch_plate_attach_height` does.

It is v1's mechanism cut down to the joints and the stops. The bodies are
linkage's five, in the loop's reading order (base, tangential link, pitch
plate, pitch link, blade), with the piston heads folded into the plate and the
cover into the base (2026-11-08,
`the_end_stop_model_names_its_datums_right_and_folds_its_riders`). The nodes are the ten the P2 sweep names, the faces that join each
body's parts, and the three stop faces: the feather contact (the lower head on
the mount, one node because they touch), the upper head's step face and the
cover's internal shoulder, with `travel_between_end_stops` the clearance
between those two. Every id is v1's except two edges inside the pitch-plate
body (the plate's pilot in the piston body's ID, and the piston body from that
ID to the head seat), which v1 never needed because it joins those parts only
through its bodies list, and the tan-link mount's compound datum (2026-11-08):
its pilot bore on the hub's locating boss (a `pin_in_bore` gap), the pilot to
its attachment bore, and its clocking by the perimeter fasteners, one node on
both parts like v1's `pitch_arm_blade_root_clocking`; and the gas-spring
mount's base-to-bushing dimension (2026-11-10, below). Its names say what each
datum locates and never "spindle": the hub's axis is its locating boss, the
plate's its pilot boss (the names were re-cut 2026-11-10, "Naming a feature"
above; its title is now "Propeller Pitch System", v1's the same with
"(legacy)"). v1's hub-to-plate coaxiality is not here --
the plate is located through the piston, the piston through the mount's
bushings, the mount through its seat on the tangential link mount.

**The base is a stack** (2026-11-10, handoff
`the_gas_spring_mount_sits_on_the_tan_link_mount_in_the_end_stop_model`): the
hub, the tangential link mount on it, the gas-spring mount on *that* and the
piston cover on top, and no contact between the gas-spring mount and the hub
(Jeff, asked whether the mount seats on the other mount only: *"Yes, mount on
mount."*). The seat is v1's `tan_link_mount_gas_spring_seat`, reached from the
hub face by v1's `tan_link_mount_overall_height`, so the tangential link
mount's height is on the path from the hub to both stops. From that seat, the
mount's base (datum A) reaches the feather stop by one edge, v1's
`gas_spring_mount_datum_a_to_end_stop`, because 213668-002 dimensions its top
face straight from datum A and the cover flange from nowhere but the model;
the cover flange is reached from the stop (`gas_spring_mount_flange_to_end_stop`).
So a study of the feather stop's position sums the datum-A edge, and the
travel study the flange-to-stop edge; neither sums both. The base-to-bushing
dimension starts at the same seat under a v2-only id,
`gas_spring_mount_seat_to_bushing_bore`, since v1's `gas_spring_mount_height`
still starts at v1's hub seat. One blade, one pitch link and one tangential link:
each of those parts, and the link's two bearings, declares its `occurrence`,
blade 1's and the tangential link the P2 sweep poses, with the placement
recorded in the part's note.

**Each joint up the base is a seat, a boss and a fastener pattern**
(2026-11-17, handoff `the_base_stack_joints_are_seat_boss_and_pattern`; Jeff,
2026-11-10: the three joints *"all have the same datum style with a flange,
central locating boss, and fastener pattern for clocking"*). The hub joint was
authored that way on 2026-11-08; the two above it now are too, each read off
the two parts' meshes before it was written: a datum feature on each part and
a `pin_in_bore` gap edge between them, one shared node with
`interface: fastener_pattern`, and structural edges tying the new features to
each part's own. The meshes decide which part carries the boss, and it is not
the hub joint's way round: the gas-spring mount carries both bosses, a spigot
under its base face into the tangential link mount's bore and one above its top
face that the piston cover's pilot bore sits on. Each new node's `note` records
the faces, the two diameters and the ring (hole count, hole diameter, circle);
those are evidence that the feature is there, never values, and no edge gains a
dimension. All the new ids are v2's own: v1 has neither joint's boss nor its
pattern.

**The joints inside the blade and the pitch plate are what their parts show**
(2026-11-17, handoff
`the_blade_and_piston_joints_are_authored_as_what_the_parts_show`; Jeff,
2026-11-10: they *"have variants of the same style"*). Each was read off its two
parts' meshes by the method above, and each variant is what the meshes have:

- **pitch plate ↔ piston body** is the ground stack's style whole: the piston
  body's flange face (its datum A) on the plate, the existing pilot boss in
  the body's bore, and a ring of five fasteners.
- **blade ↔ pitch arm** is a seat, the arm's bore on a boss of the blade
  root's fitting, and a clocking that is one radial hole through both parts
  (two holes on a diameter), under v1's `pitch_arm_blade_root_clocking`.
  Since 2026-12-01 the seat and the clocking are each two faces across a
  clearance (below, "The pitch arm sits on its shoulder").
- **piston body ↔ each piston head**: one spigot on the piston body locates
  both heads by their pilot bores. The lower head is a plain ring with no hole,
  clamped between the body's shoulder and the upper head; the upper head's
  three fasteners pass inside it into the piston body. So the two heads'
  shared face stays a seat alone, and the upper head's boss-and-pattern joint
  is with the piston body: a joint v2 did not have before.

The piston body's flange seat is a new id although v1 has the face
(`piston_body_plate_flange`): v1 states it on the body alone, and a shared id
names the same parts in both models. What the meshes leave open is filed for
Jeff rather than authored
(`docs/issues/ISSUE_20261117_the_blade_and_piston_joints_leave_questions_for_jeff.md`).

**The pitch plate is an assembly with its bushings** (2026-11-18, handoff
`the_pitch_plate_is_an_assembly_with_its_bushings`; Jeff, 2026-11-17: the
flanged bushings *"are part of the 215177 assembly and the straight bushings
aren't assembled until the top level because they are a transition fit in the
bore"*). `pitch_plate_215177_001` kept its id, its features and Jeff's
bindings (its features moved onto the plate on 2026-11-20, below), and holds the machined plate 215735-001 and the NAS77A3-015A flanged
bushing at each attachment the model reaches as children; the 214820-002
straight bushings are top-level parts of the pitch-plate body, under v1's ids.
At each of the two attachments (blade 1's pitch link and the drawn tangential
link) the plate has two lug bores, 215735 A's Ø7.950 for the flanged bushing
and Ø8.520 for the straight one; each bushing's outer cylinder sits in its
bore by a `press_fit` or a `transition_fit` gap, its wall joins its outer
cylinder to its bore, and the bolt, which is not in the model, is two
`pin_in_bore` gaps: the flanged bushing's bore to the attachment's own bore,
and the straight bushing's bore to the flanged one's (both replaced by the
bolt on 2026-11-20, below). No edge gains a dimension; each fit's note cites the bore's callout and names the bushing's
band as a gap. Six NAS77A3 occurrences, the NAS77A4 and six 214820-002
occurrences are at attachments the model does not draw and are left out.

**Each link is a machined part and two bearings, each bearing two races**
(2026-11-19, handoff `a_link_is_a_machined_part_and_two_bearings_each_two_races`;
Jeff's note `20261119T142516_ci28ci`: *"the spherical bearing itself is two
bodies joined by the spherical joint"*, and the two links *"resolve to a two
force member with spherical joints at both ends"*). Each link assembly holds
its machined part (213861-002, 213863-004) and its two bearings, and each
bearing an outer race and an inner race. The link's body is the machined part
and its two outer races; each inner race is in the body of the part it is
fixed to (the blade at the pitch arm, ground at the tangential link mount, the
pitch plate at both plate ends), so the link assemblies and the bearings are
in no body ("Bodies", rule 3). At each of the four ends: the machined part's
bore holds the outer race by a `press_fit` gap (a swage is an interference
that never moves), the outer race's outside cylinder reaches its seat's centre,
one `spherical` gap joins the inner race's ball centre to that seat centre --
the ball joint, between two bodies -- the inner race's bore reaches its ball
centre, and one `pin_in_bore` gap puts the inner race's bore on the mating
part's attachment bore. That last gap stood in for the hardware between them;
at the two plate ends and at the pitch arm a bolt stack below replaced it, and
at the mount it runs from the sealed bushing's bore (below). The four seat centres keep v1's ids
(`pitch_link_lower_sphere_centre` and its three siblings), moved onto the
outer races as rule 3 of "Models" allows, so the P2 sweep still joins on them;
`pitch_link_length` and `tan_link_length` keep their ids, ends and part (the
link assembly, now an ancestor of both ends' parts) and stay each link's one
length. v1's four joint edges (`pitch_arm_link_joint` and its siblings) are
not in v2: each is the chain from the mating bore through the inner race and
the ball to the seat centre. A feature moved onto a member keeps its binding:
`docs/ANNOTATION_SURFACE.md`, "A feature on a member".

**215177-001 is the container, and each lug is a bolt stack** (2026-11-20,
handoff `the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack`;
Jeff's note `20261119T142516_ci28ci`: *"The container (215177-001), contains
the pitch plate (215735-001) and each flanged bushing"*). The assembly's three
features that are the plate's -- its pilot boss, its seat on the piston body's
flange and the piston body's fastener pattern -- moved onto
`pitch_plate_215735_001` with their ids, and so did the two dimensions between
them; the assembly owns nothing, and the model now refuses an assembly that
owns a node ("Bodies", rule 1). v1's two attachment bores and the radii to
them are not in v2: each lug is located by a new radius of 215735 from the
pilot boss to its flanged bushing's bore. At each lug a bolt -- read off the
217755-001 A.1 STEP's lug groups: NAS6403U11D at the pitch link, NAS6403U14D at
the tangential link, which has no mesh -- is a top-level part of the
pitch-plate body, and the stack is eight joints: the flanged bushing pressed
into the plate (`press_fit`) with its flange seated on the lug face (a shared
node), the bolt's shank a `pin_in_bore` in the flanged bushing, the inner race
and the straight bushing -- one length of the shank in each, the bolt's two
dimensions between them being its shank -- the race's two faces seated on the flange and under
the straight bushing's end (two shared nodes; the clamp), and the straight
bushing in the plate's other bore (`transition_fit`). Inside each part a
dimension joins each new face to the part's own features (a face to its bore,
the flange's thickness, the race's width and its face to its ball). No washer,
nut or grip length (Jeff: *"irrelevant to the kinematic model/end stop
tolerance study"*). So each link's plate end reaches the plate from its outer
race through the ball, the inner race, the bolt and the flanged bushing --
and through the straight bushing too, a loop the stack closes.

**The mount carries its sealed bushing** (2026-11-30, handoff
`the_mount_carries_its_sealed_bushing_pressed_into_its_bore`; Jeff: *"they are
press fit into the tan link mount"*). 215175-A's find 3, 214723-002, at the
attachment of the one tangential link the model draws, is a top-level part of
ground: the mount carries its assembly's features, so it cannot be the
bushing's parent (rule 1). Its outer cylinder is a `press_fit` gap in the
mount's attachment bore, its flange underside a node shared with the mount,
and the mount-end inner race's face sits on its flange's outer face (a node
shared with the race); inside each part a dimension joins each new face to the
part's own features. The screw through the bushing and the race --
NAS1153E14D in the 217755-001 A.1 STEP's tangential link fastener collector --
has no mesh, so the race's bore stands on the bushing's bore by the old
stand-in's id, `tan_link_lower_inner_race_on_mount`; the 214936-002
countersunk bushing on the race's other face, in the mount's other cheek, is
not authored.

**The pitch arm sits on its shoulder, its bore and its clocking holes, and
clamps the race between its tabs** (2026-12-01, handoff
`the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs`;
Jeff, 2026-11-30: *"215071's A datum is the face that sits against the blade
root's shoulder"*, *"the pitch arm a datum to blade root shoulder is a gap, as
is the fastener clearance"*, *"the inner race is clamped directly between the
two tabs"*). The arm's three locating interfaces on the blade root are each
two faces across a clearance: face A on the root's shoulder (a `planar` gap),
the bore on the root's boss (the `pin_in_bore` gap it already was) and the
arm's two clocking holes, datum C, on the root's (a `fastener_pattern` gap). v1
states the seat and the clocking as one node on both parts, so v2 names its
four faces with ids of its own, and the three v1 edges that ran to those nodes
(`pitch_arm_radius`, `pitch_arm_link_hole_to_clocking_hole`,
`blade_root_bearing_to_pitch_arm_seat`) are not in v2: a shared id keeps its
ends ("Models"). The arm's dimensions are 215071-C's frames, from the blade
root bore (datum B): its squareness to A, the clocking holes' position and
the link bore's at the 50.00 lever (`pitch_arm_bore_to_link_bore`, where v1's
`pitch_arm_radius` stands in the blade-pitch study). At the link bore the
NAS8703DU8 bolt -- in the 217755-001 A.1 STEP's pitch arm fastener collector,
with no mesh -- is a part of the blade body: its flat head in the arm's
countersink (a node on both parts), its shank a `pin_in_bore` in the link bore
and another under the inner race, which replaces the stand-in, and the race's
two faces on the two tabs' inner faces (two nodes on both parts; the slot is
215071-C's 7.14 +0.05/0.00). The washer and nut on the far tab and the plastic
217970-001 washer outside the race are not authored.

Since 2026-12-12 (handoff `the_blades_axial_chain_and_the_arm_bolts_two_stations_are_entered`;
Jeff's rule: a pin held at two places is a line through two points) the bolt
has a station at each tab with the race's between them, and two straightness
spans through the race's, as the plate's bolts do. Its fit in the link bore
stays one, from the countersunk tab's station: a second from the far tab would
hold it by a seat and two pilots on one part, which no held shape reads. The
same handoff entered the blade's axial chain through its inboard bearing, an
angular contact ball bearing: the hub's two bearing shoulders (212966-006's
57.750 ±0.050 apart), the 212475-003 race's datum A seated on the inner one
(one node on both parts), and the raceway and the blade's integral race each
placed along the axis from its datum A. The joint itself stays `pin_in_bore`.

Since 2026-12-02 (handoff `the_december_2_rulings_are_entered`; Jeff: *"Yes
NAS6304U10D are the clocking fasteners"*) the two clocking bolts are one part
of the blade body, `clocking_bolts_nas6304u10d`, with a `fastener_pattern`
fit in the arm's holes and another in the root's -- the two clearances the
study folds. The arm's own pattern on the root's,
`pitch_arm_clocking_holes_on_blade_root`, stays beside them with no value of
its own: it is the joint by which the arm is held (seat, pilot and pattern on
one part), so the clocking holes' position turns the arm. Without it the arm
is held by the shoulder and the boss alone. The bolts, held by a pattern on
each of two parts, are the `two_patterns` shape of `zone_rules.HELD_SHAPES`
(2026-12-09): the arm's clearance turns the arm about the root as its holes'
position does, the bolts staying with the root's holes, and the root's
clearance row adds its own turn once its holes have a frame.

---

## A topology with no studies is a document kind, not an unfinished one

The archetype's first three documents each existed to be *summed*, so "topology
plus studies" read like one thing. `topology_vpa_pitch_linkage.json` separates
them: its consumer is `C:\workspace\linkage`, a solver in another repo, and
what that consumer wants is **where the joints are**, not what any chain of them
totals. Joints as nodes, kinematic dimensions as edges, no `selection` anywhere.

A studyless topology earns the same schema for a reason worth stating. It is
what the 3D annotation surface binds to — `feature_identity.StackKey` names a
*topology edge*, so a feature a human must click needs an edge with that feature
at one end, and `scripts/fit_bound_features.py` turns those bindings into
nominal joint locations in the assembly frame. A document built to be bound is
therefore built edge-first, which is exactly the shape this schema already has.

**The fence is unchanged by any of it.** Nothing here computes a pose, resolves
a redundancy or chooses which of two parallel paths binds — see "Not a solver"
above, which this section does not soften. A fitted nominal is a measurement of
a mesh with its own provenance (mesh sha, face id, instance path, residual); it
is not a tolerance, it carries no band, and a drawing callout wins over it
wherever one exists (`docs/ANNOTATION_SURFACE.md`, decision 6). The solver that
consumes `fits.json` does its own solving, in its own repo, and that is the
point of handing it coordinates rather than an answer.

---

## A kinematic study reads its sensitivity from a published sweep

Added 2026-10-16 by handoff `a_kinematic_study_folds_the_sweeps_jacobian`.
Implementation: `tolerance_stack/kinematic.py`. Tests: `tests/test_kinematic.py`.
Projection: `scripts/build_kinematic_projection.py`.

A study above is a chain a human lassoed, and its sensitivities are constants
someone wrote into a transform. That is the right model for a clamped joint and
the wrong one for a mechanism, whose parallel paths are settled by kinematics.
The kinematics is solved elsewhere: `C:\workspace\linkage` publishes sweeps
(`linkage-sweep/v1`, under `data/inbox/linkage-sweeps/`) that carry, at every
sweep point, the derivative of every measure with respect to every geometry
parameter. A derivative of the output with respect to one input is exactly a
`Term.coefficient`.

**The model.**

- **The Jacobian is a cited coefficient source.** A kinematic study names a
  published run by `run_id`, one of its measures, and its *contributors*. Each
  contributor names a topology edge (which physical dimension), the sweep's
  parameter labels that dimension perturbs, a **zone** — `band` along one
  parameter, `sphere` about a point's three coordinates, `disk` over two tilt
  components — and where the zone's size comes from: a `dimension_ref` to a
  topology edge (resolved at load, citation carried unchanged — the L1 pattern,
  no number copied) or an inline `dimension` with its own `source_ref`. At each
  sweep point a contributor becomes **one** `Term` (a band: the entry's sign and
  magnitude; a sphere or disk: `+1` and the norm of its entries, the closed form
  for the worst direction), and the point's terms go through the one `fold()`.
  The module docstring carries the argument for why the norm is a coefficient
  and not a second combiner.
- **A kinematic study is not a chain.** No `selection`, no endpoints, no
  `traverse()`: how the contributors combine is the solver's answer, and the
  Jacobian row is that answer. The result is an **envelope** over the sweep —
  per point the driver value, the nominal measure, worst case and RSS — plus a
  ranked contributor table, and its `checks` apply at a **named stop**
  (`configuration.stop`, a point found by its measure value, never by index),
  folded against a `limit` exactly as a study's check is.
- **Cite or gap, unchanged.** A contributor with no band anywhere is a *gap
  row*: its sensitivity is shown and it enters no term. Every band is about a
  nominal of `0.0` — variation only — because the nominal geometry is the
  sweep's own.
- **Which feature a label is** is authored per contributor (`feature`), and
  checked against the artifact's own `geometry.features[]` when a run carries
  one; a disagreement refuses to load, naming the label.
- **A contributor may itself be a study** (2026-10-26, handoff
  `a_contributor_may_be_a_study`). A contributor written
  `{"study_ref": {"topology", "study_id", "parameter"}}` names a chain study
  whose total moves one sweep parameter — the travel between the end stops
  moves the driver — and **enters by the chain rule, as terms, never as its
  folded interval**: at every sweep point each of the sub-study's signed terms
  joins this study's fold with coefficient `|J| ×` the term's own ratio and
  sign `sign(J) ×` the term's own, `J` being the sweep's Jacobian entry for
  `parameter`. Worst case stays the sum over the leaf terms and RSS stays one
  quadrature over them: nothing folds a fold, and a sub-study's folded total
  would read its worst case as one RSS variate. Each leaf's band is the
  sub-study edge's own, read about its own nominal (the sweep holds the
  nominal), with its citation and confidence unchanged — so a term that is
  untraced in the sub-study is untraced here, and the check says so. The
  sub-study's output unit must be the parameter's (the same refusal a band
  gets), and **v0 refuses a `study_ref` that names a kinematic study** — no
  nesting yet. The page shows the group as one collapsed row over its terms.
- **Each stop is its own stack** (Jeff, 2026-11-03, handoff
  `each_stop_is_its_own_stack`). A stop is a contact pose, and where the
  mechanism sits when it touches is toleranced like any other dimension, so
  every stop names its own `axial_stack`: chain studies on the sweep's driver
  whose terms place the driven part along the driver's axis at that stop's
  contact, from the ground. The stop's band is one fold: the direct
  contributors at its sweep point (the **linkage terms at this pose**, the
  envelope's own fold there) plus each stack leaf at `|J| ×` its ratio, `J`
  the driver's entry at the stop's nominal (first order). The envelope along
  the sweep is the linkage terms only; nothing is swept along x. On the
  blade-pitch study the feather (+72°) stop's stack is
  `study_vpa_pitch_linkage_feather_stop_axial_position.json` (both mounts,
  then the piston body from the shoulder the lower head seats on to its flange
  on the plate) and the low (−7°) stop's is that study plus the travel between
  the stops, which is where the two piston heads enter (Jeff's ruling the same
  day: the head stack is referenced from the body's shoulder, so its
  thicknesses move only the far contact). A leaf both stacks hold is **shared**:
  the range between the stops (the high stop's measure less the low's) enters
  every shared term — those and the linkage — once, at the difference of its
  two weights, so they nearly cancel. A check at a stop with a `bound`
  (`at_least` / `at_most`) is a one-sided **reach** check on the stop's own
  measure (S461-261's +70° and −5°). **The datum** (`datum.stop`) keeps one
  meaning: the pose where the sweep's driver is 0 (refused at load
  otherwise) — the feather stops touching, by CAD and, since Jeff's note of
  2026-11-03, by procedure ("During rigging, the actuator's home (zero travel)
  is reset to the position with the feather direction end stops touching") —
  and it zeroes nothing. A stack entry may be a **declared gap** (`gap` and
  `title`, no study behind it): it contributes nothing, leaves every check at
  its stop incomplete, sits on the gap list, and is refused once the study it
  names exists (the blade-root bores to the tangential link mount was one, at
  both stops, until 2026-12-09). An entry may name edges **beside** its chain
  (`beside`): edges of the chain's model that place what the chain places off
  its line -- a shaft's second support, a bore's place across the axis. The
  first cut folds the line and none of them, and says so on every check at
  that stop; each is a row of the study composed from the features. **Superseded 2026-11-03:** the 2026-10-29 rule
  (`the_plus72_stop_is_the_travel_datum`) that a driver `study_ref` among the
  contributors is an x-interval of the stops its `applies_to` names, with the
  datum stop's interval 0; that form is now refused, naming this handoff.
- **A kinematic study on a model that reuses another's ids** (2026-11-22,
  handoff `the_blade_pitch_study_folds_on_v2_and_names_what_v2_adds`). A run's
  `geometry.features[]` entry naming the model the study's topology declares
  in `ids_from` is read as the study's own: the id names the same feature in
  both ("Models", above), and it must exist in the study's topology. Any other
  model still refuses. A `dimension_ref` and a `study_ref` may name another
  model (they always could); an inline band may say `borrowed_from` another
  model's edge — needed where that edge's band is about a real nominal, which
  a contributor cannot reference — and the pairing is checked at load (the
  edge's band has the same half-width and cites the same document). A
  contributor may be **`route_of`** another: an edge of this model on the
  route from that contributor's edge to the ball centre its columns move,
  reading the same columns and zone (refused otherwise), so it shows the same
  sensitivity and, once banded, enters as its own term on the same
  coefficient; nothing refuses two contributors on one column. Each projected
  row says where its value comes from (`VALUE_FROM`: this model, another
  model, none), and the grid shows a borrowed value with one quiet badge.

**The fence is unchanged.** Nothing here solves, perturbs or differentiates a
mechanism, picks a load path, or calls `traverse()`/`summarize()`/`check_study()`.
It reads a cited artifact, and a run, measure or label it cannot find is a
refusal, never an estimate. "Not a solver", above, is not softened by any of it.

**What it closes in "What v0 cannot do", below:** item 4 is the sweep itself —
a position-dependent sensitivity is now read point by point rather than authored
as one constant. Item 2 becomes *expressible*: gas-spring bushing tipping is a
`disk` on the plate slide's axis components, whose Jacobian the published run
already carries; it waits for two cited values, the bushing's radial clearance
and the bushing length that turns that clearance into a tilt, since an axis
component's band is a tilt in rad and a bare mm clearance on it is refused at
load. Items 1 and 3 are
untouched.

The first document is
`kinematic_study_vpa_pitch_linkage_blade_pitch_at_the_stops.json`: blade pitch
over the P2 sweep from the linkage's cited tolerances, checked against
S461-607 at both end stops, four of its bands borrowed from other edges of the
same topology (from `topology_pitch_system.json` until the 2026-10-26 fold) with
each pairing argued in the contributor's own `note`. The second,
`kinematic_study_vpa_end_stop_v2_blade_pitch_at_the_stops.json` (2026-11-22),
is the same study on v2: the same run, stops, axial stacks and checks, v1's six
contributors on v2's edges with v1's bands, and a `route_of` row with no value
for every part v2 has between a contributor's edge and its ball centre. It
folds to v1's numbers, which `tests/test_kinematic.py` checks by computing
both.

**What the viewer shows for one** (2026-10-20, handoff
`the_viewer_shows_a_kinematic_study`): a page of its own, reached from a
**Kinematic studies** section of the nav or `topology.html?kinematic=<study id>`
— the verdict per stop, the envelope drawn live as deviation from nominal over
the driver, and the provenance behind one fold. Since 2026-10-26
(`the_kinematic_page_keeps_the_dag_and_says_each_contributor_once`) the page
also draws the topology's model with the study's contributors and the edges
they borrow a band from lit, the rest dimmed or hidden, and since 2026-11-03
its grid is the study's stack at one stop: the linkage terms in chain order,
the stop position's sub-stacks folding under their headers, a sensitivity
column and its curve across the sweep on hover; a row selects its edge in
place. It reads the projection the
builder above writes into the viewer's own projection directory, and adds
nothing up. `apps/viewer/README.md`, "Kinematic studies — a section of their
own", is where the page is described; `apps/viewer/views/kinematic.js` is the
page.

## A callout is a zone

Since 2026-12-01 (handoff `a_callout_or_a_fit_is_a_zone_on_a_features_freedoms`;
rows S4, S5 and S6 of `docs/SCOPE_end_stop_feature_solver.md`),
`tolerance_stack/zone_rules.py` reads what an edge says and returns the zone it
is on one feature's freedoms (`tolerance_stack/feature_dof.py`): on which
feature, held from what (a node, a datum frame, the other end of a fit), sized,
in the feature's frame from the frames projection, with its citation carried
through unchanged and its confidence. Or it returns a gap and its reason. It
writes nothing and adds nothing up; the propagation reads it.

`zone_rules.RULES` is the definition and `tests/test_zone_rules.py` pairs this
table against it, row for row:

| Rule | The edge is | Bounds | Zone | Size | Needs |
|---|---|---|---|---|---|
| `plus_minus` | a ± dimension from one face to another on one part | the far face, from the near one | `slab` | the band's half-width | the far face's footprint |
| `general_profile` | a general profile note standing in for a ± | the far face, from the near one | `slab` | half the note's width | the far face's footprint |
| `position` | a position callout on a bore or a boss | its axis, from the datum frame | `axis_tube` | the callout's diameter | the feature's length |
| `face_orientation` | perpendicularity or parallelism of a face | the face's tilts | `orientation` | the callout's width | the face's footprint |
| `axis_orientation` | perpendicularity or parallelism of an axis; the lower segment of a composite position | the axis's tilts | `axis_orientation` | the callout's diameter | the feature's length |
| `flatness` | flatness of a seat | the face, along its normal | `band` | half the callout | nothing: it does not tilt (a decision, printed on the row) |
| `link_length` | a centre-to-centre length of a link | the length, along the line between the centres | `band` | the band's half-width | the two centres |
| `seat` | a seat: `planar`, or a shared mating surface | nothing: it holds the normal shift and both tilts | `none` | — | — |
| `pin_in_bore` | `pin_in_bore`, `clearance`, `transition_fit` | the pin's axis in the bore | `axis_tube` | the largest diametral clearance, bore max less pin min, from the two cited diameters; held if that is not positive | the engaged length |
| `press_fit` | `press_fit` | nothing | `none` | — | — |
| `spherical` | `spherical` | the ball's centre in its race | `ball` | the bearing's radial play from its sheet, else a gap | nothing |
| `fastener_pattern` | `fastener_pattern` | the part's turn about the pattern's axis | `turn` | half the largest diametral clearance over the pattern's radius | the pattern's radius |
| `cylindrical_slide` | `cylindrical_slide` (the plate on its two guide rings) | the slide's axis: the line through the two rings' middles | `axis_two_points` | half the largest diametral clearance at each ring | the span between the two rings' middles: the bushing tipping term |
| `two_supports` | a position or a fit on a bore in two coaxial pieces (a shaft held at two places by one part) | the shaft's axis: the line through the two pieces' middles | `axis_two_points` | half the callout's diameter, or half the largest diametral clearance, at each piece | the span between the two pieces' middles |
| `support_shift` | a position on a bore, or a fit, at one support of a shaft held at two places by two parts | the support's point across the shaft's axis; the propagation draws the line through the two supports | `disk` | half the callout's diameter, or half the largest diametral clearance | nothing: the support's own tilt is not used |
| `ruled_zero` | a structural edge, or a fit, Jeff ruled zero where no sheet prints one: a 0 / 0 / 0 dimension, confidence `ruled`, no callout | nothing: it holds every freedom of the far feature | `none` | — | — |
| `ruled_band` | a structural edge from an axis to an axis carrying a band Jeff ruled where no sheet prints one as a callout: a derivation over a sheet's cells, confidence `ruled`, no callout | the far axis's centre across the near one: no tilt | `disk` | the band's half-width | nothing |
| `profile_radial` | a profile of a surface of revolution to the axis it turns about, which Jeff ruled a radial band (a race its balls make radial contact on) | the far feature's centre across the near axis: no tilt | `disk` | half the profile's width | the far feature's axis on the near one |
| `square_to_bore` | an edge from a bore to a face square to it, carrying the face's perpendicularity to that bore | the face's tilts, from the bore: no shift (the edge places nothing along the bore) | `orientation` | the callout's width | the face's footprint |
| `straightness_per_length` | a straightness a fastener's sheet prints per inch of length, between two places on its shank | the far place's axis across it, from the near place's | `disk` | the rate times the shank length the two places span (capped at a printed overall), half of it for an indicator reading, all of it for a line element | the two places' measured spans, on one occurrence |

**What an edge says.** A structural edge's kind comes from a field where one
exists (`source_ref.note_number` makes it a general profile note) and otherwise
from its `source_ref.callout` text, by the explicit patterns in
`zone_rules.CALLOUT_PATTERNS`. The reader returns every statement the text makes
— the number, the band's two sides, `Ø`, the modifier, the datum letters, the
segment of a composite frame — or quotes what it could not read.
`kind` on a callout statement is one of `size | plus_minus | general_profile | basic | datum | position | perpendicularity | parallelism | flatness | profile | angularity | straightness | circularity | cylindricity | concentricity | symmetry | runout`.
A callout that states two things yields two statements. A diameter's own band
(`size`), a basic and a datum label bound nothing on the edge (`no_zone`); the
fit at that feature reads the diameter. Two zones on one feature bound one
deviation and are never added. Where the pair has a pinned intersection
(`feature_dof.INTERSECTIONS`: a position and its composite lower segment on one
axis, since 2026-12-02) the position's row is the one zone both are at once,
`axis_tube_and_orientation`, and the lower segment's statement is `no_zone`
naming it. Its worst case is a weighted Fermat point, solved exactly and pinned
against a brute force (`tests/test_feature_dof.py`). A face's ± and its
orientation (∥ or ⊥ to a datum) are such a pair too, since 2026-12-12
(`slab_and_orientation`): the face's tilt is bounded by the tighter of the two
and its shift by what the slab leaves, one zone pinned the same way. They pair
on one callout, or on two edges that both run from the same face to it -- the
orientation's datum is then the face the ± is measured from, so both bound one
relative tilt; the ±'s row takes the intersection and the orientation's row is
`no_zone` naming it. An orientation from another face bounds the tilt against
that face, not this one: the slab stands, and its row says so. Any other pair is
returned as two rows, each flagged with the other.

**A profile Jeff ruled radial is a disk** (2026-12-12). The blade's inboard
bearing has slot-loaded balls that roll up the root fitting's fillet and run in
the outer race's groove; Jeff ruled the fillet's profile to its axis a radial
band, "a pure radial contact" (2026-12-02), and the outer race's raceway is read
the same way by extension, as the fillet's mate. A profile on an edge from an axis to
a cylinder-framed surface about it, whose sheet, width and datums
`zone_rules.RADIAL_PROFILE_RULINGS` names, is `profile_radial`: the far surface's
centre within half the profile's width across the axis, no tilt -- the reading
`ruled_band` gives an axis from an axis. The other profile frames stacked on the
same callout are `no_zone`: one to more datums is wider across the axis, one to
none bounds form. A far frame that is not about the near axis (`zone_rules.COAXIAL_TOLERANCES`)
is a `frame_off_axis` gap (not `no_frame`: it is bound, and only a corrected binding mends it) with the miss in its detail, never a disk in the wrong place.

**A shaft held at two places takes its axis from both** (2026-12-02, Jeff's
note on the double-shear joints: "model the pin/shaft/blade root axis as a line
passing through two points"). A pin through two tabs, a bolt through a lug's
two bushings, a plate on its two guide rings: the shaft's axis is the line
through one point at each support, and each support's own tilt over its own
short length is not used. Each point moves across the axis within half the
support's position zone (its shift alone) or half the fit's diametral
clearance there (`feature_dof.AxisTwoPoints`); a joint at fraction `s` of the
span moves by `(1 - s)` of the first point's motion and `s` of the second's,
so a joint between the supports moves less than either and one overhung past
them more. Each edge is its own row on the points it moves -- a position zone
is one row, a fit's clearance another -- and `fold()` sums them, so the worst
case is the handoff's sum over the two points of radius times that point's
gradient. Where the two supports are one bore in two pieces (the pitch arm's
link bore through both tabs, its clocking holes) the row is `two_supports`.
Where they are two parts (a lug's flanged bushing and the straight bushing
across from it) the bore and the fit at each are `support_shift`, and the
propagation draws the line. The point is the middle of each support
(`zone_rules.SUPPORT_POINT`); Jeff also named the supports' edges, and
`zone_rules.two_support_points` reads all three. Whole holes of one mesh on
one axis are one cylinder in pieces (`feature_geometry.COAXIAL_TOLERANCES`).
A `fastener_pattern` fit whose holes are one cylinder in two pieces (the pitch
arm's two clocking holes, either side of the pitch axis, since 2026-12-04) has
no pattern radius to read; it is read as `two_supports`, half the clearance at
each piece, which turns the part by about the clearance over the span. Where its
holes are neither a pattern nor two pieces, the gap's detail says which they are.

**A value Jeff ruled is read as ruled** (2026-12-04). A structural edge whose
citation is `ruled` and quotes no callout (the SOP's Step 5c, "A ruling") has
no text to take a kind from. A band of zero on both sides is `ruled_zero`: the
far feature held in every freedom, counted and printed with the ruling as its
citation and `ruled` as its confidence. A ruled band that is not zero, on an
edge from an axis to an axis, is `ruled_band` (2026-12-11): the far axis's
centre within the band's half-width across the near one, a disk with no tilt --
the outboard bearing's bore from its outside, MS27642-52's eccentricities read
as MIL-B-7949E 4.5.2 defines them (an indicator's variation over a turn, twice
the offset) plus half its radial internal clearance. Any other ruled band stays
a `no_ruled_rule` gap that says so (a distinct reason since 2026-12-10: the band
waits on a rule, not on a drawing, so the study page counts it as being built).

**A footprint is the points the face reaches** (2026-12-02). The frames
projection writes a disc or a ring as round, with its outer radius, and a
rectangle only for a face that reaches the rectangle's four corners
(`feature_geometry.FOOTPRINT_TOLERANCES`). Any other face has no footprint, and
a zone on it is a `no_footprint` gap that says how far a corner is off the face,
never the bounding box that would understate its tilt.

**A ring with cut-outs is round at its smallest reach** (2026-12-09). A face
whose hull lies on one circle, with wedges wider than a round rim allows left
empty, is round with a `reach_radius`: the inscribed radius of its hull about
the rim's centre, the chord across its widest gap (the gas-spring mount's base
face: R 117.7 against 128.5 outer). A disc of that radius lies inside the hull,
whose reach in every direction is the face's own, so a tilt bounded over it is
overstated by at most outer over reach and never understated; on a closed ring
it is the outer radius. A stop's contact reads the same radius.

**A rectangle is a footprint at its smallest reach** (2026-12-11). Any other
face that misses its rectangle's corners -- a rectangle with rounded corners,
or a shape that is no rectangle at all -- is the same rectangle scaled about
its centre until every corner is on its hull (`reach_scale`; the tangential
lug seat, 23.14 x 19.47 with its corners rounded). That rectangle lies inside
the hull and the hull inside the full rectangle, so a tilt bounded over it is
overstated by at most `1 / reach_scale` and never understated. The frames
projection keeps the full rectangle as `bounding_half_extents`.

**A straightness per inch is a band over the length it spans** (2026-12-09).
NAS8703, NAS6304 and NAS1153 print shank straightness as a rate per inch of
length, never a band. An edge between two places on one shank carries the rate
as `per_length` (the characteristic, the rate, how the sheet reads it, a
printed overall cap, its citation) in place of a dimension. The band is the
rate times the length the two places span end to end along the far place's
axis -- each place's measured span, or its bore's for a shank framed from its
bore -- read off the model's frames on the occurrence it poses. Where both
places are in the same number of pieces (two bolts on one line, 2026-12-11),
each piece of the far place pairs with the nearest piece of the near place
along the axis, one shank per pair, and the longest pair's span is the length. The far place's
centre moves across its axis within half the band where the sheet reads it on
an indicator (FIM, TIR: twice the axis's offset), all of it where it bounds the
shank's line elements, and does not tilt. Two places on another occurrence, or
in pieces of different counts, are a `no_length` gap.

**An edge from a bore to a face square to it** (2026-12-09). Where an edge
runs from a bore to a face and its callout holds the face square to something,
the perpendicularity is the face's two tilts over its footprint, held from the
bore (`square_to_bore`). A `±` on the same callout is a size of another feature
and a position with no `Ø` places the face from its datums: neither is moved
onto the edge, and each reads `no_zone` saying what it bounds instead.

**What a fit says.** A gap edge's `interface` picks its row. Its two diameters
are each end node's `size`, a dimension with its own citation; the clearance is
a two-term `fold()`. Which end is the pin is the node's declared `fit_role`
(`topology.FIT_ROLES`, since 2026-12-11), else read off the node's id
(`zone_rules.PIN_MARKS`, `HOLE_MARKS`): two holes means the part between them
is not in the model, a gap. The role is declared where the id misreads it --
a shared id cannot be renamed (the pitch plate's pilot boss keeps v1's
`pitch_plate_spindle_bore_axis`), and a seat or an inboard race carries no
mark. A fit Jeff ruled zero on the edge itself (a 0 / 0 / 0 dimension,
confidence `ruled`, no callout: the inboard race's balls on their raceway) is
`ruled_zero` whatever its ends' diameters say. An engaged length is the overlap of the two
cylinders' measured spans along the hole's axis, and the tube's origin is the
overlap's middle. A pin framed from its bore across the fit itself (a bolt with
no mesh) takes the bore's span, and the row says so: a pin is at least as long
as the hole it passes through. Any other side with no measured span is a gap,
never a stand-in. A
press fit whose two cited bands could clear says so on its row.

**A compound joint gives each fit the freedoms it holds.** Where two parts meet
at a seat, a pilot and a fastener pattern (`zone_rules.JOINT_SHAPES`), the seat
holds the normal shift and both tilts, the pilot the two shifts across its
axis, and the pattern the turn about the seat's normal. The pilot is then a
`disk`, its tube with the tilts held, and needs no engaged length. A seat and a
pilot, or a seat and a pattern, reduce the same way. The shapes are keyed on
how many of each interface there are, so a second pilot is flagged and never
reduced as the first. Any other set of interfaces between two parts is
returned unreduced and flagged on the fit.

**A part held by several** (2026-12-02, Jeff's ruling that the plate's flanged
bushings and the swaged races are press fits). Which of a part's interfaces
hold it, and in which freedoms, is one rule per shape (`zone_rules.HELD_SHAPES`,
each tested on the model's part that is that shape), read over its interfaces
with the parts nearer the root and in this order:

| Shape | The part is held by | Each keeps |
|---|---|---|
| `press` | a press fit, whatever else is there: a seat or a clamp on the same part adds none | the press, every freedom |
| `seat_pilot_pattern`, `seat_pilot`, `seat_pattern` | a compound joint with one part; its other interfaces are it holding others | as above |
| `clamped` | two faces it is clamped between, and a pilot on a third part (its bolt) | each face the normal shift and both tilts, the pilot the two shifts |
| `clamped_one_floating` | the same clamp, where one face's part is held along the bolt by nothing but the clamp | the held face the normal shift and both tilts, the floating face nothing: it follows the part, and its part slides along the bolt with it |
| `seated_and_located` | a seat on one part, and a pilot and a pattern on another | as above |
| `two_supports` | two pilots on two parts, the part the pin of both: a shaft held at two places | each pilot the two shifts across the axis at its own support |
| `two_patterns` | a fastener pattern on each of two parts: the clocking bolts | it rides the side the deviation moves; the side it leaves contributes nothing |

A clamp has one floating face (2026-12-09, Jeff's "held by them" read with
which face gives way) when exactly one of its two faces is on a part held along
the bolt by something else -- a press fit or a seat; a part in no shape, such as
a straight bushing held by its transition fit alone, is not. The tangential
link's flange is pressed into the plate and its straight bushing slides, so the
flange's thickness moves the race and the bushing follows along the bolt. Two
faces held, or neither, stays `clamped`, and a deviation that moves one and not
the other still stops (`faces_disagree`).

An interface one part's shape takes as holding it does not hold the part on its
other side: a race clamped on its bolt is held by the bolt, never the bolt by
the race. A part whose interfaces are none of these is not reduced; two pilots
that are not a shaft's two supports (a bushing in a bore with a bolt through
it) are flagged as such.

A gap's reason is one of `no_value | no_callout_text | no_ruled_rule | unread_callout | no_rule | class_mismatch | no_frame | no_mesh | frame_off_axis | no_footprint | no_length | no_diameter | no_pin | no_engagement | no_play | no_pattern_radius | no_ring_span`.

**Out, by name** (the scope's O1 to O3, each Jeff's to pull in). A datum
feature's own form error moving the frame the other callouts hang from: the
datum letters are carried on the zone and nothing more is read from them,
beyond the seat, pilot and pattern order above. Bonus tolerance from Ⓜ or Ⓛ:
the zone is the stated size and the modifier is printed on the row. Profile of
a surface that is not a plane, a cylinder or a sphere, and any profile frame
that is not a general note standing in for a ± and not one Jeff ruled radial
(`profile_radial`, above): a gap (`no_rule`).

## A deviation reaches every joint on its body

Since 2026-12-01 (handoff `a_features_deviation_reaches_every_joint_on_its_body`;
row S7 and the first half of S13 of `docs/SCOPE_end_stop_feature_solver.md`),
`tolerance_stack/body_propagation.py` takes each zone the rule table gives and
derives the measure per unit of each of the feature's freedoms, and
`scripts/build_feature_sensitivities.py` writes them, per edge of the end-stop
study and its axial stacks and per stop, to
`data/projections/feature-geometry/sensitivities.json`, beside the first cut's
hand-attached coefficient for the same edge. The rows are not folded into a
total; the study composed from them is the next link.

**The joints of a body** are the sweep's own parameters (`geometry.features[]`):
each names its joint, its body and the model node it is. A ball joint's body
side is the ball at the far end of the `spherical` fit from the sphere centre
linkage names. The parameters are in each body's own frame -- the blade's is the
assembly frame at 0 degrees pitch -- and the frames projection is at the
as-modelled pose, so each body's map from one to the other is read off the
sweep (a joint's own value against its world position carried back through its
body's pose), never typed in.

**Which joints an edge moves.** Inside a body, features are nodes and the
edges inside it (dimensions, fits, shared seats) connect them. Each body has a
root; the edge's end farther from it moves, by the zone's deviation or, where
the root lies on the bounded feature's side, by its inverse. A fit's moving end
is the one whose part the fit holds, where it holds one (a race on its bolt
moves on the bolt), and a dimension measured from a face its part is held by
moves its other end (the upper piston head's thickness, from the face it seats
on, moves its step face). What moves with that end is what it dominates:
everything no path from the root reaches without passing through it. A loop
wholly beyond it moves as one. Of the dimension's own part, a path through a
part it holds does not count (2026-12-09): the piston heads sit on the body's
shoulder and pilot on its boss, so a path from the boss through a head does not
place the shoulder, and the body's 113.67 from its flange to its top face moves
the shoulder 5.00 below the top, and the heads with it. A part reached from both the moved and the still side moves
by what holds it (the shapes above), holders first: the deviation projected
onto the freedoms its moved holding members keep, at the point where the
pilot's axis crosses the seat's plane (midway between the two faces of a
clamp). A shaft held at two supports moves by the line through them: each
support's point by its own member's motion across the axis, still where that
member did not move, and the shaft turns by their difference over the span.
A support with no frame stops the row naming what is not bound, and so does a
part held by two pilots that are not one line's, or by two members of one
freedom that the deviation moves apart, saying which parts hold what. A
dimension to a feature that is how its own part is held -- the pitch arm's
clocking holes, its pattern on the blade root -- leaves the feature where its
holders put it and moves the part by the inverse, in the freedoms that member
keeps, and every part that part holds -- wholly, or through one member of
several, as the upper piston head seats on the lower and is located on the
body -- moves by its own holding. An axial stack's edge borrowed from v1
is propagated in v2's graph where v2 carries the same edge between the same
features; where neither model's graph reaches the feature from its body's root,
the row says so (v1 draws the piston body with no interface to the plate; since
2026-12-09 the feather stop's chain is v2's own and nothing borrowed is left
unreached).

**Each stop is a contact between two faces** (2026-12-03, scope row S9). At a
stop the plate is held along its slide by the contact, not by the driver: a
face of the base and a face of the plate, read off the study (the last chain of
the stop's axial stack that meets the two bodies: the gap it closes, or the
node where it crosses from one to the other). A deviation that moves either
face, or the slide, closes the ring's centre along the plate's approach by its
shift, and tilts one face against the other; the faces then meet first at the
outer rim of the two rings' overlap, on the side the tilt raises, so the plate
moves by the closure less the radius times the relative tilt, and the measure
by the driver's sensitivity times that. The slide re-poses the plate: a tilt
the two faces share through it (the mount tilting the rings and the stop face
together) closes the ring by its shift alone. The worst case over the zone is
a closed form (`feature_dof.contact_worst_case`), pinned against a brute force
over the ring; on a face no larger than the ring it meets, a slab's shift
reaches further than its tilt, so the stop rows read the first cut's numbers.

**The roots are a decision, and the sweep says where it matters.** Moving every
joint of one body by one rigid motion changes the measure by nothing --
except the turn about the assembly X axis on the base and on the blade, worth a
degree per degree, because blade pitch is the blade's turn about that axis read
against the base. So the base's root is the hub's spindle axis (the assembly
frame) and the blade's the boss the pitch arm sits on (216332's datum B, since
2026-12-11; until then the joint node that is now two bearings); the pitch
plate's is immaterial. The residuals are written into the projection per body
per stop.

**A joint drawn as a line through two supports** (2026-12-11, Jeff's
two-support rule of 2026-12-02 applied to the blade root: "two separate
bearings that ride on separate seats on different metallic inserts on the
blade"). Where a sweep joint between two bodies names a node the model does not
draw, and the model holds the two bodies by exactly two radial fits between
them, those fits are the joint's supports (`body_propagation.joint_lines`):
the blade's hinge on the KP52BFS428 outboard bearing and on the inboard race.
Its axis is the line through the two supports' points on both bodies, each
point the first frame on the posed occurrence among the fit's hole, its pin,
and -- where the hole's part is pressed into a bore -- that part's outside and
the bore (`line_support_carriers`). Each body's side of the joint moves as that
line does when the body's carriers move, exactly as a shaft held at two places
does: a support's shift moves the joint by its fraction along the span, the
axis turning by the difference over the span. So each bearing fit is a fit
between two bodies whose play moves the joint on the blade's side through the
line (the slide's reading, once per bearing), and every feature that carries a
support reads a position as the support's shift alone (`support_shift`). The
line's points, span and carriers are written into the projection
(`joint_lines`). A support with no frame on the posed occurrence stops a row
that moves a carrier (`unframed_support`).

**A bore placed from two datums moves per datum** (2026-12-11). 212966-006
places each blade bore ⌖ Ø0.10Ⓛ A B C, written as two edges of one callout,
from A (the seat face) and from B (the main bearing bore). Each bore is then
reached from both, so graph domination cannot say which dimension moves it.
For the features that carry a joint line's support, each such dimension moves
its feature in what its datum places (`datum_share`): a plane what moves the
feature along its normal, an axis what moves it across. The two shares add
back to the whole, less the turn about the feature's own axis. A datum that
moves carries the features it places in its own share -- dropping first what
leaves the datum where it is, a plane's slide in itself and an axis's turn
about itself (a clocking is a third datum's) -- and what only those features
hold moves with them. A datum is never moved by the inverse of what it places
(the mount's fastener holes, ⌖ from B, move the holes). The lugs and the
mount's attachment bore are written the same way but are one study row each,
carrying the whole band on one edge, and keep that reading.

**Bolts carry the joint they make** (2026-12-11). A clocking joint whose two
hole sets the same bolts pass through (the arm's holes and the root's, a part
held `two_patterns`) is carried by them: where the deviation moves the bolts'
place in one part's holes -- their clearance in the other part's holes, or
their bend between the two -- that part follows them through the joint, in
the freedom its pattern member keeps. A per-inch straightness between two
places each in two pieces (two bolts on one line) is read at each piece, each
bolt bowing on its own, so the far place is the line through its pieces.

**A fit that holds another part on the root's part** moves that part on the
root, never the root (2026-12-11): the pitch arm's bore on the boss.

**A pattern held only in its clocking is a gap, never a quiet zero**
(2026-12-12). Where a part is held by a seat, a pilot and a fastener pattern,
the pattern member keeps nothing but the turn about its axis. A position on
one of its holes is a tube with no turn among its freedoms, so it reaches
nothing that joint lets through and would derive zero, though what the callout
bounds there is the clocking, from its third datum (the mount's ⌖ Ø0.10Ⓜ A B C
on the hub, sheet 6). No rule reads a pattern's clocking from a position, so the
row is `no_clocking_rule`, its detail naming the datum and whether the model draws it
(`body_propagation.unread_clocking`).

**A link is its length.** A feature on a link moves one of its ball centres;
only the motion along the line between the centres counts, through the sweep's
`<joint>.length` sensitivity. A ball's radial play enters the same way, as the
ball's offset along that line.

A propagation gap's reason is one of `no_body | other_occurrence | unresolved_loop | no_joint_frame | no_link_end | held_by_the_feature | second_pilot | faces_disagree | unframed_support | unreached | unframed_contact | contact_no_closed_form | no_clocking_rule`;
a zone's own gap keeps its word from the table above.

Past the zone, the arithmetic claims first order and nothing more. What breaks
it is how far the joint moves, not how far the feature tilts: a row whose worst
deviation moves a joint more than `body_propagation.FIRST_ORDER_TRAVEL`
millimetres says so, with the tilt's magnitude, rather than printing its number
as if it were good. The threshold was read off linkage's re-solve of six study
rows (the constant's comment says what it was measured on).

A derived row's qualifier is one of `held | locates_no_joint | past_first_order | first_order`:
a fit that allows nothing, a feature that moves no joint the sweep
differentiates by, nor either face of a stop or the slide it is held along, a number past
first order, or one the composed study may fold. The projection's summary
counts the derived edges by it.

---

## What v0 cannot do

Found by building L2 against Jeff's own end-stop workbook, and recorded here
rather than in a lesson because they are schema findings, not session notes.
Swept 2026-09-08 (handoff `topology_schema_v1`, deliverable 5) per that
handoff's instruction: none may be silently dropped, so each of the four is
either closed or re-fenced with a dated note below, rather than left as it was
written on 2026-08-31.

1. **A weight computed from `properties`.** The workbook applies a diameter-MMC
   weighting factor built from two blade-root radii to three of its rows. One
   ratio per edge cannot express it. This is what the next `TRANSFORM_KINDS`
   word probably is. **Still open, re-fenced 2026-09-08**: this schema pass adds
   no new `TRANSFORM_KINDS` word, because no committed study needs one yet —
   the three affected rows are still `kind: "assumed"` placeholders, so there is
   no real weighting formula in the tree to design the fourth word against.
2. **A contributor that is not a chain edge.** The workbook's *largest* single
   angular contributor is gas-spring bushing tipping backlash — a radial
   clearance acting over two lever arms. No axial chain carries it. **Still
   open, re-fenced 2026-09-08**: unchanged for the same reason as gap 1 — no
   edge/node shape for "a clearance acting over two lever arms, not along an
   axial chain" was designed this session, because doing so well needs a real
   sourced value to design against, not the placeholder that is there today.
   **Expressible since 2026-10-16** (a kinematic study, above): a `disk`
   contributor on the plate slide's axis components, read from the sweep's
   Jacobian. Still open in the sense that matters — no clearance band is cited.
3. **Load cases.** The ring-gear branch participates cyclically and follows
   along for pure collective. Today that distinction lives entirely in which
   edges a human puts in a `selection`, unlabelled. If it needs a name, a
   study-level `configuration` block (the stack schema already has one on
   checks) is the cheap shape. **Closed 2026-09-08**: `Study.configuration`, a
   free-form descriptive block nothing in `traverse()`/`summarize()` reads —
   see "A study, in outline", above. `study_pitch_system_gas_spring_branch.json`
   is the worked example, naming its own load case (`"collective"`) and stating
   in prose that which of it and the pitch-link path binds is still the
   mechanics question this tool does not answer.
4. **Position-dependent transforms**, named and deferred by the brief:
   pitch-link swing-angle change, tangential/anti-rotation link effects. The
   `properties` bag is where their inputs will go; nothing reads it yet, which is
   deliberate — the extension point exists so arriving at the real thing is an
   added reader rather than a schema break. **Still open, re-fenced 2026-09-08**:
   deferred by the brief on the same terms; this schema pass touches
   `Transform.properties` in no way, and the extension point remains exactly
   where it was. **Closed 2026-10-16 for a mechanism with a published sweep**:
   a kinematic study (above) reads the position-dependent sensitivity point by
   point from the solver's own Jacobian. `Transform.properties` is still read
   by nothing; the sensitivity arrived as a cited artifact instead.

Extensibility the brief names and this version does not build: edge
stiffness/strength/mass. Same bag, same rule.

**A fifth item, found by this schema pass rather than by building L2**: a check
whose terms combine several named term lists (a stack's `path`-referencing
checks) has no topology equivalent — see "A study, in outline"'s
path-referencing-checks paragraph, above, for the finding and why it is fenced
rather than closed.

**A sixth item, found by the 2026-10-26 fold**: one joint at two
granularities. The pitch-system half drew a joint as one mating interface; the
linkage half draws the same joint as an interface on each part and a `gap`
between them. A chain crosses a gap only if the gap carries a value, so the fold
gave the two pitch-link joints an `assumed` zero — the assumption the old
document made silently, now a listed term — and left the other joints where both
shapes stand side by side (the gas-spring joint at the plate, the blade root in
the hub, the gas-spring mount on the hub or on the tangential-link mount)
unreconciled: which shape is right for each is a modelling question, not an id
merge.
`ISSUE_20261026_the_pitch_system_half_and_the_linkage_half_model_joints_twice.md`.
