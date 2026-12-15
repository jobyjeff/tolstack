"""How a feature's deviation reaches **every joint on its body**, and through linkage's sweep, the measure.

Added 2026-12-01 by handoff ``a_features_deviation_reaches_every_joint_on_its_body``:
row S7 and the first half of S13 of ``docs/SCOPE_end_stop_feature_solver.md``.
The rule table (:mod:`tolerance_stack.zone_rules`) says which zone an edge is on
which feature; this module says, for that zone, how much blade pitch each of the
feature's freedoms is worth -- **derived**, from the model's graph, the frames
projection and linkage's published sweep. Nothing is attached by hand.

tolstack still never solves or differentiates a mechanism. linkage does, and its
sweep is cited: ``sensitivity.by_measure`` is the measure per unit of every joint
centre's coordinates, every joint axis's components and each link's length. What
this module adds is rigid-body arithmetic **inside one body**: a deviation of a
feature moves the joints located through it, a translation by itself and a tilt
by the lever arm between the feature and the joint, and turns a joint's axis.

The joints of a body
--------------------

:func:`load_sweep_geometry` reads the sweep's ``geometry.features[]``: each
parameter label (``pitch_link.point_a[2]``) names its joint, its attribute
(``point_a``, ``axis_b``, ``u_a`` ...), its component, the body it rides on and
the model node it is. A joint's three components are one :class:`JointParameter`.
A link's ``length`` is its own parameter. The node linkage names for a ball
joint is the link's own sphere centre; the body-side node is the ball centre at
the other end of the ``spherical`` fit (:func:`body_side_node`).

The parameters are written in each body's **own** frame. For the base and the
pitch plate that is the assembly frame at the as-modelled pose; for the blade it
is the assembly frame at 0 degrees pitch (linkage's ``build_mechanism_p1``). The
frames projection is at the as-modelled pose throughout, so
:func:`load_sweep_geometry` derives, per body, the rigid map from its own frame
to the as-modelled one (:attr:`SweepGeometry.to_model`) from the sweep itself:
a joint point's own value, and its world position at a sweep point carried back
through that body's pose. Nothing about the 72 degrees is typed in.

Which joints an edge moves
--------------------------

Inside a body the parts' features form a graph: dimensions inside a part,
fits and shared mating surfaces between parts (:func:`body_graph`). Each body
has a **root** -- the feature everything else is held from. The edge's zone is
a deviation of one feature (the zone's ``feature``) relative to the other end;
the end farther from the root moves (:func:`moving_end`), so where the root sits
on the bounded feature's side the other end moves by the inverse.

What moves with it is what the moving end **dominates**: every feature no path
from the root reaches without passing through it (:func:`dominated`). A loop
entirely beyond the moving end (a bushing pressed into a bore and seated on a
face located from that bore) moves as one with it; nothing needs resolving.
Two refinements (2026-12-09): a dimension measured from a face its part is held
by moves its other end (:func:`held_face_moving_end`), and of the dimension's
own part, a path through a part it holds does not count (:func:`held_downstream`):
the piston heads do not place the body's shoulder they sit on.

A loop that straddles the boundary is a part reached from the moved region and
from the still region at once. A part is rigid, so it cannot be split; it moves
by what its attachment to the still region allows. Where that attachment is a
compound joint :func:`~tolerance_stack.zone_rules.reduce_joint` recognises -- a
seat, a pilot, a fastener pattern -- each member holds its own freedoms, so the
part moves by the deviation **projected onto the freedoms its moved members
hold**, expressed at the joint's origin (the pilot's axis where it crosses the
seat's plane). Anything else is a gap, ``unresolved_loop``, naming the
interfaces (:data:`PROPAGATION_GAP_REASONS`). The edge's own part is the one part
allowed to come apart: its dimension is the deviation.

The root does not matter where nothing references a body: moving every joint of
one body by one rigid motion must change the measure by nothing
(:func:`rigid_motion_residuals`). The sweep says that holds for the pitch plate,
and for the base and the blade in every translation and every turn but one: the
turn about the blade's pitch axis, worth exactly a degree per degree, because
blade pitch is the blade's turn about that axis read against the base. There
the root is a decision, and it is the measure's own reference: the hub for the
base, the blade root for the blade (``scripts/build_feature_sensitivities.py``,
``BODY_ROOTS``).

The matrix
----------

For each freedom ``f`` of the zone, the gradient is

    g_f = sum over moved joint points   (sweep sensitivity) . (motion of the point per unit f)
        + sum over moved joint axes     (sweep sensitivity) . (turn of the axis per unit f)

with the motion read off the twist :func:`~tolerance_stack.feature_dof.carry_point`
and :func:`~tolerance_stack.feature_dof.carry_direction` describe, in the
as-modelled frame. That is a **coefficient**: blade pitch per unit of one
freedom. The zone's closed forms (:mod:`tolerance_stack.feature_dof`) turn it
into the worst case and the RSS half-range over the zone. Nothing here adds two
contributors together: a row is one zone, and folding the rows is the next
link's (``fold()``'s).

A link is its length
--------------------

A link (``kind: link``) is posed by its two ball centres, so the only thing a
feature on it can do to the mechanism is move one centre along the line between
them: the centre's motion dotted with that line, times the sweep's
``<joint>.length`` sensitivity (:func:`link_gradient`). A ball's play
(``spherical``) enters the same way, as the ball's centre offset along the line
(:func:`ball_gradient`).

A stop is a contact
-------------------

Added 2026-12-03 by handoff ``each_stop_is_a_contact_between_two_faces`` (row
S9). At a stop the plate is not held along its slide by the driver but by two
faces touching: one of the base, one of the plate (:class:`Contact`, read off
the study by :func:`stop_contacts`). The sweep differentiates by the driver's
value, so the contact enters through it: a deviation's motion of either face,
and of the slide that re-poses the plate (:func:`contact_columns`), closes the
ring's centre along the plate's approach by ``closure . x`` and tilts one face
against the other by ``tilt(x)``. The faces meet first on the **outer rim of
the overlap of their two rings, at the point ``c + r (t x d)``** -- ``t`` the
unit relative tilt across the approach ``d``: the side the tilt brings
together -- so the plate moves along its slide by ``closure . x - r ||tilt(x)||``
over ``a_slide . d`` and the measure by the driver's sensitivity times the
driver's change. The driver's own geometry is not read at a stop. The zone's
worst case under that is :func:`feature_dof.contact_worst_case
<tolerance_stack.feature_dof.contact_worst_case>`, a closed form pinned against
a brute force over the ring.

```claim
metric: one_fold_rule
exceptions: workbook_corner
```
"""

from __future__ import annotations

import json
import math
import re
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

from . import feature_dof as fd
from . import zone_rules as zr
from .kinematic import load_sweep
from .topology import Edge, Topology, load_study, traverse

Vector = Tuple[float, float, float]
Matrix3 = Tuple[Vector, Vector, Vector]

# ---------------------------------------------------------------------------
# Vocabularies
# ---------------------------------------------------------------------------

#: What one zone's propagated result is.
RESULT_STATUSES = ("derived", "gap")

#: Why the propagation, past a zone the rule table gave, cannot derive a
#: sensitivity. A zone's own gap keeps :data:`zone_rules.GAP_REASONS
#: <tolerance_stack.zone_rules.GAP_REASONS>`' word.
PROPAGATION_GAP_REASONS = (
    "no_body",            # the feature's part moves with no body the sweep poses
    "other_occurrence",   # the frame is another occurrence's than the one the sweep poses
    "unresolved_loop",    # a part is reached two ways the reduction does not resolve
    "no_joint_frame",     # a compound joint's projection needs a frame its members lack
    "no_link_end",        # a link's centre has no frame on the feature's occurrence
    "held_by_the_feature",  # the bounded feature is how its own part is held to the root's
    "second_pilot",       # a part the deviation reaches is held by two pilots that are not two supports
    "faces_disagree",     # two members hold one freedom of a part and the deviation moves one
    "unframed_support",   # a support of a shaft held at two places has no frame to place its point
    "unreached",          # no path in the edge's model reaches the feature from its body's root
    "unframed_contact",   # the deviation reaches a stop whose two faces have no frame to meet in
    "contact_no_closed_form",  # the deviation tilts a stop's contact in a way no closed form covers
    "no_clocking_rule",   # the callout bounds a pattern's clocking, and no rule reads a clocking from a position
)

#: How a stop's contact is read off the study (:func:`stop_contacts`): the gap
#: between the two bodies a stack ``closes`` (the low stop's travel), or the
#: node where a stack's chain crosses from one body to the other (the feather
#: contact, a face of each).
CONTACT_SOURCES = ("closes", "crossing")

#: When a stop's two faces are one contact: the plate's face within
#: ``normal_deg`` of facing the base's, and its centre within ``centre_mm`` of
#: the base face's normal line through its centre -- the faces' own fit
#: (``feature_geometry``) puts a coaxial pair's origins within a few microns,
#: so 0.05 mm is a pair drawn on one axis and a larger miss is not one ring.
CONTACT_TOLERANCES: Dict[str, float] = {
    "normal_deg": 1.0,
    "centre_mm": 0.05,
}

#: What kind of answer a ``derived`` row is (2026-12-02, option (a) of
#: ``ISSUE_20261202_eight_of_the_eleven_derived_sensitivity_rows_are_zeros_or_past_first_order_and_the_status_does_not_say_so.md``).
#: Every derived row carries exactly one, first that applies:
#:
#: * ``held`` -- a fit that allows nothing (a ``none`` zone): zero by construction;
#: * ``locates_no_joint`` -- the feature moves no joint the sweep differentiates
#:   by, nor either face of a stop's contact or the slide it is held along
#:   (:func:`contact_columns`): zero, and a number the study may fold as such;
#: * ``past_first_order`` -- the worst deviation moves a joint further than
#:   :data:`FIRST_ORDER_TRAVEL`: the linear number is not good there;
#: * ``first_order`` -- a number the composed study may fold.
DERIVED_QUALIFIERS = ("held", "locates_no_joint", "past_first_order", "first_order")

#: Every word a gap's ``reason`` may be.
GAP_REASONS = zr.GAP_REASONS + PROPAGATION_GAP_REASONS

#: The frames projection's ``occurrence.which`` words that name the occurrence
#: linkage's sweep poses (the part has one, or the model declares it).
SWEPT_OCCURRENCES = zr.POSED_OCCURRENCES

#: How a joint parameter is read: a point (moved by a twist) or a direction
#: (turned by one). The sweep's attribute names, by kind.
POINT_ATTRIBUTES = ("point_a", "point_b")
DIRECTION_ATTRIBUTES = ("axis_a", "axis_b", "u_a", "w_a", "u_b", "w_b")

#: A twist's three translations and three turns about the base axes, the order
#: :func:`rigid_motion_residuals` reports them in.
RIGID_MOTIONS = ("shift_x", "shift_y", "shift_z", "turn_x", "turn_y", "turn_z")

#: Above this many millimetres of joint travel -- how far the zone's worst
#: deviation moves the joint the furthest, its shift plus its tilt times the
#: lever arm -- a row is past first order, and says so rather than printing a
#: number as if it were good. The joint's travel, not the feature's tilt, is
#: what breaks the linear answer (decision 11 of
#: ``REVIEW_20261202_one_joint_by_hand.md``): the lug's 0.061 rad re-solves
#: within 0.74%, the old mount bore's 4.8 mm of travel was 17% off. Measured
#: 2026-12-02 by ``linkage.resolve`` (run ``vpa-pitch-p2-20261105-204957``) on
#: six rows of the end-stop study, each at its worst deviation and at twice and
#: four times it: the re-solve's gap grows with the travel, at 3.3 to 3.7% per
#: mm on the tangential link's two joints and 1.7% per mm on the pitch link's,
#: so the linear answer reaches 1% off at 0.27 to 0.31 mm on the first and about
#: 0.6 mm on the second. 0.3 mm puts every row measured at its own zone on the
#: right side of 1% -- the lug (0.27 mm, 0.46%) under, the rebound mount bore
#: (0.33 mm, 1.2%) over (the lesson's "Past first order" table).
FIRST_ORDER_TRAVEL = 0.3

#: Above this many millimetres of the driver's own travel -- how far a stop's
#: contact slides the plate under the zone's worst deviation -- a row is past
#: first order too. The driver moves along the sweep's own path, so it is not
#: joint travel off the path and :data:`FIRST_ORDER_TRAVEL` does not read it.
#: Measured 2026-12-03 by ``linkage.resolve`` (run
#: ``vpa-pitch-p2-20261105-204957``) on the stop rows at 1x, 2x and 4x their
#: worst deviation: the re-solve's gap grows at about 1.7% per mm of driver at
#: -7 (0.17% at 0.1 mm, 0.86% at 0.5, 1.67% at 1.0) and 0.53% per mm at +72, so
#: the linear answer reaches 1% off at about 0.6 mm at -7. 0.5 mm keeps every
#: row measured at its own zone on the right side of 1%.
FIRST_ORDER_DRIVER = 0.5

#: How far a body's frame map may miss a joint the sweep records, in mm and in
#: a unit direction's components, before :func:`load_sweep_geometry` refuses it.
FRAME_MAP_TOLERANCE = 1e-6

#: When a shaft's two supports (``zone_rules.HELD_SHAPES``' ``two_supports``)
#: are one line: each support's axis within ``axis_deg`` of the line through
#: their two points -- which also bounds how far one point sits off the other's
#: axis, to the span times its tangent. ``feature_geometry.PATTERN_TOLERANCES``'
#: parallel-holes angle, for the reason it is that number: it is how parallel
#: two bores' fitted axes are when they are drilled as one. A pair that misses
#: is two pilots that are not one shaft's supports, and stops the row.
TWO_SUPPORT_TOLERANCES: Dict[str, float] = {
    "axis_deg": 1.0,
}

_LABEL = re.compile(r"^(?P<joint>[^.]+)\.(?P<attribute>[^\[]+)(?:\[(?P<index>\d)\])?$")

# ---------------------------------------------------------------------------
# Small vector arithmetic (three components, stdlib only)
# ---------------------------------------------------------------------------


def _v(values: Sequence[float]) -> Vector:
    x, y, z = (float(c) for c in values)
    return (x, y, z)


def _add(a: Vector, b: Vector) -> Vector:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _sub(a: Vector, b: Vector) -> Vector:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _scale(k: float, a: Vector) -> Vector:
    return (k * a[0], k * a[1], k * a[2])


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return math.fsum(x * y for x, y in zip(a, b))


def _cross(a: Vector, b: Vector) -> Vector:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a: Sequence[float]) -> float:
    return math.sqrt(math.fsum(c * c for c in a))


def _unit(a: Vector) -> Vector:
    n = _norm(a)
    if n == 0.0:
        raise ValueError("a zero vector has no direction")
    return _scale(1.0 / n, a)


def _apply(m: Matrix3, a: Vector) -> Vector:
    return (_dot(m[0], a), _dot(m[1], a), _dot(m[2], a))


def _transpose(m: Matrix3) -> Matrix3:
    return ((m[0][0], m[1][0], m[2][0]), (m[0][1], m[1][1], m[2][1]),
            (m[0][2], m[1][2], m[2][2]))


def _matmul(a: Matrix3, b: Matrix3) -> Matrix3:
    bt = _transpose(b)
    return tuple(tuple(_dot(row, col) for col in bt) for row in a)  # type: ignore[return-value]


