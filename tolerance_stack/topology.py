"""Tolerance **topology**: interfaces as nodes, dimensions and gaps as edges.

The third archetype's data model, added 2026-08-31 by handoff
``dag_topology_format`` from the locked brief
``dispatch/docs/strategy/HANDOFF_20260831_tolstack_dag_strategy.md``. Jeff's
statement of the model, which every decision below serves:

    nodes = mating surfaces/interfaces; edges = either **structural dimensions**
    (connecting two interfaces on the same physical part) or **gaps**
    (interfaces between parts). Summing a stack = applying transforms and
    summing the elements along a chain between two locations; a full analysis =
    multiple **studies** that each lasso a different portion of one global
    topology.

Not a solver -- read this before adding anything
------------------------------------------------

Parallel load paths are statically redundant. **Which path binds is a mechanics
question this module does not answer and must never guess at.** A study is a
*human-lassoed* subset of one topology; the code's whole job is to order that
selection, apply the declared transforms, and hand the result to the one
:func:`~tolerance_stack.stack.fold`. So:

* a selection that reaches a branch point with two unconsumed edges raises
  :class:`BranchAmbiguity`, naming the node and both candidates. It does not
  pick the shorter one, the first one, or the stiffer one.
* a selection whose edges do not form a single chain between the study's two
  endpoints raises :class:`BrokenChain`. It does not path-find the missing
  edges into place.
* nothing here reads ``properties`` (see :class:`Transform`), computes a
  stiffness, or resolves a redundancy.

If a future layer wants to *propose* a binding path, it belongs above this
module and it writes a study document a human then owns. Constraint solving is
out of scope by decision, not by omission.

One ``fold()``, still
---------------------

A study's total is :func:`~tolerance_stack.stack.fold` over
:class:`~tolerance_stack.stack.Term` objects, exactly like a stack's path or
check. The two things a traversal produces map onto ``Term``'s two existing
fields and introduce no third:

* **direction** -> ``sign``. An edge traversed from its ``from`` node to its
  ``to`` node enters ``+1``; against its own orientation, ``-1``. That is the
  same one-place-a-sign-can-be-wrong property ARCHITECTURE.md's "Why one
  ``fold()``" argues for, and it is now *derived from the graph* rather than
  authored, which is the one arithmetic thing this archetype makes safer.
* **transform** -> ``coefficient``. A transform's ``ratio`` is a positive
  magnitude and nothing else, so it is a per-term weight of exactly the kind
  ``hub_bearing_thermal_stack`` established on 2026-08-05 (a diametral 2, a
  thermal ``1 + dT*alpha``, a stiffness split ``k``). No element values are
  combined here. See ARCHITECTURE.md, "Where computation may live".

```claim
metric: one_fold_rule
exceptions: workbook_corner
```

Why edges carry a ``Dimension`` and not a ``StackElement``
----------------------------------------------------------

:class:`Dimension` is ``StackElement`` minus one field: ``role`` is optional
here instead of mandatory. Everything else -- the ``nominal``/``min``/``max``
lengths, ``lmc``/``mmc`` as transcribed, ``plus_minus``, ``hardware_ref``, and
above all the ``source_ref`` with its ``kind``/``confidence`` vocabularies --
is the same object, imported from ``stack.py``, not re-declared. That is the
brief's watch item honoured: the identity and citation vocabulary is *shared*,
so the 3D-annotation surface resolving a feature identity resolves the same keys
either tool cites.

``role`` had to give, because ``ELEMENT_ROLES`` is the **grip-stack** vocabulary
(``bushing``, ``washer``, ``clamped_member``, ``fastener``, ...) and a pitch
link's length or a gas-spring body height is none of those words. The two ways
out that were *not* taken:

* adding ``link``/``plate``/``piston`` to ``ELEMENT_ROLES`` -- that pollutes a
  vocabulary the SOP teaches to grip-stack authors, and the SOP is explicitly
  out of this handoff's scope;
* a second, parallel value shape with its own citation fields -- which is the
  vocabulary fork the brief's watch item exists to prevent.

What a topology edge does not need a ``role`` for is the thing ``role`` was
carrying: *which part this dimension belongs to* is now structural, read off the
edge's two nodes and their ``part``. A ``role`` that **is** one of
``ELEMENT_ROLES`` is still accepted and preserved -- a grip-stack element
re-expressed as an edge keeps its own word -- and validated against the same
tuple, so no third spelling of that vocabulary exists.

Where the value lives: inline, or a reference
---------------------------------------------

An edge may hold its dimension inline (``dimension``), or **reference an element
of a committed stack** (``dimension_ref``), which :func:`load_topology` resolves
out of the stack JSON at load time. The reference form is what makes the L1
proof mean something: ``topology_vpa_output_to_pitch_plate.json`` re-expresses
``stack_vpa_output_to_pitch_plate.json`` as a graph and holds **no copied
numbers at all**, so "the study's totals match the stack's published numbers" is
structural rather than a coincidence that could drift on the next edit.

An edge with *neither* is a **derived gap**: the quantity a study computes
(``shank_out`` -- how far the bolt's full shank protrudes past the clamped
stack). It is a first-class edge because it is a real interface pair, and it is
refused inside a study's ``selection``, because a study cannot sum the answer it
is being asked for.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from tolerance_stack.feature_geometry import FITTED_SURFACE_CLASSES
from tolerance_stack.stack import (
    ELEMENT_ROLES,
    CheckResult,
    Interval,
    SourceRef,
    StackElement,
    Term,
    fold,
    load_stack,
)

SCHEMA_TOPOLOGY = "joby.tolerance_stack/topology/v0"
SCHEMA_STUDY = "joby.tolerance_stack/study/v0"

#: What a node is. Both words name *a location on a part*; the difference is
#: whether a second part is there. **This tuple is the definition** -- the house
#: rule since ``three_field_vocabularies`` (2026-08-19) is that a field's domain
#: is a module-level constant the constructor reads, never an end-of-line comment
#: and never an inline literal. Paired against ``docs/DAG_TOPOLOGY.md`` by
#: ``tests/test_topology.py``.
#:
#: ``mating_surface`` = an interface where two parts touch, the brief's canonical
#: node, and it belongs to **both** of them (:attr:`Node.parts` has two entries).
#: ``datum_feature`` = a located feature on one part that nothing mates to -- the
#: end of a bolt's full-diameter shank (NAS6403 sheet 2 note (a)), a datum face, a
#: gear pitch line. A chain has to be able to *end* somewhere that is not a mate,
#: which is what the second word buys; a topology of nothing but
#: ``mating_surface`` cannot express "how far does the shank stick out".
#:
#: Both words are therefore **derivable** from ``len(parts)``, and so checkable:
#: :class:`Topology` refuses a node whose kind disagrees with its part list. The
#: word is carried anyway rather than derived silently, for the reason
#: :data:`EDGE_KINDS` is -- see the comment beside that check.
NODE_KINDS = ("mating_surface", "datum_feature")

#: The keys of a node's ``face``: which of its parts the bindable face is on,
#: and the surface class that face is (one of
#: :data:`~tolerance_stack.feature_geometry.FITTED_SURFACE_CLASSES`). Added
#: 2026-11-03 (handoff ``the_slide_joint_is_the_mounts_bushings_against_the_piston_body``)
#: because a rigid body's end was picked on whichever part its node named
#: first and classed by the words in its name: the pitch plate's "spindle bore"
#: is a broken pilot BOSS, and Jeff's pick lit the plate with no bore on it.
#: Optional; where it is declared, it -- not the name -- answers both
#: questions (``docs/DAG_TOPOLOGY.md``, "Which face an end is").
NODE_FACE_FIELDS = ("part", "surface")
#: Which end of a fit a one-part node is, where its id cannot say (added
#: 2026-12-11, handoff ``the_blade_root_is_a_line_through_its_two_bearings``):
#: the fit rule reads a declared ``fit_role`` before any mark in the id
#: (``zone_rules.PIN_MARKS``, ``HOLE_MARKS``). A shared id cannot be renamed --
#: the pitch plate's pilot boss keeps v1's ``pitch_plate_spindle_bore_axis``,
#: which names a bore -- and an inboard race or a seat carries no mark at all.
#: ``docs/DAG_TOPOLOGY.md``, "What a fit says".
FIT_ROLES = ("pin", "hole")
#: The two keys a node's ``size.library`` carries: the spec-library row the size is.
NODE_SIZE_LIBRARY_FIELDS = ("subject", "field")

#: What an edge is, and it is **checkable, not declarative**:
#:
#: * ``structural`` -- a dimension on ONE part, between two of that part's
#:   interfaces. It names its ``part``, and both endpoint nodes must list that
#:   part: a dimension cannot span two interfaces the part does not have.
#: * ``gap`` -- a distance between two interfaces that share **no** part. It
#:   names no part. (Two interfaces that do share one are a structural dimension
#:   on it, not a gap.)
#:
#: :class:`Topology` enforces all of that, so the word cannot disagree with the
#: graph it labels. This is the one place the brief's definition of an edge
#: becomes an invariant rather than a convention.
#:
#: Note what is *not* here: a hard face-to-face contact between two clamped
#: members is **one node**, not a zero-length gap edge. The interface is the
#: shared surface; a ``gap`` edge is for a distance across a clearance, which is
#: exactly the ``shank_out`` residual an L1 study computes.
EDGE_KINDS = ("structural", "gap")

#: How an edge's value enters a sum. ``ratio`` is the only arithmetic v0 has, and
#: the three words differ in what they *claim*, not in what they compute:
#:
#: * ``identity`` -- ratio 1.0, units unchanged. The default, and what makes
#:   every L1 chain fold to the numbers its stack already published.
#: * ``ratio`` -- a constant scalar within one unit (a lever arm, a 2:1 wedge).
#: * ``linear_to_rotary`` -- a constant sensitivity that converts a length into
#:   an angle. Units must differ; this is the word the pitch-arm coupling wears.
#:
#: Richer kinematics (a ratio that varies with position -- pitch-link swing
#: angle, the tangential/anti-rotation link effects the brief defers by name)
#: arrive as a fourth word plus a reader for :attr:`Transform.properties`. That
#: is why ``kind`` exists at all in a version where every transform is a
#: constant: the schema break is pre-paid.
TRANSFORM_KINDS = ("identity", "ratio", "linear_to_rotary")

#: What a rigid body is, added 2026-10-26 (handoff
#: ``pitch_system_folds_into_the_pitch_linkage_model``) so the topology can say
#: which parts move as one -- the grouping the linkage solver's sweeps already
#: name and the DAG has had no way to draw:
#:
#: * ``body`` -- a set of parts that move together: ground, the blade, the
#:   pitch plate. A part the mechanism does not place is a body of its own.
#: * ``link`` -- a two-force member between two bodies, its pose fixed by its
#:   two joint centres: the pitch link, the tangential link.
#:
#: A word, not a solver input: nothing here poses a body or reads ``kind``
#: to compute anything. Paired against ``docs/DAG_TOPOLOGY.md``, "Bodies".
BODY_KINDS = ("body", "link")

#: How the DAG's walk orders what the graph leaves open, added 2026-11-08
#: (handoff ``the_end_stop_model_names_its_datums_right_and_folds_its_riders``):
#:
#: * ``nearest_fork`` -- the default: a node's edges in document order, and
#:   the deferred edge whose fork is nearest walked next.
#: * ``authored`` -- the document's ``bodies[]`` order, and each body's
#:   ``parts`` order inside it, is the page's reading order.
#:
#: Read by ``scripts/build_topology_projection.py``'s ``serialize_topology``
#: alone, never by ``fold``. Paired against ``docs/DAG_TOPOLOGY.md``, "The
#: vocabularies".
WALK_ORDERS = ("nearest_fork", "authored")

#: What kind of contact a ``gap`` edge is, added 2026-10-26 (handoff
#: ``the_dag_draws_bodies_as_containers_and_joints_as_symbols``) so the DAG can
#: draw a joint as the contact it is rather than as one more dashed bar. Each
#: word is one symbol on the map (``VA.MAP_SYMBOLS``, ``apps/viewer/map.js``)
#: and one everyday word (``VA.INTERFACE_KIND_WORDS``, ``apps/viewer/topology.js``):
#:
#: * ``planar`` -- two flat faces across a clearance (two parallel bars).
#: * ``pin_in_bore`` -- a cylinder seated in a bore: a pin, a pressed race
#:   (a dot in a ring).
#: * ``spherical`` -- a ball joint: a rod end, a spherical bearing (ball in cup).
#: * ``cylindrical_slide`` -- a cylinder that slides along and turns in a bore
#:   (a dot in a ring, with a double-headed arrow).
#: * ``thread`` -- a threaded engagement (a short helix).
#: * ``clearance`` -- a distance across free space that no contact closes: an
#:   end-stop gap, a shank sticking out past a nut (two bars with a gap).
#: * ``revolute`` -- a journal that turns in a bore and does not slide: a
#:   bearing seat, a pivot; a reader's word for it is "rotary" (a dot in a
#:   ring, with a turning arrow round it). Added 2026-11-17 (handoff
#:   ``a_joint_says_what_kind_it_is``).
#: * ``fastener_pattern`` -- a ring of fasteners through matching holes; it
#:   fixes rotation about the joint's axis, the clocking (a ring of dots).
#:   Added 2026-11-17, with ``revolute``.
#: * ``press_fit`` -- a cylinder pressed into a bore, held by interference:
#:   a flanged bushing in its lug (a ring filled by its disc). Added
#:   2026-11-18 (handoff ``the_pitch_plate_is_an_assembly_with_its_bushings``).
#: * ``transition_fit`` -- a cylinder in a bore whose bands may close either
#:   way, so it can slide out until something holds it: a straight bushing
#:   in its lug (a disc in a ring, with a faint ring between). Added with
#:   ``press_fit``.
#:
#: Optional on a ``gap`` edge in v0 -- an edge that states none is drawn with
#: the plain dash and listed by the gap list as "contact kind not stated" --
#: and refused on a ``structural`` one, which is a dimension of one part and
#: touches nothing. A node two parts share may state one too
#: (:data:`SHARED_NODE_INTERFACES`); one that states none is a seat. A word,
#: never an input: nothing folds it. Paired against ``docs/DAG_TOPOLOGY.md``,
#: "Joint symbols"; the linkage solver's joint types map onto it in
#: ``tolerance_stack/kinematic.py``'s ``LINKAGE_JOINT_INTERFACES``.
INTERFACE_KINDS = ("planar", "pin_in_bore", "spherical", "cylindrical_slide",
                   "thread", "clearance", "revolute", "fastener_pattern",
                   "press_fit", "transition_fit")

#: The ``interface`` words a node two parts SHARE may state (2026-11-17,
#: handoff ``a_joint_says_what_kind_it_is``): the two parts touch there, so a
#: word for free space between them is refused. ``clearance`` is a distance
#: across free space, and ``planar`` is two flat faces across a clearance --
#: two flat faces that touch are the seat a shared node already is when it
#: states nothing, so ``planar`` would be a second spelling of the default.
#: A one-part node (a ``datum_feature``) states no interface at all. Paired
#: against ``docs/DAG_TOPOLOGY.md``, "The vocabularies".
SHARED_NODE_INTERFACES = tuple(k for k in INTERFACE_KINDS
                               if k not in ("planar", "clearance"))

#: What a form callout (flatness, straightness, circularity, cylindricity) on
#: an edge's dimension IS in the chain -- the rule Jeff gave 2026-10-26, stated
#: once in ``docs/SOP_TOLERANCE_STACK.md``, "A form callout":
#:
#: * ``element`` -- the callout is on a surface two components are attached to
#:   and nothing else in the chain bands it, so it is a linear element in its
#:   own right: a ``structural`` edge whose dimension is nominal 0, ``min`` and
#:   ``max`` at minus and plus half the callout's zone. It folds like any other
#:   dimension, because it is one.
#: * ``modifier`` -- the feature already carries a size band and the callout
#:   sits on one of its faces (``node``). Form within size can only TIGHTEN
#:   what the size band allows, so a zone wider than the band is refused. v0
#:   folds the size band unchanged: a modifier is display and gap list only.
FORM_KINDS = ("element", "modifier")


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------


#: Where forge declares the identity axes a tag may name. Read, never imported
#: and never copied: forge imports no sibling and no sibling imports forge, and a
#: second list of axis names is exactly the drift ``docs/DAG_TOPOLOGY.md``,
#: "Tags", refuses. A tree with no forge beside it validates nothing and says so.
FORGE_IDENTITY_PATH = Path(r"C:\workspace\forge\identity.toml")

#: The axis the lit-set rule's second dimming reason reads (``docs/DAG_TOPOLOGY.md``,
#: "Tags"). forge's file declares no such axis (``component``, ``purpose``,
#: ``phase`` at 2026-10-26): it is accepted here as **provisional** -- the only
#: axis the check lets through that forge does not declare -- until
#: ``docs/issues/ISSUE_20261026_forge_has_no_variant_axis.md`` is answered, at
#: which point this tuple empties or the word changes, here and nowhere else.
VARIANT_AXIS = "variant"
PROVISIONAL_AXES = (VARIANT_AXIS,)


def forge_axes(identity_path: str | Path | None = FORGE_IDENTITY_PATH
               ) -> Optional[Tuple[str, ...]]:
    """The axis names forge's ``identity.toml`` declares, or ``None`` if absent.

    ``None`` -- not an empty tuple -- is "forge is not here, nothing was
    checked", which callers must be able to tell from "forge declares no axes".
    """
    if identity_path is None or not Path(identity_path).is_file():
        return None
    import tomllib
    raw = tomllib.loads(Path(identity_path).read_text(encoding="utf-8"))
    return tuple(a["name"] for a in raw.get("axis", []))


def check_tags(tags: Dict[str, str], axes: Optional[Iterable[str]], owner: str,
               source: str | Path) -> None:
    """Refuse a tag on an axis forge does not declare; ``axes=None`` checks none."""
    if axes is None:
        return
    allowed = set(axes) | set(PROVISIONAL_AXES)
    for axis in tags:
        if axis not in allowed:
            raise TopologyError(
                f"{source}: {owner}: tag axis {axis!r} is not declared in forge's "
                f"identity.toml (declared: {sorted(set(axes))})")


def _clean_tags(owner: str, tags: Any) -> Dict[str, str]:
    """``{axis: value}`` with both halves non-empty strings, or a TopologyError."""
    if not isinstance(tags, dict):
        raise TopologyError(f"{owner}: tags must be an object {{axis: value}}")
    for axis, value in tags.items():
        if not axis or not isinstance(value, str) or not value:
            raise TopologyError(
                f"{owner}: tag {axis!r}: {value!r} -- one non-empty string value "
                f"per axis")
    return dict(tags)


class TopologyError(ValueError):
    """A topology document that does not describe a graph."""


class StudyError(ValueError):
    """A study that cannot be resolved against its topology."""


class BranchAmbiguity(StudyError):
    """The selection reaches a branch point without choosing a branch.

    The named error of this archetype. A study standing at a node with two
    unconsumed selected edges is a *human's* unfinished decision -- which load
    path binds -- and the tool's contract is to say so and stop.
    """


class BrokenChain(StudyError):
    """The selection is not a single chain between the study's two endpoints."""