def rotation_from_rotvec(rotvec: Sequence[float]) -> Matrix3:
    """Rodrigues: the rotation of ``|rotvec|`` radians about ``rotvec`` (linkage's pose)."""
    r = _v(rotvec)
    angle = _norm(r)
    if angle == 0.0:
        return ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    k = _scale(1.0 / angle, r)
    c, s, t = math.cos(angle), math.sin(angle), 1.0 - math.cos(angle)
    x, y, z = k
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y),
            (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def _triad(a: Vector, b: Vector) -> Matrix3:
    """Columns: ``a`` normalised, the part of ``b`` across it, their cross."""
    e1 = _unit(a)
    e2 = _unit(_sub(b, _scale(_dot(b, e1), e1)))
    e3 = _cross(e1, e2)
    return _transpose((e1, e2, e3))


# ---------------------------------------------------------------------------
# The sweep's joints
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class JointParameter:
    """One joint attribute the sweep differentiates by: three labels, or one for a length.

    ``kind`` is ``point``, ``direction`` or ``length``; ``node`` the model node
    linkage names for it (in ``topology``), ``body`` the body it rides on.
    """

    joint: str
    attribute: str
    kind: str
    labels: Tuple[str, ...]
    body: Optional[str]
    node: Optional[str]
    topology: Optional[str]
    value: Tuple[float, ...]

    @property
    def name(self) -> str:
        return f"{self.joint}.{self.attribute}"


@dataclass(frozen=True)
class BodyMap:
    """A body's own frame to the as-modelled assembly frame: ``x_model = rotation x + translation``.

    ``residual`` is the largest miss over every joint point and axis the map
    was checked against, at both points it was derived at.
    """

    body: str
    rotation: Matrix3
    translation: Vector
    residual: float
    checked: Tuple[str, ...]

    def point(self, p: Sequence[float]) -> Vector:
        return _add(_apply(self.rotation, _v(p)), self.translation)

    def direction(self, a: Sequence[float]) -> Vector:
        return _apply(self.rotation, _v(a))


@dataclass
class SweepGeometry:
    """What this module reads of one ``linkage-sweep/v1`` artifact."""

    path: Path
    run_id: str
    parameters: Tuple[str, ...]
    jacobian: Dict[str, List[List[float]]]
    measure_values: Dict[str, Tuple[float, ...]]
    joints: Dict[str, JointParameter]
    bodies: Tuple[str, ...]
    links: Dict[str, Tuple[str, ...]]
    to_model: Dict[str, BodyMap]
    world: List[Dict[str, Any]]

    def sensitivity(self, measure: str, labels: Sequence[str], point: int) -> Vector:
        rows = self.jacobian[measure]
        return tuple(float(rows[self.parameters.index(label)][point])  # type: ignore[return-value]
                     for label in labels)

    def on_body(self, body: str) -> List[JointParameter]:
        return [p for p in self.joints.values() if p.body == body and p.kind != "length"]

    def length(self, joint: str) -> JointParameter:
        return self.joints[f"{joint}.length"]

    def model_point(self, param: JointParameter) -> Vector:
        """A joint point where the frames projection would put it (the as-modelled pose)."""
        return self.to_model[param.body].point(param.value)

    def model_direction(self, param: JointParameter) -> Vector:
        return self.to_model[param.body].direction(param.value)

    def model_sensitivity(self, measure: str, param: JointParameter, point: int) -> Vector:
        """The measure per unit of the parameter, moved in the as-modelled frame:
        ``R g`` for a parameter written in its body's own frame ``R`` maps out of."""
        g = self.sensitivity(measure, param.labels, point)
        return self.to_model[param.body].direction(g)


def _parse_label(label: str) -> Tuple[str, str, Optional[int]]:
    m = _LABEL.match(label)
    if not m:
        raise ValueError(f"sweep parameter {label!r} is not <joint>.<attribute>[i]")
    index = m.group("index")
    return m.group("joint"), m.group("attribute"), int(index) if index is not None else None


def load_sweep_geometry(path: str | Path, map_points: Sequence[int] = (0, -1)) -> SweepGeometry:
    """The sweep's joints, its Jacobian and each body's frame map.

    The map is derived at the sweep points ``map_points`` (the first and the
    last by default) and must agree with every joint the sweep records to
    :data:`FRAME_MAP_TOLERANCE` at both, or it is refused.
    """
    path = Path(path)
    sweep = load_sweep(path)
    raw = json.loads(path.read_text(encoding="utf-8"))
    names = list((raw.get("geometry") or {}).get("names") or ())
    values = list((raw.get("geometry") or {}).get("values") or ())
    features = sweep.features or {}
    grouped: Dict[Tuple[str, str], List[Tuple[Optional[int], str, float]]] = {}
    for name, value in zip(names, values):
        joint, attribute, index = _parse_label(name)
        grouped.setdefault((joint, attribute), []).append((index, name, float(value)))
    joints: Dict[str, JointParameter] = {}
    for (joint, attribute), items in grouped.items():
        items.sort(key=lambda item: -1 if item[0] is None else item[0])
        first = features.get(items[0][1], {})
        if attribute in POINT_ATTRIBUTES:
            kind = "point"
        elif attribute in DIRECTION_ATTRIBUTES:
            kind = "direction"
        elif attribute == "length":
            kind = "length"
        else:
            continue  # the driver: not a geometry parameter a feature moves
        joints[f"{joint}.{attribute}"] = JointParameter(
            joint=joint, attribute=attribute, kind=kind,
            labels=tuple(item[1] for item in items), body=first.get("body"),
            node=first.get("node"), topology=first.get("topology"),
            value=tuple(item[2] for item in items))
    bodies = tuple(b["name"] for b in raw.get("bodies") or ())
    links = {l["joint"]: tuple(l.get("parts") or ()) for l in raw.get("links") or ()}
    points = raw.get("points") or []
    picks = sorted({i % len(points) for i in map_points})
    to_model = {body: _body_map(body, joints, points, picks) for body in bodies}
    return SweepGeometry(path=path, run_id=sweep.run_id, parameters=sweep.parameters,
                         jacobian=sweep.jacobian, measure_values=sweep.measure_values,
                         joints=joints, bodies=bodies, links=links, to_model=to_model,
                         world=points)


def _body_map(body: str, joints: Mapping[str, JointParameter], points: Sequence[Mapping[str, Any]],
              picks: Sequence[int]) -> BodyMap:
    """Fit ``local -> as-modelled`` for ``body`` from its joint points and axes,
    each carried back to the as-modelled pose through the body's pose."""
    pairs_p: List[Tuple[str, Vector, Vector]] = []
    pairs_a: List[Tuple[str, Vector, Vector]] = []
    maps: List[BodyMap] = []
    for i in picks:
        pose = (points[i].get("poses") or {}).get(body)
        if pose is None:
            raise ValueError(f"sweep point {i} carries no pose for body {body!r}")
        r_inv = _transpose(rotation_from_rotvec(pose["rotvec"]))
        t = _v(pose["translation"])
        pairs_p, pairs_a = [], []
        for param in joints.values():
            if param.body != body:
                continue
            world = (points[i].get("joints") or {}).get(param.joint) or {}
            if param.kind == "point":
                at = world.get(f"{param.attribute}_world")
                if at is not None:
                    pairs_p.append((param.name, _v(param.value), _apply(r_inv, _sub(_v(at), t))))
            elif param.kind == "direction" and param.attribute.startswith("axis"):
                at = world.get("axis_world")
                if at is not None:
                    pairs_a.append((param.name, _v(param.value), _apply(r_inv, _v(at))))
        if not pairs_p:
            raise ValueError(f"body {body!r} has no joint point the sweep records in the world")
        origin_local, origin_model = pairs_p[0][1], pairs_p[0][2]
        vectors = [(_sub(p, origin_local), _sub(q, origin_model)) for _, p, q in pairs_p[1:]]
        vectors += [(p, q) for _, p, q in pairs_a]
        vectors = [(p, q) for p, q in vectors if _norm(p) > FRAME_MAP_TOLERANCE]
        best = None
        for j in range(len(vectors)):
            for k in range(j + 1, len(vectors)):
                spread = _norm(_cross(_unit(vectors[j][0]), _unit(vectors[k][0])))
                if best is None or spread > best[0]:
                    best = (spread, j, k)
        if best is None or best[0] < 1e-3:
            raise ValueError(f"body {body!r}: its joints do not span two directions, so no "
                             f"frame map can be read off them")
        _, j, k = best
        rotation = _matmul(_triad(vectors[j][1], vectors[k][1]),
                           _transpose(_triad(vectors[j][0], vectors[k][0])))
        translation = _sub(origin_model, _apply(rotation, origin_local))
        miss = max([_norm(_sub(_add(_apply(rotation, p), translation), q)) for _, p, q in pairs_p]
                   + [_norm(_sub(_apply(rotation, p), q)) for _, p, q in pairs_a])
        maps.append(BodyMap(body, rotation, translation, miss,
                            tuple(n for n, _, _ in pairs_p + pairs_a)))
    first = maps[0]
    residual = max(m.residual for m in maps)
    for other in maps[1:]:
        for name, p, _ in pairs_p:
            residual = max(residual, _norm(_sub(first.point(p), other.point(p))))
    if residual > FRAME_MAP_TOLERANCE:
        raise ValueError(f"body {body!r}: the frame map misses the sweep's own joints by "
                         f"{residual:.3g} -- the body is not rigid in the artifact, or a "
                         f"joint is assigned to the wrong body")
    return BodyMap(body, first.rotation, first.translation, residual, first.checked)


def stop_points(sweep: SweepGeometry, measure: str, targets: Mapping[str, float]) -> Dict[str, int]:
    """The sweep point whose measure is nearest each stop's target -- by value,
    as :func:`tolerance_stack.kinematic.stop_index` finds it."""
    values = sweep.measure_values[measure]
    return {stop: min(range(len(values)), key=lambda i: abs(values[i] - target))
            for stop, target in targets.items()}


def rigid_motion_residuals(sweep: SweepGeometry, measure: str, body: str,
                           point: int) -> Dict[str, float]:
    """The measure's change when **every** joint of ``body`` moves by one rigid
    motion: a unit shift along, or a unit turn (radians) about, each axis of the
    body's own frame, about its origin. Zero for a body the measure does not
    reference (moving all of a body's joints together is a relabelling of the
    body, which the solved pose absorbs)."""
    out: Dict[str, float] = {}
    params = sweep.on_body(body)
    for k, motion in enumerate(RIGID_MOTIONS):
        e = [0.0, 0.0, 0.0]
        e[k % 3] = 1.0
        axis = _v(e)
        terms = []
        for p in params:
            g = sweep.sensitivity(measure, p.labels, point)
            if k < 3:
                moved = axis if p.kind == "point" else (0.0, 0.0, 0.0)
            else:
                moved = _cross(axis, _v(p.value))
            terms.append(_dot(g, moved))
        out[motion] = math.fsum(terms)
    return out


# ---------------------------------------------------------------------------
# The stops: the driver, the slide and each stop's contact
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Drive:
    """The sweep's driver and the slide it drives along.

    ``joint`` is the driver (``axial_position``: ``axis_a . (p_B - p_A) =
    value``), ``base`` its ``A`` body and ``plate`` its ``B``; ``slide`` the
    joint between the same two bodies that carries a triad on the plate's side
    (``u_b``, ``w_b``), which holds the plate across its axis and in tilt.
    """

    joint: str
    value_label: str
    base: str
    plate: str
    slide: str


def drive_of(sweep: SweepGeometry) -> Optional[Drive]:
    """The sweep's one driver and its slide, read off the parameters -- ``None``
    where the sweep has no driver or no such slide (a synthetic sweep)."""
    drivers = [p for p in sweep.parameters if p.endswith(".value")]
    if len(drivers) != 1:
        return None
    joint = drivers[0][:-len(".value")]
    a, b = sweep.joints.get(f"{joint}.point_a"), sweep.joints.get(f"{joint}.point_b")
    if a is None or b is None or sweep.joints.get(f"{joint}.axis_a") is None:
        return None
    slides = sorted({p.joint for p in sweep.joints.values() if p.joint != joint
                     and sweep.joints.get(f"{p.joint}.point_a") is not None
                     and sweep.joints[f"{p.joint}.point_a"].body == a.body
                     and sweep.joints.get(f"{p.joint}.point_b") is not None
                     and sweep.joints[f"{p.joint}.point_b"].body == b.body
                     and f"{p.joint}.u_b" in sweep.joints and f"{p.joint}.w_b" in sweep.joints})
    if len(slides) != 1:
        return None
    return Drive(joint, drivers[0], a.body, b.body, slides[0])


def stop_map(sweep: SweepGeometry, body: str, onto: str, point: int) -> BodyMap:
    """``body``'s as-modelled frame to ``onto``'s, with both posed as the sweep
    poses them at ``point``: the plate at a stop, read in the base's frame.
    Every pose comes from the sweep (``points[i].poses``); nothing is typed in."""
    def pose(name: str) -> Tuple[Matrix3, Vector]:
        p = (sweep.world[point].get("poses") or {}).get(name)
        if p is None:
            raise ValueError(f"sweep point {point} carries no pose for body {name!r}")
        return rotation_from_rotvec(p["rotvec"]), _v(p["translation"])

    rb, tb = pose(body)
    ro, to = pose(onto)
    mb, mo = sweep.to_model[body], sweep.to_model[onto]

    def carry(p: Sequence[float]) -> Vector:
        local = _apply(_transpose(mb.rotation), _sub(_v(p), mb.translation))
        world = _add(_apply(rb, local), tb)
        return mo.point(_apply(_transpose(ro), _sub(world, to)))

    rotation = _matmul(mo.rotation, _matmul(_transpose(ro), _matmul(rb, _transpose(mb.rotation))))
    return BodyMap(f"{body}->{onto}", rotation, carry((0.0, 0.0, 0.0)), 0.0, ())


@dataclass(frozen=True)
class Contact:
    """One stop's contact: a face on the base and a face on the plate, touching.

    ``centre`` is the base face's origin and ``approach`` the way the plate
    moves to close the contact (the base face's normal, reversed), both in the
    base's as-modelled frame; ``first`` and ``second`` complete the triad
    across it. The faces meet across the overlap of their two rings, from
    ``inner_radius`` to ``radius``.
    """

    stop: str
    source: str
    interface: str
    topology: str
    base_node: str
    plate_node: str
    base_token: str
    plate_token: str
    centre: Vector
    approach: Vector
    first: Vector
    second: Vector
    radius: float
    inner_radius: float
    radii: Mapping[str, Tuple[float, float]] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {"source": self.source, "interface": self.interface, "topology": self.topology,
                "base_face": self.base_token, "plate_face": self.plate_token,
                "centre": list(self.centre), "approach": list(self.approach),
                "radius": self.radius, "inner_radius": self.inner_radius,
                "faces": {k: {"inner_radius": v[0], "outer_radius": v[1]}
                          for k, v in self.radii.items()}}


def _crossings(topology: Topology, chain_nodes: Iterable[str], bodies: Tuple[str, str]
               ) -> List[str]:
    out = []
    for node_id in chain_nodes:
        try:
            on = set(topology.node_bodies(node_id))
        except KeyError:
            continue
        if set(bodies) <= on and node_id not in out:
            out.append(node_id)
    return out


def _closing_gap(topology: Topology, edge_id: Optional[str], bodies: Tuple[str, str]
                 ) -> Optional[Edge]:
    if not edge_id:
        return None
    try:
        edge = topology.edge(edge_id)
    except KeyError:
        return None
    if edge.kind != "gap":
        return None
    ends = [set(topology.node_bodies(n)) for n in (edge.from_node, edge.to_node)]
    if {frozenset(e) for e in ends} == {frozenset({bodies[0]}), frozenset({bodies[1]})}:
        return edge
    return None


def stop_contacts(model: zr.Model, study_path: str | Path, records: Mapping[str, Mapping[str, Any]],
                  drive: Drive) -> Tuple[Dict[str, Contact], Dict[str, str]]:
    """Each stop's :class:`Contact`, read off the study -- or why not.

    A stop's ``axial_stack`` names the chains that place the plate there. The
    last of them that meets the driver's two bodies names the contact: a chain
    that ``closes`` a gap between them is that gap (the low stop: the feather
    contact moved by the travel, which closes ``travel_between_end_stops``);
    otherwise the node where the chain crosses from one body to the other (the
    feather contact, a face of the mount and a face of the lower head). The
    interface is looked up by id in the study's own model, whose bodies decide
    which face is which. A declared gap in the stack adds nothing.
    """
    study_path = Path(study_path)
    study = json.loads(study_path.read_text(encoding="utf-8"))
    topology = model.topologies[study["topology"]]
    bodies = (drive.base, drive.plate)
    chains: Dict[str, Path] = {}
    for path in sorted(study_path.parent.glob("study_*.json")):
        chains[json.loads(path.read_text(encoding="utf-8")).get("id")] = path
    contacts: Dict[str, Contact] = {}
    gaps: Dict[str, str] = {}
    for stop in study.get("stops") or []:
        found: Optional[Tuple[str, str]] = None
        for raw in stop.get("axial_stack") or []:
            ref = raw.get("study_ref") or {}
            if raw.get("gap") or ref.get("study_id") not in chains:
                continue
            chain_study = load_study(chains[ref["study_id"]])
            gap = _closing_gap(topology, chain_study.closes, bodies)
            if gap is not None:
                found = ("closes", gap.id)
                continue
            nodes: List[str] = []
            for c in traverse(model.topologies[ref["topology"]], chain_study):
                nodes += [c.edge.from_node, c.edge.to_node]
            crossing = _crossings(topology, nodes, bodies)
            if len(crossing) == 1:
                found = ("crossing", crossing[0])
            elif crossing:
                gaps[stop["id"]] = (f"the chain {ref['study_id']} crosses between {bodies[0]} and "
                                    f"{bodies[1]} at {len(crossing)} nodes: {', '.join(crossing)}")
        if stop["id"] in gaps:
            continue
        if found is None:
            gaps[stop["id"]] = (f"no chain of the stop's axial stack meets both {bodies[0]} and "
                                f"{bodies[1]}")
            continue
        made = _contact(model, topology, stop["id"], found, records, bodies)
        if isinstance(made, str):
            gaps[stop["id"]] = made
        else:
            contacts[stop["id"]] = made
    return contacts, gaps


def _contact(model: zr.Model, topology: Topology, stop: str, found: Tuple[str, str],
             records: Mapping[str, Mapping[str, Any]], bodies: Tuple[str, str]) -> Any:
    source, interface = found
    if source == "closes":
        edge = topology.edge(interface)
        ends = (edge.from_node, edge.to_node)
        base_node = next(n for n in ends if bodies[0] in topology.node_bodies(n))
        plate_node = next(n for n in ends if bodies[1] in topology.node_bodies(n))
    else:
        base_node = plate_node = interface

    def face(node: str, body: str) -> Tuple[str, Optional[Mapping[str, Any]]]:
        part = next(p for p in topology.node(node).parts
                    if (topology.body_of(p) is not None and topology.body_of(p).id == body))
        token = model.token(topology.id, part, node)
        return token, records.get(token)

    base_token, base_rec = face(base_node, bodies[0])
    plate_token, plate_rec = face(plate_node, bodies[1])
    frames = {}
    radii = {}
    for token, rec in ((base_token, base_rec), (plate_token, plate_rec)):
        frame = zr._frame(rec)
        size = (rec or {}).get("size") or {}
        if frame is None:
            return f"the face {token} has no frame: {zr._why_no_frame(rec)}"
        reach = zr.round_reach(size)
        if reach is None:
            return f"the face {token} is not a ring the contact can be read on (no round footprint)"
        frames[token] = frame
        radii[token] = (float(size.get("inner_radius") or 0.0), reach)
    base_frame, plate_frame = frames[base_token], frames[plate_token]
    approach = _scale(-1.0, _v(base_frame.direction))
    facing = _dot(plate_frame.direction, approach)
    tol = CONTACT_TOLERANCES
    if facing < math.cos(math.radians(tol["normal_deg"])):
        return (f"the faces do not face each other: {plate_token}'s normal is "
                f"{math.degrees(math.acos(max(-1.0, min(1.0, facing)))):.3g} degrees off "
                f"{base_token}'s, reversed")
    offset = _sub(_v(plate_frame.origin), _v(base_frame.origin))
    across = _norm(_sub(offset, _scale(_dot(offset, approach), approach)))
    if across > tol["centre_mm"]:
        return (f"the faces are not one ring: {plate_token}'s centre is {across:.3g} mm off "
                f"{base_token}'s axis")
    inner = max(r[0] for r in radii.values())
    outer = min(r[1] for r in radii.values())
    if not outer > inner:
        return f"the two rings do not overlap ({base_token}, {plate_token})"
    first = _unit(_sub(_v(base_frame.first), _scale(_dot(base_frame.first, approach), approach)))
    second = _cross(approach, first)
    return Contact(stop=stop, source=source, interface=interface, topology=topology.id,
                   base_node=base_node, plate_node=plate_node, base_token=base_token,
                   plate_token=plate_token, centre=_v(base_frame.origin), approach=approach,
                   first=first, second=second, radius=outer, inner_radius=inner, radii=radii)


def _mapped(m: BodyMap, t: "Twist") -> "Twist":
    return Twist(m.point(t.ref), m.direction(t.d), m.direction(t.theta))


@dataclass
class ContactColumns:
    """What one deviation does to one stop's contact, per freedom.

    ``closure[f]`` is how far the ring's centre closes along the approach per
    unit ``f`` (the base face toward the plate's, less the plate face toward
    the base's), ``tilt[f]`` the two faces' relative tilt across the approach
    (on ``first``, ``second``), and ``k`` the measure per unit of closure: the
    driver's sensitivity times how far the closure moves the driver,
    ``(a_slide . a_driver) / (a_slide . approach)``. ``touches`` is whether the
    deviation reaches the contact at all (a face or the slide moved).
    """

    stop: str
    closure: Dict[str, float]
    tilt: Dict[str, Tuple[float, float]]
    k: float
    radius: float
    slide: Vector
    touches: bool
    g_driver: float = 0.0
    driver_per_closure: float = 0.0
    slide_per_closure: float = 0.0


def contact_columns(ctx: "Context", topology: Topology, body: str, motion: "Motion",
                    freedoms: Sequence[str], contact: Contact, point: int) -> ContactColumns:
    """The contact's closure and relative tilt per freedom of the deviation.

    A face moves with its body's motion; the plate is also **re-posed** by its
    slide: the slide holds the plate across its axis and in tilt, so where a
    deviation moves the slide's base side (the rings, with the mount) or its
    plate side (the piston body's outer cylinder), the whole plate follows by
    the difference, projected onto the slide's four freedoms
    (:meth:`Twist.held_by`). That is why a tilt the two faces share -- the
    mount tilting the rings and the stop face together -- closes the contact
    by its axial shift alone and never by its tilt: only a face's tilt against
    the slide reaches the ring. The driver holds the plate along the slide in
    the sweep's own answer; where the re-posed plate's driver point moves
    along the driver's axis, the sweep slid the plate back by that much, and
    the plate face's motion includes it. Everything is read in the base's
    as-modelled frame, the plate's motion carried there by :func:`stop_map`.
    """
    drive = ctx.drive
    sweep = ctx.sweep
    to_base = stop_map(sweep, drive.plate, drive.base, point)
    slide_a = sweep.joints[f"{drive.slide}.point_a"]
    slide_b = sweep.joints[f"{drive.slide}.point_b"]
    axis = _unit(sweep.model_direction(sweep.joints[f"{drive.slide}.axis_a"]))
    slide_frame = fd.Frame.from_directions(sweep.model_point(slide_a), axis,
                                           zr._across(axis))
    a_drive = _unit(sweep.model_direction(sweep.joints[f"{drive.joint}.axis_a"]))
    p_drive = to_base.point(sweep.model_point(sweep.joints[f"{drive.joint}.point_b"]))
    d = contact.approach
    on_base, on_plate = body == drive.base, body == drive.plate
    base_slide = body_side_node(topology, drive.base, slide_a.node)
    plate_slide = body_side_node(topology, drive.plate, slide_b.node)
    zero = Twist(contact.centre, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))

    def moved(node: Optional[str], here: bool, f: str) -> Optional["Twist"]:
        if not here or node is None:
            return None
        return (motion.by_node.get(node) or {}).get(f)

    closure: Dict[str, float] = {}
    tilt: Dict[str, Tuple[float, float]] = {}
    touches = False
    for f in freedoms:
        t_a = moved(contact.base_node, on_base, f)
        t_b = moved(contact.plate_node, on_plate, f)
        s_a = moved(base_slide, on_base, f)
        s_b = moved(plate_slide, on_plate, f)
        touches = touches or any(t is not None for t in (t_a, t_b, s_a, s_b))
        t_b = _mapped(to_base, t_b) if t_b is not None else zero
        s_b = _mapped(to_base, s_b) if s_b is not None else zero
        t_a = t_a or zero
        s_a = s_a or zero
        rel_slide = _sum_twists([s_a, s_b.scaled(-1.0)], slide_frame.origin)
        repose = rel_slide.held_by(slide_frame, fd.FREEDOMS_BY_CLASS["cylinder"])
        back = -_dot(repose.at(p_drive), a_drive) / _dot(axis, a_drive)
        plate_face = _sum_twists([repose, Twist(contact.centre, _scale(back, axis),
                                                (0.0, 0.0, 0.0)), t_b], contact.centre)
        rel = _sum_twists([t_a, plate_face.scaled(-1.0)], contact.centre)
        closure[f] = _dot(rel.d, d)
        tilt[f] = (_dot(rel.theta, contact.first), _dot(rel.theta, contact.second))
    (g_drive,) = sweep.sensitivity(ctx.measure, (drive.value_label,), point)
    per = _dot(axis, a_drive) / _dot(axis, d)
    return ContactColumns(contact.stop, closure, tilt, g_drive * per, contact.radius, axis,
                          touches, g_drive, per, 1.0 / _dot(axis, d))