class CycleDetected(StudyError):
    """The selection walks back onto a node the chain already passed through."""


class UnitMismatch(StudyError):
    """The selected edges' transforms do not agree on an output unit."""


# ---------------------------------------------------------------------------
# Parts, nodes
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Part:
    """One physical part -- the grouping a rail/swim-lane renderer colours by.

    Present so that ``structural`` vs ``gap`` is decidable (see
    :data:`EDGE_KINDS`) and so the viewer has a lane per part without inferring
    one. ``drawing``/``revision`` are the part's source-control identity where it
    has one; a part whose identity is *not* established says so in ``note``
    rather than borrowing a plausible drawing number.
    """

    id: str
    name: str
    drawing: Optional[str] = None
    revision: Optional[str] = None
    note: Optional[str] = None
    #: What a reader sees where the viewer shows the part (``name`` when absent).
    #: The drawing title block is authoritative for it; ``id`` stays a stable
    #: handle even where it names the wrong thing. ``naming_note`` records the
    #: crossing in one line (``docs/SOP_TOLERANCE_STACK.md``, "Names follow the
    #: drawing").
    display_name: Optional[str] = None
    naming_note: Optional[str] = None
    #: The one recorded assembly occurrence the 3D model draws this part at --
    #: an instance path joined with ``/``, in the mesh sidecar's own terms
    #: (``provenance.json`` ``extraction.instances[].instance_path``). ``None``
    #: keeps the every-occurrence rule. ``docs/ANNOTATION_SURFACE.md``, "Where
    #: a part is drawn".
    occurrence: Optional[str] = None
    #: The id of the part this one is a part *of* -- a bearing pressed into a
    #: link assembly names the assembly. A part with children is an
    #: assembly. Checked against the other parts in :class:`Topology`: the
    #: parent is declared and no part is its own ancestor. The parent may move
    #: with another body, or with none (2026-11-19: an assembly is what is
    #: built into what, a body what moves as one). Depth is not limited.
    #: ``docs/DAG_TOPOLOGY.md``, "Bodies".
    parent: Optional[str] = None

    def __post_init__(self) -> None:
        if self.occurrence is not None and (
                not isinstance(self.occurrence, str) or not self.occurrence.strip()):
            raise TopologyError(
                f"part {self.id!r}: occurrence must be an instance path, got "
                f"{self.occurrence!r}")
        if self.parent is not None and (
                not isinstance(self.parent, str) or not self.parent or self.parent == self.id):
            raise TopologyError(
                f"part {self.id!r}: parent names the assembly this part is in -- "
                f"another part's id -- got {self.parent!r}")

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Part":
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(**known)