# ---------------------------------------------------------------------------
# A body's graph
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BodyGraph:
    """The nodes of one body and the edges inside it (both ends on the body)."""

    topology: str
    body: str
    nodes: Tuple[str, ...]
    edges: Tuple[Tuple[str, str, str], ...]   # (edge id, a, b)

    def adjacency(self, without_nodes: Iterable[str] = (), without_edges: Iterable[str] = ()
                  ) -> Dict[str, Set[str]]:
        skip_n, skip_e = set(without_nodes), set(without_edges)
        adj: Dict[str, Set[str]] = {n: set() for n in self.nodes if n not in skip_n}
        for edge_id, a, b in self.edges:
            if edge_id in skip_e or a in skip_n or b in skip_n:
                continue
            adj[a].add(b)
            adj[b].add(a)
        return adj


def body_graph(topology: Topology, body_id: str) -> BodyGraph:
    nodes = tuple(n.id for n in topology.nodes if body_id in topology.node_bodies(n.id))
    keep = set(nodes)
    edges = tuple((e.id, e.from_node, e.to_node) for e in topology.edges
                  if e.from_node in keep and e.to_node in keep)
    return BodyGraph(topology.id, body_id, nodes, edges)


def _callout(topology: Topology, edge: Edge) -> Optional[str]:
    dimension = edge.dimension
    ref = getattr(dimension, "source_ref", None) if dimension is not None else None
    return getattr(ref, "callout", None) if ref is not None else None


def datum_placed(topology: Topology, graph: BodyGraph,
                 features: Optional[Iterable[str]] = None) -> Dict[str, Tuple[str, str]]:
    """``{edge id: (datum node, feature node)}``: every dimension that places a
    feature from one of **several** datums by one callout (2026-12-11, handoff
    ``the_blade_root_is_a_line_through_its_two_bearings``).

    212966-006 places each blade bore ⌖ Ø0.10Ⓛ A B C, and the model writes it
    as two edges of one callout, from A (the seat face) and from B (the main
    bearing bore). Each bore is then reached from both, so neither dominates
    it and graph domination alone cannot say which moves it. Each datum places
    the freedoms its own frame does (:func:`datum_share`), and the edge moves
    its feature in those alone. The edges must be structural, on one part, to
    the same feature, from different nodes, with the same callout text.

    ``features`` limits the reading to those features (``None``: none). It is
    read for the bores that carry a support of a joint drawn as a line
    (:func:`line_support_carriers`), where nothing else places them; the lugs
    and the mount's bore are each one study row carrying the whole position
    band on one of their per-datum edges, and keep that reading."""
    by_far: Dict[Tuple[str, Optional[str], str], List[Edge]] = {}
    keep = set(graph.nodes)
    for edge_id, a, b in graph.edges:
        edge = topology.edge(edge_id)
        callout = _callout(topology, edge)
        if edge.kind != "structural" or not callout or a not in keep or b not in keep:
            continue
        by_far.setdefault((b, edge.part, callout), []).append(edge)
    out: Dict[str, Tuple[str, str]] = {}
    wanted = set(features or ())
    for (far, _, _), edges in by_far.items():
        if far in wanted and len({e.from_node for e in edges}) >= 2:
            for e in edges:
                out[e.id] = (e.from_node, far)
    # A datum so found places by position whatever else its sheet positions
    # from it (the mount's fastener holes ⌖ Ø0.10Ⓜ A B C, from B): the holes
    # move, never the datum by their inverse.
    datums = {d for d, _ in out.values()}
    for (far, _, callout), edges in by_far.items():
        for e in edges:
            if e.id not in out and e.from_node in datums and far not in datums \
                    and any(zr.GDT_SYMBOLS[c] == "position" for c in callout
                            if c in zr.GDT_SYMBOLS):
                out[e.id] = (e.from_node, far)
    return out


def placed_graph(graph: BodyGraph, placed: Mapping[str, Tuple[str, str]], root: str) -> BodyGraph:
    """The graph domination is read on where features are datum-placed: each
    placing dimension removed, and the feature held from the root directly --
    its datums move it by :func:`datum_share`, never the other way (a bore
    does not place the seat face it is positioned from)."""
    if not placed:
        return graph
    edges = tuple(e for e in graph.edges if e[0] not in placed)
    edges += tuple((f"placed:{far}", root, far) for far in sorted({f for _, f in placed.values()}))
    return BodyGraph(graph.topology, graph.body, graph.nodes, edges)


def datum_share(twist: "Twist", datum: fd.Frame, datum_class: Optional[str],
                feature: fd.Frame, of_datum: bool = False) -> Optional["Twist"]:
    """The part of a feature's motion its datum places, at the feature's origin.

    A plane places what moves the feature along its normal: the shift along it,
    and the tilt that swings the feature's axis along it. An axis places what
    moves the feature across it: the shift across, and the tilt that swings the
    feature's axis across. The two shares of a twist, from a plane and an axis
    along its normal (A and B), add back to the twist less its turn about the
    feature's own axis, which neither places. ``None`` for any other datum.

    ``of_datum``: the twist is the datum's own motion, not the feature's. What
    leaves the datum where it is moves nothing it places, so that is dropped
    first, at the datum: a plane's slide in itself and its turn about its
    normal, an axis's slide along itself and its turn about itself (a clocking
    is a third datum's, never a cylinder's)."""
    k = _unit(_v(datum.direction))
    if datum_class not in ("plane", "cylinder"):
        return None
    if of_datum:
        at = twist.about(datum.origin)
        if datum_class == "plane":
            d = _scale(_dot(at.d, k), k)
        else:
            d = _sub(at.d, _scale(_dot(at.d, k), k))
        theta = _sub(at.theta, _scale(_dot(at.theta, k), k))
        twist = Twist(at.ref, d, theta)
    at = twist.about(feature.origin)
    a = _unit(_v(feature.direction))
    swing = _cross(at.theta, a)
    if datum_class == "plane":
        d = _scale(_dot(at.d, k), k)
        m = _scale(_dot(swing, k), k)
    else:
        d = _sub(at.d, _scale(_dot(at.d, k), k))
        m = _sub(swing, _scale(_dot(swing, k), k))
    return Twist(at.ref, d, _cross(a, m))


def distances(adj: Mapping[str, Set[str]], root: str) -> Dict[str, int]:
    out = {root: 0} if root in adj else {}
    queue = deque(out)
    while queue:
        here = queue.popleft()
        for there in sorted(adj[here]):
            if there not in out:
                out[there] = out[here] + 1
                queue.append(there)
    return out


def dominated(graph: BodyGraph, root: str, node: str, without: Iterable[str] = ()) -> Set[str]:
    """``node`` and every node no path from ``root`` reaches without passing through it.

    ``without`` are nodes no path may use and none is returned: the features of
    the parts the deviated part holds (:func:`held_downstream`), which their
    holdings move."""
    skip = set(without) - {node, root}
    if node == root:
        return set(graph.nodes) - skip
    # A node no path reaches at all (a datum only the features it places
    # connect, once their dimensions are read per datum) is held by nothing
    # here, so nothing moves it by domination (2026-12-11).
    held = set(distances(graph.adjacency(), root)) | {node}
    reach = distances(graph.adjacency(without_nodes={node} | skip), root)
    return {n for n in graph.nodes if n not in reach and n not in skip and n in held}


def held_downstream(topology: Topology, graph: BodyGraph, holds: Mapping[str, zr.Holding],
                    own: Iterable[str]) -> Set[str]:
    """The nodes only parts held by ``own`` carry -- held by it, or by a part
    it holds, and so on (2026-12-09, handoff
    ``the_piston_body_is_held_in_the_end_stop_model``).

    A part a dimension's part holds cannot locate that part's features: the
    piston heads sit on the body's shoulder and pilot on its boss, so a path
    from the boss through a head to the shoulder does not place the shoulder.
    :func:`propagate` reads it for the dimension's own part alone -- which of
    the body's features its own graph places from the moving end (the
    shoulder, five below the top face) -- and the heads then move by their
    holdings, as every other part the deviation reaches does. The parts it
    holds keep the plain rule: a bushing pressed in a moved bore still moves as
    one with it."""
    own = set(own)
    held: Set[str] = set()
    grew = True
    while grew:
        grew = False
        for part, holding in holds.items():
            if part in held or part in own or holding.shape is None:
                continue
            if any(partner in own | held for partner, _, _, _ in holding.members):
                held.add(part)
                grew = True
    parts = _parts_of(topology, graph)
    mine = set(_body_parts(topology, graph, parts))
    out = set()
    for node in graph.nodes:
        here = {p for p in topology.node(node).parts if p in mine}
        if here and here <= held:
            out.add(node)
    return out


def moving_end(graph: BodyGraph, root: str, edge_id: str, feature: str, held: str
               ) -> Tuple[str, int]:
    """``(node, sign)``: the end of the edge farther from the root, and ``+1`` if
    it is the zone's feature or ``-1`` if the root sits on that feature's side
    (the held-from end then moves by the inverse). Distances are counted with
    the edge itself removed; a tie moves the zone's feature. A fit between two
    bodies (the plate's slide in the mount's rings) moves its end on this body:
    the other end is not in the graph to move (2026-12-02)."""
    if held not in graph.nodes and feature in graph.nodes:
        return feature, 1
    if feature not in graph.nodes and held in graph.nodes:
        return held, -1
    reach = distances(graph.adjacency(without_edges=(edge_id,)), root)
    far = math.inf
    d_feature, d_held = reach.get(feature, far), reach.get(held, far)
    if d_held > d_feature:
        return held, -1
    return feature, 1


# ---------------------------------------------------------------------------
# A twist, per freedom
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Twist:
    """A small rigid motion: translation ``d`` of the point ``ref``, rotation ``theta``."""

    ref: Vector
    d: Vector
    theta: Vector

    def at(self, point: Sequence[float]) -> Vector:
        return _add(self.d, _cross(self.theta, _sub(_v(point), self.ref)))

    def turn(self, direction: Sequence[float]) -> Vector:
        return _cross(self.theta, _v(direction))

    def about(self, origin: Sequence[float]) -> "Twist":
        o = _v(origin)
        return Twist(o, self.at(o), self.theta)

    def scaled(self, k: float) -> "Twist":
        return Twist(self.ref, _scale(k, self.d), _scale(k, self.theta))

    def held_by(self, frame: fd.Frame, keeps: Iterable[str]) -> "Twist":
        """This twist at the frame's origin, keeping only the freedoms ``keeps``
        names in that frame (a seat's ``shift_n``, a pilot's ``shift_1``...)."""
        at = self.about(frame.origin)
        d: Vector = (0.0, 0.0, 0.0)
        theta: Vector = (0.0, 0.0, 0.0)
        for freedom in keeps:
            axis = frame.axis(freedom)
            if freedom in fd.TRANSLATION_FREEDOMS:
                d = _add(d, _scale(_dot(at.d, axis), axis))
            else:
                theta = _add(theta, _scale(_dot(at.theta, axis), axis))
        return Twist(at.ref, d, theta)


def freedom_twists(feature_class: str, frame: fd.Frame, sign: int = 1) -> Dict[str, Twist]:
    """One twist per freedom of the class: unit along or about the frame's axis, at its origin."""
    out = {}
    for freedom in fd.FREEDOMS_BY_CLASS[feature_class]:
        axis = frame.axis(freedom)
        if freedom in fd.TRANSLATION_FREEDOMS:
            out[freedom] = Twist(frame.origin, _scale(sign, axis), (0.0, 0.0, 0.0))
        else:
            out[freedom] = Twist(frame.origin, (0.0, 0.0, 0.0), _scale(sign, axis))
    return out


# ---------------------------------------------------------------------------
# Which nodes move, and how
# ---------------------------------------------------------------------------


@dataclass
class Motion:
    """How each moved node of a body moves, per freedom of the zone's feature.

    ``by_node[node]`` is ``{freedom: Twist}``; a node absent from it does not
    move. ``held`` lists, per part that moved through a compound joint, the
    joint's members and which of them moved. ``gap`` is a reason from
    :data:`PROPAGATION_GAP_REASONS` and ``detail`` its particulars.
    """

    moving: str
    sign: int
    by_node: Dict[str, Dict[str, Twist]] = field(default_factory=dict)
    held: List[Dict[str, Any]] = field(default_factory=list)
    gap: Optional[str] = None
    detail: str = ""
    fit_holds: Optional[str] = None     # the part a fit's deviation moves, where the fit holds it
    holds_its_part: Optional[Dict[str, Any]] = None   # the feature is how its own part is held


def _parts_of(topology: Topology, graph: BodyGraph) -> Dict[str, Set[str]]:
    out: Dict[str, Set[str]] = {}
    for node_id in graph.nodes:
        for part in topology.node(node_id).parts:
            out.setdefault(part, set()).add(node_id)
    return out


def _partners(topology: Topology, graph: BodyGraph, part: str) -> List[str]:
    """The parts of the body that share a node with ``part`` or meet it across a fit."""
    out: List[str] = []
    for node_id in graph.nodes:
        parts = topology.node(node_id).parts
        if part in parts:
            out.extend(p for p in parts if p != part and p not in out)
    for edge_id, a, b in graph.edges:
        if edge_id.startswith("placed:"):
            continue
        edge = topology.edge(edge_id)
        if edge.kind != "gap":
            continue
        pa, pb = topology.node(a).parts, topology.node(b).parts
        if len(pa) == 1 and len(pb) == 1 and part in (pa[0], pb[0]) and pa[0] != pb[0]:
            other = pb[0] if pa[0] == part else pa[0]
            if other not in out:
                out.append(other)
    return out


def _member_moved(topology: Topology, member_id: str, partner: str, moved: Set[str],
                  deviation_edge: str) -> bool:
    """Whether a joint member moved: a shared node in the moved set, or a fit
    whose ``partner``-side end did -- or the deviation's own edge."""
    if member_id == deviation_edge:
        return True
    try:
        node = topology.node(member_id)
        return node.id in moved
    except KeyError:
        pass
    edge = topology.edge(member_id)
    for end in (edge.from_node, edge.to_node):
        if partner in topology.node(end).parts:
            return end in moved
    return False


def joint_frame(topology: Topology, joint: zr.Joint, frame_of,
                prefer_part: Optional[str] = None) -> Optional[fd.Frame]:
    """The frame a compound joint's members hold their freedoms in.

    Its direction is the seat's normal, else the pilot's axis, else the
    pattern's; its origin is where the pilot's (else the pattern's) axis
    crosses the seat's plane -- midway between the two crossings where two
    seats clamp the part -- else the framed member's own origin.
    ``frame_of(node_id)`` returns a member end's frame, or ``None``. A member
    that is a fit is framed by its ends, ``prefer_part``'s first (the held
    part's own occurrence, where the other part's frame may be another's).
    """
    seat = pilot = pattern = None
    seats: List[fd.Frame] = []
    for role, member_id in joint.members:
        if role not in ("seat", "pilot", "pattern"):
            continue
        try:
            ends = [topology.node(member_id).id]
        except KeyError:
            edge = topology.edge(member_id)
            ends = sorted((edge.from_node, edge.to_node),
                          key=lambda e: prefer_part not in topology.node(e).parts)
        framed = next((f for f in (frame_of(e) for e in ends) if f is not None), None)
        if role == "seat":
            seat = seat or framed
            if framed is not None:
                seats.append(framed)
        elif role == "pilot":
            pilot = pilot or framed
        else:
            pattern = pattern or framed
    axis_frame = pilot or pattern
    if seat is None and axis_frame is None:
        return None
    if seat is None:
        return axis_frame
    origin = seat.origin
    if axis_frame is not None:
        crossings = []
        for face in seats:
            along = _dot(axis_frame.direction, face.direction)
            if abs(along) > 1e-9:
                s = _dot(_sub(face.origin, axis_frame.origin), face.direction) / along
                crossings.append(_add(axis_frame.origin, _scale(s, axis_frame.direction)))
        if crossings:
            # Two faces (a clamp): midway between them, where the clamped part's
            # bore reads its pin -- which matters once the pin can turn
            # (a shaft held at two places, 2026-12-02).
            origin = _scale(1.0 / len(crossings), (math.fsum(c[0] for c in crossings),
                                                   math.fsum(c[1] for c in crossings),
                                                   math.fsum(c[2] for c in crossings)))
    return fd.Frame(origin, seat.direction, seat.first, seat.second)


def upstream_partners(topology: Topology, graph: BodyGraph, root: str,
                      parts: Mapping[str, Set[str]], part: str) -> List[str]:
    """The partners of ``part`` the root reaches without passing through it --
    the parts it can be held by, nearer the root than it is."""
    reach = distances(graph.adjacency(without_nodes=parts[part]), root)
    return [r for r in _partners(topology, graph, part)
            if any(n in reach for n in parts.get(r, ()))]


def _body_parts(topology: Topology, graph: BodyGraph, parts: Mapping[str, Set[str]]) -> List[str]:
    """The graph's parts that are the body's own (a stop contact puts a part of
    another body in the graph; it is not held here)."""
    out = []
    for part in parts:
        try:
            body = topology.body_of(part)
        except KeyError:
            body = None
        if body is not None and body.id == graph.body:
            out.append(part)
    return out


def holdings(topology: Topology, graph: BodyGraph, root: str) -> Dict[str, zr.Holding]:
    """How each part of the body is held, by :func:`zone_rules.hold_part
    <tolerance_stack.zone_rules.hold_part>` over its interfaces with the parts
    nearer the root -- a decision of the model, made before any deviation.

    An interface one part's shape takes as holding it is not also a holder of
    the part on its other side: the race clamped on a bolt is held by the bolt,
    so the bolt is not held by the race. Shapes are re-read until no claim
    moves, so that rule reaches parts read before the claim was made.
    """
    parts = _parts_of(topology, graph)
    root_parts = set(topology.node(root).parts)
    candidates = {}
    pins: Dict[str, Set[str]] = {}
    for part in _body_parts(topology, graph, parts):
        if part in root_parts:
            continue
        candidates[part] = [(r, role, member)
                            for r in upstream_partners(topology, graph, root, parts, part)
                            for role, member in zr.joint_between(topology, part, r).members]
        pins[part] = {member for _, _, member in candidates[part]
                      if _part_end(topology, member, part) is not None
                      and zr.fit_role(topology, _part_end(topology, member, part)) == "pin"}
    claims: Dict[str, str] = {}
    out: Dict[str, zr.Holding] = {}
    for _ in range(len(candidates) + 1):
        out = {part: zr.hold_part(part, [c for c in found if claims.get(c[2], part) == part],
                                  pins[part])
               for part, found in sorted(candidates.items())}
        new: Dict[str, str] = {}
        for part, holding in out.items():
            if holding.shape is not None:
                for _, _, member, _ in holding.members:
                    new.setdefault(member, part)
        if new == claims:
            break
        claims = new
    # A clamp whose one face's part nothing else holds along the bolt: that
    # face follows (2026-12-09), read once every part's own holding is known.
    return {part: zr.float_clamp(holding, out, root_parts) for part, holding in out.items()}


def _part_end(topology: Topology, member_id: str, part: str) -> Optional[str]:
    """The end of a holding member on ``part``: the member itself where it is a
    node, else the fit's end whose part ``part`` is."""
    try:
        return topology.node(member_id).id
    except KeyError:
        pass
    edge = topology.edge(member_id)
    for end in (edge.from_node, edge.to_node):
        if part in topology.node(end).parts:
            return end
    return None


#: The fits through which a part sits in the bore that carries it -- a bushing
#: pressed or fitted into a lug, a bearing's ring shrunk into the hub: the walk
#: outward from a support (:func:`support_carriers`) follows these alone, never
#: a clearance pilot (since 2026-12-11, when the pitch plate's pilot boss became
#: a declared pin and would otherwise have carried the lugs into the piston).
CARRYING_FITS = ("press_fit", "transition_fit")


def _pin_fits_out(topology: Topology, part: str) -> List[Tuple[str, str]]:
    """``(edge id, the other end)`` of every carrying fit (:data:`CARRYING_FITS`)
    in which ``part`` is the pin (``zone_rules.fit_role``) and the hole is
    another part's: how a bushing sits in the bore that carries it."""
    out = []
    for edge in topology.edges:
        if edge.kind != "gap" or edge.interface not in CARRYING_FITS:
            continue
        ends = (edge.from_node, edge.to_node)
        for mine, other in (ends, ends[::-1]):
            if topology.node(mine).parts == (part,) and zr.fit_role(topology, mine) == "pin" \
                    and part not in topology.node(other).parts:
                out.append((edge.id, other))
    return out


def support_carriers(topology: Topology, holding: zr.Holding, member_id: str
                     ) -> List[str]:
    """The nodes that carry one support of a shaft held at two places, nearest
    first: the fit's hole end, then each bore the part with that hole sits in
    (a bushing pressed or fitted into a lug), outward."""
    shaft = holding.part
    hole = _part_end(topology, member_id, next(p for p, _, m, _ in holding.members
                                                if m == member_id))
    out, seen = [], set()
    while hole is not None and hole not in seen:
        seen.add(hole)
        out.append(hole)
        parts = topology.node(hole).parts
        if len(parts) != 1 or parts[0] == shaft:
            break
        outward = _pin_fits_out(topology, parts[0])
        hole = outward[0][1] if len(outward) == 1 else None
    return out


def two_support_shafts(topology: Topology, holds: Mapping[str, zr.Holding]
                       ) -> Dict[str, Dict[str, List[str]]]:
    """Every part held ``two_supports``: ``{shaft: {member id: carriers}}``
    (:func:`support_carriers`)."""
    out: Dict[str, Dict[str, List[str]]] = {}
    for part, holding in sorted(holds.items()):
        if holding.shape is not None and holding.shape.id == "two_supports":
            out[part] = {m: support_carriers(topology, holding, m)
                         for _, _, m, _ in holding.members}
    return out


def two_support_map(model: zr.Model, topology: Topology, holds: Mapping[str, zr.Holding]
                    ) -> Dict[str, str]:
    """What :func:`zone_rules.edge_zones <tolerance_stack.zone_rules.edge_zones>`
    reads as ``supports``: each support's fit by edge id, and each node that
    carries a support by feature token, mapped to its shaft."""
    out: Dict[str, str] = {}
    for shaft, members in two_support_shafts(topology, holds).items():
        for member, carriers in members.items():
            out[member] = shaft
            for node in carriers:
                for part in topology.node(node).parts:
                    out[model.token(topology.id, part, node)] = shaft
    return out


def _held_through(holding: Optional[zr.Holding], edge_id: str) -> bool:
    return holding is not None and holding.shape is not None and \
        any(member == edge_id for _, _, member, _ in holding.members)


def fit_moving_end(topology: Topology, edge: Edge, feature_node: str, held_node: str,
                   holds: Mapping[str, zr.Holding], fallback: Tuple[str, int]
                   ) -> Tuple[str, int, Optional[str]]:
    """Which end of a fit moves by its deviation, and the part the fit holds:
    the end whose part the fit holds (a race on its bolt moves on the bolt,
    never the bolt in the race), by :func:`holdings`; the distance rule
    (:func:`moving_end`, and ``None``) where the fit holds neither."""
    if edge.kind != "gap":
        return fallback + (None,)
    held_part = topology.node(held_node).parts
    feature_part = topology.node(feature_node).parts
    if len(held_part) == 1 and _held_through(holds.get(held_part[0]), edge.id):
        return held_node, -1, held_part[0]
    if len(feature_part) == 1 and _held_through(holds.get(feature_part[0]), edge.id):
        return feature_node, 1, feature_part[0]
    return fallback + (None,)


def held_face_moving_end(topology: Topology, edge: Edge, feature_node: str, held_node: str,
                         holds: Mapping[str, zr.Holding], fallback: Tuple[str, int]
                         ) -> Tuple[str, int]:
    """Which end of a dimension moves where it is measured from a face its part
    is held by: the other end, the feature (2026-12-09, handoff
    ``the_piston_body_is_held_in_the_end_stop_model``) -- the upper piston head's
    thickness from the face it seats on moves its step face, however far round
    the body's other paths reach either. :func:`fit_moving_end`'s rule for a
    dimension; the distance rule (``fallback``) where neither end holds the part,
    and a dimension TO a holding face is :func:`_feature_holds_its_part`'s."""
    if edge.kind != "structural":
        return fallback
    ends = set()
    for part in set(topology.dimension_ends(edge)):
        holding = holds.get(part)
        if holding is not None and holding.shape is not None:
            ends |= {_part_end(topology, m, part) for _, _, m, _ in holding.members}
    if held_node in ends and feature_node not in ends:
        return feature_node, 1
    return fallback


def _bend_between_holders(topology: Topology, graph: BodyGraph, root: str, edge: Edge,
                          holds: Mapping[str, zr.Holding]) -> Optional[str]:
    """A dimension of a part held ``two_patterns`` between its two places --
    the clocking bolts' straightness from the root's holes to the arm's
    (2026-12-11): the place in the holes of the holder farther from the root
    moves, and that holder follows the bolts through the joint they carry
    (:func:`carried_by_bolts`). ``None`` for any other edge."""
    if edge.kind != "structural" or edge.part is None:
        return None
    holding = holds.get(edge.part)
    if holding is None or holding.shape is None or holding.shape.id != "two_patterns":
        return None
    place = {}
    for partner, _, member, _ in holding.members:
        end = _part_end(topology, member, edge.part)
        if end is not None:
            place[end] = partner
    if {edge.from_node, edge.to_node} - set(place):
        return None
    order = distances(graph.adjacency(), root)
    parts = _parts_of(topology, graph)

    def reach(end: str) -> float:
        return min(order.get(n, math.inf) for n in parts.get(place[end], ()))
    return max((edge.from_node, edge.to_node), key=reach)


def _clearance_of_a_two_pattern_part(topology: Topology, edge: Edge,
                                     holds: Mapping[str, zr.Holding]) -> bool:
    """A fit in which a part held ``two_patterns`` (the clocking bolts) is one
    end: the clearance between its shank and a hole. The bolts stay with their
    other holder, so the hole's part is what the clearance turns -- as the
    hole's own position does (:func:`_feature_holds_its_part`)."""
    return edge.kind == "gap" and any(
        len(parts) == 1 and _held_through(holds.get(parts[0]), edge.id)
        and holds[parts[0]].shape.id == "two_patterns"
        for parts in (topology.node(edge.from_node).parts, topology.node(edge.to_node).parts))