@dataclass(frozen=True)
class Node:
    """One interface: a mating surface, or a located feature on a single part.

    ``parts`` is the interface's membership, **not** an owner: a mating surface
    is one surface belonging to the two parts that meet there, so it carries
    both ids, and that is what lets a structural edge assert "this dimension is
    on part X, between two of X's own interfaces".
    """

    id: str
    name: str
    parts: Tuple[str, ...] = ()      # 2 ids for a mate, 1 for a datum feature
    kind: str = "mating_surface"     # one of NODE_KINDS, above -- and checked
    source_ref: Optional[SourceRef] = None
    note: Optional[str] = None
    #: ``{part, surface}`` (:data:`NODE_FACE_FIELDS`): which part's face this
    #: interface is bound on, and its surface class. ``None`` = not declared.
    face: Optional[Dict[str, str]] = None
    #: The standard part the face belongs to where the node's part only holds
    #: it (a bushing in a bore): an id in
    #: ``docs/tolerance_stacks/hardware_entries.json``, the SOP's Step 4
    #: convention, resolved by ``tests/test_topology.py``.
    hardware_ref: Optional[str] = None
    #: The kind of joint a node two parts share is (one of
    #: :data:`SHARED_NODE_INTERFACES`), or ``None``: a seat, two faces
    #: together. Refused on a one-part node, which joins nothing.
    interface: Optional[str] = None
    #: A dimension of the feature itself (a bore's or a shank's diameter): the
    #: size the fit rule reads off each end of a fit. Loaded as a
    #: :class:`Dimension`; ``docs/DAG_TOPOLOGY.md``, "A node's own size".
    size: Optional["Dimension"] = None
    #: Which spec-library row the size is, ``{subject, field}``
    #: (:data:`NODE_SIZE_LIBRARY_FIELDS`), or ``None`` for a drawing value.
    #: ``Dimension`` has no such field, so it rides beside the size.
    size_library: Optional[Dict[str, str]] = None
    #: The reason no size is cited. Refused together with ``size``.
    size_gap: Optional[str] = None
    #: Which end of a fit this feature is (one of :data:`FIT_ROLES`), where the
    #: id's marks would misread it; ``None`` = the id decides. Refused on a
    #: node two parts share, which is no end of a fit.
    fit_role: Optional[str] = None

    def __post_init__(self) -> None:
        if self.fit_role is not None:
            if self.fit_role not in FIT_ROLES:
                raise TopologyError(
                    f"node {self.id!r}: fit_role must be one of {FIT_ROLES}, got "
                    f"{self.fit_role!r}")
            if len(tuple(self.parts)) != 1:
                raise TopologyError(
                    f"node {self.id!r}: fit_role on a node two parts share. A fit's "
                    f"end is a feature of one part")
        if self.size is not None and self.size_gap is not None:
            raise TopologyError(
                f"node {self.id!r}: carries both size and size_gap. A size is "
                f"cited or its absence is explained, never both")
        if self.size_library is not None:
            if self.size is None:
                raise TopologyError(
                    f"node {self.id!r}: size_library without a size")
            lib = self.size_library
            if not isinstance(lib, dict) or sorted(lib) != sorted(NODE_SIZE_LIBRARY_FIELDS):
                raise TopologyError(
                    f"node {self.id!r}: size.library must carry exactly "
                    f"{list(NODE_SIZE_LIBRARY_FIELDS)}, got {lib!r}")
            object.__setattr__(self, "size_library", dict(lib))
        if self.kind not in NODE_KINDS:
            raise TopologyError(
                f"node {self.id!r}: kind must be one of {NODE_KINDS}, got "
                f"{self.kind!r}")
        object.__setattr__(self, "parts", tuple(self.parts))
        if not self.parts:
            raise TopologyError(
                f"node {self.id!r}: an interface is on at least one part")
        if len(set(self.parts)) != len(self.parts):
            raise TopologyError(
                f"node {self.id!r}: parts {list(self.parts)} lists a part twice")
        expected = "mating_surface" if len(self.parts) == 2 else "datum_feature"
        if len(self.parts) > 2:
            raise TopologyError(
                f"node {self.id!r}: an interface joins at most two parts, got "
                f"{list(self.parts)}. Three parts meeting at one nominal surface "
                f"is two interfaces plus whatever dimension separates them; say "
                f"which two this one is.")
        if self.kind != expected:
            raise TopologyError(
                f"node {self.id!r}: kind {self.kind!r} disagrees with its parts "
                f"{list(self.parts)} -- {len(self.parts)} part(s) makes this a "
                f"{expected!r}")
        if self.interface is not None:
            if len(self.parts) != 2:
                raise TopologyError(
                    f"node {self.id!r}: interface {self.interface!r} on a node of "
                    f"one part. An interface is how two parts meet; this node is "
                    f"a feature of {self.parts[0]!r} alone")
            if self.interface not in SHARED_NODE_INTERFACES:
                raise TopologyError(
                    f"node {self.id!r}: interface on a node two parts share must "
                    f"be one of {SHARED_NODE_INTERFACES}, got {self.interface!r}. "
                    f"The parts touch there: two flat faces together are the seat "
                    f"a node that states nothing already is, and a clearance is "
                    f"a gap edge")
        if self.face is not None:
            self._check_face()

    @property
    def face_part(self) -> str:
        """The part whose face this interface is bound on: the declared
        ``face.part``, else the first part it names."""
        return self.face["part"] if self.face else self.parts[0]

    @property
    def face_surface(self) -> Optional[str]:
        """The declared surface class, or ``None`` (the name's words decide)."""
        return self.face["surface"] if self.face else None

    def _check_face(self) -> None:
        face = self.face
        if not isinstance(face, dict) or sorted(face) != sorted(NODE_FACE_FIELDS):
            raise TopologyError(
                f"node {self.id!r}: face must carry exactly {list(NODE_FACE_FIELDS)}, "
                f"got {face!r}")
        object.__setattr__(self, "face", dict(face))
        if face["part"] not in self.parts:
            raise TopologyError(
                f"node {self.id!r}: face is on part {face['part']!r}, which is not "
                f"one of the interface's parts {list(self.parts)}")
        if face["surface"] not in FITTED_SURFACE_CLASSES:
            raise TopologyError(
                f"node {self.id!r}: face surface must be one of "
                f"{FITTED_SURFACE_CLASSES}, got {face['surface']!r}")

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Node":
        d = dict(d)
        src = d.pop("source_ref", None)
        size = d.pop("size", None)
        library = None
        if size is not None:
            size = dict(size)
            library = size.pop("library", None)
        d.pop("size_library", None)
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(source_ref=SourceRef.from_dict(src) if src else None,
                   size=Dimension.from_dict(size) if size is not None else None,
                   size_library=library, **known)


@dataclass(frozen=True)
class Body:
    """A rigid set of parts -- what moves as one when the mechanism moves.

    Optional on a topology; when a document declares any, :class:`Topology`
    holds it to declaring them all: every part with no children in exactly
    one body, an assembly in the one body all its parts are in or in none,
    every body's parts declared. ``docs/DAG_TOPOLOGY.md``, "Bodies".
    """

    id: str
    name: str
    parts: Tuple[str, ...] = ()
    kind: str = "body"               # one of BODY_KINDS, above -- and checked
    note: Optional[str] = None
    tags: Dict[str, str] = field(default_factory=dict)  # {forge axis: value}
    #: The id of another body this one moves with. The two stay two bodies --
    #: a container each on the DAG, a stack's own edges between them -- and the
    #: 3D model poses this one's parts with that one's. Checked against the
    #: other bodies in :class:`Topology`. ``docs/DAG_TOPOLOGY.md``, "Bodies".
    rides_with: Optional[str] = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "tags", _clean_tags(f"body {self.id!r}", self.tags))
        if self.rides_with is not None and self.rides_with == self.id:
            raise TopologyError(f"body {self.id!r}: rides_with names the body itself")
        if self.kind not in BODY_KINDS:
            raise TopologyError(
                f"body {self.id!r}: kind must be one of {BODY_KINDS}, got "
                f"{self.kind!r}")
        object.__setattr__(self, "parts", tuple(self.parts))
        if not self.parts:
            raise TopologyError(f"body {self.id!r}: a body is at least one part")
        if len(set(self.parts)) != len(self.parts):
            raise TopologyError(
                f"body {self.id!r}: parts {list(self.parts)} lists a part twice")

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Body":
        missing = [k for k in ("id", "name") if not d.get(k)]
        if missing:
            raise TopologyError(
                f"body {d.get('id')!r} (parts {d.get('parts')!r}) has no "
                f"{' or '.join(missing)}; a body is named so a reader can tell "
                f"which one it is")
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(**known)


# ---------------------------------------------------------------------------
# The value an edge carries
# ---------------------------------------------------------------------------


@dataclass
class Form:
    """A form callout on a dimension: its zone as drawn, and what it is in the
    chain (:data:`FORM_KINDS`). ``zone`` is the number in the feature control
    frame (a flatness of 0.05 is ``zone`` 0.05). ``node`` is the face it is on,
    required on a ``modifier`` and one of the edge's two ends. Checked against
    its dimension and its edge by :func:`check_form`, from :class:`Edge`, the
    first place all three are in hand.
    """

    kind: str
    zone: float
    node: Optional[str] = None
    source_ref: Optional[SourceRef] = None
    note: Optional[str] = None

    def __post_init__(self) -> None:
        if self.kind not in FORM_KINDS:
            raise TopologyError(
                f"form: kind must be one of {FORM_KINDS}, got {self.kind!r}")
        if not (isinstance(self.zone, (int, float)) and math.isfinite(self.zone)
                and self.zone > 0):
            raise TopologyError(
                f"form: zone must be a finite number > 0 -- the callout's own "
                f"tolerance zone -- got {self.zone!r}")

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Form":
        d = dict(d)
        src = d.pop("source_ref", None)
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(source_ref=SourceRef.from_dict(src) if src else None, **known)


@dataclass
class Dimension:
    """The dimension an edge carries: a ``StackElement`` with ``role`` freed.

    Field-for-field the stack's element, and deliberately so -- the module
    docstring's "Why edges carry a ``Dimension``" says why the one difference
    exists and why the two alternatives were refused. The value fields and the
    two derived properties are the entire surface
    :func:`~tolerance_stack.stack.fold` reads off a term's element, which
    ``tests/test_topology.py`` asserts by reading ``fold``'s own source rather
    than trusting this sentence.
    """

    id: str
    name: str
    nominal: float
    min: float
    max: float
    role: Optional[str] = None       # one of ELEMENT_ROLES when present
    lmc: Optional[float] = None      # as transcribed, for column-for-column checking
    mmc: Optional[float] = None
    plus_minus: Optional[float] = None
    hardware_ref: Optional[str] = None
    source_ref: Optional[SourceRef] = None
    note: Optional[str] = None
    form: Optional[Form] = None      # a form callout on it -- FORM_KINDS

    def __post_init__(self) -> None:
        if self.role is not None and self.role not in ELEMENT_ROLES:
            raise TopologyError(
                f"dimension {self.id!r}: role, when given, must be one of "
                f"{ELEMENT_ROLES}, got {self.role!r}. A topology edge does not "
                f"need one -- which part the dimension belongs to is read off the "
                f"edge's nodes -- so leave it out rather than stretching a "
                f"grip-stack word to fit")
        if self.min > self.max:
            raise TopologyError(
                f"dimension {self.id!r}: min {self.min} > max {self.max}")

    @property
    def mid(self) -> float:
        return (self.min + self.max) / 2.0

    @property
    def half_range(self) -> float:
        return (self.max - self.min) / 2.0

    def about_nominal(self) -> "Dimension":
        """This band as a variation: ``nominal`` 0.0, ``min``/``max`` the
        deviations from the old nominal. The citation, hardware and note ride
        along unchanged -- it is the same band, read about zero.

        What a kinematic study's ``study_ref`` needs of a sub-study's edge: the
        sweep's own solved value is the nominal, so only the band enters.
        """
        return Dimension(
            id=self.id, name=self.name, nominal=0.0,
            min=self.min - self.nominal, max=self.max - self.nominal,
            hardware_ref=self.hardware_ref, source_ref=self.source_ref,
            note=self.note, form=self.form)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Dimension":
        d = dict(d)
        src = d.pop("source_ref", None)
        form = d.pop("form", None)
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(source_ref=SourceRef.from_dict(src) if src else None,
                   form=Form.from_dict(form) if form else None, **known)

    @classmethod
    def from_element(cls, element: StackElement) -> "Dimension":
        """The same dimension, carried over from a committed stack element.

        Everything transfers, ``role`` and ``source_ref`` included: a
        re-expressed element keeps its own citation and its own grip-stack word.
        """
        return cls(
            id=element.id, name=element.name, nominal=element.nominal,
            min=element.min, max=element.max, role=element.role,
            lmc=element.lmc, mmc=element.mmc, plus_minus=element.plus_minus,
            hardware_ref=element.hardware_ref, source_ref=element.source_ref,
            note=element.note,
        )


# ---------------------------------------------------------------------------
# Transforms
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Transform:
    """A constant sensitivity: what one unit of an edge's value is worth.

    ``ratio`` is a **positive magnitude**, for the reason ``Term.coefficient``
    is: direction belongs in the sign, and the sign here comes from the
    traversal, so a negative ratio would give the arithmetic two places to be
    backwards. A transform that means "this edge subtracts" is an edge oriented
    the other way round, not a negative number.

    ``units_in`` is the unit the edge's dimension is stored in (the topology's
    ``units``); ``units_out`` is the unit the contribution lands in. A study sums
    contributions only when every one of them agrees on ``units_out`` -- see
    :func:`summarize`.

    ``properties`` is the typed bag the brief names and does not build: edge
    stiffness/strength/mass, and the position-dependent kinematics (pitch-link
    swing angle, tangential-link effects) deferred by name. **Nothing in this
    module reads it.** It is here so that arriving at the real thing is an added
    reader rather than a schema break, and so the geometry behind a placeholder
    ratio can be written down where the ratio is (``pitch_arm_radius_mm``,
    ``blade_root_radius_mm``) instead of only in prose.
    """

    id: str
    kind: str = "identity"           # one of TRANSFORM_KINDS, above
    ratio: float = 1.0
    units_in: Optional[str] = None   # defaults to the topology's units
    units_out: Optional[str] = None  # defaults to units_in
    source_ref: Optional[SourceRef] = None
    properties: Dict[str, Any] = field(default_factory=dict)
    note: Optional[str] = None

    def __post_init__(self) -> None:
        if self.kind not in TRANSFORM_KINDS:
            raise TopologyError(
                f"transform {self.id!r}: kind must be one of {TRANSFORM_KINDS}, "
                f"got {self.kind!r}")
        if not self.ratio > 0 or not math.isfinite(self.ratio):
            raise TopologyError(
                f"transform {self.id!r}: ratio must be a finite number > 0 -- "
                f"direction belongs to the traversal's sign, not to the ratio (the "
                f"same rule `Term.coefficient` follows) -- got {self.ratio!r}")
        if self.kind == "identity" and self.ratio != 1.0:
            raise TopologyError(
                f"transform {self.id!r}: kind 'identity' means ratio 1.0, got "
                f"{self.ratio!r}. Say kind 'ratio' if it scales.")

    def resolved(self, units: str) -> "Transform":
        """This transform with its unit defaults filled in from ``units``.

        Unit checks that need both ends live here rather than in the constructor,
        because a transform authored with neither unit spelled out is the common,
        correct case and only the topology knows what ``units`` is.
        """
        units_in = self.units_in or units
        units_out = self.units_out or units_in
        if units_in != units:
            raise TopologyError(
                f"transform {self.id!r}: units_in {units_in!r} is not the "
                f"topology's units {units!r}. A transform scales the edge's stored "
                f"value, so its input unit is the unit those values are in.")
        if self.kind == "identity" and units_out != units_in:
            raise TopologyError(
                f"transform {self.id!r}: kind 'identity' cannot change units "
                f"({units_in!r} -> {units_out!r})")
        if self.kind == "linear_to_rotary" and units_out == units_in:
            raise TopologyError(
                f"transform {self.id!r}: kind 'linear_to_rotary' converts a length "
                f"into an angle, so units_out must differ from units_in (both "
                f"{units_in!r}). Use kind 'ratio' for a scalar within one unit.")
        return Transform(
            id=self.id, kind=self.kind, ratio=self.ratio, units_in=units_in,
            units_out=units_out, source_ref=self.source_ref,
            properties=self.properties, note=self.note,
        )

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Transform":
        d = dict(d)
        src = d.pop("source_ref", None)
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(source_ref=SourceRef.from_dict(src) if src else None, **known)