def _bolts_of(topology: Topology, holds: Mapping[str, zr.Holding], member_id: str
              ) -> Optional[str]:
    """The part held ``two_patterns`` whose two pattern fits are in the two
    hole sets a joint edge joins (the clocking bolts through the arm's holes
    and the root's), or ``None``."""
    try:
        joint = topology.edge(member_id)
    except KeyError:
        return None
    if joint.kind != "gap":
        return None
    holes = {joint.from_node, joint.to_node}
    for part, holding in holds.items():
        if holding.shape is None or holding.shape.id != "two_patterns":
            continue
        ends = set()
        for _, _, fit_id, _ in holding.members:
            fit = topology.edge(fit_id)
            ends |= {n for n in (fit.from_node, fit.to_node) if part not in topology.node(n).parts}
        if holes <= ends:
            return part
    return None


def carried_by_bolts(topology: Topology, holds: Mapping[str, zr.Holding], motion: Motion,
                     part: str, member_id: str) -> Optional[Dict[str, Twist]]:
    """A clocking joint's motion as ``part`` sees it, where bolts carry it
    (2026-12-11): the twist of the bolts' place in ``part``'s own holes, where
    the deviation moved it -- the bolts shifted in the other part's holes, or
    bent between the two -- and ``part``'s holes are dragged with it. ``None``
    where no bolts carry the joint or their place in ``part``'s holes is still."""
    bolts = _bolts_of(topology, holds, member_id)
    if bolts is None:
        return None
    joint = topology.edge(member_id)
    mine = next((n for n in (joint.from_node, joint.to_node)
                 if part in topology.node(n).parts), None)
    for _, _, fit_id, _ in holds[bolts].members:
        fit = topology.edge(fit_id)
        if mine in (fit.from_node, fit.to_node):
            shank = fit.other_end(mine)
            return motion.by_node.get(shank)
    return None


def _member_twist_of(topology: Topology, motion: Motion, partner: str, member_id: str
                     ) -> Optional[Dict[str, Twist]]:
    """The twist one moved member carries: its node's, else its partner-side
    end's, else (the deviation's own fit) whichever end moved."""
    try:
        return motion.by_node.get(topology.node(member_id).id)
    except KeyError:
        pass
    fit = topology.edge(member_id)
    ends = [e for e in (fit.from_node, fit.to_node) if partner in topology.node(e).parts]
    ends += [e for e in (fit.from_node, fit.to_node) if e not in ends]
    for end in ends:
        if end in motion.by_node:
            return motion.by_node[end]
    return None


def _sum_twists(twists: Sequence[Twist], ref: Vector) -> Twist:
    d: Vector = (0.0, 0.0, 0.0)
    theta: Vector = (0.0, 0.0, 0.0)
    for t in twists:
        at = t.about(ref)
        d, theta = _add(d, at.d), _add(theta, at.theta)
    return Twist(_v(ref), d, theta)


#: How far two members holding the same freedom may disagree (per unit of the
#: zone's freedom, in mm and radians) before the part is said to be held two
#: ways at once.
AGREEMENT = 1e-9


def _disagree(a: Twist, b: Twist) -> float:
    at = b.about(a.ref)
    return max(_norm(_sub(a.d, at.d)), _norm(_sub(a.theta, at.theta)))


def propagate(topology: Topology, graph: BodyGraph, root: str, edge: Edge,
              feature_node: str, held_node: str, twists: Mapping[str, Twist], frame_of,
              holds: Optional[Mapping[str, zr.Holding]] = None,
              placed_features: Optional[Iterable[str]] = None) -> Motion:
    """Every node of the body the deviation moves, and its twist per freedom.

    ``twists`` is the zone feature's unit twist per freedom (:func:`freedom_twists`);
    ``frame_of(node_id)`` a node's frame, for a compound joint's projection;
    ``holds`` how each part is held (:func:`holdings`, computed when absent);
    ``placed_features`` the features read per datum (:func:`datum_placed`).
    Parts are resolved holders first: a part moves by its holding members'
    motion, each projected onto the freedoms it keeps, at the joint's origin.
    """
    holds = holdings(topology, graph, root) if holds is None else holds
    placed = datum_placed(topology, graph, placed_features)
    graph = placed_graph(graph, placed, root)
    class_of = getattr(frame_of, "class_of", lambda node_id: None)
    moving, sign, fit_holds = fit_moving_end(
        topology, edge, feature_node, held_node, holds,
        held_face_moving_end(topology, edge, feature_node, held_node, holds,
                             moving_end(graph, root, edge.id, feature_node, held_node)))
    if edge.id in placed:
        # A datum-placed feature moves, in the freedoms its datum places.
        datum, far = placed[edge.id]
        frames = (frame_of(datum), frame_of(far))
        if frames[0] is None or frames[1] is None:
            motion = Motion(moving=far, sign=1)
            motion.gap = "no_joint_frame"
            motion.detail = (f"{far} is placed from {datum} and other datums by one callout, "
                             f"and {datum if frames[0] is None else far} has no frame to read "
                             f"which freedoms {datum} places")
            return motion
        shares = {f: datum_share(t, frames[0], class_of(datum), frames[1])
                  for f, t in twists.items()}
        if None in shares.values():
            motion = Motion(moving=far, sign=1)
            motion.gap = "no_joint_frame"
            motion.detail = (f"{far} is placed from {datum}, which is neither a plane nor an "
                             f"axis: which freedoms it places is not read")
            return motion
        twists = shares
        moving, sign, fit_holds = far, 1, None
    bend = _bend_between_holders(topology, graph, root, edge, holds)
    if bend is not None:
        moving, sign = bend, (1 if bend == feature_node else -1)
    own = set()
    seeded: Optional[Motion] = None
    if bend is None and (edge.kind == "structural"
                         or _clearance_of_a_two_pattern_part(topology, edge, holds)):
        own = set(topology.dimension_ends(edge)) if edge.kind == "structural" else \
            set(topology.node(feature_node).parts)
        seeded = _feature_holds_its_part(topology, graph, root, edge, feature_node, twists,
                                         frame_of, holds, own)
        if seeded is not None and seeded.gap:
            return seeded
    base = {f: t.scaled(sign) for f, t in twists.items()}
    if seeded is not None:
        # The feature's part moved by the inverse; every other part it reaches
        # -- wholly or through one member of several -- is resolved by its own
        # holding below, as for any other deviation (2026-12-03: the upper
        # piston head seats on the lower and is located on the body).
        motion = seeded
        moved = set(seeded.by_node)
        # What holds the part is where it moved against: those parts stay.
        held_part = seeded.holds_its_part["part"]
        own = own | {r for r, _, _, _ in holds[held_part].members}
    else:
        moved = dominated(graph, root, moving)
        if edge.kind == "structural":
            # The dimension's own part: what its own graph places from the
            # moving end moves, however the parts it holds reach round.
            mine = {n for n in graph.nodes if set(topology.node(n).parts) & own}
            moved |= mine & dominated(graph, root, moving,
                                      without=held_downstream(topology, graph, holds, own))
        motion = Motion(moving=moving, sign=sign, by_node={n: dict(base) for n in moved},
                        fit_holds=fit_holds)
    if placed:
        _datum_follow(topology, graph, root, placed, motion, frame_of, class_of)
        if motion.gap:
            return motion
    parts = _parts_of(topology, graph)
    order = distances(graph.adjacency(), root)

    def first_reach(part: str) -> float:
        return min(order.get(n, math.inf) for n in parts[part])

    root_parts = set(topology.node(root).parts)
    body_parts = set(_body_parts(topology, graph, parts))
    remaining = sorted((p for p in parts if p not in own and (p in body_parts or p in root_parts)),
                       key=first_reach)
    pending: List[str] = []
    while remaining:
        ready = [p for p in remaining
                 if not {m[0] for m in (holds[p].members if p in holds else ())} & set(remaining)]
        # Holders wait on each other only where no shape holds them (two
        # pilots each way): read those first, so a part a shape holds is
        # reached after every holder it waits on.
        unshaped = [p for p in remaining if p in holds and holds[p].shape is None]
        pick = (ready or unshaped or remaining)[0]
        remaining.remove(pick)
        pending.append(pick)
    visited: List[str] = []
    while pending:
        part = pending.pop(0)
        visited.append(part)
        clamp_frame: Optional[fd.Frame] = None
        nodes = parts[part]
        current = set(motion.by_node)
        if nodes <= current:
            continue
        if part in root_parts:
            partners = _partners(topology, graph, part)
            flags = [(role, mid) for r in partners
                     for role, mid in zr.joint_between(topology, part, r).members
                     if _member_moved(topology, mid, r, current, edge.id)]
            if motion.fit_holds is not None and motion.fit_holds not in root_parts:
                # The deviation is a fit that holds another part (the pitch
                # arm's bore on the root's boss): that part moves on the root,
                # by its own holding below, and the root stays (2026-12-11).
                flags = [(role, mid) for role, mid in flags if mid != edge.id]
            if not (nodes & current) and not flags:
                continue
            motion.gap = "held_by_the_feature"
            motion.detail = (f"the deviation reaches {part}, the body's root part, through "
                             + "; ".join(f"{role} {mid}" for role, mid in flags)
                             + ": the bounded feature is how its own part is held, so that "
                               "part moves by the inverse through its other members")
            return motion
        holding = holds[part]
        carried = {mid: carried_by_bolts(topology, holds, motion, part, mid)
                   for _, _, mid, _ in holding.members}
        flags = [(partner, role, mid, keeps,
                  _member_moved(topology, mid, partner, current, edge.id)
                  or carried[mid] is not None)
                 for partner, role, mid, keeps in holding.members]
        # Reached by the deviation itself, or through what holds it -- never
        # through a node it shares with a part it holds, which that part's
        # own motion wrote.
        if not (nodes & moved) and not any(f[4] for f in flags):
            continue
        reach = distances(graph.adjacency(without_nodes=nodes), root)
        record: Dict[str, Any] = {
            "part": part, "held_by": sorted({f[0] for f in flags}),
            "shape": holding.shape.id if holding.shape else None,
            "members": [{"partner": r, "role": role, "member": mid, "moved": m}
                        for r, role, mid, _, m in flags]}
        motion.held.append(record)
        words = "; ".join(f"{role} {mid} on {r} ({'moved' if m else 'still'})"
                          for r, role, mid, _, m in flags)
        moved_flags = [f for f in flags if f[4]]
        sources = {f[2]: (carried[f[2]] if carried[f[2]] is not None
                          else _member_twist_of(topology, motion, f[0], f[2]))
                   for f in moved_flags}
        if any(carried[f[2]] is not None for f in moved_flags):
            record["carried_by"] = sorted({by for f in moved_flags
                                           for by in [_bolts_of(topology, holds, f[2])]
                                           if carried[f[2]] is not None and by})
        if holding.shape is None:
            motion.gap = "second_pilot" if holding.flag == "second_pilot" else "unresolved_loop"
            motion.detail = (f"{part} is held by {record['held_by'] or 'nothing upstream'}"
                             + (" by two pilots that are not a shaft's two supports (it is "
                                "not the pin of both): not reduced as the first"
                                if holding.flag == "second_pilot"
                                else ", in no shape the rules know")
                             + f", and the deviation reaches it: {words}")
            return motion
        if not moved_flags:
            motion.gap = "unresolved_loop"
            motion.detail = (f"the deviation moves {sorted(nodes & moved)} of {part}, which is "
                             f"held ({holding.shape.id}) by members it does not move: {words}")
            return motion
        if holding.shape.id == "two_patterns" and edge.id in {f[2] for f in moved_flags
                                                              if sources[f[2]] is None}:
            # The deviation is this part's own clearance in one holder's holes:
            # the holes' part turned (seeded above), the bolts stay with the
            # other holder.
            record["stays_with"] = sorted(f[0] for f in flags if f[2] != edge.id)
            continue
        if None in sources.values():
            raise ValueError(f"a moved member of {part}'s holding carries no twist")
        if len(moved_flags) == len(flags) and len({id(t) for t in sources.values()}) == 1:
            twist_of = dict(next(iter(sources.values())))   # every holder moved as one with it
        elif set(fd.FREEDOM_LABELS) <= {k for f in moved_flags for k in f[3]}:
            twist_of = dict(next(iter(sources.values())))   # a press fit: held in everything
        elif holding.shape.id == "two_patterns":
            # The bolts ride whichever side the deviation moved; a side it
            # left still contributes nothing, and two sides moved apart is a
            # part held two ways.
            if edge.id in sources:
                # The bolts' own clearance in the holes of the part nearer the
                # root: the bolts shift in them, and the part whose holes the
                # bolts also pass through follows through the clocking joint,
                # which the bolts carry (2026-12-11, option 1 of
                # ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md).
                twist_of = dict(sources[edge.id])
                for n in nodes:
                    motion.by_node[n] = dict(twist_of)
                record.update(rides=sorted(f[0] for f in moved_flags),
                              carries=sorted(f[0] for f in flags if not f[4]))
                for other in record["carries"]:
                    if other in visited and other not in pending and not parts[other] <= set(motion.by_node):
                        pending.append(other)
                continue
            twists = list(sources.values())
            if any(_disagree(twists[0][f], t[f]) > AGREEMENT for t in twists[1:] for f in base):
                motion.gap = "faces_disagree"
                motion.detail = (f"{part} is held ({holding.shape.id}) by a pattern on each "
                                 f"of two parts, and the deviation moves them apart: {words}")
                return motion
            twist_of = dict(twists[0])
            record.update(keeps=sorted({k for f in moved_flags for k in f[3]},
                                       key=fd.FREEDOM_LABELS.index))
        elif holding.shape.id == "two_supports":
            line = _support_line(topology, holding, frame_of)
            if isinstance(line, str):
                motion.gap = "unframed_support" if line.startswith("unframed") else "second_pilot"
                motion.detail = f"{part} is held at two places ({words}): {line.split(': ', 1)[1]}"
                return motion
            points, n, span = line
            twist_of = {}
            for freedom in base:
                at = []
                for (r, role, mid, keeps, m), point in zip(flags, points):
                    d = sources[mid][freedom].at(point) if m else (0.0, 0.0, 0.0)
                    at.append(_sub(d, _scale(_dot(d, n), n)))
                twist_of[freedom] = Twist(points[0], at[0],
                                          _scale(1.0 / span, _cross(n, _sub(at[1], at[0]))))
            record.update(keeps=list(zr.PILOT_KEEPS), origin=list(points[0]),
                          direction=list(n), supports=[list(p) for p in points], span=span)
        else:
            joint = zr.Joint((part, part), tuple((role, mid) for _, role, mid, _, _ in flags),
                             {})
            frame = clamp_frame = joint_frame(topology, joint, frame_of)
            if frame is None:
                motion.gap = "no_joint_frame"
                motion.detail = (f"{part}'s holding ({holding.shape.id}) has no framed member "
                                 f"to project the motion in: {words}")
                return motion
            twist_of = {}
            for freedom in base:
                held = [(f, (sources[f[2]][freedom] if f[4] else Twist(frame.origin, (0.0, 0.0, 0.0),
                                                                        (0.0, 0.0, 0.0)))
                         .held_by(frame, f[3])) for f in flags]
                for (fa, ta), (fb, tb) in ((x, y) for i, x in enumerate(held) for y in held[i + 1:]):
                    shared = set(fa[3]) & set(fb[3])
                    if shared and _disagree(ta.held_by(frame, shared),
                                            tb.held_by(frame, shared)) > AGREEMENT:
                        motion.gap = "faces_disagree"
                        motion.detail = (f"{part} is held ({holding.shape.id}) by {fa[1]} "
                                         f"{fa[2]} on {fa[0]} and {fb[1]} {fb[2]} on {fb[0]} in "
                                         f"{sorted(shared)}, and the deviation moves one and not "
                                         f"the other: {words}")
                        return motion
                kept: Dict[str, Twist] = {}
                for f, t in held:
                    key = tuple(sorted(f[3]))
                    kept.setdefault(key, t)
                twist_of[freedom] = _sum_twists(list(kept.values()), frame.origin)
            keeps = sorted({k for f in moved_flags for k in f[3]}, key=fd.FREEDOM_LABELS.index)
            record.update(keeps=keeps, origin=list(frame.origin), direction=list(frame.direction))
        beyond = {n for n in graph.nodes if n not in reach}
        for n in beyond | nodes:
            motion.by_node[n] = dict(twist_of)
        if holding.shape.id == "clamped_one_floating" and clamp_frame is not None:
            _follow_the_clamp(topology, motion, holding, twist_of, clamp_frame, parts, record)
    return motion