#: The transform an edge that declares none gets. Its units are filled from the
#: topology by :meth:`Transform.resolved`, which is why they are ``None`` here
#: and why this constant is safe to share -- ``Transform`` is frozen and
#: ``resolved()`` returns a new one.
IDENTITY = Transform(id="identity", kind="identity", ratio=1.0)


# ---------------------------------------------------------------------------
# Edges
# ---------------------------------------------------------------------------


@dataclass
class Edge:
    """A structural dimension or a gap, between two nodes.

    ``from_node``/``to_node`` are spelled ``from``/``to`` in JSON, where they
    read as the graph terms they are; ``from`` is a Python keyword, so the
    dataclass cannot use it. The orientation is not a claim about which way the
    joint is assembled -- it is what fixes the **sign** a traversal gives this
    edge (module docstring, "One ``fold()``, still").
    """

    id: str
    name: str
    from_node: str
    to_node: str
    kind: str = "structural"         # one of EDGE_KINDS, above -- and checked
    part: Optional[str] = None       # required iff structural; the lane it draws in
    dimension: Optional[Dimension] = None
    dimension_ref: Optional[Dict[str, str]] = None
    transform: Optional[str] = None  # a Transform id declared by the topology
    properties: Dict[str, Any] = field(default_factory=dict)
    note: Optional[str] = None
    interface: Optional[str] = None  # one of INTERFACE_KINDS; gap edges only

    def __post_init__(self) -> None:
        if self.kind not in EDGE_KINDS:
            raise TopologyError(
                f"edge {self.id!r}: kind must be one of {EDGE_KINDS}, got "
                f"{self.kind!r}")
        if self.kind == "structural" and not self.part:
            raise TopologyError(
                f"edge {self.id!r}: a structural dimension names the part it is a "
                f"dimension of")
        if self.kind == "gap" and self.part:
            raise TopologyError(
                f"edge {self.id!r}: kind 'gap' crosses between parts, so it names "
                f"no single part -- got {self.part!r}")
        if self.from_node == self.to_node:
            raise TopologyError(
                f"edge {self.id!r}: from and to are both {self.from_node!r} -- an "
                f"edge is a dimension between two interfaces")
        if self.dimension is not None and self.dimension_ref is not None:
            raise TopologyError(
                f"edge {self.id!r}: has both an inline dimension and a "
                f"dimension_ref. One value, one place it comes from.")
        if self.interface is not None:
            if self.interface not in INTERFACE_KINDS:
                raise TopologyError(
                    f"edge {self.id!r}: interface must be one of "
                    f"{INTERFACE_KINDS}, got {self.interface!r}")
            if self.kind != "gap":
                raise TopologyError(
                    f"edge {self.id!r}: interface {self.interface!r} on a "
                    f"{self.kind!r} edge. An interface is the kind of contact a "
                    f"gap edge crosses; a structural edge is a dimension of one "
                    f"part and touches nothing")
        if self.dimension is not None and self.dimension.form is not None:
            check_form(self)

    @property
    def derived(self) -> bool:
        """True when this edge carries no value -- the quantity a study computes."""
        return self.dimension is None

    def other_end(self, node_id: str) -> str:
        if node_id == self.from_node:
            return self.to_node
        if node_id == self.to_node:
            return self.from_node
        raise KeyError(f"edge {self.id!r} does not touch node {node_id!r}")

    def sign_from(self, node_id: str) -> int:
        """``+1`` when entered at ``from``, ``-1`` when entered at ``to``."""
        if node_id == self.from_node:
            return 1
        if node_id == self.to_node:
            return -1
        raise KeyError(f"edge {self.id!r} does not touch node {node_id!r}")

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Edge":
        d = dict(d)
        if "from" in d:
            d["from_node"] = d.pop("from")
        if "to" in d:
            d["to_node"] = d.pop("to")
        dim = d.pop("dimension", None)
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(dimension=Dimension.from_dict(dim) if dim else None, **known)


#: How close an ``element`` form edge's ``min``/``max`` must sit to minus and
#: plus half its zone, so a zone of 0.05 transcribed as -0.025/0.025 is not
#: refused over its last bit.
FORM_BAND_SLACK = 1e-9


def check_form(edge: "Edge") -> None:
    """The form rule (:data:`FORM_KINDS`) for one edge whose dimension carries
    a ``form``: refuses, with the reason, what the SOP's "A form callout" says a
    form callout cannot be."""
    dimension = edge.dimension
    assert dimension is not None and dimension.form is not None
    form = dimension.form
    if form.kind == "element":
        if edge.kind != "structural":
            raise TopologyError(
                f"edge {edge.id!r}: a form element is a structural edge -- the "
                f"form of a surface two components are attached to is a "
                f"dimension of the part that surface is on -- got a "
                f"{edge.kind!r} edge")
        half = form.zone / 2.0
        if (abs(dimension.nominal) > FORM_BAND_SLACK
                or abs(dimension.min + half) > FORM_BAND_SLACK
                or abs(dimension.max - half) > FORM_BAND_SLACK):
            raise TopologyError(
                f"edge {edge.id!r}: a form element is nominal 0 and plus or "
                f"minus half its zone ({-half:g} / {half:g} for zone "
                f"{form.zone:g}); got nominal {dimension.nominal:g}, min "
                f"{dimension.min:g}, max {dimension.max:g}")
        if form.node is not None:
            raise TopologyError(
                f"edge {edge.id!r}: a form element IS the edge, so it names no "
                f"node -- got {form.node!r}")
        return
    if form.node not in (edge.from_node, edge.to_node):
        raise TopologyError(
            f"edge {edge.id!r}: a form modifier names the face it is on as "
            f"`node`, one of the edge's two ends ({edge.from_node!r}, "
            f"{edge.to_node!r}) -- got {form.node!r}")
    size = dimension.max - dimension.min
    if form.zone > size + FORM_BAND_SLACK:
        raise TopologyError(
            f"edge {edge.id!r}: a form modifier can only tighten the size band "
            f"it sits on -- zone {form.zone:g} is wider than the band {size:g} "
            f"({dimension.min:g} to {dimension.max:g}). If nothing else bands "
            f"this surface, the callout is a form element instead")


# ---------------------------------------------------------------------------
# The topology
# ---------------------------------------------------------------------------


@dataclass
class Topology:
    """One system's global topology: parts, nodes, edges, named transforms.

    ``units`` is the unit **every edge's stored dimension is in** -- a topology
    does not mix them, and :meth:`Transform.resolved` refuses a transform whose
    ``units_in`` says otherwise. What a study's *output* unit is depends on the
    transforms it crosses, which is the whole point of them.

    ``joint``, added 2026-09-08 by handoff ``topology_schema_v1``, is the same
    free-form assembly/context block a stack's own ``joint`` carries --
    ``assembly_drawing``, ``assembly_revision``, ``sheet``, ``view``, ``zone``,
    ``zone_note``, ``description``, ``scope`` -- for a topology that re-expresses
    (or documents) a single physical joint, exactly as ``topology_vpa_output_to_
    pitch_plate.json`` does for the L1 proof. It is optional and unvalidated,
    like a stack's: a topology spanning a whole mechanism rather than one joint
    (``topology_vpa_pitch_linkage.json``) carries no ``joint`` at all rather than a
    misleading one. Carried into the projection verbatim, never read by
    ``fold``/``traverse``/``summarize``.

    ``description``, added 2026-09-14 by handoff ``stack_title_style_pass``, is
    the one-sentence demotion target for what the ``title`` no longer says --
    see ``docs/SOP_TOLERANCE_STACK.md``'s "Titling an artifact", which
    ``docs/DAG_TOPOLOGY.md`` points at rather than restating. Additive,
    optional, read by nothing that folds, so the schema stays ``/v0``.

    ``bodies``, added 2026-10-26 (handoff
    ``pitch_system_folds_into_the_pitch_linkage_model``), is the rigid-body
    grouping of :attr:`parts` -- :class:`Body`. Optional and additive, so the
    schema stays ``/v0``; but all-or-nothing: a document that declares one
    body declares a body for every part. Read by the projections, never by
    ``fold``/``traverse``/``summarize``.

    ``ids_from``, added 2026-11-08 (handoff ``model_v2_is_the_end_stop_linkage_
    in_five_bodies_and_the_nav_switches_models``), names the model whose node
    and edge ids this one reuses (``docs/DAG_TOPOLOGY.md``, "Models"). A
    shared id names one feature, so it has one feature-identity key -- the
    source model's (:func:`identity_topology_id`) -- and a model is listed
    ahead of the model it reuses (:func:`in_model_order`). Optional and
    additive, so the schema stays ``/v0``; never read by ``fold``.

    ``walk_order``, added 2026-11-08 (handoff ``the_end_stop_model_names_its_
    datums_right_and_folds_its_riders``), is one of :data:`WALK_ORDERS`: how
    the DAG's walk breaks the ties the graph leaves open. Optional and
    additive; read by the topology projection's layout alone.
    """

    id: str
    title: str
    units: str
    description: Optional[str] = None
    ids_from: Optional[str] = None
    walk_order: str = "nearest_fork"   # one of WALK_ORDERS, above -- and checked
    parts: List[Part] = field(default_factory=list)
    nodes: List[Node] = field(default_factory=list)
    edges: List[Edge] = field(default_factory=list)
    transforms: List[Transform] = field(default_factory=list)
    bodies: List[Body] = field(default_factory=list)
    joint: Dict[str, Any] = field(default_factory=dict)
    provenance: Dict[str, Any] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.ids_from is not None and (not isinstance(self.ids_from, str)
                                          or not self.ids_from or self.ids_from == self.id):
            raise TopologyError(
                f"topology {self.id!r}: ids_from names the model whose ids this "
                f"one reuses -- another topology's id -- got {self.ids_from!r}")
        if self.walk_order not in WALK_ORDERS:
            raise TopologyError(
                f"topology {self.id!r}: walk_order must be one of {WALK_ORDERS}, "
                f"got {self.walk_order!r}")
        self._parts = _unique("part", self.parts)
        self._nodes = _unique("node", self.nodes)
        self._edges = _unique("edge", self.edges)
        self._transforms = _unique("transform", self.transforms)
        self._bodies = _unique("body", self.bodies)
        self._body_of: Dict[str, Body] = {}
        for body in self.bodies:
            for part_id in body.parts:
                if part_id not in self._parts:
                    raise TopologyError(
                        f"topology {self.id!r}: body {body.id!r} names part "
                        f"{part_id!r}, which the document does not declare")
                if part_id in self._body_of:
                    raise TopologyError(
                        f"topology {self.id!r}: part {part_id!r} is in body "
                        f"{self._body_of[part_id].id!r} and in body "
                        f"{body.id!r}. A part moves with one body.")
                self._body_of[part_id] = body
        for body in self.bodies:
            host = self._bodies.get(body.rides_with) if body.rides_with else None
            if body.rides_with and host is None:
                raise TopologyError(
                    f"topology {self.id!r}: body {body.id!r} rides with "
                    f"{body.rides_with!r}, which the document does not declare")
            if host is not None and (host.rides_with or host.kind == "link"):
                raise TopologyError(
                    f"topology {self.id!r}: body {body.id!r} rides with "
                    f"{host.id!r}, which "
                    f"{'is a link' if host.kind == 'link' else 'itself rides with ' + repr(host.rides_with)}"
                    f"; name the body that is posed")
        self._children: Dict[str, List[str]] = {p.id: [] for p in self.parts}
        for part in self.parts:
            if part.parent is None:
                continue
            if part.parent not in self._parts:
                raise TopologyError(
                    f"topology {self.id!r}: part {part.id!r} names parent "
                    f"{part.parent!r}, which the document does not declare")
            self._children[part.parent].append(part.id)
        for part in self.parts:
            seen = [part.id]
            up = part.parent
            while up is not None:
                if up in seen:
                    raise TopologyError(
                        f"topology {self.id!r}: part {part.id!r} is its own "
                        f"ancestor ({' -> '.join(seen + [up])}). A part is in "
                        f"one assembly, and an assembly is not inside its parts.")
                seen.append(up)
                up = self._parts[up].parent
        # Two groupings of the same parts, neither nested in the other
        # (2026-11-19): the tree says what is built into what, a body what
        # moves as one. A part with no children moves with exactly one body;
        # an assembly is in the one body every part under it is in, or -- its
        # parts in two bodies or more -- in none, which is not an error.
        if self.bodies:
            unplaced = [p.id for p in self.parts
                        if not self._children[p.id] and p.id not in self._body_of]
            if unplaced:
                raise TopologyError(
                    f"topology {self.id!r} declares bodies but puts no body round "
                    f"part(s) {unplaced}. Every part with no parts of its own is "
                    f"in exactly one body; a part the mechanism does not place is "
                    f"a body of its own.")
            for part in self.parts:
                if not self._children[part.id]:
                    continue
                under = {self._body_of[p].id for p in self.subtree(part.id)
                         if not self._children[p]}
                listed = self._body_of.get(part.id)
                if listed is not None and under != {listed.id}:
                    raise TopologyError(
                        f"topology {self.id!r}: assembly {part.id!r} is in body "
                        f"{listed.id!r}, but the parts under it move with "
                        f"{sorted(under)}. An assembly is in a body only when "
                        f"every part under it is in that body.")
                if listed is None and len(under) == 1:
                    raise TopologyError(
                        f"topology {self.id!r}: assembly {part.id!r} is in no "
                        f"body, but every part under it moves with body "
                        f"{next(iter(under))!r}. An assembly whose parts are in "
                        f"one body is in that body; only one whose parts sit in "
                        f"two bodies or more is in none.")
        if "identity" in self._transforms:
            raise TopologyError(
                f"topology {self.id!r}: 'identity' is the reserved id of the "
                f"default transform (topology.IDENTITY); name a declared one "
                f"after what it does")

        for node in self.nodes:
            for part_id in node.parts:
                if part_id not in self._parts:
                    raise TopologyError(
                        f"topology {self.id!r}: node {node.id!r} is on part "
                        f"{part_id!r}, which the document does not declare")
                # A part with children is a container: its features are its
                # parts' (2026-11-20, handoff
                # the_pitch_plate_carries_its_own_features_and_each_lug_is_a_bolt_stack;
                # the merged page of 2026-11-19, where 215177's own box read to
                # Jeff as a second pitch plate). Its own dimension between its
                # parts' features stays allowed. With bodies declared, every
                # part in no body is such an assembly (the leaves are checked
                # above), so this is also why a feature never sits in no body.
                if self._children[part_id]:
                    raise TopologyError(
                        f"topology {self.id!r}: node {node.id!r} is on part "
                        f"{part_id!r}, which has parts of its own "
                        f"({', '.join(self._children[part_id])}). An assembly "
                        f"carries no feature: put it on the part inside that "
                        f"carries it.")

        # Every named transform is unit-checked here rather than lazily, so a
        # document with an impossible transform fails at load even if no study
        # in the tree happens to select the edge that carries it.
        self._resolved = {t.id: t.resolved(self.units) for t in self.transforms}

        self._incident: Dict[str, List[Edge]] = {n.id: [] for n in self.nodes}
        # A structural edge's two end parts: its own part on both, or -- an
        # assembly's dimension between its parts' features -- the part under
        # it on each end (:meth:`dimension_ends`).
        self._end_parts: Dict[str, Tuple[str, str]] = {}
        for edge in self.edges:
            for end in (edge.from_node, edge.to_node):
                if end not in self._nodes:
                    raise TopologyError(
                        f"topology {self.id!r}: edge {edge.id!r} names node "
                        f"{end!r}, which the document does not declare")
            if edge.transform is not None and edge.transform not in self._resolved:
                raise TopologyError(
                    f"topology {self.id!r}: edge {edge.id!r} names transform "
                    f"{edge.transform!r}, which the document does not declare")
            # The brief's definition of an edge, as an invariant. A `structural`
            # edge is BY DEFINITION a dimension on one part between two of that
            # part's interfaces, and a `gap` BY DEFINITION crosses between
            # parts, so both labels are derivable -- and therefore checkable.
            # Carrying them explicitly and checking is worth more than deriving
            # silently: the author writes down what they think the edge is, and a
            # mis-assigned interface surfaces here, with a message, instead of as
            # a wrong colour on a rail three handoffs later.
            shared = (set(self.node(edge.from_node).parts)
                      & set(self.node(edge.to_node).parts))
            if edge.kind == "structural":
                if edge.part not in self._parts:
                    raise TopologyError(
                        f"topology {self.id!r}: edge {edge.id!r} is a dimension of "
                        f"part {edge.part!r}, which the document does not declare")
                if edge.part in shared:
                    self._end_parts[edge.id] = (edge.part, edge.part)
                else:
                    self._end_parts[edge.id] = self._assembly_ends(edge)
            elif shared:
                raise TopologyError(
                    f"topology {self.id!r}: edge {edge.id!r} is kind 'gap' but its "
                    f"two interfaces share part(s) {sorted(shared)}. Two "
                    f"interfaces of one part are separated by a structural "
                    f"dimension of it, not by a gap.")
            # The ±0.05 stand-in is retired for a drawing-defined surface
            # (2026-10-22, docs/SOP_TOLERANCE_STACK.md "What a term cites when
            # its drawing does not band it"): a part with a drawing is banded
            # by a dimension, its general profile note, the assembly drawing,
            # or it is a gap. An `assumed` band survives only for a quantity
            # no drawing governs at all, and it has to say why.
            ref = edge.dimension.source_ref if edge.dimension else None
            if (ref is not None and ref.kind == "assumed" and edge.part
                    and edge.part in self._parts
                    and self._parts[edge.part].drawing
                    and not ref.no_drawing_governs):
                raise TopologyError(
                    f"topology {self.id!r}: edge {edge.id!r} carries an `assumed` "
                    f"band on part {edge.part!r}, whose drawing "
                    f"{self._parts[edge.part].drawing!r} governs it. Cite the "
                    f"dimension, the drawing's general profile note or the "
                    f"assembly drawing; or make the edge a gap; or, if no drawing "
                    f"governs this quantity at all, say why in the citation's "
                    f"`no_drawing_governs`.")
            self._incident[edge.from_node].append(edge)
            self._incident[edge.to_node].append(edge)

    def _assembly_ends(self, edge: Edge) -> Tuple[str, str]:
        """The end parts of a structural edge whose ``part`` is not on both of
        its nodes: an assembly's dimension between two of its parts'
        features (a link's centre-to-centre, called out on the link
        assembly's drawing, between its two outer races). Each end is the
        part under the assembly the end node is on -- in the one body both
        ends share, where the document declares bodies. Refused otherwise,
        each case by name."""
        near, far = self.node(edge.from_node), self.node(edge.to_node)
        ends = [[p for p in n.parts if self.within(p, edge.part)] for n in (near, far)]
        if not self._children[edge.part] or not ends[0] or not ends[1]:
            raise TopologyError(
                f"topology {self.id!r}: edge {edge.id!r} is a dimension of "
                f"part {edge.part!r}, but that part is not on both of its "
                f"interfaces, nor a part inside it on each ({edge.from_node!r} "
                f"is on {list(near.parts)}, {edge.to_node!r} is on "
                f"{list(far.parts)}). A structural dimension spans two "
                f"interfaces the part actually has, or an assembly's parts have.")
        if not self.bodies:
            return ends[0][0], ends[1][0]
        common = [b.id for b in self.bodies
                  if any(self._body_of[p] is b for p in ends[0])
                  and any(self._body_of[p] is b for p in ends[1])]
        if len(common) != 1:
            raise TopologyError(
                f"topology {self.id!r}: edge {edge.id!r} is a dimension of "
                f"assembly {edge.part!r} between {edge.from_node!r} (on "
                f"{ends[0]}) and {edge.to_node!r} (on {ends[1]}), whose parts "
                f"{'move with no one body together' if not common else 'share bodies ' + str(common)}. "
                f"An assembly's dimension joins two features of one body.")
        (body,) = common
        pick = [next(p for p in end if self._body_of[p].id == body) for end in ends]
        return pick[0], pick[1]

    # -- lookups ----------------------------------------------------------

    def part(self, part_id: str) -> Part:
        return _get("part", self._parts, part_id, self.id)

    def node(self, node_id: str) -> Node:
        return _get("node", self._nodes, node_id, self.id)

    def edge(self, edge_id: str) -> Edge:
        return _get("edge", self._edges, edge_id, self.id)

    def body(self, body_id: str) -> Body:
        return _get("body", self._bodies, body_id, self.id)

    def body_of(self, part_id: str) -> Optional[Body]:
        """The body ``part_id`` moves with; ``None`` when no body is declared,
        or for an assembly whose parts move with two bodies or more."""
        self.part(part_id)
        return self._body_of.get(part_id)

    def within(self, part_id: str, assembly_id: str) -> bool:
        """``part_id`` is ``assembly_id`` or a part somewhere inside it."""
        up: Optional[str] = self.part(part_id).id
        while up is not None:
            if up == assembly_id:
                return True
            up = self._parts[up].parent
        return False

    def dimension_ends(self, edge: Edge) -> Tuple[str, str]:
        """``(from part, to part)``: the part each end of a structural edge is
        a feature of -- the edge's own part on both ends, or, for an
        assembly's dimension between its parts' features, the part under it
        on each end node (:meth:`_assembly_ends`)."""
        if edge.kind != "structural":
            raise ValueError(f"edge {edge.id!r} is a gap; only a dimension has end parts")
        return self._end_parts[edge.id]

    def children_of(self, part_id: str) -> List[str]:
        """The parts whose ``parent`` is ``part_id``, in authored order; a
        part with any is an assembly."""
        self.part(part_id)
        return list(self._children[part_id])

    def subtree(self, part_id: str) -> List[str]:
        """``part_id`` and every part inside it, in the one tree order: an
        assembly, then each child's subtree in authored order (depth first)."""
        out = [part_id]
        for child in self.children_of(part_id):
            out.extend(self.subtree(child))
        return out

    def tree_order(self, part_ids: Iterable[str]) -> List[str]:
        """``part_ids`` walked as a tree: each top-level one (its parent not
        among ``part_ids``) in the given order, followed by those of its
        subtree that are among them. A body's parts read through this are its
        parts in the one order every surface walks them -- a part whose
        assembly is in no body is top-level in its own body."""
        given = list(part_ids)
        keep = set(given)
        out: List[str] = []
        for part_id in given:
            if self.part(part_id).parent not in keep:
                out.extend(p for p in self.subtree(part_id) if p in keep)
        return out

    def node_bodies(self, node_id: str) -> Tuple[str, ...]:
        """The ids of the bodies a node's parts move with, in the node's part
        order and without repeats: one for a node inside a body, two for a
        **joint node** -- a mating surface between two bodies. Empty when the
        document declares no bodies."""
        out: List[str] = []
        for part_id in self.node(node_id).parts:
            body = self.body_of(part_id)
            if body is not None and body.id not in out:
                out.append(body.id)
        return tuple(out)

    def edge_body(self, edge: Edge) -> Optional[str]:
        """The body an edge lies inside, or ``None`` for a **joint**.

        A structural edge is a dimension of one part, so it is inside that
        part's body -- an assembly's, the one body its two end parts share
        (:meth:`dimension_ends`). A gap edge is inside a body when both of its ends are on
        that one body alone (a bearing's ball centre and the link it is
        pressed into); otherwise it crosses between bodies and is a joint.
        ``None`` throughout when the document declares no bodies."""
        if edge.kind == "structural":
            body = self.body_of(self.dimension_ends(edge)[0]) if edge.part else None
            return body.id if body is not None else None
        ends = {self.node_bodies(edge.from_node), self.node_bodies(edge.to_node)}
        if len(ends) == 1:
            (only,) = ends
            if len(only) == 1:
                return only[0]
        return None

    def joint_nodes(self, body_id: str) -> List[str]:
        """The nodes where ``body_id`` meets another body, in document order:
        a node shared with a second body, or the end of a joint gap edge
        (:meth:`edge_body` ``None``) that is on this body. What a collapsed
        body counts on its face."""
        self.body(body_id)
        ends = set()
        for edge in self.edges:
            if edge.kind == "gap" and self.edge_body(edge) is None:
                ends.update((edge.from_node, edge.to_node))
        out = []
        for node in self.nodes:
            bodies = self.node_bodies(node.id)
            if body_id not in bodies:
                continue
            if len(bodies) > 1 or node.id in ends:
                out.append(node.id)
        return out

    def transform(self, transform_id: Optional[str]) -> Transform:
        """The resolved transform for ``transform_id``; ``None`` -> :data:`IDENTITY`."""
        if transform_id is None:
            return IDENTITY.resolved(self.units)
        return _get("transform", self._resolved, transform_id, self.id)

    def incident(self, node_id: str) -> List[Edge]:
        """Every edge touching ``node_id``, in document order."""
        if node_id not in self._nodes:
            raise KeyError(f"topology {self.id!r} has no node {node_id!r}")
        return list(self._incident[node_id])

    def edges_on_part(self, part_id: str) -> List[Edge]:
        """Every structural edge that is a dimension of ``part_id``.

        The per-part grouping a rail/swim-lane renderer needs, read off the graph
        rather than re-authored beside it: a part's lane is its structural edges,
        and a ``gap`` edge is what crosses between two lanes.
        """
        self.part(part_id)
        return [e for e in self.edges if e.part == part_id]

    def nodes_on_part(self, part_id: str) -> List[Node]:
        """Every interface ``part_id`` has -- the ends of its lane."""
        self.part(part_id)
        return [n for n in self.nodes if part_id in n.parts]

    def components(self) -> int:
        """How many connected pieces this graph is in.

        One, for a topology that models a mechanism end to end. More than one is
        legitimate and is not a defect to be repaired: a document may carry a
        piece part's own features -- a bearing's ball centre against its seat
        and its bore -- beside the chain the mechanism makes, and those are not
        links in it. ``topology_vpa_pitch_linkage.json`` is the first (2026-09-30).

        Here rather than in a test because :meth:`cycle_rank` needs it and so
        does ``tests/test_topology_projection.py``, which compares it against
        the number of rail roots the serialiser started -- and a graph property
        computed in three places is a graph property that can disagree with
        itself.
        """
        parent: Dict[str, str] = {}

        def find(node: str) -> str:
            parent.setdefault(node, node)
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        for edge in self.edges:
            parent[find(edge.from_node)] = find(edge.to_node)
        return len({find(node.id) for node in self.nodes})

    def cycle_rank(self) -> int:
        """Independent cycles: ``edges - nodes + components``.

        What this repo's prose calls a *grounded loop* -- a member of a cycle
        basis, a return path that closes a ring with another one. Computed
        rather than enumerated, so an added branch cannot be described away, and
        **components** rather than 1, so a document carrying a piece part's own
        features alongside the chain still counts its loops correctly.
        """
        return len(self.edges) - len(self.nodes) + self.components()

    def branch_nodes(self) -> List[str]:
        """Node ids with three or more edges -- where a study must choose.

        Reported, never resolved. This is the navigation aid the viewer wants
        (mark the fork) and the list a study author reads before lassoing.
        """
        return [n.id for n in self.nodes if len(self._incident[n.id]) > 2]