def _datum_follow(topology: Topology, graph: BodyGraph, root: str,
                  placed: Mapping[str, Tuple[str, str]], motion: Motion, frame_of,
                  class_of) -> None:
    """A datum-placed feature the deviation has not moved follows its moved
    datums: each datum's motion, its share (:func:`datum_share`) at the
    feature, summed; and what only the feature holds (the bearing shrunk into
    the bore) moves with it. Read until nothing more moves."""
    features: Dict[str, List[str]] = {}
    for datum, far in placed.values():
        features.setdefault(far, []).append(datum)
    grew = True
    while grew:
        grew = False
        for far, datums in sorted(features.items()):
            moved = [d for d in datums if d in motion.by_node]
            if far in motion.by_node or not moved:
                continue
            feature = frame_of(far)
            twist_of: Dict[str, Twist] = {}
            for d in moved:
                frame = frame_of(d)
                for f, t in motion.by_node[d].items():
                    share = (datum_share(t, frame, class_of(d), feature, of_datum=True)
                             if frame is not None and feature is not None else None)
                    if share is None:
                        motion.gap = "no_joint_frame"
                        motion.detail = (f"{far} is placed from {', '.join(sorted(datums))} by "
                                         f"one callout, and the deviation moves {d}; which "
                                         f"freedoms {d} places is not read (a frame is missing, "
                                         f"or {d} is neither a plane nor an axis)")
                        return
                    twist_of[f] = (_sum_twists([twist_of[f], share], feature.origin)
                                   if f in twist_of else share)
            for n in dominated(graph, root, far):
                if n not in motion.by_node:
                    motion.by_node[n] = dict(twist_of)
            motion.held.append({"part": "/".join(topology.node(far).parts), "feature": far,
                                "placed_from": sorted(datums), "moved": sorted(moved),
                                "shape": "datum_placed"})
            grew = True


def _follow_the_clamp(topology: Topology, motion: Motion, holding: zr.Holding,
                      twist_of: Mapping[str, Twist], frame: fd.Frame,
                      parts: Mapping[str, Set[str]], record: Dict[str, Any]) -> None:
    """What the floating face's part does once its clamped part has moved
    (2026-12-09): it slides along the bolt with it -- the clamped part's motion
    along the clamp's normal (the same at either face: both sit on the bolt's
    axis, which is the normal), a translation and nothing
    else (its shifts across the bolt and its tilts stay with what holds it,
    its transition fit). Written on each of its nodes the motion has not
    already written."""
    for partner, role, member, keeps in holding.members:
        if role != "seat" or keeps:
            continue
        at = topology.node(member).id
        point = frame.origin
        n = _v(frame.direction)
        slide = {f: Twist(point, _scale(_dot(t.at(point), n), n), (0.0, 0.0, 0.0))
                 for f, t in twist_of.items()}
        for node in parts.get(partner, set()):
            if node != at and node not in motion.by_node:
                motion.by_node[node] = dict(slide)
        record["follows"] = {"part": partner, "face": member,
                             "moves": "along the bolt with the clamped part"}


def _support_line(topology: Topology, holding: zr.Holding, frame_of
                  ) -> Any:
    """``(points, n, span)`` of a shaft held ``two_supports``: each member's
    support point (the first of its :func:`support_carriers` that has a frame:
    its origin, the middle of that bore), the unit line from the first to the
    second and its length -- or a sentence saying why not, prefixed
    ``unframed:`` or ``not one line:``."""
    points, frames = [], []
    for _, _, member, _ in holding.members:
        carriers = support_carriers(topology, holding, member)
        framed = next(((c, f) for c, f in ((c, frame_of(c)) for c in carriers)
                       if f is not None), None)
        if framed is None:
            return (f"unframed: the support at {member} has no frame -- "
                    f"{', '.join(carriers)} {'is' if len(carriers) == 1 else 'are'} not bound")
        points.append(framed[1].origin)
        frames.append(framed[1])
    line = _sub(points[1], points[0])
    span = _norm(line)
    if span <= 0.0:
        return "not one line: the two supports' points coincide"
    n = _scale(1.0 / span, line)
    tol = TWO_SUPPORT_TOLERANCES
    for frame in frames:
        angle = math.degrees(math.acos(min(1.0, abs(_dot(frame.direction, n)))))
        if angle > tol["axis_deg"]:
            return (f"not one line: a support's axis is {angle:.3g} degrees off the line "
                    f"through the two supports")
    return tuple(points), n, span


def _feature_holds_its_part(topology: Topology, graph: BodyGraph, root: str, edge: Edge,
                            feature_node: str, twists: Mapping[str, Twist], frame_of,
                            holds: Mapping[str, zr.Holding], own: Set[str]) -> Optional[Motion]:
    """A dimension to a feature that is how its own part is held -- the pitch
    arm's clocking holes, the pattern member of the arm on the blade root: the
    feature stays where what holds it puts it, so the part moves by the
    inverse, in the freedoms that member keeps, at the joint's origin; and
    everything only that part holds moves with it. ``None`` where the feature
    is not one of its part's holding members (a part's root, which the
    ``held_by_the_feature`` gap names, included)."""
    parts = [p for p in topology.node(feature_node).parts if p in own]
    if len(parts) != 1 or parts[0] in topology.node(root).parts:
        return None
    part = parts[0]
    holding = holds.get(part)
    if holding is None or holding.shape is None:
        return None
    member = next(((p, r, m, k) for p, r, m, k in holding.members
                   if _part_end(topology, m, part) == feature_node), None)
    if member is None or set(fd.FREEDOM_LABELS) <= set(member[3]):
        return None
    joint = zr.Joint((part, part), tuple((r, m) for _, r, m, _ in holding.members), {})
    frame = joint_frame(topology, joint, frame_of, prefer_part=part)
    motion = Motion(moving=feature_node, sign=-1)
    if frame is None:
        motion.gap = "no_joint_frame"
        motion.detail = (f"{feature_node} is how {part} is held ({holding.shape.id}), and the "
                         f"holding has no framed member to turn the part in")
        return motion
    inverse = {f: t.scaled(-1).held_by(frame, member[3]) for f, t in twists.items()}
    nodes = _parts_of(topology, graph)[part]
    reach = distances(graph.adjacency(without_nodes=nodes - {feature_node}), root)
    for node in graph.nodes:
        if node not in reach:
            motion.by_node[node] = dict(inverse)
    motion.holds_its_part = {"part": part, "shape": holding.shape.id, "role": member[1],
                             "member": member[2], "keeps": list(member[3]),
                             "origin": list(frame.origin), "direction": list(frame.direction)}
    motion.held.append(dict(motion.holds_its_part, held_by=[member[0]]))
    return motion


# ---------------------------------------------------------------------------
# The gradient
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class JointLine:
    """A sweep joint between two bodies that the model draws as two fits, not
    one node (2026-12-11, handoff ``the_blade_root_is_a_line_through_its_two_bearings``):
    the blade's hinge on its two bearings. Its axis is the line through the two
    supports' points, on both bodies; each body's side moves as that line does
    when the body's carriers move -- each support's point by its carrier's
    motion across the axis, the axis turning by their difference over the
    span, as a shaft held at two places does (``two_supports``).

    ``fits`` are the two fits, in order; ``carriers[body]`` the end of each fit
    on that body; ``points`` each support's point (the first posed frame among
    :func:`line_support_carriers`, named in ``framed_by``), ``n`` the unit line
    and ``span`` its length.
    """

    joint: str
    fits: Tuple[str, str]
    carriers: Mapping[str, Tuple[str, str]]
    points: Tuple[Vector, Vector]
    framed_by: Tuple[str, str]
    n: Vector
    span: float

    def label(self, body: str) -> str:
        return f"line({self.carriers[body][0]}, {self.carriers[body][1]})"

    def twists(self, body: str, motion: "Motion", freedoms: Sequence[str]
               ) -> Optional[Dict[str, "Twist"]]:
        """The body side's twist per freedom, or ``None`` where neither carrier moved."""
        moved = [motion.by_node.get(c) for c in self.carriers[body]]
        if all(m is None for m in moved):
            return None
        out = {}
        for f in freedoms:
            at = []
            for m, point in zip(moved, self.points):
                d = m[f].at(point) if m is not None and f in m else (0.0, 0.0, 0.0)
                at.append(_sub(d, _scale(_dot(d, self.n), self.n)))
            out[f] = Twist(self.points[0], at[0],
                           _scale(1.0 / self.span, _cross(self.n, _sub(at[1], at[0]))))
        return out

    def as_dict(self) -> Dict[str, Any]:
        return {"joint": self.joint, "fits": list(self.fits),
                "carriers": {b: list(c) for b, c in self.carriers.items()},
                "points": [list(p) for p in self.points], "framed_by": list(self.framed_by),
                "direction": list(self.n), "span": self.span}


def _joint_bodies(sweep: SweepGeometry, joint: str) -> Optional[Tuple[str, str]]:
    a, b = sweep.joints.get(f"{joint}.point_a"), sweep.joints.get(f"{joint}.point_b")
    if a is None or b is None or not a.body or not b.body or a.body == b.body:
        return None
    return a.body, b.body


def line_fits(topology: Topology, bodies: Tuple[str, str]) -> List[Edge]:
    """The radial fits between two bodies: gap edges with one end on each,
    read by the pin-in-bore row (``zone_rules.FIT_RULES``)."""
    out = []
    for edge in topology.edges:
        if edge.kind != "gap" or zr.FIT_RULES.get(edge.interface or "") != "pin_in_bore":
            continue
        on = [set(topology.node_bodies(n)) for n in (edge.from_node, edge.to_node)]
        if {frozenset(e) for e in on} == {frozenset({bodies[0]}), frozenset({bodies[1]})}:
            out.append(edge)
    return out


def line_support_carriers(topology: Topology, fit: Edge) -> List[str]:
    """Where one support's point is read, nearest first: the fit's two ends,
    the hole's first; then, where the part with the hole is pressed into a
    bore, that part's outside and the bore (the inboard race's outside in the
    hub, and the hub's Ø 92.030 bore): the support's middle, on the axis."""
    ends = sorted([fit.from_node, fit.to_node],
                  key=lambda n: zr.fit_role(topology, n) != "hole")
    out = list(ends)
    parts = topology.node(ends[0]).parts
    if len(parts) == 1:
        for edge_id, bore in _pin_fits_out(topology, parts[0]):
            mine = topology.edge(edge_id).other_end(bore)
            out += [n for n in (mine, bore) if n not in out]
    return out


def _undrawn_joints(topology: Topology, sweep: SweepGeometry) -> List[Tuple[str, Tuple[str, str]]]:
    """``(joint, bodies)`` of each sweep joint between two bodies whose node
    the model does not draw."""
    out = []
    for joint in sorted({p.joint for p in sweep.joints.values()}):
        bodies = _joint_bodies(sweep, joint)
        node = sweep.joints[f"{joint}.point_a"].node if bodies else None
        if bodies is None or node is None:
            continue
        try:
            topology.node(node)
        except KeyError:
            out.append((joint, bodies))
    return out


def joint_lines(topology: Topology, sweep: SweepGeometry, posed_frame_of) -> Dict[str, Any]:
    """``{joint: JointLine or a sentence}`` for every sweep joint between two
    bodies whose node ``topology`` does not draw and which it holds by exactly
    two radial fits between those bodies. A sentence, prefixed ``unframed:`` or
    ``not one line:``, says why the line cannot be drawn."""
    out: Dict[str, Any] = {}
    for joint, bodies in _undrawn_joints(topology, sweep):
        fits = line_fits(topology, bodies)
        if len(fits) != 2:
            continue
        carriers = {b: tuple(next(n for n in (f.from_node, f.to_node)
                                  if b in topology.node_bodies(n)) for f in fits)
                    for b in bodies}
        points, framed, frames = [], [], []
        for fit in fits:
            chain = line_support_carriers(topology, fit)
            found = next(((c, posed_frame_of(c)) for c in chain
                          if posed_frame_of(c) is not None), None)
            if found is None:
                out[joint] = (f"unframed: the support at {fit.id} has no frame on the "
                              f"occurrence the sweep poses -- {', '.join(chain)}")
                break
            framed.append(found[0])
            frames.append(found[1])
            points.append(_v(found[1].origin))
        if joint in out:
            continue
        line = _sub(points[1], points[0])
        span = _norm(line)
        if span <= 0.0:
            out[joint] = "not one line: the two supports' points coincide"
            continue
        n = _scale(1.0 / span, line)
        off = max(math.degrees(math.acos(min(1.0, abs(_dot(f.direction, n))))) for f in frames)
        if off > TWO_SUPPORT_TOLERANCES["axis_deg"]:
            out[joint] = (f"not one line: a support's axis is {off:.3g} degrees off the line "
                          f"through the two supports")
            continue
        out[joint] = JointLine(joint, (fits[0].id, fits[1].id), carriers,
                               (points[0], points[1]), (framed[0], framed[1]), n, span)
    return out


def joint_line_supports(model: zr.Model, topology: Topology, sweep: SweepGeometry
                        ) -> Dict[str, str]:
    """What ``zone_rules.edge_zones`` reads as ``supports`` for a joint drawn as
    a line (:func:`joint_lines`): each of its two fits, and every feature that
    carries one of its supports (:func:`line_support_carriers`), mapped to the
    joint -- a position on such a feature, or such a fit, is the support's
    shift alone: the line is drawn through the supports' points, and a
    support's own tilt over its short length is not used."""
    out: Dict[str, str] = {}
    for joint, bodies in _undrawn_joints(topology, sweep):
        fits = line_fits(topology, bodies)
        if len(fits) != 2:
            continue
        label = f"the {joint} joint"
        for fit in fits:
            out[fit.id] = label
            for c in line_support_carriers(topology, fit):
                for part in topology.node(c).parts:
                    out[model.token(topology.id, part, c)] = label
    return out


def body_side_node(topology: Topology, body: str, node: Optional[str]) -> Optional[str]:
    """The node of ``body`` a sweep joint parameter is: the node itself when it is
    on the body, else the far end of a ``spherical`` fit from it (linkage names
    a link's own sphere centre; the body carries the ball)."""
    if node is None:
        return None
    try:
        topology.node(node)
    except KeyError:
        return None
    if body in topology.node_bodies(node):
        return node
    for edge in topology.incident(node):
        if edge.kind == "gap" and edge.interface == "spherical":
            other = edge.other_end(node)
            if body in topology.node_bodies(other):
                return other
    return None


@dataclass(frozen=True)
class Lever:
    """One moved joint parameter and the arm its motion was read across."""

    parameter: str
    node: str
    kind: str
    at: Vector             # the joint's point, or its axis, in the as-modelled frame
    arm: Vector            # from the twist's reference point to the joint point
    reference: Vector
    per_freedom: Mapping[str, Vector] = field(default_factory=dict)   # motion per unit freedom


def gradient(sweep: SweepGeometry, measure: str, point: int, topology: Topology, body: str,
             motion: Motion, freedoms: Sequence[str], skip_joints: Iterable[str] = (),
             lines: Optional[Mapping[str, Any]] = None
             ) -> Tuple[Dict[str, float], List[Lever]]:
    """The measure per unit of each freedom, and the levers it was read across.
    ``skip_joints`` are left out: at a stop the contact, not the driver, holds
    the plate along its slide, so the driver's own geometry is not read.
    ``lines`` (:func:`joint_lines`) carries a joint whose node the model does
    not draw: its body side moves as the line through its two supports."""
    sums: Dict[str, List[float]] = {f: [] for f in freedoms}
    levers: List[Lever] = []
    skip = set(skip_joints)
    for param in sweep.on_body(body):
        if param.joint in skip:
            continue
        node = body_side_node(topology, body, param.node)
        line = (lines or {}).get(param.joint)
        if node is None and isinstance(line, JointLine) and body in line.carriers:
            twists = line.twists(body, motion, freedoms)
            if twists is None:
                continue
            node = line.label(body)
        elif node is None or node not in motion.by_node:
            continue
        else:
            twists = motion.by_node[node]
        g = sweep.model_sensitivity(measure, param, point)
        if param.kind == "point":
            p = sweep.model_point(param)
            ref = next(iter(twists.values())).ref
            per = {f: twists[f].at(p) for f in freedoms}
            levers.append(Lever(param.name, node, "point", p, _sub(p, ref), ref, per))
        else:
            a = sweep.model_direction(param)
            ref = next(iter(twists.values())).ref
            per = {f: twists[f].turn(a) for f in freedoms}
            levers.append(Lever(param.name, node, "direction", a, (0.0, 0.0, 0.0), ref, per))
        for f in freedoms:
            sums[f].append(_dot(g, per[f]))
    return {f: math.fsum(v) for f, v in sums.items()}, levers


def link_gradient(sweep: SweepGeometry, measure: str, point: int, joint: str,
                  centre_a: Vector, centre_b: Vector, moved_b: Mapping[str, Twist],
                  freedoms: Sequence[str]) -> Dict[str, float]:
    """A link's feature: how far its ``B`` centre moves along the line ``A -> B``
    per unit of each freedom, times the sweep's ``<joint>.length`` sensitivity.
    The centres are the link's own (one occurrence); ``A`` is the link's root."""
    (s_len,) = sweep.sensitivity(measure, sweep.length(joint).labels, point)
    u = _unit(_sub(centre_b, centre_a))
    return {f: s_len * _dot(u, moved_b[f].at(centre_b)) for f in freedoms}