# ---------------------------------------------------------------------------
# Studies
# ---------------------------------------------------------------------------


#: How many open term ids a completeness ``reason`` names before "and N more".
COMPLETENESS_NAMED = 2


def _is_open_term(edge: Edge) -> bool:
    """True when ``edge`` is a term nothing traceable stands behind."""
    if edge.kind == "gap":
        return True
    ref = edge.dimension.source_ref if edge.dimension is not None else None
    return ref is None or ref.kind == "assumed" or ref.confidence == "untraced"


@dataclass
class Study:
    """A human-lassoed chain through one topology.

    ``selection`` is the lasso: the edge ids the human chose, in any order --
    :func:`traverse` puts them in chain order, and the order in the file is not
    trusted for anything, because a selection whose file order happened to be a
    valid chain would hide exactly the branch ambiguity this archetype exists to
    report.

    ``transforms`` is a per-study override map, ``{edge id: transform id}``,
    layered over each edge's own default. It exists because the same topology is
    summed under different sensitivities: Jeff's end-stop workbook runs **two**
    parallel result columns over one set of rows -- the error at blade pitch -5
    degrees (worst case) and the error at the full-sweep-average motion ratio --
    and those are one topology with two transform sets, not two topologies.

    ``closes`` names the derived gap edge this study computes, when there is one.
    It is the bridge to the stack vocabulary: a stack's *check* ("fastener grip
    minus the clamped stack") is topologically the closure of a loop, and the
    residual is a gap edge. Naming it makes the study's total comparable to a
    published check result instead of merely numerically equal to one.

    ``checks`` is the same bridge for a study whose target is checked against a
    criterion rather than merely named. Each entry is a raw spec dict,
    field-for-field the same shape
    :attr:`~tolerance_stack.stack.StackDefinition.checks` uses (``check_id``,
    ``label``, ``configuration``, ``criterion``, ``complete``,
    ``excluded_terms``), plus one *optional* field a stack check does not need
    because its terms are already elements of the same file: ``limit``,
    ``{"value": ..., "units": ..., "source_ref": {...}}`` -- an external budget
    this study's own total is checked against, most concretely a requirement
    pulled from Polarion. When a spec carries a ``limit``, :func:`check_study`
    folds exactly two terms -- the limit, signed ``+1``, and the study's own
    total, signed ``-1`` -- through the one
    :func:`~tolerance_stack.stack.fold`, so a check here is not a second
    arithmetic path, it is the L1 grip-check pattern (``grip - clamped_stack``)
    with the study's own :class:`StudyResult` standing in for the clamped
    stack. **When a spec has no ``limit``** (added 2026-09-08, handoff
    ``topology_schema_v1``, deliverable 1's acid test), the criterion applies
    directly to the study's own total -- the shape a study needs when its
    chain already sums to the exact quantity being checked, the way
    ``vpa_output_shank_out``'s does against
    ``stack_vpa_output_to_pitch_plate.json``'s own published
    ``worst_case_shank_out``. Either way ``complete``/``excluded_terms`` are
    authored, not derived, exactly as a stack check's are -- the author states
    what is missing because an excluded term by definition has no element to
    read the gap off of.

    ``configuration``, added 2026-09-08 (handoff ``topology_schema_v1``, closing
    ``docs/DAG_TOPOLOGY.md``'s "What v0 cannot do" gap 3, load cases), is the
    same free-form, descriptive-only block a stack check's own ``configuration``
    already carries -- nothing here reads it, and it names nothing ``fold``
    needs. Today which load case a study represents (collective vs cyclic, which
    branch a parallel path stands for) lives entirely in *which edges a human put
    in* ``selection``, unlabelled; this gives that choice a place to be written
    down in prose next to the study rather than only inferred from its edge list.

    ``completeness`` is **never authored**: it is derived at fold time
    (:meth:`StudyResult.completeness`), so a study file that carries one is
    refused -- the derivation is the authority, the same stance the repo takes
    on a count written in prose.

    ``description``, added 2026-09-14 by handoff ``stack_title_style_pass``, is
    the one-sentence demotion target for what the ``title`` no longer says --
    the endpoints, the output unit, the sensitivity column a sibling study
    differs on. ``docs/SOP_TOLERANCE_STACK.md``'s "Titling an artifact" is the
    rule; additive, optional, read by nothing that folds.
    """

    id: str
    title: str
    topology: str
    from_node: str
    to_node: str
    description: Optional[str] = None
    selection: List[str] = field(default_factory=list)
    transforms: Dict[str, str] = field(default_factory=dict)
    closes: Optional[str] = None
    checks: List[Dict[str, Any]] = field(default_factory=list)
    configuration: Dict[str, Any] = field(default_factory=dict)
    provenance: Dict[str, Any] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)
    #: ``{forge axis: value}`` -- ``docs/DAG_TOPOLOGY.md``, "Tags". Read by the
    #: nav filter only; nothing that folds looks at it.
    tags: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        try:
            self.tags = _clean_tags(f"study {self.id!r}", self.tags)
        except TopologyError as exc:
            raise StudyError(str(exc)) from None
        if not self.selection:
            raise StudyError(f"study {self.id!r}: the selection is empty")
        seen = set()
        duplicated = sorted({e for e in self.selection
                             if e in seen or seen.add(e)})
        if duplicated:
            raise StudyError(
                f"study {self.id!r}: selection lists {duplicated} more than once. "
                f"An edge is one dimension; a chain crosses it once.")

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Study":
        d = dict(d)
        if "completeness" in d:
            raise StudyError(
                f"study {d.get('id')!r}: `completeness` is derived from the "
                f"selected terms when the study folds, never authored. Remove it; "
                f"a check's own `complete`/`excluded_terms` are the authored half.")
        if "from" in d:
            d["from_node"] = d.pop("from")
        if "to" in d:
            d["to_node"] = d.pop("to")
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(**known)


@dataclass(frozen=True)
class Contribution:
    """One edge's entry in a study's chain: the edge, its sign, its transform.

    ``term`` is the :class:`~tolerance_stack.stack.Term` this becomes, and it is
    the only thing the arithmetic uses. Everything else on this class is for a
    reader (or a grid row): ``nominal``/``min``/``max`` are this edge's own
    signed, scaled contribution, so a row can show what it added without the
    reader re-deriving ``value x transform``.
    """

    edge: Edge
    sign: int
    transform: Transform
    entered_at: str                  # the node the chain was standing on
    left_at: str                     # the node it moved to

    @property
    def dimension(self) -> Dimension:
        assert self.edge.dimension is not None    # guaranteed by traverse()
        return self.edge.dimension

    @property
    def weight(self) -> float:
        """``sign * ratio`` -- what this edge's value is multiplied by."""
        return self.sign * self.transform.ratio

    @property
    def term(self) -> Term:
        return Term(self.dimension, self.sign, self.transform.ratio)

    @property
    def nominal(self) -> float:
        return self.weight * self.dimension.nominal

    @property
    def min(self) -> float:
        w = self.weight
        return w * (self.dimension.min if w > 0 else self.dimension.max)

    @property
    def max(self) -> float:
        w = self.weight
        return w * (self.dimension.max if w > 0 else self.dimension.min)

    @property
    def units(self) -> str:
        assert self.transform.units_out is not None      # resolved()
        return self.transform.units_out

    def as_dict(self) -> Dict[str, Any]:
        return {
            "edge": self.edge.id,
            "name": self.edge.name,
            "edge_kind": self.edge.kind,
            "from": self.entered_at,
            "to": self.left_at,
            "dimension": self.dimension.id,
            "sign": self.sign,
            "transform": self.transform.id,
            "ratio": self.transform.ratio,
            "weight": self.weight,
            "value_nominal": self.dimension.nominal,
            "value_min": self.dimension.min,
            "value_max": self.dimension.max,
            "nominal": self.nominal,
            "min": self.min,
            "max": self.max,
            "units": self.units,
        }


@dataclass(frozen=True)
class StudyResult:
    """A study's ordered chain plus the one fold over it."""

    study: Study
    chain: Tuple[Contribution, ...]
    interval: Interval
    units: str

    def completeness(self) -> Dict[str, Any]:
        """The study's completeness, **derived** from the terms it summed.

        ``{"complete": bool, "reason": str | None, "open_terms": [edge ids]}``.
        An edge is *open* when it is a ``gap``, or its value's ``source_ref``
        is ``kind: assumed`` or ``confidence: untraced``, or it carries no
        ``source_ref`` at all (nothing behind it, which is what ``untraced``
        means). ``open_terms`` is in selection order, never chain order, so it
        reads the way the author listed the lasso.

        This is the study-level fold of every term, with or without checks. A
        check's own ``complete``/``excluded_terms`` stay what they were -- that
        check's coverage of *its* terms (``docs/DAG_TOPOLOGY.md``, "Completeness").
        """
        position = {e: i for i, e in enumerate(self.study.selection)}
        open_terms = sorted(
            (c.edge.id for c in self.chain if _is_open_term(c.edge)),
            key=lambda e: position.get(e, len(position)))
        reason = None
        if open_terms:
            shown = ", ".join(open_terms[:COMPLETENESS_NAMED])
            more = len(open_terms) - COMPLETENESS_NAMED
            reason = (f"{len(open_terms)} of {len(self.chain)} terms are not "
                      f"traced to a source: {shown}"
                      + (f" and {more} more" if more > 0 else ""))
        return {"complete": not open_terms, "reason": reason,
                "open_terms": open_terms}

    def as_dict(self) -> Dict[str, Any]:
        return {
            "study": self.study.id,
            "title": self.study.title,
            "topology": self.study.topology,
            "from": self.study.from_node,
            "to": self.study.to_node,
            "closes": self.study.closes,
            "units": self.units,
            "chain": [c.as_dict() for c in self.chain],
            "completeness": self.completeness(),
            **self.interval.as_dict(),
        }


# ---------------------------------------------------------------------------
# Traversal + summation
# ---------------------------------------------------------------------------


def traverse(topology: Topology, study: Study) -> List[Contribution]:
    """Order ``study``'s selection into a chain from ``from_node`` to ``to_node``.

    The walk is deliberately the dumbest one that cannot guess: stand on a node,
    look at the selected edges touching it that have not been consumed, and

    * exactly one -> cross it, sign from the orientation, move on;
    * two or more -> :class:`BranchAmbiguity`, naming the node and the
      candidates. **This is the whole not-a-solver rule in three lines of
      code**: the human chose a set of edges that still contains a fork, and
      resolving it needs mechanics the tool does not have;
    * none, and not yet at ``to_node`` -> :class:`BrokenChain`.

    A selected edge left unconsumed when the chain arrives is also a
    :class:`BrokenChain`: it is a stub hanging off the chain or a disconnected
    second component, and either way the total would silently omit it.

    The cycle guard runs **before** the walk, not inside it, and that ordering is
    a decision worth knowing. A loop in the selection would in fact surface
    during the walk -- as :class:`BranchAmbiguity`, at whichever of the loop's
    nodes the chain reached first, since both of that node's loop edges are
    unconsumed there. But "you are standing at a fork" is the wrong thing to tell
    someone whose selection closes a ring: the fix is not to choose a branch, it
    is to stop selecting the closure. So the loop is detected up front, named by
    the edge that closes it, and reported as what it is. (It is also why the walk
    below needs no visited set: a selection that reaches this point is acyclic.)
    """
    if study.topology != topology.id:
        raise StudyError(
            f"study {study.id!r} is a study of topology {study.topology!r}, not "
            f"{topology.id!r}")
    for end in (study.from_node, study.to_node):
        if end not in {n.id for n in topology.nodes}:
            raise StudyError(
                f"study {study.id!r}: endpoint {end!r} is not a node of topology "
                f"{topology.id!r}")
    if study.from_node == study.to_node:
        raise StudyError(
            f"study {study.id!r}: from and to are both {study.from_node!r} -- a "
            f"study sums between two locations")

    remaining: Dict[str, Edge] = {}
    for edge_id in study.selection:
        edge = _edge_named_by(topology, study, edge_id, "selection")
        if edge.derived:
            raise StudyError(
                f"study {study.id!r}: edge {edge_id!r} carries no dimension -- it "
                f"is the gap a study computes, not a term it sums. Name it in "
                f"`closes` instead.")
        remaining[edge_id] = edge
    for edge_id in study.transforms:
        if edge_id not in remaining:
            raise StudyError(
                f"study {study.id!r}: the transforms map overrides edge "
                f"{edge_id!r}, which is not in the selection")
        transform_id = study.transforms[edge_id]
        try:
            topology.transform(transform_id)
        except KeyError:
            raise StudyError(
                f"study {study.id!r}: the transforms map gives edge {edge_id!r} "
                f"transform {transform_id!r}, which topology "
                f"{topology.id!r} does not declare.") from None

    if study.closes is not None:
        closing = _edge_named_by(topology, study, study.closes, "`closes`")
        if study.closes in remaining:
            raise StudyError(
                f"study {study.id!r}: `closes` names {study.closes!r}, which is "
                f"also in the selection. A study cannot sum the gap it closes.")
        if {closing.from_node, closing.to_node} != {study.from_node, study.to_node}:
            raise StudyError(
                f"study {study.id!r}: `closes` names edge {study.closes!r}, whose "
                f"ends are {closing.from_node!r}/{closing.to_node!r} -- not this "
                f"study's {study.from_node!r}/{study.to_node!r}. The gap a study "
                f"closes is the one between its two endpoints.")

    _refuse_a_cycle(study, remaining)

    chain: List[Contribution] = []
    node = study.from_node
    while node != study.to_node:
        options = [e for e in topology.incident(node) if e.id in remaining]
        if len(options) > 1:
            raise BranchAmbiguity(
                f"study {study.id!r} reaches node {node!r} "
                f"({topology.node(node).name!r}) with "
                f"{len(options)} selected edges still unused: "
                + ", ".join(f"{e.id!r} ({e.name!r})" for e in options)
                + ". That is a branch point, and which path binds is a mechanics "
                  "decision this tool does not make. Drop the branches this study "
                  "is not about from `selection`, or split it into one study per "
                  "path."
            )
        if not options:
            raise BrokenChain(
                f"study {study.id!r} stops at node {node!r} "
                f"({topology.node(node).name!r}) with no selected edge left to "
                f"cross, and that is not its `to` node ({study.to_node!r}). The "
                f"selection is not a chain between the two endpoints: "
                + (f"still unused: {sorted(remaining)}" if remaining
                   else "every selected edge is used, so the chain is short")
            )
        edge = options[0]
        del remaining[edge.id]
        nxt = edge.other_end(node)
        transform_id = study.transforms.get(edge.id, edge.transform)
        chain.append(Contribution(
            edge=edge, sign=edge.sign_from(node),
            transform=topology.transform(transform_id),
            entered_at=node, left_at=nxt,
        ))
        node = nxt

    if remaining:
        raise BrokenChain(
            f"study {study.id!r} reached its `to` node {study.to_node!r} with "
            f"selected edges never crossed: {sorted(remaining)}. Those hang off "
            f"the chain (a stub, or a disconnected second component) and their "
            f"values would be silently dropped from the total. Remove them from "
            f"`selection`, or make them part of the chain."
        )
    return chain


def summarize(topology: Topology, study: Study) -> StudyResult:
    """The ordered chain and the one :func:`~tolerance_stack.stack.fold` over it.

    The unit check is the honest half of this function. Every contribution lands
    in its transform's ``units_out``, and contributions in different units are
    **not summed** -- they raise :class:`UnitMismatch`. That is the mechanised
    form of a finding this repo already wrote down by hand: the end-stop
    workbook's raw-millimetre total (``WORKSHEET_end_stop_graft.md`` section 2f)
    sums vertical and tangential contributors in one column and is not a
    physically meaningful number. Converting every contributor into one common
    output quantity, which is what that workbook's own result columns do, is the
    author's job -- and refusing to add millimetres to degrees is the least this
    can do about it.
    """
    chain = traverse(topology, study)
    units = {c.units for c in chain}
    if len(units) > 1:
        by_unit = {}
        for c in chain:
            by_unit.setdefault(c.units, []).append(c.edge.id)
        raise UnitMismatch(
            f"study {study.id!r} mixes output units: "
            + "; ".join(f"{u!r} from {sorted(ids)}" for u, ids in sorted(by_unit.items()))
            + ". A total is only a number when every contributor is in the same "
              "quantity: give each selected edge a transform into the common "
              "output unit (which is what the end-stop workbook's result columns "
              "do), or split the study at the coupling."
        )
    return StudyResult(
        study=study,
        chain=tuple(chain),
        interval=fold(c.term for c in chain),
        units=units.pop() if units else topology.units,
    )


def assembly_rollups(topology: Topology, result: StudyResult
                     ) -> Dict[str, Tuple[Tuple[str, ...], Interval]]:
    """Each assembly's share of a study: ``{part id: (edge ids, interval)}``.

    For every part with children (:meth:`Topology.children_of`) whose subtree
    has an edge in the chain, the one :func:`~tolerance_stack.stack.fold` over
    those contributions' own terms -- the assembly's dimensions and every part
    inside it, signed and weighted as the chain crossed them. It is a path over
    a subset of the chain, never a sum of displayed numbers, which is what lets
    the grid show an assembly as one row with the stack's total unchanged
    (``docs/DAG_TOPOLOGY.md``, "Bodies"). An assembly the chain does not reach
    has no entry.
    """
    out: Dict[str, Tuple[Tuple[str, ...], Interval]] = {}
    for part in topology.parts:
        if not topology.children_of(part.id):
            continue
        inside = set(topology.subtree(part.id))
        mine = [c for c in result.chain if c.edge.part in inside]
        if mine:
            out[part.id] = (tuple(c.edge.id for c in mine),
                            fold(c.term for c in mine))
    return out


def check_study(topology: Topology, study: Study, check_id: str) -> CheckResult:
    """A study's total, checked against one of its authored ``checks`` entries.

    Two shapes, chosen by whether the spec has a ``limit`` -- equivalent in
    power to :meth:`~tolerance_stack.stack.StackDefinition.check`, whose own
    terms may likewise be an external budget or a pure combination of the
    stack's own elements/paths:

    * **With a ``limit``** (added 2026-09-06, handoff ``endstop_location_
      stack``) -- an external budget, most concretely a requirement pulled from
      Polarion. The margin is ``limit - study_total``, folded through the same
      one :func:`~tolerance_stack.stack.fold` every other check in this repo
      uses: a synthetic constant :class:`Dimension` for the limit (``min ==
      max == nominal == limit['value']``, citing ``limit['source_ref']``)
      enters with sign ``+1``, and a synthetic :class:`Dimension` standing in
      for the study's own :class:`StudyResult` (``nominal``/``min``/``max``
      copied from ``result.interval``, citing nothing -- it is a derived
      total, not an authored value) enters with sign ``-1``.
    * **With no ``limit``** (added 2026-09-08, handoff ``topology_schema_v1``
      -- deliverable 1's acid test) -- the criterion applies directly to the
      study's own total. This is the shape a study needs when it already sums
      to the exact quantity a check evaluates, the way ``vpa_output_shank_
      out``'s chain already sums to ``fastener_grip - clamped_stack``: no
      second fold is introduced, because ``result.interval`` is already the
      output of the one ``fold()`` inside :func:`summarize`, and this branch
      hands it to :class:`CheckResult` unchanged rather than folding a limit of
      zero against it (which would negate it, not reproduce it).

    ``CheckResult.verdict`` then reads exactly as an L1 grip check's does:
    ``pass`` iff the interval's worst case stays ``>= 0``.

    ``complete``/``excluded_terms`` ride through from the spec unchanged, the
    same way :meth:`~tolerance_stack.stack.StackDefinition.check` does it --
    authored, not scanned for. A study whose chain still carries `untraced`
    edges is not detected here; the author says so in the spec, because an
    excluded term is by definition a gap with no element to read a confidence
    off of.
    """
    spec = next((c for c in study.checks if c.get("check_id") == check_id), None)
    if spec is None:
        raise StudyError(f"study {study.id!r} has no check {check_id!r}")
    result = summarize(topology, study)

    limit = spec.get("limit")
    if limit is None:
        interval = result.interval
        units = result.units
    else:
        limit_dim = Dimension(
            id=f"{check_id}__limit", name=spec.get("label", check_id),
            nominal=float(limit["value"]), min=float(limit["value"]),
            max=float(limit["value"]),
            source_ref=SourceRef.from_dict(limit["source_ref"]),
        )
        total_dim = Dimension(
            id=f"{check_id}__study_total", name=f"{study.id} total",
            nominal=result.interval.nominal, min=result.interval.min,
            max=result.interval.max,
        )
        interval = fold([Term(limit_dim, sign=1), Term(total_dim, sign=-1)])
        units = limit.get("units", result.units)

    return CheckResult(
        check_id=spec["check_id"],
        label=spec.get("label", spec["check_id"]),
        configuration=spec.get("configuration", {}),
        interval=interval,
        criterion=spec.get("criterion", ">= 0"),
        units=units,
        guidance=spec.get("guidance"),
        complete=bool(spec.get("complete", True)),
        excluded_terms=tuple(spec.get("excluded_terms") or ()),
    )


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------