def ball_gradient(sweep: SweepGeometry, measure: str, point: int, joint: str,
                  line: Vector, at_b: bool) -> Dict[str, float]:
    """A ball's centre offset in its race (the sphere frame's base axes), read
    along the link's line: ``+u`` at the link's ``B`` end, ``-u`` at its ``A``."""
    (s_len,) = sweep.sensitivity(measure, sweep.length(joint).labels, point)
    u = _scale(1.0 if at_b else -1.0, _unit(line))
    return {f: s_len * u[i] for i, f in enumerate(fd.FREEDOMS_BY_CLASS["sphere"])}


# ---------------------------------------------------------------------------
# One edge's results
# ---------------------------------------------------------------------------


@dataclass
class StopResult:
    """One zone's numbers at one stop."""

    index: int
    measure_value: float
    gradient: Dict[str, float]
    worst_case: float
    rss_half_range: float
    worst_deviation: Dict[str, float]
    translation_part: float
    tilt_part: float
    levers: List[Lever] = field(default_factory=list)
    travel: float = 0.0       # mm: how far the worst deviation moves the joint the furthest
    tilt: float = 0.0         # rad: the worst deviation's tilt, its magnitude
    contact: Optional[Dict[str, Any]] = None   # the stop's contact, where the deviation reaches it

    def joint_moves(self) -> List[Tuple[Lever, Vector]]:
        """Each lever and how far the worst deviation moves it (a point's
        displacement in mm, a direction's change), in the as-modelled frame."""
        out = []
        for lever in self.levers:
            move: Vector = (0.0, 0.0, 0.0)
            for f, v in self.worst_deviation.items():
                if f in lever.per_freedom:
                    move = _add(move, _scale(v, lever.per_freedom[f]))
            out.append((lever, move))
        return out

    def as_dict(self) -> Dict[str, Any]:
        def split(names):
            return {f: v for f, v in self.gradient.items() if f in names}
        return {
            "index": self.index, "measure": self.measure_value,
            "gradient": dict(self.gradient),
            "translation": split(fd.TRANSLATION_FREEDOMS),
            "tilt": split(fd.ROTATION_FREEDOMS),
            "worst_case": self.worst_case, "rss_half_range": self.rss_half_range,
            "worst_deviation": dict(self.worst_deviation),
            "translation_part": self.translation_part, "tilt_part": self.tilt_part,
            "travel": self.travel, "tilt_magnitude": self.tilt,
            "levers": [{"parameter": l.parameter, "node": l.node, "kind": l.kind,
                        "at": list(l.at), "arm": list(l.arm), "from": list(l.reference),
                        "moves": list(move)}
                       for l, move in self.joint_moves()],
            **({"contact": self.contact} if self.contact is not None else {}),
        }


@dataclass
class EdgeResult:
    """One zone statement of one edge, propagated -- or a gap and its reason."""

    topology_id: str
    edge: str
    zone: zr.EdgeZone
    status: str
    body: Optional[str] = None
    frame_source: Optional[str] = None
    moves: Tuple[str, ...] = ()
    stops: Dict[str, StopResult] = field(default_factory=dict)
    reason: Optional[str] = None
    detail: str = ""
    notes: Tuple[str, ...] = ()
    held: List[Dict[str, Any]] = field(default_factory=list)
    sign: int = 1
    moving: Optional[str] = None

    def __post_init__(self) -> None:
        if self.status not in RESULT_STATUSES:
            raise ValueError(f"status {self.status!r}; expected one of {RESULT_STATUSES}")
        if (self.status == "gap") != (self.reason is not None):
            raise ValueError("a gap, and only a gap, carries a reason")
        if self.reason is not None and self.reason not in GAP_REASONS:
            raise ValueError(f"gap reason {self.reason!r}; expected one of {GAP_REASONS}")

    def as_dict(self) -> Dict[str, Any]:
        z = self.zone
        out: Dict[str, Any] = {
            "topology_id": self.topology_id, "edge": self.edge, "status": self.status,
            "rule": z.rule, "statement": z.statement.text if z.statement else None,
            "feature": z.feature, "feature_class": z.feature_class,
            "frame_source": self.frame_source, "body": self.body,
            "held_from": z.held_from, "citation": list(z.citation),
            "confidence": z.confidence, "modifier": z.modifier,
        }
        if z.zone is not None:
            out["zone"] = {"kind": z.zone.kind, "freedoms": list(z.zone.freedoms),
                           **zr.zone_size(z.zone), "size": z.size, "needed": z.needed}
        if z.frame is not None:
            out["frame"] = {"origin": list(z.frame.origin), "direction": list(z.frame.direction),
                            "first": list(z.frame.first), "second": list(z.frame.second)}
        if self.status == "derived":
            out.update(qualifier=qualifier(self), moving_end=self.moving, sign=self.sign,
                       moves=list(self.moves),
                       stops={k: v.as_dict() for k, v in self.stops.items()})
        else:
            out.update(reason=self.reason, detail=self.detail)
        if self.held:
            out["held_through"] = self.held
        out["notes"] = list(z.notes) + list(self.notes)
        return out


def _token_node(token: Optional[str]) -> Optional[str]:
    return token.split("@", 1)[1] if token and "@" in token else None


def _held_node(topology: Topology, edge: Edge, feature_node: str) -> str:
    return edge.to_node if edge.from_node == feature_node else edge.from_node


def _stop_result(zone: fd.Zone, g: Dict[str, float], index: int, value: float,
                 levers: List[Lever]) -> StopResult:
    x = zone.worst_deviation(g)
    trans = math.fsum(g.get(f, 0.0) * v for f, v in x.items() if f in fd.TRANSLATION_FREEDOMS)
    tilt = math.fsum(g.get(f, 0.0) * v for f, v in x.items() if f in fd.ROTATION_FREEDOMS)
    zg = {f: g.get(f, 0.0) for f in zone.freedoms}
    out = StopResult(index=index, measure_value=value, gradient=dict(g),
                     worst_case=zone.worst_case(zg), rss_half_range=zone.rss_half_range(zg),
                     worst_deviation=x, translation_part=trans, tilt_part=tilt, levers=levers,
                     tilt=math.sqrt(math.fsum(v * v for f, v in x.items()
                                              if f in fd.ROTATION_FREEDOMS)))
    out.travel = max([0.0] + [_norm(move) for lever, move in out.joint_moves()
                              if lever.kind != "direction"])
    return out


def _contact_stop_result(zone: fd.Zone, g: Dict[str, float], cols: ContactColumns,
                         contact: Contact, index: int, value: float,
                         levers: List[Lever]) -> StopResult:
    """One zone's numbers at a stop whose contact the deviation reaches.

    The measure moves by ``g . x`` through the joints and by ``k`` times the
    contact's closure, ``closure . x - r ||tilt(x)||`` (the ring meets first at
    its outer rim, on the side the faces' relative tilt raises), so its worst
    magnitude over the zone is :func:`feature_dof.contact_worst_case
    <tolerance_stack.feature_dof.contact_worst_case>` of ``g + k closure`` with
    reach ``|k| r``. The row's ``gradient`` is that linear part; the contact's
    own columns are under ``contact``.
    """
    freedoms = zone.freedoms
    a = {f: g.get(f, 0.0) + cols.k * cols.closure.get(f, 0.0) for f in freedoms}
    tilt = {f: tuple(cols.tilt.get(f, (0.0, 0.0))) for f in freedoms}
    reach = abs(cols.k) * cols.radius
    best = fd.contact_worst_deviation(zone, a, tilt, reach)
    worst = fd.contact_value(a, tilt, reach, best)
    tilted = reach > 0.0 and _norm(fd._tilt_of(tilt, best)) > 0.0
    x = {f: -v for f, v in best.items()} if (tilted and cols.k > 0.0) else dict(best)
    trans = math.fsum(a[f] * best[f] for f in freedoms if f in fd.TRANSLATION_FREEDOMS)
    turn = math.fsum(a[f] * best[f] for f in freedoms if f in fd.ROTATION_FREEDOMS)
    turn += reach * _norm(fd._tilt_of(tilt, best))
    closure = math.fsum(cols.closure.get(f, 0.0) * v for f, v in x.items())
    rel = fd._tilt_of(tilt, x)
    ring = closure - cols.radius * _norm(rel)
    governs: Optional[Vector] = None
    if _norm(rel) > 0.0:
        theta = _add(_scale(rel[0], contact.first), _scale(rel[1], contact.second))
        governs = _add(contact.centre, _scale(cols.radius, _cross(_unit(theta), contact.approach)))
    change = math.fsum(g.get(f, 0.0) * v for f, v in x.items()) + cols.k * ring
    out = StopResult(index=index, measure_value=value, gradient=a, worst_case=worst,
                     rss_half_range=worst, worst_deviation=x, translation_part=trans,
                     tilt_part=turn, levers=levers,
                     tilt=math.sqrt(math.fsum(v * v for f, v in x.items()
                                              if f in fd.ROTATION_FREEDOMS)))
    out.travel = max([0.0] + [_norm(move) for lever, move in out.joint_moves()
                              if lever.kind != "direction"])
    out.contact = {
        "stop": contact.stop, "interface": contact.interface, "radius": cols.radius,
        "k": cols.k, "driver_sensitivity": cols.g_driver, "reach": reach,
        "joints_gradient": {f: g.get(f, 0.0) for f in freedoms},
        "closure": {f: cols.closure.get(f, 0.0) for f in freedoms},
        "tilt": {f: list(tilt[f]) for f in freedoms},
        "measure_change": change, "ring_closure": ring,
        "slide_mm": ring * cols.slide_per_closure,
        "driver_change": ring * cols.driver_per_closure,
        "governs": list(governs) if governs is not None else "the whole ring at once",
    }
    return out


def _first_order_notes(results: Iterable[StopResult]) -> Tuple[str, ...]:
    """The joint's travel under the zone's worst deviation, and its tilt's
    magnitude (never its largest component); past :data:`FIRST_ORDER_TRAVEL`
    the row says the linear number is not good."""
    results = list(results)
    travel = max([0.0] + [r.travel for r in results])
    tilt = max([0.0] + [r.tilt for r in results])
    out: Tuple[str, ...] = ()
    if travel > FIRST_ORDER_TRAVEL:
        out += (f"the zone's worst deviation moves a joint {travel:.3g} mm (its tilt "
                f"{tilt:.3g} rad), past first order ({FIRST_ORDER_TRAVEL} mm of joint "
                f"travel): the linear number is not good there",)
    driver = _driver_travel(results)
    if driver > FIRST_ORDER_DRIVER:
        out += (f"the zone's worst deviation slides the plate {driver:.3g} mm along its "
                f"driver at a stop, past first order ({FIRST_ORDER_DRIVER} mm of driver "
                f"travel): the linear number is not good there",)
    return out


def _driver_travel(results: Iterable[StopResult]) -> float:
    return max([0.0] + [abs(r.contact["driver_change"]) for r in results
                        if r.contact is not None])


def qualifier(result: "EdgeResult") -> Optional[str]:
    """The one :data:`DERIVED_QUALIFIERS` word a derived row carries; ``None``
    for a gap."""
    if result.status != "derived":
        return None
    if result.zone.zone is not None and result.zone.zone.kind == "none":
        return "held"
    if not result.moves:
        return "locates_no_joint"
    if any(s.travel > FIRST_ORDER_TRAVEL for s in result.stops.values()) or             _driver_travel(result.stops.values()) > FIRST_ORDER_DRIVER:
        return "past_first_order"
    return "first_order"


@dataclass
class Context:
    """What :func:`edge_results` reads: the models, the frames, the sweep, the roots and the stops."""

    model: zr.Model
    records: Mapping[str, Mapping[str, Any]]
    sweep: SweepGeometry
    measure: str
    stops: Mapping[str, int]
    roots: Mapping[str, str]
    study_topology: Optional[str] = None
    drive: Optional[Drive] = None
    contacts: Mapping[str, Contact] = field(default_factory=dict)
    contact_gaps: Mapping[str, str] = field(default_factory=dict)
    _supports: Optional[Dict[str, str]] = None
    _lines: Optional[Dict[str, Dict[str, Any]]] = None

    def supports(self) -> Dict[str, str]:
        """:func:`two_support_map` over every body of the study's model that has
        a root -- computed once."""
        if self._supports is None:
            self._supports = {}
            topology = self.model.topologies.get(self.study_topology or "")
            if topology is not None:
                for body, root in sorted(self.roots.items()):
                    graph = body_graph(topology, body)
                    if root in graph.nodes:
                        self._supports.update(two_support_map(
                            self.model, topology, holdings(topology, graph, root)))
                self._supports.update(joint_line_supports(self.model, topology, self.sweep))
        return self._supports

    def frame_of(self, topology: Topology):
        def frame_of(node_id: str) -> Optional[fd.Frame]:
            for part in topology.node(node_id).parts:
                record = self.records.get(self.model.token(topology.id, part, node_id))
                frame = zr._frame(record)
                if frame is not None:
                    return frame
            return None

        def class_of(node_id: str) -> Optional[str]:
            for part in topology.node(node_id).parts:
                record = self.records.get(self.model.token(topology.id, part, node_id))
                if zr._frame(record) is not None:
                    return record.get("class")
            return None
        frame_of.class_of = class_of  # type: ignore[attr-defined]
        return frame_of

    def posed_frame_of(self, topology: Topology):
        """A node's frame on the occurrence the sweep poses, else ``None``."""
        def frame_of(node_id: str) -> Optional[fd.Frame]:
            for part in topology.node(node_id).parts:
                record = self.records.get(self.model.token(topology.id, part, node_id)) or {}
                if (record.get("occurrence") or {}).get("which") in SWEPT_OCCURRENCES:
                    frame = zr._frame(record)
                    if frame is not None:
                        return frame
            return None
        return frame_of

    def line_carriers(self, topology: Topology) -> Set[str]:
        """Every node that carries a support of a joint drawn as a line."""
        return {c for joint, bodies in _undrawn_joints(topology, self.sweep)
                for fit in (line_fits(topology, bodies) if len(line_fits(topology, bodies)) == 2
                            else ())
                for c in line_support_carriers(topology, fit)}

    def joint_lines(self, topology: Topology) -> Dict[str, Any]:
        """:func:`joint_lines` for ``topology``, computed once."""
        if self._lines is None:
            self._lines = {}
        if topology.id not in self._lines:
            self._lines[topology.id] = joint_lines(topology, self.sweep,
                                                   self.posed_frame_of(topology))
        return self._lines[topology.id]


def link_joint(sweep: SweepGeometry, topology: Topology, body: str) -> Optional[Tuple[str, str, str]]:
    """``(joint, A node, B node)`` of the sweep's distance joint a link body is."""
    for param in sweep.joints.values():
        if param.kind == "point" and param.attribute == "point_a" and param.node:
            try:
                if body in topology.node_bodies(param.node):
                    b = sweep.joints.get(f"{param.joint}.point_b")
                    if b is not None and b.node:
                        return param.joint, param.node, b.node
            except KeyError:
                continue
    return None


def edge_results(ctx: Context, topology_id: str, edge_id: str) -> List[EdgeResult]:
    """Every zone statement of the edge, propagated; a gap with its reason where not."""
    topology = ctx.model.topologies[topology_id]
    edge = topology.edge(edge_id)
    out: List[EdgeResult] = []
    for z in zr.edge_zones(ctx.model, topology_id, edge_id, ctx.records, ctx.supports()):
        if z.status == "no_zone":
            continue
        base = dict(topology_id=topology_id, edge=edge_id, zone=z)
        record = ctx.records.get(z.feature or "") or {}
        source = record.get("source")
        if z.status == "gap":
            out.append(EdgeResult(**base, status="gap", reason=z.reason, detail=z.detail,
                                  frame_source=source))
            continue
        out.append(_propagate_zone(ctx, topology, edge, z, record, source))
    return out


def _gap(z: zr.EdgeZone, topology: Topology, edge: Edge, reason: str, detail: str,
         body: Optional[str], source: Optional[str], **more) -> EdgeResult:
    return EdgeResult(topology_id=z.topology_id, edge=edge.id, zone=z, status="gap",
                      reason=reason, detail=detail, body=body, frame_source=source, **more)


def graph_model(ctx: Context, topology: Topology, edge: Edge) -> Tuple[Topology, Edge]:
    """The model an edge is propagated in: the study's own, where it carries the
    same edge between the same nodes (an axial stack borrows the edge from the
    model the study's ids come from), else the edge's own."""
    study = ctx.model.topologies.get(ctx.study_topology or "")
    if study is None or study.id == topology.id:
        return topology, edge
    try:
        twin = study.edge(edge.id)
    except KeyError:
        return topology, edge
    if (twin.from_node, twin.to_node) != (edge.from_node, edge.to_node):
        return topology, edge
    return study, twin