#: Where a ``dimension_ref``'s repo-relative ``stack`` path is resolved from when
#: :func:`load_topology` is not told otherwise: this package's parent, i.e. the
#: repo root. Named so a caller working against a copy of the tree (a test, a
#: projection builder run from elsewhere) can point it somewhere else.
REPO_ROOT = Path(__file__).resolve().parent.parent


def load_topology(path: str | Path, repo_root: str | Path | None = None,
                  identity_path: str | Path | None = FORGE_IDENTITY_PATH
                  ) -> Topology:
    """Load a topology JSON, resolving every ``dimension_ref`` as it goes.

    A ref is ``{"stack": "<repo-relative path>", "element": "<element id>"}``,
    read through :func:`~tolerance_stack.stack.load_stack` so the referenced file
    gets its own schema check, and each stack file is read once per call.

    A body's ``tags`` are checked against forge's axes at ``identity_path``
    (:func:`forge_axes`); with that file absent nothing is checked.
    """
    root = Path(repo_root) if repo_root is not None else REPO_ROOT
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA_TOPOLOGY:
        raise TopologyError(
            f"{path}: expected schema {SCHEMA_TOPOLOGY!r}, got "
            f"{data.get('schema')!r}")

    edges = [Edge.from_dict(e) for e in data.get("edges", [])]
    cache: Dict[str, Any] = {}
    for edge in edges:
        if edge.dimension_ref is None:
            continue
        ref = edge.dimension_ref
        for key in ("stack", "element"):
            if not ref.get(key):
                raise TopologyError(
                    f"{path}: edge {edge.id!r}: dimension_ref needs a {key!r}, got "
                    f"{ref!r}")
        stack_path = root / ref["stack"]
        if ref["stack"] not in cache:
            if not stack_path.exists():
                raise TopologyError(
                    f"{path}: edge {edge.id!r} references {ref['stack']}, which is "
                    f"not in the tree at {stack_path}. A dimension_ref is a "
                    f"repo-relative path to a committed stack file.")
            cache[ref["stack"]] = load_stack(stack_path)
        stack = cache[ref["stack"]]
        try:
            element = stack.element(ref["element"])
        except KeyError as exc:
            raise TopologyError(
                f"{path}: edge {edge.id!r}: {ref['stack']} has no element "
                f"{ref['element']!r}") from exc
        edge.dimension = Dimension.from_element(element)

    bodies = [Body.from_dict(b) for b in data.get("bodies", [])]
    axes = forge_axes(identity_path)
    for body in bodies:
        check_tags(body.tags, axes, f"body {body.id!r}", path)

    return Topology(
        id=data["id"],
        title=data["title"],
        units=data["units"],
        description=data.get("description"),
        ids_from=data.get("ids_from"),
        walk_order=data.get("walk_order", WALK_ORDERS[0]),
        parts=[Part.from_dict(p) for p in data.get("parts", [])],
        nodes=[Node.from_dict(n) for n in data.get("nodes", [])],
        edges=edges,
        transforms=[Transform.from_dict(t) for t in data.get("transforms", [])],
        bodies=bodies,
        joint=data.get("joint", {}),
        provenance=data.get("provenance", {}),
        notes=data.get("notes", []),
    )


def identity_topology_id(topology: Topology, edge_id: str,
                         topologies: Dict[str, Topology]) -> str:
    """The topology id a feature-identity key on ``edge_id`` carries.

    An edge id a model shares with the model it reuses ids from
    (``ids_from``) names one feature in both, so it has ONE key, the source
    model's: every event about it -- proposed, bound, rejected, superseding --
    is written there, whichever model was open, and a model never has a
    record of its own on a shared id. Any other edge is keyed to its own
    topology. The annotator applies the same rule before it writes
    (``apps/annotate/binding_state.js``, ``AA.identityKey``).
    """
    source = topologies.get(topology.ids_from) if topology.ids_from else None
    if source is not None and edge_id in source._edges:
        return source.id
    return topology.id


def feature_identity_key(topology: Topology, part_id: str, node_id: str,
                         topologies: Dict[str, Topology]) -> Tuple[str, str]:
    """``(topology id, part)`` of the feature-identity key feature
    ``part@node`` carries (handoff ``a_feature_is_bound_once_to_a_set_of_faces``).

    :func:`identity_topology_id`'s rule, for a feature: a node the model shares
    with the model it reuses ids from (``ids_from``), on a part that model also
    puts there, is ONE feature in both, keyed under the source model; anything
    else is keyed to its own model. Since 2026-11-19 (handoff
    ``a_link_is_a_machined_part_and_two_bearings_each_two_races``) the same
    holds for a node this model states on a part INSIDE the part the source
    model puts it on (:func:`check_shared_ids`' one latitude): it is still the
    source's feature, keyed ``source@<the source's part>``, so a binding made
    on either model is the one record both read and write. The topology
    projection writes it on every feature (``model.features[].identity``), so
    no browser asks.
    """
    source = topologies.get(topology.ids_from) if topology.ids_from else None
    if source is not None and node_id in source._nodes:
        theirs = source.node(node_id).parts
        if part_id in theirs:
            return source.id, part_id
        if part_id in topology._parts:
            for there in theirs:
                if there in topology._parts and topology.within(part_id, there):
                    return source.id, there
    return topology.id, part_id


def feature_identity_topology_id(topology: Topology, part_id: str, node_id: str,
                                 topologies: Dict[str, Topology]) -> str:
    """The topology id of :func:`feature_identity_key`."""
    return feature_identity_key(topology, part_id, node_id, topologies)[0]


def check_shared_ids(mine: Topology, theirs: Topology) -> int:
    """How many node and edge ids ``mine`` shares with ``theirs``, the model
    it reuses ids from (``ids_from``, ``docs/DAG_TOPOLOGY.md`` "Models");
    :class:`TopologyError` where a shared id means something else in each.

    A shared id names one feature, so the 3D surface reads the other model's
    bindings and sweeps on it: a node keeps its kind and its parts, an edge
    its kind, ends, part and interface. One latitude (2026-11-19): a finer
    model may state the feature on the member that carries it -- a node the
    other model puts on part P may sit here on a part inside P, and an
    edge's part likewise. Every part keeps its one-for-one match, so a node
    moved onto an unrelated part is still refused."""

    def same_part(here: Optional[str], there: Optional[str]) -> bool:
        if here is None or there is None:
            return here == there
        return here in mine._parts and there in mine._parts and mine.within(here, there)

    def same_parts(here: Tuple[str, ...], there: Tuple[str, ...]) -> bool:
        if len(here) != len(there):
            return False
        return any(all(same_part(h, t) for h, t in zip(here, order))
                   for order in ([there] if len(there) < 2 else [there, there[::-1]]))

    shared = 0
    for node in mine.nodes:
        other = theirs._nodes.get(node.id)
        if other is None:
            continue
        shared += 1
        if node.kind != other.kind or not same_parts(node.parts, other.parts):
            raise TopologyError(
                f"topology {mine.id!r}: node {node.id!r} is {node.kind!r} on "
                f"{list(node.parts)}, and in {theirs.id!r}, whose ids it reuses, "
                f"{other.kind!r} on {list(other.parts)}. A shared id names one "
                f"feature: on the same parts, or on a part inside each.")
    for edge in mine.edges:
        other = theirs._edges.get(edge.id)
        if other is None:
            continue
        shared += 1
        if ((edge.kind, edge.from_node, edge.to_node, edge.interface)
                != (other.kind, other.from_node, other.to_node, other.interface)
                or not same_part(edge.part, other.part)):
            raise TopologyError(
                f"topology {mine.id!r}: edge {edge.id!r} is not the edge "
                f"{theirs.id!r}, whose ids it reuses, names by that id (kind, "
                f"ends, part and interface; a part may be one inside the other's).")
    return shared


def in_model_order(topologies: Iterable[Any]) -> List[Any]:
    """``topologies`` with every model ahead of the model it reuses ids from.

    The nav opens the first model when the reader has chosen none, so a
    model that supersedes another by reusing its ids is the default. Each
    item is a :class:`Topology` or a tuple ending in one; otherwise the given
    (file-name) order is kept.
    """
    items = list(topologies)

    def topo(item: Any) -> Topology:
        return item[-1] if isinstance(item, tuple) else item

    position = {topo(item).id: i for i, item in enumerate(items)}

    def rank(item: Any) -> Tuple[int, int]:
        t, hops = topo(item), 0
        seen = {t.id}
        # The model a chain of ids_from ends at keeps its place; each model
        # reusing it sits one place ahead per hop.
        while t.ids_from and t.ids_from in position and t.ids_from not in seen:
            seen.add(t.ids_from)
            t = topo(items[position[t.ids_from]])
            hops += 1
        return (position[t.id], -hops)

    return sorted(items, key=rank)


def load_study(path: str | Path,
               identity_path: str | Path | None = FORGE_IDENTITY_PATH) -> Study:
    """Load a study JSON file; its ``tags`` are checked as a topology's are."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA_STUDY:
        raise StudyError(
            f"{path}: expected schema {SCHEMA_STUDY!r}, got {data.get('schema')!r}")
    study = Study.from_dict(data)
    try:
        check_tags(study.tags, forge_axes(identity_path), f"study {study.id!r}",
                   path)
    except TopologyError as exc:
        raise StudyError(str(exc)) from None
    return study


# ---------------------------------------------------------------------------
# Small shared helpers
# ---------------------------------------------------------------------------


def _edge_named_by(topology: Topology, study: "Study", edge_id: str,
                   where: str) -> Edge:
    """``topology.edge(edge_id)``, re-raised as a :class:`StudyError`.

    A typo'd edge id in a study document is the likeliest authoring slip there
    is, and it used to surface as a bare ``KeyError`` naming only the topology --
    outside :class:`StudyError`, which is the class every consumer of this module
    is told to catch and render (the viewer handoff's brief says so in as many
    words). So the study's own errors are one class, and the message says which
    field the bad id was written in.
    """
    try:
        return topology.edge(edge_id)
    except KeyError:
        raise StudyError(
            f"study {study.id!r}: {where} names edge {edge_id!r}, which topology "
            f"{topology.id!r} does not have. Study documents reference a "
            f"topology's ids; nothing here creates one.") from None


def _refuse_a_cycle(study: "Study", selected: Dict[str, Edge]) -> None:
    """Raise :class:`CycleDetected` if the selection's subgraph closes a ring.

    Union-find over the selected edges in the order the study lists them, so the
    edge reported is the one whose *addition* closed the ring. That is not the
    only edge on the cycle and does not claim to be -- it is the one a reader can
    remove to make the selection a chain, which is the actionable answer.
    """
    parent: Dict[str, str] = {}

    def find(node: str) -> str:
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for edge_id in study.selection:
        edge = selected[edge_id]
        a, b = find(edge.from_node), find(edge.to_node)
        if a == b:
            raise CycleDetected(
                f"study {study.id!r}: edge {edge_id!r} ({selected[edge_id].name!r}) "
                f"closes a loop -- its two interfaces {edge.from_node!r} and "
                f"{edge.to_node!r} are already joined by other edges in this "
                f"selection. A study is a chain between two locations, not a "
                f"circuit: drop this edge, and if the loop closure is the quantity "
                f"you are after, name it in `closes` and let the study's two "
                f"endpoints be its ends."
            )
        parent[a] = b


def _unique(what: str, items: Iterable[Any]) -> Dict[str, Any]:
    """``{id: item}``, refusing a duplicate id by name rather than by count."""
    out: Dict[str, Any] = {}
    for item in items:
        if item.id in out:
            raise TopologyError(f"duplicate {what} id {item.id!r}")
        out[item.id] = item
    return out


def _get(what: str, table: Dict[str, Any], key: str, owner: str) -> Any:
    try:
        return table[key]
    except KeyError:
        raise KeyError(f"{owner!r} has no {what} {key!r}") from None