def _held_result(topology_id: str, edge: Edge, z: zr.EdgeZone, ctx: Context,
                 source: Optional[str], body: Optional[str]) -> EdgeResult:
    stops = {stop: StopResult(index=index, measure_value=ctx.sweep.measure_values[ctx.measure][index],
                              gradient={}, worst_case=0.0, rss_half_range=0.0,
                              worst_deviation={f: 0.0 for f in z.zone.freedoms},
                              translation_part=0.0, tilt_part=0.0)
             for stop, index in ctx.stops.items()}
    return EdgeResult(topology_id=topology_id, edge=edge.id, zone=z, status="derived",
                      body=body, frame_source=source, stops=stops,
                      notes=("the fit holds every freedom it bounds: whatever it reaches, it "
                             "moves nothing",))


def _propagate_zone(ctx: Context, topology: Topology, edge: Edge, z: zr.EdgeZone,
                    record: Mapping[str, Any], source: Optional[str]) -> EdgeResult:
    own_id = topology.id
    topology, edge = graph_model(ctx, topology, edge)
    feature_node = _token_node(z.feature)
    part = z.feature.split(":", 1)[1].split("@", 1)[0] if z.feature else None
    body = topology.edge_body(edge)
    if z.zone.kind == "none":
        return _held_result(own_id, edge, z, ctx, source, body)
    if edge.kind == "gap" and edge.interface == "spherical":
        return _ball(ctx, topology, edge, z, source)
    if body is None and part is not None:
        found = topology.body_of(part) if part in {p.id for p in topology.parts} else None
        body = found.id if found is not None else None
    if body is None:
        return _gap(z, topology, edge, "no_body", "the feature's part moves with no body",
                    None, source)
    kind = topology.body(body).kind
    if kind == "link":
        return _link(ctx, topology, edge, z, body, feature_node, source)
    if body not in ctx.sweep.bodies:
        return _gap(z, topology, edge, "no_body",
                    f"body {body!r} is not one the sweep poses ({', '.join(ctx.sweep.bodies)})",
                    body, source)
    which = (record.get("occurrence") or {}).get("which")
    if which not in SWEPT_OCCURRENCES:
        occurrence = record.get("occurrence") or {}
        return _gap(z, topology, edge, "other_occurrence",
                    f"the frame is {occurrence.get('instance_name')!r}'s, and the sweep poses "
                    f"{occurrence.get('declared_absent') or 'another occurrence'}", body, source)
    graph = body_graph(topology, body)
    root = ctx.roots.get(body)
    if root is None or root not in graph.nodes:
        return _gap(z, topology, edge, "no_body", f"body {body!r} has no root in {topology.id}",
                    body, source)
    reached = distances(graph.adjacency(), root)
    ends = [n for n in (feature_node, _held_node(topology, edge, feature_node)) if n in graph.nodes]
    lost = [n for n in ends if n not in reached]
    if lost:
        return _gap(z, topology, edge, "unreached",
                    f"no path in {topology.id} reaches {', '.join(lost)} from {body}'s root "
                    f"({root}): the part it is on is held by nothing that model draws", body,
                    source)
    clocking = unread_clocking(ctx.model, topology, graph, root, feature_node, z)
    twists = freedom_twists(z.feature_class, z.frame) if z.feature_class in fd.FREEDOMS_BY_CLASS \
        else None
    if twists is None:
        return _gap(z, topology, edge, "no_body", f"no freedoms for a {z.feature_class}",
                    body, source)
    twists = {f: t for f, t in twists.items() if f in z.zone.freedoms}
    if edge.kind == "gap" and topology.edge_body(edge) is None and feature_node in graph.nodes:
        # A fit between two bodies is the joint itself (the plate's slide in
        # the mount's rings): its deviation is the joint's own parameters on
        # this body moving -- its point and its axes -- and nothing else here.
        motion = Motion(moving=feature_node, sign=1, by_node={feature_node: dict(twists)})
    else:
        motion = propagate(topology, graph, root, edge, feature_node,
                           _held_node(topology, edge, feature_node), twists,
                           ctx.frame_of(topology), placed_features=ctx.line_carriers(topology))
    if motion.gap:
        return _gap(z, topology, edge, motion.gap, motion.detail, body, source, held=motion.held)
    lines = ctx.joint_lines(topology)
    for joint, line in lines.items():
        if isinstance(line, str):
            reached = [c for f in line_fits(topology, _joint_bodies(ctx.sweep, joint))
                       for c in (f.from_node, f.to_node)
                       if body in topology.node_bodies(c) and c in motion.by_node]
            if reached:
                return _gap(z, topology, edge, "unframed_support",
                            f"the deviation moves {', '.join(reached)}, a support of the "
                            f"{joint} joint, and its line cannot be drawn: "
                            f"{line.split(': ', 1)[1]}", body, source, held=motion.held)
    stops: Dict[str, StopResult] = {}
    moves: Tuple[str, ...] = ()
    on_drive = ctx.drive is not None and body in (ctx.drive.base, ctx.drive.plate)
    contacted: List[Contact] = []
    for stop, index in ctx.stops.items():
        value = ctx.sweep.measure_values[ctx.measure][index]
        contact = ctx.contacts.get(stop) if on_drive else None
        if on_drive and contact is None and stop in ctx.contact_gaps:
            return _gap(z, topology, edge, "unframed_contact",
                        f"the {stop} stop's contact cannot be read: {ctx.contact_gaps[stop]}",
                        body, source, held=motion.held)
        if contact is not None and contact.topology != topology.id:
            return _gap(z, topology, edge, "unframed_contact",
                        f"the edge is propagated in {topology.id} and the {stop} stop's "
                        f"contact is read in {contact.topology}", body, source, held=motion.held)
        skip = (ctx.drive.joint,) if contact is not None else ()
        g, levers = gradient(ctx.sweep, ctx.measure, index, topology, body, motion,
                             list(twists), skip_joints=skip, lines=lines)
        moves = tuple(dict.fromkeys(moves + tuple(l.parameter for l in levers)))
        cols = (contact_columns(ctx, topology, body, motion, list(twists), contact, index)
                if contact is not None else None)
        if cols is not None and cols.touches:
            try:
                stops[stop] = _contact_stop_result(z.zone, g, cols, contact, index, value, levers)
            except ValueError as err:
                return _gap(z, topology, edge, "contact_no_closed_form",
                            f"at the {stop} stop: {err}", body, source, held=motion.held)
            if any(abs(c) > 0.0 for c in cols.closure.values()) or                     any(t != (0.0, 0.0) for t in cols.tilt.values()):
                moves = tuple(dict.fromkeys(moves + (ctx.drive.value_label,)))
                contacted.append(contact)
            continue
        stops[stop] = _stop_result(z.zone, g, index, value, levers)
    if clocking is not None and all(r.worst_case == 0.0 for r in stops.values()):
        # The one freedom the callout bounds in this joint is the clocking, and
        # the zone reached nothing else: a quiet zero would hide it.
        return _gap(z, topology, edge, "no_clocking_rule", clocking, body, source, held=motion.held)
    notes = _first_order_notes(stops.values())
    for contact in contacted:
        notes += (f"at the {contact.stop} stop the plate sits on its contact ({contact.interface}, "
                  f"{contact.source}): a shift closes the ring's centre and a tilt of one face "
                  f"against the other its outer rim (radius {contact.radius:.4g}) on the side "
                  f"that closes first, through {ctx.drive.value_label}; the driver's own "
                  f"geometry is not read there",)
    if topology.id != own_id:
        notes += (f"propagated in {topology.id}'s graph, which carries the same edge "
                  f"between the same features",)
    if not moves:
        notes += ("the feature locates no joint on its body: it moves nothing the sweep "
                  "differentiates by",)
    if motion.holds_its_part:
        h = motion.holds_its_part
        notes += (f"the feature is how {h['part']} is held ({h['role']} {h['member']}): "
                  f"{h['part']} moves by the inverse, in the freedoms that member keeps "
                  f"({', '.join(h['keeps'])})",)
    elif motion.sign < 0 and motion.fit_holds:
        notes += (f"the fit holds {motion.fit_holds}, so its end {motion.moving} moves by "
                  f"the inverse",)
    elif motion.sign < 0:
        notes += (f"the root ({ctx.roots[body]}) is on the bounded feature's side: "
                  f"{motion.moving} moves by the inverse",)
    return EdgeResult(topology_id=own_id, edge=edge.id, zone=z, status="derived",
                      body=body, frame_source=source, moves=moves, stops=stops,
                      notes=notes, held=motion.held, sign=motion.sign, moving=motion.moving)


def unread_clocking(model: zr.Model, topology: Topology, graph: BodyGraph, root: str,
                    feature_node: Optional[str], z: zr.EdgeZone) -> Optional[str]:
    """Why a fastener pattern's position is a gap, in words, or ``None``
    (2026-12-12, ``ISSUE_20261212_the_mounts_fastener_pattern_row_derives_zero_with_its_clocking_unread_and_says_nothing.md``).

    Where the pattern's only holding role in its joint is the clocking -- a
    seat holds the part's tilts and a pilot its shifts, so the pattern member
    keeps nothing but the turn about its axis -- a zone with no turn among its
    freedoms (one hole's tube) may reach nothing the joint lets through. What
    the callout bounds there is the clocking, from its third datum, and no rule
    reads a pattern's clocking from a position. Where the row then derives
    zero at every stop the caller makes it a gap with these words, never a
    zero; a hole that holds its own part (it turns that part by the inverse)
    derives as it did."""
    if feature_node is None or z.zone is None or "turn_n" in z.zone.freedoms:
        return None
    try:
        node = topology.node(feature_node)
    except KeyError:
        return None
    if zr.ROLE_OF_INTERFACE.get(node.interface) != "pattern":
        return None
    held = [(h, member) for h in holdings(topology, graph, root).values()
            for member in h.members if member[1] == "pattern" and member[2] == feature_node]
    if not held or any(tuple(member[3]) != ("turn_n",) for _, member in held):
        return None
    h, (partner, _, _, _) = held[0]
    s = z.statement
    text = s.text if s is not None else "the position"
    third = s.datums[2] if s is not None and len(s.datums) >= 3 else None
    if third is None:
        datum = "but names no third datum to bound it from"
    else:
        drawn = _datum_drawn(model, topology, z.citation, third)
        datum = (f"from datum {third}, which the model does not draw" if drawn is None
                 else f"from datum {third} ({topology.node(drawn).name})")
    others = " and ".join(f"a {role}" for _, role, member, _ in h.members if member != feature_node)
    return (f"the pattern holds the {_part_name(topology, h.part)} on the "
            f"{_part_name(topology, partner)} only in its clocking ({others} hold the rest); {text} bounds "
            f"that clocking {datum}, and this zone on one hole has no turn: no rule reads a "
            f"pattern's clocking from a position yet")


def _part_name(topology: Topology, part_id: str) -> str:
    try:
        return topology.part(part_id).name or part_id
    except KeyError:
        return part_id


def _datum_drawn(model: zr.Model, topology: Topology, citation: Sequence[Mapping[str, Any]],
                 letter: str) -> Optional[str]:
    """The node an edge of ``topology`` names datum ``letter`` of the cited
    sheet (a ``datum <letter>`` statement in its callout), or ``None``."""
    documents = {ref.get("document") for ref in citation if ref}
    for edge in topology.edges:
        ref = (zr._raw_dimension(model, topology.id, edge.id).get("source_ref") or {})
        if ref.get("document") not in documents or not ref.get("callout"):
            continue
        for s in zr.read_callout(ref["callout"], ref.get("note_number")).statements:
            if s.kind == "datum" and s.datums == (letter,):
                return edge.to_node
    return None


def _centre_record(ctx: Context, topology: Topology, node: str) -> Optional[Mapping[str, Any]]:
    for part in topology.node(node).parts:
        record = ctx.records.get(ctx.model.token(topology.id, part, node))
        if record and record.get("origin") is not None:
            return record
    return None


def _same_occurrence(a: Mapping[str, Any], b: Mapping[str, Any]) -> bool:
    """Two records of one link occurrence: one's instance path is a prefix of the
    other's, or they share every element but the last (sibling parts of one assembly)."""
    pa = tuple((a.get("occurrence") or {}).get("instance_path") or ())
    pb = tuple((b.get("occurrence") or {}).get("instance_path") or ())
    if not pa or not pb:
        return False
    n = min(len(pa), len(pb))
    return pa[:n] == pb[:n] or pa[:-1] == pb[:-1]


def _link(ctx: Context, topology: Topology, edge: Edge, z: zr.EdgeZone, body: str,
          feature_node: str, source: Optional[str]) -> EdgeResult:
    found = link_joint(ctx.sweep, topology, body)
    if found is None:
        return _gap(z, topology, edge, "no_body", f"no distance joint of the sweep is link {body!r}",
                    body, source)
    joint, a_node, b_node = found
    rec_a, rec_b = _centre_record(ctx, topology, a_node), _centre_record(ctx, topology, b_node)
    feature_record = ctx.records.get(z.feature or "") or {}
    for name, rec in (("A", rec_a), ("B", rec_b)):
        if rec is None or not _same_occurrence(rec, feature_record):
            return _gap(z, topology, edge, "no_link_end",
                        f"the link's {name} centre has no frame on the feature's occurrence",
                        body, source)
    graph = body_graph(topology, body)
    twists = {f: t for f, t in freedom_twists(z.feature_class, z.frame).items()
              if f in z.zone.freedoms}
    motion = propagate(topology, graph, a_node, edge, feature_node,
                       _held_node(topology, edge, feature_node), twists, ctx.frame_of(topology))
    if motion.gap:
        return _gap(z, topology, edge, motion.gap, motion.detail, body, source, held=motion.held)
    centre_a, centre_b = _v(rec_a["origin"]), _v(rec_b["origin"])
    stops: Dict[str, StopResult] = {}
    moved_b = motion.by_node.get(b_node)
    for stop, index in ctx.stops.items():
        if moved_b is None:
            g = {f: 0.0 for f in twists}
            levers: List[Lever] = []
        else:
            g = link_gradient(ctx.sweep, ctx.measure, index, joint, centre_a, centre_b,
                              moved_b, list(twists))
            ref = next(iter(moved_b.values())).ref
            levers = [Lever(f"{joint}.length", b_node, "length", centre_b,
                            _sub(centre_b, ref), ref,
                            {f: moved_b[f].at(centre_b) for f in twists})]
        stops[stop] = _stop_result(z.zone, g, index, ctx.sweep.measure_values[ctx.measure][index],
                                   levers)
    notes = ("a link is its length: only the motion of its B centre along the line "
             "between its centres counts, through the sweep's length sensitivity",)
    if moved_b is None:
        notes += ("the feature moves neither of the link's centres",)
    return EdgeResult(topology_id=z.topology_id, edge=edge.id, zone=z, status="derived",
                      body=body, frame_source=source,
                      moves=(f"{joint}.length",) if moved_b is not None else (),
                      stops=stops, notes=notes + _first_order_notes(stops.values()),
                      sign=motion.sign, moving=motion.moving)


def _ball(ctx: Context, topology: Topology, edge: Edge, z: zr.EdgeZone,
          source: Optional[str]) -> EdgeResult:
    ball = _token_node(z.feature)
    centre = edge.other_end(ball)
    link_bodies = [b for b in topology.node_bodies(centre) if topology.body(b).kind == "link"]
    found = link_joint(ctx.sweep, topology, link_bodies[0]) if link_bodies else None
    if found is None:
        return _gap(z, topology, edge, "no_body", "the ball's race is on no link the sweep poses",
                    None, source)
    joint, a_node, b_node = found
    a, b = ctx.sweep.joints[f"{joint}.point_a"], ctx.sweep.joints[f"{joint}.point_b"]
    line = _sub(ctx.sweep.model_point(b), ctx.sweep.model_point(a))
    stops = {}
    for stop, index in ctx.stops.items():
        g = ball_gradient(ctx.sweep, ctx.measure, index, joint, line, centre == b_node)
        offset = Lever(f"{joint}.length", centre, "length", _v(z.frame.origin), (0.0, 0.0, 0.0),
                       _v(z.frame.origin), {f: z.frame.axis(f) for f in z.zone.freedoms})
        stops[stop] = _stop_result(z.zone, g, index, ctx.sweep.measure_values[ctx.measure][index],
                                   [offset])
    return EdgeResult(topology_id=z.topology_id, edge=edge.id, zone=z, status="derived",
                      body=link_bodies[0], frame_source=source, moves=(f"{joint}.length",),
                      stops=stops, notes=("a ball's play enters as its centre's offset along "
                                          "the link's line, through the length sensitivity",))


# ---------------------------------------------------------------------------
# Choosing the frame records
# ---------------------------------------------------------------------------


def choose_records(projection: Mapping[str, Any]) -> Dict[str, Dict[str, Any]]:
    """One frames record per token: the occurrence the sweep poses where the
    projection names it (:data:`SWEPT_OCCURRENCES`), else the first."""
    out: Dict[str, Dict[str, Any]] = {}
    for record in projection.get("frames", []):
        token = record["token"]
        swept = (record.get("occurrence") or {}).get("which") in SWEPT_OCCURRENCES
        if token not in out or (swept and (out[token].get("occurrence") or {}).get("which")
                                not in SWEPT_OCCURRENCES):
            out[token] = record
    return out
